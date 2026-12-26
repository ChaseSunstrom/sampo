"""layering-check: every import that reaches a layer further out than its file's own layer, as facts."""
import ast
import os
import posixpath
import re

from cardkit import emit, fail, read_input

layers = read_input()["inputs"]["layers"].split(",")
if len(set(layers)) != len(layers):
    fail(f"the layers {','.join(layers)} repeat a name; list each layer once, outermost first")
rank = {name: i for i, name in enumerate(layers)}
SOURCE = (".py", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx")
JS_IMPORT = re.compile(r"""\b(?:from|import|require)\s*\(?\s*(['"])([^'"\n]+)\1""")


def layer_in(path):
    """The first folder of a slash path that is named as a layer, or None."""
    for part in path.split("/"):
        if part in rank:
            return part
    return None


def layer_of(rel):
    """The layer a source file belongs to: the first layer folder above it, or None."""
    return layer_in(posixpath.dirname(rel))


def resolve(rel, dotted):
    """The slash path of the deepest folder or module that an absolute import names, looked up from the worktree root and
    from each folder above the importer (a src/ or lib/ root). None when nothing in the tree matches."""
    parts = dotted.split(".") if dotted else []
    roots, here = [""], posixpath.dirname(rel)
    while here:
        roots.append(here)  # the worktree root first, then each folder above the importer, nearest first
        here = posixpath.dirname(here)
    for root in roots:
        for k in range(len(parts), 0, -1):
            path = posixpath.join(root, *parts[:k])
            if os.path.isdir(path) or os.path.isfile(path + ".py"):
                return path
    return None


def files():
    """Every source file in the worktree (hidden folders and node_modules skipped), as slash paths."""
    for root, dirs, names in os.walk("."):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "node_modules")
        for name in sorted(names):
            if name.endswith(SOURCE):
                yield os.path.relpath(os.path.join(root, name), ".").replace(os.sep, "/")


def python_imports(rel, text):
    """(line, import text, target layer) for each Python import that reaches a layer. An absolute import counts when the
    folder or module it names resolves in the tree, from the worktree root or a folder above the importer."""
    for node in ast.walk(ast.parse(text, rel)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found = resolve(rel, alias.name)
                if found and layer_in(found):
                    yield node.lineno, ast.unparse(node), layer_in(found)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = posixpath.dirname(rel)
                for _ in range(node.level - 1):
                    base = posixpath.dirname(base)
                target = posixpath.join(base, *(node.module.split(".") if node.module else []))
                layer = layer_in(target)
            else:
                found = resolve(rel, node.module or "")
                layer = layer_in(found) if found else None
            if layer:
                yield node.lineno, ast.unparse(node), layer


def js_imports(rel, text):
    """(line, import text, target layer) for each relative JavaScript or TypeScript import that reaches a layer."""
    for number, line in enumerate(text.splitlines(), 1):
        for match in JS_IMPORT.finditer(line):
            spec = match.group(2)
            if spec.startswith("."):
                target = posixpath.normpath(posixpath.join(posixpath.dirname(rel), spec))
                if not target.startswith(".."):
                    yield number, line.strip(), layer_in(target)


scanned = [rel for rel in files() if layer_of(rel) is not None]
if not scanned:
    fail(f"none of the layer directories {','.join(layers)} holds a source file; name the layer directories, outermost first")

found = []
for rel in scanned:
    with open(rel, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    if rel.endswith(".py"):
        try:
            hits = list(python_imports(rel, text))
        except SyntaxError as err:
            fail(f"{rel} isn't valid Python at line {err.lineno}; fix it or move it out of the layers")
    else:
        hits = list(js_imports(rel, text))
    mine = rank[layer_of(rel)]
    for line, imp, target in hits:
        if target in rank and rank[target] < mine:
            found.append({"file": rel, "line": line, "from_layer": layer_of(rel), "to_layer": target, "import": imp})

found.sort(key=lambda x: (x["file"], x["line"]))
emit({"layers": layers, "files_scanned": len(scanned), "upward": found})
