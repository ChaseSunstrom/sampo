"""md-reference-links's checker: the definitions, uses and references are read again from the file and compared."""
import re

from cardkit import fail, read_input, source

inp = read_input()
facts, path, files = inp["facts"], inp["inputs"]["path"], inp["files"]
if not isinstance(facts, dict):
    fail("the report isn't an object")
text = source(files[0])
kept, fence = [], None
# gen.py's rules: a fence closes on a line of only its own character, at least as many as opened it, and one never closed
# runs to the end; a definition has its destination on its own line or the next one
for n, raw in enumerate(text.split("\n"), 1):
    line = raw[:-1] if raw.endswith("\r") else raw
    opens = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
    if fence is not None:
        run = line.strip()
        if opens and set(run) == {fence[0]} and len(run) >= len(fence):
            fence = None
    elif opens:
        fence = opens.group(1)
    else:
        kept.append((n, re.sub(r"`+[^`]*`+", lambda s: " " * len(s.group(0)), line)))
DEFINITION = r"^ {0,3}\[([^\]]+)\]:[ \t]*"
defined, used, refs = [], set(), []
for i, (n, line) in enumerate(kept):
    mdef = re.match(DEFINITION, line)
    if mdef and not line[mdef.end():].strip():
        after = kept[i + 1] if i + 1 < len(kept) else (0, "")
        if after[0] != n + 1 or not after[1].strip() or re.match(DEFINITION, after[1]):
            mdef = None
    if mdef:
        if not mdef.group(1).startswith("^"):
            defined.append((n, mdef.group(1)))
        continue
    for lab, text_ in [(m.group(2), m.group(1)) for m in re.finditer(r"\[([^\]]+)\]\[([^\]]*)\]", line)]:
        shown = lab or text_
        if not shown.startswith("^"):
            refs.append((n, shown))
            used.add(" ".join(shown.split()).casefold())
    for m in re.finditer(r"\[([^\]]+)\](?!\[|\(|:)", line):
        used.add(" ".join(m.group(1).split()).casefold())
keys = {" ".join(lab.split()).casefold() for _, lab in defined}
unused = sorted(({"line": n, "label": lab} for n, lab in defined
                 if " ".join(lab.split()).casefold() not in used), key=lambda e: e["line"])
missing = [{"line": n, "label": lab} for n, lab in refs if " ".join(lab.split()).casefold() not in keys]
want = {"path": path, "definitions": len(defined), "references": len(refs),
        "unused_definitions": unused[:200], "unused_total": len(unused),
        "missing_definitions": missing[:200], "missing_total": len(missing)}
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the report differs from the file in {', '.join(bad)}; the file gives "
         f"{str({k: want[k] for k in bad})[:400]}")
