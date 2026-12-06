#!/usr/bin/env python3
"""R1-P1-01 - banned APIs in first-party C#. Hard failure on any hit not in banned_api_allow.txt.

Only code is scanned: comments and the contents of string/char literals are blanked first (line numbers kept), so
a comment explaining why `UnityEngine.Input` is gone does not trip the check.

Rules
  legacy-input          `UnityEngine.Input`, or a bare `Input.<member>` (Input.GetKey, Input.mousePosition, ...).
                        Active Input Handling is Input System only since CS-354 and the legacy class throws.
                        Not flagged: UnityEngine.InputSystem, InputAction, InputSystem, Keyboard.current,
                        XRInput.Get..., someObject.Input.x (a member access, not the static class).
  GetInstanceID         Obsolete in 6000.6; the MCP runner turns the warning into an error. Use GetEntityId().
  CompilePlayerScripts  Hard-crashes the editor when called through the relay (14 Oct 2026).
  SendMessage           SendMessage / SendMessageUpwards / BroadcastMessage: string dispatch the compiler cannot
                        see; banned by architecture principle 1 (02_TARGET_ARCHITECTURE.md).

Scope: Assets/**/*.cs minus vendored folders (Samples, TextMesh Pro, external, Packages, third_party,
SpritePlayable). Editor code is scanned too (CompilePlayerScripts is an editor API). Assets/Cosmic (gated behind
COSMIC_REWORK) is scanned and fails the same way, but is reported in its own section.

Usage
  python3 -I tools/checks/banned_api.py                  scan the repo
  python3 -I tools/checks/banned_api.py FILE.cs [...]    scan only these files (for hooks)
  python3 -I tools/checks/banned_api.py --self-test      prove the rules on in-memory samples (FX-QA-01)

Allowlist: tools/checks/banned_api_allow.txt, one `path: trimmed source line` per entry. Matching is on the line
content, not its number, so unrelated edits above an allowed line do not break it.
"""

import argparse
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

RULES = [
    ("legacy-input", re.compile(r"\bUnityEngine\s*\.\s*Input\b"),
     "legacy input manager; Input System only since CS-354 (it throws). Use UnityEngine.InputSystem"),
    # The look-behind keeps `foo.Input.x` (somebody's member) and `XRInput.Get` out; `\s*\.` keeps InputSystem out.
    ("legacy-input", re.compile(r"(?<![\w.])Input\s*\.\s*[A-Za-z_]"),
     "legacy input manager; Input System only since CS-354 (it throws). Use UnityEngine.InputSystem"),
    ("GetInstanceID", re.compile(r"\bGetInstanceID\s*\("),
     "obsolete in 6000.6 and an error through the MCP runner. Use GetEntityId()"),
    ("CompilePlayerScripts", re.compile(r"\bCompilePlayerScripts\b"),
     "hard-crashes the editor through the relay (14 Oct 2026)"),
    ("SendMessage", re.compile(r"\b(?:SendMessage|SendMessageUpwards|BroadcastMessage)\s*\("),
     "string dispatch is invisible to the compiler (architecture principle 1). Call the method or raise an event"),
]


def scan_text(text):
    """Return [(line, rule, reason, source line)] for one C# source."""
    stripped = C.strip_code(text)
    idx = C.LineIndex(text)
    hits = []
    seen = set()
    for rule, rx, reason in RULES:
        for m in rx.finditer(stripped):
            line = idx.line_of(m.start())
            key = (line, rule)
            if key in seen:
                continue
            seen.add(key)
            hits.append((line, rule, reason, idx.text_of(line).strip()))
    hits.sort()
    return hits


def candidate_files(root):
    first, gated = [], []
    for rel in C.walk_files(root, "Assets", {".cs"}):
        kind = C.classify(rel)
        if kind == "first_party":
            first.append(rel)
        elif kind == "gated":
            gated.append(rel)
    return first, gated


def run(root, explicit):
    allow_rel = "tools/checks/banned_api_allow.txt"
    allow = C.Allowlist(os.path.join(root, allow_rel))
    if explicit:
        groups = [("explicit files", [C.rel_of(root, os.path.abspath(p)) for p in explicit])]
    else:
        first, gated = candidate_files(root)
        groups = [("first-party", first), ("gated (Assets/Cosmic, COSMIC_REWORK)", gated)]
    failures = 0
    allowed = 0
    for title, files in groups:
        section = []
        for rel in files:
            path = os.path.join(root, rel)
            if not os.path.isfile(path):
                continue
            for line, rule, reason, src in scan_text(C.read_text(path)):
                if allow.allows("%s: %s" % (rel, src)):
                    allowed += 1
                    continue
                section.append("  %s:%d: [%s] %s\n      -> %s" % (rel, line, rule, src, reason))
        print("banned_api: %s - %d files scanned, %d violation(s)" % (title, len(files), len(section)))
        for s in section:
            print(s)
        failures += len(section)
    if allowed:
        print("banned_api: %d hit(s) allowed by %s" % (allowed, allow_rel))
    if not explicit:
        C.print_stale(allow, allow_rel)
    if failures:
        print("banned_api: FAIL (%d violation(s))" % failures)
        return 1
    print("banned_api: OK")
    return 0


