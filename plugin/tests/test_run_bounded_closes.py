"""T-4636: smith.run_bounded closes the pipes it opened. It started its command with stdout (and stdin, when given text)
as pipes and returned without closing them on any path: each call left a file open until the collector ran, a
ResourceWarning under -W error or -X dev and descriptors held longer than the call. The pipes are now closed on the
normal end, on a timeout, when a callback raises (the reader swallows it: `core._safe`) and when stdin text was given,
after the reader thread ended (a descriptor a thread still reads is never closed under it); a close that fails
(a broken pipe on flush) never reaches the caller. Return values, the kill and reap order and the callbacks are as
before (the keep-check modules and test_code's run_bounded cases guard them).
reruns: the whole module, nothing else: each case is its own run_bounded call over a throwaway directory."""
import gc
import os
import shlex
import sys
import tempfile
import threading
import time
import unittest
import warnings
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "lib")):
    if p not in sys.path:
        sys.path.insert(0, p)

from helpers import ForemanTestCase  # noqa: E402

from sampo import smith  # noqa: E402

HAS_PROC = os.path.isdir("/proc/self/fd")
# a child that outlives the call in a session of its own: os.setsid in python3, since macOS has no setsid command
OUTLIVING = f"({shlex.quote(sys.executable)} -c 'import os, time; os.setsid(); time.sleep(2)' &)"


def open_fds():
    return len(os.listdir("/proc/self/fd"))


class Closes(ForemanTestCase):
    """Each case runs run_bounded with warnings recorded (the `-W error` of the task, kept as records so a warning
    raised in a finaliser is not lost as an unraisable) and the collector forced."""

    def call(self, cmd, timeout=30, **kw):
        with tempfile.TemporaryDirectory() as d, warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always")
            result = smith.run_bounded(cmd, d, timeout, **kw)
            gc.collect()
        leaked = [str(w.message) for w in seen if issubclass(w.category, ResourceWarning)]
        return result, leaked

    def test_stop_during_spawn_reaps_the_cli_and_closes_its_pipe(self):
        import signal
        child = []

        def stop(proc):
            child.append(proc)
            smith._ended(signal.SIGTERM, None)

        try:
            with self.assertRaises(SystemExit) as ended:
                self.call("exec sleep 10", on_spawn=stop)
            self.assertEqual(ended.exception.code, 128 + signal.SIGTERM)
            proc, = child
            self.assertIsNotNone(proc.returncode, "the interrupted worker was never reaped")
            self.assertTrue(proc.stdout.closed)
            self.assertFalse(os.path.exists(smith._registry(proc.pid)))
        finally:
            for proc in child:
                if proc.poll() is None:
                    smith.killsafe.killpg(proc.pid, signal.SIGKILL)
                    proc.wait(timeout=3)
                proc.stdout.close()
                smith._unregister(proc.pid)

    def test_stuck_reap_cannot_wait_forever_or_discard_the_recovery_record(self):
        import subprocess
        proc = mock.Mock(stdout=None, stdin=None)
        waits = []

        def stalled(timeout=None):
            self.assertIsNotNone(timeout, "unbounded wait during cancellation")
            waits.append(timeout)
            raise subprocess.TimeoutExpired("fake", timeout)

        proc.wait.side_effect = stalled
        with (mock.patch.object(smith.subprocess, "Popen", return_value=proc),
              mock.patch.object(smith, "_register") as register, mock.patch.object(smith, "_unregister") as clear,
              mock.patch.object(smith, "_subreaper", return_value=True) as subreaper,
              mock.patch.object(smith.killsafe, "killpg", return_value=False),
              mock.patch.object(smith.core, "pump"), self.assertRaisesRegex(smith.Blocked, "reap")):
            self.call("fake", timeout=1, reap=True)
        register.assert_called_once_with(proc.pid)
        clear.assert_not_called()
        self.assertEqual(subreaper.call_args_list, [mock.call(True), mock.call(False)])
        self.assertEqual(len(waits), 2)
        self.assertLessEqual(waits[1], 5)

    def test_interrupted_wait_keeps_the_stop_status_if_reaping_also_times_out(self):
        import signal
        import subprocess
        proc = mock.Mock(stdout=None, stdin=None)
        status = 128 + signal.SIGTERM
        proc.wait.side_effect = [SystemExit(status), subprocess.TimeoutExpired("fake", 3)]
        with (mock.patch.object(smith.subprocess, "Popen", return_value=proc),
              mock.patch.object(smith, "_register"), mock.patch.object(smith, "_unregister") as clear,
              mock.patch.object(smith.killsafe, "killpg", side_effect=PermissionError),
              mock.patch.object(smith.core, "pump"), self.assertRaises(SystemExit) as ended):
            self.call("fake")
        self.assertEqual(ended.exception.code, status)
        self.assertEqual(proc.wait.call_count, 2)
        clear.assert_not_called()

    def test_the_normal_end_leaves_no_resource_warning(self):
        (code, out), leaked = self.call("echo hello")
        self.assertEqual((code, out), (0, "hello"))
        self.assertEqual(leaked, [])

    def test_a_timeout_leaves_no_resource_warning(self):
        (code, out), leaked = self.call("echo before; sleep 30", timeout=1)
        self.assertIsNone(code)
        self.assertEqual(out, "before")
        self.assertEqual(leaked, [])

    def test_a_callback_that_raises_leaves_no_resource_warning(self):
        seen = []

        def boom(line):
            seen.append(line)
            raise RuntimeError("the callback fails")
        (code, out), leaked = self.call("echo one; echo two", on_line=boom)
        self.assertEqual((code, out), (0, "one\ntwo"))
        self.assertEqual(seen, ["one", "two"])
        self.assertEqual(leaked, [])

    def test_stdin_text_leaves_no_resource_warning(self):
        (code, out), leaked = self.call("cat", stdin="from the caller")
        self.assertEqual((code, out), (0, "from the caller"))
        self.assertEqual(leaked, [])

    def test_a_command_that_never_reads_its_stdin_leaves_no_resource_warning(self):
        (code, out), leaked = self.call("exit 3", stdin="x" * 1000)
        self.assertEqual(code, 3)
        self.assertEqual(leaked, [])

    @unittest.skipUnless(HAS_PROC, "/proc/self/fd is not here: no descriptor count")
    def test_the_descriptor_count_is_flat_over_50_calls(self):
        self.call("echo warm")  # imports and lazy state first
        for kw in ({}, {"stdin": "text"}, {"on_line": lambda line: True}):
            before = open_fds()
            for _ in range(50):
                self.call("echo x", **kw)
            self.assertEqual(open_fds(), before, f"descriptors grew over 50 calls with {sorted(kw)}")
        before = open_fds()
        for _ in range(50):
            self.call("sleep 30", timeout=0.05)
        self.assertEqual(open_fds(), before, "descriptors grew over 50 timeouts")

    def test_a_leftover_grandchild_holding_the_write_end_neither_blocks_nor_raises(self):
        # the reader's join is bounded (5 s); here it gives up at once, as when a setsid child outlives the call: the
        # reader still reads, so the descriptor stays open under it until it ends, then it is closed
        real = threading.Thread.join
        with mock.patch.object(threading.Thread, "join", lambda self, timeout=None: real(self, 0.2)):
            started = time.monotonic()
            (code, out), leaked = self.call(f"echo parent; {OUTLIVING} ; true")
            took = time.monotonic() - started
        self.assertEqual((code, out), (0, "parent"))
        self.assertLess(took, 1.5, "the close waited for the grandchild")
        self.assertEqual(leaked, [])
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and any(t.name != "MainThread" and t.is_alive() and t.daemon
                                                   for t in threading.enumerate()):
            time.sleep(0.1)
        gc.collect()

    def test_a_close_that_fails_never_reaches_the_caller(self):
        real = smith._close_quietly

        class Broken:
            def close(self):
                raise BrokenPipeError("flush failed")
        self.assertIsNone(real(Broken()))
        self.assertIsNone(real(None))


