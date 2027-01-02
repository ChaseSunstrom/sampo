"""T-10624: nothing watched Sampo's own detached jobs for overrunning (2026-12-03: the post-merge verify runner ran 7 h,
its full suite 3.5 h, 784 records pending, the newest green 12 days old). overrun.tick stops a registered job that runs
past 3x its typical (the ledger's job_done rows) and 10 minutes over, a verify queue with no green for 24 h, logs why,
files one urgent FIX and says it in the drive's Next line. It reads ledger rows, the registry and the records only."""
import contextlib
import io
import json
import os
import signal
import subprocess
import sys
import threading
import time
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase, after, busy_factor

from sampo import core as c
from sampo import hooks, jobsreg, lanes, overrun, recover, release, selfcheck, train

H = 3600
_REAL_KILL = os.kill  # taken at import, before a test mocks it
REAL_WAITING = overrun._waiting


class Base(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        boot = os.path.join(self.tmp, "boot_id")
        with open(boot, "w") as f:
            f.write("22222222-new-boot\n")
        for patch in (mock.patch.object(hooks, "BOOT_ID", boot), mock.patch.object(recover, "btime", lambda: time.time() - 99999)):
            patch.start()
            self.addCleanup(patch.stop)
        self.kills = []
        for name in ("kill", "killpg"):  # a stopped job is a recorded signal: no test signals a real process
            patch = mock.patch(f"os.{name}", side_effect=lambda pid, sig, _n=name: self.kills.append((_n, pid, sig)))
            patch.start()
            self.addCleanup(patch.stop)
        self.kids = []
        patch = mock.patch.object(overrun, "_waiting", return_value=set())  # this machine's own waits are no test's
        self.waiting = patch.start()
        self.addCleanup(patch.stop)

    def settled(self, now=None):
        """The stops at `now` of the jobs that stand still: T-15144, two looks before it see no progress for PROGRESS_S."""
        now = time.time() if now is None else now
        for back in (2, 1):
            self.assertEqual(overrun.tick(self.p, now=now - back * overrun.PROGRESS_S / 2), [])
        return overrun.tick(self.p, now=now)

    def child(self):
        """A real process to name in a row: its pid and its start ticks are what a registered job's row holds."""
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)"])
        self.kids.append(proc)
        self.addCleanup(self._end, proc)
        deadline = time.time() + 5
        while not c.proc_ticks(proc.pid) and time.time() < deadline:
            time.sleep(0.01)
        return proc.pid, c.proc_ticks(proc.pid)

    @staticmethod
    def _end(proc):
        _REAL_KILL(proc.pid, signal.SIGKILL)  # os.kill is mocked while a test runs: Popen.terminate would signal nothing
        proc.wait()

    def job(self, label="lane verify", ran=2400, ticks=True, pid=None, jid="a1b2c3"):
        """A registered job's registry row (what recover.registered writes), started `ran` seconds ago."""
        if pid is None:
            pid, t = self.child()
        else:
            t = c.proc_ticks(pid)
        e = {"kind": "manual", "id": jid, "name": f"sampo {label}", "why": "x", "argv": [], "cwd": self.repo, "pid": pid,
             "log": None, "boot": recover.boot(), "project": self.p.slug, "start": time.time() - ran, "end": None,
             "result": None, **({"ticks": t} if ticks is True else {"ticks": ticks} if ticks else {})}
        os.makedirs(recover._dir(self.p), exist_ok=True)
        with open(os.path.join(recover._dir(self.p), f"manual-{jid}.json"), "w") as f:
            json.dump(e, f)
        return e

    def done(self, label, secs=(600, 600, 600)):
        for s in secs:
            c.log_event(self.p, "job_done", data={"kind": label, "s": s, "ok": True})

    def rows(self, event):
        return c.ledger_events(self.p, [event])

    def terms(self):
        return [k for k in self.kills if k[2] == signal.SIGTERM]


class VerifyYield(Base):
    """T-14564: run the real verify loop and record stamps with a virtual clock for ship waits."""

    def setUp(self):
        super().setUp()
        self.elapsed = 0
        self.on_poll = None
        self.clock = mock.Mock(wraps=time)
        self.clock.monotonic.side_effect = lambda: self.elapsed
        self.ship = mock.Mock(return_value={"phase": "suite"})
        self.verify = mock.Mock(return_value=False)
        self.spawn = mock.Mock()
        for patch in (mock.patch.object(lanes, "time", self.clock),
                      mock.patch.object(train, "_ship_alive", self.ship),
                      mock.patch.object(release, "ship_life", return_value=100),
                      mock.patch.object(c, "wait_ledger", self.wait),
                      mock.patch.object(lanes, "_reexec_if_code_changed"),
                      mock.patch.object(train, "unit_boundary"),
                      mock.patch.object(lanes, "stuck_revert", return_value=None),
                      mock.patch.object(lanes, "_pm_supersede", return_value=False),
                      mock.patch.object(lanes, "_pm_strict_landing", return_value=False),
                      mock.patch.object(lanes, "verify_disk_stop", return_value=""),
                      mock.patch.object(lanes, "_pm_claim", side_effect=AssertionError("unexpected suite")),
                      mock.patch.object(lanes, "pm_verify", self.verify),
                      mock.patch.object(lanes, "pm_spawn", self.spawn)):
            patch.start()
            self.addCleanup(patch.stop)
        self.first = self.pending(1)

    def pending(self, n):
        sha = str(n) * 40
        os.makedirs(lanes._pm_dir(self.p), exist_ok=True)
        with open(os.path.join(lanes._pm_dir(self.p), f"{sha}.json"), "w") as f:
            json.dump({"n": n, "sha": sha, "state": "pending", "task": f"T-{n:04d}"}, f)
        return sha

    def wait(self, p, seconds):
        self.elapsed += seconds
        self.assertLessEqual(self.elapsed, 200, "unbounded waits")
        if self.on_poll:
            self.on_poll()

    def test_a_lane_verify_waiting_on_ships_ends_within_its_typical(self):
        self.done("lane verify", (90, 60, 63))
        with mock.patch.object(lanes, "_pm_held_since", return_value=True):  # a new landing cannot renew the wait
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.elapsed, 63)
        rec = lanes._pm_rec(self.p, self.first)
        self.assertEqual((rec["state"], rec["yielded"]), ("pending", 63))
        self.assertFalse(os.path.exists(lanes._pm_runner_path(self.p)))
        self.assertEqual([r["data"]["waited"] for r in self.rows("pm_yield_pass_capped")], [63])
        self.assertFalse(self.rows("pm_yield_capped"))  # the unit itself still has 37 seconds
        self.verify.assert_not_called()
        self.spawn.assert_not_called()
        self.assertFalse(self.rows("pm_done"))

    def test_yield_budget_is_per_pass_not_per_unit(self):
        self.done("lane verify", (63, 63, 63))
        second = self.pending(2)

        def move_queue():
            if self.elapsed == 15:  # first unit settles elsewhere during a poll
                lanes.pm_set(self.p, self.first, state="unverified")
        self.on_poll = move_queue
        with mock.patch.object(overrun, "typicals", wraps=overrun.typicals) as typ:
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.elapsed, 63)
        self.assertEqual(lanes._pm_rec(self.p, self.first)["state"], "unverified")
        rec = lanes._pm_rec(self.p, second)
        self.assertEqual((rec["state"], rec["yielded"]), ("pending", 48))
        self.verify.assert_not_called()
        self.assertFalse(self.rows("pm_done"))
        typ.assert_called_once()

    def test_new_runner_refreshes_only_the_pass_allowance(self):
        self.done("lane verify", (63, 63, 63))
        with mock.patch.object(release, "ship_life", return_value=150):
            lanes.pm_run(self.p, self.repo)
            lanes.pm_run(self.p, self.repo)
        rec = lanes._pm_rec(self.p, self.first)
        self.assertEqual((self.elapsed, rec["yielded"], rec["state"]), (126, 126, "pending"))
        self.verify.assert_not_called()
        self.ship.return_value = None
        lanes.pm_run(self.p, self.repo)
        self.verify.assert_called_once()  # the next ordinary pass still has to verify it

    def test_a_failed_trace_cannot_respawn_the_held_pass(self):
        self.done("lane verify", (63, 63, 63))
        with mock.patch.object(lanes, "_pm_held_since", return_value=True), \
                mock.patch.object(c, "log_event", side_effect=OSError("ledger unavailable")) as trace:
            lanes.pm_run(self.p, self.repo)
        self.assertIs(trace.call_args.kwargs["wait"], False)
        self.assertEqual(self.elapsed, 63)
        self.spawn.assert_not_called()
        self.verify.assert_not_called()

    def test_missing_or_corrupt_history_still_bounds_the_pass(self):
        self.assertEqual(lanes._pm_yield_limit(self.p), 3600)
        with mock.patch.object(overrun, "_load", return_value=({"typ": {"lane verify": []}}, "")), \
                mock.patch.object(lanes, "PM_YIELD_FALLBACK_S", 61):
            lanes.pm_run(self.p, self.repo)
        self.assertEqual(self.elapsed, 61)
        self.verify.assert_not_called()

    def test_uncontended_pass_does_not_read_job_history(self):
        self.ship.return_value = None
        with mock.patch.object(overrun, "typicals") as typ:
            lanes.pm_run(self.p, self.repo)
        typ.assert_not_called()
        self.verify.assert_called_once()
        self.assertEqual(self.elapsed, 0)


