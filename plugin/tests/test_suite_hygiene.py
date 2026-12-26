"""The suite itself (T-0218): a test class that redefines a TestCase method silently breaks it — a helper named fail()
made every assertion in its class pass, because assertions raise through self.fail."""
import ast
import bisect
import builtins
import collections
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MEANT = {"setUp", "tearDown", "setUpClass", "tearDownClass", "run", "runTest"}  # overriding these is the design


def unbound(src):
    import helpers  # noqa: F401  (installs the library path)
    from sampo import pymerge  # T-14972: an undo runs the same check on the tree it makes
    return pymerge.unbound(src)


def inherited_tests(src):
    """T-3815: "line Class(Base)" for each class that runs a test_ method its module-local base (directly or through
    another) defines, unless its docstring says 'reruns:' why. A test the class defines itself, or sets to None in its
    body (`test_x = None`, or the locals().update idiom that nulls the base's tests), is not run again. A base with no
    tests of its own is free to share."""
    classes = {n.name: n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.ClassDef)}

    memo = {}

    def methods(name):
        if name in memo:
            return memo[name]
        memo[name] = set(), []  # cyclic or nonlocal base
        cls = classes.get(name)
        if cls is None:
            return memo[name]
        parents = {b.id: methods(b.id)[0] for b in cls.bases if isinstance(b, ast.Name)}
        inherited = set().union(*parents.values())
        active = inherited.copy()
        for st in cls.body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef)) and st.name.startswith("test_"):
                inherited.discard(st.name)
                active.add(st.name)
            elif isinstance(st, ast.Assign) and isinstance(st.value, ast.Constant) and st.value.value is None:
                disabled = {t.id for t in st.targets if isinstance(t, ast.Name)}
                inherited -= disabled
                active -= disabled
            elif (isinstance(st, ast.Expr) and isinstance(st.value, ast.Call)
                  and ast.unparse(st.value.func) == "locals().update" and len(st.value.args) == 1
                  and isinstance(st.value.args[0], ast.DictComp) and isinstance(st.value.args[0].value, ast.Constant)
                  and st.value.args[0].value.value is None):
                for base, names in parents.items():
                    if f"dir({base})" in ast.unparse(st.value):
                        inherited -= names
                        active -= names
        memo[name] = active, [base for base, names in parents.items() if inherited & names]
        return memo[name]

    found = []
    for name, cls in classes.items():
        _, bases = methods(name)
        reruns = any(line.strip().startswith("reruns:") for line in (ast.get_docstring(cls) or "").splitlines())
        if bases and not reruns:
            found.append(f"{cls.lineno} {name}({', '.join(bases)})")
    return found


class SharedInventoryJobs(unittest.TestCase):
    def test_a_slow_inventory_keeps_all_readers_of_the_same_scan_in_one_job(self):
        import run
        import test_prompt_site_inventory
        import test_train
        for cls in (test_train.EveryPathToTrunkIsReviewed, test_train.ExcuseSitesKnownRed,
                    test_prompt_site_inventory.PromptSiteInventory):
            with self.subTest(inventory=cls.__name__):
                cases = list(unittest.TestLoader().loadTestsFromTestCase(cls))
                self.assertGreater(len(cases), 1)
                cid = cases[0].id().rsplit(".", 1)[0]
                parts = {cid: [case.id() for case in cases]}
                whole = {cid} if run.keeps_whole(cases[0]) else set()
                self.assertEqual(run.plan([cid], parts, whole, {cid: 60.0}), [cid])

    def test_excuse_checks_share_one_scan_and_reread_the_files_on_the_next_run(self):
        from unittest import mock
        import test_train
        cls = test_train.ExcuseSitesKnownRed
        names = ("test_the_allowlist_holds_no_stale_or_reasonless_entry",
                 "test_the_named_excuse_sites_each_consult_the_lanes_own_tests")
        with mock.patch.object(cls, "SEEDS", {}), mock.patch.object(cls, "ALLOW", {}), \
                mock.patch.object(test_train, "site_marks", return_value={}), \
                mock.patch.object(test_train, "open", mock.mock_open(read_data=""), create=True) as read:
            for count in (1, 2):
                result = unittest.TestSuite(cls(name) for name in names).run(unittest.TestResult())
                self.assertTrue(result.wasSuccessful(), result.errors + result.failures)
                files = [os.path.basename(call.args[0]) for call in read.call_args_list]
                self.assertCountEqual(files, ["cli.py", "train.py", "lanes.py"] * count)


BUSY_SCALED = {"busy_factor", "load_scaled"}  # T-1730, T-3391: the factors a wait bound is multiplied by


def raw_deadlines(src):
    """T-6433: the line of each clock read with a bare number added (time.monotonic() + 30, time.time() + 3 * 3600)
    whose expression names no busy_factor or load_scaled. Such a bound is the same on a loaded machine as on a quiet
    one, so a slow host runs past it: helpers.busy_factor() (T-1730) multiplies it. A clock read held in a name is not
    judged; a test file's source text (a string) is not code."""
    def clock(n):
        return (isinstance(n, ast.Call) and not n.args and isinstance(n.func, ast.Attribute)
                and n.func.attr in ("monotonic", "time") and isinstance(n.func.value, ast.Name)
                and n.func.value.id == "time")

    def number(n):
        if isinstance(n, ast.Constant):
            return type(n.value) in (int, float)
        return isinstance(n, ast.BinOp) and number(n.left) and number(n.right)

    found, tree = [], ast.parse(src)
    for node in ast.walk(tree):
        if not (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add)):
            continue
        if not any(clock(a) and number(b) for a, b in ((node.left, node.right), (node.right, node.left))):
            continue
        names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        names |= {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}
        if not names & BUSY_SCALED:
            found.append(str(node.lineno))
    return sorted(found + (_after_waits(tree) if "after(" in src and "helpers" in src else []), key=int)


WAITS = {"suite_slot", "wait", "wait_for", "wait_until", "until", "sleep", "join", "communicate"}  # calls whose number is a wait
BOUNDS = {"timeout", "deadline", "until", "end"}  # and the keywords that name one


def _after_waits(tree):
    """helpers.after(seconds) is a time as data (a lease's term, a stamp ahead). The line of each one that bounds a wait: handed
    to a call in WAITS or under a keyword in BOUNDS, compared, or kept in a name that is compared with a clock."""
    named = any(isinstance(n, ast.ImportFrom) and n.module == "helpers" and any(a.name == "after" for a in n.names)
                for n in ast.walk(tree))

    def after(n):
        return isinstance(n, ast.Call) and (named and isinstance(n.func, ast.Name) and n.func.id == "after" or
                                            isinstance(n.func, ast.Attribute) and n.func.attr == "after"
                                            and isinstance(n.func.value, ast.Name) and n.func.value.id == "helpers")

    def called(n):
        return getattr(n.func, "attr", getattr(n.func, "id", ""))

    def clock(n):
        return isinstance(n, ast.Call) and called(n) in ("time", "monotonic")
    held, found = {}, set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and after(n.value):
            held.update({t.id: n.lineno for t in n.targets if isinstance(t, ast.Name)})
        elif isinstance(n, ast.Call):
            found.update(a.lineno for a in n.args if after(a) and called(n) in WAITS)
            found.update(k.value.lineno for k in n.keywords if k.arg in BOUNDS and after(k.value))
        elif isinstance(n, ast.Compare):
            found.update(x.lineno for x in (n.left, *n.comparators) if after(x))
    for n in ast.walk(tree):
        if isinstance(n, ast.Compare) and any(clock(x) for x in (n.left, *n.comparators)):
            found.update(held[x.id] for x in (n.left, *n.comparators) if isinstance(x, ast.Name) and x.id in held)
    return [str(x) for x in found]


