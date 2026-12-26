"""The claude -p helpers' reaper (T-1044): every child runs in its own process group, so a timeout kills its
grandchildren too; each is registered in state/children/<pid>, and SessionStart sweeps the ones a dead run left
behind — only when the pid is still the same process (its start time) running a helper (its command line)."""
import contextlib
import json
import os
import signal
import subprocess
import sys
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

# a helper that starts a grandchild, says where it is, and waits on it (the grandchild off the pipes, so a runner that
# kills only the leader still returns, and the test fails instead of hanging for the sleep). Its mode ($STUB_MODE, else
# its first argument): fast answers at once; orphan leaves without waiting; escape's grandchild leaves the group
# (setsid) holding the pipes.
STUB = r'''#!/bin/sh
mode=${STUB_MODE:-}
# T-5706 round 6: the launcher puts flags (--disable-slash-commands) before the stub's own first argument
for a in "$@"; do case "$a" in -*) ;; *) mode=${STUB_MODE:-$a}; break;; esac; done
if [ "$mode" = fast ]; then cat >/dev/null; echo '{"result": "ok", "total_cost_usd": 0.01}'; exit 0; fi
if [ "$mode" = escape ]; then setsid sleep 20 & echo $! >> "$STUB_PIDFILE"; wait; exit; fi
sleep 300 </dev/null >/dev/null 2>&1 &
echo $! >> "$STUB_PIDFILE"
[ "$mode" = orphan ] || wait
'''


def gone(pid, wait=5):
    """The pid has exited (a zombie waiting on init counts) within `wait` seconds."""
    end = time.time() + wait
    while time.time() < end:
        if not os.path.isdir("/proc"):  # macOS: init reaps an orphan at once, so a signal tells
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return True
            except OSError:
                pass
            time.sleep(0.05)
            continue
        try:
            with open(f"/proc/{pid}/stat") as f:
                if f.read().rsplit(")", 1)[1].split()[0] == "Z":
                    return True
        except OSError:
            return True
        time.sleep(0.05)
    return False


class _Stubbed(ForemanTestCase):
    def setUp(self):
        super().setUp()
        from sampo import core as c
        from sampo import ideas
        self.c, self.fmideas = c, ideas
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        self.stub = os.path.join(bindir, "claude")
        with open(self.stub, "w") as f:
            f.write(STUB)
        os.chmod(self.stub, 0o755)
        self.pidfile = os.path.join(self.tmp, "grandchild.pid")
        env = mock.patch.dict(os.environ, {"PATH": bindir + os.pathsep + os.environ["PATH"],
                                           "STUB_PIDFILE": self.pidfile})
        env.start()
        self.addCleanup(env.stop)
        self.fm("init")
        self.reg = os.path.join(c.state_dir(), "children")

    def tearDown(self):
        for pid in self.pids():  # a failed test's grandchildren (a pid reused since is no sleep of ours)
            try:
                if os.path.isdir("/proc"):
                    with open(f"/proc/{pid}/cmdline", "rb") as f:
                        name = f.read().split(b"\0")[0].decode(errors="replace")
                else:  # T-1284: macOS has no /proc
                    name = (subprocess.run(["ps", "-o", "command=", "-p", str(pid)], capture_output=True, text=True,
                                           timeout=5).stdout.split() or [""])[0]
                if os.path.basename(name) == "sleep":
                    os.kill(pid, signal.SIGKILL)
            except (OSError, subprocess.SubprocessError):
                pass
        super().tearDown()

    def pids(self):
        try:
            with open(self.pidfile) as f:
                return [int(x) for x in f.read().split()]
        except (OSError, ValueError):
            return []

    def grandchildren(self, n=1):
        """The stub's grandchildren, once n have started."""
        end = time.time() + 30  # a slow runner's shell starts; a pass returns as soon as they're up
        while time.time() < end:
            if len(self.pids()) >= n:
                return self.pids()
            time.sleep(0.05)
        self.fail(f"the stub never started {n} grandchildren")

    def grandchild_reaped(self, n=1):
        """Every grandchild exited; one that didn't is killed here, so a failing test leaves no sleep behind."""
        alive = [pid for pid in self.grandchildren(n) if not gone(pid)]
        for pid in alive:
            os.kill(pid, signal.SIGKILL)
        return not alive

    def entries(self):
        return sorted(os.listdir(self.reg)) if os.path.isdir(self.reg) else []


