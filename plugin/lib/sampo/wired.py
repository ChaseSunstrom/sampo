"""T-5016 (a slice of T-4322): `sampo wired` lists the shipped capabilities nothing reaches: each public function (and cmd_
handler) in plugin/lib/sampo that no verb and no hook leads to, as file:line rows. outcomes.census counts runs, so it can't see
a function no verb reaches; this is a static ast scan, and it never runs anything.

The graph. A node is one top-level def or class of a sampo module, or a module's own top-level statements (`<module>`: dispatch
tables, registries, decorators). A node's references are the names its body uses: a name of its own module's defs, a name a
`from sampo.x import f` bound, a module attribute (`x.f` for `from sampo import x`, `import sampo.x`, `sampo.x.f`), and a
string pair as in `lazy("sampo.x", "cmd_y")` (a Call whose first two arguments are a sampo module and a name). Referring to a
module reaches its `<module>` node (importing runs it). The default path (T-12261): the seeds are cli.main, every statement of a
hook or bin script and of plugin/lib's other python files (fmguard), the python strings of shell scripts, and a module's
`if __name__ == "__main__":` block; cli.main reaches only the verbs a default path runs (DEFAULT_VERBS, and any verb a hook or
monitor names). A reachable detached observer can also reach the worker called by its switch.
Whatever those seeds reach is wired. A function reached only through a verb or action outside the
default path is opt-in, even if no prompt names the verb. A function nothing reaches is none. The rows are the functions no
default path reaches (opt-in or none). Tests are never read: a function only a test calls is still a row. opt_in_gaps refuses
a FEATURE close that adds an opt-in or a none function (dead code) unless the brief marks it `opt-in: module.name — reason`.
It also checks a new declarative verb by its NAME, even if the command uses an existing handler.

A row says who refers to it: no caller at all, or only other unwired code (`called only by …`, the first few).

Verbs (T-5236). A verb is a top-level-or-nested add("name", ...) call in cli.py, and a row when no default path names it:
`sampo VERB` or `fm VERB` (or an alias) in a plugin hook or monitor, a pane mod's hooks (mods/*/hooks), or a string in code a
default path reaches. A rule instruction or a skill, agent, command or macro naming it makes it opt-in. A passing mention in rule
prose, a help or description string, a docstring, MASTER.md and docs/ don't count.
A verb row is its add() call's line, kind "verb", with no callers.

Known gaps, so a row is a lead and not a verdict: a call by getattr with a built name (a dispatch on "cmd_" + word), a method
called on an instance (a class counts as one node: its methods' references go with it once the class is named), and a function
reached only through another process (a script a verb writes and runs). A function wired that way shows as a row when it is
not; one a name table reaches by a bare string is never in the graph."""
import ast
import copy
import hashlib
import itertools
import os
import re
import sys
from collections import Counter

from sampo import core as c

SRC = "plugin/lib/sampo"
MODULE = "<module>"
MAX_BYTES = 5_000_000   # a file bigger than this is not read
SHOW = 400              # rows the plain listing prints (--json has them all)
CALLERS = 3             # callers named on a row
DEFAULT_DIRS = ("hooks", "monitors")  # plugin folders a default path reads (a monitor runs on its own)
PROMPT_DIRS = ("rules", "skills", "agents", "commands", "macros")  # folders a prompt reads: a verb a model is told to run is opt-in
# the verbs a default path runs: verb -> the actions of a verb that takes several (`sampo lane accept`) that a default path
# takes; None: the whole verb. A verb a hook or monitor names is a default verb too (see _scan).
DEFAULT_VERBS = {"run": None, "lane": ("accept", "land", "train", "brief", "start")}
OPT_IN_LINE = re.compile(r"^\s*(?:[-*]\s*)?opt-in:\s*`?([\w.]+)`?\s*(?:—|--|:|-)\s*(\S.*?)\s*$", re.M)  # a brief's opt-in reason
_LIB_FILE = re.compile(r"plugin/lib/sampo/(\w+)\.py")
HELP_KEYS = ("help", "description", "epilog")  # --help text: a verb's help line is not a path that runs it
# `sampo VERB` or `fm VERB`: the verb word, as a default path writes it (a longer word or a sampo-ui name is not one)
_NAMED = re.compile(r"\b(?:sampo|fm)[ \t]+([A-Za-z0-9_][A-Za-z0-9_-]*)")
# Rules mix instructions with prose. Track negation to the next clause boundary
# without rescanning a whole line for every command. Other prompt directories
# still treat any named command as an opt-in reference.
# A comma alone may introduce an aside ("Never, even here, use ..."). Leave a following
# connective in the input since "then" and "finally" can also introduce a bare command.
_RULE_COMMAND = re.compile(
    r"(?m)(?P<reset>[.;!?\n]|(?i:\b(?:but|instead)\b)|,(?=[ \t]*(?i:then|finally|and|or)\b))|"
    r"(?P<negative>(?i:\b(?:not|never|don't|don’t)\b))|"
    r"(?P<before_then>[ \t](?=(?i:then)\b))|"
    r"(?:^(?:[ \t]*(?:[-*>]|\d+[.)]))?|&&|\|\||[→$]|(?<=;)|(?=`)|"
    r"(?i:\b(?:run|use|call|invoke|execute|try|then|finally)\b[:,]?))"
    r"[ \t]*`?(?P<command>" + _NAMED.pattern + ")"
    r"(?P<description>`?[ \t]+(?i:(?:command[ \t]+)?(?:is|was|has|does))\b)?")


_SHIM = re.compile(r'"""Old import path, [^"\n]*?\(T-2742\): the module is (sampo\.\w+)\."""\n'  # the shape of tests/test_rename_aliases.py
                   r'import sys\nimport \1\nsys\.modules\[__name__\] = sys\.modules\["\1"\]\n')


def _real_shim(tree):
    """T-14218: True when the whole file is the old-path alias (the source _read2 kept), not one whose docstring says so."""
    return bool(_SHIM.fullmatch(getattr(tree, "_wired_source", "")))


def _read2(path):
    """(tree, reason): reason is "" when the file is simply absent, else why a present file was not read."""
    if os.path.islink(path):
        return None, "symlink"
    if not os.path.isfile(path):
        return None, ""
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return None, "too large"
        with open(path, encoding="utf-8", errors="replace") as fh:
            source = fh.read()
        tree = ast.parse(source, path)
        tree._wired_source = source  # the second pass must see this read, even if a file changes
        return tree, ""
    except (SyntaxError, ValueError) as e:
        return None, f"syntax error ({type(e).__name__})"
    except (RecursionError, MemoryError, OSError) as e:
        return None, type(e).__name__


def _read(path):
    return _read2(path)[0]


# a python snippet in a string or shell script: `from sampo import x; x.f(`, `from sampo.x import f`, `sampo.x.f(`
# T-5312: `import(x)` is an import too. T-6601: the tail is the whole list, `(a, b as c)` or `a, b as c` on one line
_IMP_MOD = re.compile(r"from\s+sampo\s+import\s*(\([^)]*\)|(?:\\\n|[^\n;])*)")
_IMP_NAME = re.compile(r"from\s+sampo\.(\w+)\s+import\s*(\([^)]*\)|(?:\\\n|[^\n;])*)")
_IMP_ITEM = re.compile(r"\s*\(?\s*(\w+)(?:\s+as\s+(\w+))?")
_DOTTED = re.compile(r"\bsampo\.(\w+)\.(\w+)")


def _import_items(tail):
    """(name, alias) for each name in an import list; an item that isn't a name (a comment, a bare paren) is skipped."""
    return [m.groups() for m in (_IMP_ITEM.match(p) for p in tail.replace("\\\n", " ").split(",")) if m]


def text_refs(g, text, dotted=True):
    """Nodes a python snippet inside a string or shell script refers to (regex, since it is not parsed)."""
    out = set()

    def hit(mod, name):
        if mod in g.mods:
            out.add((mod, MODULE))
            got = g.resolve(mod, name) if name else None
            if got:
                out.add(got)

    for mm in _IMP_MOD.finditer(text):
        for mod, alias in _import_items(mm.group(1)):
            hit(mod, None)
            for call in re.finditer(r"\b" + re.escape(alias or mod) + r"\.(\w+)", text):
                hit(mod, call.group(1))
    for mm in _IMP_NAME.finditer(text):
        for name, _alias in _import_items(mm.group(2)):
            hit(mm.group(1), name)
    for mm in _DOTTED.finditer(text) if dotted else ():
        hit(mm.group(1), mm.group(2))
    return out


def _stmts(body):
    """The module's statements with the bodies of its top-level if/try/with blocks opened (a def under `if X:` is still a def)."""
    for s in body:
        if isinstance(s, (ast.If, ast.Try, ast.With)) and not _main_block(s):
            for part in ("body", "orelse", "finalbody"):
                yield from _stmts(getattr(s, part, []))
            for h in getattr(s, "handlers", []):
                yield from _stmts(h.body)
        else:
            yield s


def _main_block(s):
    t = s.test if isinstance(s, ast.If) else None
    return (isinstance(t, ast.Compare) and isinstance(t.left, ast.Name) and t.left.id == "__name__"
            and any(isinstance(x, ast.Constant) and x.value == "__main__" for x in t.comparators))


