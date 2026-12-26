"""T-14595: which sampo lib modules reach a test gate (a cargo build, or a headless browser), solved once per lib and kept on disk.

A test class routes home when its own module calls a gate, or names a helper that reaches one. A helper reaches a gate when a
def in it calls one, or reads a name (or an attribute of an imported module) that reaches one: the import of a module alone
does not count, so a module that imports a gated helper but never uses it is not gated. The lib is parsed and walked once, and
both gates are solved from that walk as a least fixed point over those references (a cycle or a chain of any depth is exact, so
the lib needs no depth cap). Everything is kept in one file under a key of every lib file's module name, mtime and size: the
lib's tables, and each test module's answer. A process reads the file once and writes it once at exit. A test module's own
imports are looked up in the table; the helper modules beside the tests are followed _HOPS deep. The most recent test module
stays in memory so the two gates of one class share a parse."""
import ast
import atexit
import hashlib
import json
import os
import re
import stat
import tempfile
import time

LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # plugin/lib: the folder holding the sampo package
PKG = os.path.join(LIB, "sampo")
# the two gates: a cargo build and a headless browser, in this order. The one source: workers.CARGO_CALLS and BROWSER_CALLS read it.
GATE_CALLS = (frozenset({"build_fast", "cargo_build", "fast_bin", "find_cargo"}), frozenset({"devtools", "find_browser", "headless_chrome", "playwright"}))
# a program a helper runs by name (argv ["cargo", "build"], "/usr/bin/cargo", a shell string "cd x && cargo build") reaches the
# same gate as the call that wraps it
GATE_PROGRAMS = (frozenset({"cargo"}), frozenset())
_SEGMENT = re.compile(r"&&|\|\||[;|&\n]")  # a shell string is split into its commands here
_PREFIX = frozenset({"env", "time", "nice", "exec", "sudo", "command", "timeout", "xargs", "sh", "bash", "zsh", "dash"})  # words that come before the program in a command (a shell's own -c script follows it)
_HOPS = 8  # a helper beside the tests is followed this many modules deep
_KEPT = 4  # the kept files of other lib trees (a lane's lib differs from trunk's): the newest this many stay
_VERSION = "12"  # bump when the meaning of a stored answer changes, so a kept answer is never read under a new rule
_FILES = []  # the lib's (module, path, is a package) list, read once per process
_KEY = []  # the lib key, computed once per process
_TABLES = {}  # gate label -> table, read or solved once per process
_SIBS = {}  # helper path -> (stamp, facts): a helper beside the tests is parsed once per process
_MODS = {}  # gate label -> {test module path: entry}: read from the file once, changed in memory, written at exit
_TESTS = {}  # one source digest -> (tree, bindings, used names) or None, shared by adjacent gates
_STATE = {"disk": None, "dirty": False, "path": None}


def _label(calls):
    return ",".join(sorted(calls))


def lib_files():
    if not _FILES:
        out = []
        for dirpath, dirnames, filenames in os.walk(PKG):
            dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
            for fn in sorted(filenames):
                if not fn.endswith(".py"):
                    continue
                path = os.path.join(dirpath, fn)
                parts = os.path.relpath(path, LIB)[:-3].split(os.sep)
                pkg = parts[-1] == "__init__"
                if pkg:
                    parts = parts[:-1]
                out.append((".".join(parts), path, pkg))
        _FILES.extend(sorted(out))
    return _FILES


def file_stamp(path):
    """(mtime_ns, ctime_ns, size) of a regular file (the ctime moves with a same-size edit that keeps its mtime: cp -p, rsync -t); None when there is none, or it is a link, a folder or a FIFO."""
    try:
        st = os.lstat(path)
    except OSError:
        return None
    return (st.st_mtime_ns, st.st_ctime_ns, st.st_size) if stat.S_ISREG(st.st_mode) else None


def stamp_ok(path, stored):
    """True when the file at `path` still has the stamp `stored` (a list after a round trip through the file, or None)."""
    now = file_stamp(path)
    return (list(now) if now else None) == (list(stored) if stored else None)


