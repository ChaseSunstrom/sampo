"""T-5900: no stub or bad pid reaches a kill that signals every process.

On 2026-11-22 a test stubbed subprocess.Popen with a MagicMock; its pid converts to 1 and os.killpg(1, SIGKILL) is
kill(-1, SIGKILL): every process of the user died, three times. Three layers: the runner refuses such a pid in every
class (killguard.py, installed by run.py's BOOT and helpers.py), lib has one helper (sampo.killsafe) that signals only a
plain int pid above 1, and a shape test keeps every other nonzero-signal os.kill/os.killpg out of lib.

SAFETY: no test here sends a signal to a pid it did not start. The refusals are proved on a fake `real` function, and
the installed wrappers are only called after the test has checked they are installed."""
import ast
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "lib")
for _p in (HERE, LIB):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import killguard  # noqa: E402
from sampo import killsafe  # noqa: E402

BAD = [("MagicMock", mock.MagicMock()), ("Mock", mock.Mock()), ("None", None), ("True", True), ("'7'", "7"),
       ("0", 0), ("1", 1), ("-1", -1)]


def _sleeper():
    """A child of this test in its own session and group: the one process these tests may signal."""
    return subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class TheRunnerRefuses(unittest.TestCase):
    """Proved on a fake `real`: a wrapper that let one through would signal the fake, never a process."""

    def wrapped(self, name):
        real = mock.Mock()
        return killguard._guard(real, name), real

    def test_bad_pids_raise_and_signal_nothing(self):
        for name in ("kill", "killpg"):
            for label, pid in BAD:
                with self.subTest(call=name, pid=label):
                    fn, real = self.wrapped(name)
                    with self.assertRaises(killguard.KillRefused):
                        fn(pid, signal.SIGKILL)
                    real.assert_not_called()

    def test_a_pid_that_is_not_a_plain_int_is_refused_even_for_signal_zero(self):
        for label, pid in BAD[:5]:
            with self.subTest(pid=label):
                fn, real = self.wrapped("kill")
                with self.assertRaises(killguard.KillRefused):
                    fn(pid, 0)
                real.assert_not_called()

    def test_signal_zero_to_a_small_int_pid_is_a_check_not_a_kill(self):
        for pid in (0, 1):
            fn, real = self.wrapped("kill")
            fn(pid, 0)
            real.assert_called_once_with(pid, 0)

    def test_a_real_pid_passes_with_its_signal(self):
        fn, real = self.wrapped("killpg")
        fn(4242, signal.SIGTERM)
        real.assert_called_once_with(4242, signal.SIGTERM)

    def test_a_bad_signal_is_refused(self):
        fn, real = self.wrapped("kill")
        with self.assertRaises(killguard.KillRefused):
            fn(4242, None)
        real.assert_not_called()

    def test_the_refusal_is_loud_on_stderr(self):
        fn, _ = self.wrapped("killpg")
        with mock.patch.object(sys, "stderr") as err, self.assertRaises(killguard.KillRefused):
            fn(1, signal.SIGKILL)
        self.assertIn("killguard", "".join(c.args[0] for c in err.write.call_args_list))