# --------------------------------------------------------------------------------------------------------------

SELF_TEST_BAD = [
    ("if (Input.GetKeyDown(KeyCode.Space)) Jump();", "legacy-input"),
    ("var p = UnityEngine.Input.mousePosition;", "legacy-input"),
    ("var w = Input . mouseScrollDelta;", "legacy-input"),
    ("using static UnityEngine.Input;", "legacy-input"),
    ("int id = gameObject.GetInstanceID();", "GetInstanceID"),
    ("PlayerBuildInterface.CompilePlayerScripts(settings, outDir);", "CompilePlayerScripts"),
    ("gameObject.SendMessage(\"OnHit\");", "SendMessage"),
    ("BroadcastMessage(\"Reset\", SendMessageOptions.DontRequireReceiver);", "SendMessage"),
    ("var s = $\"{(on ? \"a\" : \"b\")}\"; target.SendMessageUpwards(\"X\");", "SendMessage"),
    ("char q = '\"'; float a = Input.GetAxis(\"Horizontal\");", "legacy-input"),
]

SELF_TEST_GOOD = """using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;
// Input.GetKey went with CS-354; GetInstanceID() is obsolete; never SendMessage("x").
/* PlayerBuildInterface.CompilePlayerScripts(...) crashes the relay
   UnityEngine.Input.mousePosition */
/// <summary>Replaces Input.GetMouseButton.</summary>
class Ok : MonoBehaviour {
    InputAction action; InputActionMap map;
    void Tick() {
        var k = Keyboard.current; var m = Mouse.current.position.ReadValue();
        InputSystem.Update();
        var id = GetEntityId();
        var a = "Input.GetKey(KeyCode.A) SendMessage(";
        var b = @"verbatim ""Input.GetAxis"" GetInstanceID()";
        var c = $"{name} Input.GetAxis {(id != null ? "GetInstanceID()" : "b")} {{SendMessage(}}";
        var d = $@"{name}
            Input.mousePosition spans lines";
        char e = '\\''; char f = '"'; var g = "after a quote char: Input.GetKey";
        XRInput.GetDevice(); controls.Input.Get(); bindings.Input.x = 1;
        SendMessageToServer("hello");
    }
    void SendMessageToServer(string s) {}
}
"""


def self_test():
    ok = True
    for src, rule in SELF_TEST_BAD:
        rules = {h[1] for h in scan_text(src)}
        if rule not in rules:
            print("  FAIL: expected [%s] in: %s (got %s)" % (rule, src, sorted(rules)))
            ok = False
    good_hits = scan_text(SELF_TEST_GOOD)
    for h in good_hits:
        print("  FAIL: false positive line %d [%s]: %s" % (h[0], h[1], h[3]))
        ok = False
    # Line numbers must survive stripping: the violation is on line 4, after a three-line block comment.
    multi = "/* one\n two\n three */\nint id = x.GetInstanceID();\n"
    lines = [h[0] for h in scan_text(multi)]
    if lines != [4]:
        print("  FAIL: line numbers not preserved, expected [4], got %s" % lines)
        ok = False
    # The split form `UnityEngine\n.Input` is still caught, on the line where it starts.
    split = "var p = UnityEngine\n    .Input.mousePosition;\n"
    if [h[0] for h in scan_text(split) if h[1] == "legacy-input"][:1] != [1]:
        print("  FAIL: multi-line UnityEngine.Input not caught on line 1")
        ok = False
    # Allowlist: an entry suppresses exactly its line.
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "allow.txt")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write("# comment\nAssets/a.cs: int id = x.GetInstanceID();\n")
        al = C.Allowlist(p)
        if not al.allows("Assets/a.cs:   int id = x.GetInstanceID();") or al.allows("Assets/b.cs: int id = x.GetInstanceID();"):
            print("  FAIL: allowlist matching")
            ok = False
    print("banned_api self-test: %s (%d seeded violations detected, %d clean lines with no false positive)"
          % ("OK" if ok else "FAIL", len(SELF_TEST_BAD), SELF_TEST_GOOD.count("\n")))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="scan only these files")
    ap.add_argument("--root", help="repository root (default: two levels above this script)")
    ap.add_argument("--self-test", action="store_true", help="run the in-memory self-test and exit")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    return run(C.parse_root(args.root), args.files)


if __name__ == "__main__":
    sys.exit(main())
