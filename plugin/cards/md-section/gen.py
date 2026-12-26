"""md-section: one Markdown heading's section as numbered lines, with its span, parent headings and direct subsections;
with no heading, the whole heading tree with each span. A heading inside a fenced code block doesn't count. A section
runs to the next heading of its level or higher (of any level with subsections off), its trailing blank lines left out."""
import difflib
import re

from cardkit import emit, fail, read_input, source

HEADING = re.compile(r"^ {0,3}(#{1,6})(?=$|[ \t])")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
SECTION_CAP = 300  # numbered lines of one section a call returns
TREE_CAP = 300  # headings of the tree a call returns


def lines_of(text):
    """The file's lines, split on \\n as grep and an editor count them (CRLF endings dropped)."""
    out = text.replace("\r\n", "\n").split("\n")
    if out and out[-1] == "":
        out.pop()
    return out


def headings(lines):
    """[(0-based line, level, title)] of the headings outside fenced code blocks; a title has no # marks."""
    out, fence = [], None
    for i, ln in enumerate(lines):
        match = FENCE.match(ln)
        if match:
            marker, info = match.groups()
            if fence:
                if marker.startswith(fence) and not info.strip(" \t"):
                    fence = None
            elif marker[0] == "~" or "`" not in info:
                fence = marker
            continue
        if not fence and (m := HEADING.match(ln)):
            title = ln[m.end():].strip(" \t")
            before = title.rstrip("#")
            if not before or before.endswith((" ", "\t")):
                title = before.rstrip(" \t")
            out.append((i, len(m.group(1)), title))
    return out


def trimmed(lines, start, stop):
    """stop, moved back over the blank lines above it (the heading itself always stays)."""
    while stop > start + 1 and not lines[stop - 1].strip():
        stop -= 1
    return stop


def end_of(heads, k, n, subsections=True):
    """0-based index one past heads[k]'s section: the next heading of its level or higher (any level when subsections
    is off), or the end of the file (n)."""
    level = heads[k][1]
    for index in range(k + 1, len(heads)):
        if not subsections or heads[index][1] <= level:
            return heads[index][0]
    return n


def node(i, lvl, title):
    return {"line": i + 1, "level": lvl, "title": title}


def parents(heads, k):
    """The headings above heads[k] that contain it, outermost first."""
    chain, level = [], heads[k][1]
    for i, lvl, title in reversed(heads[:k]):
        if lvl < level:
            chain.append(node(i, lvl, title))
            level = lvl
    return chain[::-1]


def direct(inside, level):
    """The headings inside a section (its level is level) that sit directly under it, not under another of them."""
    out, stack = [], [level]
    for i, lvl, title in inside:
        while stack[-1] >= lvl:
            stack.pop()
        if len(stack) == 1:
            out.append(node(i, lvl, title))
            if len(out) == TREE_CAP:
                break
        stack.append(lvl)
    return out


def tree(heads, lines):
    """The nested heading tree of the first TREE_CAP headings, each with its line span."""
    root = {"children": []}
    stack = [(0, root)]
    for k, (i, lvl, title) in enumerate(heads[:TREE_CAP]):
        while stack[-1][0] >= lvl:
            stack.pop()
        item = dict(node(i, lvl, title), end_line=trimmed(lines, i, end_of(heads, k, len(lines))), children=[])
        stack[-1][1]["children"].append(item)
        stack.append((lvl, item))
    return root["children"]


inp = read_input()["inputs"]
path = inp["path"]
want = (inp.get("heading") or "").strip()
lines = lines_of(source(path))
heads = headings(lines)

if not want:
    emit({"path": path, "lines": len(lines), "count": len(heads), "tree": tree(heads, lines),
          "truncated": len(heads) > TREE_CAP})
else:
    same = [k for k, (_, _, t) in enumerate(heads) if t == want]
    if not same:
        near = difflib.get_close_matches(want, [t for _, _, t in heads], n=1, cutoff=0.0)
        fail(f"{path} has no heading {want!r}" + (f": did you mean {near[0]!r}?" if near else " (it has none)"))
    ks = [k for k in same if inp.get("line") is None or heads[k][0] + 1 == inp["line"]]
    if not ks:
        fail(f"{path} has no heading {want!r} at line {inp['line']}: it is at line(s) "
             + ", ".join(str(heads[k][0] + 1) for k in same))
    if len(ks) > 1:
        fail(f"{path} has {len(ks)} headings {want!r} at lines " + ", ".join(str(heads[k][0] + 1) for k in ks)
             + ": give line=N to name one")
    k = ks[0]
    start, level = heads[k][0], heads[k][1]
    stop = trimmed(lines, start, end_of(heads, k, len(lines), inp.get("subsections", True)))
    inside = (h for h in heads if start < h[0] < stop)
    emit({"path": path, "lines": len(lines), "heading": heads[k][2], "level": level, "line": start + 1,
          "end_line": stop, "parents": parents(heads, k), "children": direct(inside, level),
          "text": "\n".join(f"{i + 1}: {lines[i]}" for i in range(start, min(stop, start + SECTION_CAP))),
          "truncated": stop - start > SECTION_CAP})
