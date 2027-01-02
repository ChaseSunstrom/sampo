"""md-footnotes-check: footnote references with no definition, and footnote definitions no reference uses, in one Markdown
file. Labels match without regard to case. Fenced code blocks and code spans are left out; a footnote definition's own
text is searched for references too."""
import re

from cardkit import emit, fail, read_input, source, time_limit

LIST_CAP = 200  # entries of each list the facts keep (the counts are exact)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"`+[^`]*`+")
DEF = re.compile(r"^ {0,3}\[\^([^\]\s]+)\]:")
REF = re.compile(r"\[\^([^\]\s]+)\](?!:)")


def norm(label):
    return " ".join(label.split()).casefold()


def visible(text):
    """(line number, line) outside fenced code, with inline code spans blanked."""
    out, fence = [], None
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw[:-1] if raw.endswith("\r") else raw
        m = FENCE.match(line)
        if fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and line.strip() == m.group(1):
                fence = None
            continue
        if m:
            fence = m.group(1)
            continue
        out.append((n, CODE_SPAN.sub(lambda s: " " * len(s.group(0)), line)))
    return out


inp = read_input()
path, files = inp["inputs"]["path"], inp["files"]
if not files:
    fail(f"{path} matches no file here: a path outside the worktree, a link or a credential file isn't read")
text = source(files[0])
defs = []  # (line, label as written)
refs = []  # (line, label as written)
time_limit(20, f"the scan of {path} ran past 20 s (a very long line of brackets takes it); name fewer or smaller files")
for n, line in visible(text):
    d = DEF.match(line)
    if d:
        defs.append((n, d.group(1)))
        line = line[d.end():]
    refs.extend((n, m.group(1)) for m in REF.finditer(line))
defined = {norm(lab) for _, lab in defs}
referenced = {norm(lab) for _, lab in refs}
missing = [{"line": n, "label": lab} for n, lab in refs if norm(lab) not in defined]
unused = [{"line": n, "label": lab} for n, lab in defs if norm(lab) not in referenced]
emit({
    "path": path, "definitions": len(defs), "references": len(refs),
    "missing_definitions": missing[:LIST_CAP], "missing_total": len(missing),
    "unused_definitions": unused[:LIST_CAP], "unused_total": len(unused),
})