def lib_key():
    """A digest of every lib file's module name and stamp (file_stamp), and of the table version: one stat walk per process."""
    if not _KEY:
        h = hashlib.sha1(_VERSION.encode())
        for mod, path, _pkg in lib_files():
            h.update(f"{mod} {file_stamp(path)}\n".encode())
        _KEY.append(h.hexdigest())
    return _KEY[0]


def runs_program(text, programs):
    """True when the string `text` runs one of `programs` as a command: the whole string is the program (argv element, or a path
    to it), or a command of a shell string starts with it (after env assignments and words like env or nice). A word inside prose
    ("install cargo first") runs nothing."""
    # Most constants are unrelated to the tool. A command or path must contain its basename.
    if not any(program in text for program in programs):
        return False
    for seg in _SEGMENT.split(text):
        for word in seg.split():
            word = word.strip("\"'")
            if word in _PREFIX or "=" in word or word.startswith("-") or word.isdigit():  # bash -c 'cargo build', timeout 60 cargo: the program is a later word
                continue
            if os.path.basename(word) in programs:
                return True
            break
    return False


def _parse_text(src):
    try:
        return ast.parse(src)
    except (SyntaxError, ValueError):
        return None


def _parse(path):
    try:
        with open(path, "rb") as f:
            return _parse_text(f.read().decode("utf-8", "replace"))
    except OSError:
        return None


def _from_binds(node, base):
    """(bound name, module, name) per name of a from-import; a relative import resolves against the module's package."""
    mod = node.module or ""
    if node.level:
        parts = base.split(".") if base else []
        if node.level - 1 > len(parts):
            return []
        kept = parts[:len(parts) - (node.level - 1)]
        mod = ".".join(p for p in [*kept, mod] if p)
    return [(a.asname or a.name, mod, a.name) for a in node.names]


def _walk(root):
    """Breadth first, preserving import order. Both scans ignore contexts and aliases.
    Imports carry their own alias list, and only the receiver of an attribute can contain more references."""
    out, node_t = [root], ast.AST
    leaves = (ast.Name, ast.Constant, ast.alias, ast.Import, ast.ImportFrom)
    for n in out:
        if isinstance(n, leaves):
            continue
        if isinstance(n, ast.Attribute):
            out.append(n.value)
            continue
        for f in n._fields:
            if f == "ctx":
                continue
            v = getattr(n, f, None)
            if isinstance(v, list):
                for item in v:
                    if isinstance(item, node_t):
                        out.append(item)
            elif isinstance(v, node_t):
                out.append(v)
    return out


def _chain(x, seen):
    """The dotted names a Name or an Attribute chain spells, every prefix of it (`a.b.c`: a, a.b, a.b.c); [] when it does not start
    at a Name. Every attribute of the chain goes into `seen`, so the walk never spells an inner node of a chain it has done."""
    if id(x) in seen:
        return []
    parts, cur = [], x
    while isinstance(cur, ast.Attribute):
        seen.add(id(cur))
        parts.append(cur.attr)
        cur = cur.value
    if not isinstance(cur, ast.Name):
        return []
    acc = cur.id
    out = [acc]
    for part in reversed(parts):
        acc = f"{acc}.{part}"
        out.append(acc)
    return out


def _module(tree, module, is_pkg):
    """One walk per top-level statement: (for each gate in GATE_CALLS, whether the module calls one of its names anywhere; {top-level
    def or class: (for each gate, whether it calls one; the dotted names it reads)}; [(bound name, module, attribute or None)] for
    every import). A Name or an Attribute chain spells every prefix of itself: `fastbuild.repair` reads fastbuild and
    fastbuild.repair."""
    base = module if is_pkg else module.rpartition(".")[0]
    direct, defs, binds = [False] * len(GATE_CALLS), {}, []
    for n in tree.body:
        hits, used, seen = [False] * len(GATE_CALLS), set(), set()
        for x in _walk(n):
            if isinstance(x, ast.Call):
                f = x.func
                name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", None)
                for i, cs in enumerate(GATE_CALLS):
                    if name in cs:
                        hits[i] = True
            elif isinstance(x, ast.Constant) and isinstance(x.value, str):
                for i, ps in enumerate(GATE_PROGRAMS):
                    if ps and runs_program(x.value, ps):
                        hits[i] = True
            elif isinstance(x, ast.Name):
                used.add(x.id)
            elif isinstance(x, ast.Attribute):
                used.update(_chain(x, seen))
            elif isinstance(x, ast.Import):
                binds.extend((a.asname or a.name, a.name, None) for a in x.names)
            elif isinstance(x, ast.ImportFrom):
                binds.extend(_from_binds(x, base))
        direct = [a or b for a, b in zip(direct, hits)]
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defs[n.name] = (tuple(hits), used)
    return tuple(direct), defs, binds