def _verbs(tree):
    """(name, aliases, call) for each top-level verb registration in cli.py."""
    out = []
    for n in ast.walk(tree):
        if _verb_of(n) is not None:
            al = next((k.value for k in n.keywords if k.arg == "aliases"), None)
            aliases = [e.value for e in getattr(al, "elts", ()) if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            out.append((n.args[0].value, aliases, n))
    return out


def _walk_text(folder):
    """The text of each file under `folder`, at any depth (a link, or a file too big to read, is left out)."""
    for dirpath, dirs, files in os.walk(folder):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(dirpath, f)
            if os.path.islink(p) or not os.path.isfile(p) or os.path.getsize(p) > MAX_BYTES:
                continue
            try:
                with open(p, encoding="utf-8", errors="replace") as fh:
                    yield fh.read()
            except OSError:
                pass


def _default_texts(plugin):
    """The text a default path reads: plugin's hooks and monitors, and each pane mod's hooks (mods/*/hooks beside plugin/)."""
    for d in DEFAULT_DIRS:
        yield from _walk_text(os.path.join(plugin, d))
    mods = os.path.join(os.path.dirname(plugin), "mods")
    for mod in sorted(os.listdir(mods)) if os.path.isdir(mods) else ():
        yield from _walk_text(os.path.join(mods, mod, "hooks"))


def _prompt_texts(plugin):
    """The text a prompt reads, which no default path runs: plugin's rules, skills (playbooks too), agents, commands, macros."""
    for d in PROMPT_DIRS:
        for text in _walk_text(os.path.join(plugin, d)):
            if d == "rules":
                negative = False
                start = 0
                for match in _RULE_COMMAND.finditer(text):
                    if match["reset"] or match["negative"]:
                        negative = bool(match["negative"])
                        start = match.end()
                    elif match["before_then"]:
                        # A completed instruction can end without a comma. Keep
                        # "do not then use" and "do not ... and then use" negative.
                        if negative:
                            clause = text[start:match.start()].strip()
                            negative = not clause or bool(re.search(r"(?i)\b(?:and|or|nor)$", clause))
                        start = match.end()
                    elif not negative and not match["description"]:
                        yield match["command"]
            else:
                yield text


def _scheduled(trees):
    """Literal argv heads in night.jobs, plus fits.due's READ_ONLY table. Never call the scheduler."""
    night = trees.get("night")
    jobs = next((s for s in night.body if isinstance(s, ast.FunctionDef) and s.name == "jobs"), None) if night else None
    if not jobs:
        return set()
    entries, due = [], False
    pending = list(jobs.body)
    while pending:
        n = pending.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        pending.extend(ast.iter_child_nodes(n))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name):
            call = n.func.value.id, n.func.attr
            if call == ("out", "append") and len(n.args) == 1:
                entries.append(n.args[0])
            elif call == ("fits", "due"):
                due = True
        elif isinstance(n, ast.Assign) and len(n.targets) == 1:
            target, value = n.targets[0], n.value
            if isinstance(target, ast.Tuple) and isinstance(value, ast.Tuple):
                pairs = zip(target.elts, value.elts)
            else:
                pairs = [(target, value)]
            for t, v in pairs:
                if isinstance(t, ast.Name) and t.id == "out" and isinstance(v, ast.List):
                    entries.extend(v.elts)
        elif isinstance(n, ast.Return) and isinstance(n.value, ast.List):
            entries.extend(n.value.elts)
    names = set()
    for entry in entries:
        if not isinstance(entry, ast.Tuple) or len(entry.elts) != 3:
            continue
        argv = entry.elts[1]
        if isinstance(argv, ast.BinOp) and isinstance(argv.op, ast.Add):
            argv = argv.left
        if isinstance(argv, (ast.List, ast.Tuple)) and argv.elts and isinstance(argv.elts[0], ast.Constant):
            if isinstance(argv.elts[0].value, str):
                names.add(argv.elts[0].value)
    if due and "fits" in trees:
        for n in trees["fits"].body:
            if (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "READ_ONLY" for t in n.targets)
                    and isinstance(n.value, (ast.Tuple, ast.List))):
                names.update(a.value for a in n.value.elts if isinstance(a, ast.Constant) and isinstance(a.value, str))
    return names


def _automatic_names(trees, hooks, shells, entries):
    named = _named(itertools.chain(hooks, shells)) | _scheduled(trees)
    if "cli" in trees:
        # A duplicate registration must not lend one handler another's alias.
        seen, ambiguous = set(), set()
        for name, aliases, _ in entries:
            for value in (name, *aliases):
                if value in seen:
                    ambiguous.add(value)
                seen.add(value)
        unique = named - ambiguous
        named.update(n for n, aliases, _ in entries if n not in ambiguous and unique.intersection(aliases))
    return named


def _help_name(t):
    """A name that holds help text: START_HERE, _LAYOUT_HELP, task_help (a table of help lines)."""
    return isinstance(t, ast.Name) and (t.id == "START_HERE" or "help" in t.id.lower())


def _extend_children(todo, node):
    """Append children in field order for the lexical walks. Skip contexts with no names or calls."""
    kind = type(node)
    if kind is ast.Attribute:
        todo.append(node.value)
    elif kind is ast.Call:
        todo.append(node.func)
        todo.extend(node.args)
        todo.extend(node.keywords)
    elif kind is ast.Expr or kind is ast.keyword:
        todo.append(node.value)
    elif kind is ast.Assign:
        todo.extend(node.targets)
        todo.append(node.value)
    elif kind is ast.Compare:
        todo.append(node.left)
        todo.extend(node.comparators)
    elif kind is ast.If:
        todo.append(node.test)
        todo.extend(node.body)
        todo.extend(node.orelse)
    elif kind is ast.BinOp:
        todo.append(node.left)
        todo.append(node.right)
    elif kind is ast.Subscript:
        todo.append(node.value)
        todo.append(node.slice)
    elif kind is ast.List or kind is ast.Tuple or kind is ast.Set:
        todo.extend(node.elts)
    elif kind is ast.Return:
        if node.value is not None:
            todo.append(node.value)
    else:
        todo.extend(ast.iter_child_nodes(node))


def _code_texts(bodies):
    """Command strings in reachable code. Prune help and bare literals as we go instead
    of marking their subtrees and then walking every reachable node a second time."""
    for body in bodies:
        todo = list(body)
        while todo:
            n = todo.pop()
            if isinstance(n, ast.Constant):
                if isinstance(n.value, str):
                    yield n.value
            elif isinstance(n, ast.Name):
                continue
            elif isinstance(n, ast.keyword) and n.arg in HELP_KEYS:
                continue
            elif isinstance(n, ast.Assign) and any(_help_name(t) for t in n.targets):
                todo.extend(n.targets)  # only the right-hand side is help text
            elif isinstance(n, (ast.List, ast.Tuple, ast.Call)) and (who := _identities(n)):
                todo.extend(x for x in ast.iter_child_nodes(n) if x not in who)
            elif not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)):
                _extend_children(todo, n)


def _identities(n):
    """T-13964: the strings of an argv that give git an author ("user.name", NAME; user.name=NAME; --author=NAME): a name, so
    "fm demo" there runs no verb."""
    row = n.args if isinstance(n, ast.Call) else n.elts
    said = [x.value if isinstance(x, ast.Constant) and isinstance(x.value, str) else "" for x in row]
    return [x for i, x in enumerate(row) if i and said[i - 1] in ("user.name", "user.email", "--author")
            or said[i].startswith(("user.name=", "user.email=", "--author="))]


def _named(texts):
    """The verb words a sampo or fm command names in these texts."""
    out = set()
    for t in texts:
        out.update(m.group(1) for m in _NAMED.finditer(t))
    return out


_SCOPE = (ast.FunctionDef, ast.AsyncFunctionDef)


def _own_imports(stmts):
    """The import statements that bind in one namespace: those under `stmts`, not inside a def's body (source order)."""
    out, todo = [], [s for s in stmts if not isinstance(s, _SCOPE)]
    while todo:
        n = todo.pop()
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            out.append(n)
        # Import statements can only occur in statement blocks. Handlers,
        # match cases and class bodies can contain them, expressions cannot.
        for field in ("body", "orelse", "finalbody", "handlers", "cases"):
            block = getattr(n, field, None)
            if isinstance(block, list):
                todo.extend(ch for ch in block if not isinstance(ch, _SCOPE))
    return sorted(out, key=lambda n: (n.lineno, n.col_offset))


_COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def _params_and_locals(fn):
    """The names a def or lambda binds as its own: its parameters, every name it stores to, and the defs and classes it
    declares (nested scopes excluded; a comprehension's targets bind inside it, so they are not its locals)."""
    a = fn.args
    out = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs}
    out.update(x.arg for x in (a.vararg, a.kwarg) if x)
    todo = [fn.body] if isinstance(fn, ast.Lambda) else list(fn.body)
    while todo:
        n = todo.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(n.name)
            continue
        if isinstance(n, ast.Lambda):
            continue
        if isinstance(n, _COMPS):  # only the element, the iterables and the conditions bind out here
            todo.extend([n.key, n.value] if isinstance(n, ast.DictComp) else [n.elt])
            for g in n.generators:
                todo.extend([g.iter, *g.ifs])
            continue
        if isinstance(n, ast.Name):
            if isinstance(n.ctx, ast.Store):
                out.add(n.id)
        elif not isinstance(n, ast.Constant):
            _extend_children(todo, n)
    return out


def _bind_import(n, mods, names, mod_of):
    """Records the alias one import statement binds: a sampo module (`mods`) or a name from one (`names`)."""
    if isinstance(n, ast.Import):
        for a in n.names:
            if a.asname:
                mods[a.asname] = a.name
            else:
                mods[a.name.split(".")[0]] = a.name.split(".")[0]
    elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
        for a in n.names:
            dotted = f"{n.module}.{a.name}"
            if mod_of(dotted) or dotted == "sampo":
                mods[a.asname or a.name] = dotted
            elif mod_of(n.module):
                names[a.asname or a.name] = (mod_of(n.module), a.name)


def _arg_binds(tree, mods, names, mod_of, scopes):
    """{def name: {parameter: [dotted module, ...]}}: the modules the calls in this file pass into a module-level def's
    parameter, positionally or by keyword, read in each caller's scope (cmd_works hands its `worksgrow` to _gallery_cmd)."""
    defs = {s.name: s for s in tree.body if isinstance(s, _SCOPE)}
    out = {}
    for n, m_, _nm in _walk_scoped([tree], mods, names, mod_of, scopes, calls_only=True):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in defs):
            continue
        fn = defs[n.func.id]
        params = [x.arg for x in fn.args.posonlyargs + fn.args.args]
        pairs = list(zip(params, n.args)) + [(k.arg, k.value) for k in n.keywords if k.arg]
        for param, a in pairs:
            if isinstance(a, ast.Name) and a.id in m_:
                got = out.setdefault(fn.name, {}).setdefault(param, [])  # T-13964: a second call's module is kept too
                if m_[a.id] not in got:
                    got.append(m_[a.id])
    return out


