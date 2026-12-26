"""T-3273: mutation-test any Sampo module, not only the guard. mutants() flips one comparison, boolean operator or int/bool
constant at a time, in every function of the module (or one, by name), made by ast. tests_for() finds the test files that
import the module; run() runs only those, at idle priority, against each mutant and lists the survivors: the flips no test
notices. mutate.py keeps the guard's rule sites and its check-function flips; this file takes any module."""
import ast
import os
import re
import shutil
import subprocess
import sys

from sampo import mutate as smutate

CMP = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE, ast.LtE: ast.Gt,
       ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
BOOL = {ast.And: ast.Or, ast.Or: ast.And}
OP_TEXT = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.In: "in",
           ast.NotIn: "not in", ast.Is: "is", ast.IsNot: "is not", ast.And: "and", ast.Or: "or"}
RUN_PY = os.path.join("plugin", "tests", "run.py")  # from the copy's root, where the mutant tree sits


def _sites(tree, func, lines=None, whole=False):
    """(node, box, key, old, new) for each flip under the functions named func (all when None), in line order: a
    comparison's operator, a boolean operator, an int or bool constant. A string or a float is never flipped. lines
    (T-5630, --since): touched functions plus changed sites outside them when no function is named. whole (T-5635): the module's
    own code too, for a script such as a card's check.py whose checks sit outside any function."""
    fns = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
           and (func is None or n.name == func)
           and (lines is None or any(x in lines for x in range((n.decorator_list or [n])[0].lineno, n.end_lineno + 1)))]
    nodes = {id(n): n for f in ([tree] if whole else fns) for n in ast.walk(f)}
    if lines and func is None and not whole:
        # A changed module constant or class-level decision is a site in its own right.
        # Keep the full set of flips in every touched function, as before.
        for n in ast.walk(tree):
            if (id(n) not in nodes and isinstance(n, (ast.Compare, ast.BoolOp, ast.Constant))
                    and any(i in lines for i in range(n.lineno, n.end_lineno + 1))):
                nodes[id(n)] = n
    out = []
    for n in nodes.values():
        if isinstance(n, ast.Compare):
            out += [(n, n.ops, i, op, CMP[type(op)]()) for i, op in enumerate(n.ops) if type(op) in CMP]
        elif isinstance(n, ast.BoolOp) and type(n.op) in BOOL:
            out.append((n, n, "op", n.op, BOOL[type(n.op)]()))
        elif isinstance(n, ast.Constant) and isinstance(n.value, int):
            v = n.value
            out.append((n, n, "value", v, (not v) if isinstance(v, bool) else v + 1))
    return sorted(out, key=lambda s: (s[0].lineno, s[0].col_offset))


def _put(box, key, val):
    if isinstance(box, list):
        box[key] = val
    else:
        setattr(box, key, val)


def _text(v):
    return OP_TEXT[type(v)] if type(v) in OP_TEXT else repr(v)


def mutants(src, func=None, changed=None, whole=False, *, decision_limit=None):
    """[{line, category: 'flip', stmt, src}]: one flip per mutant, the mutated source ready to write (unparsed, as the
    baseline copy is, so a mutant differs from the module only by its flip). func: only the functions with this name.
    changed: touched functions and changed module sites (changed_lines). whole: the entire module."""
    tree = ast.parse(src)
    src_lines = src.split("\n")
    out = []
    sites = _sites(tree, func, changed, whole)
    if decision_limit is not None:
        # T-5635: prefer actual decisions over incidental constants like a message slice.
        # Sample before unparsing to bound the number of full source copies.
        tests = {id(n) for branch in ast.walk(tree) if isinstance(branch, (ast.If, ast.While, ast.Assert, ast.IfExp))
                 for n in ast.walk(branch.test)}
        sites = smutate.sample([site for site in sites if id(site[0]) in tests] or sites, decision_limit)
    for node, box, key, old, new in sites:
        _put(box, key, new)
        mutated = ast.unparse(tree)
        _put(box, key, old)
        code = " ".join(src_lines[node.lineno - 1].split())
        out.append({"line": node.lineno, "category": "flip", "stmt": f"{_text(old)} → {_text(new)}: {code}",
                    "src": mutated})
    return out