class TheRunnerInstallsIt(unittest.TestCase):
    def test_os_kill_and_killpg_are_the_wrappers_in_this_worker(self):
        killguard.install()
        killguard.install()  # twice: still one wrapper, not a wrapper of a wrapper
        self.assertTrue(getattr(os.kill, "killguard", False), "run.py's BOOT installs it before every class")
        self.assertTrue(getattr(os.killpg, "killguard", False))
        self.assertFalse(getattr(os.kill.__wrapped__, "killguard", False))

    def test_the_installed_wrappers_refuse_a_mock_pid_and_still_signal_a_real_child(self):
        killguard.install()
        self.assertTrue(os.killpg.killguard and os.kill.killguard)  # checked first: only then is the next line safe
        for label, pid in BAD:
            with self.subTest(pid=label):
                with self.assertRaises(killguard.KillRefused):
                    os.killpg(pid, signal.SIGKILL)
                with self.assertRaises(killguard.KillRefused):
                    os.kill(pid, signal.SIGKILL)
        child = _sleeper()
        try:
            os.killpg(child.pid, signal.SIGKILL)
            self.assertEqual(child.wait(timeout=30), -signal.SIGKILL)
            os.kill(os.getpid(), 0)  # an existence check with an int pid is allowed
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()

    def test_run_py_boots_every_class_with_it_plain_unittest_included(self):
        """The runner's own BOOT, run on a class that never imports helpers: the wrappers are in place before it starts.
        The class only reads the marker; it signals nothing."""
        import run
        self.assertLess(run.BOOT.index("killguard.install()"), run.BOOT.index("unittest.main("))
        with tempfile.TemporaryDirectory(prefix="killguard-") as tmp:
            with open(os.path.join(tmp, "plainmod.py"), "w") as f:
                f.write("import os, unittest\n"
                        "class Plain(unittest.TestCase):\n"
                        "    def test_guarded(self):\n"
                        "        self.assertTrue(getattr(os.kill, 'killguard', False) and getattr(os.killpg, 'killguard', False))\n")
            env = {k: v for k, v in os.environ.items() if k != "RUNPY_CPU"}
            env["PYTHONPATH"] = tmp
            got = subprocess.run([sys.executable, "-c", run.BOOT, "0", "-q", "plainmod.Plain"], cwd=HERE, env=env,
                                 capture_output=True, text=True, timeout=100)
        self.assertEqual(got.returncode, 0, got.stderr)
        self.assertIn("OK", got.stderr)

    def test_a_failed_killguard_import_beside_the_runner_is_raised_not_swallowed(self):
        """T-7560: BOOT's ModuleNotFoundError for killguard is swallowed only when killguard.py is not beside the tests.
        With the file present the failure must stop the run; in a scratch folder without it, toy classes still run."""
        import run
        boot = "import sys\nsys.modules['killguard'] = None  # the import fails as a missing module would\n" + run.BOOT

        def boot_in(folder):
            with open(os.path.join(folder, "plainmod.py"), "w") as f:
                f.write("import unittest\nclass Plain(unittest.TestCase):\n    def test_ok(self):\n        pass\n")
            env = {k: v for k, v in os.environ.items() if k != "RUNPY_CPU"}
            env["RUNPY_TESTS"] = folder
            return subprocess.run([sys.executable, "-c", boot, "0", "-q", "plainmod.Plain"], cwd=folder, env=env,
                                  capture_output=True, text=True, timeout=100)

        with tempfile.TemporaryDirectory(prefix="killguard-") as scratch:
            self.assertEqual(boot_in(scratch).returncode, 0)  # run.py copied alone: no killguard.py, toy classes run
        with tempfile.TemporaryDirectory(prefix="killguard-") as beside:
            with open(os.path.join(beside, "killguard.py"), "w") as f:
                f.write("install = None\n")
            got = boot_in(beside)
        self.assertNotEqual(got.returncode, 0)
        self.assertIn("ModuleNotFoundError", got.stderr)

    def test_helpers_installs_it_for_a_plain_unittest_run(self):
        got = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import helpers, os; "
                              "print(getattr(os.kill, 'killguard', False), getattr(os.killpg, 'killguard', False))",
                              HERE], capture_output=True, text=True, timeout=100)
        self.assertEqual(got.stdout.strip(), "True True", got.stderr)