class Timeout(_Stubbed):
    def test_run_child_kills_the_whole_group(self):
        with self.assertRaises(ValueError) as e:
            self.fmideas.run_child("ideas", "sys", "a prompt", "haiku", 1)
        self.assertIn("timed out", str(e.exception))
        self.assertTrue(self.grandchild_reaped(), "the grandchild outlived the timeout")
        self.assertEqual(self.entries(), [], "the reaped child left its registry entry")

    def test_run_children_kills_every_group(self):
        out = self.fmideas.run_children([([self.stub, "-p"], "a prompt", "lens")], 1, "ideas")
        self.assertEqual(out, [(None, "timed out after 1s")])
        self.assertTrue(self.grandchild_reaped(), "the grandchild outlived the timeout")
        self.assertEqual(self.entries(), [])

    def test_a_child_that_finishes_leaves_no_entry(self):
        with mock.patch.dict(os.environ, {"STUB_MODE": "fast"}):
            self.assertEqual(self.fmideas.run_child("ideas", "sys", "a prompt", "haiku", 30), "ok")
            self.assertEqual(self.fmideas.run_children([([self.stub, "-p"], "a prompt", "lens")], 30, "ideas"),
                             [("ok", None)])
        self.assertEqual(self.entries(), [])

    def test_an_interrupt_kills_every_unfinished_group(self):
        prs, calls, popen, communicate = [], [], self.fmideas._popen, subprocess.Popen.communicate

        def record(*a, **kw):
            prs.append(popen(*a, **kw))
            return prs[-1]

        def interrupted(pr, *a, **kw):
            if pr not in prs:  # the registry's own ps (no /proc): not one of the children
                return communicate(pr, *a, **kw)
            calls.append(pr)
            if len(calls) == 2:  # ^C while waiting on the second child, both sleepers up
                self.grandchildren(2)
                raise KeyboardInterrupt
            return communicate(pr, *a, **kw)
        jobs = [([self.stub, mode], "a prompt", mode) for mode in ("fast", "slow", "slow")]
        with mock.patch.object(self.fmideas, "_popen", record), \
                mock.patch.object(subprocess.Popen, "communicate", interrupted), \
                self.assertRaises(KeyboardInterrupt):
            self.fmideas.run_children(jobs, 30, "ideas")
        self.assertTrue(self.grandchild_reaped(2), "a grandchild outlived the interrupt")
        self.assertEqual([pr.returncode for pr in prs], [0, -signal.SIGKILL, -signal.SIGKILL])
        self.assertEqual(self.entries(), [])

    def test_second_reap_timeout_closes_readers_but_keeps_a_live_child_registered(self):
        for stuck in (True, False):
            with self.subTest(stuck=stuck):
                pr = mock.Mock(returncode=None)
                pr.communicate.side_effect = subprocess.TimeoutExpired("child", 5)
                if stuck:
                    pr.wait.side_effect = subprocess.TimeoutExpired("child", 1)
                with (mock.patch.object(self.fmideas.c, "kill_group"),
                      mock.patch.object(self.fmideas, "_forget") as forget):
                    self.fmideas._reap(pr)
                pr.stdout.close.assert_called_once_with()
                pr.stderr.close.assert_called_once_with()
                pr.wait.assert_called_once_with(timeout=1)
                if stuck:
                    forget.assert_not_called()
                else:
                    forget.assert_called_once_with(pr)

    def test_a_grandchild_that_left_the_group_cannot_hang_the_reap(self):
        t0 = time.time()
        with mock.patch.dict(os.environ, {"STUB_MODE": "escape"}), self.assertRaises(ValueError):
            self.fmideas.run_child("ideas", "sys", "a prompt", "haiku", 1)
        self.assertLess(time.time() - t0, 15, "the reap waited on the escaped grandchild's pipes")  # tearDown kills it; wall clock: a reap deadline over children
        self.assertEqual(self.entries(), [])


