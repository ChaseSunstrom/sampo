"""read-ranges' checker, from the source files rather than gen.py's logic: every printed line is the file's line at its
number, the lines of a block run on in order, blocks of one file never overlap, every line asked for is printed, and the
cap holds."""
import re

from cardkit import fail, read_input, source

HEAD = re.compile(r"== (.+):(\d+)-(\d+)(?: in [\w. ]+)?(?: \(.*\))?")
EMPTY = re.compile(r"== (.+) \(empty: no lines\)")
LINE = re.compile(r"\s*(\d+) \| (.*)")
RANGE = re.compile(r"(.+):(\d+)(?:-(\d+))?")
MAX_LINES = 300

inp = read_input()
facts, files = inp["facts"], inp["inputs"]["files"]
ranges = inp["inputs"].get("ranges") or []
if not isinstance(facts, str):
    fail("the output isn't text: a block of numbered lines under a header")
src = {}


def lines_of(f):
    """Lines split on \\n only, like sed and grep: str.splitlines also breaks on form feeds and other separators."""
    if f not in src:
        lines = source(f).split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        src[f] = lines
    return src[f]


printed, blocks = {}, {}  # file -> {line number: text}; file -> [(from, to)]
cur = None  # (file, to, next line expected)
for row in facts.split("\n"):
    if row.startswith("== "):
        if cur and cur[2] <= cur[1]:
            fail(f"{cur[0]} block ends at line {cur[1]} but prints only up to {cur[2] - 1}")
        e = EMPTY.fullmatch(row)
        if e:
            if e.group(1) not in files or lines_of(e.group(1)):
                fail(f"the header {row[:80]!r} names no empty file of the files ({', '.join(files)})")
            cur = None
            continue
        m = HEAD.fullmatch(row)
        if not m or m.group(1) not in files:
            fail(f"the header {row[:80]!r} doesn't name one of the files ({', '.join(files)})")
        f, a, b = m.group(1), int(m.group(2)), int(m.group(3))
        n = len(lines_of(f))
        if not 1 <= a <= b <= n:
            fail(f"{f} block {a}-{b} isn't inside its {n} lines")
        for x, y in blocks.get(f, []):
            if a <= y and x <= b:
                fail(f"{f} blocks {x}-{y} and {a}-{b} overlap: they should print as one")
        blocks.setdefault(f, []).append((a, b))
        cur = (f, b, a)
        continue
    m = LINE.fullmatch(row)
    if not m or cur is None:
        fail(f"the output line {row[:80]!r} isn't a numbered line under a header")
    f = cur[0]
    num, text = int(m.group(1)), m.group(2)
    if num != cur[2]:
        fail(f"{f} line {num} is printed where line {cur[2]} should be")
    if num > cur[1]:
        fail(f"{f} line {num} is past its header ending at {cur[1]}")
    want = lines_of(f)[num - 1]
    if text != want:
        fail(f"{f} line {num} reads {want[:80]!r} in the file, not {text[:80]!r}")
    printed.setdefault(f, {})[num] = text
    cur = (f, cur[1], num + 1)
if cur and cur[2] <= cur[1]:
    fail(f"{cur[0]} block ends at line {cur[1]} but prints only up to {cur[2] - 1}")

asked = []
if ranges:
    for r in ranges:
        m = RANGE.fullmatch(r)
        if not m or m.group(1) not in files:
            fail(f"the range {r[:80]!r} doesn't name one of the files")
        f = m.group(1)
        a, b = int(m.group(2)), int(m.group(3) or m.group(2))
        if not 1 <= a <= b or a > len(lines_of(f)):
            fail(f"{r} must start inside the file and run forwards")
        asked.append((r, f, a, min(b, len(lines_of(f)))))
else:
    asked = [(f, f, 1, len(lines_of(f))) for f in files]
requested = {}
for r, f, a, b in asked:
    for k in range(a, b + 1):
        if k not in printed.get(f, {}):
            fail(f"{r} asks for {f} line {k}, which isn't printed")
        requested.setdefault(f, set()).add(k)
for f, spans in blocks.items():
    numbers = requested.get(f, set())
    for a, b in spans:
        # A snapped block can extend a requested interval but cannot invent a separate one.
        overlaps = any(a <= k <= b for k in numbers)
        if not overlaps or (not inp["inputs"].get("snap") and any(k not in numbers for k in range(a, b + 1))):
            fail(f"{f} block {a}-{b} includes unrequested lines")
total = sum(len(v) for v in printed.values())
if total > MAX_LINES:
    fail(f"the output prints {total} lines; the cap is {MAX_LINES}")