class TheLibHelper(unittest.TestCase):
    def test_bad_pids_signal_nothing(self):
        for label, pid in BAD:
            with self.subTest(pid=label):
                with mock.patch("os.killpg") as g, mock.patch("os.kill") as k:
                    self.assertIs(killsafe.killpg(pid, signal.SIGKILL), False)
                    self.assertIs(killsafe.kill(pid, signal.SIGKILL), False)
                g.assert_not_called()
                k.assert_not_called()

    def test_a_started_plain_int_is_signalled_and_reported(self):
        """T-6095: a plain int is signalled only when this process started it; the mocks keep the signals off a real pid."""
        child = _sleeper()
        killsafe.started(child)
        try:
            with mock.patch("os.killpg") as g, mock.patch("os.kill") as k:
                self.assertIs(killsafe.killpg(child.pid, signal.SIGTERM), True)
                self.assertIs(killsafe.kill(child.pid, signal.SIGKILL), True)
            g.assert_called_once_with(child.pid, signal.SIGTERM)
            k.assert_called_once_with(child.pid, signal.SIGKILL)
        finally:
            child.kill()
            child.wait()

    def test_a_real_child_dies_and_a_pid_that_was_not_started_is_refused(self):
        child = _sleeper()
        try:
            self.assertIs(killsafe.killpg(child.pid, signal.SIGKILL), True)
            self.assertEqual(child.wait(timeout=30), -signal.SIGKILL)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
        with mock.patch("os.kill") as k:  # T-6095: past pid_max, and not ours: refused, not an ESRCH from the kernel
            self.assertIs(killsafe.kill(2 ** 22 + 7, signal.SIGKILL), False)
        k.assert_not_called()

    def test_call_sites_with_a_stubbed_popen_signal_nothing(self):
        """The 2026-11-22 shape on the sites that take a Popen: core.kill_group and pilotsig._kill_group."""
        from sampo import core, pilotsig
        for fn in (core.kill_group, pilotsig._kill_group):
            for label, pid in BAD[:5]:
                with self.subTest(fn=fn.__name__, pid=label):
                    proc = mock.MagicMock()
                    proc.pid = pid
                    with mock.patch("os.killpg") as g, mock.patch("os.kill") as k:
                        fn(proc)
                    g.assert_not_called()
                    k.assert_not_called()


KILLS = ("kill", "killpg", "pthread_kill")
MODS = ("os", "posix", "nt", "signal")


def _os_names(tree):
    """The names this module binds to a module that has kill (`import os`, `import os as _os`, `import posix`, signal)."""
    names = {"os", "posix", "nt", "signal"}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            names |= {a.asname for a in n.names if a.name in MODS and a.asname}
    return names


def _chain(n):
    """The dotted names under an Attribute/Name (core.os.kill -> ['core', 'os', 'kill']), or None when it is not a plain chain."""
    out = []
    while isinstance(n, ast.Attribute):
        out.append(n.attr)
        n = n.value
    if isinstance(n, ast.Name):
        return [n.id, *reversed(out)]
    return None


def _os_module(n):
    """T-14990: an expression that is the os module with no name bound to it: importlib.import_module('os'),
    __import__('os'), sys.modules['os']."""
    if isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value in MODS:
        return _chain(n.func) in (["importlib", "import_module"], ["__import__"])
    if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and n.slice.value in MODS:
        return _chain(n.value) == ["sys", "modules"]
    return False


def _at_call_time(tree):
    """The ids of the nodes that run when a function is called: not a default, a decorator or a line of the module."""
    return {id(n) for fn in ast.walk(tree) if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
            for part in (fn.body if isinstance(fn.body, list) else [fn.body]) for n in ast.walk(part)}


