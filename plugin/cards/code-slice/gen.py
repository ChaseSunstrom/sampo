"""code-slice: numbered slices of one file around the lines matching patterns or inside line ranges. Overlapping or touching
slices merge; inside a slice, each run of lines under one def, class, function or Markdown heading gets its own header
(a "-- " line where the scope changes). Read only: it prints the slices and writes nothing."""
import ast
import bisect
import difflib
import re
import signal

from cardkit import defs, fail, read_input, source
from outlinekit import SLICE_LANG, UNKNOWN_SCOPE_LABEL, ScopeUnknown, slice_tokens, unknown_scope

# Confined calls run in their own process. Bound total search and parsing CPU even on expensive regular expressions.
signal.signal(signal.SIGPROF, lambda *_: fail("the search took too long. Try a simpler pattern or a line range."))
signal.setitimer(signal.ITIMER_PROF, 4)

inp = read_input()["inputs"]
path = inp["path"]
patterns, ranges = inp.get("patterns") or [], inp.get("ranges") or []
before, after = inp.get("before", 2), inp.get("after", 2)
max_hits, max_lines = inp.get("max_hits", 20), inp.get("max_lines", 100)
if not patterns and not ranges:
    fail(f"give patterns (lines to show around) or ranges (line spans) for {path}")

text = source(path)
lines = text.split("\n")  # grep -n's lines: only \n breaks a line (not a form feed or \x85)
if lines and lines[-1] == "":
    lines.pop()
lines = [ln[:-1] if ln.endswith("\r") else ln for ln in lines]
n = len(lines)
EXT = path.rsplit(".", 1)[-1].lower() if "." in path else ""


def rx(p):
    try:
        return re.compile(p)
    except (re.error, OverflowError):
        return re.compile(re.escape(p))  # not a regex, e.g. def total(: a literal


def indent(s):
    t = s.expandtabs(4)
    return len(t) - len(t.lstrip())


CLOSER = re.compile(r"^\s*[\]})]+;?\s*$|^\s*(end|fi|done|esac)\s*$")
PY_HEADER = re.compile(r"^\s*(?:async\s+)?(?P<kw>def|class)\s+(?P<name>[A-Za-z_]\w*)")  # for a file that won't parse
HEADING = re.compile(r" {0,3}(#{1,6})(?=[ \t]|$)(.*)")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")


def headings():
    """ATX headings outside fenced examples. Closing fences must match the opening character and length or longer."""
    fence = None
    for i, ln in enumerate(lines, 1):
        marker = FENCE.fullmatch(ln)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
        elif marker:
            if marker[1][0] == "~" or "`" not in marker[2]:
                fence = marker[1]
        elif m := HEADING.fullmatch(ln):
            title = m[2].strip()
            prefix = title.rstrip("#")
            if not prefix or prefix.endswith((" ", "\t")):
                title = prefix.rstrip()
            yield i, len(m[1]), title


def py_defs():
    """[(first line, last line, label)] of every Python def and class, or None when the file does not parse. A lone
    carriage return becomes a space so the AST's line numbers are grep's."""
    try:
        src = "\n".join(lines).replace("\r", " ")
        tree = ast.parse(src[1:] if src.startswith("﻿") else src, filename=path)  # a UTF-8 byte-order mark is no code
    except (SyntaxError, ValueError, RecursionError):  # ValueError: a NUL byte, on Python before 3.12
        return None
    out = []
    try:
        declarations = defs(tree)
    except RecursionError:
        return None
    for q, node, _ in declarations:
        first = min([node.lineno] + [d.lineno for d in node.decorator_list])
        kind = "class" if isinstance(node, ast.ClassDef) else "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
        out.append((first, node.end_lineno, f"in {kind} {q}"))
    return out


TOP = ("at top level", None, None)
UNKNOWN = (UNKNOWN_SCOPE_LABEL, None, None)


def scope_index(numbers):
    """Resolve only the at most 400 visible lines. Walk definitions once, including large runs of sibling blocks."""
    found = {}

    def assign(start, end, label):
        for line in numbers[bisect.bisect_left(numbers, start):bisect.bisect_right(numbers, end)]:
            # Innermost definitions close first.
            found.setdefault(line, (label, start, end))

    lang = SLICE_LANG.get(EXT)
    if EXT in ("py", "pyi"):
        parsed = py_defs()
        if parsed is not None:
            for first, last, label in reversed(parsed):
                assign(first, last, label)
            return found
    stack = []
    if EXT == "md":
        for i, level, title in headings():
            while stack and stack[-1][0] >= level:
                _, h, label = stack.pop()
                assign(h, i - 1, label)
            stack.append((level, i, f"under heading {title!r}"))
        for _, h, label in reversed(stack):
            assign(h, n, label)
    elif lang:
        # A multiline signature owns its first body brace regardless of indentation.
        pending = None
        for i, (code, label, expression) in enumerate(slice_tokens(lines, lang, unknown_scope), 1):
            if label:
                if pending:
                    assign(pending[0], pending[0], pending[1])
                pending = (i, label)
            if expression:
                assign(i, i, label)
                pending = None
            for char in code:
                if char == "{":
                    stack.append(pending)
                    pending = None
                elif char == "}" and stack:
                    block = stack.pop()
                    if block:
                        assign(block[0], i, block[1])
            if pending and code.endswith(";"):
                assign(pending[0], i, pending[1])
                pending = None
        if any(stack):
            unknown_scope("unterminated definition body. Read a line range instead.")
        if pending:
            assign(pending[0], pending[0], pending[1])
    elif EXT in ("py", "pyi"):
        last = 0
        for i, line in enumerate(lines, 1):
            if not line.strip():
                continue
            ind = indent(line)
            while stack and stack[-1][0] >= ind:
                _, h, label = stack.pop()
                assign(h, i if CLOSER.match(line) else last, label)
            if i > numbers[-1] and not stack:
                break
            if m := PY_HEADER.match(line):
                stack.append((ind, i, f"in {m['kw']} {m['name']}"))
            last = i
        for _, h, label in reversed(stack):
            assign(h, last, label)
    return found


