#!/usr/bin/env python3
"""R1-P1-02 - stereo rules for shaders (02_TARGET_ARCHITECTURE.md section 4.5).

The shipping Android build renders Single Pass Instanced. A vertex program without the stereo macros draws into
one eye only, and a Link session (multi-pass) never shows the defect, so this has to be caught statically.

Hard failures, per first-party .shader:
  stereo-macros   has `#pragma vertex` but lacks UNITY_VERTEX_OUTPUT_STEREO, UNITY_SETUP_INSTANCE_ID or
                  UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO (all three are needed). The shader file and every project .cginc/.hlsl it
                  #includes (recursively) count; built-in includes such as UnityCG.cginc are not followed.
  geometry        `#pragma geometry` or `#pragma require geometry` (no geometry stage under Android multiview).
  tessellation    `#pragma hull` / `#pragma domain` / `#pragma require tessellation` (needs target 4.6+).
  target          `#pragma target` above 4.5 (aliases such as d3d11 / gl4.3 are mapped to their shader model).

Info only: surface shaders (`#pragma surface`; Unity's generated passes carry the macros), shaders with no vertex
program, and vendored shaders (Samples, TextMesh Pro, third_party, ...) which are summarised, never failed.

Warnings only (exit code unaffected): C# call sites of DrawProcedural*/DrawMeshInstanced*/RenderMeshInstanced and
friends. Whether BiRP already applies the Single Pass Instanced instance multiplier to those is an open [TERM]
measurement (the row next to CS-118); until it is settled these are listed, not failed. Adding
SetInstanceMultiplier blindly could double the instance count, so the list notes which files already call it.

Known defects are listed in tools/checks/stereo_allow.txt (one repo-relative path per line, ' #' starts a
comment). An allowlisted file is excused from `stereo-macros` only; geometry/target still fail.

Usage
  python3 -I tools/checks/stereo_macros.py [--root REPO] [--verbose]
  python3 -I tools/checks/stereo_macros.py --self-test      (FX-QA-02)

Blind spots: the check is per file, not per pass - a multi-pass shader where one pass forgets the macros still
passes if another pass has them. #include paths built from macros are not resolved.
"""

import argparse
import importlib.util
import os
import posixpath
import re
import sys


