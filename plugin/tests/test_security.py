"""T-6343: every Python helper Sampo starts with -c runs isolated (-I). Without -I, `python -c` puts the working
directory first on sys.path, so a json.py planted in a cloned repo is imported by Sampo's own child in place of the
stdlib one.
The scan finds each spawn of an interpreter with -c (an argv list or a shell string) in Sampo's own code and fails on
one without -I that is not on EXEMPT; the planted run shows the detached refresh child does not import from its cwd."""
import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import PLUGIN, SampoTestCase

from sampo import core as c, py

# the trees Sampo's own helpers are spawned from: a .py file anywhere in them, a shell script in the two that hold them
SCAN = ("lib", "bin", "hooks", "templates", "cards")
SHELL_TREES = ("bin", "hooks")

# (file under plugin/, enclosing function) -> why this spawn keeps the working directory on sys.path. Each one runs the
# repo's own code or a probe by design, so -I (which drops the cwd) would change what it runs or measures.
# The request named prove.py, relproof.py and infra.py. The other six run the user's own argv or Check command under
# python (train, lanes, live, steer_checks, rune, repro): the same rule, so -I would change what they run. This wider
# list is a DECISION taken in T-6343 fix round 1, not the brief's three: the lead's andon ruling (full autonomy) kept
# the wide list with no narrowing, so the ten entries stand (the three named, the six run the user's own argv or Check
# command). serve.py's _exec_self (T-7360, trunk) is the tenth, added when the lane merged trunk: the same re-exec as
# train's. Adding an entry is a decision: its reason goes here, and its count is exact.
# each key carries the exact number of spawns without -I that its function may hold: a new one in it fails the scan
EXEMPT = {
    ("lib/sampo/prove.py", "_prefix"): (1, "runs the repo's own test module by name: the repo's code is what it runs"),
    ("lib/sampo/relproof.py", "_python"): (1, "imports the project's build backend by name in the tree it builds (a "
                                              "backend-path names a module there)"),
    ("lib/sampo/infra.py", "sandbox_prefix"): (1, "a probe of unshare that runs `pass` and imports nothing from "
                                                  "the cwd"),
    ("lib/sampo/train.py", "reexec_on_new_code"): (2, "re-runs the process's own orig_argv (the command the user "
                                                      "typed) on new code: -I would change what it runs"),
    ("lib/sampo/lanes.py", "_reexec_if_code_changed"): (1, "re-runs the process's own orig_argv on new code (same as "
                                                           "reexec_on_new_code)"),
    ("lib/sampo/live.py", "cmd_live"): (1, "re-runs this server's own argv on new code (T-3852)"),
    ("lib/sampo/bus.py", "watch_reexec"): (1, "re-runs the watcher's own argv on new code (T-5199, as reexec_on_new_code)"),
    ("lib/sampo/workers.py", "run_pyargs"): (1, "runs one test class handed over by run.py (T-11091): the class runner "
                                                "imports the repo's tests from the tree, as run.py's own class spawn does"),
    ("lib/sampo/core.py", "steer_checks"): (1, "runs a task's Check command's arguments under python: the brief's "
                                               "command, which may name a module in its cwd"),
    ("lib/sampo/core.py", "_no_pytest"): (1, "asks whether the user's own python3 finds pytest, its user site included, "
                                              "which -I would hide; it runs from / and imports only the stdlib"),
    ("lib/sampo/rune.py", "_blind_row"): (1, "runs a task's Check command's arguments under python (as steer_checks)"),
    ("lib/sampo/repro.py", "_run_builder"): (1, "runs the repro brief's own build command with {out} filled in: the "
                                                "build tool's argv, not a helper"),
    ("lib/sampo/serve.py", "_exec_self"): (1, "re-execs the process's own orig_argv on new code (T-7360), as "
                                              "train's reexec_on_new_code: -I would drop the script's dir from sys.path"),
}

_PY_CONST = re.compile(r"python[\d.]*")  # a spelled interpreter: python, python3, python3.12
_PY_VAR = re.compile(r"py|pyexe|py_exe|python\w*|interp\w*")  # a name that holds an interpreter (py, python3); not exe,
# which is the alembic CLI in migrate.py (its -c names a config file, not code)
# an argv item the scan can't read: what a `+` joins to a list it can't see (`[py] + extra`), and what a `*x` spreads
UNKNOWN = ast.Starred(value=ast.Constant(value=None), ctx=ast.Load())
# a shell string that runs an interpreter with -c CODE: python3 -I -c "…", python3 -Bc "…", {quote(sys.executable)} -c '…'.
# An option whose value is the next word (-W ignore, -BW ignore) is a flag and its value both
_SHELL_C = re.compile(r"(?<![\w.-])(?P<py>python[\d.]*|\{[^{}]*executable[^{}]*\})"
                      r"(?P<flags>(?:[ \t]+-[A-Za-z]*[WX][ \t]+\S+|[ \t]+-[A-Za-z]+)*)"
                      r"[ \t]+-(?P<bundle>[A-Za-z]*)c[ \t]+[\"'{$]")