def kill_sites(src, filename="<src>", guarded=False):
    """[(line, why)] of every os.kill/os.killpg use in `src` that is not a call with the constant signal 0 (an existence
    check). A call with any other signal, a reference that is not a call (an alias, `(os.killpg if g else os.kill)(...)`,
    a getattr) and `from os import kill` are all sites, and so is a Popen subclass that sets its own pid: the send_signal,
    kill and terminate it inherits signal that number. guarded (T-14990): the file runs under killguard.install(), which
    swaps os.kill and os.killpg, so a use of those two inside a function is covered; what was bound before the swap (an
    import, a default, a line of the module) or goes round it (posix, signal, a Popen's own pid) stays a site."""
    tree = ast.parse(src, filename)
    oss, found, calls = _os_names(tree), [], set()
    later = _at_call_time(tree) if guarded else ()
    swapped = {"os", *(a.asname for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names if a.name == "os" and a.asname)}

    def covered(n):
        return id(n) in later and (_chain(n) or [""])[-2:-1] in [[name] for name in swapped]
    star = any(isinstance(n, ast.ImportFrom) and n.module in MODS and any(a.name == "*" for a in n.names)
               for n in ast.walk(tree))  # T-14990: `from os import *` binds a bare kill() to os.kill

    def is_kill(n):
        if not isinstance(n, ast.Attribute) or n.attr not in KILLS:
            return False
        if _os_module(n.value):  # T-14990: the module reached with no name bound to it
            return True
        c = _chain(n.value)
        return bool(c) and any(p in oss for p in c)

    for n in ast.walk(tree):
        if isinstance(n, ast.ClassDef) and any((_chain(b) or [""])[-1] == "Popen" for b in n.bases):
            found += [(m.lineno, "a Popen subclass that sets its own pid") for m in ast.walk(n)
                      if isinstance(m, ast.Attribute) and m.attr == "pid" and isinstance(m.ctx, ast.Store)]
        bare = star and isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in KILLS
        if isinstance(n, ast.Call) and (bare or is_kill(n.func)):
            calls.add(id(n.func))
            zero = len(n.args) == 2 and isinstance(n.args[1], ast.Constant) and n.args[1].value == 0 \
                and not isinstance(n.args[1].value, bool) and not n.keywords
            if not zero and not covered(n.func):
                name = n.func.attr if isinstance(n.func, ast.Attribute) else n.func.id
                found.append((n.lineno, f"{name} with a signal that is not the constant 0"))
        elif isinstance(n, ast.ImportFrom) and n.module in MODS and any(a.name in KILLS for a in n.names):
            found.append((n.lineno, "from os import kill/killpg"))
        elif (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "getattr" and len(n.args) >= 2
              and any(p in oss for p in (_chain(n.args[0]) or ()))
              and isinstance(n.args[1], ast.Constant) and n.args[1].value in KILLS):
            found.append((n.lineno, "getattr(.., 'kill')"))
    for n in ast.walk(tree):
        if is_kill(n) and id(n) not in calls and not covered(n):
            found.append((n.lineno, f"os.{n.attr} used without being called"))
    return sorted(found)


def _python_file(path):
    if path.endswith(".py"):
        return True
    try:
        with open(path, "rb") as f:
            return b"python" in f.readline()  # a hook script with a python shebang
    except OSError:
        return False


def lib_files():
    """Every python file that can signal: plugin/lib, plugin/hooks, and the test helpers (forkcli, run.py, ...: not the
    test_*.py modules, which only stub or signal a child they started, and not killguard.py, which wraps the real call)."""
    plugin, out = os.path.dirname(HERE), []
    for top in ("lib", "hooks", "tests"):
        for root, dirs, files in os.walk(os.path.join(plugin, top)):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", "fixtures")]
            for f in files:
                if top == "tests" and (f.startswith("test_") or f == "killguard.py"):
                    continue
                if _python_file(os.path.join(root, f)):
                    out.append(os.path.join(root, f))
    return sorted(out)


def installs_guard(src):
    """True when `src` calls killguard.install(): a test helper that cannot import sampo.killsafe (run.py runs alone in a
    scratch folder) has the runner's guard on os.kill/os.killpg itself, which refuses what killsafe would."""
    return any(isinstance(n, ast.Call) and _chain(n.func) == ["killguard", "install"] for n in ast.walk(ast.parse(src)))


# T-6237: the headless hook's watch ends the child it forked itself, and must answer when an import stalls, so it can load
# no module of ours for the kill. These exact lines only: _pid is os.fork's own result there, never 0 or a read value.
REVIEWED = {"hooks/hook": ("os.killpg(_pid, signal.SIGKILL)", "os.kill(_pid, signal.SIGKILL)")}