def _resolve(mod, attr, names, sibling):
    """What an import reaches: ("lib", module, name or None) for a sampo lib module (None: the module itself, a name: that name of
    it), ("sib", module, name or None) for a helper beside the tests (sibling(module) says whether there is one), or None."""
    if attr == "*":
        attr = None
    if attr is not None and mod and f"{mod}.{attr}" in names:
        return ("lib", f"{mod}.{attr}", None)
    if mod in names:
        return ("lib", mod, attr)
    if mod and sibling is not None and sibling(mod):
        return ("sib", mod, attr)
    return None


def _refs(used, binds):
    """The (bound name, kind, module, name) references a set of dotted names makes through its imports `binds` ({bound: (kind,
    module, attr or None)}): a module binding's attribute (fastbuild.repair), or a name binding (_fast). One pass over `used`
    for all the bindings at once."""
    out = set()
    for s in used:
        parts = s.split(".")
        for i in range(1, len(parts) + 1):
            key = ".".join(parts[:i])
            b = binds.get(key)
            if b is None:
                continue
            kind, target, attr = b
            if attr is None:
                if i < len(parts):
                    out.add((key, kind, target, parts[i]))
            elif i == len(parts):
                out.add((key, kind, target, attr))
    return out


def _lib_ref_hit(target, name, t):
    """A lib reference hits when that name is a def of the module that reaches, or a submodule that reaches."""
    return bool(t["defs"].get(target, {}).get(name)) or bool(t["mods"].get(f"{target}.{name}"))


def _solve_all():
    """The tables of every gate in GATE_CALLS: {"mods": {module: it reaches the gate}, "defs": {module: {def: it reaches}}}, each
    the least fixed point over the lib's references. The lib is parsed once and walked once for all the gates. A def reaches when
    it calls a gate or reads a reaching reference; a module reaches when it calls a gate itself or one of its defs does."""
    files = lib_files()
    names = {m for m, _p, _k in files}
    direct, defs, binds = {}, {}, {}
    for mod, path, is_pkg in files:
        tree = _parse(path)
        if tree is None:
            direct[mod], defs[mod], binds[mod] = (False,) * len(GATE_CALLS), {}, {}
            continue
        direct[mod], defs[mod], raw = _module(tree, mod, is_pkg)
        binds[mod] = {}
        for b, m, a in raw:
            e = _resolve(m, a, names, None)
            if e:
                binds[mod][b] = e
    refs = {m: {n: _refs(used, binds[m]) for n, (_h, used) in defs[m].items()} for m in defs}
    tables = []
    for i in range(len(GATE_CALLS)):
        dreach = {m: {n: hits[i] for n, (hits, _used) in defs[m].items()} for m in defs}
        mods = {m: direct[m][i] for m in defs}
        t = {"mods": mods, "defs": dreach}
        changed = True
        while changed:
            changed = False
            for m in defs:
                for n in defs[m]:
                    if not dreach[m][n] and any(_lib_ref_hit(target, name, t) for _b, _k, target, name in refs[m][n]):
                        dreach[m][n] = changed = True
                if not mods[m] and any(dreach[m].values()):
                    mods[m] = changed = True
        tables.append(t)
    return tables


def _cache_path():
    """The kept file of this lib, once per process: one file per lib key, so two lib trees on one HOME never overwrite each other.
    "" when there is no absolute cache folder (no HOME and no XDG_CACHE_HOME: expanduser gives the literal "~"): nothing is kept."""
    if _STATE["path"] is None:
        root = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
        _STATE["path"] = os.path.join(root, "sampo", f"gate-reach-{lib_key()[:16]}.json") if os.path.isabs(root) else ""
    return _STATE["path"]