class OverrunStop(Base):
    def test_proc_status_must_match_the_registered_start(self):
        for state, tick, expected in ((b"T", 2, True), (b"t", 2, True), (b"T", 4, False), (b"R", 2, False)):
            with self.subTest(state=state, tick=tick):
                row = b"31 (name) part) " + state + b" " + b"0 " * 18 + str(tick).encode()
                with mock.patch("builtins.open", mock.mock_open(read_data=row)):
                    self.assertEqual(overrun._suspended(31, 2), expected)

    def test_maintenance_stop_and_resume_bound_the_watchdog_to_the_current_run(self):
        self.done("lane verify")
        self.done("lane land")
        first = self.job("lane verify", ran=149457)
        other = self.job("lane land", ran=147639, jid="other")
        now = time.time()
        with mock.patch.object(overrun, "_suspended", return_value=True):
            self.assertEqual(overrun.tick(self.p, now=now), [])
            self.assertEqual(self.kills, [])
        with open(os.path.join(self.p.dir, "watch-resume.json"), "w") as f:
            json.dump({"boot": recover.boot(), "at": now, "jobs": [
                [first["pid"], first["ticks"]], [other["pid"], other["ticks"] + 1]]}, f)
        stops = self.settled(now + 605)
        self.assertEqual([s["pid"] for s in stops], [other["pid"]], "a different start lacks a resume")
        self.assertEqual(overrun.tick(self.p, now=now + 1799), [])
        stop, = overrun.tick(self.p, now=now + 1801)
        self.assertEqual((stop["pid"], stop["elapsed"]), (first["pid"], 1801))

    def test_maintenance_resume_publishes_a_matching_watchdog_window_before_signalling(self):
        from pathlib import Path
        from types import SimpleNamespace
        import runpy
        folder = Path(self.p.dir)
        boot = "fixture-boot"
        (folder / "repair-paused.boot").write_text(boot)
        (folder / "repair-paused.json").write_text("[[123, 5]]")
        path = Path(__file__).resolve().parents[2] / "scripts" / "sampo_paused.py"
        resume = runpy.run_path(str(path))["inspect_pause"]
        now = 1234
        seen = []

        def signal_worker(*args):
            seen.append(overrun._resumes(self.p, now))

        pauses = SimpleNamespace(Process=lambda pid: SimpleNamespace(create_time=lambda: 5, status=lambda: "T"),
                                 STATUS_STOPPED="T", STATUS_ZOMBIE="Z", NoSuchProcess=ProcessLookupError)
        fake_os = SimpleNamespace(pidfd_open=lambda pid: 99, close=lambda fd: None, replace=os.replace, fsync=os.fsync)
        fake_signal = SimpleNamespace(pidfd_send_signal=signal_worker, SIGCONT=1)
        original = Path.read_text

        def read(path, *args, **kwargs):
            if str(path) == "/proc/sys/kernel/random/boot_id":
                return boot
            return original(path, *args, **kwargs)

        with mock.patch.dict(resume.__globals__, os=fake_os, signal=fake_signal), \
                mock.patch.dict(sys.modules, psutil=pauses), mock.patch.object(recover, "boot", return_value=boot), \
                mock.patch.object(Path, "read_text", read), mock.patch("time.time", return_value=now), \
                mock.patch.object(Path, "read_bytes", return_value=b"123 (worker) T " + b"0 " * 18 + b"44"):
            self.assertEqual(resume(folder), {"paused": 1})
            self.assertFalse((folder / "watch-resume.json").exists())
            # A vanished /proc row or late stop can leave this worker out of the published window.
            # A second, successful psutil read alone must never authorize a continuation.
            with mock.patch.object(Path, "read_bytes", side_effect=OSError("no start ticks")):
                self.assertEqual(resume(folder, resume=True), {"unconfirmed": 1})
            self.assertEqual(seen, [])
            self.assertFalse((folder / "watch-resume.json").exists())
            self.assertEqual(resume(folder, resume=True), {"continued": 1})
            self.assertEqual(seen, [{(123, 44): now}])
            # A full disk cannot signal a second worker, lose the prior window, or leak a temp file.
            before = set(folder.iterdir())
            with mock.patch.object(fake_os, "replace", side_effect=OSError("full disk")):
                with self.assertRaisesRegex(OSError, "full disk"):
                    resume(folder, resume=True)
            self.assertEqual(len(seen), 1)
            self.assertEqual(overrun._resumes(self.p, now), seen[0])
            self.assertEqual(set(folder.iterdir()), before)

    def test_resume_retry_preserves_each_workers_original_deadline(self):
        from pathlib import Path
        from types import SimpleNamespace
        import runpy
        self.done("lane verify")
        jobs = [self.job(ran=149457, jid=jid) for jid in ("first", "second", "third")]
        records = [[job["pid"], 5] for job in jobs]
        folder = Path(self.p.dir)
        writer = runpy.run_path(str(Path(__file__).resolve().parents[2] / "scripts/sampo_paused.py"))["_watch_resume"]
        proc = SimpleNamespace(Process=lambda pid: SimpleNamespace(create_time=lambda: 5), NoSuchProcess=ProcessLookupError)
        now = time.time()
        for i, at in enumerate((now, now + 90, now + 180)):
            def stat(path):
                pid = int(path.parent.name)
                ticks = next(j["ticks"] for j in jobs if j["pid"] == pid)
                status = b"T" if jobs[i]["pid"] == pid else b"S"
                return str(pid).encode() + b" (worker) " + status + b" " + b"0 " * 18 + str(ticks).encode()
            with mock.patch.dict(sys.modules, psutil=proc), mock.patch.object(Path, "read_bytes", stat), \
                    mock.patch("time.time", return_value=at):
                writer(folder, records, recover.boot())
        self.assertEqual(overrun.tick(self.p, now=now + 181), [], "a retry must not erase an earlier window")
        self.assertEqual(self.settled(now + 1201), [])
        for job, seconds in zip(jobs, (1801, 1891, 1981)):
            stop, = overrun.tick(self.p, now=now + seconds)
            self.assertEqual((stop["pid"], stop["elapsed"]), (job["pid"], 1801))

    def test_malformed_stale_and_future_resume_are_not_a_watchdog_exemption(self):
        self.done("check")
        job = self.job("check")
        now = time.time()
        for boot, at, jobs in (("old", now, [[job["pid"], job["ticks"]]]),
                               (recover.boot(), now + 3600, [[job["pid"], job["ticks"]]]),
                               (recover.boot(), now, [None, {}, [True, "1"]])):
            with self.subTest(boot=boot, at=at), mock.patch.object(overrun, "_stop") as stop:
                with open(os.path.join(self.p.dir, "watch-resume.json"), "w") as f:
                    json.dump({"boot": boot, "at": at, "jobs": jobs}, f)
                self.settled(now)
                stop.assert_called_once()

    def test_a_job_past_3x_typical_and_10_min_over_is_stopped_by_pid_and_start_time(self):
        self.done("lane verify")
        e = self.job("lane verify", ran=2400)  # 4x its 600 s typical, 1800 s over
        stops = self.settled()
        self.assertEqual([s["pid"] for s in stops], [e["pid"]])
        self.assertIn(("kill", e["pid"], signal.SIGTERM), self.kills)
        (row,) = self.rows("job_overrun")
        d = row["data"]
        self.assertEqual((d["kind"], d["pid"], d["typical"]), ("lane verify", e["pid"], 600))
        self.assertAlmostEqual(d["elapsed"], 2400, delta=60)
        self.assertRegex(d["why"], r"4\.\dx|4x")

    def test_a_job_within_3x_is_left_alone(self):
        self.done("lane verify")
        self.job("lane verify", ran=1700)
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual((self.kills, self.rows("job_overrun")), ([], []))

    def test_a_job_under_10_min_over_its_typical_is_left_alone(self):
        self.done("check", (100, 100, 100))
        self.job("check", ran=500)  # 5x its typical, but 400 s over it
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_a_job_with_under_3_history_rows_is_left_alone(self):
        self.done("lane verify", (600, 600))
        self.job("lane verify", ran=5 * H)
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_short_runs_are_no_typical(self):
        self.done("lane verify", (2, 3, 2, 3))  # a no-op pass is not what a suite run takes
        self.job("lane verify", ran=5 * H)
        self.assertEqual(overrun.tick(self.p), [])

    def test_a_reused_pid_is_left_alone(self):
        self.done("lane verify")
        pid, ticks = self.child()
        self.job("lane verify", ran=2 * H, pid=pid, ticks=ticks + 7)  # the row's process began at another time
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_a_row_without_start_ticks_is_never_signalled(self):
        self.done("lane verify")
        self.job("lane verify", ran=2 * H, ticks=False)
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_this_process_is_never_stopped(self):
        self.done("lane verify")
        self.job("lane verify", ran=2 * H, pid=os.getpid())
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_an_ended_row_and_an_unwatched_job_are_left_alone(self):
        self.done("lane verify")
        e = self.job("lane verify", ran=2 * H)
        path = os.path.join(recover._dir(self.p), f"manual-{e['id']}.json")
        with open(path, "w") as f:
            json.dump({**e, "end": time.time(), "result": "exit 0"}, f)
        self.job("cargo build", ran=2 * H, jid="d4e5f6")  # a hand-registered job is not Sampo's
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_an_open_ended_run_is_never_stopped(self):
        pid, ticks = self.child()
        os.makedirs(recover._dir(self.p), exist_ok=True)
        with open(os.path.join(recover._dir(self.p), "x-run.json"), "w") as f:
            json.dump({"kind": "run", "argv": ["run"], "cwd": self.repo, "pid": pid, "ticks": ticks, "boot": recover.boot(),
                       "project": self.p.slug, "start": time.time() - 9 * H}, f)
        self.done("run")
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_a_journaled_ship_is_stopped(self):
        self.done("ship", (300, 300, 300))
        pid, ticks = self.child()
        os.makedirs(recover._dir(self.p), exist_ok=True)
        with open(os.path.join(recover._dir(self.p), "x-ship.json"), "w") as f:
            json.dump({"kind": "ship", "argv": ["ship"], "cwd": self.repo, "pid": pid, "ticks": ticks, "boot": recover.boot(),
                       "project": self.p.slug, "start": time.time() - 3 * H}, f)
        self.assertEqual([s["kind"] for s in self.settled()], ["ship"])
        self.assertIn(("kill", pid, signal.SIGTERM), self.kills)

    def test_one_job_in_the_registry_and_the_journal_is_stopped_once(self):
        self.done("lane land")
        e = self.job("lane land", ran=2 * H)
        with open(os.path.join(recover._dir(self.p), "x-land.json"), "w") as f:
            json.dump({"kind": "land", "argv": ["lane", "land"], "cwd": self.repo, "pid": e["pid"], "ticks": e["ticks"],
                       "boot": recover.boot(), "project": self.p.slug, "start": e["start"]}, f)
        self.assertEqual(len(self.settled()), 1)
        self.assertEqual(len(self.terms()), 1)

    def test_a_stopped_job_is_not_stopped_again_and_a_survivor_is_killed(self):
        self.done("lane verify")
        e = self.job("lane verify", ran=2 * H)
        t0 = time.time()
        self.assertEqual(len(self.settled(t0)), 1)
        self.assertEqual(overrun.tick(self.p, now=t0 + 5), [])  # asked to stop 5 s ago: given its grace
        self.assertEqual(len(self.terms()), 1)
        overrun.tick(self.p, now=t0 + overrun.GRACE_S + 5)  # still the same process: killed
        self.assertIn(("kill", e["pid"], signal.SIGKILL), self.kills)
        overrun.tick(self.p, now=t0 + 2 * overrun.GRACE_S + 10)
        self.assertEqual(len([k for k in self.kills if k[2] == signal.SIGKILL]), 1)

    def test_a_finished_verb_records_its_run_and_its_start_ticks(self):
        job = recover.Exit()
        with recover.registered(self.p, "check", job):
            job.code = 0
            (r,) = [r for r in (jobsreg._read(f) for f in jobsreg._files(self.p)) if r]
            self.assertEqual(r["ticks"], c.proc_ticks(os.getpid()))
        (row,) = self.rows("job_done")
        self.assertEqual((row["data"]["kind"], row["data"]["ok"]), ("check", True))
        self.assertGreaterEqual(row["data"]["s"], 0)
        with self.assertRaises(ValueError), recover.registered(self.p, "check", recover.Exit()):
            raise ValueError("boom")
        self.assertFalse(self.rows("job_done")[-1]["data"]["ok"], "a failed run is no typical")

    def test_a_dry_verb_writes_no_ledger_row(self):
        # --dry changes nothing, the ledger included (T-4147): a dry finish is no run of its kind, and no typical
        job = recover.Exit()
        with recover.registered(self.p, "task finish", job, log_done=False):
            job.code = 0
        self.assertEqual(self.rows("job_done"), [])


