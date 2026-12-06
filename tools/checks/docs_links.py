#!/usr/bin/env python3
"""R1-P1-05 - relative links in the docs resolve.

Checks docs/**/*.md, CLAUDE.md, AGENTS.md and README.md (the latter three if present). Every inline link or image
`[text](target)` and reference definition `[id]: target` whose target is a relative path must name an existing file
or folder. External links (any `scheme:`), anchor-only links (`#section`) and links inside code spans/fences are
ignored; `#fragment` and `?query` are dropped before resolving. Case must match exactly, as on Linux CI, even when
run on Windows.

Pre-existing broken links live in tools/checks/docs_links_allow.txt as `source.md -> target` lines so the check
started green; it fails on any new one and warns about entries that no longer match (fixed links - delete them).

Usage
  python3 -I tools/checks/docs_links.py [--root REPO]
  python3 -I tools/checks/docs_links.py --write-allowlist   reseed the allowlist from today's broken links
  python3 -I tools/checks/docs_links.py --self-test

Blind spots: anchors are not checked against headings; links built by HTML tags (<a href>) are not parsed.
"""

import argparse
import importlib.util
import os
import re
import sys
import urllib.parse


def load_common():
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("_checks_common", os.path.join(here, "_common.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = load_common()

RX_FENCE = re.compile(r"^\s{0,3}(```+|~~~+)")
RX_CODE_SPAN = re.compile(r"(`+)(?:(?!\1).)+?\1")
RX_INLINE = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*(<[^>]*>|[^)\s]+(?:\([^)\s]*\)[^)\s]*)*)(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)")
RX_REFDEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)")
RX_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def extract_links(text):
    """[(line, target)] of link targets outside code."""
    out = []
    fence = None
    for no, line in enumerate(text.split("\n"), 1):
        m = RX_FENCE.match(line)
        if m:
            mark = m.group(1)[0] * 3
            if fence is None:
                fence = mark
                continue
            if mark == fence:
                fence = None
                continue
        if fence is not None:
            continue
        code_free = RX_CODE_SPAN.sub(lambda mm: " " * len(mm.group(0)), line)
        for mm in RX_INLINE.finditer(code_free):
            out.append((no, mm.group(1)))
        mm = RX_REFDEF.match(code_free)
        if mm:
            out.append((no, mm.group(1)))
    return out


def local_target(target):
    """Path part of a relative link, or None when the link is not a local file reference."""
    t = target.strip()
    if t.startswith("<") and t.endswith(">"):
        t = t[1:-1].strip()
    if not t or t.startswith("#") or RX_SCHEME.match(t) or t.startswith("//"):
        return None
    t = t.split("#", 1)[0].split("?", 1)[0]
    if not t:
        return None
    return urllib.parse.unquote(t)


def exists_exact(root, rel):
    """True if repo-relative `rel` exists with exactly this case in every component."""
    norm = os.path.normpath(rel).replace(os.sep, "/")
    if norm.startswith("../") or norm == "..":
        return os.path.exists(os.path.join(root, norm))
    cur = root
    for part in [p for p in norm.split("/") if p and p != "."]:
        try:
            names = os.listdir(cur)
        except OSError:
            return False
        if part not in names:
            return False
        cur = os.path.join(cur, part)
    return True


def doc_files(root):
    files = [r for r in C.walk_files(root, "docs", {".md"})] if os.path.isdir(os.path.join(root, "docs")) else []
    for name in ("CLAUDE.md", "AGENTS.md", "README.md"):
        if os.path.isfile(os.path.join(root, name)):
            files.append(name)
    return files


def broken_links(root):
    out = []
    for rel in doc_files(root):
        text = C.read_text(os.path.join(root, rel))
        base = os.path.dirname(rel)
        for line, target in extract_links(text):
            path = local_target(target)
            if path is None:
                continue
            resolved = path.lstrip("/") if path.startswith("/") else os.path.join(base, path)
            if not exists_exact(root, resolved):
                out.append((rel, line, path))
    return out


def run(root, write_allowlist):
    allow_rel = "tools/checks/docs_links_allow.txt"
    allow_path = os.path.join(root, allow_rel)
    broken = broken_links(root)
    if write_allowlist:
        with open(allow_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# Broken relative links that predate tools/checks/docs_links.py, as `source.md -> target`.\n"
                     "# Fix the link and delete its line; the check warns about lines that no longer match.\n"
                     "# Never add a line for a link you just broke.\n")
            for e in sorted({"%s -> %s" % (rel, path) for rel, _, path in broken}):
                fh.write(e + "\n")
        print("docs_links: wrote %d entries to %s" % (len({(r, p) for r, _, p in broken}), allow_rel))
        return 0
    allow = C.Allowlist(allow_path)
    new = []
    allowed = 0
    for rel, line, path in broken:
        if allow.allows("%s -> %s" % (rel, path)):
            allowed += 1
        else:
            new.append("  %s:%d: broken link -> %s" % (rel, line, path))
    print("docs_links: %d markdown files checked, %d broken link(s) allowed as pre-existing (%s)"
          % (len(doc_files(root)), allowed, allow_rel))
    C.print_stale(allow, allow_rel)
    if new:
        print("docs_links: FAIL (%d new broken link(s))" % len(new))
        for n in new:
            print(n)
        return 1
    print("docs_links: OK")
    return 0


def self_test():
    import tempfile
    ok = True
    sample = """# Title
See [the GDD](GDD.md), [a section](GDD.md#scenes), [up](../README.md) and ![img](img/a%20b.png "title").
[external](https://example.com/x.md) [anchor](#top) [mail](mailto:a@b.c)
Inline code `[not a link](missing.md)` is ignored.
```
[also ignored](missing2.md)
```
[ref]: sub/Missing.md
[broken](nope.md) [case](gdd.md)
"""
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "Assets"))
        os.makedirs(os.path.join(tmp, "docs", "img"))
        os.makedirs(os.path.join(tmp, "docs", "sub"))
        for p in ("docs/GDD.md", "docs/img/a b.png", "README.md"):
            with open(os.path.join(tmp, p), "w", encoding="utf-8") as fh:
                fh.write("x\n")
        with open(os.path.join(tmp, "docs", "index.md"), "w", encoding="utf-8") as fh:
            fh.write(sample)
        got = sorted(p for _, _, p in broken_links(tmp))
        expect = ["gdd.md", "nope.md", "sub/Missing.md"]
        if got != expect:
            print("  FAIL: broken links expected %s, got %s" % (expect, got))
            ok = False
    print("docs_links self-test: %s (inline, image, reference, code-span/fence skipping, exact case)"
          % ("OK" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="repository root (default: two levels above this script)")
    ap.add_argument("--write-allowlist", action="store_true", help="reseed the allowlist with today's broken links")
    ap.add_argument("--self-test", action="store_true", help="run the in-memory self-test and exit")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    return run(C.parse_root(args.root), args.write_allowlist)


if __name__ == "__main__":
    sys.exit(main())