class MachineKeptOut(unittest.TestCase):
    def test_a_stand_in_a_test_starts_never_gets_the_write_fences_interpreter(self):
        """The hook puts the fence first on PATH where a session's line names python: a stand-in claude that runs python3 then could not
        write under the test's own HOME (~/.claude is read-only in the fence), and three plugin tests were red now and then."""
        import subprocess
        fence = os.path.join(os.path.dirname(HERE), "fence")
        said = "import helpers, shutil; print(*(shutil.which(n) or '-' for n in ('python3', 'perl', 'sampo', 'fm', 'claude')), sep='\\n')"
        env = dict(os.environ, PATH=os.pathsep.join((fence, os.path.join(fence, "cli"), os.environ["PATH"])))
        self.assertEqual(os.path.dirname(shutil.which("python3", path=env["PATH"])), fence)
        out = subprocess.run([sys.executable, "-c", said], cwd=HERE, env=env, capture_output=True, text=True, check=True)
        found = out.stdout.split("\n")[:5]
        self.assertEqual([f for f in found if f.startswith(fence)], [])
        self.assertNotEqual(found[0], "-")
        self.assertIn("lockout-", found[4])

    def test_the_machines_systemd_is_asked_but_never_changed(self):
        """A test without a stand-in of its own sent two disable --now to the user's systemd (night's timers, by name)."""
        import subprocess
        with tempfile.TemporaryDirectory() as real:
            log = os.path.join(real, "log")
            for name in ("systemctl", "loginctl"):
                with open(os.path.join(real, name), "w") as f:
                    f.write(f'#!/bin/sh\necho "{name} $*" >> {log}\n')
                os.chmod(os.path.join(real, name), 0o755)
            asks = ("systemctl --version", "systemctl --user show -p FragmentPath --value a.service", "systemctl --user --timestamp=unix show a --property=Id",
                    "systemctl --user is-active a.service", "systemctl --user list-unit-files --no-legend --plain a*", "loginctl show-user me -p Linger --value")
            changes = ("systemctl --user disable --now a.timer", "systemctl --user --now enable a.timer", "systemctl --user daemon-reload", "systemctl restart a",
                       "systemctl --user set-property a CPUWeight=1", "systemctl -p show stop a", "systemctl --property status restart a", "systemctl -t cat stop a",
                       "loginctl enable-linger", "loginctl terminate-session 1", "loginctl -p show-user kill-user me")
            said = "import helpers, subprocess, sys; print(*(subprocess.run(a.split(), capture_output=True).returncode for a in sys.argv[1:]))"
            env = dict(os.environ, PATH=real + os.pathsep + os.environ["PATH"])
            out = subprocess.run([sys.executable, "-c", said, *asks, *changes], cwd=HERE, env=env, capture_output=True, text=True, check=True).stdout
            with open(log) as f:
                self.assertEqual(f.read().splitlines(), list(asks))
            self.assertEqual(out.split(), ["0"] * len(asks) + ["1"] * len(changes))


class SuiteHygiene(unittest.TestCase):
    def test_tests_never_see_the_machines_real_load(self):
        # T-0744: under load (a finish's full run beside other work) host_strain() turned lanes and ambient runs off,
        # and test_hooks.Stop, test_ambient and test_orchestration failed only then
        import helpers  # noqa: F401  (it pins the host every test sees)
        from sampo import core
        self.assertIn("load=", os.environ.get("FOREMAN_HOST", ""))
        self.assertIsNone(core.host_strain())

    def test_a_test_that_replaces_path_still_cant_reach_the_paid_claude(self):
        # T-0993: fmcore's native-install fallback (T-0990) found the real ~/.local/bin/claude for tests that replace
        # PATH, around the lockout (T-0992); every fm a test starts inherits this environment
        import tempfile
        import helpers  # noqa: F401  (it sets the lockout)
        from sampo import core
        with tempfile.TemporaryDirectory() as empty:
            env = dict(os.environ, PATH=empty, HOME=os.path.expanduser("~"))
            self.assertEqual(core.claude_path(env)["PATH"], empty)

    def test_the_screenshot_harness_runs_on_a_socket_of_its_own(self):
        # T-0744: two suites at once shared tmux -L fm-shot and killed each other's session
        with open(os.path.join(os.path.dirname(__file__), "test_shot.py"), encoding="utf-8") as f:
            self.assertIn("FM_SHOT_SOCKET", f.read())

    def test_no_test_class_shadows_a_testcase_method(self):
        inherited = {n for n in dir(unittest.TestCase) if not n.startswith("__")} - MEANT
        found = []
        for path in sorted(glob.glob(os.path.join(HERE, "**", "*.py"), recursive=True)):
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read(), path)
            for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
                found += [f"{os.path.relpath(path, HERE)}:{fn.lineno} {cls.name}.{fn.name}" for fn in cls.body
                          if isinstance(fn, ast.FunctionDef) and fn.name in inherited]
        self.assertEqual(found, [])

    def test_no_test_file_defines_a_class_or_def_after_its_main_guard(self):  # T-14224, T-13856
        # running a file directly (python3 test_x.py Class) runs only what is defined above its guard: a class below it
        # is skipped, silently; the guard belongs at the end of the file
        late = []
        for path in sorted(glob.glob(os.path.join(HERE, "test_*.py"))):
            with open(path, encoding="utf-8") as f:
                body = ast.parse(f.read(), path).body
            guards = [i for i, n in enumerate(body) if isinstance(n, ast.If) and "__main__" in ast.unparse(n.test)]
            if guards and any(isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                              for n in body[guards[0] + 1:]):
                late.append(os.path.basename(path))
        self.assertEqual(late, [])

    def test_DraftedCloseLines_and_StuckRevert_share_setup_only(self):
        # T-8255. Check the real hierarchy and prove the detector would see a duplicated suite.
        for module, name in (("test_close_fields_trailer", "DraftedCloseLines"), ("test_recover", "StuckRevert")):
            with self.subTest(cls=name):
                with open(os.path.join(HERE, module + ".py"), encoding="utf-8") as f:
                    src = f.read()
                self.assertEqual(inherited_tests(src), [])
                duplicate = inherited_tests(src + f"\nclass AnotherRun({name}):\n    pass\n")
                self.assertTrue(any(f"AnotherRun({name})" in row for row in duplicate), duplicate)

    def test_suppressed_checks_do_not_reappear_on_the_next_fixture(self):
        src = "class A(T):\n    def test_a(self): pass\nclass B(A):\n    test_a = None\nclass C(B):\n    pass\n"
        self.assertEqual(inherited_tests(src), [])
        extra = src.replace("test_a = None", "test_a = None\n    def test_b(self): pass")
        self.assertEqual(inherited_tests(extra), ["6 C(B)"])
        self.assertEqual(inherited_tests(src.replace("def test_a", "async def test_a").replace("test_a = None", "pass")),
                         ["3 B(A)", "5 C(B)"])

    def test_inherited_test_methods_run_only_where_the_docstring_says_reruns(self):
        # T-3815: a subclass that inherits another class's test_ methods runs them again (238 runs in the suite, most
        # wanting only the base's setUp); a deliberate rerun under another fixture says 'reruns:' why in its docstring
        self.maxDiff = None
        self.assertEqual(inherited_tests("class A(T):\n    def test_x(self):\n        pass\nclass B(A):\n    pass\n"),
                         ["4 B(A)"])
        self.assertEqual(inherited_tests("class H(T):\n    def setUp(self):\n        pass\n"
                                         "class B(H):\n    def test_y(self):\n        pass\n"), [])
        self.assertEqual(inherited_tests('class A(T):\n    def test_x(self):\n        pass\n'
                                         'class B(A):\n    """reruns: under a fault."""\n'), [])
        self.assertEqual(inherited_tests("class A(T):\n    def test_x(self):\n        pass\n"
                                         "class M(A):\n    pass\nclass C(M):\n    pass\n"), ["4 M(A)", "6 C(M)"])
        self.assertEqual(inherited_tests("class A(T):\n    def test_x(self):\n        pass\nclass B(A):\n    test_x = None\n"), [])
        self.assertEqual(inherited_tests("class A(T):\n    def test_x(self):\n        pass\n"
                                         "class B(A):\n    locals().update({n: None for n in dir(A)})\n"), [])
        found = []
        for path in sorted(glob.glob(os.path.join(HERE, "**", "*.py"), recursive=True)):
            with open(path, encoding="utf-8") as f:
                found += [f"{os.path.relpath(path, HERE)}:{x}" for x in inherited_tests(f.read())]
        self.assertEqual(found, [])