def _run_of(tok):
    """(the flag letters before it, 'c' or 'm') when a word runs code or a module: -c, -Bc, -cimport (the code is in the
    word), -m, -Im json. A word whose flags hold a valued option (-Wc, -Xc) is a value, not a run; a -- word is no run."""
    m = re.fullmatch(r"-([A-Za-z]*?)([cm])(.*)", tok)
    if not m or set(m.group(1)) & {"W", "X"}:
        return None
    return m.group(1), m.group(2)


def _word(node, consts=None):
    """The text of an argv word: a string literal, or a name bound to one (consts); None when the word isn't known."""
    if isinstance(node, ast.Name) and consts and node.id in consts:
        return consts[node.id]
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _is_python(node, aliases=frozenset()):
    if isinstance(node, ast.Attribute):
        return node.attr == "executable" and isinstance(node.value, ast.Name) and node.value.id == "sys"
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return bool(_PY_CONST.fullmatch(os.path.basename(node.value)))
    if isinstance(node, ast.Name):
        return bool(_PY_VAR.fullmatch(node.id)) or node.id in aliases
    return False


def _aliases(tree):
    """The names bound to an interpreter (`me = sys.executable`), to a fixed point: `you = me` binds one too. A loop
    name over a list of interpreters (`for exe in [sys.executable]`) is one too: every item must be python."""
    names = set()
    while True:
        more = {n.targets[0].id for n in ast.walk(tree) if isinstance(n, ast.Assign) and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name) and _is_python(n.value, names)}
        more |= {n.target.id for n in ast.walk(tree) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)
                 and isinstance(n.iter, (ast.List, ast.Tuple)) and n.iter.elts
                 and all(_is_python(e, names) for e in n.iter.elts)}
        if more <= names:
            return names
        names |= more


def _bound(node):
    """The names a function binds in its own body: its parameters, and every name it assigns or loops over."""
    return ({n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
            | {a.arg for a in ast.walk(node) if isinstance(a, ast.arg)})


def _consts(tree):
    """The names bound exactly once, to a string (`FLAG = "-B"`): the words an argv can hold by name. A name bound twice,
    or as a parameter or a loop target, is not a constant."""
    values, count = {}, {}
    for n in ast.walk(tree):
        if isinstance(n, ast.arg):
            count[n.arg] = count.get(n.arg, 0) + 2
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            count[n.id] = count.get(n.id, 0) + 1
        if (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)):
            values[n.targets[0].id] = n.value.value
    return {name: v for name, v in values.items() if count.get(name) == 1}


def _joined(node, subs):
    """The items of an argv built with `+` (`[py] + ["-c", code]`, `[py] + extra`), and whether one is an argv at all.
    A list operand's items join; any other operand is one UNKNOWN item. subs gets the nodes the scan still visits: a
    list operand's items, and any other operand itself (a call may hold a list of its own)."""
    if isinstance(node, (ast.List, ast.Tuple)):
        subs.extend(node.elts)
        return list(node.elts), isinstance(node, ast.List)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, la = _joined(node.left, subs)
        right, ra = _joined(node.right, subs)
        return left + right, la or ra
    subs.append(node)
    return [UNKNOWN], False


def _valued_next(word):
    """True when the word's last letter is -W or -X (-W, -BW): its value is the next word. -WI is -W with the value "I",
    so a -W or -X with letters after it takes none."""
    letters = word[1:] if re.fullmatch(r"-[A-Za-z]+", word) else ""
    for i, ch in enumerate(letters):
        if ch in "WX":
            return i == len(letters) - 1
    return False