class TimeoutWithoutProc(Timeout):
    """reruns: Timeout's tests with no /proc (T-3815), as macOS runs them (T-1284): the registry's ps calls are
    subprocesses of their own, which the interrupt test's patched communicate must not count as children."""
    def setUp(self):
        super().setUp()
        self.addCleanup(setattr, self.fmideas, "PROC", getattr(self.fmideas, "PROC", "/proc"))
        self.fmideas.PROC = os.path.join(self.tmp, "noproc")


class Sweep(_Stubbed):
    def setUp(self):
        # this test's own helpers read /proc; SweepWithoutProc (a subclass, so not skipped with it) covers the ps path
        if type(self) is Sweep and not os.path.isdir("/proc"):
            self.skipTest("no /proc here: SweepWithoutProc covers the reaper's ps path")
        super().setUp()
        self.procs = []

    def tearDown(self):
        for pr in self.procs:  # the groups, before the wait (the pid is still ours) and before tmp goes
            if pr.poll() is None:
                os.killpg(pr.pid, signal.SIGKILL)
            pr.wait()
        super().tearDown()

    def helper(self, argv=None, start=None, age=4000):
        """A helper started by a run that then died: registered, its entry aged (and its start time forged)."""
        pr = self.fmideas._popen(argv or [self.stub, "-p", "--no-session-persistence"], 1, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.procs.append(pr)
        path = os.path.join(self.reg, str(pr.pid))
        with open(path) as f:
            st, _, timeout = f.read().split()
        with open(path, "w") as f:
            f.write(f"{start or st} {time.time() - age:.0f} {timeout}")
        return pr

    def test_a_stale_helper_is_killed_with_its_group(self):
        pr = self.helper()
        self.grandchildren()  # the stub has started its grandchild
        self.assertEqual(self.fmideas.sweep_orphans(), 1)
        self.assertEqual(pr.wait(5), -signal.SIGKILL)
        self.assertTrue(self.grandchild_reaped())
        self.assertEqual(self.entries(), [])

    def test_a_child_whose_wrapper_died_is_killed_at_once(self):
        """T-10938: a die-with-parent child (a local builder's sampo code) outlives a SIGKILLed wrapper where there is no
        PDEATHSIG (macOS). Its entry names the wrapper, so the sweep kills it without waiting out the entry's age; a
        fresh child whose wrapper is alive is left to its run."""
        gone_wrapper = subprocess.Popen([sys.executable, "-c", "pass"])
        gone_wrapper.wait()
        dead = self.helper(age=0)  # fresh: only its wrapper being gone makes it due
        dead_child, = self.grandchildren()
        alive = self.helper(age=0)
        _, live_child = self.grandchildren(2)
        for pr, wrapper in ((dead, gone_wrapper.pid), (alive, os.getpid())):
            path = os.path.join(self.reg, str(pr.pid))
            with open(path) as f:
                st, at, timeout = f.read().split()
            with open(path, "w") as f:
                f.write(f"{st} {at} {timeout} {wrapper}")
        self.assertEqual(self.fmideas.sweep_orphans(), 1)
        self.assertEqual(dead.wait(5), -signal.SIGKILL)
        self.assertIsNone(alive.poll(), "a fresh child of a live wrapper was killed")
        self.assertTrue(gone(dead_child), "the orphan survived")
        self.assertFalse(gone(live_child, wait=0.15), "the live wrapper lost its child")
        self.assertEqual(self.entries(), [str(alive.pid)])

    def test_a_dead_leaders_group_is_killed(self):
        pr = self.helper([self.stub, "orphan", "--no-session-persistence"])
        self.grandchildren()
        pr.wait()  # the leader is gone; its grandchild still holds the group (and so the pid)
        self.assertTrue(self.fmideas.killsafe.ours(pr.pid), "the fixture lost the reaped leader's launch record")
        self.assertEqual(self.fmideas.sweep_orphans(), 1)
        self.assertTrue(self.grandchild_reaped(), "the dead leader's group outlived the sweep")
        self.assertEqual(self.entries(), [])

    def test_a_missing_leader_needs_our_process_record_even_when_the_group_exists(self):
        pid = 987654321
        os.makedirs(self.reg, exist_ok=True)
        with open(os.path.join(self.reg, str(pid)), "w") as f:
            f.write("1 1 1")
        with mock.patch.object(self.fmideas, "_cmdline", side_effect=FileNotFoundError), \
                mock.patch.object(self.fmideas, "_strays", return_value=True), \
                mock.patch.object(os, "killpg") as send:
            self.assertEqual(self.fmideas.sweep_orphans(), 0)
        send.assert_not_called()

    def test_a_helper_another_process_started_is_killed(self):
        """A SessionStart sweep runs in a new process: the dead run's helper is no child of it (T-6095's killpg refused
        it, and the entry went, so the helper was never reaped)."""
        lib = os.path.dirname(os.path.dirname(os.path.abspath(self.fmideas.__file__)))
        out = subprocess.run([sys.executable, "-c",
                              "import subprocess, sys; sys.path.insert(0, sys.argv[1]); from sampo import ideas; "
                              "pr = ideas._popen([sys.argv[2], '-p', '--no-session-persistence'], 1, "
                              "stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); "
                              "print(pr.pid)", lib, self.stub],
                             capture_output=True, text=True, timeout=60, check=True)
        pid = int(out.stdout.split()[-1])

        def end():  # a failing test leaves no helper: it leads its own group
            if not gone(pid, 0.2):
                with contextlib.suppress(OSError):
                    os.killpg(pid, signal.SIGKILL)
        self.addCleanup(end)
        path = os.path.join(self.reg, str(pid))
        with open(path) as f:
            _, _, timeout = f.read().split()
        with open(path, "w") as f:  # its start time as this process reads it (SweepWithoutProc reads ps's, not /proc's)
            f.write(f"{self.fmideas._starttime(pid)} {time.time() - 4000:.0f} {timeout}")
        self.grandchildren()
        self.assertEqual(self.fmideas.sweep_orphans(), 1)
        self.assertTrue(gone(pid), "the orphaned helper outlived the sweep")
        self.assertTrue(self.grandchild_reaped())
        self.assertEqual(self.entries(), [])

    def test_a_sweep_inside_the_dead_leaders_group_never_ends_itself(self):
        """A hook the dead helper started runs the sweep inside that helper's group: killing the group would end the
        sweep with it (and the entries after it). It is left, entry and all, to a sweep from outside the group."""
        own = os.getpgrp()
        os.makedirs(self.reg, exist_ok=True)
        with open(os.path.join(self.reg, str(own)), "w") as f:
            f.write(f"1 {time.time() - 4000:.0f} 60")
        with mock.patch.object(self.fmideas, "_cmdline", side_effect=FileNotFoundError), \
                mock.patch.object(self.fmideas, "_strays", return_value=True), \
                mock.patch.object(self.fmideas.killsafe, "killpg_other") as kpg:
            self.assertEqual(self.fmideas.sweep_orphans(), 0)
        kpg.assert_not_called()
        self.assertEqual(self.entries(), [str(own)])

    def test_a_reused_pid_a_stranger_and_a_fresh_helper_are_left_alone(self):
        reused = self.helper(start="1")  # the pid now belongs to another process: its start time differs
        stranger = self.helper(argv=["sleep", "300"])  # the same process, but not a helper's command line
        fresh = self.helper(age=0)
        self.assertEqual(self.fmideas.sweep_orphans(), 0)
        for pr in (reused, stranger, fresh):
            self.assertIsNone(pr.poll(), pr.args)
        self.assertEqual(self.entries(), [str(fresh.pid)], "a stale entry is dropped, a fresh one kept")

    def test_garbage_and_no_registry_are_harmless(self):
        self.assertEqual(self.fmideas.sweep_orphans(), 0)  # no folder yet
        os.makedirs(self.reg, exist_ok=True)
        for name, body in (("notapid", "1 2 3"), ("999999999", "garbled"), ("999999998", "1 0 1")):  # last: dead
            with open(os.path.join(self.reg, name), "w") as f:
                f.write(body)
        self.assertEqual(self.fmideas.sweep_orphans(), 0)
        self.assertEqual(self.entries(), [])


class Hook(_Stubbed):
    def session_start(self, background, **sweep):
        """The hook's output, the sweep it called, and the orphans_reaped events in the ledger."""
        from sampo import hooks
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": background}), \
                mock.patch("subprocess.Popen"), \
                mock.patch.object(self.fmideas, "sweep_orphans", **sweep) as called:
            out = hooks.session_start({"source": "compact", "session_id": "s-1", "cwd": self.repo})
        events = self.c.ledger_tail(self.c.find_project(self.repo))
        return out, called, [e["data"] for e in events if e["event"] == "orphans_reaped"]

    def test_session_start_sweeps_and_survives_a_sweep_error(self):
        out, sweep, reaped = self.session_start("", side_effect=RuntimeError("sweep boom"))
        sweep.assert_called_once()
        self.assertIn("additionalContext", out["hookSpecificOutput"])
        self.assertEqual(reaped, [])
        with open(os.path.join(self.c.state_dir(), "logs", "hooks.log")) as f:
            self.assertIn("sweep boom", f.read())

    def test_session_start_records_what_it_reaped(self):
        self.assertEqual(self.session_start("", return_value=2)[2], [{"count": 2}])
        self.assertEqual(self.session_start("", return_value=0)[2], [{"count": 2}], "none reaped: no event")

    def test_session_start_logs_each_wait_loop_it_reaped(self):  # T-13147
        row = {"pid": 7, "pgid": 7, "age_s": 9000, "lane": "T-1"}
        said = {"command": "bash -c until grep -q done run.log; do sleep 20; done"}

        def sweep(waiters=None):
            waiters += [{**row, **said, "cwd": os.path.realpath(self.repo) + ".lanes/T-1"}, {**row, **said, "cwd": "/home/x/client.lanes/T-1"}]
            return 2
        self.assertEqual(self.session_start("", side_effect=sweep)[2], [{"count": 2, "waiters": [{**row, **said}, row]}],
                         "another project's command stays out of this one's ledger")

    def test_a_background_free_child_never_sweeps(self):
        out, sweep, _ = self.session_start("1", return_value=0)
        sweep.assert_not_called()
        self.assertIn("additionalContext", out["hookSpecificOutput"])


class SweepWithoutProc(Sweep):
    """reruns: Sweep's tests with no /proc (T-3815), as macOS runs it (T-1249): ps gives each helper's start time and command line."""
    def setUp(self):
        super().setUp()
        self.addCleanup(setattr, self.fmideas, "PROC", getattr(self.fmideas, "PROC", "/proc"))
        self.fmideas.PROC = os.path.join(self.tmp, "noproc")


UPTIME = 100000.0  # T-13147: the fake process table's uptime, in seconds


def _ticks(age):
    """A start time in clock ticks since boot, for a process that is `age` s old at UPTIME."""
    return int((UPTIME - age) * os.sysconf("SC_CLK_TCK"))


class _FakeProc:
    """A /proc of fake processes: the stat, status, cmdline and cwd files the reaper reads, and uptime."""
    def __init__(self, root):
        self.root = root
        os.makedirs(os.path.join(root, "self"))
        with open(os.path.join(root, "uptime"), "w") as f:
            f.write(f"{UPTIME} 0.0\n")

    def add(self, pid, name, ppid, args, cwd, age, environ=None, pgrp=None):
        d = os.path.join(self.root, str(pid))
        os.makedirs(d)
        uid = str(os.getuid())
        rest = ["S", str(ppid), str(pid if pgrp is None else pgrp)] + ["0"] * 16 + [str(_ticks(age))]  # field 19 after the ')'
        with open(os.path.join(d, "stat"), "w") as f:
            f.write(f"{pid} ({name}) " + " ".join(rest) + "\n")
        with open(os.path.join(d, "status"), "w") as f:
            f.write(f"Name:\t{name}\nUid:\t{uid}\t{uid}\t{uid}\t{uid}\n")
        with open(os.path.join(d, "cmdline"), "wb") as f:
            f.write(b"".join(a.encode() + b"\0" for a in args))
        if environ is not None:  # /proc/<pid>/environ: NUL-separated KEY=VALUE pairs
            with open(os.path.join(d, "environ"), "wb") as f:
                f.write(b"".join(e.encode() + b"\0" for e in environ))
        os.symlink(cwd, os.path.join(d, "cwd"))


SYSTEMD, LIVE_PARENT = 1675, 2000  # the user manager, and a parent still running (not reparented)
DEAD_SID, LIVE_SID = "aaaaaaaa-1111-2222-3333-444444444444", "bbbbbbbb-1111-2222-3333-555555555555"
WAITER = 2001  # an ended session's wait loop, reparented to the user manager: reapable
LIVE_WAITER, FRESH_WAITER, NO_SID, OUTSIDE, CAT, LIVE_SID_WAITER = 2002, 2003, 2004, 2005, 2006, 2008
BUILDER, LANE2_WAITER, LANE2_BUILDER = 2007, 2101, 2102
ENV_WAITER, ENV_LIVE_WAITER = 2110, 2111  # the session id is in the environment (CLAUDE_ENV_FILE), not the command line
JOINED_WAITER = 2120  # a wait loop that shares its parent's group (not its own): its group is never killed


class _Waiters(ForemanTestCase):
    """A fake process table with a lane, a wait loop of an ended session and each way it must be left alone."""

    def setUp(self):
        super().setUp()
        from sampo import bus, core, ideas, lanes
        self.c, self.bus, self.ideas, self.lanes = core, bus, ideas, lanes
        self.root = os.path.join(self.tmp, "proc")
        self.fp = _FakeProc(self.root)
        self.lane = os.path.join(self.tmp, "repo.lanes", "T-9")  # a lane: under .lanes
        self.scratch = os.path.join(self.lane, ".fm-scratch")
        self.elsewhere = os.path.join(self.tmp, "elsewhere")
        self.lane2 = os.path.join(self.tmp, "repo.lanes", "T-10")
        for d in (self.lane, self.scratch, self.elsewhere, self.lane2):
            os.makedirs(d, exist_ok=True)
        for mod in (ideas, lanes):
            p = mock.patch.object(mod, "PROC", self.root)
            p.start()
            self.addCleanup(p.stop)
        # the by-pid map as bus writes it: one claude process that is gone, so DEAD_SID has no live session
        by_pid = os.path.join(self.c.state_dir(), "sessions", "by-pid")
        os.makedirs(by_pid, exist_ok=True)
        with open(os.path.join(by_pid, "999999"), "w") as f:
            json.dump({"sid": "cccccccc-0000-0000-0000-000000000000", "start": "1"}, f)
        with open(os.path.join(by_pid, str(os.getpid())), "w") as f:  # a live claude: this test process
            json.dump({"sid": LIVE_SID, "start": self.bus._proc(os.getpid())[1]}, f)
        self.fp.add(SYSTEMD, "systemd", 1, ["/usr/lib/systemd/systemd", "--user"], "/", age=10 ** 6)
        self.fp.add(LIVE_PARENT, "claude", 1, ["claude"], "/", age=10 ** 6)
        self.fp.add(WAITER, "bash", SYSTEMD, self.wait_args(DEAD_SID), self.lane, age=9000)
        self.fp.add(LIVE_WAITER, "bash", LIVE_PARENT, self.wait_args(DEAD_SID), self.lane, age=9000)
        self.fp.add(FRESH_WAITER, "bash", SYSTEMD, self.wait_args(DEAD_SID), self.lane, age=60)
        self.fp.add(NO_SID, "bash", SYSTEMD, ["bash", "-c", f"until grep -aq done {self.scratch}/run.log; do sleep 20; done"],
                    self.lane, age=9000)
        self.fp.add(OUTSIDE, "bash", SYSTEMD, ["bash", "-c", "until grep -aq done x; do sleep 20; done"], self.elsewhere,
                    age=9000)
        self.fp.add(CAT, "cat", SYSTEMD, ["cat", f"{self.scratch}/run.log"], self.lane, age=9000)
        self.fp.add(BUILDER, "bash", LIVE_PARENT, ["bash", "-c", "claude -p brief"], self.lane, age=9000)
        self.fp.add(LIVE_SID_WAITER, "bash", SYSTEMD, self.wait_args(LIVE_SID), self.lane, age=9000)
        self.fp.add(LANE2_WAITER, "bash", SYSTEMD, self.wait_args(DEAD_SID), self.lane2, age=9000)
        self.fp.add(JOINED_WAITER, "bash", SYSTEMD, self.wait_args(DEAD_SID), self.lane, age=9000, pgrp=SYSTEMD)

    def wait_args(self, sid):
        return ["bash", "-c", f"source snap.sh 2>/dev/null; export FOREMAN_SESSION_ID={sid}; "
                              f"until grep -aq done {self.scratch}/run.log; do sleep 20; done"]


class ReapWaiters(_Waiters):
    def test_a_stale_waiter_whose_session_ended_is_reapable(self):
        self.assertTrue(self.ideas._reapable_waiter(WAITER))

    def test_a_live_parent_fresh_unnamed_or_outside_waiter_is_left_alone(self):
        for pid in (LIVE_WAITER, FRESH_WAITER, NO_SID, OUTSIDE, CAT, LIVE_SID_WAITER, BUILDER):
            with self.subTest(pid=pid):
                self.assertFalse(self.ideas._reapable_waiter(pid))

    def test_only_a_pure_wait_is_one_as_typed_or_in_claude_codes_wrapper(self):
        head = "source /home/u/.claude/shell-snapshots/snapshot-bash-x.sh 2>/dev/null || true && export FOREMAN_SESSION_ID=a && { 'eval' 'x' ; } && "
        tail = " < /dev/null && pwd -P >| /tmp/claude-1-cwd"
        pure = ("until grep -q done run.log; do sleep 20; done", "cd /r/.lanes/T-1 && until [ -f 'a b' ]; do sleep 2; done",
                "until ! pgrep -f '[r]un.py' >/dev/null 2>&1; do sleep 5; done;", "until kill -0 $PID || test -s out; do sleep 1m; done",
                "cd /r/.lanes/T-1\nuntil [[ -s x ]]\ndo sleep 3\ndone")
        other = ("cd /r/.lanes/T-1 && until npm start; do sleep 2; done", "until curl -s localhost; do sleep 2; done",
                 "until grep -q x f; do npm start; sleep 2; done", "until grep -q x f; do sleep 2; done; npm start", "npm start & until grep -q x f; do sleep 2; done",
                 "until grep -q \"$(npm start)\" f; do sleep 2; done", "echo 'until grep x f; do sleep 2; done'", "until grep -q x f > out; do sleep 2; done",
                 "tail -F log | grep -m1 done", "until test -f x && npm start; do sleep 2; done")
        for text in pure + other:
            self.assertEqual(self.ideas._pure_wait(["bash", "-c", text]), text in pure, text)
            wrapped = head + "eval " + "'" + text.replace("'", "'\"'\"'") + "'" + tail
            self.assertEqual(self.ideas._pure_wait(["bash", "-c", wrapped]), text in pure, wrapped)
        self.assertFalse(self.ideas._pure_wait(["bash", "-c", head + "npm start && eval '" + pure[0] + "' ; npm start"]))

    def test_a_waiter_sharing_its_parents_group_is_never_judged_so_its_group_is_never_killed(self):  # T-13147 review
        self.assertFalse(self.ideas._reapable_waiter(JOINED_WAITER))

    def test_the_reap_pass_kills_only_the_reapable_waiters_and_logs_each(self):
        out = []
        with mock.patch.object(self.ideas.killsafe, "killpg_other", return_value=True) as kill:
            n = self.ideas._reap_waiters(out=out)
        self.assertEqual(n, 2)  # WAITER and LANE2_WAITER, both ended sessions; nothing else
        self.assertEqual(sorted(call.args for call in kill.call_args_list),
                         [(WAITER, signal.SIGKILL), (LANE2_WAITER, signal.SIGKILL)])
        by_pid = {r["pid"]: r for r in out}
        self.assertEqual(set(by_pid), {WAITER, LANE2_WAITER})
        self.assertEqual((by_pid[WAITER]["pgid"], by_pid[WAITER]["age_s"]), (WAITER, 9000))
        self.assertIn("until grep", by_pid[WAITER]["command"])

    def test_a_pid_reused_between_its_read_and_the_kill_is_left_alone(self):  # T-13147 review: the start time is read first
        with mock.patch.object(self.ideas, "_reapable_waiter", return_value=True), \
                mock.patch.object(self.ideas, "_starttime", side_effect=["100", "200"] * 40), \
                mock.patch.object(self.ideas.killsafe, "killpg_other", return_value=True) as kill:
            self.assertEqual(self.ideas._reap_waiters(), 0)
        kill.assert_not_called()

    def test_sweep_orphans_counts_each_reap_and_records_it(self):
        waiters = []
        with mock.patch.object(self.ideas.killsafe, "killpg_other", return_value=True):
            n = self.ideas.sweep_orphans(waiters=waiters)
        self.assertEqual(n, 2)
        self.assertEqual(len(waiters), 2)

    def test_a_missing_process_table_reaps_nothing(self):
        with mock.patch.object(self.ideas, "PROC", os.path.join(self.tmp, "noproc")):
            self.assertEqual(self.ideas._reap_waiters(), 0)


class OccupiedIgnoresWaiter(_Waiters):
    def test_a_lane_with_only_a_reapable_waiter_is_not_occupied(self):
        self.assertFalse(self.lanes._occupied(self.lane2, self.lanes._cwds()))

    def test_a_live_builder_in_the_same_lane_still_occupies_it(self):
        self.fp.add(LANE2_BUILDER, "bash", LIVE_PARENT, ["bash", "-c", "claude -p brief"], self.lane2, age=9000)
        self.assertTrue(self.lanes._occupied(self.lane2, self.lanes._cwds()))

    def test_the_lsof_fallback_drops_the_waiter_too(self):
        out = f"p{LANE2_WAITER}\nn{self.lane2}\np{LANE2_BUILDER}\nn{self.lane2}\n"
        with mock.patch.object(self.lanes, "_proc_ok", return_value=False), \
                mock.patch.object(self.lanes.subprocess, "run",
                                  return_value=subprocess.CompletedProcess([], 0, stdout=out, stderr="")) as run:
            self.assertEqual(self.lanes._cwds(), [self.lane2])  # the builder's cwd; the waiter's is dropped
        self.assertEqual(run.call_args.args[0][:2], ["lsof", "-Fpn"])  # -p: the pid lines the skip reads


class SessionLiveness(_Waiters):
    def test_a_session_with_a_live_claude_keeps_its_waiter(self):
        self.assertFalse(self.ideas._reapable_waiter(LIVE_SID_WAITER))
        self.assertTrue(self.ideas._session_live(LIVE_SID))
        self.assertFalse(self.ideas._session_live(DEAD_SID))

    def test_a_session_named_only_in_the_environment_is_read_too(self):
        until = ["bash", "-c", f"until grep -aq done {self.scratch}/run.log; do sleep 20; done"]
        self.fp.add(ENV_WAITER, "bash", SYSTEMD, until, self.lane, age=9000,
                    environ=["HOME=/x", f"FOREMAN_SESSION_ID={DEAD_SID}"])
        self.fp.add(ENV_LIVE_WAITER, "bash", SYSTEMD, until, self.lane, age=9000,
                    environ=[f"FOREMAN_SESSION_ID={LIVE_SID}"])
        self.assertTrue(self.ideas._reapable_waiter(ENV_WAITER))
        self.assertFalse(self.ideas._reapable_waiter(ENV_LIVE_WAITER))

    def test_a_by_pid_record_without_a_start_time_reads_as_alive(self):
        with open(os.path.join(self.c.state_dir(), "sessions", "by-pid", "999999"), "w") as f:
            json.dump({"sid": DEAD_SID}, f)
        self.assertFalse(self.ideas._reapable_waiter(WAITER))