# T-1264: files whose functions are called by a name built at run time: per file, each prefix with the file and code that
# build it
DISPATCHED = {"sampo/smithtui.py": [("_on_", "sampo/smithtui.py", 'f"_on_{kind}"')],
              # T-11714: urllib's OpenerDirector calls a handler's <scheme>_open by name
              "sampo/concerns.py": [("http_", "sampo/concerns.py", "return [PlainHandler(), TlsHandler()]"),
                                    ("https_", "sampo/concerns.py", "return [PlainHandler(), TlsHandler()]")],
              "sampo/instr.py": [("cmd_", "sampo/cli.py", 'lazy("sampo.instr", "cmd_" + name)')],
              "sampo/outcomes.py": [("_", "sampo/outcomes.py", 'globals()["_" + flag]')],
              # T-15159: ast.NodeVisitor calls visit_<node class> by name
              "sampo/pymerge.py": [("visit_", "sampo/pymerge.py", "class Reads(ast.NodeVisitor):")]}


def dead(lib, words):
    """T-1264: "file:line name" for each function in lib/*.py and lib/sampo/*.py that no word in `words` names besides its
    own def."""
    found = []
    for path in sorted(glob.glob(f"{lib}/*.py") + glob.glob(f"{lib}/sampo/*.py")):
        name = os.path.relpath(path, lib)
        with open(path, encoding="utf-8") as f:
            src = f.read()
        prefixes = []
        for prefix, where, how in DISPATCHED.get(name, []):
            with open(os.path.join(lib, where), encoding="utf-8") as f:
                if how in f.read():  # the exemption ends with the dispatch
                    prefixes.append(prefix)
        defs = [n for n in ast.walk(ast.parse(src)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        count = collections.Counter(n.name for n in defs)
        for n in defs:
            if n.name.startswith("__") or words[n.name] > count[n.name]:
                continue
            if any(n.name.startswith(p) and words[n.name[len(p):]] for p in prefixes):
                continue
            found.append(f"{name}:{n.lineno} {n.name}")
    return found


class DeadFunctions(unittest.TestCase):
    def test_every_lib_function_is_named_somewhere_besides_its_def(self):
        # T-1264: a function nothing calls, tests, documents or dispatches to is dead weight every reader pays for
        repo, words = os.path.dirname(os.path.dirname(HERE)), collections.Counter()
        for top in ("plugin", "mods", "site"):
            for d, dirs, files in os.walk(os.path.join(repo, top)):
                dirs[:] = [x for x in dirs if x not in ("node_modules", "__pycache__", ".git")]
                for f in files:
                    if f.endswith((".py", ".ts", ".tsx", ".md", ".json", ".toml", ".sh", ".cjs", ".js")) or "." not in f:
                        with open(os.path.join(d, f), encoding="utf-8", errors="ignore") as fh:
                            words.update(re.findall(r"\w+", fh.read()))
        self.assertEqual(dead(os.path.join(repo, "plugin", "lib"), words), [])
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        with open(os.path.join(tmp, "fmx.py"), "w") as f:
            f.write("def used():\n    pass\n\ndef _gone():\n    pass\n")
        self.assertEqual(dead(tmp, collections.Counter(["used", "used", "_gone"])), ["fmx.py:4 _gone"])


def config_dir_sets(src):
    """T-6020: [(line, value node or None)] for each place a module SETS CLAUDE_CONFIG_DIR: a dict key, a keyword argument,
    an item store, setdefault/putenv/setenv, through a name bound to the variable's name too (reads, pops and the name
    inside a stub script's text are not sets). None: the value is not in sight."""
    tree = ast.parse(src)
    alias = {t.id for n in ast.walk(tree) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)
             and n.value.value == "CLAUDE_CONFIG_DIR" for t in n.targets if isinstance(t, ast.Name)}

    def is_key(k):
        return isinstance(k, ast.Constant) and k.value == "CLAUDE_CONFIG_DIR" or isinstance(k, ast.Name) and k.id in alias
    found = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Dict):
            found += [(k.lineno, v) for k, v in zip(n.keys, n.values) if is_key(k)]
        elif isinstance(n, ast.keyword) and n.arg == "CLAUDE_CONFIG_DIR":
            found.append((n.value.lineno, n.value))
        elif isinstance(n, ast.Assign):
            found += [(t.lineno, n.value) for t in n.targets if isinstance(t, ast.Subscript) and is_key(t.slice)]
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("setdefault", "putenv", "setenv") \
                and n.args and is_key(n.args[0]):
            found.append((n.lineno, n.args[1] if len(n.args) > 1 else None))
    return sorted(found, key=lambda x: x[0])


def unsafe_config_dir_sets(src):
    """T-6020: the lines of each set of CLAUDE_CONFIG_DIR whose value is not a safe_config_dir() call, or a name or
    attribute that the module binds only from one (a parameter or any other binding is unsafe)."""
    tree = ast.parse(src)

    def safe_call(v):
        return isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr == "safe_config_dir"

    bound = {}  # "name" or ".attr" -> every value assigned to it in the module
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                key = t.id if isinstance(t, ast.Name) else "." + t.attr if isinstance(t, ast.Attribute) else None
                if key:
                    bound.setdefault(key, []).append(n.value)

    def safe(v):
        if safe_call(v):
            return True
        key = v.id if isinstance(v, ast.Name) else "." + v.attr if isinstance(v, ast.Attribute) else None
        return bool(key) and bool(bound.get(key)) and all(safe_call(x) for x in bound[key])
    return [line for line, v in config_dir_sets(src) if not safe(v)]


# T-6020: files that set CLAUDE_CONFIG_DIR to a folder under the test's own /tmp, each with why no headless child
# (ideas.child_env, which refuses a folder under one others can write: T-5706) starts from it. Found by tracing
# config_dir_problem over every module that sets it: the ones that did reach a launcher use safe_config_dir. A file that
# names a launcher entry point must say in its reason what is mocked; test_never_launches_is_checked holds the rest.
_COST = "`fm cost` and the usage readers parse transcripts under it; no child"
_FOLDER = "`fm` commands read or write plugins, settings or skills under it; no child"
_HOOKS = "a hook or a lane-side `fm` command reads its transcripts and settings; no child"
CONFIG_DIR_NEVER_LAUNCHES = {
    "helpers.py": "the default env of fm(): a folder that does not exist, so no real account is read; a test that starts a "
                  "child passes its own env",
    "test_child_launch.py": "it tests the refusal itself, with the ancestor check mocked where a child must start",
    "test_rename_scan.py": "scans the tree for renamed words with the variable set; starts nothing",
    "e2e/roundtrip.py": "T-14596: the e2e plugin round trip runs git clone and `claude plugin list|marketplace` calls in its "
                        "own temp home (sandbox_env); no headless `claude -p` child, so ideas.run_child is never reached",
    "test_ideas.py": "`fm cost --sessions` reads transcripts under it; its run_child is mocked (mock.patch.object)",
    "test_annals.py": "annals calls no model: it reads files and asks git, and the verb runs in the test's own process",
    "test_bench.py": "the stub claude keeps its transcript there; bench runs the claude itself, not through ideas.child_env",
    "test_claude.py": "the stub claude keeps its transcript there; the argv tests run it directly",
    "test_accounts.py": "account selection and usage in temporary folders. The run_children test mocks ideas._popen",
    "test_control.py": "the operator test checks the variable's presence in a mock terminal. No launcher is called",
    "test_docs.py": "doctor measures the memory index under the temporary configuration folder in process",
    "test_fence.py": "the local filesystem fixtures pass temporary paths to a Python probe. No model child is launched",
    "test_cost.py": _COST + ". The separate launcher cost tests remove the variable and mock ideas._popen",
    "test_headless_usage_per_lane.py": _COST + ". Only synthetic receipts are recorded before cost --vs-native",
    "test_perf_cost.py": _COST, "test_cost_forecast.py": _COST, "test_cost_sources.py": _COST,
    "test_speed.py": _COST, "test_usage_age.py": _COST, "test_economics.py": _COST, "test_flow_report.py": _COST,
    "test_clock_windows.py": _COST, "test_steermeter.py": _COST, "test_friction.py": _COST, "test_repeats.py": _COST,
    "test_followups.py": _COST, "test_concerns.py": _COST, "test_concerns_order.py": _COST,
    "test_concerns_repeat.py": _COST, "test_round_f.py": _COST, "test_skillroute.py": _COST, "test_lib_hostile.py": _COST,
    "test_tool_proof.py": _COST, "test_ahead.py": _COST,
    "test_plugins.py": _FOLDER, "test_settings.py": _FOLDER, "test_update.py": _FOLDER, "test_library.py": _FOLDER,
    "test_supply_delta.py": _FOLDER, "test_which.py": _FOLDER, "test_migrate.py": _FOLDER, "test_targets.py": _FOLDER,
    "test_sandbox.py": _FOLDER, "test_profile.py": _FOLDER, "test_code_skills.py": _FOLDER,
    "test_private_terms.py": _FOLDER,
    "test_backtest.py": "sampo card backtest reads recorded calls under it; no child",
    "test_budget.py": "the usage samples of two accounts are kept by config folder; no child",
    "test_guard.py": "the guard judges paths under it. `child_env` there is run.py's, no launcher; nothing to mock",
    "test_instructions.py": _FOLDER, "test_usage.py": _COST,
    "test_lanepilot_fix.py": "the settings snapshot reads files under it. The fix sessions run a stub with ForemanTestCase's own "
                             "folder, and the ideas.child_env test only reads the environment (the runs are mocked)",
    "test_mine.py": "the miner reads transcripts under it; no child",
    "test_hooks.py": _HOOKS + "; it names ideas.fresh_cwd only in a comment on the scratch folder its setUp makes itself, "
                     "so no launcher runs and none needs a mock", "test_long.py": _HOOKS, "test_keeper.py": _HOOKS, "test_guard_cases.py": _HOOKS,
    "test_guard_mine.py": _HOOKS, "test_pilotsig.py": _HOOKS, "test_flywheel.py": _HOOKS, "test_tool_queue.py": _HOOKS,
}
LAUNCHER_NAMES = re.compile(r"\b(run_child|run_children|child_env|fresh_cwd)\b")