def _bind_variants(binds):
    """T-13964: the {def name: {parameter: dotted module}} dicts to walk, one per position: the k-th module each parameter's
    calls pass (the last one when a parameter has fewer), so every module a call passes into a parameter is followed."""
    width = max((len(mods) for d in binds.values() for mods in d.values()), default=1)
    return [{f: {p: mods[min(k, len(mods) - 1)] for p, mods in d.items()} for f, d in binds.items()} for k in range(width)]


def _scope_aliases(n, mods, names, mod_of, binds, scopes):
    """The aliases a def or lambda's namespace binds, from its enclosing one's: a parameter or local shadows the aliases
    outside it, a parameter a call in the file passes a module into binds that module, and the def's own imports bind."""
    m_, nm = dict(mods), dict(names)
    # The argument pass and the edge pass see the same AST. Only syntactic facts can be reused:
    # aliases themselves depend on the caller and on what the argument pass discovered.
    if n not in scopes:
        scopes[n] = _params_and_locals(n), _own_imports(n.body) if isinstance(n, _SCOPE) else ()
    locals_, imports = scopes[n]
    for local in locals_:
        m_.pop(local, None)
        nm.pop(local, None)
    if isinstance(n, _SCOPE):
        for param, dotted in (binds or {}).get(n.name, {}).items():
            m_[param] = dotted
            nm.pop(param, None)
        for imp in imports:
            _bind_import(imp, m_, nm, mod_of)
    return m_, nm


def _walk_scoped(roots, mods, names, mod_of, scopes, binds=None, *, calls_only=False):
    """(node, mods, names) for references under `roots`, each with the aliases its namespace binds: the file's module-level
    ones, plus the imports of each enclosing def (a nested def sees its enclosing def's imports, as Python does). A def's
    decorators, defaults and annotations, and a lambda's defaults, run in the enclosing namespace: only the body is inside."""
    # Save aliases once per lexical scope instead of allocating a tuple
    # for every syntax node twice. Each sibling list keeps its former LIFO
    # order. The first caller to bind a parameter must not change.
    wanted = ast.Call if calls_only else (ast.Name, ast.Attribute, ast.Call, ast.Constant, ast.Import, ast.ImportFrom)
    scoped = _SCOPE + (ast.Lambda,)
    stack = [(list(roots), mods, names)]
    while stack:
        todo, m_, nm = stack[-1]
        if not todo:
            stack.pop()
            continue
        n = todo.pop()
        if isinstance(n, wanted):
            yield n, m_, nm
        if isinstance(n, (ast.Name, ast.Constant)):
            continue
        if not isinstance(n, scoped):
            _extend_children(todo, n)
            continue
        body = n.body if isinstance(n.body, list) else [n.body]
        inside = {id(b) for b in body}
        inner_m, inner_nm = _scope_aliases(n, m_, nm, mod_of, binds, scopes)
        todo.extend(ch for ch in ast.iter_child_nodes(n) if id(ch) not in inside)
        stack.append((list(body), inner_m, inner_nm))


