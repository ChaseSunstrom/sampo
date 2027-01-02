"""md-reference-links: reference-style link definitions no link uses, and full or collapsed references with no definition,
in one Markdown file. A shortcut [label] counts as a use of its definition but is never reported as a missing one, since
a bare pair of brackets is ordinary text. Footnote labels (^x) belong to md-footnotes-check and are left out here."""
import re

from cardkit import emit, fail, read_input, source, time_limit

LIST_CAP = 200  # entries of each list the facts keep (the counts are exact)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"`+[^`]*`+")
DEF = re.compile(r"^ {0,3}\[([^\]]+)\]:[ \t]*")  # a definition when a destination follows: definition()
FULL = re.compile(r"\[([^\]]+)\]\[([^\]]*)\]")
SHORT = re.compile(r"\[([^\]]+)\](?![\[(:])")


def norm(label):
    """CommonMark's label match: case-folded, runs of white space made one space."""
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


def definition(rows, i):
    """The DEF match of rows[i] when its destination is on that line or on the next one (CommonMark), else None."""
    n, line = rows[i]
    d = DEF.match(line)
    if not d or line[d.end():].strip():
        return d
    after = rows[i + 1] if i + 1 < len(rows) else None
    return d if after and after[0] == n + 1 and after[1].strip() and not DEF.match(after[1]) else None


inp = read_input()
path, files = inp["inputs"]["path"], inp["files"]
if not files:
    fail(f"{path} matches no file here: a path outside the worktree, a link or a credential file isn't read")
text = source(files[0])
defs = {}  # normalised label -> [(line, label as written)]
uses = set()
refs = []  # (line, normalised label, label as written) of each full or collapsed reference
time_limit(20, f"the scan of {path} ran past 20 s (a very long line of brackets takes it); name fewer or smaller files")
rows = visible(text)
for i, (n, line) in enumerate(rows):
    d = definition(rows, i)
    if d:
        if not d.group(1).startswith("^"):
            defs.setdefault(norm(d.group(1)), []).append((n, d.group(1)))
        continue
    for m in FULL.finditer(line):
        shown = m.group(2) or m.group(1)
        label = norm(shown)
        if not label.startswith("^"):
            uses.add(label)
            refs.append((n, label, shown))
    for m in SHORT.finditer(line):
        if not m.group(1).startswith("^"):
            uses.add(norm(m.group(1)))
unused = [{"line": ln, "label": lab} for k, entries in defs.items() if k not in uses for ln, lab in entries]
unused.sort(key=lambda e: e["line"])
missing = [{"line": ln, "label": lab} for ln, k, lab in refs if k not in defs]
emit({
    "path": path, "definitions": sum(len(v) for v in defs.values()), "references": len(refs),
    "unused_definitions": unused[:LIST_CAP], "unused_total": len(unused),
    "missing_definitions": missing[:LIST_CAP], "missing_total": len(missing),
})
