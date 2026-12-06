#!/usr/bin/env python3
"""Run every static check in tools/checks and print a summary table. Exit 1 if any failed.

Each check's --self-test runs first: it seeds violations in memory (a banned API, a shader without stereo macros or
with #pragma geometry, a new singleton and Find) and proves the check goes red on them (FX-QA-01..03). Then each check
runs against the repository. No Unity, no network, Python 3 standard library only:

  python3 -I tools/checks/run_all.py [--root REPO] [--no-self-test] [--quiet]
"""

import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

# (label, script, args). asset_graph is informational: it fails only if the tool itself breaks.
CHECKS = [
    ("banned_api", "banned_api.py", []),
    ("stereo_macros", "stereo_macros.py", []),
    ("budgets", "budgets.py", []),
    ("docs_links", "docs_links.py", []),
    ("skills_mirror", "skills_mirror.py", []),
    ("asset_graph (info)", "asset_graph.py", ["unreachable", "--summary"]),
]


def run_one(script, args, root):
    cmd = [sys.executable, "-I", os.path.join(HERE, script)] + args
    if root:
        cmd += ["--root", root]
    t0 = time.time()
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = proc.stdout.decode("utf-8", "replace")
    return proc.returncode, out, time.time() - t0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="repository root (default: two levels above this script)")
    ap.add_argument("--no-self-test", action="store_true", help="skip the seeded-violation self-tests")
    ap.add_argument("--quiet", action="store_true", help="print only failing output and the summary")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass

    steps = []
    if not args.no_self_test:
        for label, script, _ in CHECKS:
            steps.append((label.split(" ")[0] + " --self-test", script, ["--self-test"], False))
    for label, script, extra in CHECKS:
        # --root goes before the subcommand for asset_graph; argparse accepts it anywhere for the others.
        steps.append((label, script, extra, True))

    results = []
    for label, script, extra, with_root in steps:
        a = list(extra)
        root = args.root if with_root else None
        if script == "asset_graph.py" and root:
            a, root = ["--root", root] + a, None
        rc, out, secs = run_one(script, a, root)
        results.append((label, rc, secs))
        if not args.quiet or rc != 0:
            print("=" * 100)
            print("%s  (exit %d, %.1fs)" % (label, rc, secs))
            print("-" * 100)
            sys.stdout.write(out if out.endswith("\n") else out + "\n")

    print("=" * 100)
    print("%-28s %-6s %7s" % ("check", "result", "time"))
    for label, rc, secs in results:
        print("%-28s %-6s %6.1fs" % (label, "PASS" if rc == 0 else "FAIL", secs))
    failed = [l for l, rc, _ in results if rc != 0]
    print("%d/%d passed%s" % (len(results) - len(failed), len(results),
                              "" if not failed else "; FAILED: " + ", ".join(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
