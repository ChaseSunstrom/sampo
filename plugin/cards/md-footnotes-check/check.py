"""md-footnotes-check's checker: the footnote definitions and references are read again from the file and compared."""
import re

from cardkit import fail, read_input, source

inp = read_input()
facts, path, files = inp["facts"], inp["inputs"]["path"], inp["files"]
if not isinstance(facts, dict):
    fail("the report isn't an object")
text = source(files[0])
defs, refs, fence = [], [], None
# gen.py's rules: a fence closes on a line of only its own character, at least as many as opened it, and one never closed
# runs to the end; a code span opens and closes on any run of backticks
for n, raw in enumerate(text.split("\n"), 1):
    line = raw[:-1] if raw.endswith("\r") else raw
    opens = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
    if fence is not None:
        run = line.strip()
        if opens and set(run) == {fence[0]} and len(run) >= len(fence):
            fence = None
        continue
    if opens:
        fence = opens.group(1)
        continue
    line = re.sub(r"`+[^`]*`+", lambda s: " " * len(s.group(0)), line)
    head = re.match(r"^ {0,3}\[\^([^\]\s]+)\]:", line)
    if head:
        defs.append((n, head.group(1)))
        line = line[head.end():]
    refs += [(n, m.group(1)) for m in re.finditer(r"\[\^([^\]\s]+)\](?!:)", line)]
key = lambda s: " ".join(s.split()).casefold()  # noqa: E731
have, used = {key(x) for _, x in defs}, {key(x) for _, x in refs}
want = {
    "path": path, "definitions": len(defs), "references": len(refs),
    "missing_definitions": [{"line": n, "label": x} for n, x in refs if key(x) not in have][:200],
    "missing_total": sum(1 for _, x in refs if key(x) not in have),
    "unused_definitions": [{"line": n, "label": x} for n, x in defs if key(x) not in used][:200],
    "unused_total": sum(1 for _, x in defs if key(x) not in used),
}
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the report differs from the file in {', '.join(bad)}; the file gives "
         f"{str({k: want[k] for k in bad})[:400]}")
