#!/usr/bin/env python3
"""R1-P1-03 - ratchet budgets over first-party runtime C#.

Each counter has a ceiling in tools/checks/budgets.json. A change may lower a count, never raise it: any count above
its ceiling fails (exit 1). When a count drops the check passes and suggests lowering the ceiling (`--update`), so
the gain is locked in. R4 drives the ceilings to their targets (FX-ARC-03, FX-ARC-05, FX-UI-10).

Scope: Assets/**/*.cs minus vendored folders, minus Assets/Cosmic (gated behind COSMIC_REWORK until it ships), minus
editor-only code: files under an Editor/ folder, files owned by an Editor-only asmdef, and lines inside branches
that a player build does not compile (`#if UNITY_EDITOR`, the `#else` of `#if !UNITY_EDITOR`, ...). Comments and
string literals never count.

Counters
  singletons      `static <Type> Instance` declarations (property or field), plus every class deriving from a
                  generic singleton base (a class whose `static T Instance` is typed by its own type parameter,
                  i.e. Singleton<T> / SingleInstance<T>; the bases themselves are not counted).
  find_calls      FindObjectOfType / FindObjectsOfType / FindAnyObjectByType / FindFirstObjectByType /
                  FindObjectsByType / FindObjectsOfTypeAll / GameObject.Find / FindWithTag /
                  FindGameObjectWithTag / FindGameObjectsWithTag call sites.
  resources_load  Resources.Load / LoadAll / LoadAsync call sites.
  update_methods  parameterless `void Update()` / `LateUpdate()` / `FixedUpdate()` (Unity messages).
  invoke_repeating InvokeRepeating call sites.
  ui_polling      update_methods + InvokeRepeating in UI files (heuristic: file uses UnityEngine.UI, TMPro or
                  UIElements, or lives in a ui/ui2/menu folder) - the FX-UI-10 target is 0.
  files_over_600  runtime files longer than 600 physical lines (FX-ARC-05).

Usage
  python3 -I tools/checks/budgets.py                 check against budgets.json
  python3 -I tools/checks/budgets.py --list find_calls   print every site of one counter (or 'all')
  python3 -I tools/checks/budgets.py --update        lower the ceilings to today's counts (refused if any is over)
  python3 -I tools/checks/budgets.py --self-test     prove the counters and the ratchet (FX-QA-03)

Blind spots: a singleton exposed under another name (`Current`, `Main`, a static field read directly) is not a
singleton here; `transform.Find` and `GetComponent` lookups are not Find calls; a Find hidden behind a helper method
counts once at the helper.
"""

import argparse
import datetime
import importlib.util
import json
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

COUNTERS = ["singletons", "find_calls", "resources_load", "update_methods", "invoke_repeating", "ui_polling",
            "files_over_600"]
MAX_LINES = 600

RX_STATIC_INSTANCE = re.compile(
    r"\bstatic\s+(?:(?:readonly|volatile|new)\s+)*(?!(?:void|class|struct|event|delegate|readonly)\b)"
    r"([A-Za-z_][\w.]*(?:\s*<[^;{}()=]*?>)?)\s+Instance\b(?=\s*[{;=]|\s*=>)")
RX_GENERIC_CLASS = re.compile(r"\bclass\s+([A-Za-z_]\w*)\s*<([^>]+)>")
RX_DERIVES = re.compile(r"\bclass\s+([A-Za-z_]\w*)\s*(?:<[^>]*>)?\s*:\s*(?:[\w.]+\.)?([A-Za-z_]\w*)\s*<")
RX_FIND = re.compile(
    r"\b(FindObjectOfType|FindObjectsOfType|FindAnyObjectByType|FindFirstObjectByType|FindObjectsByType|"
    r"FindObjectsOfTypeAll)\b(?=\s*[<(])"
    r"|\bGameObject\s*\.\s*(Find|FindWithTag|FindGameObjectWithTag|FindGameObjectsWithTag)\s*\(")