class TheShape(unittest.TestCase):
    """The next new kill site that signals with a nonzero signal must go through sampo.killsafe, or this fails."""

    def test_no_nonzero_signal_os_kill_in_lib_outside_the_helper(self):
        bad = []
        for path in lib_files():
            if os.path.basename(path) == "killsafe.py":
                continue
            with open(path, encoding="utf-8") as f:
                src = f.read()
            if "kill" not in src:
                continue
            try:
                # a test helper under the runner's own guard (a test below pins which) answers for what goes round it
                sites = kill_sites(src, path, guarded=os.sep + "tests" + os.sep in path and installs_guard(src))
            except SyntaxError:
                if path.endswith(".py"):
                    raise
                continue  # a script whose first line says python but is not
            rel, text = os.path.relpath(path, os.path.dirname(HERE)), src.splitlines()
            sites = [(line, why) for line, why in sites if text[line - 1].strip() not in REVIEWED.get(rel, ())]
            for line, why in sites:
                bad.append(f"{os.path.relpath(path, os.path.dirname(HERE))}:{line}: {why}")
        self.assertFalse(bad, "route these through sampo.killsafe.kill/killpg (T-5900: killpg(1) kills every process):\n"
                         + "\n".join(bad))

    def test_the_hooks_reviewed_kill_is_only_the_child_it_forked(self):
        with open(os.path.join(os.path.dirname(HERE), "hooks", "hook"), encoding="utf-8") as f:
            tree = ast.parse(f.read())
        given = [n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
                 for t in n.targets if isinstance(t, ast.Name) and t.id == "_pid"]
        self.assertEqual(sorted(ast.unparse(v) for v in given), ["None", "os.fork()"])
        self.assertEqual(len(kill_sites(ast.unparse(tree))), 2, "one group kill and its fallback")

    def test_a_kill_reached_without_a_bound_os_name_is_a_site(self):  # T-14990
        for src in ("import importlib\nimportlib.import_module('os').kill(1, 9)\n",
                    "__import__('os').killpg(5, 9)\n",
                    "import sys\nsys.modules['os'].kill(7, 9)\n",
                    "from os import *\nkill(3, 9)\n"):
            self.assertTrue(kill_sites(src), src)
        self.assertEqual(kill_sites("import importlib\nimportlib.import_module('os').kill(1, 0)\n"), [])  # a check

    def test_a_popen_subclass_that_sets_its_pid_is_a_site(self):  # T-14990
        own = "class P(subprocess.Popen):\n    def __init__(self, pid):\n        self.pid = pid\nP(1).send_signal(9)\n"
        self.assertEqual(kill_sites(own), [(3, "a Popen subclass that sets its own pid")])
        self.assertEqual(kill_sites("class P(subprocess.Popen):\n    pass\nP(['x']).send_signal(9)\n"), [])

    def test_a_guarded_helper_answers_for_what_goes_round_the_guard(self):  # T-14990
        for src, n in {"import os\ndef f(p):\n    os.killpg(p, 9)\n": 0,
                       "import os as _o\ndef f(p):\n    _o.kill(p, 9)\n": 0,
                       "import os\ndef f(kill=None):\n    kill = kill or os.kill\n": 0,
                       "import os\ndef f(p, kill=os.kill):\n    kill(p, 9)\n": 1,
                       "import os\nk = os.killpg\n": 1,
                       "from os import killpg\n": 1,
                       "import posix\ndef f(p):\n    posix.kill(p, 9)\n": 1,
                       "import signal\ndef f(t):\n    signal.pthread_kill(t, 9)\n": 1}.items():
            with self.subTest(src=src):
                self.assertEqual(len(kill_sites(src, guarded=True)), n, kill_sites(src, guarded=True))

    def test_the_scan_reaches_the_test_helpers_and_the_hooks(self):
        names = {os.path.relpath(p, os.path.dirname(HERE)) for p in lib_files()}
        for must in ("tests/forkcli.py", "tests/run.py", "tests/helpers.py", "lib/sampo/core.py", "hooks/wait-timer"):
            self.assertIn(must, names)
        self.assertNotIn("tests/killguard.py", names)

    def test_a_test_helper_counts_as_guarded_only_when_it_installs_the_guard(self):
        self.assertTrue(installs_guard("import killguard\nkillguard.install()\n"))
        self.assertFalse(installs_guard("import killguard\n"))
        self.assertFalse(installs_guard("def f():\n    install()\n"))
        for name in ("forkcli.py", "run.py", "helpers.py", "bench_hooks.py"):
            with self.subTest(name=name), open(os.path.join(HERE, name), encoding="utf-8") as f:
                self.assertTrue(installs_guard(f.read()))

    def test_the_helper_is_the_only_file_that_calls_them(self):
        with open(os.path.join(LIB, "sampo", "killsafe.py"), encoding="utf-8") as f:
            sites = kill_sites(f.read())
        self.assertEqual(len(sites), 6, sites)  # interrupt_main (T-12482: SIGINT to our own main thread, no pid), killpg, kill (T-6095: the started check), kill_other (a recorded pid),
        # killpg_other (T-6184: a runner's group, named by its checked start-time record, as session.stop and smith name it)
        # and killpg_self (T-1821: exactly our own group, the one pid killpg_other refuses; fm pause --now's own session)

    def test_the_scan_sees_each_form(self):
        cases = {
            "import os\nos.killpg(p.pid, 9)\n": 1,
            "import os\nos.kill(pid, signal.SIGTERM)\n": 1,
            "import os as _o\n_o.kill(pid, sig)\n": 1,
            "import os\n(os.killpg if g else os.kill)(pid, sig)\n": 2,
            "from os import killpg\n": 1,
            "import os\nk = os.kill\n": 1,
            "import os\ngetattr(os, 'killpg')(1, 9)\n": 1,
            "import os\nos.kill(pid, 0)\nos.killpg(pid, 0)\n": 0,
            "import os\nos.kill(pid, signal=0)\n": 1,
            "import os\nos.kill(pid, False)\n": 1,
            "import subprocess\nproc.kill()\n": 0,
            "from sampo import core\ncore.os.kill(pid, 9)\n": 1,
            "import posix\nposix.kill(pid, 9)\n": 1,
            "import posix as p\np.killpg(pid, 9)\n": 1,
            "import signal\nsignal.pthread_kill(tid, 9)\n": 1,
            "from signal import pthread_kill\n": 1,
            "from os import kill as k\n": 1,
            "from posix import killpg\n": 1,
            "from sampo import core\ngetattr(core.os, 'kill')(1, 9)\n": 1,
            "import os\ngetattr(os, \"killpg\")(1, 9)\n": 1,
            "import signal\nsignal.pthread_kill(tid, 0)\n": 0,
            "import os\nself.os.kill(pid, 9)\n": 1,
        }
        for src, n in cases.items():
            with self.subTest(src=src):
                self.assertEqual(len(kill_sites(src)), n, kill_sites(src))


