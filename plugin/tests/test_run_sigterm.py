"""T-4399: a run ended from outside (SIGTERM or SIGINT: the shell's timeout) ends as its --deadline does: the classes it
was running are killed with their stacks and named, the classes not started are named, the summary prints, the exit
code says it was ended (143, 130), and a run that finishes is unchanged."""
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
# the class's working folder is the run's temp folder (cwd); kid.pid is written last, once its child runs
SLEEPER = ("import os, subprocess, time, unittest\n"
           "class S(unittest.TestCase):\n"
           "    def test_s(self):\n"
           "        kid = subprocess.Popen(['sleep', '60'])  # a child in the class's own session\n"
           "        open('kid.tmp', 'w').write(str(kid.pid))\n"
           "        os.replace('kid.tmp', 'kid.pid')  # T-4828: whole or absent, never an empty file\n"
           "        time.sleep(60)\n")
QUICK = "import unittest\nclass Q(unittest.TestCase):\n    def test_q(self):\n        pass\n"
# a class that shrugs off the run's stack signal (SIGUSR2, T-7361: faulthandler's stack dump is then not written), so
# the run waits its STACK_WAIT_S before SIGKILL: the window a second signal must end in at once
STUBBORN = "import signal\n" + SLEEPER.replace(
    "        kid = subprocess.Popen",
    "        signal.signal(signal.SIGUSR2, signal.SIG_IGN)\n        kid = subprocess.Popen")
RED = "import unittest\nclass R(unittest.TestCase):\n    def test_r(self):\n        self.fail('always')\n"
ONCE = ("import os, unittest\nclass O(unittest.TestCase):\n    def test_o(self):\n"
        "        seen = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'once')\n"
        "        if not os.path.exists(seen):\n            open(seen, 'w').close()\n            self.fail('the first time only')\n")
# a red class whose failure message quotes the deadline's kill line: a real failure, not a stop (T-4399)
QUOTES = ("import unittest\nclass R(unittest.TestCase):\n    def test_r(self):\n        self.fail(\"run.py: test_c_quotes.R "
          "still running at the run's deadline (5s in): killed (T-1809)\")\n")


def _folder(d, quick_only=False, stubborn=False):
    """a folder with run.py alone (as test_check_paths copies it) and the test modules: the sleeper, then the quick one"""
    shutil.copy(os.path.join(HERE, "run.py"), d)
    with open(os.path.join(d, "test_b_quick.py"), "w") as f:
        f.write(QUICK)
    if not quick_only:
        with open(os.path.join(d, "test_a_sleep.py"), "w") as f:
            f.write(STUBBORN if stubborn else SLEEPER)


def _run(d, *args):
    """run.py one class at a time, as a subprocess in d, with its own times file and cache"""
    env = dict(os.environ, FOREMAN_NO_TEST_CACHE="1", FM_TEST_TIMES=os.path.join(d, "times.json"),
               XDG_CACHE_HOME=os.path.join(d, "cache"), FOREMAN_FORK_CLI="0")
    return subprocess.Popen([sys.executable, os.path.join(d, "run.py"), "-j", "1", *args], cwd=d,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)


def _sleeping(d, timeout=120, *, runner=None):
    """waits until the sleeping class runs (kid.pid is its last line before the sleep); a run under load can be slow"""
    end = time.monotonic() + timeout
    while True:  # T-4828: a file seen between its creation and its write reads empty: wait for the number
        try:
            with open(os.path.join(d, "kid.pid")) as f:
                text = f.read().strip()
        except FileNotFoundError:
            text = ""
        if text.isdigit():
            return int(text)
        if runner is not None and (code := runner.poll()) is not None:
            # The runner refused before starting the sleeper. Preserve that reason instead of waiting two minutes.
            try:
                _, err = runner.communicate(timeout=1)
            except subprocess.TimeoutExpired:  # another child still has one of the pipes
                err = ""
            raise AssertionError(f"runner exited {code} before the sleeping class started: {(err or '').strip()[:600]}")
        if time.monotonic() > end:
            raise AssertionError("the sleeping class never started")
        time.sleep(0.1)


