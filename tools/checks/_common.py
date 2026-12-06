"""Shared helpers for tools/checks. Python 3 standard library only.

Every check runs as `python3 -I tools/checks/<check>.py`. Isolated mode drops the script's own directory from
sys.path, so the checks load this module by explicit file path (see `load_common` at the top of each check)
instead of `import _common` - that keeps `-I` meaningful: nothing else in this folder can shadow a stdlib module.
"""

import bisect
import json
import os
import re
import sys

# Windows consoles default to a legacy code page; a non-ASCII path in a report must not crash the check.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.dirname(os.path.dirname(HERE))

# Vendored code we do not own and will not fix: never a failure, at most an info line.
THIRD_PARTY_PREFIXES = (
    "Assets/Samples/",
    "Assets/TextMesh Pro/",
    "Assets/external/",
    "Assets/Packages/",
    "Assets/third_party/",
    "Assets/SpritePlayable/",
)
# The rework tree compiles only with COSMIC_REWORK defined (CS-334). It is ours, so banned APIs and shader rules
# still apply, but it is reported on its own and kept out of the budgets until it ships.
GATED_PREFIXES = ("Assets/Cosmic/",)


def classify(rel):
    """'third_party', 'gated' or 'first_party' for a repo-relative posix path."""
    for p in THIRD_PARTY_PREFIXES:
        if rel.startswith(p):
            return "third_party"
    for p in GATED_PREFIXES:
        if rel.startswith(p):
            return "gated"
    return "first_party"


def parse_root(argv_root):
    root = os.path.abspath(argv_root or DEFAULT_ROOT)
    if not os.path.isdir(os.path.join(root, "Assets")):
        sys.stderr.write("error: %s has no Assets/ folder; pass --root <repo>\n" % root)
        sys.exit(2)
    return root


def rel_of(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def walk_files(root, top, exts=None):
    """Yield repo-relative posix paths under root/top, sorted, skipping what Unity itself ignores
    (hidden entries and folders ending in '~')."""
    base = os.path.join(root, top)
    out = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and not d.endswith("~"))
        for f in filenames:
            if f.startswith("."):
                continue
            if exts is not None and os.path.splitext(f)[1].lower() not in exts:
                continue
            out.append(rel_of(root, os.path.join(dirpath, f)))
    out.sort()
    return out


def read_text(path):
    # utf-8-sig drops a BOM; newline=None turns CRLF checkouts on Windows into the same text Linux CI sees.
    with open(path, "r", encoding="utf-8-sig", errors="replace") as fh:
        return fh.read()


class LineIndex:
    """Offset -> 1-based line number."""

    def __init__(self, text):
        self.starts = [0] + [m.end() for m in re.finditer("\n", text)]
        self.lines = text.split("\n")

    def line_of(self, offset):
        return bisect.bisect_right(self.starts, offset)

    def text_of(self, line):
        return self.lines[line - 1] if 0 < line <= len(self.lines) else ""


# --------------------------------------------------------------------------------------------------------------
# C-family lexer: blank comments and literal contents, keep every newline so line numbers survive.
# --------------------------------------------------------------------------------------------------------------

_STRING_OPENERS = ('$@"', '@$"', '$"', '@"', '"')


def strip_code(text):
    """Return `text` with comments and the contents of string/char literals replaced by spaces.

    Handles C# verbatim (@"", doubled quotes), interpolated ($"{expr}" with nested strings in the holes) and
    char literals, so `'"'` cannot open a phantom string. Preprocessor lines (`#if`, `#include`, `#pragma`) are
    kept verbatim minus any trailing // comment, because the stereo check needs `#include "x"` and the budget
    check needs `#if UNITY_EDITOR`. Works for HLSL/ShaderLab too: they share the comment syntax and have no char
    literals outside comments.
    """
    n = len(text)
    out = list(text)

    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    # Stack of contexts. ['code', brace_depth] or ['str', verbatim, interpolated]. The bottom frame is code;
    # a code frame above a string frame is an interpolation hole.
    stack = [["code", 0]]
    i = 0
    line_start = True
    while i < n:
        c = text[i]
        top = stack[-1]
        nxt = text[i + 1] if i + 1 < n else ""
        if top[0] == "code":
            if c == "\n":
                line_start = True
                i += 1
                continue
            if c in " \t\r\f\v":
                i += 1
                continue
            if c == "#" and line_start and len(stack) == 1:
                end = text.find("\n", i)
                end = n if end < 0 else end
                cpos = text.find("//", i, end)
                if cpos >= 0:
                    blank(cpos, end)
                i = end
                continue
            line_start = False
            if c == "/" and nxt == "/":
                end = text.find("\n", i)
                end = n if end < 0 else end
                blank(i, end)
                i = end
                continue
            if c == "/" and nxt == "*":
                end = text.find("*/", i + 2)
                end = n if end < 0 else end + 2
                blank(i, end)
                i = end
                continue
            opener = None
            if c in '$@"':
                for o in _STRING_OPENERS:
                    if text.startswith(o, i):
                        opener = o
                        break
            if opener:
                stack.append(["str", "@" in opener, "$" in opener])
                i += len(opener)
                continue
            if c == "'":
                j = i + 1
                if j < n and text[j] == "\\":
                    j += 2
                    while j < n and text[j] not in "'\n" and j - i < 12:
                        j += 1
                else:
                    j += 1
                if j < n and text[j] == "'":
                    blank(i + 1, j)
                    i = j + 1
                else:
                    i += 1  # an apostrophe that is not a char literal; leave it alone
                continue
            if len(stack) > 1:
                if c == "{":
                    top[1] += 1
                elif c == "}":
                    if top[1] == 0:
                        stack.pop()
                        i += 1
                        continue
                    top[1] -= 1
            i += 1
        else:
            verbatim, interp = top[1], top[2]
            if c == "\\" and not verbatim:
                blank(i, i + 2)
                i += 2
                continue
            if c == '"':
                if verbatim and nxt == '"':
                    blank(i, i + 2)
                    i += 2
                    continue
                stack.pop()
                i += 1
                continue
            if interp and c == "{":
                if nxt == "{":
                    blank(i, i + 2)
                    i += 2
                    continue
                stack.append(["code", 0])
                i += 1
                continue
            if interp and c == "}" and nxt == "}":
                blank(i, i + 2)
                i += 2
                continue
            if c == "\n" and not verbatim:
                # Unterminated regular string: recover at end of line rather than eat the rest of the file.
                stack.pop()
                line_start = True
                i += 1
                continue
            blank(i, i + 1)
            i += 1
    return "".join(out)