def nearest(p):
    stripped = [ln.strip() for ln in lines]
    near = difflib.get_close_matches(p, stripped, n=1, cutoff=0.0)
    if not near:
        return "the file has no lines"
    k = stripped.index(near[0]) + 1
    return f"the nearest is line {k}: {lines[k - 1][:120]!r}"


pats = [rx(p) for p in patterns]
for p, r in zip(patterns, pats):
    if not any(r.search(ln) for ln in lines):
        fail(f"no line of {path} matches {p!r}; {nearest(p)}")
matching, shown = 0, []
if pats:
    for i, ln in enumerate(lines, 1):
        if any(r.search(ln) for r in pats):
            matching += 1
            if matching <= max_hits:
                shown.append(i)
for rg in ranges:
    s, e = rg["start"], rg["end"]
    if s > e:
        fail(f"range {s}-{e} ends before it starts")
    if s > n:
        fail(f"range {s}-{e} starts past the {n} lines of {path}")
spans = [(max(1, rg["start"]), min(n, rg["end"])) for rg in ranges]
spans += [(max(1, i - before), min(n, i + after)) for i in shown]
spans.sort()
merged = []
for s, e in spans:
    if merged and s <= merged[-1][1] + 1:  # overlapping or touching: one slice
        merged[-1][1] = max(merged[-1][1], e)
    else:
        merged.append([s, e])


def runs_of(s, e, hits):
    """[(scope, [line numbers])]: the printed lines of one slice, grouped where the enclosing scope changes. A blank line
    belongs to the run before it, so a gap between two defs does not split them; a blank hit is its own line and takes
    the scope it sits in, so the header of the run holds it (check.py's rule)."""
    runs, lead = [], []
    for i in range(s, e + 1):
        blank = not lines[i - 1].strip() and i not in hits
        if blank and runs:
            runs[-1][1].append(i)
        elif blank:
            lead.append(i)
        else:
            key = scopes.get(i, FALLBACK)
            if runs and runs[-1][0] == key:
                runs[-1][1].append(i)
            else:
                runs.append([key, lead + [i]])
                lead = []
    if lead:  # only blank lines: they take the scope the slice ends in
        runs = [[scopes.get(e, FALLBACK), lead]]
    return runs


visible, left = [], max_lines
for s, e in merged:
    if not left:
        break
    last = min(e, s + left - 1)
    visible.append((s, last))
    left -= last - s + 1
FALLBACK = TOP  # the scope of a line the index does not name
try:
    scopes = scope_index([i for a, z in visible for i in range(a, z + 1)])
except ScopeUnknown as e:
    if patterns:
        fail(str(e))  # a pattern call still needs each hit's scope
    scopes, FALLBACK = {}, UNKNOWN  # a range call prints its lines and says their scope is unresolved
out, used = [], 0


def emit(row):
    """A complete checked response must fit the confined runner's 64 KiB stdout limit, including UTF-8 and separators."""
    global used
    used += len(row.encode()) + 1
    if used > 64 * 1024:
        fail("the selection exceeds 64 KiB. Try a narrower range or fewer hits.")
    out.append(row)


emit(f"code-slice {path}: {len(merged)} slice(s) of {n} lines, {matching} matching line(s)")
emit("")
for k, (s, end) in enumerate(visible, 1):
    hits_here = {i for i in shown if s <= i <= end}
    for j, ((label, h, last), rows) in enumerate(runs_of(s, end, hits_here)):
        where = f"{label} (lines {h}-{last})" if h else label
        tag = f"== [{k}] " if j == 0 else "-- "
        emit(f"{tag}lines {rows[0]}-{rows[-1]} | {where}")
        for i in rows:
            emit(f"{i:>6}{'*' if i in hits_here else ' '} {lines[i - 1]}")
    emit("")
if matching > max_hits:
    emit(f"... {matching - max_hits} more matching line(s) not shown (max_hits {max_hits})")
cut = sum(e - s + 1 for s, e in merged) - max_lines
if cut > 0:
    emit(f"... cut at max_lines {max_lines}: {cut} line(s) not shown")
print("\n".join(out))