class PidFile(unittest.TestCase):
    def test_a_runner_that_already_refused_does_not_wait_for_a_child(self):
        cmd = [sys.executable, "-c", "import sys; print('scratch full', file=sys.stderr); raise SystemExit(75)"]
        with tempfile.TemporaryDirectory() as d, subprocess.Popen(cmd, stderr=subprocess.PIPE, text=True) as p:
            self.assertEqual(p.wait(timeout=10), 75)
            with self.assertRaisesRegex(AssertionError, "runner exited 75.*scratch full"):
                _sleeping(d, timeout=0, runner=p)

    def test_an_empty_pid_file_is_waited_on_not_read_as_a_number(self):
        # T-4828: under load the reader met kid.pid between its creation and its write, and int('') failed the class
        import tempfile
        import threading
        with tempfile.TemporaryDirectory() as d:
            pid = os.path.join(d, "kid.pid")
            open(pid, "w").close()

            def publish():
                with open(pid, "w") as out:
                    out.write("4242")

            later = threading.Timer(0.3, publish)
            later.start()
            try:
                self.assertEqual(_sleeping(d, timeout=10), 4242)
            finally:
                later.join()


class StopOnRed(unittest.TestCase):
    """T-14728: a close's proof needs one failing test, not all of them: with FM_RUN_STOP_ON_RED=1 the run ends at the first
    class that is red twice."""
    RUNS_TEST_RUNNER = True

    def run_on(self, **modules):
        with tempfile.TemporaryDirectory() as d:
            _folder(d, quick_only=True)
            for name, text in modules.items():
                with open(os.path.join(d, f"{name}.py"), "w") as f:
                    f.write(text)
            # This fixture tests interruption while two jobs overlap. A
            # one-slot host queues the red job behind the 60-second sleeper.
            # Use the fixture's own pair of slots, even on a single CPU.
            env = dict(os.environ, FM_RUN_STOP_ON_RED="1", XDG_CACHE_HOME=os.path.join(d, "cache"),
                       FOREMAN_NO_TEST_CACHE="1", XDG_RUNTIME_DIR=d, SAMPO_SLOTS="2")
            t0 = time.time()
            p = subprocess.run([sys.executable, os.path.join(d, "run.py"), "-j", "2"], cwd=d, env=env, capture_output=True,
                               text=True, timeout=120)
            return p.returncode, p.stderr, time.time() - t0

    def test_a_green_reversal_still_runs_every_job_after_the_named_check(self):
        with tempfile.TemporaryDirectory() as d:
            _folder(d, quick_only=True)
            order = os.path.join(d, "order")
            for name, methods in (("test_b_quick", ("a", "b")), ("test_z_guest", ("guest",))):
                with open(os.path.join(d, name + ".py"), "w") as f:
                    f.write("import unittest\nclass C(unittest.TestCase):\n")
                    for method in methods:
                        f.write(f"    def test_{method}(self):\n        with open({order!r}, 'a') as out:\n"
                                f"            out.write({method!r})\n")
            for flag, expected in (("0", "abguest"), ("1", "guestab")):
                env = dict(os.environ, FM_RUN_STOP_ON_RED=flag, FM_RUN_PROOF_FIRST="test_z_guest:test_guest",
                           FOREMAN_NO_TEST_CACHE="1", FM_TEST_TIMES=os.path.join(d, "times" + flag),
                           XDG_CACHE_HOME=os.path.join(d, "cache"), XDG_RUNTIME_DIR=d, SAMPO_SLOTS="1")
                p = subprocess.run([sys.executable, os.path.join(d, "run.py"), "-j", "1"], cwd=d,
                                   env=env, capture_output=True, text=True, timeout=120)
                self.assertEqual(p.returncode, 0, p.stderr)
                with open(order) as f:
                    self.assertEqual(f.read(), expected)
                os.unlink(order)

    def test_the_first_class_red_twice_ends_the_run_and_is_named(self):
        code, err, took = self.run_on(test_a_sleep=SLEEPER, test_c_red=RED)
        self.assertEqual(code, 143, err)
        self.assertLess(took, 40, "the sleeper needs 60 s")
        self.assertIn("  failed class: test_c_red.R\n", err)
        self.assertNotIn("failed class: test_a_sleep.S", err)
        self.assertIn("stops at its first failing class", err)
        self.assertIn("FAILED (1 classes: test_c_red.R)", err)

    def test_a_first_red_stands_when_another_class_ends_the_run(self):
        # O is red, then busy with its second run until after R, which waits for that run, has failed twice
        once = ONCE + "        open(seen + '2', 'w').close()\n        __import__('time').sleep(60)\n"
        waits = RED.replace("        self.fail(", (
            "        import os, time\n        second = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'once2')\n"
            "        end = time.time() + 40\n        while not os.path.exists(second) and time.time() < end:\n"
            "            time.sleep(.05)\n        self.fail("))
        code, err, _ = self.run_on(test_a_once=once, test_c_red=waits)
        self.assertEqual(code, 143, err)
        for name in ("test_a_once.O", "test_c_red.R"):
            self.assertIn(f"  failed class: {name}\n", err)

    def test_an_external_stop_during_confirmation_is_not_a_proof_failure(self):
        # The first result could be a flake. Interrupt the only confirmation
        # after it starts, with no other class red twice to end the run.
        with tempfile.TemporaryDirectory() as d:
            _folder(d, quick_only=True)
            with open(os.path.join(d, "test_a_once.py"), "w") as f:
                f.write(ONCE + "        open('kid.pid', 'w').write(str(os.getpid()))\n"
                        "        __import__('time').sleep(60)\n")
            env = dict(os.environ, FM_RUN_STOP_ON_RED="1", FOREMAN_NO_TEST_CACHE="1", SAMPO_SLOTS="1",
                       XDG_RUNTIME_DIR=d, XDG_CACHE_HOME=os.path.join(d, "cache"), FM_TEST_TIMES=os.path.join(d, "times"))
            with subprocess.Popen([sys.executable, "run.py", "-j", "1", "test_a_once"], cwd=d,
                                  env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as p:
                try:
                    _sleeping(d, timeout=40, runner=p)
                finally:
                    p.terminate()
                    _, err = p.communicate(timeout=30)
            self.assertEqual(p.returncode, 143, err)
            self.assertIn("run.py: unconfirmed failure: test_a_once.O (exit 1)", err)
            self.assertIn("INCOMPLETE (ended from outside)", err)
            self.assertNotIn("  failed class:", err)
            self.assertNotIn("stops at its first failing class", err)
            self.assertIn("  not run class: test_a_once.O", err)

    def test_a_class_red_once_stops_nothing(self):
        code, err, _ = self.run_on(test_c_once=ONCE)
        self.assertEqual(code, 0, err)
        self.assertNotIn("first failing class", err)


def _alive(pid):
    """True for a process that exists and is not a zombie (a killed child reaped later reads as gone)"""
    try:
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


class SigtermRun(unittest.TestCase):
    RUNS_TEST_RUNNER = True

    def ended(self, sig):
        """a run on a sleeping class and a quick one (one slot): sig is sent once the sleeper runs. Returns the exit
        code, stderr, the seconds it took, the sleeper's child pid and the times file's text (None when unwritten)."""
        with tempfile.TemporaryDirectory() as d:
            _folder(d)
            p = _run(d)
            kid = _sleeping(d, runner=p)
            t0 = time.time()
            p.send_signal(sig)
            _, err = p.communicate(timeout=120)
            took = time.time() - t0
            times = None
            if os.path.exists(os.path.join(d, "times.json")):
                with open(os.path.join(d, "times.json")) as f:
                    times = f.read()
            return p.returncode, err, took, kid, times

    def test_sigterm_names_the_running_class_and_its_unstarted_ones(self):  # names_the_running_class
        code, err, took, _, _ = self.ended(signal.SIGTERM)
        self.assertEqual(code, 143)
        self.assertLess(took, 20)  # killed within a few polls, not at its 480 s cap
        self.assertIn("still running when the run was ended from outside", err)  # the class that was running
        self.assertIn("test_a_sleep.S", err)
        self.assertIn("test_s", err)  # its stack
        self.assertIn("ended from outside (SIGTERM)", err)  # one line saying how it ended
        self.assertIn("not run class: test_b_quick.Q", err)  # never started
        self.assertIn("INCOMPLETE (ended from outside)", err)

    @unittest.skipUnless(sys.platform.startswith("linux"), "the /proc reads are Linux's")
    def test_sigterm_children_gone(self):  # children_gone
        code, err, took, kid, _ = self.ended(signal.SIGTERM)
        end = time.time() + 5
        while _alive(kid) and time.time() < end:
            time.sleep(0.1)
        self.assertFalse(_alive(kid), "the sleeper's child outlived the run")

    def test_sigterm_leaves_nothing_green(self):  # nothing_green
        code, err, _, _, times = self.ended(signal.SIGTERM)
        self.assertNotRegex(err, r"(?m)^OK$")  # the verdict is not green
        self.assertIn("INCOMPLETE (ended from outside)", err)  # the run says it did not finish, not that it had nothing to run
        self.assertTrue(times is None or "test_a_sleep.S" not in times)  # the unfinished class is not timed as done

    def test_sigint_exits_130_and_names_the_running_class(self):  # sigint
        code, err, took, _, _ = self.ended(signal.SIGINT)
        self.assertEqual(code, 130)
        self.assertLess(took, 20)
        self.assertIn("ended from outside (SIGINT)", err)
        self.assertIn("test_a_sleep.S", err)
        self.assertIn("not run class: test_b_quick.Q", err)

    def test_second_signal_ends_at_once(self):  # second_signal
        # the class ignores SIGUSR2, so the run waits its STACK_WAIT_S before SIGKILL: a second signal must end it at once
        with tempfile.TemporaryDirectory() as d:
            _folder(d, stubborn=True)
            p = _run(d)
            _sleeping(d, runner=p)
            p.send_signal(signal.SIGTERM)
            time.sleep(1)  # the first ends the run and starts the wait; the second must not sit through it
            t0 = time.time()
            p.send_signal(signal.SIGTERM)
            p.communicate(timeout=20)
            self.assertIn(p.returncode, (143, -signal.SIGTERM))
            self.assertLess(time.time() - t0, 3)

    def test_quoted_deadline_line_in_a_red_class_is_a_failure(self):  # quoted_deadline
        # a class whose failure text quotes the deadline's kill line is FAILED (exit 1), not stopped at its deadline (124)
        with tempfile.TemporaryDirectory() as d:
            _folder(d, quick_only=True)
            with open(os.path.join(d, "test_c_quotes.py"), "w") as f:
                f.write(QUOTES)
            p = _run(d, "test_c_quotes")
            _, err = p.communicate(timeout=120)
            self.assertEqual(p.returncode, 1, err)
            self.assertIn("FAILED", err)
            self.assertNotIn("stopped at its deadline", err)

    def test_normal_run_unchanged(self):  # normal_run_unchanged
        with tempfile.TemporaryDirectory() as d:
            _folder(d, quick_only=True)
            p = _run(d, "test_b_quick")
            _, err = p.communicate(timeout=120)
            self.assertEqual(p.returncode, 0)
            self.assertRegex(err, r"(?m)^OK$")
            self.assertNotIn("ended from outside", err)