class ConfigDir(unittest.TestCase):
    def test_the_walker_finds_each_way_a_test_sets_it(self):
        src = ("import os\nf({'CLAUDE_CONFIG_DIR': 1})\nf(CLAUDE_CONFIG_DIR=2)\nos.environ['CLAUDE_CONFIG_DIR'] = 3\n"
               "os.environ.pop('CLAUDE_CONFIG_DIR')\nx = os.environ['CLAUDE_CONFIG_DIR']\ns = 'CLAUDE_CONFIG_DIR=4'\n")
        self.assertEqual([line for line, _ in config_dir_sets(src)], [2, 3, 4])

    def test_the_walker_judges_each_set_by_itself(self):
        # T-6020 review: one safe_config_dir() call in a file must not hide another set that is under /tmp
        src = ("x = self.safe_config_dir()\nf({'CLAUDE_CONFIG_DIR': x})\nf(CLAUDE_CONFIG_DIR=os.path.join(t, 'cc'))\n"
               "self.cc = self.safe_config_dir()\nf(CLAUDE_CONFIG_DIR=self.cc)\nf(CLAUDE_CONFIG_DIR=self.safe_config_dir())\n"
               "y = self.safe_config_dir()\ny = os.path.join(t, 'y')\nf(CLAUDE_CONFIG_DIR=y)\nf(CLAUDE_CONFIG_DIR=param)\n")
        self.assertEqual(unsafe_config_dir_sets(src), [3, 9, 10])

    def test_the_walker_finds_the_other_spellings(self):
        src = ("import os\nos.environ.setdefault('CLAUDE_CONFIG_DIR', a)\nos.putenv('CLAUDE_CONFIG_DIR', b)\n"
               "K = 'CLAUDE_CONFIG_DIR'\nf({K: c})\nos.environ[K] = d\nmp.setenv('CLAUDE_CONFIG_DIR', e)\n"
               "os.environ.update(CLAUDE_CONFIG_DIR=g)\nos.environ.update({'CLAUDE_CONFIG_DIR': h})\n")
        self.assertEqual(unsafe_config_dir_sets(src), [2, 3, 5, 6, 7, 8, 9])

    def test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child(self):
        # T-6020: T-5706's launcher refuses a CLAUDE_CONFIG_DIR under a folder others can write, which /tmp is: a test that
        # reaches ideas.run_child or run_children (a stub claude) with one under self.tmp reads "didn't run", red
        bad, listed = [], set()
        for path in sorted(glob.glob(os.path.join(HERE, "**", "*.py"), recursive=True)):
            name = os.path.relpath(path, HERE)
            with open(path, encoding="utf-8") as f:
                unsafe = unsafe_config_dir_sets(f.read())
            if unsafe and name in CONFIG_DIR_NEVER_LAUNCHES:
                listed.add(name)
            elif unsafe:
                bad.append(f"{name}: lines {unsafe}")
        self.assertEqual(bad, [], "set CLAUDE_CONFIG_DIR from self.safe_config_dir() (helpers), or list the file in "
                                 "CONFIG_DIR_NEVER_LAUNCHES with why no headless child starts from it")
        self.assertEqual(sorted(set(CONFIG_DIR_NEVER_LAUNCHES) - listed), [],
                         "listed but every set of it is now safe_config_dir (or the file is gone): drop it")

    def test_never_launches_is_checked(self):
        # T-6020 review: a reason is text; this holds what can be held: a file that names a launcher entry point says what
        # is mocked, and no reason is empty
        for name, why in CONFIG_DIR_NEVER_LAUNCHES.items():
            self.assertGreater(len(why), 30, name)
            with open(os.path.join(HERE, name), encoding="utf-8") as f:
                if LAUNCHER_NAMES.search(f.read()):
                    self.assertIn("mock", why, f"{name} names a launcher entry point: its reason must say what is mocked")


# Most files never open such a path. Parse only candidates, especially in the train's live scans.
_LOCAL_PATH = (r"""(?:os\.path\.expanduser|(?:pathlib\.)?Path\.home|os\.(?:getenv\(|environ(?:\[|\.get\())\s*['"]HOME['"]"""
               r"""|['"](?:\./)?(?:state|\.git|\.cache|\.claude/worktrees)[/'"])""")
_LOCAL_READ = re.compile(r"(?:open|read_text|listdir|scandir)\s*\(\s*(?:(?:os\.path\.join|(?:pathlib\.)?Path)\s*\(\s*)*" +
                         _LOCAL_PATH + r"|(?:pathlib\.)?Path(?:\.home)?\s*\(\s*(?:" + _LOCAL_PATH +
                         r"|\))[^;\n]*\.(?:read_bytes|read_text|open)\(")


def export_reads(src):
    """Direct file reads only. A home path shown as text, or a state folder inside a fixture, is fine."""
    if not any(key in src for key in ("expanduser", ".home(", "HOME", "state", ".git", ".cache", ".claude/worktrees")):
        return []
    if not _LOCAL_READ.search(src):
        return []
    tree = ast.parse(src)
    private = []
    for scope in (n for n in ast.walk(tree) if isinstance(n, ast.With)):
        for item in scope.items:
            ctx = item.context_expr
            if (isinstance(ctx, ast.Call) and ast.unparse(ctx.func).endswith("patch.dict")
                    and ctx.args and ast.unparse(ctx.args[0]) == "os.environ"
                    and (any(k.arg == "HOME" for k in ctx.keywords) or
                         any(isinstance(a, ast.Dict) and any(getattr(k, "value", None) == "HOME" for k in a.keys)
                             for a in ctx.args[1:]))):
                private.append((scope.body[0].lineno, scope.end_lineno))

    def origin(path):
        if isinstance(path, ast.BinOp) and isinstance(path.op, ast.Div):
            return origin(path.left)
        if isinstance(path, ast.Call) and path.args and ast.unparse(path.func) in (
                "os.path.join", "Path", "pathlib.Path"):
            return origin(path.args[0])
        if isinstance(path, ast.Constant) and isinstance(path.value, str):
            return "state" if re.match(r"(?:\./)?(?:state|\.git|\.cache|\.claude/worktrees)(?:/|$)", path.value) else ""
        expr = ast.unparse(path)
        if expr in ("Path.home()", "pathlib.Path.home()", "os.environ['HOME']", "os.getenv('HOME')",
                    "os.environ.get('HOME')") or expr.startswith("os.path.expanduser('~"):
            return "home"
        return ""

    found = []
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        if isinstance(n.func, ast.Attribute) and n.func.attr in ("read_text", "read_bytes", "open") and \
                not (isinstance(n.func.value, ast.Name) and n.func.value.id in ("io", "builtins", "os")):
            path = n.func.value
        elif n.args and (isinstance(n.func, ast.Name) and n.func.id in ("open", "read_text") or
                         isinstance(n.func, ast.Attribute) and n.func.attr in ("open", "listdir", "scandir")):
            path = n.args[0]
        else:
            continue
        kind = origin(path)
        if kind == "state" or kind == "home" and not any(a <= n.lineno <= b for a, b in private):
            found.append(n.lineno)
    return sorted(found)


