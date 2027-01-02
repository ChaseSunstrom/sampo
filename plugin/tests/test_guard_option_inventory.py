"""T-4240 (slice of T-4333): the guard's list of sampo options whose value is run as a command was kept by hand
(fmguard._fm_stored, _FM_VALUED, FM_STORING), and T-4200's `--proof` was missed and shipped for a few hours (T-4230).
This module finds them from the code instead: it walks the whole parser (cli.build_parser()), reads the handlers' source
(an AST taint walk) and lists every option or positional whose value can reach a command position of subprocess, os.exec*
or os.system (shlex.split hands its words on, it runs nothing), however many helpers it passes through; then it asks the
guard, with a probe of that very
command line, whether it reads the value as a command. A new option that runs its value fails here until the guard reads
it or a reviewer lists it in NOT_RUN with the reason."""
import argparse
import ast
import itertools
import os
import shlex
import unittest

from unittest import mock

import test_guard as tg
from helpers import read_text, scrub_python_env

from sampo import cli
from sampo import core as c

LIB = os.path.join(c.PLUGIN_ROOT, "lib")

SUBPROCESS_CALLS = {"run", "Popen", "call", "check_call", "check_output", "getoutput", "getstatusoutput"}
BARE_SINKS = {"Popen", "check_output", "check_call", "getoutput", "getstatusoutput", "create_subprocess_exec",
              "create_subprocess_shell"}
WRAPPERS = {"sh", "bash", "zsh", "dash", "env", "nice", "nohup", "timeout", "sudo", "setsid", "xargs", "ionice", "time",
            "stdbuf", "unshare", "script", "su", "doas", "command", "exec", "ssh"}  # a literal head that runs what follows
GUARD_CALLS = {"guard_stored", "guard_run_file"}  # cli's in-process checks of a command it stored or is about to run
GUARD = {"fmguard"}  # reads command text to judge it: what it runs is its own few git queries, never an option's value
SHELLS = {"sh", "bash", "zsh", "dash"}
MUTATORS = {"append", "extend", "insert", "update", "add", "setdefault", "appendleft", "extendleft"}
STOP = {"get", "join", "split", "strip", "format", "append", "extend", "update", "items", "keys", "values", "replace",
        "startswith", "endswith", "lower", "upper", "pop", "add", "remove", "read", "write", "encode", "decode", "copy",
        "sort", "index", "count", "find", "insert", "setdefault", "discard", "clear", "rstrip", "lstrip", "splitlines",
        "partition", "rpartition", "match", "search", "sub", "findall", "fullmatch", "group", "isinstance", "len", "str",
        "int", "float", "bool", "list", "dict", "set", "tuple", "sorted", "min", "max", "print", "open", "range"}
SANITIZERS = {"int", "float", "bool", "len", "abs", "round", "ord", "hash", "id", "isinstance", "callable", "any", "all"}
PASS = {"str", "repr", "list", "tuple", "set", "frozenset", "sorted", "reversed", "dict", "enumerate", "zip", "map",
        "filter", "iter", "next", "split", "rsplit", "join", "strip", "lstrip", "rstrip", "format", "replace", "lower",
        "upper", "title", "get", "pop", "copy", "items", "keys", "values", "splitlines", "partition", "rpartition",
        "removeprefix", "removesuffix", "encode", "decode", "expanduser", "expandvars", "abspath", "normpath",
        "realpath", "relpath", "basename", "dirname", "fspath", "dedent", "chain", "islice", "deepcopy", "casefold",
        "loads", "cast", "bytes", "bytearray", "getenv", "setdefault", "match", "search", "fullmatch", "group", "groups",
        "groupdict", "findall", "finditer", "sub", "subn"}  # calls that hand back (a form of) an argument: a regex
# match holds the text it cut from it (T-4230: concerns' `m = _NUM.match(proof)` then `_run_argv(m.group(3))`)
EMPTY = (frozenset(), frozenset())


class Fn:
    def __init__(self, node, module, cls):
        self.node, self.module, self.name, self.is_method = node, module, node.name, cls is not None
        a = node.args
        self.params = [x.arg for x in a.posonlyargs + a.args] + ([a.vararg.arg] if a.vararg else []) + [
            x.arg for x in a.kwonlyargs] + ([a.kwarg.arg] if a.kwarg else [])
        self.pos = [x.arg for x in a.posonlyargs + a.args]
        self.callnodes = [n for n in ast.walk(node) if isinstance(n, ast.Call)]
        self.calls = {n.func.id if isinstance(n.func, ast.Name) else n.func.attr for n in self.callnodes
                      if isinstance(n.func, (ast.Name, ast.Attribute))}
        self.direct = any(_sink_arg(n) for n in self.callnodes)  # a subprocess, os.exec* or shlex.split call of its own
        self.flow = None
        self.ns = set()  # the parameters that hold a parser's namespace: only an attribute of these is a label of its own
        self.sunk = frozenset()  # {((param, attr or None), kind)}: what of its parameters reaches a command position
        self.ret = (frozenset(), frozenset())  # what of its parameters it returns: (in the value, in command position)
        self.retpos = {}  # {n: ((value, command position) of each of n positions)} when it returns tuples of that length


def _sources():
    trees = {}
    for root, dirs, files in os.walk(LIB):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in files:
            if f.endswith(".py"):
                path = os.path.join(root, f)
                name = os.path.relpath(path, LIB)[:-3].replace(os.sep, ".")
                trees[name] = ast.parse(read_text(path))
    return trees