class NotRunIsNotRed(unittest.TestCase):  # T-16033: a class the run's deadline cut is 'not run' in the record, never 'failed'
    """The three ways a deadline cuts a class (killed while running, not started, never started at the admission) are
    stopped, not failed: no failure entry, no 'red at' line naming it; the record counts it as not run."""

    def test_a_class_the_deadline_cut_is_not_run_and_not_failed(self):
        import run  # the runner's own module is on the path (plugin/tests)
        red = ("test_x.Red", 1, "FAIL: test_bad (test_x.Red.test_bad)\n" + "-" * 70 + "\nAssertionError: 1 != 2\n", 1, 0.1)
        killed = ("test_x.Slow", -9, "run.py: test_x.Slow still running at the run's deadline (3s in): killed (T-1809)\n", 0, 3.0)
        not_started = ("test_x.Late", 1, run.NOT_STARTED, 0, 0.0)
        results = [red, killed, not_started]
        real, stopped = run.split_failures(results)
        self.assertEqual([r[0] for r in stopped], ["test_x.Slow", "test_x.Late"])
        self.assertEqual([r[0] for r in real], ["test_x.Red"])
        self.assertEqual([e["class"] for e in run.fail_entries(real, lambda j: j, [])], ["test_x.Red"])
        rec = dict(ok=False, t=1, classes=3, classes_not_run=2, n_not_run=2, not_run=["test_x.Slow", "test_x.Late"],
                   failed=run.fail_entries(real, lambda j: j, []))
        lines = run.record_lines(rec)
        self.assertIn("stopped at its deadline, 2 classes not run", lines[-1])
        named = [line for line in lines if "test_x.Slow" in line or "test_x.Late" in line]
        self.assertEqual(named, [], "a cut class is not named as a failure: " + repr(lines))


if __name__ == "__main__":
    unittest.main()
