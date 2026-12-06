#!/usr/bin/env python3
"""R1-P1-04 - GUID reachability graph of Assets/.

Nodes are the files under Assets/ (not .meta). Every Assets/**/*.meta maps a guid to its file. Edges run from a file
to every file whose guid it mentions: `guid: <32 hex>` in a text-serialised YAML asset or in its .meta (model
importers name their external materials there), `GUID:<hex>` in .asmdef/.asmref, `"guid": "<hex>"` in JSON graphs
and `guid=<hex>` in UXML/USS.

Roots (what a player build starts from)
  scene            enabled scenes in ProjectSettings/EditorBuildSettings.asset (m_Scenes)
  settings         assets referenced by guid from ProjectSettings/*.asset (Always Included Shaders, preloaded assets,
                   XR loader/config objects from EditorBuildSettings m_configObjects; disabled scenes do not count)
  Resources        every file under a Resources/ folder with no Editor/ folder above it
  StreamingAssets  every file under Assets/StreamingAssets/

Commands
  unreachable [--all] [--summary]   unreachable first-party files with sizes, grouped by top-level folder
                                    (--all includes vendored folders; --summary prints folder totals only)
  why <path>                        a referrer chain from a root to <path>, or its referrers if unreachable
  simulate-delete <path...>         what becomes unreachable if these files/folders go, and which files still in
                                    the build would be left holding a dangling reference (exit 1 if any)
  --json                            machine-readable output for any command
  --self-test                       prove reach / why / simulate-delete on an in-memory graph

BLIND SPOTS - "unreachable" means "no guid path from a root", not "safe to delete":
  * C# type references. Scripts compile into the build whether referenced or not, and a script reached only from
    other code (or AddComponent<T>) looks unreachable. The graph sees only m_Script guid references.
  * Shader #include. A .cginc reached only through #include looks unreachable.
  * String lookups. Resources.Load("name") and Shader.Find("name") are invisible; Resources/ is treated as a root
    wholesale, and a built-in shader found by name is not an asset here at all.
  * Package assets. Guids that live in Packages/ or the package cache do not resolve; those edges are dropped and
    package content is never a node.
  * Binary-serialised assets (no %YAML header) and native plugins (included by platform import settings) are not
    parsed.
Use `simulate-delete` before removing anything, and still verify in the editor (docs/rework safe deletion rule).
"""

import argparse
import collections
import importlib.util
import os
import re
import sys