def _prune(path):
    """Keep the newest _KEPT files of other lib trees beside `path` (this one is never removed), and drop the unkeyed file an
    older version wrote."""
    folder = os.path.dirname(path)

    def mtime(p):  # a file a concurrent writer renames or removes after the listing is skipped, not the whole prune
        try:
            return os.stat(p).st_mtime
        except OSError:
            return None
    try:
        names = os.listdir(folder)
    except OSError:
        return
    others = [(t, p) for p in (os.path.join(folder, f) for f in names
                               if re.fullmatch(r"gate-reach-[0-9a-f]{16}\.json", f) and os.path.join(folder, f) != path)
              if (t := mtime(p)) is not None]
    others.sort(reverse=True)
    stale = [p for p in (os.path.join(folder, f) for f in names if f.startswith(".gate-reach-"))  # a write killed between
             if (t := mtime(p)) is not None and time.time() - t > 3600]  # mkstemp and replace leaves one of these
    for old in [p for _t, p in others[_KEPT:]] + [os.path.join(folder, "gate-reach.json")] + stale:
        try:
            os.unlink(old)
        except OSError:
            pass  # gone already, or cannot be removed: it costs disk, never an answer


def _disk():
    """The kept file, read once per process: {"key": lib key, "version", "tables": {...}, "modules": {...}}, or {} when it is
    unreadable or was kept under another lib key or table version (then nothing in it is trusted)."""
    if _STATE["disk"] is None:
        data = {}
        try:
            with open(_cache_path(), encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict) and loaded.get("key") == lib_key() and loaded.get("version") == _VERSION:
                data = loaded
        except (OSError, ValueError):
            pass
        _STATE["disk"] = data
    return _STATE["disk"]


def _tables():
    """The tables of every gate, in GATE_CALLS order: read from the kept file, or solved once for all gates (and kept)."""
    if not _TABLES:
        kept = _disk().setdefault("tables", {})
        labels = [_label(c) for c in GATE_CALLS]
        if all(lb in kept for lb in labels):
            solved = [kept[lb] for lb in labels]
        else:
            solved = _solve_all()
            for lb, t in zip(labels, solved):
                kept[lb] = t
            _mark_dirty()
        _TABLES.update(zip(labels, solved))
    return [_TABLES[_label(c)] for c in GATE_CALLS]


def recall(label, path):
    """The kept answer for the test module `path` under the gate `label`, or None (no entry, or the lib has changed)."""
    if label not in _MODS:
        _MODS[label] = dict(_disk().get("modules", {}).get(label, {}))
    return _MODS[label].get(path)


def remember(label, path, entry):
    """Keep the answer for the test module `path` under the gate `label`; the file is written once, at exit."""
    _MODS.setdefault(label, dict(_disk().get("modules", {}).get(label, {})))[path] = entry
    _mark_dirty()


def _flush():
    path = _cache_path() if _STATE["dirty"] else ""
    if not path:
        return
    data = _disk()
    try:
        tables = {**data.get("tables", {}), **_TABLES}
        modules = {**data.get("modules", {}), **_MODS}
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".gate-reach-")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump({"key": lib_key(), "version": _VERSION, "tables": tables, "modules": modules}, f)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        _prune(path)
    except OSError:
        pass  # the answers are solved again next time: a file that cannot be written costs time, never an answer


_ARMED = []


def _mark_dirty():
    """The answers are written once, at exit, and the exit hook is registered on the first kept answer, not at import: importing
    this module (load_code imports every module of the lib) changes nothing a process can see (test_load_code_import_is_free)."""
    _STATE["dirty"] = True
    if not _ARMED:
        _ARMED.append(True)
        atexit.register(_flush)


