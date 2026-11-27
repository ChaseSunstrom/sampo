"""T-5989: a lint for a local name that a function rebinds after a closure (a nested def or a lambda) reads it.

The closure reads whatever the name holds when it runs, not when it was made, so a rebinding later in the function
changes what the closure sees: the T-5984 shape, where train._land_trains' `mine` was rebound over the set a waiting
closure read, and the land stopped waiting for the checks it had started. Each line is fine on its own; only the
whole function shows it. `flagged(source)` returns (name, closure line, rebound line) for each such name; `scan(paths)`
says each one as `path:closure line: ...` and names a file that does not parse.

Scope, kept small on purpose: a name is a closure's free name when the closure reads it and neither binds it itself
(its parameters, or a store in its body; a deeper nested scope's own shadowing is not followed). A rebinding is a store
in the enclosing function's own scope (not inside a nested def, lambda or class) on a line after the closure's."""
import ast
import sys

SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)  # run where they stand: never a closure here


def _params(node):
    a = node.args
    names = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs}
    names.update(x.arg for x in (a.vararg, a.kwarg) if x is not None)
    return names


def _own_stores(body):
    """The names bound in one scope: every Name store, not inside a nested scope or class."""
    out, todo = [], list(body)
    while todo:
        node = todo.pop()
        if isinstance(node, SCOPES + COMPS + (ast.ClassDef,)):
            continue  # its body is another scope (a comprehension's target is its own, not the function's)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            out.append((node.id, node.lineno))
        todo.extend(ast.iter_child_nodes(node))
    return out


def _closure_reads(node):
    """The names the closure reads and does not bind itself: its free names, as far as one scope goes."""
    roots = node.body if isinstance(node.body, list) else [node.body]  # a lambda's body is one expression
    own = _params(node) | {n for n, _ in _own_stores(roots)}
    reads = {sub.id for root in roots for sub in ast.walk(root)
             if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load)}
    return reads - own


def flagged(source):
    """[(name, closure line, rebound line)] for each function in `source` where a closure reads a name the function
    rebinds on a later line. Sorted, each (name, closure) once."""
    tree = ast.parse(source)
    out = set()
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        stores = _own_stores(fn.body)
        closures = [n for n in ast.walk(fn) if isinstance(n, SCOPES) and n is not fn]
        for cl in closures:
            for name in _closure_reads(cl):
                for sname, line in stores:
                    if sname == name and line > cl.lineno:
                        out.add((name, cl.lineno, line))
    return sorted(out)


def scan(paths):
    """One line per flagged name in each file: `path:closure line: name ...`. A file that does not parse is named too."""
    lines = []
    for path in paths:
        try:
            with open(path, encoding="utf-8") as f:
                source = f.read()
            hits = flagged(source)
        except (SyntaxError, ValueError, UnicodeDecodeError, OSError) as e:  # ValueError: a NUL byte (before Python 3.12)
            lines.append(f"{path}: cannot be read: {type(e).__name__}: {e}")
            continue
        for name, closure, rebound in hits:
            lines.append(f"{path}:{closure}: {name} is read by the closure at line {closure} and rebound at line {rebound}")
    return lines


if __name__ == "__main__":
    found = scan(sys.argv[1:])
    print("\n".join(found))
    sys.exit(1 if found else 0)