def changed_lines(module, ref):
    """T-5630: the line numbers of module (new side) that differ from ref, by git diff -U0 (the working tree against
    ref, uncommitted included). A pure deletion can still touch its enclosing function. A removed module
    assignment has no surviving site to flip. Raises ValueError when git can't say."""
    from sampo import core
    d = os.path.dirname(os.path.abspath(module))
    if ref.startswith("-"):  # T-6816 review: a ref that is a git option (--output=PATH) would write or change git's behaviour
        raise ValueError(f"{ref!r} is not a git revision")
    try:
        out = subprocess.run(core.git_argv(d, "--literal-pathspecs", "diff", "--no-ext-diff", "--no-textconv",
                              "--no-color", "--text", "-U0", "--inter-hunk-context=0", ref, "--", os.path.abspath(module)),
                             capture_output=True, text=True, errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        raise ValueError(f"git diff against {ref} failed: {e}")
    if out.returncode != 0:
        raise ValueError(f"git diff against {ref} failed: {out.stderr.strip() or 'exit ' + str(out.returncode)}")
    lines, deletions = set(), set()
    for m in re.finditer(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", out.stdout, re.M):
        start, count = int(m.group(1)), int(m.group(2) or 1)
        if count:
            lines.update(range(start, start + count))
        else:
            deletions.add(start)
    if deletions:
        # A zero-width hunk points at the preceding unchanged line. Retain the function
        # that lost a statement without marking an unrelated constant as edited.
        with open(module, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                start = (fn.decorator_list or [fn])[0].lineno
                lines.update(i for i in range(start, fn.end_lineno + 1) if i in deletions)
    if not lines and not deletions and not _tracked(module, d):  # T-5630 review: git diff is silent on a file it doesn't track
        with open(module, encoding="utf-8", errors="replace") as f:
            lines = set(range(1, len(f.read().splitlines()) + 1))  # a new file: every line is new against ref
    return lines


def _tracked(module, d):
    try:
        return subprocess.run(["git", "-c", "core.fsmonitor=false", "--literal-pathspecs", "-C", d, "ls-files", "--error-unmatch", "--", os.path.abspath(module)],
                              capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.SubprocessError):
        raise ValueError(f"cannot check whether git tracks {module}")


def module_name(path, root):
    """The dotted name a test imports a module by: plugin/lib/sampo/replay.py under root gives sampo.replay."""
    rel = os.path.relpath(os.path.abspath(path), os.path.join(os.path.abspath(root), "lib"))
    if rel.split(os.sep)[0] == os.pardir or not rel.endswith(".py"):
        raise ValueError(f"{path}: not a module under {os.path.join(root, 'lib')}")
    return rel[:-3].replace(os.sep, ".")


def _imported(tree):
    """The dotted names a module imports: `import a.b`, `from a import b` (as a.b) and `from a.b import c`."""
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
            out.add(n.module)
            out.update(f"{n.module}.{a.name}" for a in n.names)
    return out


def tests_for(module, root):
    """The test files (test_*.py, sorted) under root/tests that import module: `import sampo.replay`, `from sampo import
    replay` or `from sampo.replay import f`. A test that reaches the module only through another module, or a subprocess,
    isn't listed; pass --tests to add it. ponytail: a name scan, not a dependency graph."""
    name = module_name(module, root)
    tests = os.path.join(root, "tests")
    try:
        files = sorted(f for f in os.listdir(tests) if f.startswith("test_") and f.endswith(".py"))
    except OSError:
        files = []
    out = []
    for f in files:
        try:
            with open(os.path.join(tests, f), encoding="utf-8") as h:
                tree = ast.parse(h.read())
        except (OSError, ValueError, SyntaxError):  # ValueError: undecodable or NUL bytes; such a file imports nothing
            continue
        if name in _imported(tree):
            out.append(f)
    return out


def test_cmd(names):
    """The runner's command for these test modules (names without .py), from the copy's root."""
    return [sys.executable, RUN_PY, *names]


def niced(cmd):
    """cmd at idle priority (nice 19), so a mutant's test run never takes the cores from the work beside it."""
    nice = shutil.which("nice")
    return [nice, "-n", "19", *cmd] if nice else list(cmd)


def run(module, rel, tree_root, dest, cmd, func=None, limit=40, timeout=300, log=None, extra=(), since=None, deadline=None):
    """Each flip of module (a path; rel is where it sits in the copy) run against cmd, niced, in a copy of tree_root under
    dest. Returns {total, tried, killed, survived: [{line, category, stmt}], stopped}. The real tree is never written; a
    hung mutant counts as killed; a failing baseline raises ValueError (see mutate.run_each).
    since (T-5630): a git ref limiting flips to touched functions and changed module sites.
    ponytail: one run of cmd per mutant; limit (--max) samples the mutants evenly, timeout kills a hung one.
    T-10462: deadline (a time.monotonic() value) stops the loop between mutants; stopped says it did."""
    with open(module, encoding="utf-8") as f:
        text = f.read()
    if func and not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == func
                        for n in ast.walk(ast.parse(text))):
        raise ValueError(f"{module} has no function {func}: a typo would pass with no mutant run")
    ms = mutants(text, func, changed_lines(module, since) if since else None)
    total, ms = len(ms), smutate.sample(ms, limit)
    killed, survived = smutate.run_each(ms, module, rel, tree_root, dest, niced(cmd), text, timeout, log, extra,
                                        deadline=deadline)
    tried = killed + len(survived)  # every mutant tried is either killed or survived
    return {"total": total, "tried": tried, "killed": killed, "survived": survived, "stopped": tried < len(ms)}