RX_RESOURCES = re.compile(r"\bResources\s*\.\s*(Load|LoadAll|LoadAsync)\b")
RX_UPDATE = re.compile(r"\bvoid\s+(Update|LateUpdate|FixedUpdate)\s*\(\s*\)")
RX_INVOKE_REPEATING = re.compile(r"\bInvokeRepeating\s*\(")
RX_UI_USING = re.compile(r"^\s*using\s+(?:UnityEngine\.UI|TMPro|UnityEngine\.UIElements)\s*;", re.M)
UI_FOLDERS = {"ui", "ui2", "menu_scripts", "UI"}


def editor_only_folders(root):
    """Folders owned by an asmdef whose includePlatforms is exactly ["Editor"]."""
    out = []
    for rel in C.walk_files(root, "Assets", {".asmdef"}):
        try:
            data = json.loads(C.read_text(os.path.join(root, rel)))
        except ValueError:
            continue
        if data.get("includePlatforms") == ["Editor"]:
            out.append(rel.rsplit("/", 1)[0] + "/")
    return out


def owning_asmdef_dirs(root):
    dirs = set()
    for rel in C.walk_files(root, "Assets", {".asmdef"}):
        dirs.add(rel.rsplit("/", 1)[0] + "/")
    return dirs


def is_editor_path(rel, editor_dirs, asmdef_dirs):
    if "/Editor/" in "/" + rel:
        return True
    # The nearest asmdef above the file owns it; only that one decides.
    parts = rel.split("/")[:-1]
    for k in range(len(parts), 0, -1):
        d = "/".join(parts[:k]) + "/"
        if d in asmdef_dirs:
            return d in editor_dirs
    return False


def measure(sources):
    """sources: {rel: text} of runtime files. Returns ({counter: count}, {counter: [site strings]})."""
    sites = {k: [] for k in COUNTERS}
    prepared = {}
    generic_bases = set()
    for rel, text in sources.items():
        stripped = C.strip_code(text)
        mask = C.player_line_mask(stripped)
        lines = stripped.split("\n")
        # Blank whatever a player build does not compile, then measure the rest as one string. Same-length blanks,
        # so an offset in `live` is still an offset in `text` and line numbers stay right.
        live = "\n".join(l if mask[i] else " " * len(l) for i, l in enumerate(lines))
        prepared[rel] = (text, live)
        params = {}
        for m in RX_GENERIC_CLASS.finditer(live):
            params[m.group(1)] = {p.strip() for p in m.group(2).split(",")}
        for m in RX_STATIC_INSTANCE.finditer(live):
            t = re.sub(r"\s+", "", m.group(1))
            for cls, ps in params.items():
                if t in ps:
                    generic_bases.add(cls)
    for rel, (text, live) in sorted(prepared.items()):
        idx = C.LineIndex(text)
        if not live.strip():
            continue  # nothing of it reaches a player build

        def add(counter, m, label):
            line = idx.line_of(m.start())
            sites[counter].append("%s:%d %s" % (rel, line, label))

        params = {}
        for m in RX_GENERIC_CLASS.finditer(live):
            params[m.group(1)] = {p.strip() for p in m.group(2).split(",")}
        type_params = set().union(*params.values()) if params else set()
        for m in RX_STATIC_INSTANCE.finditer(live):
            t = re.sub(r"\s+", "", m.group(1))
            if t in type_params:
                continue
            add("singletons", m, "static %s Instance" % t)
        for m in RX_DERIVES.finditer(live):
            if m.group(2) in generic_bases:
                add("singletons", m, "%s : %s<>" % (m.group(1), m.group(2)))
        for m in RX_FIND.finditer(live):
            add("find_calls", m, m.group(1) or "GameObject." + m.group(2))
        for m in RX_RESOURCES.finditer(live):
            add("resources_load", m, "Resources." + m.group(1))
        is_ui = bool(RX_UI_USING.search(live)) or bool(UI_FOLDERS.intersection(rel.split("/")[:-1]))
        for m in RX_UPDATE.finditer(live):
            add("update_methods", m, m.group(1))
            if is_ui:
                add("ui_polling", m, m.group(1))
        for m in RX_INVOKE_REPEATING.finditer(live):
            add("invoke_repeating", m, "InvokeRepeating")
            if is_ui:
                add("ui_polling", m, "InvokeRepeating")
        n = text.count("\n") + (0 if text.endswith("\n") or not text else 1)
        if n > MAX_LINES:
            sites["files_over_600"].append("%s %d lines" % (rel, n))
    return {k: len(v) for k, v in sites.items()}, sites