class PidValues(unittest.TestCase):
    def test_every_signal_entry_refuses_invalid_ids_before_inspection(self):
        with mock.patch("os.kill") as one, mock.patch("os.killpg") as group, mock.patch("builtins.open") as read:
            for sink in (killsafe.kill, killsafe.killpg, killsafe.kill_other, killsafe.killpg_other, killsafe.killpg_self):
                for pid in (0, 1, -1, None, True, "1234", mock.Mock()):
                    with self.subTest(sink=sink, pid=pid):
                        self.assertIs(sink(pid, signal.SIGTERM), False)
            read.assert_not_called()
            one.assert_not_called()
            group.assert_not_called()


class ReusedPid(unittest.TestCase):
    def test_mismatched_ticks_override_even_a_matching_parent(self):
        record = b"4243 (new child) S 202 " + b"0 " * 17 + b"101"
        with mock.patch.dict(killsafe._STARTED, {4243: 100}), mock.patch("os.getpid", return_value=202), \
                mock.patch("builtins.open", mock.mock_open(read_data=record)), \
                mock.patch("os.kill") as one, mock.patch("os.killpg") as group:
            self.assertFalse(killsafe.ours(4243))
            self.assertFalse(killsafe.kill(4243, signal.SIGTERM))
            self.assertFalse(killsafe.killpg(4243, signal.SIGTERM))
            one.assert_not_called()
            group.assert_not_called()

    def test_matching_command_at_reused_pid_does_not_hold_a_lane(self):
        from sampo import pilotsig
        claim = mock.Mock(meta={})
        with mock.patch.object(pilotsig.c, "_proc_info", return_value=(42, 4243, "100")) as info, \
                mock.patch.object(pilotsig, "alive", side_effect=lambda pid, *args: bool(pid)):
            pilotsig._claim_pilot(claim, 4243)
            self.assertTrue(pilotsig.held(claim))
            info.return_value = (42, 4243, "101")
            self.assertFalse(pilotsig.held(claim))
            claim.meta.update(claude_pid="4245", claude_start="101")
            self.assertTrue(pilotsig.held(claim))
            info.return_value = (42, 4245, "102")
            self.assertFalse(pilotsig.held(claim))
            del claim.meta["claude_start"]
            self.assertTrue(pilotsig.held(claim), "a legacy record should not start a duplicate")

    def test_invalid_claim_never_inspected_or_persisted(self):
        from sampo import pilotsig
        with mock.patch("os.kill") as check, mock.patch.object(pilotsig, "_locked") as write:
            for pid in (1, 0, -1, True):
                self.assertFalse(pilotsig._note_claude(None, "T-0001", pid))
                self.assertFalse(pilotsig.alive(pid))
            check.assert_not_called()
            write.assert_not_called()


