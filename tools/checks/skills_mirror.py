#!/usr/bin/env python3
"""R1-P1-05 / FX-GOV-04 - `.claude/skills` mirrors `.agents/skills`.

`.agents/skills/<name>/` is the canonical copy (portable skill spec, read by Codex); `.claude/skills/<name>/` is what
Claude Code loads. For every canonical skill:
  * the Claude counterpart folder exists;
  * both hold the same set of files;
  * SKILL.md bodies (everything after the frontmatter) are identical;
  * the frontmatter keeps `name` and `description` equal - the Claude copy may add Claude-only fields, and may not
    drop or change any other field of the canonical frontmatter either;
  * every other file is byte-identical (line endings normalised, so a Windows checkout compares equal).
A skill that exists only under .claude/skills is a warning, not a failure (it is not part of the mirror).

Usage
  python3 -I tools/checks/skills_mirror.py [--root REPO]
  python3 -I tools/checks/skills_mirror.py --self-test
"""

import argparse
import importlib.util
import os
import sys


def load_common():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("_checks_common", os.path.join(here, "_common.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = load_common()

CANON = ".agents/skills"
MIRROR = ".claude/skills"


def read_norm(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    return data.replace(b"\r\n", b"\n")


def split_frontmatter(text):
    """(fields dict, body). Minimal YAML: top-level `key: value`, indented continuation lines folded in."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end < 0:
        if text.endswith("\n---"):
            end = len(text) - 4
        else:
            return {}, text
    head = text[4:end]
    body = text[end + 5:]
    fields = {}
    key = None
    for line in head.split("\n"):
        if line[:1] in (" ", "\t") and key:
            fields[key] = (fields[key] + " " + line.strip()).strip()
        elif ":" in line and not line.startswith("#"):
            key, val = line.split(":", 1)
            key = key.strip()
            fields[key] = val.strip()
    return fields, body


def files_under(base):
    out = set()
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for f in filenames:
            if f.startswith("."):
                continue
            out.add(os.path.relpath(os.path.join(dirpath, f), base).replace(os.sep, "/"))
    return out


def compare_skill(canon_dir, mirror_dir):
    """List of drift messages for one skill."""
    problems = []
    if not os.path.isdir(mirror_dir):
        return ["missing counterpart folder"]
    a, b = files_under(canon_dir), files_under(mirror_dir)
    for f in sorted(a - b):
        problems.append("file missing from the Claude copy: %s" % f)
    for f in sorted(b - a):
        problems.append("file only in the Claude copy: %s" % f)
    for f in sorted(a & b):
        da, db = read_norm(os.path.join(canon_dir, f)), read_norm(os.path.join(mirror_dir, f))
        if f == "SKILL.md":
            fa, ba = split_frontmatter(da.decode("utf-8", "replace"))
            fb, bb = split_frontmatter(db.decode("utf-8", "replace"))
            if not fa:
                problems.append("SKILL.md in %s has no frontmatter" % CANON)
            for k in sorted(set(fa) | {"name", "description"}):
                if fa.get(k) != fb.get(k):
                    problems.append("SKILL.md frontmatter `%s` differs" % k)
            if ba != bb:
                problems.append("SKILL.md body differs")
        elif da != db:
            problems.append("content differs: %s" % f)
    return problems


def check(root):
    canon = os.path.join(root, CANON)
    mirror = os.path.join(root, MIRROR)
    drift = {}
    names = sorted(d for d in os.listdir(canon) if os.path.isdir(os.path.join(canon, d))) if os.path.isdir(canon) else []
    for name in names:
        p = compare_skill(os.path.join(canon, name), os.path.join(mirror, name))
        if p:
            drift[name] = p
    extra = []
    if os.path.isdir(mirror):
        extra = sorted(d for d in os.listdir(mirror)
                       if os.path.isdir(os.path.join(mirror, d)) and d not in names)
    return names, drift, extra


def run(root):
    names, drift, extra = check(root)
    print("skills_mirror: %d canonical skill(s) in %s" % (len(names), CANON))
    for name in extra:
        print("  warning: %s/%s has no canonical copy in %s (not mirrored)" % (MIRROR, name, CANON))
    if drift:
        print("skills_mirror: FAIL - drift between %s and %s:" % (CANON, MIRROR))
        for name, problems in sorted(drift.items()):
            for p in problems:
                print("  %s: %s" % (name, p))
        return 1
    print("skills_mirror: OK")
    return 0


def self_test():
    import tempfile
    ok = True
    skill = "---\nname: demo\ndescription: Does a thing.\n  More words.\nlicense: MIT\n---\n\n# Demo\nBody.\n"
    claude = "---\nname: demo\ndescription: Does a thing.\n  More words.\nlicense: MIT\nallowed-tools: Read\n---\n\n# Demo\nBody.\n"

    def make(tmp, canon_text, mirror_text, extra_canon=None, extra_mirror=None):
        for base, text, extra in ((CANON, canon_text, extra_canon), (MIRROR, mirror_text, extra_mirror)):
            d = os.path.join(tmp, base, "demo", "references")
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(tmp, base, "demo", "SKILL.md"), "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
            with open(os.path.join(d, "a.md"), "w", encoding="utf-8", newline="") as fh:
                fh.write(extra or "ref\n")

    cases = [
        ("identical apart from a Claude-only field and CRLF", skill, claude.replace("\n", "\r\n"), None, None, False),
        ("body drift", skill, claude.replace("Body.", "Body!"), None, None, True),
        ("description drift", skill, claude.replace("More words.", "Other words."), None, None, True),
        ("dropped canonical field", skill, claude.replace("license: MIT\n", ""), None, None, True),
        ("reference file drift", skill, claude, "ref\n", "ref changed\n", True),
    ]
    for name, a, b, ea, eb, expect_drift in cases:
        with tempfile.TemporaryDirectory() as tmp:
            make(tmp, a, b, ea, eb)
            _, drift, _ = check(tmp)
            if bool(drift) != expect_drift:
                print("  FAIL: %s: expected drift=%s, got %s" % (name, expect_drift, drift))
                ok = False
    with tempfile.TemporaryDirectory() as tmp:
        make(tmp, skill, claude)
        import shutil
        shutil.rmtree(os.path.join(tmp, MIRROR, "demo"))
        _, drift, _ = check(tmp)
        if "demo" not in drift:
            print("  FAIL: missing counterpart not reported")
            ok = False
    print("skills_mirror self-test: %s (%d cases + missing counterpart)" % ("OK" if ok else "FAIL", len(cases)))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="repository root (default: two levels above this script)")
    ap.add_argument("--self-test", action="store_true", help="run the in-memory self-test and exit")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    return run(C.parse_root(args.root))


if __name__ == "__main__":
    sys.exit(main())
