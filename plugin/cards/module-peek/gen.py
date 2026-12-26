"""module-peek: the named definitions and constants of a Python file, read by ast. Nothing is imported or run: a module whose
top level has side effects is read, never executed. Names are module-level or class-level only (a def's own locals are
not names here)."""
import ast
import difflib

from cardkit import emit, fail, parse, read_input, signature, source

MAX_MATCHES = 20
BODY_CAP = 200  # lines of source a body returns per match; the span still gives the true end line
VALUE_CAP = 2000  # characters of a constant's value a peek returns; value_truncated says it was cut
LITERAL_ERRORS = (ValueError, TypeError, SyntaxError, MemoryError, RecursionError)
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def split_lines(text):
    """The file's lines as ast counts them: split on newline only (str.splitlines also breaks at form feeds and more)."""
    return text[:-1].split("\n") if text.endswith("\n") else text.split("\n")


def members(body, prefix="", in_class=False):
    """[(qualname, kind, node, value node or None)] of the module's and its classes' names, in source order."""
    out = []
    for node in body:
        if isinstance(node, DEFS):
            q = prefix + node.name
            kind = "class" if isinstance(node, ast.ClassDef) else "method" if in_class else "function"
            out.append((q, kind, node, None))
            if isinstance(node, ast.ClassDef):
                out += members(node.body, q + ".", True)
        elif isinstance(node, ast.Assign):
            out += [(prefix + t.id, "constant", node, node.value) for t in node.targets if isinstance(t, ast.Name)]
        elif isinstance(node, ast.AnnAssign) and node.value is not None and isinstance(node.target, ast.Name):
            out.append((prefix + node.target.id, "constant", node, node.value))
    return out


def matches(qualname, name):
    """A dotted name is exact (Class.attr); a bare name matches its member of any class and the module."""
    return qualname == name or ("." not in name and qualname.rsplit(".", 1)[-1] == name)


def literal(node):
    try:
        return True, ast.literal_eval(node)
    except LITERAL_ERRORS:
        return False, None


def uses(tree, short):
    """How many times the file reads the short name: a Name in load context, or an attribute of that name."""
    n = 0
    for x in ast.walk(tree):
        if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load) and x.id == short:
            n += 1
        elif isinstance(x, ast.Attribute) and x.attr == short:
            n += 1
    return n


inp = read_input()["inputs"]
path, name, want_body = inp["path"], inp["name"], bool(inp.get("body", False))
text = source(path)
tree = parse(text, path)
lines = split_lines(text)
found = [m for m in members(tree.body) if matches(m[0], name)]
if not found:
    everything = [m[0] for m in members(tree.body)]
    near = difflib.get_close_matches(name, everything, n=1, cutoff=0.5)
    fail(f"{path} has no name {name!r}" + (f": did you mean {near[0]!r}?" if near else " (it has none)"))
if len(found) > MAX_MATCHES:
    fail(f"{name!r} names {len(found)} definitions in {path}; give the class and name (Class.attr)")

out = []
for q, kind, node, value in found:
    fact = {"name": q, "kind": kind, "line": node.lineno, "end_line": node.end_lineno}
    if kind == "constant":
        ok, lit = literal(value)
        fact["value_kind"] = "literal" if ok else "source"
        shown = repr(lit) if ok else ast.get_source_segment(text, value)
        if len(shown) > VALUE_CAP:
            fact["value_truncated"] = True
            shown = shown[:VALUE_CAP]
        fact["value"] = shown
    else:
        d = ast.get_docstring(node)
        fact.update({"signature": signature(node), "decorators": [ast.unparse(x) for x in node.decorator_list],
                     "doc": d.strip().splitlines()[0] if d and d.strip() else ""})
        fact["callers"] = uses(tree, q.rsplit(".", 1)[-1])
    if want_body:
        span = lines[node.lineno - 1:node.end_lineno]
        fact["body"] = "\n".join(span[:BODY_CAP])
        fact["body_truncated"] = len(span) > BODY_CAP
    out.append(fact)
emit({"path": path, "lines": len(lines), "names": out})