class CleanExport(unittest.TestCase):
    """T-10416: fail before shipping when a fixture directly opens a file outside a clean export."""

    def test_local_home_patches_cover_only_their_own_reads(self):
        src = """def private(tmp):
    with mock.patch.dict(os.environ, HOME=tmp):
        open(os.path.expanduser('~/ok')).read()
    open(os.path.join(os.environ['HOME'], 'later'))
def real():
    (Path.home() / 'data').read_text()
    open(os.path.expanduser('~/.config/tool'))
    os.listdir(os.getenv('HOME'))
    print(Path.home())
"""
        self.assertEqual(export_reads(src), [4, 6, 7, 8])

    def test_local_state_and_git_metadata_are_missing_from_an_archive(self):
        src = """open('state/projects/a.json')
Path('.git/HEAD').read_bytes()
open(os.path.join('.cache', 'record'))
open('.claude/worktrees/result')
open('plugin/tests/test_x.py')
open(os.path.join(tmp, 'state/result'))
text = "open('state/x')"
"""
        self.assertEqual(export_reads(src), [1, 2, 3, 4])

    def test_direct_reads_in_test_fixtures_use_exported_or_private_files(self):
        found = []
        for path in sorted(glob.glob(os.path.join(HERE, "**", "test_*.py"), recursive=True)):
            with open(path, encoding="utf-8-sig") as f:
                found += [f"{os.path.relpath(path, HERE)}:{line}" for line in export_reads(f.read())]
        self.assertEqual(found, [], "use a private fixture home and create missing state in the fixture")


class UndefinedNames(unittest.TestCase):
    def test_every_name_read_is_bound(self):
        # T-0698: renames left _new_context_file, _UPDATE, _veto_note, _mask_substs and _IFS_USE read but bound
        # nowhere, each a NameError at run time (in the guard, a blocked call)
        self.assertEqual(unbound("import os\ndef f(a):\n    return os, a, len, _gone\n"), ["3 _gone"])
        # T-6927: bound only inside another function is unbound here (cli._symbol_names read smap so); a global
        # statement, a nested function's free name, a class body, a lambda and a comprehension are each modelled
        self.assertEqual(unbound("def f():\n    import json as smap\n    return smap\n"
                                 "def g():\n    return smap\n"), ["5 smap"])
        self.assertEqual(unbound("def f():\n    global late\n    late = 1\ndef g():\n    return late\n"
                                 "def h(a):\n    def i():\n        return a\n    return i\n"
                                 "class C:\n    y = 1\n    z = [_ for _ in (y,)]\n"), [])  # the first iterable: the class's
        self.assertEqual(unbound("x = 1\nclass C:\n    y = x\n    def m(self):\n        return y\n"
                                 "f = lambda: gone\nl = [gone2 for _ in ()]\n"), ["5 y", "6 gone", "7 gone2"])
        self.assertEqual(unbound("from os import *\ndef f():\n    return getcwd\n"), [])
        self.assertEqual(unbound("def top(p):\n    r = p\n    return r, gone\n"), ["3 gone"])  # the module's table name
        plugin, found = os.path.dirname(HERE), []
        for path in sorted(glob.glob(f"{plugin}/lib/*.py") + glob.glob(f"{plugin}/lib/sampo/*.py") + glob.glob(f"{plugin}/hooks/*")):
            if not os.path.isfile(path):  # T-0783: importing a hook script leaves hooks/__pycache__/
                continue
            with open(path, encoding="utf-8") as f:
                src = f.read()
            if path.endswith(".py") or src.startswith("#!/usr/bin/env python3"):  # the hooks are extensionless
                found += [f"{os.path.relpath(path, plugin)}:{x}" for x in unbound(src)]
        self.assertEqual(found, [])

class IncompleteNotFailed(unittest.TestCase):
    """T-4476: only the final attempt can supply a failed class. A timeout still holds the lane."""

    cmd = "python3 plugin/tests/run.py test_example"

    def check(self, *, outcomes, record, cmd=None, sized=True, hold=True, root=HERE, env=None):
        from types import SimpleNamespace
        from unittest import mock
        import helpers  # noqa: F401  (isolate state and install the test library path)
        from sampo import cli
        args = SimpleNamespace(hold=hold, evidence=None, timeout=600, timeout_sized=sized)
        with tempfile.TemporaryDirectory() as state, \
                mock.patch.multiple(cli, affected=mock.DEFAULT, guard_stored=mock.DEFAULT, _gate_lines=mock.DEFAULT,
                                    _self_docs_affected=mock.DEFAULT, _estimate=mock.DEFAULT, _venv_env=mock.DEFAULT,
                                    out=mock.DEFAULT) as mocks, \
                mock.patch.multiple(cli.c, load_briefs=mock.DEFAULT, active_brief=mock.DEFAULT, wait_for_load=mock.DEFAULT,
                                    host_load=mock.DEFAULT, run_command=mock.DEFAULT, run_record=mock.DEFAULT) as c:
            p = cli.c.Project("fixture", root, state, lane="T-1")
            with open(os.path.join(state, "meta.json"), "w", encoding="utf-8") as f:
                f.write('{"ambient": false}')
            mocks["affected"].return_value = (cmd or self.cmd, ["test_example.py"], {"example.py"})
            mocks["_estimate"].return_value = None
            mocks["_venv_env"].return_value = (env or {}, None)
            mocks["_gate_lines"].return_value = []
            mocks["_self_docs_affected"].return_value = None
            c["host_load"].return_value = (1.0, 8)
            c["run_command"].side_effect = outcomes
            c["run_record"].side_effect = record
            exit_code = cli._check_affected(p, args)
            _, response, text = mocks["out"].call_args.args
            return exit_code, response, text, c["run_command"].call_args_list

    def test_a_held_check_streams_its_progress_and_a_plain_one_only_what_it_waits_on(self):  # T-7692, T-7828
        done = lambda *a, **k: {"failed": [], "classes": 1, "classes_not_run": 0, "not_run": [], "lines": []}
        for hold in (True, False):
            _, _, _, calls = self.check(outcomes=[(0, "OK (1 tests)\n")], record=done, hold=hold)
            kw = calls[0].kwargs
            self.assertEqual((kw["env"].get("FM_RUN_PROGRESS"), kw["echo"] is not None), ("1" if hold else None, True))

    def test_a_timeout_on_retry_cannot_reuse_the_first_attempts_failed_classes(self):
        stamps = []

        def stalled(*args, run_id, **kw):
            stamps.append(run_id)
            return 124, "deadline"

        def record(root, cmd, run_id):
            if run_id == stamps[0]:
                return {"failed": [{"class": "test_first.Red"}], "classes": 1132, "classes_not_run": 1114,
                        "not_run": ["test_left.Unrun"], "lines": []}

        code, data, text, calls = self.check(outcomes=stalled, record=record)
        self.assertEqual(len(calls), 2)
        self.assertTrue(all(stamps))
        self.assertNotEqual(*stamps)
        self.assertEqual(data["run_id"], stamps[-1])
        self.assertEqual((code, data["exit"], data["cut_off"], data["failed"]), (1, 124, True, []))
        self.assertNotIn("progress", data)
        self.assertNotIn("test_first", text)
        self.assertNotIn("red", data["verdict"])
        self.assertIn("cut off", data["verdict"])

    def test_a_real_failure_before_cutoff_still_blocks_the_lane(self):
        rec = {"failed": [{"class": "test_example.Broken"}], "classes": 1132,
               "classes_not_run": 1114, "not_run": ["test_left.Unrun"], "lines": []}
        code, data, text, calls = self.check(outcomes=[(124, "")], record=lambda *a: rec, hold=False)
        self.assertEqual(code, 1)
        self.assertIn("red: test_example.Broken", data["verdict"])
        self.assertIn("18 of 1132 ran", data["verdict"])
        self.assertIn("18 of 1132 classes ran", data["deadline"])
        self.assertEqual(len(calls), 1)