def _c_spawns(elts, aliases=frozenset(), consts=None, argv=True):
    """For each interpreter an argv list runs with -c: the flags before that option (text, the bundled letters of its
    word included). A valued option (-W ignore, -BW ignore) takes its value with it, so the value is not read as the
    first word that ends the flags. A name or spread the scan can't read in the flag position (opt, *opts) is a flag
    it can't see: "*", and the scan reads on past it, so `[py, opt, "-c", code]` is still a -c spawn. A python argv
    whose run is unknown after a spread (`[py, *rest]`, or a `+` operand) yields its flags with "*": the run may be a
    -c. A name in that position is a script path, so a spread after it is its argv and is not read as a -c. The
    interpreter itself must be python (`[cmd, "-c", code]` is no hit). Only a list is an argv (argv False for a
    tuple). A -m spawn is scanned only for a sampo module (`-m sampo.train`): that module is Sampo's own and must be
    -I; any other -m runs the repo's code by design (regen's test runner, a user's check)."""
    for j, e in enumerate(elts):
        python = _is_python(e, aliases)
        if not python:
            continue
        k, flags, spread, named = j + 1, [], False, False
        while k < len(elts):
            word = _word(elts[k], consts)
            if word is None and isinstance(elts[k], (ast.Starred, ast.Name)):  # *opts, or a name the scan can't read:
                flags.append("*")  # a flag that may hold -I or a -c
                if isinstance(elts[k], ast.Name):
                    named = True  # a name is more likely a script path: a spread after it is its argv, not a -c
                spread = spread or (isinstance(elts[k], ast.Starred) and not named)
                k += 1
                continue
            if word is None or _run_of(word) is not None or not word.startswith("-"):  # a call or an f-string: a script
                break
            flags.append(word)
            k += 1
            if _valued_next(word):
                k += 1
        word = _word(elts[k], consts) if k < len(elts) else None
        run = _run_of(word) if word is not None else None
        module = _word(elts[k + 1], consts) if run and run[1] == "m" and k + 1 < len(elts) else None
        if run and run[1] == "c":
            yield flags + ["-" + run[0]]
        elif module and module.startswith("sampo"):  # T-6343: `-m sampo.x` runs the module with the cwd on sys.path too
            yield flags + ["-" + run[0]]
        elif python and argv and spread and not (run and run[1] == "m"):  # a spread before the script may be a -c
            yield flags + ["*"]


def _isolated(flags):
    """True when the flags (text) carry -I (the cwd off sys.path), alone or bundled (-IB). -P is no isolation here: a
    -c spawn with it is still checked. -W and -X take the rest of their word as a value (-WI is -W with the value "I"),
    so the letters after either are no flag."""
    for word in re.findall(r"(?<!\S)-([A-Za-z]+)", flags):
        for letter in word:
            if letter in "WX":
                break
            if letter == "I":
                return True
    return False


def _shell_flags(m):
    """The flags before a shell string's -c, its bundled letters included (python3 -Bc "…" has -B and -c). A valued
    option's value is dropped as the argv scan drops it: `-W -I -c` has no -I (-I is -W's value)."""
    words, out, k = m.group("flags").split(), [], 0
    while k < len(words):
        out.append(words[k])
        if _valued_next(words[k]):
            k += 1  # its value
        k += 1
    return " ".join(out) + " -" + m.group("bundle")