class Graph:
    def __init__(self, tree_of, names, *, reuse=None, observer_cli=None):
        self.observer_cli = reuse.observer_cli if reuse else observer_cli
        self.trees = tree_of        # module name -> ast
        self.mods = set(names)      # sampo module names
        self.defs = {}              # (module, name) -> (line, node)
        self.top = {}               # module -> its non-def statements (the <module> node's body)
        self.mains = {}             # module -> statements under `if __name__ == "__main__":`
        self.mod_alias = {}         # file key -> {alias: dotted module}
        self.name_alias = {}        # file key -> {alias: (module, name)}
        self.arg_mods = {}          # file key -> {def name: {parameter: dotted module}} from the calls that pass a module (see _arg_binds)
        self._edges = {}
        self._sources = {}  # module -> immutable text while compiling the whole graph
        self._main_refs = set()
        self._pending = {}  # close checks need edges only for modules reached from a seed
        self._scopes = {}  # per graph only, never shared across scans
        # Both views of one census use the very same ASTs except for the modules where
        # _default_trees cut verbs or actions. No state survives into the next scan.
        shared = set()
        if reuse is not None and self.mods == reuse.mods:
            shared = {m for m, tree in tree_of.items() if reuse.trees.get(m) is tree}
            self.defs.update((key, value) for key, value in reuse.defs.items() if key[0] in shared)
            for field in ("top", "mains", "mod_alias", "name_alias", "arg_mods"):
                prior = getattr(reuse, field)
                getattr(self, field).update((m, prior[m]) for m in shared if m in prior)
        for m, tree in tree_of.items():
            if m not in shared:
                self._index(m, tree)
        # Even identical callers can resolve differently when a target appears or a
        # re-export changes in a cut module. In that case, compute every edge afresh.
        if (shared and self.defs.keys() == reuse.defs.keys()
                and all(self.name_alias[m] == reuse.name_alias.get(m) for m in tree_of)):
            self._edges.update((k, v) for k, v in reuse._edges.items() if k[0] in shared)

    def _module(self, dotted):
        """The sampo module a dotted name is, or None: `sampo.x` -> x."""
        if dotted.startswith("sampo.") and dotted[6:] in self.mods:
            return dotted[6:]
        return None

    def bind(self, key, tree):
        """Record the aliases the module-level imports of this file bind. A def's own imports bind in its scope (see refs):
        T-12491, a function-local `as` alias must not rebind the name another function reads. A parameter is a module only
        where a call in this file passes one in (see _arg_binds), never because some other scope imports its name."""
        mods, names = self.mod_alias.setdefault(key, {}), self.name_alias.setdefault(key, {})
        for n in _own_imports(tree.body):
            _bind_import(n, mods, names, self._module)
        self.arg_mods[key] = _arg_binds(tree, mods, names, self._module, self._scopes)

    def _index(self, m, tree):
        self.bind(m, tree)
        rest = []
        for s in _stmts(tree.body):
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.defs[(m, s.name)] = (s.lineno, s)
            elif isinstance(s, ast.If) and _main_block(s):
                self.mains.setdefault(m, []).extend(s.body)
            else:
                rest.append(s)
        self.top[m] = rest

    def resolve(self, m, name, depth=0):
        """The def a name in module m's namespace is, following a re-export (`from sampo.core import X` in m)."""
        if (m, name) in self.defs:
            return (m, name)
        got = self.name_alias.get(m, {}).get(name)
        if got and depth < 4:
            return self.resolve(got[0], got[1], depth + 1)
        return None

    def _observer(self, node):
        """Follow a detached fm verb --flag into just its flag branch. The original parser still
        declares flags for opt-in verbs removed from the default view. Never seed the entire verb."""
        words = node.args[OBSERVERS[node.func.attr]:]  # the verb and its flags; the first flag names the branch
        if (self.observer_cli is None or ("core", node.func.attr) not in self.defs
                or len(words) < 2 or node.keywords or any(isinstance(a, ast.Starred) for a in node.args)
                or not all(isinstance(a, ast.Constant) and isinstance(a.value, str) for a in words)):
            return set()
        verb, flag, *more = (a.value for a in words)
        if not all(re.fullmatch(r"--[a-z][a-z0-9-]*", x) for x in (flag, *more)):
            return set()
        cli, registrations = self.observer_cli
        calls = [call for name, aliases, call in registrations if verb in (name, *aliases)]
        if len(calls) != 1 or len(calls[0].args) < 2:
            return set()
        call = calls[0]
        handler = call.args[1]
        if isinstance(handler, ast.Call) and isinstance(handler.func, ast.Name) and handler.func.id == "_terse" and handler.args:
            handler = handler.args[0]
        if not (isinstance(handler, ast.Call) and isinstance(handler.func, ast.Name) and handler.func.id == "lazy"
                and len(handler.args) == 2 and all(isinstance(a, ast.Constant) and isinstance(a.value, str) for a in handler.args)):
            return set()
        mod = self._module(handler.args[0].value)
        target = self.defs.get((mod, handler.args[1].value))
        if not target or not _store_true(cli, call, flag):
            return set()
        if target[1] in _SCOPE:  # a compact row from another module: recover only this detached observer
            functions = {s.name: s for s in _stmts(ast.parse(self._sources[mod]).body) if isinstance(s, _SCOPE)}
            target = target[0], functions[handler.args[1].value]
        if not isinstance(target[1], _SCOPE):
            return set()
        attr = flag[2:].replace("-", "_")
        guard = ast.parse(f"getattr(args, {attr!r}, False)", mode="eval").body
        for branch in target[1].body:
            if isinstance(branch, ast.If) and ast.dump(branch.test) == ast.dump(guard):
                # Both production observers start with a local call (possibly assigned).
                # A normal graph edge handles cycles and preserves the worker's own scope.
                # A second flag may choose between two of them: `a(p) if getattr(args, "say", False) else b(p)`.
                start = branch.body[0]
                work = start.value if isinstance(start, (ast.Expr, ast.Assign, ast.Return)) else None
                calls = [work.body, work.orelse] if more and isinstance(work, ast.IfExp) else [work]
                return {(mod, x.func.id) for x in calls if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)
                        and (mod, x.func.id) in self.defs and x.func.id not in _params_and_locals(target[1])}
        return set()

    def refs(self, key, body):
        """The graph nodes the AST nodes `body` refer to, from the file `key`'s namespace (module m = key when it is one)."""
        out = set()
        for binds in _bind_variants(self.arg_mods.get(key, {})):  # T-13964: each module a call passes into a parameter
            self._refs_under(key, body, binds, out)
        return out

    def _refs_under(self, key, body, binds, out):
        """refs() for one variant of the parameter bindings: adds to out."""
        mods0, names0 = self.mod_alias.get(key, {}), self.name_alias.get(key, {})
        m = key if key in self.mods else None

        def module(dotted):
            mm = self._module(dotted)
            if mm:
                out.add((mm, MODULE))
            return mm

        for root in body:
            for n, mods, names in _walk_scoped([root], mods0, names0, self._module, self._scopes, binds):  # each node with its scope's aliases
                if isinstance(n, ast.Name):
                    if m and (m, n.id) in self.defs:
                        out.add((m, n.id))
                    if n.id in names:
                        mm, nm = names[n.id]
                        out.add((mm, MODULE))
                        hit = self.resolve(mm, nm)
                        if hit:
                            out.add(hit)
                    if n.id in mods:
                        module(mods[n.id])
                elif isinstance(n, ast.Attribute):
                    parts, v = [n.attr], n.value
                    while isinstance(v, ast.Attribute):
                        parts.append(v.attr)
                        v = v.value
                    root_dotted = None
                    if isinstance(v, ast.Name) and v.id in mods:
                        root_dotted = mods[v.id]
                    elif (isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "__import__"
                          and v.args and isinstance(v.args[0], ast.Constant) and isinstance(v.args[0].value, str)):
                        root_dotted = v.args[0].value.split(".")[0]  # __import__("sampo.x") returns `sampo`: .x.f follows
                    if root_dotted:
                        chain = root_dotted.split(".") + parts[::-1]  # sampo, x, f ...
                        for k in range(1, len(chain)):
                            mm = module(".".join(chain[:k]))
                            if mm:
                                hit = self.resolve(mm, chain[k])
                                if hit:
                                    out.add(hit)
                elif isinstance(n, ast.Constant):
                    if isinstance(n.value, str) and "from sampo" in n.value:
                        out |= text_refs(self, n.value, dotted=False)
                elif isinstance(n, ast.Call):
                    if (isinstance(n.func, ast.Attribute) and n.func.attr in OBSERVERS
                            and isinstance(n.func.value, ast.Name) and mods.get(n.func.value.id) == "sampo.core"):
                        out.update(self._observer(n))
                    if (isinstance(n.func, ast.Name) and n.func.id == "getattr" and len(n.args) >= 2
                            and isinstance(n.args[0], ast.Name) and n.args[0].id in mods):
                        mm = module(mods[n.args[0].id])  # getattr(mod, built_name): any public def may be the one
                        if mm and not isinstance(n.args[1], ast.Constant):
                            out.update(k for k in self.defs if k[0] == mm and not k[1].startswith("_"))
                    lits = [a.value for a in n.args[:2] if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                    if lits and len(n.args) >= 1 and isinstance(n.args[0], ast.Constant):
                        mm = module(lits[0])
                        if mm and len(lits) == 2:
                            hit = self.resolve(mm, lits[1])
                            if hit:
                                out.add(hit)
                        elif mm and len(n.args) > 1:  # lazy("sampo.instr", "cmd_" + name): every def with that prefix
                            b = n.args[1]
                            pre = b.left.value if (isinstance(b, ast.BinOp) and isinstance(b.op, ast.Add)
                                                   and isinstance(b.left, ast.Constant)
                                                   and isinstance(b.left.value, str)) else ""
                            if pre:
                                out.update(k for k in self.defs if k[0] == mm and k[1].startswith(pre))
                elif isinstance(n, (ast.Import, ast.ImportFrom)):
                    for a in n.names:  # importing runs the module, wired or not by name use
                        if isinstance(n, ast.Import):
                            module(a.name)
                        elif n.module and not n.level:
                            module(f"{n.module}.{a.name}") or module(n.module)
        return out

    def node_refs(self, key):
        if key not in self._edges:
            m, name = key
            body = self.top.get(m, []) if name == MODULE else [self.defs[key][1]]
            self._edges[key] = self.refs(m, body)
        return self._edges[key]


def _names(src):
    return sorted(f[:-3] for f in os.listdir(src) if f.endswith(".py") and f != "__init__.py"
                  and not os.path.isdir(os.path.join(src, f)))


def _not_python(path):
    """True for a script whose shebang names another interpreter (a sh entry beside the python hooks): not a parse failure."""
    try:
        with open(path, "rb") as fh:
            first = fh.readline(200)
    except OSError:
        return False
    return first.startswith(b"#!") and b"python" not in first


def _skip(skipped, path, plugin, reason, seed):
    rel = os.path.relpath(path, os.path.dirname(plugin)).replace(os.sep, "/")
    skipped.append({"file": rel, "reason": reason, "seed": seed})


def _scripts(plugin, skipped):
    """(key, tree) of each hook and bin script, each python file in plugin/lib outside the sampo package (fmguard; the fmX
    shims name a module and nothing else, so they only mark it reached), site/*.py beside plugin/, and plugin/templates python."""
    out = []
    root = os.path.dirname(plugin)

    def take(key, path, seed=True):
        if _not_python(path):
            return None
        tree, why = _read2(path)
        if tree is not None:
            out.append((key, tree))
        elif why:
            _skip(skipped, path, plugin, why, seed)
        return tree

    for folder in ("hooks", "bin"):
        d = os.path.join(plugin, folder)
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else ():
            if "." not in f:
                take(f"{folder}/{f}", os.path.join(d, f))
    d = os.path.join(plugin, "lib")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else ():
        if f.endswith(".py"):
            tree, why = _read2(os.path.join(d, f))
            if tree is None:
                if why:
                    _skip(skipped, os.path.join(d, f), plugin, why, True)
            elif not _real_shim(tree):  # T-14218: a docstring that says "Old import path" is not a shim
                out.append((f"lib/{f}", tree))
    d = os.path.join(root, "site")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else ():
        if f.endswith(".py"):
            take(f"site/{f}", os.path.join(d, f), seed=False)
    for dirpath, dirs, files in os.walk(os.path.join(plugin, "templates")):
        dirs.sort()
        for f in sorted(files):
            if f.endswith(".py"):
                take(f"templates/{os.path.relpath(os.path.join(dirpath, f), plugin)}", os.path.join(dirpath, f), seed=False)
    return out


def _shell_texts(plugin):
    """The text of each shell script at the repo root and in plugin/ (their `python3 -c '...'` strings seed the library)."""
    root = os.path.dirname(plugin)
    for d in (root, plugin):
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else ():
            p = os.path.join(d, f)
            if f.endswith(".sh") and os.path.isfile(p) and not os.path.islink(p) and os.path.getsize(p) < MAX_BYTES:
                try:
                    with open(p, encoding="utf-8", errors="replace") as fh:
                        yield fh.read()
                except OSError:
                    pass


def fatal(skipped):
    """True when a skipped file means the graph can't be trusted: cli.py, or any seed script."""
    return any(s["seed"] or s["file"].endswith("lib/sampo/cli.py") for s in skipped)


def scan(plugin):
    """The unwired public functions (see scan_full), rows only."""
    return scan_full(plugin)[0]


OBSERVERS = {"schedule_observer": 3, "spawn_observer": 1}  # core's two ways to start `fm VERB --flag` detached: the arguments before VERB


def _verb_of(n):
    """The top-level add() wrapper or a literal registration on its parser sp, never a task or lane subcommand."""
    if isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
        f = n.func
        if ((isinstance(f, ast.Name) and f.id == "add")
                or (isinstance(f, ast.Attribute) and f.attr == "add_parser"
                    and isinstance(f.value, ast.Name) and f.value.id == "sp")):
            return n.args[0].value
    return None


def _store_true(cli, call, flag):
    """Require an adjacent declaration on the same parser variable, stopping at rebinding or control flow."""
    for fn in cli.body:
        if not isinstance(fn, _SCOPE):
            continue
        parser = None
        for stmt in fn.body:
            if (isinstance(stmt, ast.Assign) and stmt.value is call and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Name)):
                parser = stmt.targets[0].id
            elif parser is not None:
                if not (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call)):
                    break
                arg = stmt.value
                if (isinstance(arg.func, ast.Attribute) and arg.func.attr == "add_argument"
                        and isinstance(arg.func.value, ast.Name) and arg.func.value.id == parser
                        and len(arg.args) == 1 and isinstance(arg.args[0], ast.Constant) and arg.args[0].value == flag):
                    return (all(k.arg not in (None, "dest") for k in arg.keywords) and
                            any(k.arg == "action" and isinstance(k.value, ast.Constant)
                                and k.value.value == "store_true" for k in arg.keywords))
    return False


def _handler(call):
    """(module, function) an add() call hands its work to: lazy("sampo.x", "f") or a bare f in cli.py; else None."""
    h = call.args[1] if len(call.args) > 1 else None
    if isinstance(h, ast.Name):
        return ("cli", h.id)
    if (isinstance(h, ast.Call) and len(h.args) == 2
            and all(isinstance(a, ast.Constant) and isinstance(a.value, str) for a in h.args)
            and h.args[0].value.startswith("sampo.")):
        return (h.args[0].value[6:], h.args[1].value)
    return None


def _action_names(test):
    """The `args.action` words an `if` test names (`args.action == "max"`, `args.action in ("a", "b")`), or None."""
    if not (isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.left, ast.Attribute)
            and test.left.attr == "action" and isinstance(test.left.value, ast.Name) and test.left.value.id == "args"):
        return None
    comp = test.comparators[0]
    if isinstance(test.ops[0], (ast.Eq, ast.NotEq)) and isinstance(comp, ast.Constant):
        return {comp.value}
    if (isinstance(test.ops[0], (ast.In, ast.NotIn)) and isinstance(comp, (ast.Tuple, ast.List, ast.Set))
            and all(isinstance(e, ast.Constant) for e in comp.elts)):
        return {e.value for e in comp.elts}
    return None


def _registered_handlers(registrations, declared):
    """Only one-to-one literal registrations can share a wiring request with their handler."""
    pairs = [(name, fn) for (name, _, _, _), fn in declared]
    for name, _, call in registrations:
        h = call.args[1] if len(call.args) > 1 else None
        lazy = (isinstance(h, ast.Call) and isinstance(h.func, ast.Name) and h.func.id == "lazy"
                and not h.keywords)
        pairs.append((name, _handler(call) if lazy or isinstance(h, ast.Name) else None))
    names = Counter(name for name, _ in pairs)
    targets = Counter(fn for _, fn in pairs)
    return {fn: name for name, fn in pairs if fn and names[name] == targets[fn] == 1}