class AffectedModOwnBudget(unittest.TestCase):
    """T-4242: a slow mod must neither borrow the suite's deadline nor replay it on a retry."""

    cmd = IncompleteNotFailed.cmd
    mod = "cd mods/sampo-ui && ~/.local/bin/claude plugin test ."
    shape = "python3 plugin/tests/run.py test_docs.PluginFiles"
    check = IncompleteNotFailed.check

    def test_held_mod_timeout_retries_only_the_mod_then_runs_shape_from_the_root(self):
        full = f"{self.cmd} && ({self.mod}) && {self.shape}"
        code, data, text, calls = self.check(outcomes=[(0, "ok"), (124, "slow"), (0, "passed"), (0, "")],
                                             cmd=full, record=lambda *a: None)
        self.assertEqual(code, 0)
        self.assertEqual([x.args[1] for x in calls], [self.cmd, self.mod, self.mod, self.shape])
        self.assertTrue(all(x.kwargs["niced"] for x in calls))
        self.assertEqual([bool(x.kwargs["run_id"]) for x in calls], [True, False, False, True])
        self.assertNotEqual(calls[0].kwargs["run_id"], calls[3].kwargs["run_id"])
        self.assertEqual([(s["kind"], s["exit"], s["attempts"]) for s in data["stages"]],
                         [("suite", 0, 1), ("mod", 0, 2), ("shape", 0, 1)])
        self.assertTrue(all(s["limit_s"] > 0 for s in data["stages"]))
        self.assertIn("mod", text)
        self.assertTrue(text.endswith("verdict: green"))

    def test_mod_timeout_reports_its_own_incomplete_stage_without_python_failures(self):
        full = f"{self.cmd} && {self.mod}"
        code, data, text, calls = self.check(outcomes=[(0, "passed"), (124, "timeout")],
                                             cmd=full, record=lambda *a: None, hold=False)
        self.assertEqual((code, data["exit"], data["cut_off"], data["failed"]), (1, 124, True, []))
        self.assertIn("mod", data["verdict"])
        self.assertIn("cut off", data["verdict"])
        self.assertIn("suite", text)
        self.assertEqual(len(calls), 2)

    def test_red_suite_stops_before_mod_and_explicit_deadlines_or_other_shell_templates_stay_intact(self):
        full = f"{self.cmd} && {self.mod}"
        for cmd, sized, expected in ((full, True, self.cmd), (full, False, full),
                                     (full + " && echo done", True, full + " && echo done"),
                                     (full + " || exit 1", True, full + " || exit 1")):
            with self.subTest(cmd=cmd, sized=sized):
                code, data, _, calls = self.check(outcomes=[(1, "failed")], cmd=cmd, sized=sized, record=lambda *a: None)
                self.assertEqual(code, 1)
                self.assertEqual([x.args[1] for x in calls], [expected])
                self.assertIn("red", data["verdict"])

    def test_real_shell_in_a_private_home_retries_only_the_mod_without_changing_the_shape_cwd(self):
        import helpers  # noqa: F401
        from pathlib import Path
        from sampo import core
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in (".local/bin", "mods/sampo-ui", "plugin/tests"):
                (root / directory).mkdir(parents=True)
            fake = root / ".local/bin/claude"
            fake.write_text('#!/bin/sh\nset -eu\ntest "$*" = "plugin test ."\ntest "$PWD" = "$HOME/mods/sampo-ui"\n'
                            'echo mod >> "$HOME/seen"\ntest -e retried || { touch retried; exit 124; }\n')
            fake.chmod(0o700)
            (root / "plugin/tests/run.py").write_text('import sys\nwith open("seen", "a") as f: print(sys.argv[1], file=f)\n')
            full = f"{self.cmd} && ({self.mod}) && {self.shape}"
            real_run = core.run_command

            def launch(path, command, *args, **kw):
                self.assertEqual(kw["env"]["HOME"], tmp)
                self.assertEqual(path, tmp)
                return real_run(path, command, *args, **kw)

            code, data, text, calls = self.check(cmd=full, outcomes=launch, record=lambda *a: None, root=tmp,
                                                env={"HOME": tmp, "PATH": os.defpath})
            self.assertEqual(code, 0, text)
            self.assertEqual((root / "seen").read_text().splitlines(),
                             ["test_example", "mod", "mod", "test_docs.PluginFiles"])

    def test_missing_plugin_never_starts_the_slow_first_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, data, text, calls = self.check(cmd=f"{self.cmd} && {self.mod}", root=tmp,
                                                env={"HOME": tmp}, outcomes=[], record=lambda *a: None)
            self.assertEqual(code, 1)
            self.assertEqual(calls, [])
            self.assertIn("missing plugin directory", text)
            self.assertEqual(data["exit"], 127)

class BuilderChecksTakeLaneSlots(unittest.TestCase):
    """T-4499, T-4514. The builder leaves the single wide run to the accept queue."""

    def test_the_builder_contract_and_the_live_gate_agree_on_who_runs_the_wide_check(self):
        import helpers  # noqa: F401
        import fmguard
        from sampo import hooks
        with open(os.path.join(HERE, "..", "agents", "builder.md"), encoding="utf-8") as f:
            brief = " ".join(f.read().split())
        self.assertIn("Never run \x60sampo check --affected\x60", brief)
        self.assertIn("once at \x60sampo lane accept\x60", brief)
        with tempfile.TemporaryDirectory() as tmp:
            for cmd in ("sampo check --affected", "sampo check --fresh", "sampo check --affected --hold"):
                pl = {"agent_type": "sampo:builder", "agent_id": "builder", "cwd": tmp, "tool_name": "Bash",
                      "tool_input": {"command": cmd}}
                verdict, message = hooks._builder_check_deny(pl, fmguard)
                self.assertEqual(verdict, "deny")
                self.assertIn("once at sampo lane accept", message)
                self.assertIsNone(hooks._builder_check_deny(dict(pl, agent_id=""), fmguard))
                pl["tool_input"]["command"] = "python3 plugin/tests/run.py test_example"
                self.assertIsNone(hooks._builder_check_deny(pl, fmguard))


class RecordAfterCommit(unittest.TestCase):
    """T-6352. Check the order itself even when both operations fall in one wall-clock second."""

    def test_the_lane_and_self_resolution_fixtures_record_the_committed_lane_tip(self):
        import subprocess
        from unittest import mock
        from test_lane_land import LandCase
        from test_lane_train import SelfResolve
        for case in (LandCase, SelfResolve):
            with self.subTest(case=case.__name__):
                fixture = case()
                try:
                    fixture.setUp()
                    tips = []
                    original = fixture.record_clean_run

                    def record(tid, *a, **kw):
                        path = os.path.join(fixture.tmp, "lane1")
                        tips.append(subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True))
                        return original(tid, *a, **kw)

                    with mock.patch.object(fixture, "record_clean_run", record):
                        if case is LandCase:
                            self._land_lane(fixture, 1)
                        else:
                            fixture.lane(1, "stamp.txt")
                    path = os.path.join(fixture.tmp, "lane1")
                    self.assertEqual(tips, [subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True)])
                    if case is LandCase:
                        self._other_land_flags(fixture)
                finally:
                    fixture.doCleanups()

    def _land_lane(self, fixture, n, **flags):
        from unittest import mock
        from test_lane_land import CLEAN_CMD
        from sampo import core as c
        with mock.patch.object(c, "find_project", wraps=c.find_project) as project, \
                mock.patch.object(c, "find_brief", wraps=c.find_brief) as read, \
                mock.patch.object(c, "save_brief", wraps=c.save_brief) as save:
            tid = fixture.lane(n, "stamp.txt", **flags)
        reviewed, checked = flags.get("reviewed", True), flags.get("checked", True)
        b = fixture.brief(tid)
        tip = fixture.git("rev-parse", "HEAD", cwd=b.meta["lane"])
        self.assertEqual(b.meta.get("accepted_tip"), tip if reviewed else None)
        self.assertEqual(tid in fixture.unreviewed_ids, not reviewed)
        self.assertIn(tid, fixture.unchecked_ids)
        self.assertNotIn("check_state", b.meta)
        self.assertNotIn("check_tip", b.meta)
        runs = [line for line in b.evidence() if c.AFFECTED_LABEL + CLEAN_CMD in line]
        self.assertEqual(len(runs), int(checked))
        self.assertEqual((project.call_count, read.call_count, save.call_count), (int(reviewed or checked),) * 3)

    def _other_land_flags(self, fixture):
        # T-10737: reuse the project and seed the remaining briefs without extra task new launches.
        from unittest import mock
        from sampo import core as c
        p = c.find_project(fixture.repo)
        for n, (reviewed, checked) in enumerate(((False, False), (False, True), (True, False)), 2):
            with self.subTest(reviewed=reviewed, checked=checked):
                tid = f"T-{n:04d}"
                b = c.Brief.new(tid, f"Lane {n}", "FEATURE", "S")
                b.meta["lane"] = os.path.join(fixture.tmp, f"lane{n}")
                c.save_brief(p, b)
                with mock.patch.object(fixture, "fm", return_value=mock.Mock(stdout=json.dumps({"id": tid}))) as fm:
                    self._land_lane(fixture, n, reviewed=reviewed, checked=checked)
                fm.assert_called_once()
                self.assertEqual(fm.call_args.args[:2], ("task", "new"))
                if reviewed and not checked:
                    self._check_later_review(fixture, tid)

    def _check_later_review(self, fixture, tid):
        fixture.record_clean_run(tid, ts="2025-01-01T00:00:00Z")
        before = fixture.brief(tid)
        self.assertIn("2025-01-01T00:00:00Z", before.section("Verification evidence"))
        fixture.git("commit", "--allow-empty", "-qm", "later", cwd=before.meta["lane"])
        tip = fixture.stamp_accepted(tid)
        self.assertNotEqual(tip, before.meta["accepted_tip"])
        after = fixture.brief(tid)
        self.assertEqual(after.meta["accepted_tip"], tip)
        self.assertEqual(after.evidence(), before.evidence())
        self.assertNotIn("check_tip", after.meta)