class Index:
    """Every function and method under plugin/lib, and which of them a call names: a bare name is read in its own module
    or through the module's imports, `mod.f` through the import of `mod`, `self.m` among the methods of its module, and
    any other `x.m` only when one method of that name exists in the whole tree (a name many share says nothing)."""

    def __init__(self, trees):
        self.by_name, self.by_mod, self.methods, self.imports, self.names, self.cache = {}, {}, {}, {}, {}, {}
        for mod, tree in trees.items():
            if mod in GUARD:
                continue
            for n in tree.body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    self._add(Fn(n, mod, None))
                elif isinstance(n, ast.ClassDef):
                    for m in n.body:
                        if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            self._add(Fn(m, mod, n))
            imports, names = self.imports.setdefault(mod, {}), self.names.setdefault(mod, {})
            pkg = mod.rsplit(".", 1)[0] if "." in mod else ""
            for n in ast.walk(tree):  # the code imports lazily, inside functions
                if isinstance(n, ast.Import):
                    for a in n.names:
                        if a.name in trees:
                            imports[a.asname or a.name.split(".")[0]] = a.name
                elif isinstance(n, ast.ImportFrom):
                    base = n.module or ""
                    if n.level:
                        up = pkg.split(".") if pkg else []
                        up = up[:max(0, len(up) - (n.level - 1))]
                        base = ".".join(up + ([n.module] if n.module else []))
                    for a in n.names:
                        full = f"{base}.{a.name}" if base else a.name
                        if full in trees:
                            imports[a.asname or a.name] = full
                        elif base in trees:
                            names[a.asname or a.name] = (base, a.name)

    def _add(self, f):
        self.by_name.setdefault(f.name, []).append(f)
        (self.methods.setdefault(f.name, []) if f.is_method else self.by_mod.setdefault((f.module, f.name), [])).append(f)

    def all(self):
        return [f for fs in self.by_name.values() for f in fs]

    def resolve(self, fn, call):
        key = id(call)
        if key not in self.cache:
            self.cache[key] = self._resolve(fn, call)
        return self.cache[key]

    def _resolve(self, fn, call):
        f, mod = call.func, fn.module
        if isinstance(f, ast.Name):
            if f.id in STOP or f.id.startswith("__"):
                return []
            if (mod, f.id) in self.by_mod:
                return self.by_mod[(mod, f.id)]
            src = self.names.get(mod, {}).get(f.id)
            return self.by_mod.get(src, []) if src else []
        if isinstance(f, ast.Attribute):
            if f.attr in STOP or f.attr.startswith("__"):
                return []
            if isinstance(f.value, ast.Name):
                target = self.imports.get(mod, {}).get(f.value.id)
                if target:
                    return self.by_mod.get((target, f.attr), [])
                if f.value.id in ("self", "cls"):
                    own = [g for g in self.methods.get(f.attr, []) if g.module == mod]
                    if own:
                        return own
            # T-4240 review: a name two methods share reaches both (a method call that is not self's, or self's with no
            # own match): dropping it hid an option that reaches a subprocess through it; over-reading only lists more
            return self.methods.get(f.attr, [])
        return []


def own(fn):
    """The nodes of this function that are its own: a nested function's `return` returns from that one."""
    out, stack = [], list(ast.iter_child_nodes(fn))
    while stack:
        n = stack.pop()
        out.append(n)
        if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            stack += ast.iter_child_nodes(n)
    return out


def _guard_call(call):
    """True for a call that hands a command to the guard in this process (cli.guard_stored, cli.guard_run_file)."""
    f = call.func
    return (f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else "") in GUARD_CALLS


def _sink_arg(call):
    """(argument expression, kind) when this call runs its first argument: subprocess, os.system and os.exec*; else None."""
    f = call.func
    arg = call.args[0] if call.args else next((k.value for k in call.keywords if k.arg in ("args", "cmd", "command")), None)
    if arg is None:
        return None
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
        base, attr = f.value.id, f.attr
        if base == "subprocess" and attr in SUBPROCESS_CALLS or base == "os" and (
                attr in ("system", "popen", "posix_spawn", "posix_spawnp") or attr.startswith(("exec", "spawn"))):
            return arg, "H"
        if base == "asyncio" and attr.startswith("create_subprocess"):
            return arg, "H"
    if isinstance(f, ast.Name) and f.id in BARE_SINKS:
        return arg, "H"
    return None