def _action_guard(test, actions):
    """T-12332: the test a default action can evaluate, and the actions that can make it true or false.
    Unknown flags allow either result. Keep calls before a failing action check, never its short-circuited tail."""
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        value, yes, no = _action_guard(test.operand, actions)
        if value is not test.operand:
            test = copy.copy(test)
            test.operand = value
        return test, no, yes
    if not isinstance(test, ast.BoolOp):
        names = _action_names(test)
        if names is None:
            return test, actions, actions
        if isinstance(test.ops[0], (ast.NotEq, ast.NotIn)):
            return test, actions - names, actions & names
        return test, actions & names, actions - names
    both = isinstance(test.op, ast.And)
    remaining, stopped, terms = actions, set(), []
    for term in test.values:
        value, yes, no = _action_guard(term, remaining)
        terms.append(value)
        # AND evaluates the next operand only on true, OR only on false.
        remaining = yes if both else no
        stopped.update(no if both else yes)
        if not remaining:
            break
    if terms != test.values:
        if len(terms) == 1:
            test = terms[0]
        else:
            test = copy.copy(test)
            test.values = terms
    return (test, remaining, stopped) if both else (test, stopped, remaining)


def _keep_actions(body, actions):
    """Cut top-level action branches no default action takes, keeping the reachable test and else."""
    out = []
    for s in body:
        if not isinstance(s, ast.If):
            out.append(s)
            continue
        test, possible, remaining = _action_guard(s.test, set(actions))
        # Only actions that can fail this guard can reach the following elif or else.
        branches = _keep_actions(s.orelse, remaining) if remaining else []
        if not possible:
            if isinstance(s.test, (ast.BoolOp, ast.UnaryOp)):
                out.append(ast.copy_location(ast.Expr(value=test), s.test))
            out.extend(branches)
        else:
            if branches != s.orelse or test is not s.test:
                s = copy.copy(s)
                s.test = test
                s.orelse = branches
            out.append(s)
    return out


def _project(node, removed, actions):
    """Copy only parents of a removed CLI registration or action. The full graph still uses the original AST."""
    if node in removed:
        return ast.copy_location(ast.Constant(value=None), node)
    if not removed and node not in actions and not isinstance(node, (ast.Module, ast.If, ast.Try, ast.With, ast.ExceptHandler)):
        return node  # outside cli only the containers opened by _stmts can contain a handler

    result = node
    for key, field in ast.iter_fields(node):
        if isinstance(field, list):
            changed = [_project(item, removed, actions) if isinstance(item, ast.AST) else item for item in field]
            if key == "body" and node in actions:
                changed = _keep_actions(changed, actions[node])
            if changed == field:
                continue
        elif isinstance(field, ast.AST):
            changed = _project(field, removed, actions)
            if changed is field:
                continue
        else:
            continue
        if result is node:
            result = copy.copy(node)
        setattr(result, key, changed)
    return result


def _default_trees(trees, default, registrations):
    """Both graphs must see the same source, even if an editor changes a file during the scan."""
    removed, cut = set(), {}
    for name, _, call in registrations:
        if name not in default:
            removed.add(call)
        elif default[name] is not None and (handler := _handler(call)):
            cut[handler] = default[name]
    out = dict(trees)
    for m in ({"cli"} | {m for m, _fn in cut}) & set(trees):
        tree = trees[m]
        actions = {s: cut[m, s.name] for s in _stmts(tree.body)
                   if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)) and (m, s.name) in cut}
        out[m] = _project(tree, removed if m == "cli" else (), actions)
    return out


def _declaration(tree, rel):
    from sampo import verbs
    name, _, _, (module, fn), aliases = verbs._check(rel, verbs._fields(tree))
    line = next(node.lineno for node in tree.body if isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "NAME")
    return (name, aliases, line, rel), (module.removeprefix("sampo."), fn)


def _declared(plugin, skipped):
    """T-10731 verb files. Only read their literals, never import code from the checkout under review."""
    from sampo import verbs
    folder = os.path.join(plugin, "lib", "sampo", "verbs")
    if os.path.islink(folder):
        _skip(skipped, folder, plugin, "symlink", True)
        return
    try:
        paths = verbs._files(folder)
    except verbs.VerbError:
        _skip(skipped, folder, plugin, "invalid verb folder", True)
        return
    for path in paths:
        tree, why = _read2(path)
        if tree:
            try:
                yield _declaration(tree, f"{SRC}/verbs/{os.path.basename(path)}")
                continue
            except verbs.VerbError:
                why = "invalid verb declaration"
        _skip(skipped, path, plugin, why or "missing declaration", True)


def _seeds(g, scripts, shells, handlers):
    """cli.main, each hook and bin script, the python strings in shell scripts, and each module's main block."""
    seeds = g._main_refs | {fn for fn in handlers if fn in g.defs}
    if ("cli", "main") in g.defs:
        seeds.add(("cli", "main"))
    for key, tree in scripts:
        g.bind(key, tree)
        seeds |= g.refs(key, tree.body)
    for text in shells:
        seeds |= text_refs(g, text)
    for m, body in g.mains.items():
        seeds |= g.refs(m, body)
    return seeds


def _reach(g, scripts, shells, handlers=()):
    """Which verbs are in g decides what a verb reaches (see _default_trees)."""
    seen, todo = set(), list(_seeds(g, scripts, shells, handlers))
    while todo:
        k = todo.pop()
        if k in seen:
            continue
        seen.add(k)
        if k[1] == MODULE and k[0] not in g.top:
            continue
        if k[0] in g._pending:
            _compile_module(g, k[0], g._pending.pop(k[0]))
        todo.extend(g.node_refs(k))
    return seen


def _scan(plugin, census=True):
    # Collecting large live acyclic trees repeatedly during parsing walks millions of
    # objects and frees almost none. Each compiled module is released by refcount.
    # Restore the caller's setting after the scan frame and its ASTs are released.
    import gc
    import threading
    defer = gc.isenabled() and threading.active_count() == 1
    try:
        if defer:
            gc.disable()
        return _scan_tree(plugin, census)
    finally:
        if defer:
            gc.enable()


def _compile_modules(graph, full, symbols):
    """Resolve complete namespaces before walking any body. Only CLI/action projections need two
    views. For other files keep edges and verb words, then release the tree and lexical scopes.
    As in Graph(reuse=...), share edges only when both views resolve the same symbols."""
    graphs = (graph, full) if full else (graph,)
    for g in graphs:
        for m, (defs, imports, _) in symbols.items():
            g.defs.update(defs)
            g.top[m] = []  # its module node remains reachable after its edges have been compiled
            names = g.name_alias[m] = {}
            mods = {}
            for n in imports:
                _bind_import(n, mods, names, g._module)
    share = full and full.defs.keys() == graph.defs.keys() and full.name_alias == graph.name_alias
    words = {}
    for m, (defs, _, has_main) in symbols.items():
        if not full and not has_main:
            graph._pending[m] = defs
        else:
            _compile_module(graph, m, defs, full=full, share=share, words=words)
    return words


def _compile_module(graph, m, defs, *, full=None, share=False, words=None):
    """Compile each module at most once. Close checks defer modules without a main block
    until the traversal reaches one of their symbols. Every re-export is already known."""
    tree = ast.parse(graph._sources[m])
    for g in ((graph,) if share or not full else (graph, full)):
        saved, g._scopes = g._scopes, {}
        g._index(m, tree)
        for key in itertools.chain([(m, MODULE)], defs):
            g.node_refs(key)
            if share:
                full._edges[key] = g._edges[key]
            if full and g is graph:
                body = g.top[m] if key[1] == MODULE else [g.defs[key][1]]
                if found := _named(_code_texts([body])):
                    words[key] = found
        main = g.mains.pop(m, [])
        if main:
            refs = g.refs(m, main)
            g._main_refs.update(refs)
            if share:
                full._main_refs.update(refs)
            if full and g is graph:
                words.setdefault(None, set()).update(_named(_code_texts([main])))
        g.top[m] = []
        g.defs.update(defs)
        g._scopes = saved
        del g.mod_alias[m], g.arg_mods[m]