class RawDeadline(unittest.TestCase):
    maxDiff = None  # a ratchet names every file it moved
    def test_the_walker_flags_a_raw_number_added_to_a_clock_and_not_a_scaled_one(self):
        # T-6433: a wait bound that is a bare number runs past its limit on a loaded machine; busy_factor (T-1730) scales it
        self.assertEqual(raw_deadlines("import time\nend = time.monotonic() + 30\n"), ["2"])
        self.assertEqual(raw_deadlines("end = time.time() + 3 * 3600\n"), ["1"])
        self.assertEqual(raw_deadlines("end = time.monotonic() + 30 * busy_factor()\n"), [])
        self.assertEqual(raw_deadlines("end = time.monotonic() + helpers.busy_factor(30)\n"), [])
        self.assertEqual(raw_deadlines("t = time.monotonic()\nend = t + 30\n"), [], "a clock read by name is not judged")

    def test_the_walker_flags_after_handed_to_a_wait_and_leaves_it_as_data(self):
        top = "from helpers import after\n"
        for line in ("run.suite_slot(after(0.5))", "p.wait(after(3))", "go(deadline=after(5))", "while time.time() < after(5): pass",
                     "end = after(5)\nwhile not done and time.time() < end: pass"):
            self.assertEqual(raw_deadlines(top + line + "\n"), ["2"], line)
        self.assertEqual(raw_deadlines("import helpers\nx.join(helpers.after(3))\n"), ["2"])
        for line in ("write(dead, after(3600))", "card = {'expires': after(600)}", "patch(clock, return_value=after(7200))",
                     "later = after(60)\nos.utime(path, (later, later))"):
            self.assertEqual(raw_deadlines(top + line + "\n"), [], line)
        self.assertEqual(raw_deadlines("def after(n): pass\nwait(after(3))\n"), [], "another after() is not the helper")

    def test_every_test_file_keeps_within_its_raw_deadline_allowance(self):
        # T-6433: the allowance is today's count per file and may only shrink: a new raw deadline fails by name, and a
        # file that lost one must lower its allowance, so the ratchet keeps the progress
        with open(os.path.join(HERE, "raw_deadline_allowance.json"), encoding="utf-8") as f:
            allowance = json.load(f)
        counts = {}
        for path in sorted(glob.glob(os.path.join(HERE, "**", "*.py"), recursive=True)):
            with open(path, encoding="utf-8") as f:
                n = len(raw_deadlines(f.read()))
            if n:
                counts[os.path.relpath(path, HERE)] = n
        grew = {k: (allowance.get(k, 0), n) for k, n in counts.items() if n > allowance.get(k, 0)}
        shrank = {k: (v, counts.get(k, 0)) for k, v in allowance.items() if counts.get(k, 0) < v}
        self.assertEqual(grew, {}, "a new raw deadline: wrap the number in helpers.busy_factor() (T-1730)")
        self.assertEqual(shrank, {}, "fewer raw deadlines than allowed: lower the count in raw_deadline_allowance.json")


WALK_CALLS = {"walk", "glob", "iglob", "listdir", "scandir", "rglob", "iterdir"}
_WALK_TEXT = re.compile(r"\b(?:lib_trees|" + "|".join(sorted(WALK_CALLS)) + r")\(|ls-files")
_TREE_TEXT = re.compile(r"\b(?:PLUGIN|LIB|__file__|lib_trees)\b")  # lib_trees: helpers' parse of the whole library