# --------------------------------------------------------------------------------------------------------------
# Preprocessor: which lines survive into a player build. Three-valued so an unknown symbol never hides code.
# --------------------------------------------------------------------------------------------------------------

# False in a player build; everything else is unknown (None) and therefore treated as "may be compiled".
PLAYER_FALSE_SYMBOLS = {"UNITY_EDITOR", "UNITY_EDITOR_WIN", "UNITY_EDITOR_OSX", "UNITY_EDITOR_LINUX"}

_TOKEN = re.compile(r"\s*(\|\||&&|==|!=|!|\(|\)|[A-Za-z_][A-Za-z0-9_]*)")


def _not3(a):
    return None if a is None else (not a)


def _and3(a, b):
    if a is False or b is False:
        return False
    if a is None or b is None:
        return None
    return True


def _or3(a, b):
    if a is True or b is True:
        return True
    if a is None or b is None:
        return None
    return False


def eval_condition(expr, false_symbols=PLAYER_FALSE_SYMBOLS):
    toks = []
    pos = 0
    expr = expr.strip()
    while pos < len(expr):
        m = _TOKEN.match(expr, pos)
        if not m:
            return None
        toks.append(m.group(1))
        pos = m.end()
        while pos < len(expr) and expr[pos].isspace():
            pos += 1
    idx = [0]

    def peek():
        return toks[idx[0]] if idx[0] < len(toks) else None

    def take():
        t = peek()
        idx[0] += 1
        return t

    def primary():
        t = take()
        if t == "!":
            return _not3(primary())
        if t == "(":
            v = disj()
            take()  # ')'
            return v
        if t == "true":
            return True
        if t == "false":
            return False
        if t is None:
            return None
        return False if t in false_symbols else None

    def eq():
        v = primary()
        while peek() in ("==", "!="):
            take()
            primary()
            v = None
        return v

    def conj():
        v = eq()
        while peek() == "&&":
            take()
            v = _and3(v, eq())
        return v

    def disj():
        v = conj()
        while peek() == "||":
            take()
            v = _or3(v, conj())
        return v

    try:
        return disj()
    except Exception:  # malformed directive: assume it may compile
        return None


_DIRECTIVE = re.compile(r"^\s*#\s*(if|elif|else|endif)\b(.*)$")


def player_line_mask(stripped_text):
    """List of booleans, one per line: False where the line is a directive or sits in a branch that is
    definitely not compiled into a player build (e.g. inside `#if UNITY_EDITOR`)."""
    mask = []
    # frames: [parent_active, previous_branch_values, current_active]
    frames = []
    active = True
    for line in stripped_text.split("\n"):
        m = _DIRECTIVE.match(line)
        if not m:
            mask.append(active)
            continue
        mask.append(False)
        kind, rest = m.group(1), m.group(2)
        if kind == "if":
            v = eval_condition(rest)
            frames.append([active, [v], active and v is not False])
        elif kind in ("elif", "else") and frames:
            f = frames[-1]
            none_before = True
            for p in f[1]:
                none_before = _and3(none_before, _not3(p))
            v = eval_condition(rest) if kind == "elif" else True
            branch = _and3(none_before, v)
            f[1].append(branch)
            f[2] = f[0] and branch is not False
        elif kind == "endif" and frames:
            frames.pop()
        active = frames[-1][2] if frames else True
    return mask


# --------------------------------------------------------------------------------------------------------------
# Allowlists
# --------------------------------------------------------------------------------------------------------------


class Allowlist:
    """One entry per line; blank lines and lines starting with '#' are comments. With `inline_comments`, text
    after ' #' on an entry line is a comment too (safe only where entries cannot contain '#')."""

    def __init__(self, path, inline_comments=False):
        self.path = path
        self.entries = []  # (normalised entry, line number)
        self.used = set()
        if os.path.isfile(path):
            for no, raw in enumerate(read_text(path).split("\n"), 1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if inline_comments and " #" in line:
                    line = line.split(" #", 1)[0].strip()
                self.entries.append((self.normalise(line), no))

    @staticmethod
    def normalise(s):
        return re.sub(r"\s+", " ", s.strip())

    def allows(self, entry):
        e = self.normalise(entry)
        for k, _ in self.entries:
            if k == e:
                self.used.add(k)
                return True
        return False

    def stale(self):
        return [(k, no) for k, no in self.entries if k not in self.used]


def print_stale(allow, rel_path):
    stale = allow.stale()
    for entry, no in stale:
        print("  warning: %s:%d allowlist entry no longer matches anything, remove it: %s" % (rel_path, no, entry))
    return len(stale)


def dump_json(obj):
    print(json.dumps(obj, indent=2, sort_keys=True))