def runtime_sources(root):
    editor_dirs = editor_only_folders(root)
    asmdef_dirs = owning_asmdef_dirs(root)
    out = {}
    for rel in C.walk_files(root, "Assets", {".cs"}):
        if C.classify(rel) != "first_party":
            continue
        if is_editor_path(rel, editor_dirs, asmdef_dirs):
            continue
        out[rel] = C.read_text(os.path.join(root, rel))
    return out


def compare(counts, ceilings):
    """Return (rises, drops, missing): lists of (counter, count, ceiling)."""
    rises, drops, missing = [], [], []
    for k in COUNTERS:
        if k not in ceilings:
            missing.append((k, counts[k], None))
        elif counts[k] > ceilings[k]:
            rises.append((k, counts[k], ceilings[k]))
        elif counts[k] < ceilings[k]:
            drops.append((k, counts[k], ceilings[k]))
    return rises, drops, missing


def write_budgets(path, counts, note):
    data = {
        "_comment": "Ratchet ceilings for tools/checks/budgets.py. A count may fall, never rise. Lower a ceiling with "
                    "`python3 -I tools/checks/budgets.py --update`; raising one needs an owner decision recorded in "
                    "docs/decisions.md.",
        "_measured": "%s, %s" % (datetime.date.today().isoformat(), note),
        "ceilings": {k: counts[k] for k in COUNTERS},
    }
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")


def run(root, list_counter, update):
    budgets_rel = "tools/checks/budgets.json"
    path = os.path.join(root, budgets_rel)
    sources = runtime_sources(root)
    counts, sites = measure(sources)
    if list_counter:
        keys = COUNTERS if list_counter == "all" else [list_counter]
        for k in keys:
            print("%s (%d):" % (k, counts[k]))
            for s in sites[k]:
                print("  " + s)
        return 0
    if not os.path.isfile(path):
        if update:
            write_budgets(path, counts, "seeded from %d runtime files" % len(sources))
            print("budgets: wrote %s" % budgets_rel)
            return 0
        print("budgets: FAIL - %s is missing (seed it with --update)" % budgets_rel)
        return 1
    with open(path, "r", encoding="utf-8") as fh:
        ceilings = json.load(fh).get("ceilings", {})
    rises, drops, missing = compare(counts, ceilings)
    print("budgets: %d first-party runtime files measured (Editor code, Assets/Cosmic and vendored code excluded)"
          % len(sources))
    print("  %-17s %7s %8s" % ("counter", "count", "ceiling"))
    for k in COUNTERS:
        c = ceilings.get(k)
        flag = "" if c is None or counts[k] == c else ("  OVER" if counts[k] > c else "  below")
        print("  %-17s %7d %8s%s" % (k, counts[k], "-" if c is None else c, flag))
    if update:
        if rises:
            print("budgets: --update refused, counts above their ceiling cannot become the new ceiling:")
            for k, n, c in rises:
                print("  %s %d > %d" % (k, n, c))
            return 1
        write_budgets(path, counts, "updated from %d runtime files" % len(sources))
        print("budgets: ceilings lowered to the current counts in %s" % budgets_rel)
        return 0
    for k, n, c in drops:
        print("  hint: %s fell to %d (ceiling %d) - lock it in with --update" % (k, n, c))
    for k, n, _ in missing:
        print("  FAIL: %s has no ceiling in %s" % (k, budgets_rel))
    for k, n, c in rises:
        print("budgets: FAIL - %s rose to %d (ceiling %d). Remove the new site(s); list them all with "
              "`python3 -I tools/checks/budgets.py --list %s` and compare with your diff." % (k, n, c, k))
    if rises or missing:
        return 1
    print("budgets: OK")
    return 0