class OverrunProgress(Base):
    """T-15144: on 2026-12-22 the watch ended another project's release gate at 70 min (typical 23). It had waited 18 min
    for a lock on a loaded machine and was still working. A job that moves is named, one that stands still is stopped."""

    def setUp(self):
        super().setUp()
        self.done("check")  # 600 s
        self.cpu, real = {}, overrun._procs
        patch = mock.patch.object(overrun, "_procs", side_effect=lambda: {
            pid: (*r[:5], r[5] + round(self.cpu.get(pid, 0) * os.sysconf("SC_CLK_TCK"))) for pid, r in real().items()})
        self.procs = patch.start()
        self.addCleanup(patch.stop)
        self.t0 = time.time()

    def run_on(self, start, seconds, step=60, each=lambda t: None):
        """Every stop and name of the ticks across (start, start + seconds]."""
        out, t = [], start
        while t < start + seconds:
            t = min(t + step, start + seconds)
            each(t)
            out += overrun.tick(self.p, now=t)
        return out

    def test_a_job_whose_tree_uses_cpu_is_named_with_its_stop_command_not_stopped(self):
        e = self.job("check", ran=2400)

        def work(t):
            self.cpu[e["pid"]] = (t - self.t0) * 0.3  # a third of a CPU: a niced gate beside others
        got = self.run_on(self.t0, 2 * H, each=work)
        self.assertEqual([(s["pid"], s["stopped"], s["task"]) for s in got], [(e["pid"], False, None)], "named once")
        self.assertEqual(self.kills, [])
        text, _level = overrun.line(self.p, now=self.t0 + 2 * H)
        self.assertIn(f"`sampo jobs stop {e['id']}`", text)
        self.assertIn("still makes progress", text)
        self.assertEqual([r["data"]["stopped"] for r in self.rows("job_overrun")], [False])
        (again,) = self.run_on(self.t0 + 2 * H, 5 * H, each=work)
        self.assertFalse(again["stopped"], "told again after SAY_S, for as long as it runs")
        (brief,) = c.load_briefs(self.p)
        self.assertEqual((again["task"], brief.type, brief.meta.get("priority")), (brief.id, "FIX", "urgent"),
                         "it may spin with nobody there to read the line: the second time files the FIX")
        self.assertIn(f"sampo jobs stop {e['id']}", brief.section("Raw request"))
        self.assertIn(brief.id, overrun.line(self.p, now=self.t0 + 7 * H)[0])
        self.assertEqual(self.kills, [])
        os.remove(os.path.join(recover._dir(self.p), f"manual-{e['id']}.json"))
        self.assertIsNone(overrun.line(self.p, now=self.t0 + 7 * H + 60), "an ended job is not said to be running")

    def test_a_job_whose_output_grows_is_not_stopped_until_it_stops_growing(self):
        e, log = self.job("check", ran=2400), os.path.join(self.tmp, "gate.log")
        with open(os.path.join(recover._dir(self.p), f"manual-{e['id']}.json"), "w") as f:
            json.dump({**e, "log": log}, f)

        def write(t):
            with open(log, "a") as f:
                f.write("one more test\n")
        got = self.run_on(self.t0, H, step=300, each=write)
        self.assertEqual([s["stopped"] for s in got], [False])
        self.assertEqual(self.run_on(self.t0 + H, overrun.PROGRESS_S - 60), [])
        (stop,) = self.run_on(self.t0 + H + overrun.PROGRESS_S - 60, 60)
        self.assertEqual((stop["pid"], stop["stopped"]), (e["pid"], True))
        self.assertIn("no progress observed for at least 10 min", self.rows("job_overrun")[-1]["data"]["why"])

    def test_a_loop_that_only_polls_is_no_progress(self):
        e = self.job("check", ran=2400)

        def poll(t):
            self.cpu[e["pid"]] = (t - self.t0) * 0.005
        self.assertEqual([s["stopped"] for s in self.run_on(self.t0, 900, each=poll)], [True])

    def test_the_first_look_after_a_suspend_never_stops_a_job(self):
        self.job("check", ran=2400)
        overrun.tick(self.p, now=self.t0)
        self.assertEqual(overrun.tick(self.p, now=self.t0 + 8 * H), [], "nothing watched it: the machine may have slept")
        self.assertEqual(self.kills, [])

    def test_time_spent_waiting_does_not_count_toward_the_limit(self):
        e = self.job("check", ran=700)
        self.waiting.return_value = {e["pid"]}
        self.assertEqual(self.run_on(self.t0, 1860), [], "2560 s in all, 1860 s of them in a lock's queue")
        self.waiting.return_value = set()
        self.assertEqual(self.run_on(self.t0 + 1860, 900), [], "its own 1600 s are within 3x")
        (stop,) = self.run_on(self.t0 + 2760, 600)
        self.assertTrue(stop["stopped"])
        self.assertAlmostEqual(stop["elapsed"], 700 + 1860 + 1100, delta=65)
        self.assertRegex(self.rows("job_overrun")[-1]["data"]["why"], r"^3\.\dx .*(29|30|31) min of waiting not counted")

    def test_a_wait_is_no_hang_and_stops_only_past_its_own_bound_saying_what_it_waits_for(self):  # T-15144
        e = self.job("check", ran=2400)
        self.waiting.return_value = {e["pid"]}
        self.assertEqual(self.run_on(self.t0, overrun.WAIT_S - 600), [], "past STALL_S and under its bound: a wait, not a hang")
        (stop,) = self.run_on(self.t0 + overrun.WAIT_S - 600, 1200)
        self.assertEqual((stop["pid"], stop["stopped"]), (e["pid"], True))
        self.assertRegex(self.rows("job_overrun")[-1]["data"]["why"], r"waited \d.* for a file lock or a queue slot, past its bound")

    def test_a_process_blocked_in_flock_and_a_slot_queue_marker_are_seen_as_waits(self):
        import fcntl
        real = REAL_WAITING
        path = os.path.join(self.tmp, "vm.lock")
        with open(path, "w") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            proc = subprocess.Popen([sys.executable, "-c", "import fcntl, sys; fcntl.flock(open(sys.argv[1]), fcntl.LOCK_EX)", path])
            self.addCleanup(self._end, proc)
            end = time.time() + 20 * busy_factor()
            while proc.pid not in real() and time.time() < end:
                time.sleep(0.05)
            self.assertIn(proc.pid, real())
        slots = os.path.join(self.tmp, f"sampo-slots-{os.getuid()}")
        os.mkdir(slots)
        for name in ("wait-900001-0badcafe-s", "prio-900002-0badcafe", "suite-900003-0badcafe", "suite-end-900004", "slot-900005"):
            open(os.path.join(slots, name), "w").close()
        with mock.patch.dict(os.environ, XDG_RUNTIME_DIR=self.tmp):
            self.assertEqual(real() & set(range(900001, 900006)), {900001, 900002, 900003})

    def test_a_host_without_proc_keeps_the_old_rule(self):
        e = self.job("check", ran=2400)
        self.procs.side_effect = dict
        (stop,) = overrun.tick(self.p)
        self.assertEqual((stop["pid"], stop["stopped"]), (e["pid"], True))
        self.assertEqual(self.terms(), [("kill", e["pid"], signal.SIGTERM)])

    def test_a_machine_busier_than_the_typical_runs_raises_the_limit(self):
        for _ in range(3):
            c.log_event(self.p, "check_run", data={"s": 600, "load": 1.5, "results": []})
        self.job("check", ran=2400)
        with mock.patch.object(c, "host_load", return_value=(48.0, 16)):  # 3 per CPU: twice as busy, so 6x
            self.assertEqual(self.settled(self.t0), [])
            self.assertEqual(self.kills, [])
        with mock.patch.object(c, "host_load", return_value=(8.0, 16)):
            self.assertEqual([s["stopped"] for s in overrun.tick(self.p, now=self.t0 + 60)], [True])

    def test_a_tick_that_can_not_look_at_a_job_keeps_what_was_seen_of_it(self):
        e = self.job("check", ran=2400)

        def work(t):
            self.cpu[e["pid"]] = (t - self.t0) * 0.3
        self.assertEqual(len(self.run_on(self.t0, 600, each=work)), 1)
        real = overrun._ours
        for t in range(660, 1860, 120):  # every other tick runs inside the job
            with mock.patch.object(overrun, "_ours", return_value=False):
                self.assertEqual(overrun.tick(self.p, now=self.t0 + t), [])
            work(self.t0 + t + 60)
            self.assertEqual(overrun.tick(self.p, now=self.t0 + t + 60), [], "it was named already")
        self.assertIs(overrun._ours, real)
        got = []
        for t in range(1860, 2760, 120):  # it stands still now
            with mock.patch.object(overrun, "_ours", return_value=False):
                got += overrun.tick(self.p, now=self.t0 + t)
            got += overrun.tick(self.p, now=self.t0 + t + 60)
        self.assertEqual([s["stopped"] for s in got], [True])
        self.assertEqual(overrun._load(self.p)[0]["watch"], {}, "a stopped job keeps no entry")

    def test_a_hold_is_not_measured_as_standing_still(self):
        """Six quiet minutes, a hold, ten seconds of work: the first look after the hold starts over."""
        for hold, seen in ((2 * H, False), (1200, True)):  # nothing ticked meanwhile; a tick saw it suspended
            with self.subTest(hold=hold):
                e = self.job("check", ran=2400, jid=f"hold{seen:d}")
                key = f"{e['pid']}:{e['ticks']}"
                self.assertEqual(self.run_on(self.t0 - 60, 420), [])
                st, raw = overrun._load(self.p)
                self.assertGreaterEqual(st["watch"][key]["idle"], 300)
                st["watch"][key].update(said=self.t0, named=1, line="told", waited=30)
                overrun._save(self.p, st, raw)
                if seen:
                    with mock.patch.object(overrun, "_suspended", return_value=True):
                        self.assertEqual(self.run_on(self.t0 + 360, hold, step=300), [])
                after = self.t0 + 360 + hold + 10
                self.cpu[e["pid"]] = 10
                self.assertEqual(overrun.tick(self.p, now=after), [])
                w = overrun._load(self.p)[0]["watch"][key]
                self.assertEqual([w[k] for k in ("at", "since", "idle", "still")], [after, after, 0, 0])
                self.assertEqual([w[k] for k in overrun.CARRIED], [self.t0, 1, "told", 30])
                self.assertNotIn("held", w)
                self.assertEqual(self.run_on(after, overrun.PROGRESS_S - 60), [], "it has its ten minutes again")
                self.assertEqual([s["stopped"] for s in self.run_on(after + overrun.PROGRESS_S - 60, 60)], [True])
                os.remove(os.path.join(recover._dir(self.p), f"manual-{e['id']}.json"))
                self.kills.clear()

    def test_a_hook_that_began_a_moment_earlier_leaves_the_entry_of_the_later_one(self):
        e = self.job("check", ran=2400)
        self.assertEqual(self.run_on(self.t0, 420), [])
        kept = overrun._load(self.p)[0]["watch"]
        self.assertEqual(overrun.tick(self.p, now=self.t0 + 418), [])
        self.assertEqual(overrun._load(self.p)[0]["watch"], kept)
        self.assertEqual([s["pid"] for s in self.run_on(self.t0 + 420, 300)], [e["pid"]], "its ten minutes were not restarted")

    def test_a_child_with_no_pid_is_not_noted_as_this_process(self):
        ended = threading.Event()
        self.addCleanup(ended.set)
        c.reap_later(SimpleNamespace(pid=None, wait=ended.wait))
        self.assertEqual(c.proc_notes("detached"), set())

    def test_a_job_missing_from_a_table_that_was_read_is_skipped_for_this_tick(self):
        e = self.job("check", ran=2400)
        self.assertEqual(self.run_on(self.t0 - 60, 60), [], "past its limit, looked at now")
        kept = overrun._load(self.p)[0]["watch"]
        usual = self.procs.side_effect
        self.procs.side_effect = lambda: {pid: r for pid, r in usual().items() if pid != e["pid"]}
        self.assertEqual(overrun.tick(self.p, now=self.t0 + 60), [])
        self.assertEqual((self.kills, self.rows("job_overrun")), ([], []))
        self.assertEqual(overrun._load(self.p)[0]["watch"], kept)

    def test_a_ship_row_names_its_output_file(self):
        log = os.path.join(self.p.dir, "ship.log")
        open(log, "w").close()
        with mock.patch("sampo.jobprog.log_path", return_value=log), recover.journal(self.p, "ship", ["ship"]):
            (row,) = overrun.jobs(self.p, after(1), 0)
        self.assertEqual((row["kind"], row["log"], row["id"]), ("ship", log, None))

    def test_sampos_own_polled_waits_are_seen_while_they_last(self):
        me, seen = os.getpid(), []
        look = lambda *a, **k: seen.append(me in REAL_WAITING())
        busy = iter([True, True, False])
        with mock.patch("time.sleep", look):
            c.wait_while(lambda: next(busy), "the other check", "sampo check", out=io.StringIO())
        self.assertEqual(seen, [True])
        self.assertNotIn(me, REAL_WAITING())

        seen.clear()
        free = mock.Mock(side_effect=[c.LockTimeout("busy"), c.LockTimeout("busy"), None])
        with mock.patch.object(train, "_take_land_lock", free), mock.patch.object(train.time, "sleep", look), \
                contextlib.redirect_stderr(io.StringIO()):
            train._take_land_lock_queued(self.p, "", 60)
        self.assertEqual(seen, [True, True], "sampo lane land --wait")
        self.assertNotIn(me, REAL_WAITING())

        seen.clear()
        slot = mock.Mock(side_effect=[False, False, True])
        with mock.patch.object(train, "_take_slot", slot), mock.patch.object(c, "wait_watch", look), \
                train._check_turn(self.p) as got:
            self.assertTrue(got)
            self.assertNotIn(me, REAL_WAITING(), "it has its slot")
        self.assertEqual(seen, [True, True], "a check queued for a lane slot")

        seen.clear()
        held = {"pid": me + 1, "picks": ["b"], "head": "c" * 40}
        c.update_meta(self.p, ship_claim=held)
        with mock.patch.object(release, "_ship_claim", return_value=held), \
                mock.patch.object(release, "_claim_alive", side_effect=[True, False]), \
                mock.patch.object(release.time, "sleep", lambda s: s == 1 and look()), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(release._ship_gate(self.p, "HEAD", ["a"], "T-1", SimpleNamespace(remote=None)), "waited")
        self.assertEqual(seen, [True], "a ship that waits for an earlier ship")
        self.assertNotIn(me, REAL_WAITING())

    def test_a_note_of_an_ended_or_reused_pid_counts_for_nothing_and_goes(self):
        pid, ticks = self.child()
        path = c.proc_note("waits", pid)
        self.assertEqual(c.proc_notes("waits"), {pid})
        self.assertEqual(c.proc_notes("detached"), set())
        stale = path.replace(f"-{ticks}-", f"-{ticks + 1}-")
        os.rename(path, stale)
        self.assertEqual(c.proc_notes("waits"), set())
        self.assertFalse(os.path.exists(stale))
        self.assertIsNone(c.proc_note("waits", mock.Mock()))

    def test_a_hand_edited_watch_entry_starts_over(self):
        e = self.job("check", ran=2400)
        for bad in ("x", {"at": "soon"}, {"at": self.t0 + 9 * H, "since": 1, "cpu": 1, "idle": 9999, "still": 1, "waited": 1}):
            with self.subTest(bad=bad):
                overrun._save(self.p, {"watch": {f"{e['pid']}:{e['ticks']}": bad}}, "")
                self.assertEqual(overrun.tick(self.p, now=self.t0), [])