def _read_names(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def tree_walkers(text):
    """T-8638: the test classes of one module that list files of this checkout: a walk, a glob, a folder listing or a git
    ls-files whose folder comes from __file__ or from helpers' PLUGIN or LIB, in the class or in a module function it uses. A
    walk of a scratch folder names none of them. A name's origin is followed through plain assignments only."""
    lines = {text.count("\n", 0, m.start()) + 1 for m in _WALK_TEXT.finditer(text)} if _TREE_TEXT.search(text) else ()
    if not lines:
        return set()
    body = ast.parse(text).body

    def grown(roots, nodes):
        for n in nodes:
            if isinstance(n, ast.Assign) and _read_names(n.value) & roots:
                roots = roots | {t.id for t in n.targets if isinstance(t, ast.Name)}
        return roots
    roots = {"__file__"} | {a.asname or a.name for n in body if isinstance(n, ast.ImportFrom) and n.module == "helpers"
                            for a in n.names if a.name in ("PLUGIN", "LIB")}
    roots = grown(roots, body)

    def walks(node):
        inside = list(ast.walk(node))
        near = grown(roots, inside)
        for n in inside:
            if not isinstance(n, ast.Call) or not any(n.lineno <= i <= n.end_lineno for i in lines):
                continue
            name = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
            if name == "lib_trees" or (name in WALK_CALLS or any(isinstance(x, ast.Constant) and x.value == "ls-files" for x in ast.walk(n))) \
                    and _read_names(n) & near:
                return True
        return False
    defs = [n for n in body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
    found = {n for n in defs if any(n.lineno <= i <= n.end_lineno for i in lines) and walks(n)}
    through = {n.name for n in found if isinstance(n, ast.FunctionDef)}
    used = {n: _read_names(n) for n in defs} if through else {}
    while more := {n for n in used if n not in found and used[n] & through}:
        found |= more
        through |= {n.name for n in more if isinstance(n, ast.FunctionDef)}
    return {n.name for n in found if isinstance(n, ast.ClassDef)}


class WholeTreeScans(unittest.TestCase):
    """T-8638: a test class that reads the whole tree goes red on a change it is not linked to. Outside the lists that a
    lane's check and the live gate run (core.REPO_SHAPE, core.REPO_INVENTORIES, train.LIVE_SCANS), it is red after the merge."""
    maxDiff = None

    def setUp(self):
        import helpers  # noqa: F401  (installs the library path)
        # the classes in no gate on 2026-12-23 (N-12 counted 73 by hand). It only shrinks: a new one goes in a gate's list
        with open(os.path.join(HERE, "ungated_scans.json"), encoding="utf-8") as f:
            self.known = set(json.load(f))

    def ungated(self, pattern="test_*.py"):
        from sampo import core as c
        from sampo import train
        listed = {n for n, _ in c.REPO_INVENTORIES} | set(c.repo_shape_classes())
        gates = {*c.repo_shape_modules(), *train.live_scan_modules()}  # their whole modules run in a gate
        out = set()
        for path in glob.glob(os.path.join(HERE, pattern)):
            mod = os.path.basename(path)[:-3]
            if mod not in gates:
                with open(path, encoding="utf-8") as f:
                    out |= {f"{mod}.{k}" for k in tree_walkers(f.read())}
        return out - listed

    def test_a_class_that_scans_the_tree_is_in_a_list_a_gate_runs(self):
        found = self.ungated()
        self.assertEqual(sorted(found - self.known), [], "it reads the whole tree and no gate runs it: add it to "
                         "core.REPO_INVENTORIES with the files that can break it (or its module to train.LIVE_SCANS)")
        self.assertEqual(sorted(self.known - found), [], "in a gate now, or gone: drop it from ungated_scans.json")

    def test_a_scanner_taken_off_its_list_is_named(self):
        from unittest import mock
        from sampo import core as c
        from sampo import train
        for where, name, cut in ((c, "REPO_SHAPE", "test_rename_scan"), (train, "LIVE_SCANS", "test_private_terms")):
            with self.subTest(cut=cut):
                self.assertEqual(self.ungated(cut + ".py"), set())
                with mock.patch.object(where, name, tuple(n for n in getattr(where, name) if n != cut)):
                    self.assertTrue(self.ungated(cut + ".py") - self.known, "off its list, it is named")

    def test_the_scan_sees_a_walk_through_a_name_a_helper_and_git_and_no_scratch_walk(self):
        src = ("import os, subprocess\nfrom helpers import PLUGIN\nHERE = os.path.dirname(__file__)\nDOCS = os.path.join(HERE, 'd')\n"
               "def files():\n    return os.listdir(DOCS)\n"
               "class Direct:\n    def test_a(self):\n        d = os.path.join(PLUGIN, 'agents')\n        list(os.walk(d))\n"
               "class Through:\n    def test_a(self):\n        files()\n"
               "class Git:\n    def test_a(self):\n        subprocess.run(['git', '-C', PLUGIN, 'ls-files'])\n"
               "class Scratch:\n    def test_a(self):\n        os.listdir(self.tmp)\n        open(os.path.join(PLUGIN, 'x'))\n")
        self.assertEqual(tree_walkers(src), {"Direct", "Through", "Git"})


# the standard library and the builtins, less what can run code of ours under another name
STDLIB = sys.stdlib_module_names - {"runpy", "importlib", "subprocess", "multiprocessing"}
BUILTINS = set(dir(builtins)) - {"exec", "eval", "__import__"}


def _dotted(n):
    parts = []
    while isinstance(n, ast.Attribute):
        parts.append(n.attr)
        n = n.value
    return [n.id, *reversed(parts)] if isinstance(n, ast.Name) else []


def _mocks(nodes):
    """(the (module, name) pairs the mock.patch calls among nodes replace, whether any of them makes a mock)"""
    pairs, made = set(), False
    for n in nodes:
        f = _dotted(n.func) if isinstance(n, ast.Call) else []
        if f[-1:] and f[-1] in ("Mock", "MagicMock", "AsyncMock", "create_autospec"):
            made = True
        elif f[-2:] == ["patch", "object"] and len(n.args) > 1 and isinstance(n.args[1], ast.Constant) and _dotted(n.args[0]):
            pairs.add((_dotted(n.args[0])[-1], n.args[1].value))
            made = True
        elif f[-1:] == ["patch"] and n.args and isinstance(n.args[0], ast.Constant) and "." in str(n.args[0].value):
            pairs.add(tuple(n.args[0].value.split(".")[-2:]))
            made = True
    return pairs, made


def mock_only_tests(src):
    """T-8638: "Class.test" of each test that makes a mock and asserts, yet runs no code but its mocks' and the standard
    library's: every function of ours it names is one that it (or its class's setUp) replaced, so it passes whatever the code
    does. A helper called through self, a function of the module, a name of unknown origin count as code: only the certain
    ones are named."""
    makes = [src.count("\n", 0, m.start()) + 1 for m in re.finditer(r"Mock\(|create_autospec|\bpatch\b", src)]
    if not makes:
        return []
    tree = ast.parse(src)
    out = []

    def near(n):  # a line of n names a mock: the rest needs no reading
        i = bisect.bisect_left(makes, n.lineno)
        return i < len(makes) and makes[i] <= n.end_lineno

    def plain(nodes):  # the names that are the standard library's
        return {a.asname or a.name.split(".")[0] for n in nodes if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names
                if ((n.module or "") if isinstance(n, ast.ImportFrom) else a.name).split(".")[0] in STDLIB}
    known = plain(tree.body) | BUILTINS
    for cls in (n for n in tree.body if isinstance(n, ast.ClassDef) and near(n)):
        base = _mocks(x for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in ("setUp", "setUpClass")
                      for x in ast.walk(n))[0]
        for t in (n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test") and near(n)):
            nodes = [x for st in t.body for x in ast.walk(st)]
            pairs, mocked = _mocks(nodes)
            if not mocked:
                continue
            pairs |= base
            ours = known | plain(nodes)
            for n in nodes:
                if isinstance(n, ast.withitem) and isinstance(n.optional_vars, ast.Name) and _mocks(ast.walk(n.context_expr))[1]:
                    ours.add(n.optional_vars.id)
                elif isinstance(n, ast.Assign) and _mocks(ast.walk(n.value))[1]:
                    ours |= {x.id for x in n.targets if isinstance(x, ast.Name)}
            # what a patch names is no use of it: mock.patch.object(lanes, "land")
            aside = {id(x) for n in nodes if isinstance(n, ast.Call) and n.args and "patch" in _dotted(n.func)
                     for x in ast.walk(n.args[0])}
            asserts = real = False
            for n in nodes:
                d = _dotted(n) if isinstance(n, (ast.Attribute, ast.Name)) and isinstance(n.ctx, ast.Load) else []
                if isinstance(n, ast.Call) and not _dotted(n.func):
                    real = real or not isinstance(n.func, ast.Attribute)  # x[0]() is unknown; "a".join() and f().y() are not
                if not d or id(n) in aside:
                    continue
                if d[0] == "self":
                    asserts = asserts or d[-1].startswith("assert")
                    real = real or len(d) == 2 and not d[1].startswith("assert") and d[1] not in ("subTest", "enterContext", "addCleanup")
                elif d[0] in ours:
                    asserts = asserts or d[-1].startswith("assert_")
                elif len(d) > 1:
                    real = real or tuple(d[-2:]) not in pairs
                # a bare name of ours alone (the module in `lanes.land`, a loop variable) says nothing until it is called
            real = real or any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id not in ours for n in nodes)
            if asserts and not real:
                out.append(f"{cls.name}.{t.name}")
    return out


class MockOnlyTests(unittest.TestCase):
    """T-8638: 28 tasks shipped a test whose only path to the behaviour was a mock."""

    KNOWN = {}
    maxDiff = None

    def test_no_test_checks_only_the_mocks_it_made(self):
        found = set()
        for path in glob.glob(os.path.join(HERE, "test_*.py")):
            with open(path, encoding="utf-8") as f:
                text = f.read()
            if "mock" in text:
                found |= {f"{os.path.basename(path)[:-3]}.{n}" for n in mock_only_tests(text)}
        self.assertEqual(sorted(found - set(self.KNOWN)), [], "it asserts only on mocks it set up and calls no code of ours: "
                         "call the code under test, with only its outside replaced")
        self.assertEqual(sorted(set(self.KNOWN) - found), [], "listed, but no longer mock-only: drop it")

    def test_the_lint_names_a_mock_only_test_and_leaves_a_real_one(self):
        src = ("from unittest import mock\nfrom sampo import lanes\n"
               "class T:\n"
               "    def test_own_mock(self):\n        f = mock.Mock(return_value=3)\n        self.assertEqual(f(), 3)\n"
               "    def test_replaced(self):\n        with mock.patch.object(lanes, 'land', return_value=1) as m:\n"
               "            lanes.land('x')\n        m.assert_called_once_with('x')\n"
               "    def test_real(self):\n        with mock.patch.object(lanes, 'land', return_value=1) as m:\n"
               "            lanes.train('x')\n        m.assert_called_once_with('x')\n"
               "    def test_handed_on(self):\n        m = mock.Mock()\n        self.assertRaises(ValueError, lanes.land, m)\n"
               "    def test_helper(self):\n        m = mock.Mock()\n        self.run_it(m)\n        m.assert_called_once()\n"
               "    def test_no_mock(self):\n        self.assertEqual(1, 1)\n")
        self.assertEqual(mock_only_tests(src), ["T.test_own_mock", "T.test_replaced"])