# --------------------------------------------------------------------------------------------------------------

SAMPLE = {
    "Assets/scripts/Singleton.cs": """public class Singleton<T> : MonoBehaviour where T : Singleton<T> {
    private static T instance;
    public static T Instance { get { return instance; } }
}""",
    "Assets/scripts/Manager.cs": """using UnityEngine;
public class Manager : Singleton<Manager> {
    void Update() { var cam = FindObjectOfType<Camera>(); }
    // FindObjectOfType<Light>() in a comment does not count
    string s = "GameObject.Find(\\"x\\")";
#if UNITY_EDITOR
    void OnValidate() { var all = FindObjectsByType<Light>(FindObjectsSortMode.None); }
#endif
#if !UNITY_EDITOR
    void LateUpdate() { }
#else
    void FixedUpdate() { var t = GameObject.Find("editor only"); }
#endif
    void Update(float dt) { }
}""",
    "Assets/scripts/Director.cs": """using UnityEngine;
public class Director : MonoBehaviour {
    public static Director Instance { get; private set; }
    public static readonly Settings Default = new Settings();
    void Awake() { Instance = this; var t = Resources.Load<Texture2D>("x"); var g = GameObject.Find("Rig"); }
}""",
    "Assets/scripts/ui2/Panel.cs": """using UnityEngine; using TMPro;
public class Panel : MonoBehaviour { void Update() {} void Start() { InvokeRepeating("Poll", 1, 1); } }""",
}


def self_test():
    ok = True
    counts, sites = measure(SAMPLE)
    expect = {"singletons": 2, "find_calls": 2, "resources_load": 1, "update_methods": 3, "invoke_repeating": 1,
              "ui_polling": 2, "files_over_600": 0}
    for k, v in expect.items():
        if counts[k] != v:
            print("  FAIL: %s expected %d, got %d: %s" % (k, v, counts[k], sites[k]))
            ok = False
    ceilings = dict(counts)
    # FX-QA-03: a new singleton and a new runtime Find must each be rejected by the ratchet.
    seeded = dict(SAMPLE)
    seeded["Assets/scripts/NewThing.cs"] = """public class NewThing : MonoBehaviour {
    public static NewThing Instance;
    void Start() { var d = FindFirstObjectByType<Director>(); }
}"""
    c2, _ = measure(seeded)
    rises, _, _ = compare(c2, ceilings)
    risen = {k for k, _, _ in rises}
    if not {"singletons", "find_calls"} <= risen:
        print("  FAIL: ratchet did not reject the seeded singleton + Find (rises: %s)" % sorted(risen))
        ok = False
    # A drop passes and is reported as a drop, not a failure.
    lowered = dict(SAMPLE)
    lowered["Assets/scripts/Director.cs"] = lowered["Assets/scripts/Director.cs"].replace(
        'var g = GameObject.Find("Rig");', "")
    c3, _ = measure(lowered)
    rises3, drops3, _ = compare(c3, ceilings)
    if rises3 or ("find_calls", 1, 2) not in drops3:
        print("  FAIL: a lower count should pass as a drop (rises %s, drops %s)" % (rises3, drops3))
        ok = False
    long_file = {"Assets/scripts/Long.cs": "class Long {\n" + "int x;\n" * 600 + "}\n"}
    if measure(long_file)[0]["files_over_600"] != 1:
        print("  FAIL: files_over_600")
        ok = False
    print("budgets self-test: %s (counters on samples; seeded singleton and Find rejected by the ratchet)"
          % ("OK" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="repository root (default: two levels above this script)")
    ap.add_argument("--list", metavar="COUNTER", choices=COUNTERS + ["all"], help="print every site of a counter")
    ap.add_argument("--update", action="store_true", help="rewrite budgets.json with the current counts")
    ap.add_argument("--self-test", action="store_true", help="run the in-memory self-test and exit")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    return run(C.parse_root(args.root), args.list, args.update)


if __name__ == "__main__":
    sys.exit(main())