# a leader that starts a child in a session of its own, says its pid and sleeps
GATE = ("import subprocess, sys, time; "
        "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(300)'], start_new_session=True); "
        "print(p.pid, flush=True); time.sleep(300)")
# a land that starts a ship's wrapper, which starts the ship, each in its own session: it says "WRAPPER SHIP" and sleeps
LAND = ("import subprocess, sys, time; "
        f"p = subprocess.Popen([sys.executable, '-c', {GATE!r}], stdout=subprocess.PIPE, text=True, start_new_session=True); "
        "print(p.pid, p.stdout.readline().strip(), flush=True); time.sleep(300)")


class OverrunTree(Base):
    """T-15144: SIGTERM ended the check alone. A grandchild in a session of its own lived on and kept the lock."""

    def tree(self):
        """A leader and its child in a session of its own: [[pid, ticks], [pid, ticks]]."""
        proc = subprocess.Popen([sys.executable, "-c", GATE], stdout=subprocess.PIPE, text=True)
        self.addCleanup(proc.stdout.close)
        self.addCleanup(self._end, proc)
        kid = int(proc.stdout.readline())
        self.addCleanup(self.gone, kid, c.proc_ticks(kid))
        return [[proc.pid, c.proc_ticks(proc.pid)], [kid, c.proc_ticks(kid)]]

    @staticmethod
    def gone(pid, ticks):
        if c.proc_ticks(pid) == ticks:
            _REAL_KILL(pid, signal.SIGKILL)

    def test_a_stop_reaches_a_grandchild_in_its_own_session_and_kills_it_when_it_stays(self):
        self.done("check")
        (pid, ticks), (kid, _) = tree = self.tree()
        self.job("check", ran=2400, pid=pid)
        t0 = time.time()
        self.assertEqual(len(self.settled(t0)), 1)
        self.assertEqual(self.kills, [("kill", pid, signal.SIGTERM), ("killpg", kid, signal.SIGTERM)], "parents first, each once")
        self.assertEqual(overrun._load(self.p)[0]["tree"], {f"{pid}:{ticks}": tree})
        self.leader_ends(pid)
        overrun.tick(self.p, now=t0 + 5)
        overrun.tick(self.p, now=t0 + overrun.GRACE_S + 5)  # the leader is gone, its grandchild is not
        self.assertEqual([k for k in self.kills[2:] if k[2]], [("killpg", kid, signal.SIGKILL)])

    def leader_ends(self, pid):
        _REAL_KILL(pid, signal.SIGKILL)
        end = time.time() + 10 * busy_factor()
        while c.proc_ticks(pid) and time.time() < end:
            time.sleep(0.02)

    def test_a_reused_pid_this_process_and_a_job_with_its_own_watch_are_left_alone(self):
        (pid, ticks), (kid, _) = self.tree()
        self.assertEqual(overrun._end([[pid, ticks + 1]], signal.SIGTERM), [])
        self.assertEqual(overrun._end([[os.getpid(), c.proc_ticks(os.getpid())]], signal.SIGTERM), [], "this process")
        self.assertEqual(overrun._end([[os.getppid(), c.proc_ticks(os.getppid())]], signal.SIGTERM), [], "one above it")
        self.assertEqual(self.kills, [])
        self.job("lane verify", pid=kid)  # the verify runner a land starts
        self.job("check", pid=pid, jid="d4e5f6")
        self.assertEqual(overrun._apart(self.p), {kid: True})
        self.assertEqual(overrun._end([[pid, ticks]], signal.SIGTERM, overrun._apart(self.p)), [[pid, ticks]])
        self.assertEqual(self.kills, [("kill", pid, signal.SIGTERM)])

    def test_a_ship_and_the_unregistered_wrapper_that_would_end_it_outlive_their_land(self):
        proc = subprocess.Popen([sys.executable, "-c", LAND], stdout=subprocess.PIPE, text=True)
        self.addCleanup(proc.stdout.close)
        self.addCleanup(self._end, proc)
        wrapper, ship = map(int, proc.stdout.readline().split())
        for pid in (ship, wrapper):
            self.addCleanup(self.gone, pid, c.proc_ticks(pid))
        self.done("lane land")
        self.job("lane land", ran=2400, pid=proc.pid)
        row = os.path.join(recover._dir(self.p), "x-ship.json")
        with open(row, "w") as f:
            json.dump({"kind": "ship", "argv": ["ship"], "pid": ship, "ticks": c.proc_ticks(ship), "boot": recover.boot(),
                       "start": time.time()}, f)
        land = [("kill", proc.pid, signal.SIGTERM)]
        root = [[proc.pid, c.proc_ticks(proc.pid)]]
        ask = lambda: overrun._end(root, signal.SIGTERM, overrun._apart(self.p))
        overrun.stop(self.p, "a1b2c3")
        self.assertEqual(self.kills, land, "the journal names the ship alone")
        os.remove(row)
        self.kills.clear()
        with mock.patch.object(train, "_ship_alive", return_value={"pid": wrapper}):
            ask()
        self.assertEqual(self.kills, land, "no journal row yet: the land ship's marker names the wrapper")
        self.kills.clear()
        note = c.proc_note("detached", wrapper)
        ask()
        self.assertEqual(self.kills, land, "a helper noted at its start")
        c.drop_note(note)
        self.kills.clear()
        ask()
        self.assertEqual({k[1] for k in self.kills}, {proc.pid, wrapper, ship}, "with no sign of either they are its tree")

    def test_a_child_started_detached_is_noted_while_it_runs(self):
        proc = c.reap_later(subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)"], start_new_session=True))
        self.addCleanup(self.gone, proc.pid, c.proc_ticks(proc.pid))
        self.assertEqual(overrun._apart(self.p), {proc.pid: False})
        _REAL_KILL(proc.pid, signal.SIGKILL)
        end = time.time() + 20 * busy_factor()
        while os.listdir(c._notes_dir()) and time.time() < end:
            time.sleep(0.02)
        self.assertEqual(os.listdir(c._notes_dir()), [])

    def test_a_detached_helper_does_not_spare_the_gate_that_started_it(self):
        (pid, ticks), (gate, _) = self.tree()
        table = overrun._procs()
        helper = max(table) + 1
        table[helper] = (gate, helper, helper, 77, b"S", 0)
        with mock.patch.object(overrun, "_procs", return_value=table):
            overrun._end([[pid, ticks]], signal.SIGTERM, {helper: False})
            self.assertEqual(self.kills, [("kill", pid, signal.SIGTERM), ("killpg", gate, signal.SIGTERM)])

    def test_a_group_with_a_member_outside_the_tree_gets_no_group_signal(self):
        table = {10: (1, 10, 10, 5, b"S", 0), 11: (10, 11, 10, 6, b"S", 0), 12: (11, 11, 10, 7, b"S", 0),
                 13: (10, 13, 10, 8, b"S", 0), 14: (os.getpid(), 13, 10, 9, b"S", 0), os.getpid(): (13, 13, 10, 1, b"S", 0)}
        with mock.patch.object(overrun, "_procs", return_value=table), \
                mock.patch.object(c, "proc_ticks", side_effect=lambda pid: table[pid][3]), \
                mock.patch.object(overrun.killsafe, "_owner_is_us", return_value=True):
            overrun._end([[11, 6]], signal.SIGTERM)
            self.assertEqual(self.kills, [("killpg", 11, signal.SIGTERM)], "one signal for a whole group")
            self.kills.clear()
            self.assertEqual(overrun._tree(table, {13: 8}, {os.getpid(), 13}), [])

    def test_sampo_jobs_stop_ends_the_named_job_and_its_tree(self):
        (pid, _), (kid, _) = self.tree()
        self.job("check", ran=2400, pid=pid)
        r = self.fm("jobs", "stop", "nope", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.kills, [])
        overrun.stop(self.p, "a1b2c3")
        self.assertEqual(self.kills, [("kill", pid, signal.SIGTERM), ("killpg", kid, signal.SIGTERM)])
        self.assertEqual(overrun._load(self.p)[0]["term"].keys(), {f"{pid}:{c.proc_ticks(pid)}"})
        (row,) = [r for r in (jobsreg._read(f) for f in jobsreg._files(self.p)) if r]
        self.assertEqual(row["result"], "stopped by hand")