class OtherUser(unittest.TestCase):
    def test_uid_checks_at_all_process_and_group_sinks(self):
        uid = os.geteuid()
        for owner in (uid + 1, uid, None):
            status = ("Uid:\t" + "\t".join([str(owner)] * 4) + "\n").encode()
            read = mock.mock_open(read_data=status) if owner is not None else mock.Mock(side_effect=PermissionError)
            with self.subTest(owner=owner), mock.patch("builtins.open", read), \
                    mock.patch.dict(killsafe._STARTED, {4243: 100}), mock.patch.object(killsafe, "_start_ticks", return_value=100), \
                    mock.patch("os.kill") as one, mock.patch("os.killpg") as group:
                for sink in (killsafe.kill, killsafe.killpg, killsafe.kill_other, killsafe.killpg_other):
                    self.assertIs(sink(4243, signal.SIGTERM), owner == uid)
                self.assertEqual(one.call_count, 2 if owner == uid else 0)
                self.assertEqual(group.call_count, one.call_count)

    def test_only_a_recorded_reaped_leader_allows_group_cleanup(self):
        with mock.patch("builtins.open", side_effect=FileNotFoundError), mock.patch("os.path.isdir", return_value=True), \
                mock.patch.dict(killsafe._STARTED, {4243: 100}), mock.patch("os.kill") as one, mock.patch("os.killpg") as group:
            self.assertFalse(killsafe.kill(4243, signal.SIGTERM))
            self.assertFalse(killsafe.killpg_other(4243, signal.SIGTERM))
            self.assertTrue(killsafe.killpg(4243, signal.SIGTERM))
            one.assert_not_called()
            group.assert_called_once_with(4243, signal.SIGTERM)


# T-15762: what a child tries under the delete guard. Every path it names is one the outer test made under its own temp folder
DELETE_TRIES = """
import os, shutil, sys, tempfile
import killguard
base = sys.argv[1]
killguard.install()
def attempt(fn, *a, **kw):
    try:
        fn(*a, **kw)
    except PermissionError:
        print("refused", end=" ")
    except FileNotFoundError:
        print("missing", end=" ")
    else:
        print("passed", end=" ")
attempt(shutil.rmtree, os.path.join(base, "outside"))
attempt(shutil.rmtree, os.path.join(base, "home", "docs"))
attempt(shutil.rmtree, os.path.join(base, "home", "docs"), ignore_errors=True)
attempt(os.remove, os.path.join(base, "home", "notes"))
attempt(os.unlink, os.path.join(base, "tmp", "before", "keep"))
attempt(os.rmdir, os.path.join(base, "home", "empty"))
attempt(shutil.rmtree, os.path.join(base, "tmp"))
attempt(os.remove, os.path.join(base, "home", "never-there"))
made = tempfile.mkdtemp()
open(os.path.join(made, "f"), "w").close()
os.chdir(made)
attempt(os.remove, "f")
attempt(shutil.rmtree, made)
new = os.path.join(base, "home", "new")
os.mkdir(new)
attempt(os.rmdir, new)
attempt(os.remove, os.path.join(base, "cache", "old"))
link = os.path.join(base, "home", "link")
os.symlink(os.path.join(base, "outside"), link)
attempt(shutil.rmtree, link + "/")  # a new link, but the slash leads to the old folder behind it
lib = os.path.join(base, "repo", "plugin", "lib")
open(os.path.join(lib, "x.tmp"), "w").close()
attempt(os.remove, os.path.join(lib, "x.tmp"))  # the run's own file in an older folder of the repository
attempt(os.remove, os.path.join(lib, "keep"))
attempt(shutil.rmtree, lib)
made = tempfile.mkdtemp()
os.symlink(os.path.join(base, "home", "docs"), os.path.join(made, "l"))
attempt(shutil.rmtree, os.path.join(made, "l", "..", "docs"))  # the kernel goes through the link first: the old folder
sys.stdout.flush()
kid = os.fork()  # a class that a warm worker forks: it installs again, and is the run from then on
if not kid:
    killguard.install()
    attempt(shutil.rmtree, os.path.join(base, "outside"))
    sys.stdout.flush()
    os._exit(0)
os.waitpid(kid, 0)
sys.stdout.flush()
kid = os.fork()  # run.py's fork server answers CLI calls this way: the code under test, not the test
if not kid:
    attempt(os.remove, os.path.join(base, "home", "forked"))
    sys.stdout.flush()
    os._exit(0)
os.waitpid(kid, 0)
"""


