"""T-5989: a lint for a local name that a function rebinds after a closure (a nested def or a lambda) reads it.

The closure reads whatever the name holds when it runs, not when it was made, so a rebinding later in the function
changes what the closure sees: the T-5984 shape, where train._land_trains' `mine` was rebound over the set a waiting
closure read, and the land stopped waiting for the checks it had started. Each line is fine on its own; only the
whole function shows it. `flagged(source)` returns (name, closure line, rebound line) for each such name; `scan(paths)`
says each one as `path:closure line: ...` and names a file that does not parse.

Scope, kept small on purpose: a name is a closure's free name when the closure reads it and neither binds it itself
(its parameters, or a store in its body; a deeper nested scope's own shadowing is not followed). A rebinding is a store
in the enclosing function's own scope on a later line or in the same repeating loop as the closure (T-7215)."""
import ast
import sys

SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)  # run where they stand: never a closure here


def _params(node):
    a = node.args
    names = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs}
    names.update(x.arg for x in (a.vararg, a.kwarg) if x is not None)
    return names


def _scope(body):
    """Index bindings and immediate closures by their outermost shared repeating loop in one pass."""
    stores, closures = {}, []
    todo = [(node, None) for node in body]
    while todo:
        node, loop = todo.pop()
        if isinstance(node, SCOPES):
            closures.append((node, loop))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            stores.setdefault(node.name, []).append((node.lineno, loop))
        if isinstance(node, SCOPES + COMPS + (ast.ClassDef,)):
            continue  # the nested body and comprehension targets belong to another scope
        if isinstance(node, (ast.For, ast.AsyncFor, ast.While)):
            # The iterable and else suite run once per loop. The target or while condition runs each pass.
            repeated = loop or node
            todo.extend((child, repeated) for child in node.body)
            todo.extend((child, loop) for child in node.orelse)
            if isinstance(node, ast.While):
                todo.append((node.test, repeated))
            else:
                todo.extend(((node.target, repeated), (node.iter, loop)))
            continue
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            stores.setdefault(node.id, []).append((node.lineno, loop))
        elif isinstance(node, ast.alias):
            name = node.asname or node.name.partition(".")[0]
            stores.setdefault(name, []).append((node.lineno, loop))
        elif isinstance(node, ast.ExceptHandler) and node.name:
            stores.setdefault(node.name, []).append((node.lineno, loop))
        todo.extend((child, loop) for child in ast.iter_child_nodes(node))
    return stores, closures


def _free(node, bound, out):
    """Adds to out the names node reads that nothing inside it binds. T-14966: a comprehension's target is its own name
    (`[b for b in briefs]` reads no outer b); a nested closure's parameters and stores are its own too."""
    if isinstance(node, ast.Name):
        if isinstance(node.ctx, ast.Load) and node.id not in bound:
            out.add(node.id)
    elif isinstance(node, COMPS):
        inner = bound | {x.id for g in node.generators for x in ast.walk(g.target) if isinstance(x, ast.Name)}
        _free(node.generators[0].iter, bound, out)  # the first iterable is read outside the comprehension
        for ch in ast.iter_child_nodes(node):
            if ch is not node.generators[0]:
                _free(ch, inner, out)
        for test in node.generators[0].ifs:
            _free(test, inner, out)
    elif isinstance(node, SCOPES):
        for ch in [*node.args.defaults, *filter(None, node.args.kw_defaults), *getattr(node, "decorator_list", ())]:
            _free(ch, bound, out)
        _free_body(node, bound, out)
    else:
        for ch in ast.iter_child_nodes(node):
            _free(ch, bound, out)


def _free_body(node, bound, out):
    roots = node.body if isinstance(node.body, list) else [node.body]  # a lambda's body is one expression
    inner = bound | _params(node) | set(_scope(roots)[0])
    for root in roots:
        _free(root, inner, out)


def _closure_reads(node):
    """The names the closure reads when it runs and does not bind itself: its free names."""
    out = set()
    _free_body(node, frozenset(), out)
    return out


def flagged(source):
    """[(name, closure line, rebound line)] for each function in `source` where a closure reads a name the function
    rebinds on a later line or a later loop iteration. Sorted, each location once."""
    tree = ast.parse(source)
    out = set()
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        stores, closures = _scope(fn.body)
        for cl, loop in closures:
            for name in _closure_reads(cl):
                for line, region in stores.get(name, ()):
                    if line > cl.lineno or (loop is not None and loop is region):
                        out.add((name, cl.lineno, line))
    return sorted(out)


