"""read-ranges: line ranges of several files in one call, numbered. Each block is headed by its file, its lines and the def
or class it sits in; snap widens a range to that def. Overlapping ranges of one file print once. Snap reads defs by
their text, line by line: a def-looking line inside a string counts as a def."""
from functools import cache
import json
import re

from cardkit import emit, fail, read_input, source

MAX_LINES = 300  # the lines one call prints in all
MAX_CHARS = 60_000  # the output as JSON: the runner reads back 64 KB, and a cut reply fails the check
RANGE = re.compile(r"(.+):(\d+)(?:-(\d+))?")
HEAD = re.compile(r"^\ufeff?(\s*)(?:(?:async|export|pub|static|public|private|protected|final|override)\s+)*"
                  r"(?:def|class|function|func|fn)\s+([A-Za-z_]\w*)")  # \ufeff: a UTF-8 byte-order mark on line 1

inp = read_input()["inputs"]
files = list(dict.fromkeys(inp["files"]))
for f in files:  # the raw path: a link before a '..' moves the read, though its normal form is a plain file
    if ".." in f.replace("\\", "/").split("/"):
        fail(f"{f!r} has a '..' part: name the path without '..'")
ranges = inp.get("ranges") or []
snap = bool(inp.get("snap"))
_lines = {}


def split_lines(text):
    """Lines split on \\n only, like sed and grep: str.splitlines also breaks on form feeds and other separators."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def lines_of(path):
    if path not in _lines:
        _lines[path] = split_lines(source(path))
    return _lines[path]


def indent(line):
    return len(line[:len(line) - len(line.lstrip(" \t"))].expandtabs(8))


def ind_at(lines, i):
    """The indent of line i, or of the next line with text when it is blank."""
    for j in range(i, len(lines)):
        if lines[j].strip():
            return indent(lines[j])
    return 0


@cache
def heads(path):
    lines = lines_of(path)
    out = []
    for i, line in enumerate(lines):
        m = HEAD.match(line)
        if m:
            out.append((i, len(m.group(1).expandtabs(8)), m.group(2)))
    return out


def enclosing(path, i):
    """(line, name) of the defs and classes holding line i (0-based), outermost first; a def's own line counts."""
    got, limit, want = [], None, ind_at(lines_of(path), i)
    for hi, hind, name in reversed(heads(path)):
        if hi > i:
            continue
        ok = (hi == i or hind < want) if limit is None else hind < limit
        if ok:
            # An unrelated conditional can be as deep as a method that already ended.
            # Earlier siblings at this indent are also closed, but an outer class may remain.
            if hi == i or i <= block_end(path, hi):
                got.append((hi, name))
            limit = hind
            if not limit:
                break
    return got[::-1]


@cache
def block_end(path, hi):
    """The last line (0-based) of the def or class that starts at hi: the text below it indented past its header, and
    a brace language's closer that sits at the header's own column (a column-0 `}` closes a def at column 0). A `#` or
    `//` comment at or left of the header's column ends nothing."""
    lines = lines_of(path)
    h, end = indent(lines[hi]), hi
    for j in range(hi + 1, len(lines)):
        if not lines[j].strip():
            continue
        if indent(lines[j]) <= h:
            if lines[j].lstrip().startswith(("#", "//")):
                continue
            if indent(lines[j]) == h and lines[j].lstrip()[0] in "})]":
                end = j
            break
        end = j
    return end


def header_in(start, end):
    """The def or class a block sits in, for its header: the chain at its first line, and, when a def starts inside
    the block, the chain at that def (alpha to beta), so a block that runs into the next def names both."""
    s, e = (".".join(name for _, name in c) for c in (start, end))
    if not e or s == e:
        return s
    return f"{s or 'top level'} to {e}"


specs = []  # (file, from, to or None for the file's end)
for r in ranges:
    m = RANGE.fullmatch(r)
    if not m:
        fail(f"{r[:120]!r} isn't path:from or path:from-to (a 1-based line range, e.g. app.py:3-9)")
    f = m.group(1)
    if f not in files:
        fail(f"{f} isn't one of the files ({', '.join(files)}): add it to files")
    specs.append((f, int(m.group(2)), int(m.group(3) or m.group(2))))
if not ranges:
    specs = [(f, 1, None) for f in files]

blocks = {f: [] for f in files}  # file -> [(from, to, notes)]
for f, a, b in specs:
    lines = lines_of(f)
    n = len(lines)
    if n == 0:
        if not ranges:
            continue  # read whole, an empty file shows its header alone (below)
        fail(f"{f} is empty: there are no lines to read")
    if b is None:
        b = n
    if b < a:
        fail(f"{f}:{a}-{b} is reversed: the end {b} comes before the start {a}; {f} has {n} lines")
    if a < 1:
        fail(f"{f}:{a} starts before line 1; {f} has {n} lines")
    if a > n:
        fail(f"{f}:{a} is past the end: {f} has {n} lines")
    notes = []
    if b > n:
        b = n
        notes.append(f"clipped: {f} has {n} lines")
    if snap:
        chain = enclosing(f, a - 1)
        if chain:
            hi = chain[-1][0]  # the innermost def or class holding the start
            end = max(b, block_end(f, hi) + 1)
            if (hi + 1, end) != (a, b):
                a, b = hi + 1, end
                notes.append("snapped to its def")
    blocks[f].append((a, b, notes))

plan, total = [], 0  # the cap is checked before any line is formatted
for f in files:
    lines = lines_of(f)
    if not lines and not ranges:
        plan.append((f, None))
        continue
    spans = sorted(blocks[f], key=lambda x: x[0])
    merged = []
    for a, b, notes in spans:
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b), merged[-1][2] + [x for x in notes if x not in merged[-1][2]])
        else:
            merged.append((a, b, list(notes)))
    total += sum(b - a + 1 for a, b, _ in merged)
    plan.append((f, merged))
if total > MAX_LINES:
    if ranges:
        fail(f"the ranges print {total} lines; the cap is {MAX_LINES}: name fewer or narrower ranges")
    fail(f"the files print {total} lines whole; the cap is {MAX_LINES}: name the ranges you need (path:from-to)")
out = []
for f, merged in plan:
    if merged is None:
        out.append(f"== {f} (empty: no lines)")
        continue
    lines = lines_of(f)
    hs = heads(f)
    for a, b, notes in merged:
        inner = [i for i, _, _ in hs if a - 1 < i < b]  # a def that starts inside the block, after its first line
        where = header_in(enclosing(f, a - 1), enclosing(f, inner[-1]) if inner else [])
        head = f"== {f}:{a}-{b}" + (f" in {where}" if where else "")
        if notes:
            head += " (" + "; ".join(notes) + ")"
        out.append(head)
        w = len(str(b))
        out += [f"{str(i).rjust(w)} | {lines[i - 1]}" for i in range(a, b + 1)]
text = "\n".join(out)
if len(json.dumps(text)) > MAX_CHARS:
    fail(f"the output is {len(text)} characters; the cap is {MAX_CHARS}: name fewer ranges or skip the long lines")
emit(text)
