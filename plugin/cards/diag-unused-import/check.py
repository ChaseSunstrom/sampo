"""diag-unused-import's checker: only the file changed; the names it loads are the same; it removed only imports the file
never loaded (not __future__, not noqa); and no unused import it should have removed is left."""
import ast
from collections import Counter

from cardkit import fail, orig, parse, read_input, source

inp = read_input()
path = inp["inputs"]["path"]
if inp["changed"] != [path] or inp["created"]:
    fail(f"the card changed {inp['changed'] + inp['created']}, not just {path}")
old, new = orig(inp, path), source(path)
t_old = parse(old, path)
t_new = parse(new, path, "after the card")


def loads(tree):
    return {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def imports(tree, lines):
    """One record per imported name: its key, the name it binds, and whether the card may delete it."""
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        keep = (isinstance(node, ast.ImportFrom) and node.module == "__future__") or \
            any("noqa" in lines[i] for i in range(node.lineno - 1, node.end_lineno))
        for a in node.names:
            if a.name == "*":
                continue
            name = a.asname or (a.name.split(".")[0] if isinstance(node, ast.Import) else a.name)
            key = (getattr(node, "module", None), getattr(node, "level", 0), a.name, a.asname, name)
            out.append({"key": key, "bound": name, "removable": not keep})
    return out


used_old, used_new = loads(t_old), loads(t_new)
if used_old != used_new:
    fail(f"the names the file loads changed: {sorted(used_old ^ used_new)[:5]}")
old_imp, new_imp = imports(t_old, old.splitlines()), imports(t_new, new.splitlines())
old_c, new_c = Counter(i["key"] for i in old_imp), Counter(i["key"] for i in new_imp)
if new_c - old_c:
    fail(f"the card added an import: {sorted((new_c - old_c))[0]}")
for key in old_c - new_c:
    info = next(i for i in old_imp if i["key"] == key)
    if not info["removable"]:
        fail(f"removed {info['bound']!r}, which must stay (a __future__ import or one marked noqa)")
    if info["bound"] in used_old:
        fail(f"removed {info['bound']!r}, which the file uses")
for i in new_imp:
    if i["removable"] and i["bound"] not in used_new:
        fail(f"{i['bound']!r} is still unused: the card should have removed it")