def _scan_tree(plugin, census):
    """(rows, skipped, status): scan_full's rows and skipped files, and status: (module, name) -> wired | opt-in | none for
    each public function in plugin/lib/sampo (wired: a default path reaches it; opt-in: only another verb or action does).
    census=False reads the default path alone, for a close's check: no rows, and status says wired or unknown (a second
    graph for opt-in against none is built only for the census)."""
    src = os.path.join(plugin, "lib", "sampo")
    skipped = []
    if not os.path.isdir(src):
        return [], skipped, {}
    trees, sources, symbols = {}, {}, {}
    for m in _names(src):
        tree, why = _read2(os.path.join(src, m + ".py"))
        if tree is None:
            if why:
                _skip(skipped, os.path.join(src, m + ".py"), plugin, why, False)
            continue
        if m in ("cli", "night", "fits"):  # registrations and scheduled commands
            trees[m] = tree
        else:
            sources[m] = tree._wired_source
            symbols[m] = ({(m, s.name): (s.lineno, type(s)) for s in _stmts(tree.body)
                           if isinstance(s, (*_SCOPE, ast.ClassDef))}, _own_imports(tree.body),
                          not census and any(_main_block(s) for s in _stmts(tree.body)))
        del tree
    shells = list(_shell_texts(plugin))
    default = dict(DEFAULT_VERBS)
    registrations = _verbs(trees["cli"]) if "cli" in trees else []
    automatic = _automatic_names(trees, _default_texts(plugin), shells, registrations)
    for v in automatic:
        default.setdefault(v, None)
    for name, _, call in registrations:
        if default.get(name) is not None and (handler := _handler(call)) and handler[0] in sources:
            m = handler[0]
            trees[m] = ast.parse(sources.pop(m))
            del symbols[m]
    names = trees.keys() | sources.keys()
    g = Graph(_default_trees(trees, default, registrations), names, observer_cli=(trees.get("cli"), registrations))
    full = Graph(trees, names, reuse=g) if census else None
    g._sources = sources
    if full:
        full._sources = sources
    words = _compile_modules(g, full, symbols)
    del symbols
    # Keep the public status mapping in source order even though the CLI views were indexed first.
    g.defs = dict(sorted(g.defs.items(), key=lambda item: item[0][0]))
    scripts = list(_scripts(plugin, skipped))
    declared = list(_declared(plugin, skipped)) if "cli" in trees else []
    handlers = [fn for (name, aliases, _, _), fn in declared if any(n in default for n in (name, *aliases))]
    seen = _reach(g, scripts, shells, handlers)
    if not census:
        return [], skipped, {(m, n): "wired" if (m, n) in seen else "unknown" for (m, n), (_line, node) in g.defs.items()
                             if not n.startswith("_") and (node in _SCOPE or isinstance(node, _SCOPE))}
    callers = {}  # who refers to a node, among the nodes no default path reaches
    for k in [(m, MODULE) for m in g.top] + list(g.defs):
        if k in seen:
            continue
        for t in g.node_refs(k):
            if t != k:
                callers.setdefault(t, set()).add(k)
    # All default nodes have now been visited, including those whose callers were counted above.
    anyseen = _reach(full, scripts, shells, (fn for _, fn in declared))
    rows, status = [], {}
    for (m, name), (line, node) in g.defs.items():
        if name.startswith("_") or not (node in _SCOPE or isinstance(node, _SCOPE)):
            continue
        reach = "wired" if (m, name) in seen else "opt-in" if (m, name) in anyseen else "none"
        status[(m, name)] = reach
        if reach == "wired":
            continue
        who = sorted(f"{a}.{b}" for a, b in callers.get((m, name), ()))
        rows.append({"module": m, "name": name, "kind": "cmd" if name.startswith("cmd_") else "function",
                     "file": f"{SRC}/{m}.py", "line": line, "callers": who, "reach": reach})
    if "cli" in trees:  # a verb no default path names: its add() call's line
        bodies = [g.top.get(m, []) if name == MODULE else [g.defs[(m, name)][1]] for m, name in seen if m in trees]
        bodies += [body for body in g.mains.values()] + [tree.body for _key, tree in scripts]
        named = automatic | _named(_code_texts(bodies))
        named.update(words.get(None, ()))
        for key in seen:
            named.update(words.get(key, ()))
        prompted = _named(_prompt_texts(plugin))
        seen_verbs = set()
        entries = [(n, a, call.lineno, f"{SRC}/cli.py") for n, a, call in registrations]
        entries.extend(row for row, _ in declared)
        for name, aliases, line, file in entries:
            if name in seen_verbs or ({name, *aliases} & named):
                continue
            seen_verbs.add(name)
            rows.append({"module": "cli", "name": name, "kind": "verb", "file": file, "line": line, "callers": [],
                         "reach": "opt-in" if {name, *aliases} & prompted else "none"})
        bindings = _registered_handlers(registrations, declared)
        for row in rows:
            name = bindings.get((row["module"], row["name"]))
            if row["kind"] == "cmd" and name in seen_verbs:
                row["registered_verb"] = name
    rows.sort(key=lambda r: (r["file"], r["line"]))
    return rows, skipped, status


def _prove_candidates(plugin, candidates, required):
    """Return True only when a smaller graph proves every new name reached. Text selects potential
    witnesses, never a verdict. The original graph resolves their edges and cuts the same CLI branches.
    Missing imports, indirect paths and potential gaps always fall through to the complete census."""
    src = os.path.join(plugin, "lib", "sampo")
    names = _names(src)
    modules = {"cli"} | {m for m, _, _ in candidates}
    modules.update(f[:-3].rsplit("/", 1)[-1] for f in required if _LIB_FILE.fullmatch(f))
    modules.intersection_update(names)
    if "cli" not in modules:
        return False
    trees = {}
    for m in modules:
        tree, why = _read2(os.path.join(src, m + ".py"))
        if tree is None:
            return False
        trees[m] = tree
    skipped = []
    scripts = list(_scripts(plugin, skipped))
    declared = list(_declared(plugin, skipped))
    if skipped:
        return False
    hooks, shells = list(_default_texts(plugin)), list(_shell_texts(plugin))
    schedules = dict(trees)
    for m in ("night", "fits"):
        if m in names and m not in schedules:
            tree = _read(os.path.join(src, m + ".py"))
            if tree is not None:
                schedules[m] = tree
    registrations = _verbs(trees["cli"])
    named = _automatic_names(schedules, hooks, shells, registrations)
    verbs = {v for _, v, is_verb in candidates if is_verb}
    if verbs:
        entries = registrations + [r[:3] for r, _ in declared]
        requested = [(n, aliases) for n, aliases, _ in entries if n in verbs]
        if ({n for n, _ in requested} != verbs or len(requested) != len(verbs)
                or any(not ({n, *aliases} & named) for n, aliases in requested)):
            return False
    functions = {(m, n) for m, n, is_verb in candidates if not is_verb}
    if not functions:
        return True
    default = dict(DEFAULT_VERBS)
    for name in named:
        default.setdefault(name, None)
    handlers = [fn for (name, aliases, _, _), fn in declared if any(n in default for n in (name, *aliases))]
    # A direct reference in a script needs only the definition index. No library body is run or
    # assumed reachable. Alias resolution through an unseen re-export simply has no edge here.
    direct = Graph({}, names)
    for m, tree in trees.items():
        for node in _stmts(tree.body):
            if isinstance(node, _SCOPE) and (m, node.name) in functions:
                direct.defs[(m, node.name)] = (node.lineno, node)
    if functions <= _seeds(direct, scripts, shells, handlers):
        return True

    # Every included module keeps its definitions, aliases and shadowing. Bring in likely consumers
    # of module.name too, but bound speculative work on common names before taking the full census.
    terms = [(m.encode(), n.encode()) for m, n in functions]
    qualified = [owner + b"." + word for owner, word in terms]
    budget = 1_500_000
    witnesses = []
    for m in names:
        if m in modules:
            continue
        path = os.path.join(src, m + ".py")
        if os.path.islink(path) or not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            data = f.read(MAX_BYTES + 1)
        if len(data) <= budget and any(word in data and owner in data for owner, word in terms):
            # A large early file can exhaust the budget merely by mentioning
            # both words. Prefer qualified references. Only the graph can
            # establish reachability, including through aliases and re-exports.
            witnesses.append((not any(q in data for q in qualified), m, path, len(data)))
    for _, m, path, size in sorted(witnesses):
        if size <= budget and (tree := _read(path)):
            trees[m] = tree
            budget -= size
    # Keep the full module namespace. An omitted module has no definitions or outgoing edges.
    graph = Graph(_default_trees(trees, default, registrations), names)
    return functions <= _reach(graph, scripts, shells, handlers)


def scan_full(plugin, *, candidates=None, required=()):
    """(rows, skipped): the public functions of plugin/lib/sampo that no default path reaches, as rows sorted by file and
    line: {module, name, kind (cmd | function), file, line, callers (the unreached nodes that refer to it, as module.name),
    reach (opt-in: a verb or action reaches it; none: nothing does)}; the verbs no default path names (kind "verb");
    and the files that could not be read, {file, reason, seed}. The close passes candidate triples
    (module, name, is_verb) and its required files. Only those rows are returned. A short proof
    reads all mandatory entry points, but can omit the census of unrelated files."""
    if candidates and _prove_candidates(plugin, candidates, required):
        return [], []
    rows, skipped, _status = _scan(plugin)
    if candidates:
        rows = [r for r in rows if (r["module"], r["name"], r["kind"] == "verb") in candidates]
    return rows, skipped


def status(plugin, census=True):
    """{"module.name": wired | opt-in | none} for each public function in plugin/lib/sampo (see _scan); census=False
    gives wired | unknown, from the default path alone."""
    return {f"{m}.{n}": s for (m, n), s in _scan(plugin, census)[2].items()}


def _public_defs(tree):
    """The public top-level function names of a parsed module (none when it is not parsed)."""
    if tree is None:
        return set()
    return {s.name for s in _stmts(tree.body) if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))
            and not s.name.startswith("_")}


def new_functions(root, base, *, paths=None):
    """'module.name' for each public top-level function the tree at `root` adds to plugin/lib/sampo over the commit `base`
    (its working files, untracked ones included). _lane_rows checks verb files by their declaration instead."""
    if paths is None:
        paths = c.git_paths(c.task_diff(root, base, "--name-only", "--no-renames", "-z"))
        if paths is None:  # decision: an unlisted diff hides the new functions, so the check refuses (its caller reads ValueError as incomplete)
            raise ValueError(f"cannot list the files changed over {base}: git could not read the diff")
    out = []
    for rel in paths:
        m = _LIB_FILE.fullmatch(rel)
        if not m:
            continue
        cur, why = _read2(os.path.join(root, rel))
        # A deleted module adds nothing. An unreadable module cannot prove that.
        if why:
            raise ValueError(f"cannot inspect {rel}: {why}")
        old = c._git(root, "show", f"{base}:{rel}", timeout=30, fail=None)
        try:
            old_tree = ast.parse(old) if old else None
        except (SyntaxError, ValueError):
            old_tree = None
        out += [f"{m.group(1)}.{n}" for n in sorted(_public_defs(cur) - _public_defs(old_tree))]
    return out


def _opt_in_marks(brief):
    """Only a planning field can declare an opt-in. Keep standalone text for callers passing a field directly."""
    if isinstance(brief, str) and c._SECTION.search(brief):
        brief = c.Brief({}, [], "", brief)
    fields = (brief or "",) if not brief or isinstance(brief, str) else (
        brief.section(field) for field in ("Approach", "Docs impact", "Non-goals"))
    marks = set()
    for body in fields:
        for line in body.splitlines():
            if not (match := OPT_IN_LINE.fullmatch(line)):
                continue
            # Ignore Markdown punctuation before a template. An empty -- can also parse as a single - reason.
            first = next((ch for ch in c.plain(match[2]) if ch == "<" or ch.isalnum()), "")
            if first.isalnum():
                marks.add(match[1])
    return marks


def _unmarked(rows, brief):
    """A verb needs its own default path or a logged waiver. Only functions take opt-in marks, each by module.name: a short
    name marks no one (T-12333: the mark is read as written, never matched to a namesake)."""
    marks = _opt_in_marks(brief)
    return [r for r in rows if r["kind"] == "verb" or r["module"] + "." + r["name"] not in marks]


