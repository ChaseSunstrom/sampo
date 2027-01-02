"""coverage-uncovered-ranges: the lines a coverage report marks as never run, merged into spans, per source file (or one file).
Two formats: lcov (SF: records, DA:line,hits lines, end_of_record) and a Go cover profile (a mode: line, then
name:startLine.col,endLine.col statements count). A line is instrumented when a record names it; it is uncovered when
no record that names it ran (a repeated lcov line counts as run when any copy ran)."""
import re

from cardkit import emit, fail, read_input, utf8_text

ROWS = 300  # file rows the facts keep (the rest are counted in omitted)
SPANS = 200  # spans listed per file; the rest are counted in spans_total
GO_BLOCK = re.compile(r"^(.*):(\d+)\.\d+,(\d+)\.\d+ \d+ (\d+)$")


def parse(text):
    """({file: {line: ran}}, format); ValueError with the reason when the text is neither lcov nor a Go cover profile."""
    lines = [x.rstrip("\r") for x in text.split("\n")]
    out = {}
    if lines and lines[0].startswith("mode:"):
        spanned = 0
        for x in lines[1:]:
            if not x.strip():
                continue
            m = GO_BLOCK.match(x)
            if m is None:
                raise ValueError(f"the line {x[:60]!r} isn't a Go cover block")
            rec = out.setdefault(m.group(1), {})
            spanned += max(0, int(m.group(3)) - int(m.group(2)) + 1)
            if spanned > 1_000_000:  # each line is kept, so a forged end line would take all memory
                raise ValueError(f"the profile spans more than 1000000 lines by the block {x[:60]!r}")
            for ln in range(int(m.group(2)), int(m.group(3)) + 1):
                rec[ln] = rec.get(ln, False) or int(m.group(4)) > 0
        return out, "go cover"
    cur, seen = None, False
    for x in lines:
        if x.startswith("SF:"):
            cur, seen = out.setdefault(x[3:], {}), True
        elif x == "end_of_record":
            cur = None
        elif x.startswith("DA:") and cur is not None:
            parts = x[3:].split(",")
            try:
                ln, hits = int(parts[0]), int(parts[1])
            except (ValueError, IndexError):
                raise ValueError(f"the line {x[:60]!r} isn't DA:line,hits")
            cur[ln] = cur.get(ln, False) or hits > 0
    if not seen:
        raise ValueError("it has no SF: record and no mode: line")
    return out, "lcov"


def spans(numbers):
    """Sorted line numbers merged into 'a-b' and single 'a' spans."""
    out = []
    for ln in sorted(numbers):
        if out and ln == out[-1][1] + 1:
            out[-1][1] = ln
        else:
            out.append([ln, ln])
    return [f"{a}-{b}" if a != b else str(a) for a, b in out]


inp = read_input()["inputs"]
path, want = inp["path"], inp.get("file", "")
text = utf8_text(path)
if text is None:
    fail(f"{path} isn't UTF-8 text")
try:
    report, fmt = parse(text)
except ValueError as e:
    fail(f"{path} is no lcov or Go cover profile: {e}")
names = sorted(report)
if want:
    names = [n for n in names if n == want or n.endswith("/" + want)]
    if not names:
        fail(f"{path} has no file named {want!r}; it names {len(report)} files")
rows = []
for n in names:
    lines = report[n]
    sp = spans(ln for ln, ran in lines.items() if not ran)
    rows.append({"file": n, "instrumented": len(lines), "uncovered": sum(1 for ran in lines.values() if not ran),
                 "spans": sp[:SPANS], "spans_total": len(sp)})
emit({"path": path, "format": fmt, "file": want, "files_in_report": len(report), "files": rows[:ROWS],
      "omitted": max(0, len(rows) - ROWS)})
