"""T-6095: killsafe signals only a pid this process started (or itself), never a pid a stub or a stale record names.

On 2026-11-22 a test's Mock(pid=N) reached os.killpg through pilotsig._verb and _run_headless. killsafe now also needs the
pid to be a child of this process (its /proc stat ppid is our pid) or a pid a real Popen of this process recorded when it was
constructed, the one way a leader that was already reaped still reaches its group. Every real signal here goes to a child
this test started; the pids that must be refused are only ever seen by a mock of os.kill and os.killpg."""
import contextlib
import os
import signal
import subprocess
import sys
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "lib")
for _p in (HERE, LIB):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sampo import killsafe, pilotsig  # noqa: E402

SLEEP = "import time; time.sleep(60)"
GRANDCHILD = "import time; time.sleep(30)"  # short-lived: tearDown kills it by its real pid if a test failed first
LEADER = ("import subprocess, sys; g = subprocess.Popen([sys.executable, '-c', %r], stdin=subprocess.DEVNULL, "
          "stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); print(g.pid, flush=True)" % GRANDCHILD)
HAS_PROC = os.path.isdir("/proc/self")


def _sleeper():
    """A child of this test in its own session and group."""
    return subprocess.Popen([sys.executable, "-c", SLEEP], start_new_session=True,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _alive(pid):
    """False once the pid is gone or a zombie (a grandchild whose parent died is reaped by init, or left a zombie)."""
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            return f.read().rsplit(b")", 1)[1].split()[0] != b"Z"
    except OSError:
        return False


@unittest.skipUnless(HAS_PROC, "reads /proc")
class EndsWhileRead(unittest.TestCase):
    """T-14722: a process can end after its /proc file is opened: the read then fails with ESRCH, not ENOENT. That process
    is gone, as if the open had failed. A full check went red on 2026-12-20 on a test that knew only the second."""

    def ended_while_read(self, call, **kw):
        child, real = _sleeper(), open
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)

        def ends(path, *a, **k):
            f = real(path, *a, **k)
            if str(path).startswith(f"/proc/{child.pid}/"):
                child.kill()
                child.wait()
            return f
        with mock.patch.dict(killsafe._STARTED, {child.pid: 5}), mock.patch("builtins.open", ends):
            return call(child.pid, **kw)

    def test_its_start_time_is_the_missing_one(self):
        self.assertIsNone(self.ended_while_read(killsafe._start_ticks, missing=None))

    def test_a_group_this_process_started_is_still_its_own_after_the_leader_ends(self):
        self.assertIs(self.ended_while_read(killsafe._same_user, reaped_group=True), True)
        self.assertIs(self.ended_while_read(killsafe._same_user), False)


