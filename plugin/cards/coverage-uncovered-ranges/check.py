"""coverage-uncovered-ranges' checker: the report is read again from the snapshot, and each file row is rebuilt from it: the
instrumented and uncovered counts, and the spans, which must be exactly the lines that no record ran, merged. The file
count and the omitted count must match too."""
import re

from cardkit import fail, read_input, utf8_text

ROWS, SPANS = 300, 200
GO_BLOCK = re.compile(r"^(.*):(\d+)\.\d+,(\d+)\.\d+ \d+ (\d+)$")


def parse(text):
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
            if spanned > 1_000_000:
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
    out = []
    for ln in sorted(numbers):
        if out and ln == out[-1][1] + 1:
            out[-1][1] = ln
        else:
            out.append([ln, ln])
    return [f"{a}-{b}" if a != b else str(a) for a, b in out]


inp = read_input()
facts, path, want = inp["facts"], inp["inputs"]["path"], inp["inputs"].get("file", "")
if not isinstance(facts, dict) or not isinstance(facts.get("files"), list):
    fail("the coverage isn't an object with a files list")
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
rows = []
for n in names:
    lines = report[n]
    sp = spans(ln for ln, ran in lines.items() if not ran)
    rows.append({"file": n, "instrumented": len(lines), "uncovered": sum(1 for ran in lines.values() if not ran),
                 "spans": sp[:SPANS], "spans_total": len(sp)})
if facts.get("format") != fmt or facts.get("files_in_report") != len(report):
    fail(f"the report is {fmt} with {len(report)} files; the facts say {facts.get('format')} with "
         f"{facts.get('files_in_report')}")
if facts["files"] != rows[:ROWS] or facts.get("omitted") != max(0, len(rows) - ROWS):
    fail(f"the file rows differ from a fresh reading: first fresh {rows[:1]}, facts {facts['files'][:1]}")
