"""layering-check's checker: each upward import sits on its line in its file, its layers are the ones the paths give,
and the count of files scanned is recounted here."""
import ast
import os
import posixpath

from cardkit import fail, read_input, source

inp = read_input()
facts, layers = inp["facts"], inp["inputs"]["layers"].split(",")
if not isinstance(facts, dict) or facts.get("layers") != layers or not isinstance(facts.get("upward"), list) \
        or not isinstance(facts.get("files_scanned"), int) or isinstance(facts.get("files_scanned"), bool):
    fail("the report isn't an object with the layers, files_scanned and upward fields for these layers")
rank = {name: i for i, name in enumerate(layers)}
SOURCE = (".py", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx")


def layer_of(rel):
    """The layer a source file belongs to: the first layer folder above it, or None."""
    for part in posixpath.dirname(rel).split("/"):
        if part in rank:
            return part
    return None


scanned = set()
for root, dirs, names in os.walk("."):
    dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
    for name in names:
        rel = os.path.relpath(os.path.join(root, name), ".").replace(os.sep, "/")
        if name.endswith(SOURCE) and layer_of(rel) is not None:
            scanned.add(rel)
if facts["files_scanned"] != len(scanned):
    fail(f"the report counts {facts['files_scanned']} files under the layers; the worktree has {len(scanned)}")

for item in facts["upward"]:
    if not isinstance(item, dict):
        fail(f"upward entry {item!r:.120} isn't an object")
    rel, line, imp, frm, to = (item.get(k) for k in ("file", "line", "import", "from_layer", "to_layer"))
    if not isinstance(rel, str) or rel not in scanned:
        fail(f"{rel!r:.120} isn't a source file under a layer folder")
    if not isinstance(line, int) or isinstance(line, bool) or frm != layer_of(rel) \
            or not isinstance(to, str) or to not in rank or rank[to] >= rank[frm]:
        fail(f"{rel} line {line} is said to go from {frm} to {to}, which isn't an import further out")
    text = source(rel)
    lines = text.splitlines()
    if not 1 <= line <= len(lines):
        fail(f"{rel} has {len(lines)} lines; line {line} is outside it")
    if rel.endswith(".py"):
        here = {n.lineno: ast.unparse(n) for n in ast.walk(ast.parse(text, rel))
                if isinstance(n, (ast.Import, ast.ImportFrom))}
        ok = here.get(line) == imp
    else:
        ok = isinstance(imp, str) and imp in lines[line - 1]
    if not ok:
        fail(f"{rel} line {line} has no import of {imp!r:.120}")
