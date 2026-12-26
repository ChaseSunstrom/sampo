"""split-hub: propose how to split a Python or JavaScript hub file into modules, by the names its top-level definitions share. Read only."""
import ast
import re

from cardkit import emit, fail, read_input, source

path = read_input()["inputs"]["path"]
text = source(path)
lines = text.splitlines()
IDENT = re.compile(r"[A-Za-z_$][\w$]*")
JS_DEF = re.compile(r"^(?:export\s+)?(?:default\s+)?(?:async\s+)?(function\*?|class|const|let|var)\s+([A-Za-z_$][\w$]*)")
JS_KIND = {"class": "class", "const": "variable", "let": "variable", "var": "variable"}


def py_defs():
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        fail(f"{path} does not parse as Python: {e.msg} at line {e.lineno}")
    out = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            named = [(node.name, "class" if isinstance(node, ast.ClassDef) else "function")]
        elif isinstance(node, ast.Assign):
            named = [(t.id, "variable") for t in node.targets if isinstance(t, ast.Name)]
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            named = [(node.target.id, "variable")]
        else:
            continue
        ids = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        out += [{"name": name, "kind": kind, "line": node.lineno, "end": node.end_lineno, "ids": ids}
                for name, kind in named]
    return out


def js_defs():
    starts = []
    for k, line in enumerate(lines):
        m = JS_DEF.match(line)
        if m:
            starts.append((k, m.group(1), m.group(2)))
    out = []
    for i, (k, keyword, name) in enumerate(starts):
        stop = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
        end = max(j for j in range(k, stop) if lines[j].strip()) + 1
        ids = {w for j in range(k, end) for w in IDENT.findall(lines[j])}
        out.append({"name": name, "kind": JS_KIND.get(keyword, "function"), "line": k + 1, "end": end, "ids": ids})
    return out


is_py = path.endswith(".py")
defs = py_defs() if is_py else js_defs()
names = {d["name"] for d in defs}
for d in defs:
    d["refs"] = (d["ids"] & names) - {d["name"]}

parent = list(range(len(defs)))


def root(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


for i in range(len(defs)):
    for j in range(i + 1, len(defs)):
        if defs[i]["refs"] & defs[j]["refs"]:
            parent[root(i)] = root(j)

members = {}
for i in range(len(defs)):
    members.setdefault(root(i), []).append(i)
groups = sorted(members.values(), key=lambda m: m[0])

gid = {}
for g, group in enumerate(groups, 1):
    for i in group:
        gid.setdefault(defs[i]["name"], g)

out = []
for g, group in enumerate(groups, 1):
    own = {defs[i]["name"] for i in group}
    used = set().union(*(defs[i]["refs"] for i in group))
    out.append({
        "id": g,
        "defs": [{"name": defs[i]["name"], "kind": defs[i]["kind"], "line": defs[i]["line"],
                  "end_line": defs[i]["end"]} for i in group],
        "needs": [{"name": n, "from_group": gid[n]} for n in sorted(used) if n not in own],
    })
emit({"path": path, "language": "python" if is_py else "javascript", "lines": len(lines), "groups": out})
