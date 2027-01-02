"""py-call-tree's checker: the tree is rebuilt here from the file's own call sites, by a separate walk, and compared."""
import ast

from cardkit import fail, read_input

MAX_NODES, CALL_CAP = 300, 80  # the same bounds as gen.py

inp = read_input()
facts, path, fn = inp["facts"], inp["inputs"]["path"], inp["inputs"]["fn"]
depth = inp["inputs"].get("depth", 2)
with open(path, encoding="utf-8") as fh:
    mod = ast.parse(fh.read(), filename=path)

scope = {}  # qualname -> node, by an explicit walk of the module (classes and functions only)


def index(body, prefix):
    for st in body:
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            q = prefix + st.name
            scope.setdefault(q, st)
            index(st.body, q + ".")
        else:
            for sub in ast.iter_child_nodes(st):
                if isinstance(sub, ast.stmt):
                    index([sub], prefix)


index(mod.body, "")


def calls_in(fnode):
    found = []
    for st in fnode.body:
        for n in ast.walk(st):
            if isinstance(n, ast.Call) and not inside_def(fnode, n):
                found.append(n)
    return sorted(found, key=lambda c: (c.lineno, c.col_offset))


def inside_def(fnode, call):
    """True when the call sits in a def or class nested under fnode."""
    for st in fnode.body:
        for n in ast.walk(st):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n is not fnode:
                if any(c is call for c in ast.walk(n)):
                    return True
    return False


def owner_chain(q):
    """q itself, then its enclosing functions, then the module: the scopes a bare name in q sees."""
    parts = q.split(".")
    chain = [".".join(parts[:i]) for i in range(len(parts), 0, -1)]
    return [s for s in chain if isinstance(scope.get(s), (ast.FunctionDef, ast.AsyncFunctionDef))] + [""]


def target_of(call, q):
    f = call.func
    if isinstance(f, ast.Name):
        for s in owner_chain(q):
            cand = f"{s}.{f.id}" if s else f.id
            if cand in scope:
                return cand
        return None
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
        head, parent = f.value.id, q.rpartition(".")[0]
        if head in ("self", "cls") and isinstance(scope.get(parent), ast.ClassDef):
            cand = f"{parent}.{f.attr}"
        elif isinstance(scope.get(head), ast.ClassDef):
            cand = f"{head}.{f.attr}"
        else:
            return None
        return cand if cand in scope else None
    return None


count = [0, False]


def expand(q, left, path_so_far):
    out = []
    for call in calls_in(scope[q]):
        if count[0] >= MAX_NODES:
            count[1] = True
            break
        count[0] += 1
        text = ast.unparse(call.func)
        text = text if len(text) <= CALL_CAP else text[:CALL_CAP - 3] + "..."
        node = {"line": call.lineno, "call": text, "kind": "external", "target": None, "cut": False, "children": []}
        tgt = target_of(call, q)
        if tgt is not None:
            node["target"] = tgt
            if isinstance(scope[tgt], ast.ClassDef):
                node["kind"] = "class"
            elif tgt in path_so_far:
                node["kind"] = "recursive"
            else:
                node["kind"] = "internal"
                if left > 1:
                    node["children"] = expand(tgt, left - 1, path_so_far + [tgt])
                else:
                    node["cut"] = bool(calls_in(scope[tgt]))
        out.append(node)
    return out


if fn not in scope or not isinstance(scope[fn], (ast.FunctionDef, ast.AsyncFunctionDef)):
    fail(f"the report names {fn!r}, which {path} doesn't define as a function")
want = {"path": path, "root": fn, "line": scope[fn].lineno, "depth": depth,
        "kind": "method" if "." in fn else "function", "children": expand(fn, depth, [fn])}
want["nodes"], want["truncated"] = count[0], count[1]
if not isinstance(facts, dict):
    fail("the report isn't an object")
bad = sorted(k for k in want if facts.get(k) != want[k])
if bad:
    fail(f"the tree differs from {path} in {', '.join(bad)}; the file gives {str({k: want[k] for k in bad})[:400]}")
