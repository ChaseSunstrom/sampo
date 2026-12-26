"""diag-unused-import: delete the imports py-unused-imports lists (a name the file never loads). A from-import keeps its
used names; a block left with no statement gets 'pass'. __future__ and noqa imports stay. Compile-checked, not run."""
import ast

from cardkit import eol, fail, read_input, save, source

path = read_input()["inputs"]["path"]
text = source(path)
try:
    tree = ast.parse(text, path)
except SyntaxError as e:
    fail(f"{path} does not parse: {e.msg} at line {e.lineno}")
lines, nl = text.splitlines(keepends=True), eol(text)
used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def bound(node, alias):
    """The name an import statement binds: an alias, an import's root package (import os.path binds os), or the name."""
    if alias.asname:
        return alias.asname
    return alias.name.split(".")[0] if isinstance(node, ast.Import) else alias.name


def noqa(node):
    return any("noqa" in lines[i] for i in range(node.lineno - 1, node.end_lineno))


def alone(node):
    """Nothing else shares the statement's lines (a ';' or a leading 'try:' would be lost by a line edit)."""
    before = lines[node.lineno - 1][:node.col_offset]
    after = lines[node.end_lineno - 1][node.end_col_offset:].strip()
    return not before.strip() and (not after or after.startswith("#"))


plan, removed = {}, []  # id(statement) -> (statement, the aliases it keeps)
for node in ast.walk(tree):
    if not isinstance(node, (ast.Import, ast.ImportFrom)):
        continue
    if (isinstance(node, ast.ImportFrom) and node.module == "__future__") or noqa(node):
        continue
    gone = [a for a in node.names if a.name != "*" and bound(node, a) not in used]
    if not gone:
        continue
    if not alone(node):
        fail(f"{path} line {node.lineno} shares its line with other code: remove that import by hand")
    plan[id(node)] = (node, [a for a in node.names if a not in gone])
    removed += [bound(node, a) for a in gone]
if not removed:
    fail(f"{path} has no unused imports: nothing to delete")

dropped = {k for k, (_, keep) in plan.items() if not keep}
pass_for = set()  # the first statement of every block that would be left empty
for node in ast.walk(tree):
    for field in ("body", "orelse", "finalbody"):
        stmts = getattr(node, field, None)
        if not isinstance(node, ast.Module) and isinstance(stmts, list) and stmts \
                and all(id(s) in dropped for s in stmts):
            pass_for.add(id(stmts[0]))

edits = []
for key, (node, keep) in plan.items():
    indent = lines[node.lineno - 1][:node.col_offset]
    if not keep:
        new = [f"{indent}pass{nl}"] if key in pass_for else []
    else:
        names = ", ".join(a.name + (f" as {a.asname}" if a.asname else "") for a in keep)
        head = f"from {'.' * (node.level or 0)}{node.module or ''} import " if isinstance(node, ast.ImportFrom) else "import "
        new = [f"{indent}{head}{names}{nl}"]
    edits.append((node.lineno - 1, node.end_lineno, new))
out = list(lines)
for start, stop, new in sorted(edits, key=lambda e: e[0], reverse=True):
    out[start:stop] = new
new_text = "".join(out)
try:
    compile(new_text, path, "exec")
except SyntaxError as e:
    fail(f"deleting the imports would leave {path} not compiling (line {e.lineno}: {e.msg}): remove them by hand")
save(path, new_text)