class _Ctx:
    """One test module's walk: the helpers beside the tests, and the files it looked at with their stamps."""

    def __init__(self, tests, i):
        self.resolved = {}  # sibling name -> facts bound for this walk only
        self.tests, self.i = tests, i  # i: the gate's index in GATE_CALLS
        self.touched = {}  # path -> stamp (None when absent): a kept answer is checked against these
        self.names = {m for m, _p, _k in lib_files()}

    @property
    def t(self):
        """The lib's table for this gate: read or solved when a lib reference first needs it, not for a module that imports none."""
        return _tables()[self.i]

    def path(self, name):
        return os.path.join(self.tests, name + ".py")

    def sibling(self, name):
        if "." in name or name == "helpers":
            return False
        path = self.path(name)
        if path not in self.touched:
            self.touched[path] = file_stamp(path)
        return self.touched[path] is not None

    def bindings(self, raw):
        resolved = {}
        for b, m, a in raw:
            if e := _resolve(m, a, self.names, self.sibling):
                resolved[b] = e
        return resolved

    def facts(self, name):
        """(for each gate, whether the module calls one; {top-level def: (for each gate, whether it calls one; the dotted names it
        reads)}; {bound: resolved import}) or None."""
        if name in self.resolved:
            return self.resolved[name]
        path = self.path(name)
        stamp = file_stamp(path)
        self.touched[path] = stamp
        if stamp is None:
            return None
        if path not in _SIBS or _SIBS[path][0] != stamp:
            tree = _parse(path)
            if tree is None:
                return None
            _SIBS[path] = (stamp, _module(tree, name, False))
        # Cache syntax, not the previous caller's filesystem. Even absent imports
        # need a stamp in each dependent's record so new helpers change its route.
        direct, defs, raw = _SIBS[path][1]
        self.resolved[name] = (direct, defs, self.bindings(raw))
        return self.resolved[name]


def _ref_any(r, ctx, path):
    _bound, kind, target, name = r
    if kind == "lib":
        return _lib_ref_hit(target, name, ctx.t)
    return _sib_def(target, name, ctx, path)


def _sib_def(name, attr, ctx, path):
    if name in path or len(path) > _HOPS:
        return False
    f = ctx.facts(name)
    if f is None or attr not in f[1]:
        return False
    hits, used = f[1][attr]
    if hits[ctx.i]:
        return True
    return any(_ref_any(r, ctx, path | {name}) for r in _refs(used, f[2]))


def _test_scan(tree):
    """([(bound name, module, attribute or None)] per absolute import of a test module, `import a.b` binding a.b; every dotted name
    of a Name or an Attribute chain in the whole tree), from one walk."""
    binds, used, seen = [], set(), set()
    for x in _walk(tree):
        if isinstance(x, ast.Name):
            used.add(x.id)
        elif isinstance(x, ast.Attribute):
            used.update(_chain(x, seen))
        elif isinstance(x, ast.Import):
            binds.extend((a.asname or a.name, a.name, None) for a in x.names)
        elif isinstance(x, ast.ImportFrom) and x.module and not x.level:
            binds.extend((a.asname or a.name, x.module, a.name) for a in x.names if a.name != "*")
    return binds, used


def _test_facts(src):
    """Share the parse between adjacent gates. The per-module answers outlive this tree in _MODS."""
    key = hashlib.sha1(src.encode("utf-8", "replace")).digest()
    if key in _TESTS:
        return _TESTS[key]
    _TESTS.clear()  # Release the old tree before allocating the next one.
    tree = _parse_text(src)
    entry = None if tree is None else (tree, *_test_scan(tree))
    _TESTS[key] = entry
    return entry


def gated_text(src, tests, calls):
    """(aliases, touched, tree) for a test module's source: the names it binds to a helper that reaches the gate `calls`, the
    helper files it read with their stamps, and the parsed tree. aliases is None when the source does not parse.
    `import sampo.shot` binds the dotted name (never the bare "sampo" every class mentions); `from m import x` binds x."""
    import gc
    import threading
    # The syntax trees have no parent links. Repeated cycle scans while constructing
    # them cost seconds on a cold scan. Only defer when running alone.
    defer = gc.isenabled() and threading.active_count() == 1
    try:
        if defer:
            gc.disable()
        entry = _test_facts(src)
        if entry is None:
            return None, {}, None
        tree, binds, used = entry
        ctx = _Ctx(tests, GATE_CALLS.index(frozenset(calls)))
        resolved = ctx.bindings(binds)
        aliases = sorted({r[0] for r in _refs(used, resolved) if _ref_any(r, ctx, frozenset())})
        return aliases, ctx.touched, tree
    finally:
        if defer:
            gc.enable()