def load_common():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("_checks_common", os.path.join(here, "_common.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = load_common()

YAML_EXTS = {
    ".unity", ".prefab", ".asset", ".mat", ".controller", ".anim", ".overridecontroller", ".playable", ".mask",
    ".spriteatlas", ".spriteatlasv2", ".physicmaterial", ".physicsmaterial2d", ".lighting", ".rendertexture",
    ".guiskin", ".fontsettings", ".terrainlayer", ".signal", ".mixer", ".preset", ".flare", ".cubemap", ".giparams",
    ".brush", ".shadervariants", ".vfx", ".scenetemplate",
}
# Text formats that carry guids without a %YAML header.
JSON_EXTS = {".asmdef", ".asmref", ".shadergraph", ".shadersubgraph", ".inputactions", ".uss", ".uxml", ".tss"}

RX_META_GUID = re.compile(rb"^guid:\s*([0-9a-f]{32})", re.M)
RX_REFS = re.compile(
    rb"guid:\s?([0-9a-f]{32})|GUID:([0-9a-f]{32})|\"guid\"\s*:\s*\"([0-9a-f]{32})\"|guid=([0-9a-f]{32})")


def guids_in(data):
    out = set()
    for m in RX_REFS.finditer(data):
        out.add(next(g for g in m.groups() if g).decode("ascii"))
    return out


class Graph:
    def __init__(self, files, sizes, edges, roots):
        self.files = files            # sorted list of repo-relative paths
        self.sizes = sizes            # path -> bytes
        self.edges = edges            # path -> set(path)
        self.roots = roots            # path -> reason
        self.rev = collections.defaultdict(set)
        for a, bs in edges.items():
            for b in bs:
                self.rev[b].add(a)

    def reach(self, removed=frozenset()):
        """BFS from every root; returns {path: parent or None}."""
        parent = {}
        queue = collections.deque()
        for r in sorted(self.roots):
            if r not in removed and r not in parent:
                parent[r] = None
                queue.append(r)
        while queue:
            x = queue.popleft()
            for y in sorted(self.edges.get(x, ())):
                if y not in parent and y not in removed:
                    parent[y] = x
                    queue.append(y)
        return parent

    def chain(self, parent, target):
        out = [target]
        while parent.get(out[-1]) is not None:
            out.append(parent[out[-1]])
        return list(reversed(out))


def build_graph(root):
    rels = C.walk_files(root, "Assets")
    guid2path = {}
    meta_data = {}
    files = []
    for rel in rels:
        if rel.endswith(".meta"):
            with open(os.path.join(root, rel), "rb") as fh:
                data = fh.read()
            m = RX_META_GUID.search(data)
            if m:
                target = rel[:-5]
                guid2path[m.group(1).decode("ascii")] = target
                meta_data[target] = (m.group(1).decode("ascii"), data)
        else:
            files.append(rel)
    fileset = set(files)
    sizes = {}
    edges = {}
    unresolved = collections.Counter()
    for rel in files:
        path = os.path.join(root, rel)
        sizes[rel] = os.path.getsize(path)
        ext = os.path.splitext(rel)[1].lower()
        gs = set()
        if ext in YAML_EXTS or ext in JSON_EXTS:
            with open(path, "rb") as fh:
                data = fh.read()
            if ext in JSON_EXTS or data.startswith(b"%YAML"):
                gs |= guids_in(data)
        if rel in meta_data:
            own, data = meta_data[rel]
            gs |= guids_in(data) - {own}
        targets = set()
        for g in gs:
            t = guid2path.get(g)
            if t is None:
                unresolved[g] += 1
            elif t != rel and t in fileset:  # folders have guids too; a folder reference ships nothing
                targets.add(t)
        if targets:
            edges[rel] = targets

    roots = {}
    ps = os.path.join(root, "ProjectSettings")
    ebs = os.path.join(ps, "EditorBuildSettings.asset")
    if os.path.isfile(ebs):
        for enabled, path, guid in parse_build_scenes(C.read_text(ebs)):
            if not enabled:
                continue
            p = guid2path.get(guid) or path
            if p in fileset:
                roots[p] = "scene (EditorBuildSettings)"
    if os.path.isdir(ps):
        for name in sorted(os.listdir(ps)):
            fp = os.path.join(ps, name)
            if not os.path.isfile(fp):
                continue
            with open(fp, "rb") as fh:
                data = fh.read()
            if name == "EditorBuildSettings.asset":
                cut = data.find(b"m_configObjects")
                data = data[cut:] if cut >= 0 else b""
            for g in guids_in(data):
                p = guid2path.get(g)
                if p in fileset:
                    roots.setdefault(p, "settings (ProjectSettings/%s)" % name)
    for rel in files:
        parts = rel.split("/")[:-1]
        if "Resources" in parts and "Editor" not in parts:
            roots.setdefault(rel, "Resources folder")
        elif rel.startswith("Assets/StreamingAssets/"):
            roots.setdefault(rel, "StreamingAssets")
    g = Graph(files, sizes, edges, roots)
    g.unresolved = unresolved
    return g


def parse_build_scenes(text):
    """[(enabled, path, guid)] from the m_Scenes list."""
    out = []
    cur = None
    in_scenes = False
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("m_Scenes:"):
            in_scenes = True
            continue
        if in_scenes and line and not line.startswith("  ") and not s.startswith("-"):
            break
        if in_scenes and s.startswith("m_") and not s.startswith("- "):
            break
        if not in_scenes:
            continue
        if s.startswith("- enabled:"):
            if cur:
                out.append(tuple(cur))
            cur = [s.split(":", 1)[1].strip() == "1", "", ""]
        elif cur and s.startswith("path:"):
            cur[1] = s.split(":", 1)[1].strip()
        elif cur and s.startswith("guid:"):
            cur[2] = s.split(":", 1)[1].strip()
    if cur:
        out.append(tuple(cur))
    return out


def top_folder(rel):
    parts = rel.split("/")
    return "Assets/(root)" if len(parts) == 2 else "/".join(parts[:2])


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return ("%d %s" % (n, unit)) if unit == "B" else ("%.1f %s" % (n, unit))
        n /= 1024.0


def resolve_inputs(root, g, paths):
    """Repo-relative file set for user-given files/folders (absolute or relative, .meta tolerated)."""
    out = set()
    missing = []
    for p in paths:
        ap = os.path.abspath(p) if os.path.isabs(p) or os.path.exists(p) else os.path.join(root, p)
        rel = C.rel_of(root, ap)
        if rel.endswith(".meta"):
            rel = rel[:-5]
        hits = [f for f in g.files if f == rel or f.startswith(rel.rstrip("/") + "/")]
        if hits:
            out.update(hits)
        else:
            missing.append(p)
    return out, missing


def cmd_unreachable(root, g, include_all, summary, as_json):
    parent = g.reach()
    total = len(g.files)
    reach_n = len(parent)
    groups = collections.defaultdict(list)
    for f in g.files:
        if f in parent:
            continue
        if not include_all and C.classify(f) == "third_party":
            continue
        groups[top_folder(f)].append(f)
    listed = sum(len(v) for v in groups.values())
    listed_size = sum(g.sizes[f] for v in groups.values() for f in v)
    if as_json:
        C.dump_json({
            "files": total, "reachable": reach_n, "unreachable": total - reach_n,
            "roots": len(g.roots), "unresolved_guids": len(g.unresolved),
            "listed": listed, "listed_bytes": listed_size, "scope": "all" if include_all else "first-party",
            "groups": {k: [{"path": f, "bytes": g.sizes[f]} for f in v] for k, v in sorted(groups.items())},
        })
        return 0
    print("asset_graph: %d files under Assets/ (excluding .meta): %d reachable, %d unreachable; %d roots; "
          "%d unresolved guids (packages/built-ins)" % (total, reach_n, total - reach_n, len(g.roots),
                                                         len(g.unresolved)))
    print("asset_graph: unreachable %s: %d, %s" % ("files (all folders)" if include_all else
                                                    "first-party files (incl. Assets/Cosmic)", listed, human(listed_size)))
    for k in sorted(groups, key=lambda k: -sum(g.sizes[f] for f in groups[k])):
        v = groups[k]
        print("  %-40s %5d files %10s" % (k, len(v), human(sum(g.sizes[f] for f in v))))
        if not summary:
            for f in v:
                print("      %10s  %s" % (human(g.sizes[f]), f))
    print("  (unreachable is not the same as unused: see --help for the blind spots)")
    return 0


def cmd_why(root, g, target, as_json):
    files, missing = resolve_inputs(root, g, [target])
    if missing or len(files) != 1:
        print("asset_graph: why needs one file under Assets/, got %s" % (sorted(files)[:5] or target))
        return 2
    t = files.pop()
    parent = g.reach()
    if t in parent:
        chain = g.chain(parent, t)
        if as_json:
            C.dump_json({"path": t, "reachable": True, "root": chain[0], "root_kind": g.roots[chain[0]], "chain": chain})
            return 0
        print("%s is reachable:" % t)
        print("  [%s] %s" % (g.roots[chain[0]], chain[0]))
        for c in chain[1:]:
            print("    -> %s" % c)
        return 0
    refs = sorted(g.rev.get(t, ()))
    if as_json:
        C.dump_json({"path": t, "reachable": False, "referrers": refs})
        return 0
    print("%s is NOT reachable from any root." % t)
    if refs:
        print("  referenced only by files that are themselves unreachable:")
        for r in refs:
            print("    <- %s" % r)
    else:
        print("  nothing references it by guid (see --help: code, #include and string lookups are invisible).")
    return 0


def simulate_delete(g, removed):
    before = g.reach()
    after = g.reach(removed)
    newly = sorted(f for f in before if f not in after and f not in removed)
    dangling = []
    for d in sorted(removed):
        for r in sorted(g.rev.get(d, ())):
            if r not in removed and r in after:
                dangling.append((r, d))
    roots_removed = sorted(f for f in removed if f in g.roots)
    return newly, dangling, roots_removed, before


def cmd_simulate(root, g, paths, as_json):
    removed, missing = resolve_inputs(root, g, paths)
    if missing:
        print("asset_graph: not found under Assets/: %s" % ", ".join(missing))
        return 2
    newly, dangling, roots_removed, before = simulate_delete(g, frozenset(removed))
    was_reachable = sorted(f for f in removed if f in before)
    if as_json:
        C.dump_json({
            "deleted": sorted(removed), "deleted_reachable": was_reachable, "deleted_roots": roots_removed,
            "newly_unreachable": [{"path": f, "bytes": g.sizes[f]} for f in newly],
            "dangling": [{"referrer": r, "deleted": d} for r, d in dangling],
        })
        return 1 if dangling else 0
    print("asset_graph: simulate deleting %d file(s) (%s), %d of them reachable today"
          % (len(removed), human(sum(g.sizes[f] for f in removed)), len(was_reachable)))
    for f in roots_removed:
        print("  warning: %s is a root [%s]%s" % (f, g.roots[f], "; code may Resources.Load it by name, which this "
              "graph cannot see" if "Resources" in g.roots[f] else ""))
    print("  newly unreachable: %d file(s), %s" % (len(newly), human(sum(g.sizes[f] for f in newly))))
    for f in newly:
        print("      %10s  %s" % (human(g.sizes[f]), f))
    if dangling:
        print("  DANGLING: %d reference(s) from files still in the build would go Missing:" % len(dangling))
        for r, d in dangling:
            print("      %s -> %s" % (r, d))
        return 1
    print("  no file still in the build references the deleted set by guid.")
    return 0


# --------------------------------------------------------------------------------------------------------------


def self_test():
    files = ["Assets/s/main.unity", "Assets/p/a.prefab", "Assets/m/a.mat", "Assets/t/a.png", "Assets/p/orphan.prefab",
             "Assets/t/b.png", "Assets/Resources/r.asset", "Assets/t/c.png", "Assets/Editor/Resources/e.asset"]
    edges = {"Assets/s/main.unity": {"Assets/p/a.prefab"}, "Assets/p/a.prefab": {"Assets/m/a.mat"},
             "Assets/m/a.mat": {"Assets/t/a.png"}, "Assets/p/orphan.prefab": {"Assets/t/b.png"},
             "Assets/Resources/r.asset": {"Assets/t/c.png"}}
    roots = {"Assets/s/main.unity": "scene", "Assets/Resources/r.asset": "Resources folder"}
    g = Graph(files, {f: 10 for f in files}, edges, roots)
    ok = True
    parent = g.reach()
    unreachable = sorted(f for f in files if f not in parent)
    if unreachable != ["Assets/Editor/Resources/e.asset", "Assets/p/orphan.prefab", "Assets/t/b.png"]:
        print("  FAIL: unreachable %s" % unreachable)
        ok = False
    if g.chain(parent, "Assets/t/a.png") != ["Assets/s/main.unity", "Assets/p/a.prefab", "Assets/m/a.mat",
                                               "Assets/t/a.png"]:
        print("  FAIL: why chain %s" % g.chain(parent, "Assets/t/a.png"))
        ok = False
    newly, dangling, _, _ = simulate_delete(g, frozenset({"Assets/m/a.mat"}))
    if newly != ["Assets/t/a.png"] or dangling != [("Assets/p/a.prefab", "Assets/m/a.mat")]:
        print("  FAIL: simulate-delete newly=%s dangling=%s" % (newly, dangling))
        ok = False
    newly, dangling, _, _ = simulate_delete(g, frozenset({"Assets/p/orphan.prefab"}))
    if newly or dangling:
        print("  FAIL: deleting an orphan should be clean, got %s %s" % (newly, dangling))
        ok = False
    scenes = parse_build_scenes("EditorBuildSettings:\n  m_Scenes:\n  - enabled: 0\n    path: Assets/x.unity\n"
                                "    guid: aa\n  - enabled: 1\n    path: Assets/y.unity\n    guid: bb\n"
                                "  m_configObjects:\n    k: {fileID: 1, guid: cc, type: 2}\n")
    if scenes != [(False, "Assets/x.unity", "aa"), (True, "Assets/y.unity", "bb")]:
        print("  FAIL: build scene parse %s" % scenes)
        ok = False
    refs = guids_in(b"m_Script: {fileID: 11500000, guid: 0123456789abcdef0123456789abcdef, type: 3}\n"
                    b'"references": ["GUID:fedcba9876543210fedcba9876543210"]')
    if refs != {"0123456789abcdef0123456789abcdef", "fedcba9876543210fedcba9876543210"}:
        print("  FAIL: guid extraction %s" % refs)
        ok = False
    print("asset_graph self-test: %s (reach, why chain, simulate-delete with dangling refs, scene parsing)"
          % ("OK" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="repository root (default: two levels above this script)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--self-test", action="store_true", help="run the in-memory self-test and exit")
    sub = ap.add_subparsers(dest="cmd")
    u = sub.add_parser("unreachable", help="list unreachable files")
    u.add_argument("--all", action="store_true", help="include vendored folders")
    u.add_argument("--summary", action="store_true", help="folder totals only")
    w = sub.add_parser("why", help="referrer chain from a root")
    w.add_argument("path")
    s = sub.add_parser("simulate-delete", help="effect of deleting files/folders")
    s.add_argument("paths", nargs="+")
    for p in (u, w, s):
        p.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="machine-readable output")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.cmd:
        ap.print_help()
        return 2
    root = C.parse_root(args.root)
    g = build_graph(root)
    if args.cmd == "unreachable":
        return cmd_unreachable(root, g, args.all, args.summary, args.json)
    if args.cmd == "why":
        return cmd_why(root, g, args.path, args.json)
    return cmd_simulate(root, g, args.paths, args.json)


if __name__ == "__main__":
    sys.exit(main())