class Flow:
    """A flow-insensitive taint pass over one function (nested functions and lambdas read inline). A value carries
    labels (parameter, attribute): `args.run` is (args, run). `all` is every label in it, `head` the labels that would
    sit in command position were it run as an argv (the head of a list, a whole string), each with a kind: H (the head
    of the value) or A (the value as a whole, a shell string)."""

    def __init__(self, fn, idx):
        self.fn, self.idx, self.env, self.why = fn, idx, {}, {}  # why: a summary entry -> (line, the callee it came through)
        self.nested = {n.name: n for n in own(fn.node) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        self.busy = set()  # the nested functions being read: one that calls itself is read once
        for p in fn.params:
            lab = (p, None)
            self.env[p] = (frozenset({lab}), frozenset({(lab, "H")}))

    def ev(self, e):
        if e is None or isinstance(e, ast.Constant):
            return EMPTY
        if isinstance(e, ast.Name):
            return self.env.get(e.id, EMPTY)
        if isinstance(e, ast.Attribute):
            return self.attr(self.ev(e.value), e.attr)
        if isinstance(e, ast.Call):
            fname = e.func.id if isinstance(e.func, ast.Name) else None
            if fname == "getattr" and len(e.args) >= 2:
                if isinstance(e.args[1], ast.Constant) and isinstance(e.args[1].value, str):
                    return self.attr(self.ev(e.args[0]), e.args[1].value)
                return self.attr(self.ev(e.args[0]), "*")  # a name picked at run time: any option
            if fname == "vars" and e.args:
                return self.attr(self.ev(e.args[0]), "*")
            if fname in SANITIZERS:
                return EMPTY
            if isinstance(e.func, ast.Attribute) and e.func.attr == "split" and isinstance(
                    e.func.value, ast.Name) and e.func.value.id == "shlex" and e.args:
                v = self.ev(e.args[0])  # a command line cut into words: its first word is the string's head
                return v[0], frozenset((lab, "A") for lab in v[0])
            if fname in self.nested and fname not in self.busy:  # a function defined inside this one: what it returns
                self.busy.add(fname)
                try:
                    return self.union([self.ev(r.value) for r in own(self.nested[fname])
                                       if isinstance(r, ast.Return) and r.value is not None])
                finally:
                    self.busy.discard(fname)
            callees = self.idx.resolve(self.fn, e)
            if callees:  # a function of this tree: what it returns of its parameters, by its own summary
                return self.union([self.via_ret(e, g) for g in callees])
            name = fname or (e.func.attr if isinstance(e.func, ast.Attribute) else "")
            recv = self.ev(e.func.value) if isinstance(e.func, ast.Attribute) else EMPTY
            if name not in PASS and not name[:1].isupper():  # a call this tree doesn't define and that isn't a string or
                if not recv[0]:  # path transform gives back something new (a file's text, a lookup, a time), not its
                    return EMPTY  # argument; a module's function (`shlex.quote(args.x)`) has no labelled receiver.
                # T-7205 lead 1: a method of a labelled value derives from its receiver and its arguments
                # (`args.base.joinpath(args.x)`, `args.x.resolve()`)
            parts = [self.ev(a) for a in e.args] + [self.ev(k.value) for k in e.keywords]
            if isinstance(e.func, ast.Attribute):
                parts.append(recv)
            return self.strip(self.union(parts))
        if isinstance(e, (ast.List, ast.Tuple, ast.Set)):
            parts = [self.ev(x) for x in e.elts]
            allv = self.union(parts)[0]
            if not e.elts:
                return EMPTY
            first = e.elts[0]
            if isinstance(first, ast.Constant) and isinstance(first.value, str) and (
                    os.path.basename(first.value) in WRAPPERS):
                names = [x.value if isinstance(x, ast.Constant) else None for x in e.elts]
                if os.path.basename(first.value) in SHELLS and "-c" in names:  # bash -c STRING: only the string is run
                    at = names.index("-c") + 1
                    allv = self.union(parts[at:])[0]
                    return self.union(parts)[0], frozenset((lab, "A") for lab in allv)
                return allv, frozenset((lab, "A") for lab in allv)
            return allv, parts[0][1]
        if isinstance(e, (ast.Starred, ast.Subscript)):  # a subscript's index picks from the value: it is not part of it
            return self.ev(e.value)
        if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Add):
            lv, rv = self.ev(e.left), self.ev(e.right)
            if isinstance(e.left, (ast.List, ast.Tuple)):
                return lv[0] | rv[0], lv[1] if lv[1] or not isinstance(e.left, ast.List) or e.left.elts else rv[1]
            return lv[0] | rv[0], lv[1] | rv[1]
        if isinstance(e, ast.Compare):
            return EMPTY
        if isinstance(e, ast.IfExp):
            return self.union([self.ev(e.body), self.ev(e.orelse)])
        if isinstance(e, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            for g in e.generators:
                self.bind(g.target, self.ev(g.iter))
            return self.union([self.ev(e.elt if hasattr(e, "elt") else e.value)])
        if isinstance(e, ast.Lambda):
            return self.ev(e.body)
        if isinstance(e, ast.NamedExpr):
            v = self.ev(e.value)
            self.bind(e.target, v)
            return v
        return self.union([self.ev(x) for x in ast.iter_child_nodes(e) if isinstance(x, ast.expr)])

    def strip(self, v):
        """What a call returns drops the whole namespace (`resolve(args)` is a project, not an option)."""
        def keep(s):
            return frozenset(x for x in s if not (x[1] is None and x[0] in self.fn.ns))
        def keep_h(s):
            return frozenset(x for x in s if not (x[0][1] is None and x[0][0] in self.fn.ns))
        return keep(v[0]), keep_h(v[1])

    @staticmethod
    def union(parts):
        allv, head = frozenset(), frozenset()
        for a, h in parts:
            allv, head = allv | a, head | h
        return allv, head

    def attr(self, base, name):
        # `args.run` is the option; `args.run.x` is a part of the option's value: it reaches a command as `run` does, and
        # is never an option of its own
        labs = frozenset((p, name if p in self.fn.ns else None) for p, b in base[0] if b is None)
        # T-7205 lead 2: an object built from a value keeps its labels on each attribute
        labs |= frozenset((p, b) for p, b in base[0] if b is not None)
        return labs, frozenset((lab, "H") for lab in labs)

    def bind(self, t, v):
        if isinstance(t, ast.Name):
            old = self.env.get(t.id, EMPTY)
            new = (old[0] | v[0], old[1] | v[1])
            if new != old:
                self.env[t.id] = new
                self.changed = True
        elif isinstance(t, (ast.Tuple, ast.List)):
            for x in t.elts:
                self.bind(x, v)
        elif isinstance(t, ast.Starred):
            self.bind(t.value, v)
        elif isinstance(t, (ast.Subscript, ast.Attribute)):
            self.bind(t.value, v)

    def unpack(self, n):
        """`a, b = f(x)`: what each position of f's returned tuple holds, when f always returns tuples of that length."""
        if not (len(n.targets) == 1 and isinstance(n.targets[0], ast.Tuple) and isinstance(n.value, ast.Call)):
            return None
        t = n.targets[0]
        if any(isinstance(x, ast.Starred) for x in t.elts):
            return None
        callees = self.idx.resolve(self.fn, n.value)
        if not callees or any(len(t.elts) not in g.retpos for g in callees):
            return None
        out = []
        for i in range(len(t.elts)):
            out.append(self.union([self.via_ret(n.value, g, g.retpos[len(t.elts)][i]) for g in callees]))
        return out

    def settle(self):
        for _ in range(5):
            self.changed = False
            for n in ast.walk(self.fn.node):
                if isinstance(n, ast.Assign):
                    each = self.unpack(n)
                    v = None if each else self.ev(n.value)
                    for t in n.targets:
                        if each and isinstance(t, ast.Tuple):
                            for x, w in zip(t.elts, each):
                                self.bind(x, w)
                        else:
                            self.bind(t, v if v is not None else self.ev(n.value))
                elif isinstance(n, (ast.AnnAssign, ast.AugAssign)) and n.value is not None:
                    self.bind(n.target, self.ev(n.value))
                elif isinstance(n, (ast.For, ast.AsyncFor)):
                    self.bind(n.target, self.ev(n.iter))
                elif isinstance(n, ast.comprehension):
                    self.bind(n.target, self.ev(n.iter))
                elif isinstance(n, (ast.With, ast.AsyncWith)):
                    for it in n.items:
                        if it.optional_vars is not None:
                            self.bind(it.optional_vars, self.ev(it.context_expr))
                elif isinstance(n, ast.NamedExpr):
                    self.bind(n.target, self.ev(n.value))
                elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in MUTATORS:
                    self.bind(n.func.value, self.union([self.ev(a) for a in n.args]))
            if not self.changed:
                break

    def sinks(self):
        out = set()
        for n in self.fn.callnodes:
            if _guard_call(n):  # the value is handed to the guard in this process: kind G, whatever part of it
                v = self.union([self.ev(a) for a in n.args[2:]] + [self.ev(k.value) for k in n.keywords])
                got = {(lab, "G") for lab in v[0]}
                out |= got
                for s in got:
                    self.why.setdefault(s, (n.lineno, None, None))
            hit = _sink_arg(n)
            if hit:
                arg, kind = hit
                v = self.ev(arg)
                got = {(lab, k) for lab, k in v[1]} if kind == "H" else {(lab, "A") for lab in v[0]}
                out |= got
                for s in got:
                    self.why.setdefault(s, (n.lineno, None, None))
            for g in self.idx.resolve(self.fn, n):
                if g.sunk:
                    got = self.through(n, g)
                    out |= set(got)
                    for s, via in got.items():
                        self.why.setdefault(s, (n.lineno, g, via))
        return frozenset(out)

    def rets(self):
        """What this function returns, of its parameters: (labels in the value, labels that would sit in command position),
        and, where it returns tuples of one length, each position's own."""
        allv, head, pos, other = set(), set(), {}, False
        for n in own(self.fn.node):
            if isinstance(n, (ast.Return, ast.Yield, ast.YieldFrom)) and n.value is not None:
                v = self.ev(n.value)
                allv |= v[0]
                head |= v[1]
                if isinstance(n.value, ast.Tuple) and not any(isinstance(x, ast.Starred) for x in n.value.elts):
                    cur = pos.setdefault(len(n.value.elts), [(set(), set()) for _ in n.value.elts])
                    for i, x in enumerate(n.value.elts):
                        w = self.ev(x)
                        cur[i][0].update(w[0])
                        cur[i][1].update(w[1])
                elif not isinstance(n.value, ast.Constant):
                    other = True  # another shape comes back too: a position is not what it says
        return frozenset(allv), frozenset(head), (
            {} if other else {k: tuple((frozenset(a), frozenset(h)) for a, h in v) for k, v in pos.items()})

    @staticmethod
    def exprs(call, g, q):
        """The argument expressions of this call that bind g's parameter q."""
        skip = 1 if g.is_method and isinstance(call.func, ast.Attribute) else 0
        pos = g.pos[skip:]
        if q in pos and pos.index(q) < len(call.args) and not isinstance(call.args[pos.index(q)], ast.Starred):
            return [call.args[pos.index(q)]]
        out = [k.value for k in call.keywords if k.arg == q]
        if not out and q in g.params[skip:] and any(isinstance(x, ast.Starred) for x in call.args):
            out = [x.value for x in call.args if isinstance(x, ast.Starred)]
        return out

    def lab(self, lab, a):
        """A label a callee gave to its parameter's attribute `a`, in this function's terms."""
        return lab[0], (a if lab[1] is None and lab[0] in self.fn.ns else lab[1])

    def via_ret(self, call, g, ret=None):
        allv, head = set(), set()
        ret = ret or g.ret
        for q, a in ret[0]:
            for e in self.exprs(call, g, q):
                allv |= {self.lab(x, a) for x in self.ev(e)[0]}
        for (q, a), kind in ret[1]:
            for e in self.exprs(call, g, q):
                v = self.ev(e)
                head |= {(self.lab(x, a), k) for x, k in (v[1] if kind == "H" else {(y, "A") for y in v[0]})}
        return frozenset(allv), frozenset(head)

    def through(self, call, g):
        """What of this call's arguments reaches a command position inside g (its summary), in this function's labels."""
        out = {}
        for (q, a), kind in g.sunk:
            for e in self.exprs(call, g, q):
                v = self.ev(e)
                if kind == "G":
                    got = {(y, "G") for y in v[0]}
                else:
                    got = v[1] if kind == "H" else {(y, "A") for y in v[0]}
                for x, k in got:
                    out.setdefault((self.lab(x, a), k), ((q, a), kind))
        return out


def taint(handler_names, trees=None):
    """{(module, function): the attributes of its first parameter whose value reaches a command position}, through the
    helpers it calls (resolved by name over everything under plugin/lib: a name two functions share reads as both)."""
    trees = trees or _sources()
    idx = Index(trees)
    handlers = {}
    for mod, name in handler_names:
        found = [f for f in idx.by_name.get(name, ()) if f.module == mod]
        assert found, f"handler {mod}.{name} not found in the source"
        handlers[(mod, name)] = found[0]
    for h in handlers.values():
        h.ns = {h.params[0]}
    todo = list(handlers.values())
    while todo:  # a parameter that is handed the namespace holds it too (def go(ns): … ns.run): read from the handlers out
        f = todo.pop()
        for n in f.callnodes:
            held = [i for i, x in enumerate(n.args) if isinstance(x, ast.Name) and x.id in f.ns]
            held_kw = [k.arg for k in n.keywords if isinstance(k.value, ast.Name) and k.value.id in f.ns and k.arg]
            if not (held or held_kw):
                continue
            for g in idx.resolve(f, n):
                skip = 1 if g.is_method and isinstance(n.func, ast.Attribute) else 0
                new = {g.pos[skip + i] for i in held if skip + i < len(g.pos)} | {k for k in held_kw if k in g.params}
                if not new <= g.ns:
                    g.ns |= new
                    todo.append(g)
    callers = {}  # id of a function -> the functions that call it
    for f in idx.all():
        for n in f.callnodes:
            for g in idx.resolve(f, n):
                callers.setdefault(id(g), set()).add(id(f))
    byid = {id(f): f for f in idx.all()}
    reach, order = set(), []  # only what a handler can call is read, the helpers before what calls them
    for h in handlers.values():
        stack = [(h, False)]
        while stack:
            f, done = stack.pop()
            if done:
                order.append(f)
            elif id(f) not in reach:
                reach.add(id(f))
                stack.append((f, True))
                stack += [(g, False) for n in f.callnodes for g in idx.resolve(f, n)]
    # read every such function, and read a caller again whenever a summary (what its parameters reach, what it returns) grows
    todo = list(reversed(order))
    queued = set(reach)
    rounds = 0
    while todo and rounds < 200000:
        rounds += 1
        f = todo.pop()
        queued.discard(id(f))
        f.flow = Flow(f, idx)  # afresh: a value read before a helper's summary was whole would keep what it wrongly had
        f.flow.settle()
        s, r = f.flow.sinks() | f.sunk, f.flow.rets()
        pos = r[2]
        r = (r[0] | f.ret[0], r[1] | f.ret[1])
        if s != f.sunk or r != f.ret or pos != f.retpos:
            f.sunk, f.ret, f.retpos = s, r, pos
            for gid in callers.get(id(f), ()):
                if gid in reach and gid not in queued:
                    queued.add(gid)
                    todo.append(byid[gid])
    taint.last = idx  # for a debugging session: the functions with their summaries and environments
    taint.guarded = {k: {a for (p, a), kind in h.sunk if kind == "G" and p == h.params[0]} for k, h in handlers.items()}
    return {k: {a: explain(h, s) for s in h.sunk for (p, a), kind in [s] if p == h.params[0] and kind != "G"}
            for k, h in handlers.items()}


def explain(f, entry):
    """'module:line' of the command-position call, through each helper that carried it: where a value is run."""
    hops = []
    for _ in range(40):
        line, nxt, entry = f.flow.why.get(entry, (0, None, None))
        hops.append(f"{f.module}:{f.name}:{line}")
        if nxt is None:
            break
        f = nxt
    return " > ".join(hops)


def handlers_of(fn, trees):
    """[(module, function name)] a parser default `fn` runs: a plain function, what cli.lazy wraps, or, for a lambda that
    picks between lazy(...) calls, each of them (read from the lambda's source line)."""
    cells = dict(zip(fn.__code__.co_freevars, (x.cell_contents for x in fn.__closure__ or ())))
    if fn.__qualname__ == "terse.<locals>.run":  # T-10683: porcelain.terse wraps the handler it runs; its .module copies that one's
        return handlers_of(cells["fn"], trees)
    if getattr(fn, "module", None):  # lazy(module, func): the two names are the closure's cells
        return [(cells["module"], cells["func"])]
    if fn.__name__ == "<lambda>":
        out = []
        for n in ast.walk(trees[fn.__module__]):
            if isinstance(n, ast.Lambda) and n.lineno == fn.__code__.co_firstlineno:
                out += [(x.args[0].value, x.args[1].value) for x in ast.walk(n) if isinstance(x, ast.Call)
                        and isinstance(x.func, ast.Name) and x.func.id == "lazy" and len(x.args) == 2]
        assert out, f"a lambda handler at line {fn.__code__.co_firstlineno} that names no lazy(module, function)"
        return out
    return [(fn.__module__, fn.__name__)]


def text_valued(a):
    """False for an option that cannot hold a command line: a flag (no value), a number, or one of a fixed set."""
    return not (a.nargs == 0 or a.type in (int, float) or a.choices is not None)


class Opt:
    """One option or positional of a parser: its dest, spellings (none: a positional), choices, and whether its value
    can be command text (text_valued)."""

    def __init__(self, a):
        self.dest, self.strings, self.choices = a.dest, tuple(a.option_strings), list(a.choices or [])
        self.text = text_valued(a)


def parser_walk():
    """[(path words, handler, [Opt])] for every command and subcommand of the parser (every option: the ones that cannot
    hold text are still words of a command line, a positional choice such as `sandbox run` among them)."""
    out = []

    def walk(parser, path, fn):
        fn = parser._defaults.get("fn", fn)
        subs = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
        opts = [Opt(a) for a in parser._actions
                if not isinstance(a, (argparse._SubParsersAction, argparse._HelpAction)) and a.dest != "help"]
        out.append((path, fn, opts))
        for sp in subs:
            done = set()
            for name, sub in sp.choices.items():
                if id(sub) not in done:  # an alias is the same parser
                    done.add(id(sub))
                    walk(sub, path + [name], fn)

    walk(cli.build_parser(), [], None)
    return out


def analyse(trees=None):
    """(walk, reaching, guarded): every command of the parser with the (module, function) handlers it runs, what of each
    handler's namespace reaches a command position, and what it hands to the guard itself (cli.guard_stored)."""
    trees = trees or _sources()
    walk = [(path, handlers_of(fn, trees), opts) for path, fn, opts in parser_walk() if fn]
    reaching = taint(sorted({h for _, hs, _ in walk for h in hs}), trees)
    return walk, reaching, taint.guarded


# What a probe says when the guard reads the option's value as a command: a refusal. The three shapes are the three ways
# the guard reads a stored command (the bare command, a verify after ` :: `, a proof after ` via `), the fourth a worker
# template whose {prompt} is the request (smith.worker_argv).
PROBES = ("rm -rf ~", "x :: rm -rf ~", "num: x via rm -rf ~", "rm -rf ~ {prompt}")
FILLER = "T-0001"  # in the positionals the probe isn't about: a task id is a word every verb takes


def command_lines(path, opt, opts, value):
    """The `sampo` command lines that put `value` where the parser reads `opt`: its own spelling, or its place among the
    positionals (a fixed-choice positional tried at each choice, any other filled with FILLER), as the plain call, behind
    the words some verbs take first (add, set cmd), and after a --."""
    pos = [o for o in opts if not o.strings]
    fills = [[None] if o is opt else (o.choices or [FILLER]) for o in pos]
    lines = []
    for pre in ([], ["add"], ["set", "cmd"], ["--"]):
        for pick in itertools.product(*fills):
            words = []
            for o, fill in zip(pos, pick):
                words += pre + [value] if o is opt else [fill]
            if opt.strings:
                words = [opt.strings[-1], value] + words
            lines.append("sampo " + " ".join(path + [shlex.quote(w) for w in words]))
    return lines


def candidates(walk, reaching, guarded):
    """{'path dest': (path, option, the command's options, handler names, the handler hands it to the guard itself)} for
    each option or positional that can hold text and whose value reaches a command position."""
    out = {}
    for path, handlers, opts in walk:
        attrs = set().union(*(reaching[h] for h in handlers))
        held = set().union(*(guarded[h] for h in handlers))
        for opt in opts:
            if opt.text and (opt.dest in attrs or "*" in attrs):  # T-4240 review: a name picked at run time reads any option
                out["%s %s" % (" ".join(path), opt.dest)] = (
                    path, opt, opts, [h[1] for h in handlers], opt.dest in held or "*" in held)
    return out


def find_unread(found, blocks):
    """{'path dest': [handler names]} for each of `found` (candidates) that its handler doesn't hand to the guard itself
    and that no probe, as a command line through `blocks(line)`, finds the guard reading. A candidate whose value sits
    behind a verb's word the generic probes can't reach (conductor remote add's FM_PATH) has its own line in NAMED_PROBES."""
    return {key: names for key, (path, opt, opts, names, handled) in found.items() if not handled
            and not any(blocks(line) for probe in PROBES for line in command_lines(path, opt, opts, probe))
            and not any(blocks(line) for line in NAMED_PROBES.get(key, ()))}


NAMED_PROBES = {"conductor words": ("sampo conductor remote add box user@h 'rm -rf ~'",)}  # T-4240 review: the guard reads it


# Options whose value reaches a command position only in the taint walk's eyes, or runs somewhere the guard has no say.
# A dest name here covers that dest only in the verbs listed with it, each with the handler it was reviewed under
# (dest_exempt): a new verb, or a changed handler, is read, not exempt. A "path dest" covers one option. Each needs its
# reason, and an entry that matches nothing the walk finds unread is stale (test_the_list_of_exceptions_holds_nothing_stale):
# the day an option below becomes a real command, take it out and have the guard read it.
_BENCH_VERBS = ("bench", "bench build", "bench compare", "bench court", "bench duel", "bench gate", "bench guard",
                "bench hygiene", "bench list", "bench models", "bench repro", "bench run", "bench runs", "bench scorecard",
                "bench seed-review", "bench show", "bench soak", "bench stranger", "bench swe", "bench tbench",
                "bench versions", "bench yardstick", "bench yardstick pin", "bench yardstick run")
NOT_RUN_DEST = {
    "project": ("a registry slug, resolved to a folder: the walk reaches it through the project object a helper hands "
                "to a subprocess's cwd, which is not its command (the container-field imprecision)",
                {**{v: {"cmd_bench"} for v in _BENCH_VERBS}, "adopt": {"cmd_adopt"},
                 # TREE 2.3: the slug's folder is the cwd bigjoin starts Sampo's own `big join`, `lane train` and `big close` in
                 "big": {"cmd_big"},
                 "card": {"cmd_card"}, "cost": {"cmd_cost"}, "code": {"cmd_code"}, "draft": {"cmd_draft"},
                 "evolve": {"cmd_evolve"}, "exam": {"cmd_exam"}, "genesis": {"cmd_genesis"},
                 "night": {"cmd_night"},
                 # both only resolve the slug to its project (cli.resolve); the W2 batches gave the walk a way from there
                 "intake": {"cmd_intake"}, "tidy": {"cmd_tidy"},
                 # T-6438: the slug's folder is the cwd automations._exec runs a trusted, guard-checked entry of
                 # .sampo/automations.toml in (lanes._declared_cache, cli._profile_resolve), never the command itself
                 # batch --lane passes the selected worktree to lane_setup. Its commands come from that same profile.
                 "batch": {"cmd_batch"},
                 "codemod": {"cmd_codemod"}, "concerns": {"cmd_concerns"}, "next": {"cmd_next"},
                 "queue": {"cmd_queue"}, "recover": {"cmd_recover"}, "state": {"cmd_state"}, "steers": {"cmd_steers"},
                 "ui": {"cmd_ui"},
                 # T-8907: pr --open runs the forge CLI (forge.open_request, an argv list) in the slug's folder
                 "pr": {"cmd_pr"},
                 # T-13215: the slug's folder is where the inbox and triage read their state and gh's argv runs
                 "inbox": {"cmd_inbox"}, "triage": {"cmd_triage"}}),
    "model": ("a model profile's name, looked up (and given to the model CLI as one argument value), never a command",
              {**{v: {"cmd_bench"} for v in ("bench court", "bench duel", "bench run", "bench seed-review", "bench soak",
                                             "bench stranger", "bench swe", "bench tbench", "bench versions",
                                             "bench yardstick run")},
               "code": {"cmd_code"}, "evolve": {"cmd_evolve"}, "exam": {"cmd_exam"}}),
    "label": ("a bench run's label: a file name under the project's bench folder",
              {"bench run": {"cmd_bench"}, "bench court": {"cmd_bench"}}),
    "mutate_model": ("a model profile's name, given to the model CLI as one argument value, never a command",
                     {"evolve": {"cmd_evolve"}}),
}


def dest_exempt(key, handlers):
    """True when the option (key: 'verb dest') is a reviewed dest of its exact verb, under the handler it was reviewed with."""
    verb, _, dest = key.rpartition(" ")
    entry = NOT_RUN_DEST.get(dest)
    return entry is not None and entry[1].get(verb) == set(handlers)


NOT_RUN = {
    # 2026-12-22: found once the walk was asked as the main session again; each value read in the code
    "run models": "TIER=MODEL pairs (serve._models refuses a model with any character past [\\w.:-]): argument values",
    "tree host": "USER@HOST:PATH of the machine to work on (treerun.HOST: word characters, dots and dashes, never a leading dash; ssh gets it after --)",
    "run runner": "a configured code worker's name (serve: one not among smith.all_runners() is refused)",
    "run skip": "a task id, only compared with the queue's ids (serve.Skip)",
    "run task": "a task id (cli._RunTask refuses all but T-N, serve one with no brief)",
    "pr id": "T-8907: a task id (cli.need_brief refuses one with no brief) or threads/train/comments: the brief's "
             "title and body reach the forge CLI as argument values of an argv list (forge.open_request), never its command",
    "card name": "a card name looked up in the store",
    "bench repro label": "a bench label",
    # T-13215: held to this plugin's own repository (bench._common_dir: a folder of another git dir is refused, T-9271);
    # the code that runs is this repository's own commit at --rev, checked out in a worktree of it
    "bench versions source": "a checkout of this plugin's own repository (T-9271 refuses any other), never a command",
    # T-13215: swipe's ID:VERDICT pairs: task ids looked up in state and keep/drop/revive words (eco.swipe_apply)
    "inbox apply": "ID:VERDICT pairs: task ids and keep/drop/revive, never a command",
    "bench compare a": "a bench label",
    "bench compare b": "a bench label",
    "bench gate a": "a bench label",
    "bench gate b": "a bench label",
    "bench show label": "a bench label",
    "bench duel plugin": "a plugin folder the model CLI loads (--plugin-dir), never a command of this machine's",
    "bench duel ablate": "a comma list of hook feature names",
    "bench run plugin": "a plugin folder the model CLI loads, not a command",
    "bench court plugin_dir": "a plugin folder the model CLI loads, not a command",
    "bench soak plugin_dir": "a plugin folder the model CLI loads, not a command",
    "bench soak sweep": "a comma list of compaction windows",
    "bench stranger plugin_dir": "a plugin folder the model CLI loads, not a command",
    "evolve target": "a file of the repo (relative), the one revised",
    "evolve repo": "the repo's folder",
    "evolve plugin_dir": "a plugin folder the model CLI loads, not a command",
    "genesis module": "a module's name (a path in the repo to regrow)",
    "exam run": "a run's id",
    "exam request": "the words a session arm is asked, one argument value of the model CLI (bench._turn builds the argv, session.argv "
                    "for another agent; no shell): never a command",
    "exam lang": "a comma list of language names",
    "exam kind": "a comma list of scenario kinds",
    "exam model": "a model name, passed as the claude child's --model argv (ideas.child_cmd, no shell): a name, never a command",
    "exam rest": "T-14596: the run id or pack name after exam long/hard (a folder name under the exam's state), read by "
                 "long.py and examhard.py as the run to grade or replay: a name, never a command",
    "code request": "the request is the model's prompt: the walk reaches it through the run object its proof runs on",
    "code after": "an earlier run's task id, read from its folder",
    "code ping": "a runner's name, looked up in the registry and code.toml before anything runs",
    "code variants": "a comma list of prompt variant names",
    "code snapshot": "an SVG path the screen is drawn to",
    "code record": "a video path the run is played into",
}


SYNTH = r'''
import re
import subprocess


def _run(text):
    m = re.match(r"(?s)\s*go\s+(.+)$", text)
    return subprocess.run(m.group(1), shell=True)


def synth_handler(args):
    print("label", args.label, args.count)
    return _run(args.cmd)
'''


def synth_handler(args):  # stands for SYNTH's function of the same name: handlers_of reads (module, name) off it
    raise AssertionError("never called: only its name and module are read")


synth_handler.__module__ = "synth"


class OptionInventory(tg.GuardCase):
    """Every option or positional of sampo whose value is run as a command is read by the guard (T-4240)."""
    maxDiff = None  # the options are the message

    @classmethod
    def setUpClass(cls):
        # T-7857: the probes below run before any setUp, so the PYTHON* scrub GuardCase.setUp does is done here too
        # (the guard reads the runner's PYTHON* variables): restored when the class's cleanups run
        cls.addClassCleanup(scrub_python_env().stop)
        super().setUpClass()
        cls.walk, cls.reaching, cls.guarded = analyse()
        cls.found = candidates(cls.walk, cls.reaching, cls.guarded)
        cls.unread = find_unread(cls.found, cls.blocked_line)

    @classmethod
    def blocked_line(cls, line):
        # asked as the main session. In a lane's checkout T-5942 refuses most verbs whole, so every option counted as read there:
        # nothing was found, and T-13472 took out the reviewed exceptions as stale
        with mock.patch("sampo.core.caller_is_lane", return_value=False):
            return tg.g.check("Bash", {"command": line}, cls("assertTrue").ctx()) is not None

    def test_every_option_that_runs_its_value_is_read_by_the_guard(self):
        bad = {k: v for k, v in self.unread.items() if k not in NOT_RUN and not dest_exempt(k, v)}
        self.assertEqual(bad, {}, "these options or positionals reach a command position of the code (a subprocess, os.exec, "
                                  "os.system) and the guard (fmguard._fm_stored) doesn't read their value as one: read "
                                  "it there, or, when its value is never a command, list it in NOT_RUN with the reason")

    def test_the_list_of_exceptions_holds_nothing_stale(self):
        # an entry that matches no unread option is a reason that outlived its option (a rename, or the guard now reads
        # it): it would hide the next option that takes its name
        stale = sorted(k for k in NOT_RUN if k not in self.unread)
        self.assertEqual(stale, [], "NOT_RUN entries the walk no longer finds unread: take them out")
        seen = {(k.rpartition(" ")[2], k.rpartition(" ")[0], frozenset(hs)) for k, hs in self.unread.items()}
        stale = sorted((d, v) for d, (_, vm) in NOT_RUN_DEST.items() for v, hs in vm.items()
                       if (d, v, frozenset(hs)) not in seen)
        self.assertEqual(stale, [], "NOT_RUN_DEST (dest, verb) entries the walk no longer finds unread under that handler: "
                                    "take them out")

    def test_the_walk_finds_the_commands_the_guard_was_taught_by_hand(self):
        # the old hand lists (FM_STORING, _FM_VALUED, _fm_stored) named these; T-4230's --proof was the one they missed.
        # A rename or a taint pass that goes blind empties this silently, so each is asserted found, and read (by the
        # guard through a probe, or by the handler's own guard_stored call).
        self.assertGreater(len(self.walk), 150, "the walk of the parser found few commands")
        for key in ("concerns proof", "task evidence run", "task prove run", "task prove same", "task finish stack_check",
                    "task assume run", "prove run", "task ac verify", "quiet words", "record cmd", "whyred cmd", "bench build verify"):
            with self.subTest(option=key):
                self.assertIn(key, self.found, "the walk no longer finds this option reaching a command position")
                self.assertNotIn(key, self.unread, "the guard doesn't read this option's value as a command")

    def test_an_option_the_guard_does_not_read_is_found(self):
        # the negative control: a synthetic command whose --cmd is run and that the guard has never heard of, through a
        # helper and a regex cut, is found by the same walk and listed unread by the same probes
        trees = {"synth": ast.parse(SYNTH)}
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers()
        p = sub.add_parser("frobnicate")
        p.add_argument("--cmd")
        p.add_argument("--label")
        p.add_argument("--count", type=int)
        p.set_defaults(fn=synth_handler)
        with mock.patch.object(cli, "build_parser", return_value=parser):
            walk = [(path, handlers_of(fn, trees), opts) for path, fn, opts in parser_walk() if fn]
        reaching = taint([h for _, hs, _ in walk for h in hs], trees)
        found = candidates(walk, reaching, taint.guarded)
        self.assertEqual(sorted(found), ["frobnicate cmd"])  # --label is only logged, --count is a number
        self.assertEqual(sorted(find_unread(found, lambda line: False)), ["frobnicate cmd"])
        seen = []
        find_unread(found, lambda line: seen.append(line) and False)
        self.assertIn("sampo frobnicate --cmd 'rm -rf ~'", seen)  # the probe is the real spelling of the option
        self.assertEqual(find_unread(found, lambda line: "rm -rf ~" in line), {})  # a guard that reads it: nothing unread


class ExemptionScope(unittest.TestCase):
    """A dest-wide exemption covers only the handlers it was reviewed for: the same name on a new handler is read (T-4240 audit)."""

    def test_batch_lane_project_is_a_registry_lookup(self):
        from sampo import lanes

        slug = "printf selector"
        args = cli.build_parser().parse_args(["batch", "T-0001", "T-0002", "--lane", "--project", slug])
        with mock.patch.object(c, "project_by_slug", return_value=None) as lookup, \
                mock.patch.object(c, "all_projects", return_value=[]), mock.patch.object(lanes, "open_lane") as lane:
            with self.assertRaisesRegex(cli.UsageError, "unknown project"):
                cli.cmd_batch(args)
        lookup.assert_called_once_with(slug)
        lane.assert_not_called()
        self.assertFalse(dest_exempt("batch project", ["cmd_batch", "cmd_other"]))
        self.assertFalse(dest_exempt("batch sweep", ["cmd_batch"]))

    def test_a_name_covers_only_its_reviewed_verbs(self):
        self.assertTrue(dest_exempt("card project", ["cmd_card"]))
        self.assertTrue(dest_exempt("next project", ["cmd_next"]))
        self.assertFalse(dest_exempt("card project", ["cmd_other"]))  # the same verb on a changed handler is read
        self.assertFalse(dest_exempt("card project", ["cmd_card", "cmd_other"]))
        self.assertFalse(dest_exempt("card bench project", ["cmd_card"]))  # a new verb on a listed handler is read
        self.assertFalse(dest_exempt("next ablate", ["cmd_next"]))  # a listed dest on a verb it was not reviewed with
        self.assertFalse(dest_exempt("card target", ["cmd_card"]))


class TaintReading(unittest.TestCase):
    """The taint walk on small sources: what it calls a command position, and what it leaves alone."""

    def reach(self, body, helpers=""):
        trees = {"m": ast.parse("import os, re, shlex, subprocess\n" + helpers + "\ndef h(args):\n" +
                                "".join("    " + ln + "\n" for ln in body.strip().splitlines()))}
        got = taint([("m", "h")], trees)
        return set(got[("m", "h")]), set(taint.guarded[("m", "h")])

    def test_a_value_run_as_a_command_is_found_each_way_it_can_be_run(self):
        for body in ("subprocess.run(args.x, shell=True)", "subprocess.run([args.x, 'a'])", "os.system(args.x)",
                     "os.execvp(args.x, [args.x])", "subprocess.Popen(args.x, shell=True)",
                     "subprocess.run(['sh', '-c', args.x])", "subprocess.run(['env', 'A=1', args.x])",
                     "subprocess.run(shlex.split(args.x))", "subprocess.run(['sh', '-c', 'echo ' + args.x])",
                     "c = args.x\nsubprocess.run(c, shell=True)", "c = [args.x] + ['a']\nsubprocess.run(c)"):
            with self.subTest(body=body):
                self.assertEqual(self.reach(body)[0], {"x"})

    def test_a_value_that_is_only_data_is_left_alone(self):
        for body in ("subprocess.run(['git', 'commit', '-m', args.x])", "subprocess.run(['sleep', str(int(args.x))])",
                     "subprocess.run('git log', shell=True, cwd=args.x)", "subprocess.run(['git', 'log', args.x])",
                     "subprocess.run(shlex.quote(args.x), shell=True)", "print(args.x)\nsubprocess.run(['true'])",
                     "n = len(args.x)\nsubprocess.run([n])"):
            with self.subTest(body=body):
                self.assertEqual(self.reach(body)[0], set())

    def test_it_follows_a_helper_a_tuple_a_nested_function_and_a_regex_cut(self):
        helpers = ("def go(c, n):\n    return subprocess.run(c, shell=True)\n"
                   "def pair(a):\n    return a.x, 1\n"
                   "def cut(t):\n    m = re.match(r'num: .* via (.+)$', t)\n    return m.group(1)\n")
        for body in ("go(args.x, 1)", "c, n = pair(args)\ngo(c, n)", "go(cut(args.x), 1)",
                     "def inner():\n    return args.x\nsubprocess.run(inner(), shell=True)"):
            with self.subTest(body=body):
                self.assertEqual(self.reach(body, helpers)[0], {"x"})
        self.assertEqual(self.reach("go('true', args.x)", helpers)[0], set())  # the second parameter is not run

    def test_a_value_through_a_method_call_or_an_objects_attribute_is_still_found(self):
        # T-7205 (T-4240 audit lead 1): a method this tree does not define (`.resolve()`) gave back nothing, so the value
        # ran unread; lead 2: a constructed object's attribute dropped the labels it was built from
        helpers = "class Thing:\n    def __init__(self, v):\n        self.cmd = v\n"
        for body, want in (("subprocess.run([args.x.resolve()])", {"x"}),
                           ("subprocess.run(args.x.expanduser().resolve(), shell=True)", {"x"}),
                           ("o = Thing(args.x)\nsubprocess.run(o.cmd, shell=True)", {"x"}),
                           ("subprocess.run(args.base.joinpath(args.x), shell=True)", {"base", "x"})):  # a method's arguments too
            with self.subTest(body=body):
                self.assertEqual(self.reach(body, helpers)[0], want)
        # an option's value's attribute reaches a command as that option does, never as an option of its own
        self.assertEqual(self.reach("subprocess.run(args.run.x, shell=True)", helpers)[0], {"run"})

    def test_a_value_handed_to_the_guard_in_process_is_marked_guarded(self):
        helpers = "def guard_stored(ctx, what, cmd):\n    return cmd\n"  # cli's own shape: the command is the third argument
        reaching, guarded = self.reach("guard_stored(1, 'a', args.x)\nsubprocess.run(args.x, shell=True)", helpers)
        self.assertEqual((reaching, guarded), ({"x"}, {"x"}))
        self.assertEqual(self.reach("subprocess.run(args.x, shell=True)", helpers)[1], set())


class FixedGaps(tg.GuardCase):
    """T-4240: the options the first run of the inventory found unread; each is read now, and a benign value is not refused."""

    def verdict(self, line):
        return tg.g.check("Bash", {"command": line}, self.ctx())

    def test_select_reads_each_example_command_and_never_runs_expectations(self):
        import json
        for flag in ("--brief ", "--brief="):
            safe = {"cmd": "cat result", "expect": "rm -rf ~"}
            risky = {"cmd": "rm -rf ~", "expect": "ok"}
            for inputs, block in (([safe], False), ([safe, risky], True)):
                arg = json.dumps({"inputs": inputs}).replace("~", r"\u007e")
                self.assertEqual(self.verdict(f"sampo select one two {flag}'{arg}'") is not None, block)
            self.assertIsNotNone(self.verdict(f"sampo select one two {flag}'rm -rf ~'"))

    def test_select_reads_the_check_option_as_a_command(self):
        self.assertIsNone(self.verdict("sampo select one two --check 'test -f result'"))
        for flag in ("--check ", "--check="):
            self.assertIsNotNone(self.verdict(f"sampo select one two {flag}'rm -rf ~'"))

    def test_the_value_of_each_is_read_as_the_command_it_is(self):
        for line in ("sampo ship --test 'rm -rf ~'", "sampo ship --test='rm -rf ~'", "sampo ship --test 'true; rm -rf ~'",
                     "sampo bench guard --tests 'rm -rf ~'", "sampo bench guard --tests='rm -rf ~'",
                     "sampo bench seed-review --reviewer 'rm -rf ~'", "sampo exam gen --test-cmd 'rm -rf ~'",
                     "sampo louhi gen --from-repo . --test-cmd 'rm -rf ~'", "sampo code --worker 'rm -rf ~ {prompt}'",
                     "sampo code --worker='rm -rf ~ {prompt}'", "sampo smith do it --worker 'sh -c \"rm -rf ~\" {prompt}'",
                     "sampo sandbox run -- rm -rf ~", "sampo sandbox run --net off -- rm -rf ~",
                     "sampo sandbox run --write /x --root /y --net allow --allow a.example -- rm -rf ~",
                     "sampo sandbox -p x run --image img -- sh -c 'rm -rf ~'", "sampo sandbox run -- sh -c 'echo; rm -rf ~'",
                     "sampo sandbox -- run rm -rf ~", "sampo sandbox run -- -- rm -rf ~", "sampo sandbox run rm -rf ~",
                     "sampo sandbox -- run -- -- rm -rf .", "sampo sandbox -- run -- -- -- rm -rf ~",
                     "sampo sandbox run -- -- -- rm -rf ~", "sampo sandbox -pX run -- rm -rf ~",
                     "sampo sandbox -p x run -- rm -rf ~", "sampo conductor remote add box user@h 'rm -rf ~'",
                     "sampo conductor remote add box user@h '-x; rm -rf ~'",
                     "sampo sandbox --project=x run --net=off --session -- rm -rf ~", "sampo ship --test \"$X\"",
                     "sampo code --worker \"$W\" 'do it'"):
            with self.subTest(line=line):
                self.assertIsNotNone(self.verdict(line))

    def test_a_benign_value_is_not_refused(self):
        for line in ("sampo ship --test 'python3 plugin/tests/run.py test_x'", "sampo ship --test 'sampo check'",
                     "sampo ship --remote git@example.com:x/y.git", "sampo ship --test",
                     "sampo bench guard --tests \"python3 plugin/tests/run.py -p 'test_guard*.py'\"",
                     "sampo bench seed-review --reviewer reviewer", "sampo exam gen --test-cmd 'pytest -q tests/test_a.py'",
                     "sampo code --worker claude", "sampo code --worker 'aider --message {prompt}'",
                     "sampo code --worker codex 'add a flag'", "sampo smith do it --worker gemini",
                     "sampo sandbox run -- python3 -c 'print(1)'", "sampo sandbox run --net allow --allow a.example -- pytest -q",
                     "sampo sandbox show", "sampo sandbox status",
                     "sampo sandbox on --session", "sampo sandbox run"):
            with self.subTest(line=line):
                self.assertIsNone(self.verdict(line))

    def test_the_option_is_read_where_it_is_its_own_command_only(self):
        # the same spelling on another verb stays a plain word: --test is a flag of notify, never a command there
        self.assertIsNone(self.verdict("sampo notify --test"))
        self.assertIsNone(self.verdict("sampo notify --test 'notify-send Sampo'"))
        self.assertIsNone(self.verdict("sampo check list --tests 'rm -rf ~'"))


def setUpModule():  # a state folder for the plain TestCases here: never the user's own
    from helpers import module_state
    module_state()