class OverrunVerifyQueue(Base):
    def record(self, sha, state="pending", age=30 * H, n=1):
        d = os.path.join(self.p.dir, "postmerge")
        os.makedirs(d, exist_ok=True)
        at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - age))
        # written as the runner writes them (a rename): the folder's mtime, which queue() caches on, moves with each change
        c.write_atomic(os.path.join(d, f"{sha}.json"), json.dumps({"sha": sha, "task": "T-1", "n": n, "state": state, "at": at}))

    def runner(self, fresh=True):
        pid, ticks = self.child()
        with open(os.path.join(self.p.dir, "postmerge", ".runner"), "w") as f:
            json.dump({"pid": pid, "ticks": ticks, "t": time.time() if fresh else 0}, f)
        return pid

    def green(self, ago):
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - ago))
        c.log_event(self.p, "pm_done", task="T-1", data={"sha": "a" * 12, "outcome": "green", "why": ""}, ts=ts)

    def span(self, t0, seconds, step=1200, yield_by=0.0, sha="a" * 40):
        """Tick across (t0, t0 + seconds] at the watcher's own pace. Unwatched time (a tick gap past GAP_S: a machine
        suspend, a clock jump) adds no stall, so a window is crossed with many ticks, not one jump (T-10744). With
        `yield_by` each look first grows the record's yield sum by it: a runner waiting out a ship (ship_yield polls
        every SHIP_YIELD_POLL seconds and the sum runs to ship_life, longer than STALL_S; T-6169 saw 3-9 h sleeps)."""
        outs = []
        t = t0
        while True:
            t = min(t + step, t0 + seconds)
            if yield_by:
                d = os.path.join(self.p.dir, "postmerge")
                with open(os.path.join(d, f"{sha}.json")) as f:
                    r = json.load(f)
                r["yielded"] = round(float(r.get("yielded") or 0.0) + yield_by, 3)
                c.write_atomic(os.path.join(d, f"{sha}.json"), json.dumps(r))
            outs.append(overrun.tick(self.p, now=t))
            if t >= t0 + seconds:
                return outs

    def test_pending_records_and_no_green_for_a_day_stop_the_runner_with_no_typical(self):
        self.record("a" * 40)
        self.record("b" * 40, n=2)
        self.green(25 * H)
        pid = self.runner()
        t0 = time.time()
        self.assertEqual(overrun.tick(self.p, now=t0), [], "the first look only takes the runner's baseline")
        stops = [s for o in self.span(t0, overrun.STALL_S + 1) for s in o]  # T-10744: stopped once it has not moved for STALL_S
        self.assertEqual(len(stops), 1)
        s = stops[0]
        self.assertEqual(s["kind"], "verify queue")
        self.assertIn(("kill", pid, signal.SIGTERM), self.kills)
        (row,) = self.rows("job_overrun")
        self.assertEqual(row["data"]["kind"], "verify queue")
        self.assertRegex(row["data"]["why"], r"2 .*pending|2 record")

    def test_verify_runner_that_works_is_not_stalled_while_its_record_stands_still(self):  # T-16041: a full suite took over 3 h
        self.record("a" * 40)
        pid, real, spent = self.runner(), overrun._procs, [0]

        def working():
            table = real()
            spent[0] += 60 * os.sysconf("SC_CLK_TCK")  # a minute of CPU since the last look
            if pid in table:
                table[pid] = (*table[pid][:5], table[pid][5] + spent[0])
            return table
        t0 = time.time()
        with mock.patch.object(overrun, "_procs", working):
            overrun.tick(self.p, now=t0)
            self.assertFalse([s for o in self.span(t0, 3 * overrun.STALL_S) for s in o])
        self.assertEqual(self.terms(), [])
        stops = [s for o in self.span(t0 + 3 * overrun.STALL_S, overrun.STALL_S + 1) for s in o]
        self.assertEqual([s["pid"] for s in stops], [pid], "one that uses no CPU for STALL_S is stopped as before")

    def test_looks_seconds_apart_add_up_the_runners_work_and_an_entry_of_the_old_code_starts_over(self):  # T-16041
        pm, run = {"sha": "a", "pid": 7, "settled": 1, "yielded": 0}, (7, 70)
        tick, old = os.sysconf("SC_CLK_TCK"), {"key": [7, 70, "a", 7, 1, 0], "last": 0.0, "stall": overrun.STALL_S - 5}
        for share, still in ((0.05, False), (0.005, True)):  # of a CPU: a slow worker, a loop that only polls
            st = {"queue_seen": dict(old)}
            with self.subTest(share=share), mock.patch.object(overrun, "_procs") as procs:
                for n in range(1, overrun.STALL_S // 10 + 3):
                    procs.return_value = {7: (1, 7, 7, 70, b"S", int(share * 10 * n * tick))}
                    got = overrun._stalled(st, pm, 10.0 * n, run)
                    self.assertFalse(got and n < overrun.STALL_S // 10 - 6, "the old entry's stall is not taken over")
                self.assertEqual(got, still)
                self.assertLess(procs.call_count, overrun.STALL_S // overrun.QUEUE_SCAN_S + 3, "one pass over /proc a minute")

    def test_an_idle_stretch_raises_no_bar_for_the_work_after_it(self):  # T-16041: three hours behind a lock, then slow work
        pm, run, tick = {"sha": "a", "pid": 7, "settled": 1, "yielded": 0}, (7, 70), os.sysconf("SC_CLK_TCK")
        st, idle = {}, 3 * H
        with mock.patch.object(overrun, "_procs") as procs:
            for t in range(0, int(idle + 3 * H), 60):
                procs.return_value = {7: (1, 7, 7, 70, b"S", int(0.05 * max(0, t - idle) * tick))}
                self.assertFalse(overrun._stalled(st, pm, 1000.0 + t, run), t)

    def test_backlog_age_is_neither_worker_runtime_nor_time_stalled(self):
        self.record("a" * 40)
        self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        (stop,) = [s for tick in self.span(t0, overrun.STALL_S + 1) for s in tick]
        data = self.rows("job_overrun")[-1]["data"]
        for event in (stop, data):
            self.assertAlmostEqual(event["queue_age_s"], 30 * H + overrun.STALL_S, delta=5)
            self.assertEqual(event["observed_stall_s"], overrun.STALL_S)
            self.assertIsNone(event.get("elapsed"))
        (brief,) = c.load_briefs(self.p)
        self.assertNotIn("queue ran", brief.section("Raw request"))
        self.assertIn("no progress", brief.section("Raw request"))

    def test_suspended_queue_owner_does_not_accumulate_stall_time(self):
        self.record("a" * 40)
        pid = self.runner()
        now = time.time()
        with mock.patch.object(overrun, "_suspended", return_value=True), \
                mock.patch.object(overrun, "_stalled", wraps=overrun._stalled) as stalled:
            self.assertEqual(overrun.tick(self.p, now=now), [])
            self.assertEqual(overrun._load(self.p)[0].get("queue_look"), now)
            self.assertFalse(any(t for t in self.span(now, overrun.STALL_S + 1)))
            stalled.assert_not_called()
            self.assertFalse(self.terms())
        self.assertEqual(overrun.tick(self.p, now=now + overrun.STALL_S + 61), [])
        self.assertEqual([s["pid"] for t in self.span(now + overrun.STALL_S + 61, overrun.STALL_S + 1)
                          for s in t], [pid])

    def test_registered_verify_runner_is_judged_once_on_observed_progress(self):
        self.record("a" * 40)
        pid = self.runner()
        self.done("lane verify")
        self.job("lane verify", pid=pid, ran=2400)
        t0 = time.time()
        self.assertEqual(overrun.tick(self.p, now=t0), [], "registration cannot bypass queue progress checks")
        self.assertEqual(self.terms(), [])
        stops = [s for tick in self.span(t0, overrun.STALL_S + 1) for s in tick]
        self.assertEqual([s["kind"] for s in stops], ["verify queue"])
        self.assertAlmostEqual(stops[0]["elapsed"], 2400 + overrun.STALL_S, delta=5)
        self.assertGreater(stops[0]["queue_age_s"], stops[0]["elapsed"])
        self.assertEqual(self.terms(), [("kill", pid, signal.SIGTERM)])

    def test_registered_runner_can_stall_before_the_queue_grows_old(self):
        self.record("a" * 40, age=H)
        pid = self.runner()
        self.done("lane verify")
        self.job("lane verify", pid=pid, ran=2400)
        t0 = time.time()
        self.assertEqual(overrun.tick(self.p, now=t0), [])
        stops = [s for tick in self.span(t0, overrun.STALL_S + 1) for s in tick]
        self.assertEqual([s["kind"] for s in stops], ["lane verify"])
        self.assertEqual(self.terms(), [("kill", pid, signal.SIGTERM)])

    def test_registered_runner_progress_inside_the_last_scan_interval_prevents_a_stop(self):
        self.record("a" * 40, age=H)
        pid = self.runner()
        self.done("lane verify")
        self.job("lane verify", pid=pid, ran=2400)
        t0 = time.time()
        self.assertEqual(overrun.tick(self.p, now=t0), [])
        self.span(t0, overrun.STALL_S - 1200)
        # A new pending record refreshes the scan but does not itself prove progress.
        self.record("b" * 40, age=H, n=2)
        self.assertEqual(overrun.tick(self.p, now=t0 + overrun.STALL_S - 2), [])
        self.record("b" * 40, state="green", age=H, n=2)
        self.assertEqual(overrun.tick(self.p, now=t0 + overrun.STALL_S + 1), [])
        self.assertEqual(self.terms(), [])
        self.assertEqual(self.rows("job_overrun"), [])

    def test_final_confirmation_detects_progress_even_when_the_directory_timestamp_repeats(self):
        self.record("a" * 40)
        self.record("b" * 40, n=2)
        self.runner()
        t0 = time.time()
        self.assertEqual(overrun.tick(self.p, now=t0), [])
        self.span(t0, overrun.STALL_S - 1200)
        directory = os.path.join(self.p.dir, "postmerge")
        before = os.stat(directory)
        self.record("b" * 40, state="green", n=2)
        # Two renames within one filesystem timestamp tick look identical to the ordinary scan.
        os.utime(directory, ns=(before.st_atime_ns, before.st_mtime_ns))
        self.assertEqual(overrun.tick(self.p, now=t0 + overrun.STALL_S + 1), [])
        self.assertEqual(self.terms(), [])
        self.assertEqual(self.rows("job_overrun"), [])

    def test_a_runner_that_settled_its_last_record_is_not_stopped_on_its_total_runtime(self):
        # T-14694, 2026-12-19: a verifier ran 63 min, settled its last record and was stopped 8 s later, against a
        # "typical" of 92 s that came from short passes. With nothing pending it keeps its own progress window
        self.record("a" * 40, state="running")
        pid = self.runner()
        self.done("lane verify")
        self.job("lane verify", pid=pid, ran=2400)
        t0 = time.time()
        self.assertEqual(overrun.tick(self.p, now=t0), [])
        self.record("a" * 40, state="conflict")
        self.assertEqual(overrun.tick(self.p, now=t0 + 90), [], "settling a record is progress")
        self.assertEqual(self.terms(), [])
        stops = [s for tick in self.span(t0 + 90, overrun.STALL_S + 1) for s in tick]
        self.assertEqual([s["kind"] for s in stops], ["lane verify"], "one that then hangs is still stopped")
        self.assertEqual(self.terms(), [("kill", pid, signal.SIGTERM)])

    def test_an_independent_verify_job_keeps_its_own_runtime_limit(self):
        self.record("a" * 40)
        self.runner()
        self.done("lane verify")
        job = self.job("lane verify", ran=2400)
        self.assertEqual([s["pid"] for s in self.settled()], [job["pid"]])
        self.assertEqual(self.terms(), [("kill", job["pid"], signal.SIGTERM)])

    def test_a_queue_with_no_runner_is_named_not_stopped(self):
        self.record("a" * 40)
        (s,) = overrun.tick(self.p)
        self.assertFalse(s["stopped"])
        self.assertAlmostEqual(s["queue_age_s"], 30 * H, delta=5)
        self.assertIsNone(s.get("observed_stall_s"))
        self.assertIsNone(s.get("elapsed"))
        self.assertEqual(self.kills, [])
        self.assertEqual(len(self.rows("job_overrun")), 1)

    def test_an_empty_queue_is_quiet(self):
        self.record("a" * 40, state="green")  # every record settled: nothing waits
        self.runner()
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_a_fresh_green_is_quiet(self):
        self.record("a" * 40)
        self.green(2 * H)
        self.runner()
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_a_young_queue_is_quiet(self):
        self.record("a" * 40, age=2 * H)  # nothing has waited a day: an idle project's newest green is old, its queue is not
        self.runner()
        self.assertEqual(overrun.tick(self.p), [])
        self.assertEqual(self.kills, [])

    def test_a_queue_is_stopped_once_an_hour(self):
        self.record("a" * 40)
        pid = self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        # T-10744: the window is crossed at the watcher's pace (a gap past GAP_S watched nothing), not in one jump
        self.assertEqual(len([s for o in self.span(t0, overrun.STALL_S + 1) for s in o]), 1)
        self.assertEqual(overrun.tick(self.p, now=t0 + overrun.STALL_S + 600), [], "a respawned runner is not killed in a loop")
        self.assertEqual(len(self.terms()), 1)
        self.assertEqual([k[1] for k in self.terms()], [pid])

    def test_a_runner_short_of_the_stall_window_is_left_alone(self):  # T-10744: a 3.5 h suite is no stall
        self.record("a" * 40, state="running")
        self.green(25 * H)
        self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        self.assertEqual([s for o in self.span(t0, overrun.STALL_S - 60) for s in o], [],
                         "watched time short of STALL_S: a 3.5 h suite is no stall")
        self.assertEqual(self.kills, [])

    def test_a_runner_that_settles_records_is_not_stopped_however_old_the_queue(self):  # T-10744: 1228 pending, each verified
        self.record("a" * 40)
        self.record("b" * 40, n=2)
        self.green(25 * H)
        self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        self.record("b" * 40, state="green")  # one judged: the runner moved
        outs = self.span(t0 + 2 * H, overrun.STALL_S + 1 - 2 * H)  # the window restarts at the move
        self.assertEqual(sum(len(o) for o in outs), 0, "two hours of watched stillness after the move: not stalled")
        self.assertEqual(self.kills, [])
        self.assertEqual(self.rows("job_overrun"), [])

    def test_a_hand_edited_baseline_restarts_the_window_instead_of_stopping_at_once(self):  # T-10744 review
        self.record("a" * 40)
        self.green(25 * H)
        self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        path = os.path.join(self.p.dir, "overrun.json")
        with open(path) as f:
            st = json.load(f)
        st["queue_seen"]["last"] = "soon"  # not a time: the window starts over
        with open(path, "w") as f:
            json.dump(st, f)
        self.assertEqual(overrun.tick(self.p, now=t0 + overrun.STALL_S + 1), [])
        self.assertEqual(self.kills, [])

    def test_a_replaced_runner_on_the_same_record_starts_its_own_window(self):  # T-10744 review: the key carries the pid
        p1, t1 = self.child()
        c.write_atomic(os.path.join(self.p.dir, "postmerge", "a" * 40 + ".json"), json.dumps(
            {"sha": "a" * 40, "task": "T-1", "n": 1, "state": "running", "pid": p1,
             "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 30 * H))}))
        self.green(25 * H)
        with open(os.path.join(self.p.dir, "postmerge", ".runner"), "w") as f:
            json.dump({"pid": p1, "ticks": t1, "t": time.time()}, f)
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        p2, t2 = self.child()  # the old runner is replaced; the record is still running, nothing settled
        c.write_atomic(os.path.join(self.p.dir, "postmerge", "a" * 40 + ".json"), json.dumps(
            {"sha": "a" * 40, "task": "T-1", "n": 1, "state": "running", "pid": p2,
             "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 30 * H))}))
        with open(os.path.join(self.p.dir, "postmerge", ".runner"), "w") as f:
            json.dump({"pid": p2, "ticks": t2, "t": time.time()}, f)
        self.assertEqual(overrun.tick(self.p, now=t0 + overrun.STALL_S + 1), [],
                         "the replacement's window starts at its first sight, not the old runner's")
        self.assertEqual(self.kills, [])

    def test_replacement_claim_cannot_inherit_stall_time_from_pending_records(self):
        self.record("a" * 40)  # a pending row has no pid; the claim changed first
        self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        self.span(t0, overrun.STALL_S - 600)
        self.runner()
        self.assertEqual(overrun.tick(self.p, now=t0 + overrun.STALL_S + 1), [])
        self.assertEqual(self.kills, [])

    def test_a_long_gap_at_the_end_of_a_window_cannot_trigger_a_stop(self):
        self.record("a" * 40)
        self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        self.span(t0, overrun.STALL_S - 600)
        self.assertEqual(overrun.tick(self.p, now=t0 + 2 * overrun.STALL_S), [])
        self.assertEqual(self.kills, [])

    def test_a_runner_that_moves_on_to_another_record_is_not_stopped(self):
        self.record("c" * 40, state="running")
        self.record("a" * 40)
        self.green(25 * H)
        self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        self.record("c" * 40, state="green")
        self.record("d" * 40, state="running")  # the next record: it moved
        t_mid = t0 + 2 * H
        overrun.tick(self.p, now=t_mid)
        self.assertEqual(overrun.tick(self.p, now=t0 + overrun.STALL_S + 1), [])
        self.assertEqual(self.kills, [])

    def test_a_runner_yielding_to_a_ship_past_the_stall_window_is_not_stopped(self):  # T-10744 review
        self.record("a" * 40)
        self.green(25 * H)
        self.runner()
        t0 = time.time()
        self.assertEqual(overrun.tick(self.p, now=t0), [], "the first look only takes the runner's baseline")
        outs = self.span(t0, overrun.STALL_S + 1, yield_by=300.0)
        self.assertEqual(sum(len(o) for o in outs), 0,
                         "the ship holds the slots: the record's yield sum grows, a wait of up to ship_life is progress")
        self.assertEqual(self.kills, [])
        self.assertEqual(self.rows("job_overrun"), [])

    def test_a_frozen_yield_sum_is_no_progress_and_stops_the_runner(self):  # T-10744 review: the exemption needs movement
        d = os.path.join(self.p.dir, "postmerge")
        self.record("a" * 40)
        with open(os.path.join(d, "a" * 40 + ".json")) as f:
            r = json.load(f)
        r["yielded"] = 3600.0  # a unit yielded an hour to a ship and then hung: the sum sits still
        c.write_atomic(os.path.join(d, "a" * 40 + ".json"), json.dumps(r))
        self.green(25 * H)
        pid = self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        outs = self.span(t0, overrun.STALL_S + 1)
        self.assertEqual(sum(len(o) for o in outs), 1, "a yield sum that stopped growing is no progress")
        self.assertIn(("kill", pid, signal.SIGTERM), self.kills)

    def test_an_unwatched_gap_is_no_stall_a_suspend_or_a_clock_jump(self):  # T-10744 review
        self.record("a" * 40)
        self.green(25 * H)
        pid = self.runner()
        t0 = time.time()
        overrun.tick(self.p, now=t0)
        self.assertEqual(overrun.tick(self.p, now=t0 + overrun.STALL_S + 3600), [],
                         "a gap past GAP_S breaks the stall window")
        self.assertEqual(self.kills, [])
        outs = self.span(t0 + overrun.STALL_S + 3600, overrun.STALL_S + 1)
        self.assertEqual(sum(len(o) for o in outs), 1, "watched time still ends it: STALL_S of stillness stops the runner")
        self.assertEqual(len(self.terms()), 1)
        self.assertEqual([k[1] for k in self.terms()], [pid])

    def test_a_moving_runner_the_tick_cannot_stop_is_left_alone_not_named_each_hour(self):  # T-10744 review
        self.record("a" * 40)
        self.record("b" * 40, n=2)
        self.green(25 * H)
        with open(os.path.join(self.p.dir, "postmerge", ".runner"), "w") as f:
            json.dump({"pid": os.getpid(), "ticks": 1, "t": time.time()}, f)  # the tick ran inside the runner's tree: _ours refuses it
        t0 = time.time()
        self.assertEqual(overrun.tick(self.p, now=t0), [], "a claimed runner that moves is progress, killable or not")
        self.record("b" * 40, state="green")  # it settled one
        outs = self.span(t0, 2 * 3600)
        self.assertEqual(sum(len(o) for o in outs), 0, "moving: nothing is named, no FIX each cooldown")
        self.assertEqual(self.rows("job_overrun"), [])


class OverrunTask(Base):
    def stop_one(self, label="lane verify", jid="a1b2c3", ran=2400):
        self.done(label, (600, 600, 600))
        st, raw = overrun._load(self.p)  # the typicals are cached 10 min: a kind that just got its rows is read again
        st.pop("typ", None)
        overrun._save(self.p, st, raw)
        self.job(label, ran=ran, jid=jid)
        (s,) = self.settled()
        return s

    def captures(self):
        return [b for b in c.load_briefs(self.p) if b.meta.get("trigger") == "overrun"]

    def test_one_stop_files_exactly_one_urgent_fix_naming_kind_elapsed_typical_and_sha(self):
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, capture_output=True, text=True).stdout.strip()
        self.stop_one()
        (b,) = self.captures()
        self.assertEqual((b.type, b.meta.get("priority")), ("FIX", "urgent"))
        text = b.section("Raw request")
        self.assertIn("lane verify", text)
        self.assertRegex(text, r"40 min|0\.7 h|2400 s|2,400")
        self.assertRegex(text, r"typical 10 min|typical 600 s")
        self.assertIn(head[:12], text)

    def test_a_repeat_of_the_same_kind_joins_it(self):
        self.stop_one()
        (first,) = self.captures()
        self.stop_one(jid="d4e5f6")
        (b,) = self.captures()
        self.assertEqual(b.id, first.id)
        self.assertIn("again", b.section("Log"))
        self.assertEqual(len(self.terms()), 2, "the second overrun is stopped all the same")

    def test_another_kind_files_its_own(self):
        self.stop_one()
        self.stop_one("check", jid="d4e5f6")
        self.assertEqual(len(self.captures()), 2)

    def test_a_third_stop_in_a_day_only_raises_it(self):
        self.stop_one()
        self.stop_one(jid="d4e5f6")
        (b,) = self.captures()
        log2 = b.section("Log")
        self.stop_one(jid="778899")
        (b,) = self.captures()
        self.assertEqual(len(self.captures()), 1)
        self.assertEqual(b.meta.get("priority"), "urgent")
        self.assertIn("raised", b.section("Log"))
        self.assertNotEqual(b.section("Log"), log2)
        self.assertEqual(len(self.terms()), 3)

    def test_the_next_line_says_it(self):
        self.assertIn(selfcheck.overrun_line, selfcheck.LIVE)
        self.assertIsNone(selfcheck.overrun_line(self.p, [], time.time()))
        self.stop_one()
        hit = selfcheck.overrun_line(self.p, [], time.time())
        self.assertIn("lane verify", hit)
        self.assertRegex(hit, r"stopped")
        self.assertTrue(hit.tell)
        (b,) = self.captures()
        self.assertIn(b.id, hit)
        self.assertIsNone(selfcheck.overrun_line(self.p, [], time.time() + 7 * H), "a day-old stop is told")

    def test_a_filing_that_fails_still_stops_and_logs_the_job(self):
        self.done("lane verify")
        e = self.job("lane verify", ran=2 * H)
        with mock.patch("sampo.eco.capture_once", side_effect=RuntimeError("no inbox")):
            (s,) = self.settled()
        self.assertIn(("kill", e["pid"], signal.SIGTERM), self.kills)
        self.assertEqual(len(self.rows("job_overrun")), 1)
        self.assertIsNone(s.get("task"))


class OverrunCost(Base):
    def test_the_tick_reads_rows_and_files_only_and_costs_under_50_ms(self):
        ledger = os.path.join(self.p.dir, "ledger.jsonl")
        now = time.time()
        with open(ledger, "a") as f:
            for i in range(5000):
                ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - 5000 + i))
                ev = ("job_done", "check_run", "evidence", "capture")[i % 4]
                data = {"kind": "lane verify", "s": 600, "ok": True} if ev == "job_done" else {"s": 90}
                f.write(json.dumps({"ts": ts, "event": ev, "task": "T-1", "data": data}) + "\n")
        for i in range(100):  # 100 registry rows: most ended, some another boot's
            e = {"kind": "manual", "id": f"{i:06x}", "name": f"sampo check", "why": "x", "argv": [], "pid": 999999 - i,
                 "boot": "old", "start": now - 7 * H, "end": now - 6 * H if i % 2 else None, "result": "exit 0"}
            os.makedirs(recover._dir(self.p), exist_ok=True)
            with open(os.path.join(recover._dir(self.p), f"manual-{i:06x}.json"), "w") as f:
                json.dump(e, f)
        self.job("lane verify", ran=1500, jid="ffffff")  # past 10 min: the typical is read; 2.5x of it, so nothing stops
        c.ledger_events(self.p, ["job_done"])  # the ledger's kind index is every reader's, built by the first one: not this tick's
        with mock.patch("subprocess.Popen", side_effect=AssertionError("a tick starts no process")), \
                mock.patch("subprocess.run", side_effect=AssertionError("a tick starts no process")):
            t0 = time.process_time()  # CPU time: a busy host's wait for a slot is no cost of the tick. The cold tick: the ledger read,
            self.assertEqual(overrun.tick(self.p), [])  # the registry scan and the typicals all happen in it
            first = time.process_time() - t0
            t0 = time.process_time()
            self.assertEqual(overrun.tick(self.p), [])  # the next one reads the cached typicals
            warm = time.process_time() - t0
        self.assertLess(first, 0.05, f"a tick took {first * 1000:.1f} ms")
        self.assertLess(warm, first + 0.005)
        self.assertEqual(self.kills, [])

    def test_the_first_tick_of_a_cold_hook_is_cheap_too(self):
        self.job("lane verify", ran=60)  # under 10 min: no ledger read at all
        t0 = time.process_time()
        self.assertEqual(overrun.tick(self.p), [])
        spent = time.process_time() - t0
        self.assertLess(spent, 0.05, f"a quiet tick took {spent * 1000:.1f} ms")


class RunningPhase(unittest.TestCase):  # T-14564: a stopped job's row names the command it was in, read before the signal
    def test_running_names_the_leaf_of_the_newest_child_chain_and_is_empty_for_no_process(self):
        job = subprocess.Popen(["sh", "-c", "sleep 30"])
        self.addCleanup(lambda: (job.kill(), job.wait()))
        time.sleep(0.2)  # the shell has forked its sleep (or exec'd it) before the read
        self.assertIn("sleep 30", overrun._running(job.pid))
        self.assertEqual(overrun._running(999999999), "", "no such process: nothing to name")


class RealTree(unittest.TestCase):  # T-15144: with real signals, for Base only records them
    def test_the_leader_and_a_grandchild_in_its_own_session_both_end(self):
        proc = subprocess.Popen([sys.executable, "-c", GATE], stdout=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (proc.kill(), proc.wait(), proc.stdout.close()))
        kid = int(proc.stdout.readline())
        ticks = c.proc_ticks(kid)
        self.addCleanup(OverrunTree.gone, kid, ticks)
        overrun._end([[proc.pid, c.proc_ticks(proc.pid)]], signal.SIGTERM)
        self.assertEqual(proc.wait(20 * busy_factor()), -signal.SIGTERM)
        end = time.time() + 20 * busy_factor()
        while c.proc_ticks(kid) == ticks and time.time() < end:
            time.sleep(0.02)
        self.assertNotEqual(c.proc_ticks(kid), ticks, "the grandchild outlived the stop")


if __name__ == "__main__":
    unittest.main()