RUNS_NOW = {"sorted", "min", "max", "any", "all", "sum", "map", "filter", "next", "list", "tuple", "set", "dict", "sort",
            "sub", "subn", "mutate"}  # calls that run the closure they are given before they return (or are read at once)


def late(source):
    """The reads of _late, as flagged() gives them."""
    return sorted({row[1:] for row in _late(source)})


# T-14966: the closures of train.py and cli.py that are meant to read the value of the moment, as (function, name): each was
# read on 2026-12-22. A helper of a long pass asks what is merged, ready or parked now; a brief is re-read under its id.
MEANT = {
    "train.py": {("_accept_check_child", "b"), ("_land_trains", "hand"), ("_land_trains", "landed"), ("_land_trains", "parked"),
                 ("_land_trains", "ready"), ("_run", "merged"), ("_run", "notes"), ("_run", "sub"), ("_run", "tfiles")},
    "cli.py": {("_check_affected", "limit"), ("_check_affected", "part"), ("cmd_audit", "intent_file"),
               ("cmd_audit", "intent_pointer"), ("cmd_task", "reason"), ("_own_hunks", "after"), ("_own_hunks", "start"),
               ("_task_finish_body", "b")},
}


def unmeant(path, source):
    """T-14966, the gate (test_rebound): one line for each read a closure makes of a value changed later that nobody
    marked as meant. Bind the value (`lambda x=x: …`, or another name for the later one), or add it to MEANT."""
    file = path.replace("\\", "/").rsplit("/", 1)[-1]
    meant = MEANT.get(file, ())
    return [f"{file}:{closure}: in {fn}, the closure reads {name}, which line {line} changes before it may run"
            for fn, name, closure, line in _late(source) if (fn, name) not in meant]


def _late(source):
    """[(function, name, closure line, rebound line)].
    T-14966: the flagged reads that can really see the changed value. Left out: a name bound
    once (nothing else to see), a closure handed to a call that runs it at once (RUNS_NOW), and one only called by its
    name before the change (in a loop: made anew each pass and called in that pass)."""
    tree = ast.parse(source)
    parent = {ch: n for n in ast.walk(tree) for ch in ast.iter_child_nodes(n)}
    out = set()

    def now(node):
        up = parent.get(node)
        up = parent.get(up) if isinstance(up, ast.keyword) else up
        if not isinstance(up, ast.Call) or node is up.func:
            return False
        return (up.func.id if isinstance(up.func, ast.Name) else getattr(up.func, "attr", None)) in RUNS_NOW

    def uses(fn, cl, closures):
        """The lines that call cl by its name, or None when it can run at any time (stored, returned, passed on)."""
        up = parent.get(cl)
        name = getattr(cl, "name", None)
        if name is None and isinstance(up, ast.Assign) and len(up.targets) == 1 and isinstance(up.targets[0], ast.Name):
            name = up.targets[0].id
        if name is None:
            return None
        own = set(ast.walk(cl))  # a closure that calls itself runs no later for it
        apart = {x for other, _ in closures if other is not cl for x in ast.walk(other)}  # a call from a closure runs when that one does
        loads = [x for x in ast.walk(fn) if isinstance(x, ast.Name) and x.id == name and isinstance(x.ctx, ast.Load) and x not in own]
        if any(x in apart or not (now(x) or isinstance(parent.get(x), ast.Call) and parent[x].func is x) for x in loads):
            return None
        return [x.lineno for x in loads]

    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        stores, closures = _scope(fn.body)
        given = _params(fn)
        for cl, loop in closures:
            if isinstance(cl, ast.Lambda) and now(cl):
                continue
            called = ()  # looked up once, and only for a closure with a hit
            for name in _closure_reads(cl):
                every = stores.get(name, ())
                for line, region in every:
                    again = loop is not None and loop is region
                    if not (line > cl.lineno or again) or len(every) + (name in given) == 1 and region is None:
                        continue
                    called = uses(fn, cl, closures) if called == () else called
                    if called is not None and (min(called, default=cl.lineno) >= cl.lineno if again and line <= cl.lineno
                                               else max(called, default=0) <= line and not (again and min(called, default=0) < cl.lineno)):
                        continue
                    out.add((fn.name, name, cl.lineno, line))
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
    files = [x for x in sys.argv[1:] if x != "--late"]
    if "--late" in sys.argv[1:]:  # what the gate asks: the reads nobody marked as meant
        found = []
        for file in files:
            with open(file, encoding="utf-8") as src:
                found += unmeant(file, src.read())
    else:
        found = scan(files)
    print("\n".join(found))
    sys.exit(1 if found else 0)