class OursAndKillpgOther(unittest.TestCase):  # T-6225: the direct tests ours, killpg_other and kill_tree's refusal lacked
    def test_ours_is_true_for_a_child_this_process_started_and_false_for_everything_else(self):
        child = _sleeper()
        try:
            self.assertIs(killsafe.ours(child.pid), True)
        finally:
            child.kill()
            child.wait()
        for pid in (os.getppid(), 4242, mock.Mock(pid=4242), "4242", True, None, 0, 1):
            with self.subTest(pid=pid):
                self.assertIs(killsafe.ours(pid), False)

    @mock.patch.object(killsafe, "_same_user", return_value=True)
    def test_killpg_other_signals_a_plain_int_and_nothing_else(self, same_user):
        with mock.patch("os.killpg") as g:
            self.assertIs(killsafe.killpg_other(4243, signal.SIGTERM), True)
            g.assert_called_once_with(4243, signal.SIGTERM)
            for pid in (mock.Mock(pid=4242), "4243", True, 0, 1, -1, None):
                with self.subTest(pid=pid):
                    self.assertIs(killsafe.killpg_other(pid, signal.SIGKILL), False)
            self.assertEqual(g.call_count, 1, "only the plain int reached os.killpg")
        # review: a checked record can still name this process or its own group; neither is another process's to signal
        with mock.patch("os.killpg") as g, mock.patch("os.kill") as k:
            self.assertIs(killsafe.killpg_other(os.getpid(), signal.SIGKILL), False)
            self.assertIs(killsafe.killpg_other(os.getpgrp(), signal.SIGKILL), False)
            self.assertIs(killsafe.kill_other(os.getpid(), signal.SIGKILL), False)
            g.assert_not_called()
            k.assert_not_called()

    def test_killpg_self_signals_only_our_own_group(self):
        """T-1821: fm pause --now stops its own session last, and that session's group is ours: the one named exemption.
        Every other pid, our own pid included, stays refused (killpg_other keeps refusing our own group)."""
        with mock.patch("os.killpg") as g, mock.patch("os.kill") as k:
            self.assertIs(killsafe.killpg_self(os.getpgrp(), signal.SIGTERM), True)
            g.assert_called_once_with(os.getpgrp(), signal.SIGTERM)
            for pid in (4243, mock.Mock(pid=4242), "4243", True, 0, 1, -1, None):
                with self.subTest(pid=pid):
                    self.assertIs(killsafe.killpg_self(pid, signal.SIGKILL), False)
            self.assertEqual(g.call_count, 1, "only our own group reached os.killpg")
            k.assert_not_called()
        with mock.patch("os.killpg") as g:
            self.assertIs(killsafe.killpg_other(os.getpgrp(), signal.SIGKILL), False)
            g.assert_not_called()

    @unittest.skipUnless(HAS_PROC, "kill_tree finds a tree by walking /proc")
    def test_kill_tree_refuses_a_pid_this_process_did_not_start(self):
        """T-6184: a tree is walked from a pid this process started. The grandchild of a leader we started is not ours."""
        from sampo import core
        leader = subprocess.Popen([sys.executable, "-c", LEADER], start_new_session=True, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        grandchild = None
        try:
            grandchild = int(leader.stdout.readline())
            leader.wait(timeout=30)
            self.assertIs(killsafe.ours(grandchild), False)
            self.assertEqual(core.kill_tree(grandchild), 0)
            self.assertTrue(_alive(grandchild), "kill_tree signalled a pid this process did not start")
        finally:
            leader.stdout.close()
            if grandchild is not None and _alive(grandchild):
                os.kill(grandchild, signal.SIGKILL)


class KillsafeChildOnly(unittest.TestCase):
    def setUp(self):
        self._grandchild = None  # the real pid of a grandchild a test started, killed in tearDown if it is still alive

    def tearDown(self):
        if self._grandchild is not None and _alive(self._grandchild):
            os.kill(self._grandchild, signal.SIGKILL)

    def test_an_int_pid_that_is_not_our_child_is_refused_and_nothing_is_sent(self):
        # 4242 is a stub's pid here; getppid() is a live process that is not our child. Both are only ever mocked.
        for pid in (4242, 4243, os.getppid()):
            with self.subTest(pid=pid), mock.patch("os.killpg") as g, mock.patch("os.kill") as k:
                self.assertIs(killsafe.killpg(pid, signal.SIGKILL), False)
                self.assertIs(killsafe.kill(pid, signal.SIGKILL), False)
                g.assert_not_called()
                k.assert_not_called()

    def test_a_mock_pid_is_refused_and_never_reaches_killpg(self):
        stub = mock.Mock(pid=4242)
        with mock.patch("os.killpg") as g, mock.patch("os.kill") as k:
            self.assertIs(killsafe.killpg(stub, signal.SIGKILL), False)
            self.assertIs(killsafe.kill(stub.pid, signal.SIGKILL), False)  # the int of the stub is still not our child
            g.assert_not_called()
            k.assert_not_called()

    def test_our_own_pid_is_refused_except_a_stop_of_ourselves(self):
        # T-6095 (pilot, adversary): a stub with pid=os.getpid() must not SIGKILL this process or its group; the one self
        # signal kept is the Ctrl-Z stop (smithterm.suspend), which ends nothing
        me = os.getpid()
        with mock.patch("os.kill") as k, mock.patch("os.killpg") as g:
            self.assertIs(killsafe.kill(me, signal.SIGKILL), False)
            self.assertIs(killsafe.killpg(me, signal.SIGKILL), False)
            self.assertIs(killsafe.killpg(me, signal.SIGSTOP), False)
            self.assertIs(killsafe.kill(me, signal.SIGSTOP), True)
        k.assert_called_once_with(me, signal.SIGSTOP)
        g.assert_not_called()

    def test_a_stubbed_popen_through_the_verb_signals_nothing(self):
        """The 2026-11-22 shape: pilotsig._verb with subprocess.Popen stubbed to a Mock(pid=N) and its group kill unpatched."""
        stub = mock.Mock(pid=4242)
        stub.wait.return_value = 0
        with mock.patch.object(pilotsig, "verb_path", return_value=os.path.abspath(__file__)), \
                mock.patch.object(pilotsig, "_cwd", return_value=HERE), \
                mock.patch("subprocess.Popen", return_value=stub), \
                mock.patch("os.killpg") as g, mock.patch("os.kill") as k:
            pilotsig._verb(None, "T-1")
        g.assert_not_called()
        k.assert_not_called()

    def test_a_mock_is_never_registered_as_started(self):
        for stub in (mock.Mock(pid=4242), mock.MagicMock(spec=subprocess.Popen, pid=4242)):
            with self.subTest(stub=type(stub).__name__), mock.patch("os.killpg") as g:
                killsafe.started(stub)
                self.assertIs(killsafe.killpg(4242, signal.SIGKILL), False)
                g.assert_not_called()

    def test_a_real_child_and_its_group_are_signalled(self):
        child = _sleeper()
        try:
            self.assertIs(killsafe.killpg(child.pid, signal.SIGKILL), True)
            self.assertEqual(child.wait(timeout=30), -signal.SIGKILL)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()

    def test_a_posix_spawned_group_is_signalled_where_there_is_no_proc(self):  # T-8023: shot's browser, on macOS
        pid = os.posix_spawn(sys.executable, [sys.executable, "-c", SLEEP], os.environ, setpgroup=0)
        try:
            killsafe.started_pid(pid)
            with mock.patch.object(killsafe.sys, "platform", "darwin"), \
                    mock.patch.object(killsafe.os.path, "isdir", return_value=False):
                self.assertIs(killsafe.killpg(pid, signal.SIGKILL), True)
            self.assertEqual(os.waitpid(pid, 0)[1], signal.SIGKILL)
        finally:
            with contextlib.suppress(ChildProcessError, ProcessLookupError):
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)

    def test_a_real_child_is_signalled_by_kill(self):
        child = _sleeper()
        try:
            self.assertIs(killsafe.kill(child.pid, signal.SIGKILL), True)
            self.assertEqual(child.wait(timeout=30), -signal.SIGKILL)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()

    @unittest.skipUnless(HAS_PROC, "the child check reads /proc; elsewhere the Popen record is the only test")
    def test_a_popen_leader_reaped_early_still_reaches_its_grandchild_with_no_started_call(self):
        """The verb's shape without any started() call: a real Popen leader spawns a sleep grandchild in its group and exits,
        the leader is waited (reaped, so no /proc entry and no ppid), and killpg(leader pid) must still reach the grandchild.
        Only the Popen wrap recorded the leader."""
        child = subprocess.Popen([sys.executable, "-c", LEADER], start_new_session=True, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        try:
            self._grandchild = int(child.stdout.readline())
            child.wait(timeout=30)
            self.assertFalse(os.path.exists(f"/proc/{child.pid}"), "the leader must be reaped for this test to mean anything")
            self.assertIs(killsafe.killpg(child.pid, signal.SIGKILL), True)
            end = time.monotonic() + 30
            while _alive(self._grandchild) and time.monotonic() < end:
                time.sleep(0.05)
            self.assertFalse(_alive(self._grandchild), "the grandchild in the leader's group survived the group kill")
        finally:
            child.stdout.close()

    def test_the_registry_is_bounded_and_drops_the_oldest_pid(self):
        base = 2 ** 30  # plain ints no process holds; only the registry is touched, under mock.patch.dict's restore
        with mock.patch.dict(killsafe._STARTED, clear=True):
            for i in range(killsafe.REGISTRY_MAX + 10):
                killsafe._remember(base + i)
            self.assertEqual(len(killsafe._STARTED), killsafe.REGISTRY_MAX)
            self.assertNotIn(base, killsafe._STARTED)
            self.assertNotIn(base + 9, killsafe._STARTED)
            self.assertIn(base + 10, killsafe._STARTED)
            self.assertIn(base + killsafe.REGISTRY_MAX + 9, killsafe._STARTED)

    def test_a_reaped_pid_that_was_not_started_is_refused(self):
        pid = os.posix_spawn(sys.executable, [sys.executable, "-c", SLEEP], os.environ)  # not a Popen: nothing records it
        os.kill(pid, signal.SIGKILL)
        os.waitpid(pid, 0)
        with mock.patch("os.killpg") as g:
            self.assertIs(killsafe.killpg(pid, signal.SIGKILL), False)
        g.assert_not_called()

    @mock.patch.object(killsafe, "_same_user", return_value=True)
    def test_kill_other_keeps_the_plain_int_rule_for_a_recorded_pid(self, same_user):
        """The records' pids (a pidfile, an env marker) are another process's: only a Mock, 0, 1 and negatives are refused."""
        with mock.patch("os.kill") as k:
            for pid in (mock.Mock(pid=4242), 0, 1, -1, "4243", None):
                self.assertIs(killsafe.kill_other(pid, signal.SIGKILL), False)
            k.assert_not_called()
            self.assertIs(killsafe.kill_other(4243, signal.SIGTERM), True)
        k.assert_called_once_with(4243, signal.SIGTERM)

    def test_a_missing_started_pid_raises_for_the_caller(self):
        """A registered pid whose process is gone reaches os.killpg, so ESRCH is the caller's, as before."""
        child = _sleeper()
        killsafe.started(child)
        child.kill()
        child.wait(timeout=30)
        with self.assertRaises(OSError):
            killsafe.killpg(child.pid, signal.SIGKILL)

    def test_kill_group_falls_back_to_the_leader_when_the_group_is_not_ours(self):
        """core.kill_group's docstring: the leader alone when its group isn't ours to signal (a refused killpg)."""
        from sampo import core
        stub = mock.Mock(pid=4242)
        with mock.patch("os.killpg") as g:
            core.kill_group(stub)
        g.assert_not_called()
        stub.kill.assert_called_once_with()


def _orphan_sleeper():
    """A sleeper whose parent shell has exited: it is no child of this process, and a pid this test can signal (its own)."""
    out = subprocess.run(["sh", "-c", '"$0" -c "$1" </dev/null >/dev/null 2>&1 & echo $!', sys.executable, SLEEP],
                         capture_output=True, text=True, timeout=30)
    return int(out.stdout.strip())


class OtherWithoutProc(unittest.TestCase):  # T-14605: macOS has no /proc, so kill_other reads the owner with ps
    def _send(self, *, rc=0, out="", raises=None):
        ps = mock.Mock(returncode=rc, stdout=out) if raises is None else None
        with mock.patch.object(killsafe.sys, "platform", "darwin"), \
                mock.patch.object(killsafe.os.path, "isdir", return_value=False), \
                mock.patch.object(killsafe.subprocess, "run", return_value=ps, side_effect=raises), \
                mock.patch("os.kill") as k, mock.patch("os.killpg") as g:
            res = (killsafe.kill_other(4243, signal.SIGTERM), killsafe.killpg_other(4243, signal.SIGTERM))
        return res, k, g

    def test_own_uid_signals_through_kill_other_and_killpg_other(self):
        uid = str(os.geteuid())
        res, k, g = self._send(out=f"{uid} {uid}\n")
        self.assertEqual(res, (True, True))
        k.assert_called_once_with(4243, signal.SIGTERM)
        g.assert_called_once_with(4243, signal.SIGTERM)

    def test_a_foreign_uid_a_ps_failure_and_empty_output_send_nothing(self):
        other = str(os.geteuid() + 1)
        cases = [{"out": f"{other} {other}\n"}, {"rc": 1, "out": ""}, {"out": ""}, {"out": f"{os.geteuid()}\n"},
                 {"raises": subprocess.TimeoutExpired(["ps"], 2)}, {"raises": FileNotFoundError("ps")}]
        for case in cases:
            with self.subTest(case=case):
                res, k, g = self._send(**case)
                self.assertEqual(res, (False, False))
                k.assert_not_called()
                g.assert_not_called()


class RegisteredPidNeedsItsStartTime(unittest.TestCase):  # T-11849: the registry kept a reaped pid's number, so a later
    # process that took it was signalled as ours (kill_tree and group kills read `pid in _STARTED` alone)
    def setUp(self):
        self.pid = _orphan_sleeper()
        self.addCleanup(lambda: os.kill(self.pid, signal.SIGKILL) if _alive(self.pid) else None)

    def test_a_pid_whose_start_time_moved_on_is_not_ours_and_nothing_is_sent(self):
        ticks = killsafe._start_ticks(self.pid)
        self.assertTrue(ticks, "the orphan must be running for this test to mean anything")
        self.assertNotEqual(os.getppid(), self.pid)
        with mock.patch.dict(killsafe._STARTED, {self.pid: ticks + 1}):  # the number was registered for an earlier process
            self.assertIs(killsafe.ours(self.pid), False)
            self.assertIs(killsafe.kill(self.pid, signal.SIGKILL), False)
            self.assertIs(killsafe.killpg(self.pid, signal.SIGKILL), False)
        self.assertTrue(_alive(self.pid))

    def test_a_pid_registered_with_its_own_start_time_is_still_ours(self):
        with mock.patch.dict(killsafe._STARTED, {self.pid: killsafe._start_ticks(self.pid)}):
            self.assertIs(killsafe.ours(self.pid), True)

    def test_a_crashed_model_calls_row_goes_at_once_when_its_pid_was_reused(self):  # T-12148: it held the GPU for an hour
        import json
        import tempfile
        import time
        from sampo import models
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {models.CALLS_ENV: os.path.join(d, "calls.jsonl")}):
            mine = models._me()
            self.assertEqual(mine, {"pid": os.getpid(), "start": killsafe._start_ticks(os.getpid())})
            now = time.time()
            rows = {"mine": dict(mine, model="a", since=now), "reused": dict(mine, model="b", since=now, start=mine["start"] + 1),
                    "old": {"pid": os.getpid(), "model": "c", "since": now}}  # a row an older version wrote has no start
            with open(models._gpu_file(), "w") as f:
                json.dump({"calls": rows, "wait": dict(rows)}, f)
            got = models._ledger(lambda st: ((sorted(st["calls"]), sorted(st["wait"])), False))
        self.assertEqual(got, (["mine", "old"], ["mine", "old"]))

    def test_a_wait_on_a_pid_ends_when_the_pid_is_reused(self):  # T-12148
        from sampo import jobsreg
        ticks = killsafe._start_ticks(self.pid)
        self.assertIs(jobsreg._alive(self.pid, ticks), True)
        self.assertIs(jobsreg._alive(self.pid, ticks + 1), False)
        self.assertIs(jobsreg._alive(self.pid), True)

    def test_a_session_whose_runners_pid_was_reused_is_not_running(self):  # T-12148: its command line may hold the id too
        from sampo import session
        with open(f"/proc/{self.pid}/cmdline", encoding="utf-8") as f:
            sid = f.read().split("\0")[0]
        ticks = killsafe._start_ticks(self.pid)
        self.assertIs(session._alive(self.pid, sid, ticks), True)
        self.assertIs(session._alive(self.pid, sid), True, "a record from before the start was kept")
        self.assertIs(session._alive(self.pid, sid, ticks + 1), False)
        self.assertIs(session._alive(None, sid, ticks), False)

    def test_a_session_on_a_host_without_proc_is_running_and_a_reused_pid_is_told_by_ps(self):  # T-12148 review: two clocks
        from sampo import session
        real = open

        def no_proc(path, *a, **k):
            if str(path).startswith("/proc/"):
                raise FileNotFoundError(path)
            return real(path, *a, **k)
        said = mock.Mock(stdout="python -m sampo.session SID\n")
        with mock.patch("builtins.open", no_proc), mock.patch.object(session.c, "ps_start", return_value=1_700_000_000) as ps, \
                mock.patch.object(session.subprocess, "run", return_value=said):
            started = session.c.proc_ticks(self.pid)  # what _turn records
            self.assertEqual(started, 1_700_000_000)
            self.assertIs(session._alive(self.pid, "SID", started), True)
            self.assertIs(session._alive(self.pid, "SID", started - 60), False, "another process took the pid")
            ps.return_value = None  # ps can't say: the command line decides
            self.assertIs(session._alive(self.pid, "SID", started), True)
            self.assertIs(session._alive(self.pid, "OTHER", started), False)

    def test_alive_is_true_for_the_live_pid_and_false_for_a_reused_or_dead_one(self):  # T-12148
        self.assertIs(killsafe.alive(self.pid), True)
        self.assertIs(killsafe.alive(self.pid, killsafe._start_ticks(self.pid)), True)
        self.assertIs(killsafe.alive(self.pid, killsafe._start_ticks(self.pid) + 1), False, "a reused pid")
        self.assertIs(killsafe.alive(0), False)
        self.assertIs(killsafe.alive(1), True, "in a container pid 1 can be the run that wrote the record")
        self.assertIs(killsafe.alive(True), False)