def load_common():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("_checks_common", os.path.join(here, "_common.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = load_common()

MAX_TARGET = 4.5
TARGET_ALIASES = {
    "d3d11_9x": 2.0, "es2.0": 2.0, "es3.0": 3.5, "metal": 3.5, "es3.1": 4.5, "vulkan": 4.5,
    "es3.1+aep": 5.0, "gl4.1": 4.6, "switch": 4.6, "gl4.3": 5.0, "d3d11": 5.0,
}

RX_VERTEX = re.compile(r"^\s*#\s*pragma\s+vertex\s+\w+", re.M)
RX_SURFACE = re.compile(r"^\s*#\s*pragma\s+surface\b", re.M)
RX_GEOMETRY = re.compile(r"^\s*#\s*pragma\s+(?:geometry\s+\w+|require\s+[^\n]*\bgeometry\b)", re.M)
RX_TESS = re.compile(r"^\s*#\s*pragma\s+(?:hull|domain)\s+\w+|^\s*#\s*pragma\s+require\s+[^\n]*\btessellation\b", re.M)
RX_TARGET = re.compile(r"^\s*#\s*pragma\s+target\s+(\S+)", re.M)
RX_INCLUDE = re.compile(r'^\s*#\s*include(?:_with_pragmas)?\s+"([^"]+)"', re.M)
RX_OUT_STEREO = re.compile(r"\bUNITY_VERTEX_OUTPUT_STEREO\b")
RX_SETUP = re.compile(r"\bUNITY_SETUP_INSTANCE_ID\b")
RX_INIT = re.compile(r"\bUNITY_INITIALIZE_VERTEX_OUTPUT_STEREO\b")

RX_DRAW = re.compile(
    r"\b(DrawProcedural|DrawProceduralIndirect|DrawProceduralNow|DrawMeshInstanced|DrawMeshInstancedIndirect|"
    r"DrawMeshInstancedProcedural|RenderMeshInstanced|RenderMeshIndirect|RenderMeshPrimitives|RenderPrimitives|"
    r"RenderPrimitivesIndexed|RenderPrimitivesIndirect|RenderPrimitivesIndexedIndirect)\s*\(")
RX_MULTIPLIER = re.compile(r"\bSetInstanceMultiplier\s*\(")


def target_value(token):
    t = token.strip().lower()
    if t in TARGET_ALIASES:
        return TARGET_ALIASES[t]
    try:
        return float(t)
    except ValueError:
        return None


def check_shader(rel, text, resolve):
    """Return (status, problems, notes). status: 'checked' | 'surface' | 'no-vertex'.
    `resolve(include, from_rel)` -> (rel, text) for a project include, or None for built-ins/missing."""
    units = []  # (rel, stripped text)
    seen = set()

    def visit(r, t):
        if r in seen:
            return
        seen.add(r)
        s = C.strip_code(t)
        units.append((r, s))
        for inc in RX_INCLUDE.findall(s):
            got = resolve(inc, r)
            if got:
                visit(*got)

    visit(rel, text)
    own = units[0][1]
    problems = []
    notes = []
    for r, s in units:
        where = "" if r == rel else " (in %s)" % r
        if RX_GEOMETRY.search(s):
            problems.append(("geometry", "#pragma geometry / require geometry%s" % where))
        if RX_TESS.search(s):
            problems.append(("tessellation", "hull/domain stage%s" % where))
        for tok in RX_TARGET.findall(s):
            v = target_value(tok)
            if v is None:
                problems.append(("target", "unrecognised #pragma target %s%s" % (tok, where)))
            elif v > MAX_TARGET + 1e-9:
                problems.append(("target", "#pragma target %s > %.1f%s" % (tok, MAX_TARGET, where)))
    if RX_VERTEX.search(own):
        status = "checked"
        combined = "\n".join(s for _, s in units)
        missing = []
        if not RX_OUT_STEREO.search(combined):
            missing.append("UNITY_VERTEX_OUTPUT_STEREO")
        # Both are needed: SETUP selects the eye's matrices, INITIALIZE writes the target eye slice. With SETUP alone both
        # eyes draw into one slice.
        if not RX_SETUP.search(combined):
            missing.append("UNITY_SETUP_INSTANCE_ID")
        if not RX_INIT.search(combined):
            missing.append("UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO")
        if missing:
            problems.append(("stereo-macros", "vertex program without " + " and ".join(missing)))
        if len(units) > 1:
            notes.append("includes " + ", ".join(r for r, _ in units[1:]))
    elif RX_SURFACE.search(own):
        status = "surface"
    else:
        status = "no-vertex"
    return status, problems, notes


def _exact_ci(root, rel):
    """Resolve a repo-relative path case-insensitively, the way Windows (and Unity there) would. Needed because
    e.g. Assets/shaders/... includes "../Shaders/cginc/NearClip.cginc", which exists only case-insensitively."""
    cur = root
    parts = [p for p in rel.split("/") if p not in ("", ".")]
    for p in parts:
        if p == "..":
            cur = os.path.dirname(cur)
            continue
        cand = os.path.join(cur, p)
        if os.path.exists(cand):
            cur = cand
            continue
        try:
            names = os.listdir(cur)
        except OSError:
            return None
        low = p.lower()
        hit = [n for n in names if n.lower() == low]
        if not hit:
            return None
        cur = os.path.join(cur, hit[0])
    return cur if os.path.isfile(cur) else None


def disk_resolver(root):
    def resolve(inc, from_rel):
        inc = inc.replace("\\", "/")
        if inc.startswith("Assets/"):
            cand = inc
        elif inc.startswith("Packages/"):
            return None
        else:
            cand = posixpath.normpath(posixpath.join(posixpath.dirname(from_rel), inc))
        if cand.startswith(".."):
            return None
        path = _exact_ci(root, cand)
        if not path:
            return None
        return C.rel_of(root, path), C.read_text(path)
    return resolve


def run(root, verbose):
    allow_rel = "tools/checks/stereo_allow.txt"
    allow = C.Allowlist(os.path.join(root, allow_rel), inline_comments=True)
    resolve = disk_resolver(root)
    failures = []
    allowed = []
    info = {"surface": [], "no-vertex": []}
    checked = 0
    vendored = {}
    for rel in C.walk_files(root, "Assets", {".shader"}):
        kind = C.classify(rel)
        status, problems, notes = check_shader(rel, C.read_text(os.path.join(root, rel)), resolve)
        if kind == "third_party":
            top = "/".join(rel.split("/")[:2])
            v = vendored.setdefault(top, [0, 0])
            v[0] += 1
            v[1] += 1 if problems else 0
            continue
        if status == "checked":
            checked += 1
        else:
            info[status].append(rel)
        for rule, msg in problems:
            tag = "%s [gated]" % rel if kind == "gated" else rel
            if rule == "stereo-macros" and allow.allows(rel):
                allowed.append((rel, msg))
            else:
                failures.append("  %s: [%s] %s" % (tag, rule, msg))
        if verbose and notes:
            print("  info: %s %s" % (rel, "; ".join(notes)))
    print("stereo_macros: %d first-party shaders with a vertex program checked (Assets/Cosmic included)" % checked)
    for rel in info["surface"]:
        print("  info: %s is a surface shader; Unity's generated passes carry the macros" % rel)
    for rel in info["no-vertex"]:
        print("  info: %s has no vertex program (fixed-function / UsePass / Fallback)" % rel)
    for top, (n, bad) in sorted(vendored.items()):
        print("  info: vendored %s: %d shader(s), %d would fail the first-party rules (not enforced)" % (top, n, bad))
    for rel, msg in allowed:
        print("  allowed (known defect, see %s): %s: %s" % (allow_rel, rel, msg))
    C.print_stale(allow, allow_rel)

    warnings = []
    for rel in C.walk_files(root, "Assets", {".cs"}):
        if C.classify(rel) == "third_party":
            continue
        text = C.read_text(os.path.join(root, rel))
        stripped = C.strip_code(text)
        idx = C.LineIndex(text)
        has_mult = bool(RX_MULTIPLIER.search(stripped))
        for m in RX_DRAW.finditer(stripped):
            line = idx.line_of(m.start())
            warnings.append("  warning: %s:%d %s%s" % (
                rel, line, m.group(1), " (file calls SetInstanceMultiplier)" if has_mult else ""))
    if warnings:
        print("stereo_macros: %d procedural/instanced draw site(s) - WARNING only until the BiRP instance-multiplier "
              "measurement (row next to CS-118) settles the rule:" % len(warnings))
        for w in warnings:
            print(w)
    if failures:
        print("stereo_macros: FAIL (%d problem(s))" % len(failures))
        for f in failures:
            print(f)
        return 1
    print("stereo_macros: OK")
    return 0


# --------------------------------------------------------------------------------------------------------------

GOOD_SHADER = """Shader "Test/Good" { SubShader { Pass {
    CGPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #pragma target 4.5
    #include "UnityCG.cginc"
    struct appdata { float4 vertex : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
    struct v2f { float4 pos : SV_POSITION; UNITY_VERTEX_OUTPUT_STEREO };
    v2f vert (appdata v) { v2f o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
        o.pos = UnityObjectToClipPos(v.vertex); return o; }
    fixed4 frag (v2f i) : SV_Target { return 1; }
    ENDCG } } }
"""
NO_MACROS = GOOD_SHADER.replace("UNITY_VERTEX_OUTPUT_STEREO", "").replace(
    "UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);", "")
MACROS_IN_COMMENTS = NO_MACROS.replace(
    "#pragma fragment frag", "#pragma fragment frag\n    // UNITY_VERTEX_OUTPUT_STEREO UNITY_SETUP_INSTANCE_ID\n"
    "    /* UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO */")
GEOMETRY = GOOD_SHADER.replace("#pragma fragment frag", "#pragma geometry geom\n    #pragma fragment frag")
TARGET_50 = GOOD_SHADER.replace("#pragma target 4.5", "#pragma target 5.0")
TARGET_D3D11 = GOOD_SHADER.replace("#pragma target 4.5", "#pragma target d3d11")
SURFACE = """Shader "Test/Surf" { SubShader { CGPROGRAM
    #pragma surface surf Standard fullforwardshadows
    #pragma target 3.0
    void surf (Input IN, inout SurfaceOutputStandard o) { o.Albedo = 1; }
    ENDCG } }
"""
VIA_INCLUDE = NO_MACROS.replace('#include "UnityCG.cginc"', '#include "UnityCG.cginc"\n    #include "cginc/Stereo.cginc"')
STEREO_CGINC = ("#define V2F_STEREO UNITY_VERTEX_OUTPUT_STEREO\n"
                "#define SETUP(v,o) UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o)\n")
SETUP_ONLY = GOOD_SHADER.replace(" UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);", "")
INIT_ONLY = GOOD_SHADER.replace(" UNITY_SETUP_INSTANCE_ID(v);", "")
GEOM_VIA_INCLUDE = GOOD_SHADER.replace('#include "UnityCG.cginc"', '#include "UnityCG.cginc"\n    #include "Geo.cginc"')
GEO_CGINC = "#pragma geometry geom\n"


def self_test():
    files = {"Assets/s/cginc/Stereo.cginc": STEREO_CGINC, "Assets/s/Geo.cginc": GEO_CGINC}

    def resolve(inc, from_rel):
        cand = posixpath.normpath(posixpath.join(posixpath.dirname(from_rel), inc))
        return (cand, files[cand]) if cand in files else None

    cases = [
        ("good", GOOD_SHADER, set()),
        ("no macros", NO_MACROS, {"stereo-macros"}),
        ("macros only in comments", MACROS_IN_COMMENTS, {"stereo-macros"}),
        ("#pragma geometry", GEOMETRY, {"geometry"}),
        ("#pragma target 5.0", TARGET_50, {"target"}),
        ("#pragma target d3d11", TARGET_D3D11, {"target"}),
        ("surface shader", SURFACE, set()),
        ("macros via project include", VIA_INCLUDE, set()),
        ("geometry via project include", GEOM_VIA_INCLUDE, {"geometry"}),
        ("setup without initialize", SETUP_ONLY, {"stereo-macros"}),
        ("initialize without setup", INIT_ONLY, {"stereo-macros"}),
    ]
    ok = True
    for name, src, expect in cases:
        status, problems, _ = check_shader("Assets/s/test.shader", src, resolve)
        got = {r for r, _ in problems}
        if got != expect:
            print("  FAIL: %s: expected %s, got %s" % (name, sorted(expect), sorted(got)))
            ok = False
    if check_shader("Assets/s/test.shader", SURFACE, resolve)[0] != "surface":
        print("  FAIL: surface shader not classified as surface")
        ok = False
    draw = "void F(CommandBuffer cb){ cb.DrawProcedural(m, mat, 0, MeshTopology.Triangles, n);\n" \
           "// cb.DrawMeshInstanced(x)\n Graphics.RenderMeshInstanced(rp, mesh, 0, mats); }"
    sites = [m.group(1) for m in RX_DRAW.finditer(C.strip_code(draw))]
    if sites != ["DrawProcedural", "RenderMeshInstanced"]:
        print("  FAIL: draw-site warnings, got %s" % sites)
        ok = False
    print("stereo_macros self-test: %s (%d shader cases incl. missing macros, geometry and target 5.0)"
          % ("OK" if ok else "FAIL", len(cases)))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="repository root (default: two levels above this script)")
    ap.add_argument("--verbose", action="store_true", help="also list which project includes each shader pulls in")
    ap.add_argument("--self-test", action="store_true", help="run the in-memory self-test and exit")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    return run(C.parse_root(args.root), args.verbose)


if __name__ == "__main__":
    sys.exit(main())