def _lane_rows(root, base):
    """T-14679. Check a new verb by its literal NAME, even when it uses an existing handler."""
    changed = c.git_paths(c.task_diff(root, base, "--name-only", "--no-renames", "-z"))
    if changed is None:  # decision: an unlisted diff can't show which verbs changed, so the check is incomplete (None)
        return None
    paths = {p for p in changed if _GATE_FILE.fullmatch(p) and not p.endswith("/__init__.py")}
    plugin = os.path.join(root, "plugin")
    verbs = set()
    if any(p.startswith(SRC + "/verbs/") for p in paths):
        skipped = []
        for (name, _, _, path), _ in _declared(plugin, skipped):
            if path not in paths:
                continue
            old = c._git(root, "show", f"{base}:{path}", timeout=30, fail=None)
            if old is not None:
                (before, _, _, _), _ = _declaration(ast.parse(old), path)
                if before == name:
                    continue
            verbs.add(("cli", name, True))
        if skipped or not os.path.isfile(os.path.join(root, SRC, "cli.py")):
            return None
    new = new_functions(root, base, paths=paths)
    if new and not verbs:
        # Keep the default-path-only check for the common land. A verb needs its own row even if its handler is wired.
        on_path = status(plugin, census=False)
        if all(on_path.get(full) == "wired" for full in new):
            return []
    added = verbs | {(*full.split("."), False) for full in new}
    return _candidate_rows(root, paths, added)


def _incomplete(brief):
    tid = getattr(brief, "id", None)
    prefix = f"{tid}: " if tid else ""
    return [f"{prefix}wiring check incomplete: restore readable changed modules and entry points, then retry sampo wired"]


def opt_in_gaps(root, base, brief_text):
    """T-12261, T-12302: a FEATURE land needs a default path for each new public function and declared verb.
    A function may instead have an explicit opt-in mark. A tree that is not Sampo's has no gaps."""
    if not base or not os.path.isdir(os.path.join(root, SRC)):
        return []
    try:
        rows = _lane_rows(root, base)
        reports = []
        if rows is not None and hasattr(brief_text, "evidence"):
            p = c.find_project(root)
            reports = _report_rows(root, _lane_pairs(root, base), c.task_touches(p, brief_text.id) if p else {})
    except (OSError, SyntaxError, ValueError, RecursionError):
        rows = None
    if rows is None:
        return _incomplete(brief_text)
    return _report_gaps(brief_text, reports) + [f"{r['file']}:{r['line']} unwired verb {r['name']}: wire it into a default path" if r["kind"] == "verb"
            else _gap_line(r["module"] + "." + r["name"], r["reach"]) for r in _unmarked(rows, brief_text)]


def _lane_pairs(root, base):
    """T-3943: {module: [(text at the lane's base, text in its files now)]} of the library modules a lane changed."""
    changed = c.git_paths(c.task_diff(root, base, "--name-only", "--no-renames", "-z"))
    if changed is None:
        raise ValueError("git could not read the lane's change")
    out = {}
    for rel in changed:
        m = _GATE_FILE.fullmatch(rel)
        if not m or rel.endswith("/__init__.py"):
            continue
        path, now = os.path.join(root, rel), ""
        if os.path.isfile(path) and not os.path.islink(path):
            with open(path, encoding="utf-8", errors="replace") as f:
                now = f.read(MAX_BYTES)
        out[m.group(1)] = [(c._git(root, "show", f"{base}:{rel}", timeout=30, fail=None) or "", now)]
    return out


_WAIVED = re.compile(r"^- (\S+) unwired waived:\s*(\S.{6,})$")
_RUN_WAIVED = re.compile(r"^- (\S+) report run waived:\s*(\S.{6,})$")
REPORTS = "Reports"  # the help tier of the commands that tell the user something about real work
_GATE_FILE = re.compile(r"plugin/lib/sampo/((?:verbs/)?\w+)\.py")
_PATCH = re.compile(r"(?m)^diff --git ")
_INDEX = re.compile(r"(?m)^index ([0-9a-f]+)\.\.([0-9a-f]+)")
_ADDED_DEF = re.compile(r"(?m)^\+\s*(?:async\s+)?def\s+[^\W\d_]")


def _blob(root, oid):
    """The text of one side of a patch, "" where the file was not there."""
    if not oid.strip("0"):
        return ""
    text = c._git(root, "cat-file", "blob", oid, fail=None, timeout=10)
    if text is None or len(text) > MAX_BYTES:
        raise ValueError("unreadable module")
    return text


def _capabilities(root, oid, module):
    """Names at one side of an attributed patch. Its base can differ from the task's original focus."""
    if not oid.strip("0"):
        return set()
    tree = ast.parse(_blob(root, oid))
    if module.startswith("verbs/"):
        (name, _, _, _), _ = _declaration(tree, module)
        return {("cli", name, True)}
    names = {(module, name, False) for name in _public_defs(tree)}
    if module == "cli":
        names.update((module, name, True) for name, _, _ in _verbs(tree))
    return names


def _candidate_rows(root, paths, added):
    """Use the same reachability proof on land and finish."""
    if not added:
        return []
    rows, skipped = scan_full(os.path.join(root, "plugin"), candidates=added, required=paths)
    if fatal(skipped) or any(s["file"] in paths for s in skipped):
        return None
    return rows


def _cli_reports(root):
    """[(name, aliases, where it is registered, (module, function))] of the report commands (help tier Reports) of cli.py."""
    tree, why = _read2(os.path.join(root, SRC, "cli.py"))
    if why:
        raise ValueError(f"cannot inspect cli.py: {why}")
    out = []
    for name, aliases, call in _verbs(tree):
        tier = next((k.value for k in call.keywords if k.arg == "tier"), None)
        if isinstance(tier, ast.Tuple) and tier.elts and getattr(tier.elts[0], "value", None) == REPORTS:
            # the handler may stand inside a wrapper: _terse(lazy("sampo.x", "f"), "x")
            inside = ast.walk(call.args[1]) if len(call.args) > 1 else ()
            found = (_handler(ast.Call(call.func, [call.args[0], h], [])) for h in inside if isinstance(h, ast.Call))
            out.append((name, aliases, "cli", next(filter(None, found), ("cli", ""))))
    return out


def _declared_reports(root):
    """The same of the verb files."""
    from sampo import verbs
    out = []
    for path in verbs._files(os.path.join(root, SRC, "verbs")):
        d = verbs._literals(path)
        if (d.get("TIER") or ("",))[0] == REPORTS:
            name, _, _, (module, fn), aliases = verbs._check(path, d)
            out.append((name, list(aliases), "verbs/" + os.path.basename(path)[:-3], (module.removeprefix("sampo."), fn)))
    return out


def _parts(text):
    """{name: its code} of a module's top-level functions, classes and plain assignments; a comment is no part of any."""
    out = {}
    for s in _stmts(ast.parse(text).body):
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out[s.name] = s
        elif isinstance(s, ast.Assign):
            out.update((t.id, s) for t in s.targets if isinstance(t, ast.Name))
    return out


def _report_rows(root, pairs, edited=()):
    """T-3943: twelve green tests on fixtures closed a report whose first real run matched requests on filler words. One row
    for each report command the change adds, and one for each changed module whose report commands run a changed part of it
    (a run of any one of them will do). `pairs` is {module: [(text before, text after)]} for the changed modules ("cost",
    "cli", "verbs/dev"), "" where there was none. Only the handler's own module is followed: a report that changed through
    another module's helper is not seen here. A row's `after` is when the task last edited that module by its edit log
    (`edited`: {path: time}), "" when the log has no word of it: then any run of the task counts."""
    if not pairs:
        return []
    reports, edited = _declared_reports(root), dict(edited)
    with open(os.path.join(root, SRC, "cli.py"), encoding="utf-8", errors="replace") as f:
        lines = {x for x in f.read().splitlines() if REPORTS in x}
    # Every land asks this of every lane it holds, so cli.py is parsed only where a report of it can be new or changed.
    if set(re.findall(r"sampo\.(\w+)", "\n".join(lines))) & set(pairs) or any(
            lines - set(old.splitlines()) for old, _ in pairs.get("cli", ())):
        reports = _cli_reports(root) + reports

    def stands(where, name, text):
        return bool(text and (where != "cli" or re.search(r"\badd\(\s*[\"']" + re.escape(name) + r"[\"']", text)))

    rows, changed = [], {}
    for name, aliases, where, (module, fn) in reports:
        other = "verbs/" + name if where == "cli" else "cli"  # a command that only moved is not new
        if any(stands(where, name, new) and not stands(where, name, old) for old, new in pairs.get(where, ())) \
                and not any(stands(other, name, old) for old, _ in pairs.get(other, ())):
            rows.append({"kind": "report", "new": True, "verbs": [(name, *aliases)], "after": edited.get(f"{SRC}/{module}.py", "")})
        elif module in pairs and module != "cli":
            changed.setdefault(module, []).append((fn, (name, *aliases)))
    for module, commands in changed.items():
        parts = [(_parts(old), _parts(new)) for old, new in pairs[module]]
        touched = {n for old, new in parts for n, node in new.items() if n not in old or ast.dump(node) != ast.dump(old[n])}
        now, hit = parts[-1][1], []
        for fn, names in commands:
            seen, todo = set(), [fn]
            while todo:
                n = todo.pop()
                if n in now and n not in seen:
                    seen.add(n)
                    todo += [x.id for x in ast.walk(now[n]) if isinstance(x, ast.Name)]
            if seen & touched:
                hit.append(names)
        if hit:
            rows.append({"kind": "report", "new": False, "verbs": hit, "after": edited.get(f"{SRC}/{module}.py", "")})
    return rows


