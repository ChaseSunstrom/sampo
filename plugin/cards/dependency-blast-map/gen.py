"""dep-blast: the source files that import a file, and the files that import those, out to a depth, with counts."""
import ast
import os
import posixpath
import re

from cardkit import emit, fail, read_input

JS_EXTS = (".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx")
EXTS = (".py",) + JS_EXTS
SKIP = {"node_modules", "__pycache__"}
IMPORT_JS = re.compile(r"""\b(?:from|import|require)\s*\(?\s*['"]([^'"\n]+)['"]""")

inp = read_input()["inputs"]
target = posixpath.normpath(inp["path"])
depth = inp.get("depth", 2)

texts = {}
for root, dirs, names in os.walk("."):
    dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP)
    for name in sorted(names):
        if name.endswith(EXTS):
            full = os.path.join(root, name)
            rel = os.path.relpath(full, ".").replace(os.sep, "/")
            with open(full, encoding="utf-8", errors="replace") as fh:
                texts[rel] = fh.read()
if target not in texts:
    fail(f"{target} isn't a scanned source file: it is missing, or in a hidden or skipped folder")


def mod_parts(rel):
    parts = rel[:-3].split("/")
    return parts[:-1] if parts[-1] == "__init__" else parts


py_files = {}
for rel in texts:
    if rel.endswith(".py") and mod_parts(rel):
        py_files.setdefault(tuple(mod_parts(rel)), rel)
pkg_dirs = {posixpath.dirname(rel) for rel in texts if rel.endswith("__init__.py")}


def source_key(rel):
    """The parts of a .py file from its topmost enclosing package, for src/ and lib/ layouts whose imports omit the root."""
    parts = mod_parts(rel)
    k = len(parts) - (0 if rel.endswith("__init__.py") else 1)  # the parts that name the file's folder
    while k > 0 and "/".join(parts[:k]) in pkg_dirs:
        k -= 1
    return tuple(parts[k:])


for rel in texts:  # a path from the root wins over a path from a source root
    if rel.endswith(".py") and mod_parts(rel):
        py_files.setdefault(source_key(rel), rel)


def py_edges(rel, tree):
    here = mod_parts(rel)
    pkg = here if rel.endswith("__init__.py") else here[:-1]
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            keys = [tuple(a.name.split(".")) for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = ()
            if node.level:
                up = node.level - 1
                if up > len(pkg):
                    continue
                base = tuple(pkg[:len(pkg) - up])
            full = base + (tuple(node.module.split(".")) if node.module else ())
            keys = [full] + [full + (a.name,) for a in node.names if a.name != "*"]
        else:
            continue
        text = ast.unparse(node)
        for key in keys:
            for i in range(1, len(key) + 1):
                if key[:i] in py_files:
                    out.add((node.lineno, text, py_files[key[:i]]))
    return out


def js_candidates(p):
    root, ext = posixpath.splitext(p)
    out = [p] + [p + e for e in JS_EXTS] + [p + "/index" + e for e in JS_EXTS]
    if ext in JS_EXTS:
        out += [root + e for e in JS_EXTS]
    return out


def js_edges(rel, text):
    here = posixpath.dirname(rel)
    lines = text.splitlines()
    out = set()
    for m in IMPORT_JS.finditer(text):
        spec = m.group(1)
        if not spec.startswith("."):
            continue
        p = posixpath.normpath(posixpath.join(here, spec))
        dest = next((c for c in js_candidates(p) if c in texts), None)
        if dest:
            ln = text.count("\n", 0, m.start()) + 1
            out.add((ln, lines[ln - 1].strip(), dest))
    return out


skipped = []
graph = {}
for rel, text in texts.items():
    if rel.endswith(".py"):
        try:
            tree = ast.parse(text, filename=rel)
        except SyntaxError:
            skipped.append(rel)
            continue
        graph[rel] = py_edges(rel, tree)
    else:
        graph[rel] = js_edges(rel, text)

rev = {}
for src, edges in graph.items():
    for line, text, dest in edges:
        if dest != src:
            rev.setdefault(dest, set()).add(src)

direct = sorted((src, line, text) for src, edges in graph.items()
                for line, text, dest in edges if dest == target and src != target)

dist = {}
seen = {target}
frontier = [target]
for d in range(1, depth + 1):
    nxt = []
    for f in frontier:
        for s in sorted(rev.get(f, ())):
            if s not in seen:
                seen.add(s)
                dist[s] = d
                nxt.append(s)
    frontier = nxt

module = ".".join(mod_parts(target)) if target.endswith(".py") else None
by_depth = {str(k): sum(1 for v in dist.values() if v == k) for k in range(1, depth + 1)}
emit({
    "path": target, "module": module, "depth": depth,
    "direct": [{"path": s, "line": ln, "import": t} for s, ln, t in direct],
    "dependents": [{"path": p, "depth": k} for p, k in sorted(dist.items(), key=lambda kv: (kv[1], kv[0]))],
    "counts": {"by_depth": by_depth, "total": len(dist)},
    "skipped": sorted(skipped),
})
