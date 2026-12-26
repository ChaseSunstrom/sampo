"""Independently check an md-section result against the requested heading or outline."""
import json

from cardkit import fail, read_input, source

CAP = 300


def headings(lines):
    """Read ATX headings outside fences. Count markers literally, including long fences."""
    fence = ""
    for line, raw in enumerate(lines, 1):
        s = raw.lstrip(" ")
        if len(raw) - len(s) > 3 or not s:
            continue
        mark = s[0]
        if mark not in "#`~":
            continue
        rest = s.lstrip(mark)
        width = len(s) - len(rest)
        if fence:
            if mark == fence[0] and width >= len(fence) and not rest.strip(" \t"):
                fence = ""
        elif mark != "#":
            if width >= 3 and (mark == "~" or "`" not in rest):
                fence = s[:width]
        elif width <= 6 and (not rest or rest[0] in " \t"):
            title = rest.rstrip(" \t")
            cut = len(title)
            while cut and title[cut - 1] == "#":
                cut -= 1
            if cut and title[cut - 1] in " \t":
                title = title[:cut]
            yield dict(line=line, level=width, title=title.strip(" \t"))


def trim(end):
    while end and not lines[end - 1].strip():
        end -= 1
    return end


def structure():
    """Assign each heading its enclosing heading and inclusive end in a single stack walk."""
    parent, ends, stack = [], [trim(len(lines))] * len(nodes), []
    for k, node in enumerate(nodes):
        while stack and nodes[stack[-1]]["level"] >= node["level"]:
            ends[stack.pop()] = trim(node["line"] - 1)
        parent.append(stack[-1] if stack else None)
        stack.append(k)
    return parent, ends


def outline():
    items = [dict(node, children=[], end_line=ends[k]) for k, node in enumerate(nodes[:CAP])]
    roots = []
    for k, item in enumerate(items):
        target = roots if parent[k] is None else items[parent[k]]["children"]
        target.append(item)
    return dict(tree=roots, count=len(nodes), truncated=len(nodes) > CAP)


def section(want):
    matches = [k for k, node in enumerate(nodes) if node["title"] == want
               and args.get("line", node["line"]) == node["line"]]
    if len(matches) != 1:
        fail("the requested heading and line must identify exactly one section")
    k = matches[0]
    start, end = nodes[k]["line"], ends[k]
    with_children = args.get("subsections", True)
    if not with_children and k + 1 < len(nodes):
        end = trim(nodes[k + 1]["line"] - 1)
    if facts.get("end_line") != end:
        fail(f"{want!r} is said to end at line {facts.get('end_line')}, but it ends at line {end}")
    chain = []
    ancestor = parent[k]
    while ancestor is not None:
        chain.append(nodes[ancestor])
        ancestor = parent[ancestor]
    children = []
    if with_children:
        for i in range(k + 1, len(nodes)):
            if nodes[i]["line"] > end or len(children) == CAP:
                break
            if parent[i] == k:
                children.append(nodes[i])
    rows = [f"{i}: {lines[i - 1]}" for i in range(start, min(start + CAP, end + 1))]
    return dict(heading=want, level=nodes[k]["level"], line=start, end_line=end, parents=chain[::-1],
                children=children, text="\n".join(rows), truncated=end - start + 1 > CAP)


inp = read_input()
facts, args = inp["facts"], inp["inputs"]
if not isinstance(facts, dict):
    fail("expected Markdown facts")
path = args["path"]
lines = source(path).replace("\r\n", "\n").split("\n")
if lines[-1] == "":
    lines.pop()
nodes = list(headings(lines))
parent, ends = structure()
want = args.get("heading", "").strip()
expected = section(want) if want else outline()
expected.update(path=path, lines=len(lines))
# Python equality alone accepts a boolean in place of a line number.
if json.dumps(facts, sort_keys=True) != json.dumps(expected, sort_keys=True):
    fail("the answer must match the requested Markdown section or heading tree, including its spans and nesting")