def _py_hits(src):
    """(line, enclosing function, isolated) for each -c spawn in a python file: an argv list, or a shell string that
    isn't a docstring (prose names `python3 -c` in a docstring or a prompt, and those are not spawns)."""
    tree = ast.parse(src)
    docs = {id(n.body[0].value) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    consts, hits = _consts(tree), []

    def visit(node, func, aliases):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            func = node.name
            # a name the function binds is its own: an interpreter alias of the module, or of another function, does not
            # reach in (alembic's `exe = "alembic"` is no alias for the loop over sys.executable in another function)
            aliases = (aliases - _bound(node)) | _aliases(node)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            subs = []
            items, argv = _joined(node, subs)
            if argv:  # `[py] + ["-c", code]`: one argv, read as the joined items; its lists are not spawns of their own
                for flags in _c_spawns(items, aliases, consts):
                    hits.append((node.lineno, func, _isolated(" ".join(flags))))
                for sub in subs:
                    visit(sub, func, aliases)
                return
        if isinstance(node, (ast.List, ast.Tuple)):
            for flags in _c_spawns(node.elts, aliases, consts, isinstance(node, ast.List)):
                hits.append((node.lineno, func, _isolated(" ".join(flags))))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            for m in _SHELL_C.finditer(node.value):
                hits.append((node.lineno, func, _isolated(_shell_flags(m))))
        for child in ast.iter_child_nodes(node):
            visit(child, func, aliases)

    visit(tree, "", _aliases(tree))
    return hits


def _text_hits(src):
    """(line, '', isolated) for each shell-string -c spawn in a script (a comment line is no spawn)."""
    hits = []
    for n, line in enumerate(src.splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        hits.extend((n, "", _isolated(_shell_flags(m))) for m in _SHELL_C.finditer(line))
    return hits


def _sources():
    """(path, 'py' or 'text') for each file the scan reads under plugin/."""
    for top in SCAN:
        for dirpath, dirnames, names in os.walk(os.path.join(PLUGIN, top)):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for name in names:
                path = os.path.join(dirpath, name)
                if name.endswith(".py"):
                    yield path, "py"
                elif os.path.basename(dirpath) in SHELL_TREES or top in SHELL_TREES or name.endswith(".sh"):
                    yield path, "text"
    for name in os.listdir(PLUGIN):
        if name.endswith(".sh"):
            yield os.path.join(PLUGIN, name), "text"


# the isolated helper spawns the request names, by file: a list of (cwd as written, env as written, -B given), one per
# isolated spawn in the file. The scan reads only argv, so this pins what each spawn runs from, with which env, and
# whether it writes no __pycache__ (-B). Five run from `/` (os.sep) with the detached env. louhi keeps `src` and
# racemetrics keeps the caller's empty temp dir: both are DEVIATIONS from the request's cwd=/, kept on purpose (the gate
# runner resolves its relative paths and git calls in the repo it gates; racemetrics' caller passes an empty dir that
# is never the tree), and they need the user's sign-off. louhi and racemetrics pass the caller's env (`env`) and -B.
# louhi's lane-drill review (T-11010) runs from `/` with the caller's env and no -B: it finds its project by the folder
# it is given (argv[5]), so its cwd is no part of what it runs.
# core.py has two isolated spawn calls: _runq_refresh (from /, detached env) and unrunnable's `python -m` probe, which
# keeps the repo's cwd (it asks whether the repo holds the module, as `python -m` does there). module_argv, the argv
# builder of the `-m sampo.*` runs (train, pilotsig: their callers choose the cwd), returns a list, not a call, and is
# pinned by test_module_argv_runs_the_module_isolated. py.py's `exe` is a loop name.
SPAWN_SITES = {
    "lib/sampo/cpu.py": [("os.sep", "c.detached_env()", False)],
    "lib/sampo/core.py": [("os.sep", "detached_env()", False),
                          ("cwd if os.path.isdir(cwd) else root", None, False)],
    # risk.py: two isolated spawns, the tell child (T-6343) and the rule nominator (T-5287), both from / with the detached env
    "lib/sampo/risk.py": [("os.sep", "c.detached_env()", False), ("os.sep", "c.detached_env()", False)],
    # doctor.py's second: the card jail's probe (T-5674), whose cwd is callcards._spawn's second argument, an empty mkdtemp
    "lib/sampo/doctor.py": [("os.sep", "c.detached_env()", False), (None, None, True)],
    "lib/sampo/fleet.py": [("os.sep", None, False)],  # T-6343: refusal's fleet refresh child, from / like the rest
    "lib/sampo/louhi.py": [("src", "env", True), ("os.sep", "env", False)],
    "lib/sampo/racemetrics.py": [("cwd", "env", True)],
    "lib/sampo/py.py": [("os.sep", None, False)],
}


def _isolated_spawns(src):
    """(cwd as written or None, env as written or None, -B given) for each call whose first argument is an argv list
    with -I and -c."""
    out = []
    for n in ast.walk(ast.parse(src)):
        if not (isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.List)):
            continue
        elts = n.args[0].elts
        if any(isinstance(e, ast.Constant) and e.value == "-I" for e in elts) and \
                any(isinstance(e, ast.Constant) and e.value == "-c" for e in elts):
            kw = {k.arg: k.value for k in n.keywords}
            out.append((ast.unparse(kw["cwd"]) if "cwd" in kw else None,
                        ast.unparse(kw["env"]) if "env" in kw else None,
                        any(isinstance(e, ast.Constant) and e.value == "-B" for e in elts)))
    return out


class IsolatedHelpers(SampoTestCase):
    maxDiff = None

    def test_each_named_spawn_runs_from_its_pinned_cwd(self):
        # the sites the request names (cpu, core, risk, doctor, fleet, louhi, racemetrics)
        # and py.py's find, each one isolated spawn in its file: a cwd or env change at any of them fails here
        for rel, want in SPAWN_SITES.items():
            with open(os.path.join(PLUGIN, rel), encoding="utf-8") as f:
                got = _isolated_spawns(f.read())
            self.assertEqual(sorted(got, key=repr), sorted(want, key=repr), rel)

    def test_every_c_spawn_passes_I_or_is_exempt(self):
        bad, seen, found, unisolated = [], set(), 0, {}
        for path, kind in _sources():
            rel = os.path.relpath(path, PLUGIN).replace(os.sep, "/")
            try:
                with open(path, encoding="utf-8") as f:
                    src = f.read()
            except UnicodeDecodeError:  # a binary file under a scanned tree is no script
                continue
            for lineno, func, isolated in (_py_hits(src) if kind == "py" else _text_hits(src)):
                found += 1
                key = (rel, func)
                seen.add(key)
                if isolated:
                    continue
                if key in EXEMPT:
                    unisolated[key] = unisolated.get(key, 0) + 1
                else:
                    bad.append(f"{rel}:{lineno} in {func or 'this file'} spawns -c without -I")
        self.assertEqual(bad, [])
        self.assertEqual({k: unisolated.get(k, 0) for k in EXEMPT}, {k: n for k, (n, _) in EXEMPT.items()},
                         "an exempt function's spawns without -I are exactly the counts in EXEMPT "
                         "(a gone or new one fails)")
        self.assertIn(("lib/sampo/core.py", "_runq_refresh"), seen, "the scan must find the refresh child spawn")
        self.assertGreater(found, 20)

    def test_module_argv_runs_the_module_isolated(self):
        # module_argv runs MOD as __main__ with MOD's own args (the runner's argv pops), and a json.py in the cwd is not
        # imported: plain `python -m` from the same cwd imports it (the control)
        repo = os.path.join(self.tmp, "repo-modargv")
        os.makedirs(repo)
        mark = os.path.join(self.tmp, "modargv-imported")
        with open(os.path.join(repo, "json.py"), "w", encoding="utf-8") as f:
            f.write(f"open({mark!r}, 'w').close()\nraise SystemExit(7)\n")
        data = os.path.join(self.tmp, "modargv-in.json")
        with open(data, "w", encoding="utf-8") as f:
            f.write('{"b": 1}')
        argv = c.module_argv("json.tool", "--compact", data)
        self.assertEqual(argv[:3], [sys.executable, "-I", "-c"])
        subprocess.run([sys.executable, "-m", "json.tool", data], cwd=repo, stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=60)
        self.assertTrue(os.path.exists(mark), "control: plain -m imports the cwd's json.py")
        os.remove(mark)
        r = subprocess.run(argv, cwd=repo, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
        self.assertFalse(os.path.exists(mark), "module_argv imported the cwd's json.py")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, '{"b":1}'), r.stderr)

    def test_sampo_module_spawns_go_through_module_argv(self):
        # T-6343 fix round 1: a `python -m sampo.x` spawn puts the cwd on sys.path (no -I), so every Sampo module spawn
        # is built by core.module_argv (-I, the lib folder first). No file under lib/sampo may hold a literal -m sampo spawn.
        lib = os.path.join(PLUGIN, "lib", "sampo")
        rels = sorted(n for n in os.listdir(lib) if n.endswith(".py"))
        self.assertIn("pilotsig.py", rels)
        for rel in rels:
            with open(os.path.join(lib, rel), encoding="utf-8") as f:
                self.assertIsNone(re.search(r"""["']-m["'],\s*["']sampo\.""", f.read()),
                                  f"lib/sampo/{rel} spawns python -m sampo.x without -I")

    @unittest.skipUnless(shutil.which("python3"), "needs python3 on PATH")
    def test_unrunnable_python_m_probe_sees_what_python_m_sees(self):
        # T-6343 fix round 1: -I drops PYTHONPATH, the user site and the cwd, and unrunnable's probe adds each back so it
        # answers as `python -m` does. Deleting any of those lines flips one of these answers.
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as extra, \
                tempfile.TemporaryDirectory() as home:
            open(os.path.join(extra, "sampomod_pp.py"), "w").close()
            open(os.path.join(root, "sampomod_cwd.py"), "w").close()
            env = {k: v for k, v in os.environ.items() if k != "PYTHONNOUSERSITE"}
            env["HOME"] = home
            site_dir = subprocess.run(["python3", "-c", "import site; print(site.getusersitepackages())"], env=env,
                                      capture_output=True, text=True, timeout=20).stdout.strip()
            os.makedirs(site_dir, exist_ok=True)
            open(os.path.join(site_dir, "sampomod_user.py"), "w").close()
            with mock.patch.dict(os.environ, env, clear=True), mock.patch.dict(os.environ, {"PYTHONPATH": extra}):
                self.assertIsNone(c.unrunnable("python3 -m sampomod_pp", root))
                self.assertIsNone(c.unrunnable("python3 -m sampomod_cwd", root))
                self.assertIsNone(c.unrunnable("python3 -m sampomod_user", root))
                self.assertIn("can't import", c.unrunnable("python3 -m sampomod_missing", root) or "")

    def test_unrunnable_leaves_a_python2_that_rejects_I_alone(self):
        # a python 2 exits 2 with "Unknown option: -I": the probe can't read its answer, so the line is no finding
        # (a plain failed import is: exit 1)
        with tempfile.TemporaryDirectory() as bindir, tempfile.TemporaryDirectory() as root:
            fake = os.path.join(bindir, "python2")
            with open(fake, "w", encoding="utf-8") as f:
                f.write("#!/bin/sh\necho 'Unknown option: -I' >&2\nexit 2\n")
            os.chmod(fake, 0o755)
            with mock.patch.dict(os.environ, {"PATH": bindir + os.pathsep + os.environ.get("PATH", "")}):
                self.assertIsNone(c.unrunnable("python2 -m somemod", root))
            with open(fake, "w", encoding="utf-8") as f:
                f.write("#!/bin/sh\nexit 1\n")
            with mock.patch.dict(os.environ, {"PATH": bindir + os.pathsep + os.environ.get("PATH", "")}):
                self.assertIn("can't import somemod", c.unrunnable("python2 -m somemod", root) or "")

    def test_install_script_python_helpers_pass_I(self):
        # install.sh sits at the repo root, outside the scan's trees: each `python3 -c` it runs (the PATH probe, the link
        # wiring, the release picker) runs from the cwd the user ran it in, so it must pass -I too
        with open(os.path.join(PLUGIN, "..", "install.sh"), encoding="utf-8") as f:
            lines = f.read().splitlines()
        # any run of python with -c, whatever flags sit before it (python3 -B -c, python3 -Bc, python3 -c): -I must be
        # among those flags, bundled or alone
        spawn = re.compile(r"\bpython3?((?:[ \t]+-[A-Za-z]+)*)[ \t]+-([A-Za-z]*)c(?![A-Za-z])")
        bad = [n for n, line in enumerate(lines, 1)
               if any("I" not in m.group(1) + m.group(2) for m in spawn.finditer(line))]
        self.assertEqual(bad, [], "every python3 -c line in install.sh must pass -I (write it python3 -I -c)")

    def test_scan_sees_aliases_valued_options_and_module_spawns(self):
        src = ("import subprocess, sys\n"
               "FLAG = '-B'\n"
               "ISO = '-I'\n"
               "def alias():\n"
               "    me = sys.executable\n"
               "    subprocess.run([me, '-c', 'pass'])\n"
               "def valued():\n"
               "    subprocess.run([sys.executable, '-W', 'ignore', '-c', 'pass'])\n"
               "def bundled():\n"
               "    subprocess.run([sys.executable, '-Bc', 'import json'])\n"
               "def attached():\n"
               "    subprocess.run([sys.executable, '-cimport json'])\n"
               "def isolated():\n"
               "    subprocess.run([sys.executable, '-P', '-c', 'pass'])\n"
               "def bundled_isolated():\n"
               "    subprocess.run([sys.executable, '-Ic', 'import json'])\n"
               "def valued_bundle():\n"
               "    subprocess.run([sys.executable, '-WI', '-c', 'pass'])\n"
               "def valued_isolated():\n"
               "    subprocess.run([sys.executable, '-W', 'ignore', '-I', '-c', 'pass'])\n"
               "def starred():\n"
               "    subprocess.run([sys.executable, *opts, '-c', 'pass'])\n"
               "def named_flag():\n"
               "    subprocess.run([sys.executable, FLAG, '-c', 'pass'])\n"
               "def named_isolated():\n"
               "    subprocess.run([sys.executable, ISO, '-c', 'pass'])\n"
               "def unknown_flag():\n"
               "    subprocess.run([sys.executable, opt, '-c', 'pass'])\n"
               "def concat():\n"
               "    subprocess.run([sys.executable] + ['-c', 'pass'])\n"
               "def concat_isolated():\n"
               "    subprocess.run([sys.executable, '-I'] + ['-c', 'pass'])\n"
               "def module():\n"
               "    subprocess.run([sys.executable, '-m', 'json'])\n"
               "def alembic():\n"
               "    exe = 'alembic'\n"
               "    subprocess.run([exe, '-c', 'alembic.ini'])\n"
               "def bundled_valued():\n"
               "    subprocess.run([sys.executable, '-BW', 'ignore', '-c', 'pass'])\n"
               "def tail():\n"
               "    subprocess.run([sys.executable, *rest])\n"
               "def tail_isolated():\n"
               "    subprocess.run([sys.executable, '-I', *rest])\n"
               "def concat_tail():\n"
               "    subprocess.run([sys.executable] + extra)\n"
               "def module_tail():\n"
               "    subprocess.run([sys.executable, '-m', 'json', *rest])\n"
               "def unknown_interp():\n"
               "    subprocess.run([cmd, '-c', 'pass'])\n"
               "def not_python():\n"
               "    subprocess.run(['git', '-c', 'x=1', 'status'])\n"
               "def shell():\n"
               "    subprocess.run('python3 -Bc \"import json\"', shell=True)\n"
               "def shell_valued():\n"
               "    subprocess.run('python3 -W ignore -c \"import json\"', shell=True)\n"
               "def loop_alias():\n"
               "    for exe in [sys.executable]:\n"
               "        subprocess.run([exe, '-c', 'pass'])\n"
               "def module_sampo():\n"
               "    subprocess.run([sys.executable, '-m', 'sampo.train', 'x'])\n"
               "def module_sampo_isolated():\n"
               "    subprocess.run([sys.executable, '-I', '-m', 'sampo.train', 'x'])\n"
               "def module_other():\n"
               "    subprocess.run([sys.executable, '-m', 'unittest', 'x'])\n"
               "def shell_w_isolated():\n"
               "    subprocess.run('python3 -W -I -c \"import json\"', shell=True)\n"
               "def shell_isolated():\n"
               "    subprocess.run('python3 -I -c \"import json\"', shell=True)\n"
               "def shell_w_value_isolated():\n"
               "    subprocess.run('python3 -W ignore -I -c \"import json\"', shell=True)\n")
        self.assertEqual([(func, iso) for _, func, iso in _py_hits(src)],
                         [("alias", False), ("valued", False), ("bundled", False), ("attached", False),
                          ("isolated", False), ("bundled_isolated", True), ("valued_bundle", False),
                          ("valued_isolated", True), ("starred", False), ("named_flag", False),
                          ("named_isolated", True), ("unknown_flag", False), ("concat", False),
                          ("concat_isolated", True), ("bundled_valued", False), ("tail", False),
                          ("tail_isolated", True), ("concat_tail", False),
                          ("shell", False), ("shell_valued", False), ("loop_alias", False),
                          ("module_sampo", False), ("module_sampo_isolated", True),
                          ("shell_w_isolated", False), ("shell_isolated", True), ("shell_w_value_isolated", True)])

    def test_refresh_child_does_not_import_a_planted_json(self):
        # the detached refresh child the hook starts (core._runq_refresh: the fleet refresh it replaces went with the
        # T-3330 revert). Its argv is started from / with -I; run from a cloned repo that holds a json.py, -I keeps it out
        untrusted = os.path.join(self.tmp, "cloned")  # the cwd a cloned repo would be when the hook fires
        os.makedirs(untrusted)
        mark = os.path.join(self.tmp, "planted-imported")
        with open(os.path.join(untrusted, "json.py"), "w", encoding="utf-8") as f:
            f.write("import os\nopen(os.environ['T6343_PLANT_MARK'], 'w').close()\n")
        real_popen, spawned = subprocess.Popen, []

        def spy(argv, *a, **kw):  # the real Popen (its pid is real), kept so the test can wait for the child
            proc = real_popen(argv, *a, **kw)
            if argv and argv[0] == sys.executable:
                spawned.append((proc, list(argv), kw))
            return proc

        with mock.patch.dict(os.environ, {"T6343_PLANT_MARK": mark}), mock.patch.object(c.subprocess, "Popen", spy):
            os.environ.pop("FOREMAN_NO_BACKGROUND", None)  # the test base turns background work off
            self.assertTrue(c._runq_refresh(), "no stamp yet: the hook starts one refresh child")
        self.assertEqual(len(spawned), 1, "the hook starts exactly one refresh child")
        proc, argv, kw = spawned[0]
        self.assertEqual(argv[1], "-I", "the refresh child runs isolated: no cwd on sys.path")
        self.assertEqual(kw.get("cwd"), os.sep, "and from /, not the hook's cwd")
        proc.wait(timeout=120)
        self.assertTrue(os.path.exists(os.path.join(c.state_dir(), "runq_share.json")),
                        "the child ran the real sample and wrote the cache")
        # the same child run from the cloned repo, the cwd a planted json.py would be imported from. The env carries the
        # mark (the patch above is undone by now). Control first: the child without -I imports the planted json and
        # writes the mark, so the check below can fail
        plant = dict(os.environ, T6343_PLANT_MARK=mark)
        subprocess.run([argv[0], *argv[2:]], cwd=untrusted, env=plant, stdin=subprocess.DEVNULL, capture_output=True,
                       timeout=120)
        self.assertTrue(os.path.exists(mark), "control: without -I the planted json is imported")
        os.remove(mark)
        subprocess.run(argv, cwd=untrusted, env=plant, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
        self.assertFalse(os.path.exists(mark), "run from the cloned repo, the child still imported the stdlib json")

    def test_find_probes_no_relative_path_entry(self):
        # a relative PATH entry names the caller's cwd (the repo's bin/): a background probe must not run a repo's binary,
        # so it is not probed at all. Only absolute PATH entries are probed (and the probe runs from /)
        repo = os.path.join(self.tmp, "repo-relpath")
        os.makedirs(os.path.join(repo, "bin"))
        fake = os.path.join(repo, "bin", "python3.12")
        with open(fake, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\necho 3 12 0\n")
        os.chmod(fake, 0o755)
        probed, real_run, old = [], subprocess.run, os.getcwd()

        def spy(argv, *a, **kw):
            probed.append(argv[0])
            return real_run(argv, *a, **kw)

        os.chdir(repo)
        try:
            # HOME is an empty dir, so ~/.local/bin and uv's dir add nothing: only the PATH entries could be probed
            with mock.patch.dict(os.environ, {"PATH": "bin", "HOME": os.path.join(self.tmp, "empty-home")}), \
                    mock.patch("subprocess.run", spy):
                found = py.find()
        finally:
            os.chdir(old)
        self.assertFalse(any(not os.path.isabs(p) for p in probed), f"a relative PATH entry was probed: {probed}")
        self.assertEqual(probed, [], "the repo's bin/python3.12 is not run by the probe")
        self.assertTrue(found is None or os.path.isabs(found), f"a relative interpreter was returned: {found}")

    def test_detached_env_makes_a_relative_state_absolute(self):
        # the spawn sites that run from `/`: a relative FOREMAN_STATE or FOREMAN_HOME must name the parent's dir
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": "rel-state", "FOREMAN_HOME": "~/fm-home", "KEEP_ME": "x",
                                          "XDG_STATE_HOME": "rel-xdg", "HOME": "rel-home", "TMPDIR": "rel-tmp",
                                          "TMP": "rel-tmp2", "TEMP": "rel-tmp3"}):
            env = c.detached_env()
        self.assertEqual(env["FOREMAN_STATE"], os.path.abspath("rel-state"))
        self.assertEqual(env["FOREMAN_HOME"], os.path.abspath(os.path.join("rel-home", "fm-home")), "~ is the env's HOME")
        self.assertEqual(env["XDG_STATE_HOME"], os.path.abspath("rel-xdg"), "state_fallbacks reads XDG_STATE_HOME")
        self.assertEqual(env["HOME"], os.path.abspath("rel-home"), "foreman_home falls back to HOME")
        self.assertEqual([env[k] for k in ("TMPDIR", "TMP", "TEMP")],
                         [os.path.abspath(x) for x in ("rel-tmp", "rel-tmp2", "rel-tmp3")], "gettempdir reads these")
        self.assertEqual(env["KEEP_ME"], "x")
        # the child a spawn site starts with this env, from `/`, reads the parent's state dir, not /rel-state
        with mock.patch.dict(os.environ, {"FOREMAN_STATE": "rel-state"}):
            child_env = c.detached_env()
            seen = subprocess.run([sys.executable, "-I", "-c", "import os; print(os.environ['FOREMAN_STATE'])"],
                                  cwd=os.sep, env=child_env, capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(seen, os.path.abspath("rel-state"))


class PyenvFind(unittest.TestCase):  # T-7315: a pyenv shim that fails from / is passed by its real versions/ entry
    def test_find_takes_the_pyenv_version_when_the_shim_fails_from_root(self):
        home = tempfile.mkdtemp(prefix="fm-home-")
        self.addCleanup(shutil.rmtree, home, True)
        bin_dir = os.path.join(home, ".pyenv", "versions", "3.12.1", "bin")
        os.makedirs(bin_dir)
        os.symlink(sys.executable, os.path.join(bin_dir, "python3.12"))
        shims = os.path.join(home, ".pyenv", "shims")
        os.makedirs(shims)
        shim = os.path.join(shims, "python3.12")
        with open(shim, "w") as f:  # what a pyenv shim does from /: it resolves the global version, which here fails
            f.write('#!/bin/sh\n[ "$(pwd)" = / ] && exit 1\nexec "%s" "$@"\n' % sys.executable)
        os.chmod(shim, 0o755)
        with mock.patch.dict(os.environ, {"HOME": home, "PATH": shims}):
            self.assertEqual(py.find(names=("python3.12",), uv="python3.1[2-9]x"), os.path.join(bin_dir, "python3.12"))
        os.remove(os.path.join(bin_dir, "python3.12"))
        with mock.patch.dict(os.environ, {"HOME": home, "PATH": shims}):
            self.assertIsNone(py.find(names=("python3.12",), uv="python3.1[2-9]x"), "the shim alone is no interpreter")


if __name__ == "__main__":
    unittest.main()