class TheRunnerRefusesDeletes(unittest.TestCase):
    """T-15762: where no fence holds the run (a person's terminal, CI), the runner deletes only what the run made, what is in
    its temp folder and what is in the caches."""

    def setUp(self):
        self.base = os.path.realpath(tempfile.mkdtemp(prefix="fm-t15762-del-"))
        self.addCleanup(shutil.rmtree, self.base, True)
        self.keeps = [os.path.join(self.base, *parts) for parts in
                      (("outside", "keep"), ("home", "docs", "keep"), ("home", "notes"), ("tmp", "before", "keep"),
                       ("repo", "plugin", "lib", "keep"))]
        tests = os.path.join(self.base, "repo", "plugin", "tests")  # the guard takes the repository from its own place
        os.makedirs(tests)
        shutil.copy(killguard.__file__, tests)
        for path in [*self.keeps, os.path.join(self.base, "cache", "old"), os.path.join(self.base, "home", "forked")]:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("marker\n")
        os.mkdir(os.path.join(self.base, "home", "empty"))
        self.env = {k: v for k, v in os.environ.items() if not k.endswith(("_TEST_FENCED", "_TEST_GUARD"))}
        self.env.update(HOME=os.path.join(self.base, "home"), XDG_CACHE_HOME=os.path.join(self.base, "cache"),
                        TMPDIR=os.path.join(self.base, "tmp"), XDG_RUNTIME_DIR=os.path.join(self.base, "run"),
                        PYTHONPATH=tests)

    def tries(self, **env):
        r = subprocess.run([sys.executable, "-c", DELETE_TRIES, self.base], env=dict(self.env, **env), capture_output=True,
                           text=True, timeout=60, cwd=self.base)  # not this folder: -c imports from where it starts
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        return r.stdout.split(), r.stderr

    def test_only_what_the_run_made_and_its_temp_and_cache_folders_go(self):
        told, err = self.tries()
        self.assertEqual(told, ["refused", "refused", "passed", "refused", "refused", "refused", "refused", "missing",
                                "passed", "passed", "passed", "passed", "refused", "passed", "refused", "refused", "refused", "refused",
                                "passed"], err[-800:])  # the last: in a fork
        for path in self.keeps:  # the ignore_errors try stayed silent and removed nothing either
            self.assertTrue(os.path.isfile(path), path)
        self.assertTrue(os.path.isdir(os.path.join(self.base, "home", "empty")))
        self.assertIn("killguard: delete refused", err)

    def test_a_run_the_fence_holds_is_left_as_it_is(self):
        for name in ("SAMPO_TEST_FENCED", "FOREMAN_TEST_FENCED"):  # core's import renames what a process inherited
            with self.subTest(name=name):
                self.setUp()
                told, err = self.tries(**{name: "1"})
                self.assertEqual(told[:2], ["passed", "passed"], err[-800:])  # the fence is what holds such a run
                self.assertNotIn("killguard:", err)


if __name__ == "__main__":
    unittest.main()
