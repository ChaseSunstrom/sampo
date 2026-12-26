"""split-hub's checker: recounts the top-level definitions from the file's own text, then checks that the proposal lists
each one exactly once at its real lines, and that each group's needs are exactly the names its definitions use from
other groups."""
import ast
import re

from cardkit import fail, read_input, source

inp = read_input()
facts, path = inp["facts"], inp["inputs"]["path"]
text = source(path)
lines = text.splitlines()
IDENT = re.compile(r"[A-Za-z_$][\w$]*")
JS_DEF = re.compile(r"^(?:export\s+)?(?:default\s+)?(?:async\s+)?(function\*?|class|const|let|var)\s+([A-Za-z_$][\w$]*)")

if not isinstance(facts, dict) or not isinstance(facts.get("groups"), list):
    fail("the proposal isn't an object with a groups list")
if facts.get("path") != path or facts.get("lines") != len(lines):
    fail(f"the proposal says {facts.get('path')!r} has {facts.get('lines')} lines; {path} has {len(lines)}")

found = []  # (name, first line, last line, identifiers in those lines)
if path.endswith(".py"):
    tree = ast.parse(text)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            got = [node.name]
        elif isinstance(node, ast.Assign):
            got = [t.id for t in node.targets if isinstance(t, ast.Name)]
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            got = [node.target.id]
        else:
            continue
        ids = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        found += [(name, node.lineno, node.end_lineno, ids) for name in got]
else:
    starts = []
    for k, line in enumerate(lines):
        m = JS_DEF.match(line)
        if m:
            starts.append((k, m.group(2)))
    for i, (k, name) in enumerate(starts):
        stop = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
        end = max(j for j in range(k, stop) if lines[j].strip()) + 1
        ids = {w for j in range(k, end) for w in IDENT.findall(lines[j])}
        found.append((name, k + 1, end, ids))

all_names = {f[0] for f in found}
info = {(name, line): (end, (ids & all_names) - {name}) for name, line, end, ids in found}

seen = {}
owner = {}
for g in facts["groups"]:
    if not isinstance(g, dict) or not isinstance(g.get("id"), int) or not isinstance(g.get("defs"), list):
        fail(f"group {g!r:.120} has no id or no defs list")
    for d in g["defs"]:
        name, line, end = (d.get(k) if isinstance(d, dict) else None for k in ("name", "line", "end_line"))
        if not isinstance(name, str) or not isinstance(line, int) or (name, line) not in info:
            fail(f"group {g['id']} lists {d!r:.120}, where the file defines no such top-level name at that line")
        if (name, line) in seen:
            fail(f"{name} at line {line} is in group {seen[(name, line)]} and in group {g['id']}")
        if end != info[(name, line)][0]:
            fail(f"{name} is said to end at line {end}; its definition ends at line {info[(name, line)][0]}")
        seen[(name, line)] = g["id"]
        owner[name] = min(owner.get(name, g["id"]), g["id"])

for name, line in sorted(info):
    if (name, line) not in seen:
        fail(f"the proposal leaves out {name}, defined at line {line}")

for g in facts["groups"]:
    own = {d["name"] for d in g["defs"]}
    used = set().union(*(info[(d["name"], d["line"])][1] for d in g["defs"]))
    want = {(n, owner[n]) for n in used if n not in own and n in owner}
    got_list = g.get("needs")
    if not isinstance(got_list, list):
        fail(f"group {g['id']} has no needs list")
    got = set()
    for x in got_list:
        n = x.get("name") if isinstance(x, dict) else None
        src = x.get("from_group") if isinstance(x, dict) else None
        if not isinstance(n, str) or not isinstance(src, int):
            fail(f"group {g['id']} has a need {x!r:.120} with no name or from_group")
        got.add((n, src))
    for n, src in sorted(want - got):
        fail(f"group {g['id']} uses {n} from group {src} but doesn't list it in needs")
    for n, src in sorted(got - want):
        fail(f"group {g['id']} lists a need for {n} from group {src}, which its definitions don't use from elsewhere")
