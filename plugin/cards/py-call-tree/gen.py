"""py-call-tree: the calls one Python function or method makes, and the calls of those it reaches in the same file, depth-limited."""
import ast

from cardkit import defs, emit, fail, find, parse, read_input, source

MAX_NODES = 300  # call nodes a tree keeps; past it the tree stops and says truncated
CALL_CAP = 80  # characters of a call's text
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)

inp = read_input()
path, fn = inp["inputs"]["path"], inp["inputs"]["fn"]
depth = inp["inputs"].get("depth", 2)
if not path.endswith((".py", ".pyi")):
    fail(f"{path} isn't a Python file: py-call-tree reads .py and .pyi files only")
tree = parse(source(path), path)
root = find(tree, fn, path, kinds=FUNCS)
table = {}  # qualname -> its def or class node, the first one when a name is defined twice
for q, node, _ in defs(tree):
    table.setdefault(q, node)


def text_of(node):
    s = ast.unparse(node)
    return s if len(s) <= CALL_CAP else s[:CALL_CAP - 3] + "..."


def own_calls(fnode):
    """The calls a function makes itself, in source order: not those in a def or class nested inside it."""
    out, stack = [], list(fnode.body)
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(n, ast.Call):
            out.append(n)
        stack.extend(ast.iter_child_nodes(n))
    return sorted(out, key=lambda c: (c.lineno, c.col_offset))


def scopes_of(q):
    """The scopes a bare name inside q can see, innermost first: q itself (its nested defs), the enclosing functions,
    then the module (a class body is not a scope its methods can see)."""
    parts = q.split(".")
    out = [".".join(parts[:i]) for i in range(len(parts), 0, -1) if isinstance(table.get(".".join(parts[:i])), FUNCS)]
    return out + [""]


def resolve(call, q):
    """The qualname of the same-file def or class a call names, or None when the file does not define it."""
    f = call.func
    if isinstance(f, ast.Name):
        for s in scopes_of(q):
            cand = (s + "." if s else "") + f.id
            if cand in table:
                return cand
        return None
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
        base = f.value.id
        if base in ("self", "cls"):  # a method of the class q is a method of
            parent = q.rsplit(".", 1)[0] if "." in q else ""
            cand = parent + "." + f.attr if isinstance(table.get(parent), ast.ClassDef) else None
        elif isinstance(table.get(base), ast.ClassDef):  # Class.method, named in the file
            cand = base + "." + f.attr
        else:
            return None
        return cand if cand in table else None
    return None


budget = {"nodes": 0, "truncated": False}


def build(q, fnode, left, stack):
    """The children of one function's calls: left levels of calls still to show below it."""
    children = []
    for c in own_calls(fnode):
        if budget["nodes"] >= MAX_NODES:
            budget["truncated"] = True
            break
        budget["nodes"] += 1
        node = {"line": c.lineno, "call": text_of(c.func), "kind": "external", "target": None, "cut": False,
                "children": []}
        target = resolve(c, q)
        if target is not None:
            t = table[target]
            node["target"] = target
            if isinstance(t, ast.ClassDef):
                node["kind"] = "class"
            elif target in stack:
                node["kind"] = "recursive"
            else:
                node["kind"] = "internal"
                if left > 1:
                    node["children"] = build(target, t, left - 1, stack + [target])
                else:
                    node["cut"] = bool(own_calls(t))  # more calls lie below, not shown
        children.append(node)
    return children


rq = fn  # find() matched this qualname exactly
kids = build(rq, root, depth, [rq])
emit({"path": path, "root": rq, "line": root.lineno, "depth": depth,
      "kind": "method" if "." in rq else "function", "children": kids,
      "nodes": budget["nodes"], "truncated": budget["truncated"]})