def _report_gaps(b, rows):
    """T-3943: the report commands of this change that Sampo did not run for real in this task (a [ran] line, exit 0) after
    the last edit of their module: a run before it shows the old code's numbers."""
    if not rows or _waiver(b, _RUN_WAIVED):
        return []
    from sampo import toolproof
    ran = [(toolproof.verb(cmd), ts) for cmd, ok, ts in toolproof._runs(b) if ok]
    out = []
    for r in rows:
        if not {v for v, ts in ran if ts > r["after"]} & {n for names in r["verbs"] for n in names}:
            what = c.joinmore(["plugin/bin/sampo " + names[0] for names in r["verbs"]], 4, " or ")
            out.append(f"{'new' if r['new'] else 'changed'} report not run for real since its last edit: its tests read fixtures "
                       f"only. Run {what}, with the arguments it needs (--help lists them), on this project: sampo task evidence "
                       f"{b.id} --step N --run \"<the whole command>\", and read what it says. Does it cost money (bench, evals, "
                       f"evolve) or need what is not here, do not run it: sampo task log {b.id} \"report run waived: <why>\"")
    return out


def _close_rows(p, b, change=None):
    """T-5238. Use the same attributed changes as the other close gates, including pending files.
    Compare the actual old/new git blobs, so signature changes and unrelated trunk work do not buy a scan.
    Run this outside the project lock. None means we could not judge a relevant change."""
    src = os.path.join(p.root, SRC)
    if not os.path.isfile(os.path.join(src, "cli.py")) or not os.path.isfile(os.path.join(p.root, "plugin/bin/fm")):
        return []
    try:
        if change is None:
            from sampo import cli
            touches, _, _, diff = cli._task_view(p, b)
        else:
            touches, diff = change
        paths = {f for f in touches if _GATE_FILE.fullmatch(f) and not f.endswith("/__init__.py")}
        if not paths:
            return []
        if diff is None or os.path.realpath(src) != os.path.join(os.path.realpath(p.root), SRC):
            return None
        added, pairs = set(), {}
        for patch in _PATCH.split(diff)[1:]:
            header, _, body = patch.partition("\n")
            # Git can omit the a/ and b/ prefixes or use other prefixes for the index and working tree.
            path = header.rsplit(" ", 1)[-1]
            if not path.startswith(SRC + "/"):
                path = path.partition("/")[2]
            if path not in paths:
                continue
            module = _GATE_FILE.fullmatch(path).group(1)
            if b.type == "FEATURE" and (index := _INDEX.search(body)):
                pairs.setdefault(module, []).append(tuple(_blob(p.root, oid) for oid in index.groups()))
            if module != "cli" and not module.startswith("verbs/") and not _ADDED_DEF.search(body) and "Binary files " not in body:
                continue
            index = _INDEX.search(body)
            if not index:
                if "@@ " in body:
                    return None
                continue
            old, new = (_capabilities(p.root, oid, module) for oid in index.groups())
            added |= new - old
        return _candidate_rows(p.root, paths, added) + _report_rows(p.root, pairs, c.task_touches(p, b.id) if pairs else ())
    except Exception as e:
        from sampo import hooks
        hooks.log_error("wired.close", type(e).__name__)
        return None


def _waiver(b, marked=_WAIVED):
    for line in reversed(b.section("Log").splitlines()):
        m = marked.match(line.strip())
        if m and c.parse_ts(m[1]) and len(m[2].strip()) >= 7 and not m[2].startswith("<"):
            return m[2].strip()
    return ""


def _carry(p, b, tid, rows, apply):
    """Preview the handoff first. Only the locked done path may save, once per capability."""
    from sampo import triggers
    folder = os.path.join(p.dir, "tasks")
    paths = [f for f in os.listdir(folder) if f == tid + ".md" or (f.startswith(tid + "-") and f.endswith(".md"))]
    if len(paths) != 1 or os.path.islink(folder) or os.path.islink(os.path.join(folder, paths[0])):
        return [f"unwired waiver: {tid} must name a unique local task for the follow-up"]
    target = c.find_brief(p, tid)
    if not target or target.id != tid or tid == b.id or target.status not in c.OPEN:
        return [f"unwired waiver: name a different open task for the follow-up ({tid})"]
    known = {item["key"]: item["body"] for item in triggers.follow_items(target)}
    lines = []
    for r in rows:
        name = r["name"] if r["kind"] == "verb" else r["module"] + "." + r["name"]
        key = hashlib.sha256(f"wired:{b.id}:{r['kind']}:{name}".encode()).hexdigest()[:8]
        title = triggers._one_line(f"FEATURE: Wire {r['kind']} {name} from {b.id} into a default path")
        if key in known:
            if not known[key].startswith(title):
                return [f"unwired waiver: existing follow-up f-{key} on {tid} is a different request"]
            continue
        text = triggers._one_line(f"{title} ({r['file']}:{r['line']})")
        lines.append(f"- [ ] {text} (f-{key} followup)")
        known[key] = text
    if not lines:
        return []
    if (triggers._in_lane(target) or c.intake_assigned(target) or target.meta.get("batched_in")
            or target.status in ("blocked", "deferred") or os.path.islink(target.path)):
        return [f"unwired waiver: {tid} cannot receive a follow-up now, name an available open task"]
    if apply:
        body = target.section(triggers.FOLLOW).rstrip("\n")
        target.set_section(triggers.FOLLOW, (body + "\n" if body else "") + "\n".join(lines) + "\n")
        c.save_brief(p, target)
    return []


def safe_gaps(p, b, then=(), *, review=(), apply=False):
    """A preflight never writes. Re-evaluate the brief and any waiver target under done's project lock."""
    rows = _close_rows(p, b) if review == () else review
    if rows is None:
        return _incomplete(b)
    reports = _report_gaps(b, [r for r in rows if r["kind"] == "report"])
    return reports + _unwired_gaps(p, b, [r for r in rows if r["kind"] != "report"], apply)


def _unwired_gaps(p, b, rows, apply):
    rows = _unmarked(rows, b)
    if not rows:
        return []
    why = _waiver(b)
    if why:
        targets = set(re.findall(r"\bT-\d{4,}\b", why))
        if len(targets) > 1:
            return ["unwired waiver: name one open follow-up task"]
        return _carry(p, b, targets.pop(), rows, apply) if targets else []
    return [f"{r['file']}:{r['line']} unwired {r['kind']} "
            + (r["name"] if r["kind"] == "verb" else r["module"] + "." + r["name"])
            + f': wire it into a default path or sampo task log {b.id} "unwired waived: <why>"' for r in rows]


def _gap_line(full, reach):
    """The close's refusal for one gap: what reaches the function, and the two ways past it."""
    why = ("is reached only through a verb or action outside the default path" if reach == "opt-in"
           else "is dead code: no default path or verb reaches it")
    return (f"new public function {full} {why}: wire it into a default path, or mark it in the brief as "
            f"`opt-in: {full} — <why it is kept>`, e.g. a script run by hand or a name table that calls it")


def _unreferenced(row):
    # A verb dispatch or prompt reference is absent from the Python caller list.
    return not row["callers"] and row.get("reach") != "opt-in"


def render(rows, shown=SHOW, skipped=()):
    """The plain listing: a header, then one `file:line name` row each."""
    fns = [r for r in rows if r["kind"] != "verb"]
    lone = sum(1 for r in fns if _unreferenced(r))
    opt = sum(1 for r in fns if r.get("reach") == "opt-in")
    lines = [f"wired: {len(fns)} public functions in {SRC} no default path reaches ({opt} reached only through a verb or action "
             f"outside the default path, {lone} with no caller at all), {len(rows) - len(fns)} verbs no default path names",
             "  default path: cli.main, the verbs run, lane accept/land/train/brief/start and any a hook or monitor names, the hooks, "
             "the bin scripts, the library's own scripts, each mod's hooks",
             "  not seen: a getattr with a built name on an instance, a script a verb writes and runs, a bare-string name table"]
    if skipped:
        lines.append(f"  skipped {len(skipped)} file{'s' if len(skipped) != 1 else ''}, so the graph is incomplete: "
                     + ", ".join(f"{x['file']} ({x['reason']})" for x in skipped[:CALLERS]) + (" …" if len(skipped) > CALLERS else ""))
    for r in rows[:shown]:
        if r["kind"] == "verb":
            note = " (verb) no default path names it" + (", a prompt line does" if r.get("reach") == "opt-in" else "")
        else:
            optional = r.get("reach") == "opt-in"
            note = (" (cmd handler)" if r["kind"] == "cmd" else "") + (" (opt-in)" if optional else "")
            if r["callers"]:
                note += " called by " if optional else " called only by "
                note += ", ".join(r["callers"][:CALLERS]) + (" …" if len(r["callers"]) > CALLERS else "")
            elif not optional:
                note += " no caller"
        lines.append(f"{r['file']}:{r['line']} {r['name']}{note}")
    if len(rows) > shown:
        lines.append(f"  … {len(rows) - shown} more (--json lists them all; --dead --module NAME narrow it)")
    return "\n".join(lines)


def cmd_wired(args):
    from sampo import cli
    mod = getattr(args, "module", None)
    if mod:
        mod = mod.removesuffix(".py")
        if not os.path.isfile(os.path.join(c.PLUGIN_ROOT, "lib", "sampo", mod + ".py")):
            # a typo read as "0 … no verb or hook reaches", the line a fully wired module gets
            print(f"sampo wired: no module {mod} in plugin/lib/sampo", file=sys.stderr)
            raise SystemExit(2)
    rows, skipped = scan_full(c.PLUGIN_ROOT)
    if getattr(args, "module", None):
        # A skip elsewhere is advisory. A skip of the requested module leaves its count unknown.
        for item in skipped:
            if item["file"] == f"{SRC}/{mod}.py":
                error = f"sampo wired: cannot scan {item['file']}: {item['reason']}"
                print(error, file=sys.stderr)
                cli.out(args, {"count": None, "rows": [], "skipped": skipped, "error": error}, None)
                raise SystemExit(1)
        rows = [r for r in rows if r["module"] == mod]
    if getattr(args, "dead", False):
        # T-14738: callers describe edges. A whole chain or cycle may lack an entry point.
        rows = [r for r in rows if r["reach"] == "none"]
    cli.out(args, {"count": len(rows), "rows": rows, "skipped": skipped}, c.plain_lines(render(rows, skipped=skipped)))
    if fatal(skipped):
        raise SystemExit(1)
