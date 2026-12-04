"""T-10624: nothing watched Sampo's own detached jobs for overrunning (2026-12-03: the post-merge verify runner ran 7 h,
its full suite 3.5 h, 784 records pending, the newest green 12 days old). overrun.tick stops a registered job that runs
past 3x its typical (the ledger's job_done rows) and 10 minutes over, a verify queue with no green for 24 h, logs why,
files one urgent FIX and says it in the drive's Next line. It reads ledger rows, the registry and the records only."""
import json
import os
import signal
import subprocess
import sys
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import hooks, jobsreg, overrun, recover, selfcheck

H = 3600
_REAL_KILL = os.kill  # taken at import, before a test mocks it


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


class OverrunStop(Base):
    def test_a_job_past_3x_typical_and_10_min_over_is_stopped_by_pid_and_start_time(self):
        self.done("lane verify")
        e = self.job("lane verify", ran=2400)  # 4x its 600 s typical, 1800 s over
        stops = overrun.tick(self.p)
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
        self.assertEqual([s["kind"] for s in overrun.tick(self.p)], ["ship"])
        self.assertIn(("kill", pid, signal.SIGTERM), self.kills)

    def test_one_job_in_the_registry_and_the_journal_is_stopped_once(self):
        self.done("lane land")
        e = self.job("lane land", ran=2 * H)
        with open(os.path.join(recover._dir(self.p), "x-land.json"), "w") as f:
            json.dump({"kind": "land", "argv": ["lane", "land"], "cwd": self.repo, "pid": e["pid"], "ticks": e["ticks"],
                       "boot": recover.boot(), "project": self.p.slug, "start": e["start"]}, f)
        self.assertEqual(len(overrun.tick(self.p)), 1)
        self.assertEqual(len(self.terms()), 1)

    def test_a_stopped_job_is_not_stopped_again_and_a_survivor_is_killed(self):
        self.done("lane verify")
        e = self.job("lane verify", ran=2 * H)
        t0 = time.time()
        self.assertEqual(len(overrun.tick(self.p, now=t0)), 1)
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


class OverrunVerifyQueue(Base):
    def record(self, sha, state="pending", age=30 * H, n=1):
        d = os.path.join(self.p.dir, "postmerge")
        os.makedirs(d, exist_ok=True)
        at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - age))
        with open(os.path.join(d, f"{sha}.json"), "w") as f:
            json.dump({"sha": sha, "task": "T-1", "n": n, "state": state, "at": at}, f)

    def runner(self, fresh=True):
        pid, ticks = self.child()
        with open(os.path.join(self.p.dir, "postmerge", ".runner"), "w") as f:
            json.dump({"pid": pid, "ticks": ticks, "t": time.time() if fresh else 0}, f)
        return pid

    def green(self, ago):
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - ago))
        c.log_event(self.p, "pm_done", task="T-1", data={"sha": "a" * 12, "outcome": "green", "why": ""}, ts=ts)

    def test_pending_records_and_no_green_for_a_day_stop_the_runner_with_no_typical(self):
        self.record("a" * 40)
        self.record("b" * 40, n=2)
        self.green(25 * H)
        pid = self.runner()
        (s,) = overrun.tick(self.p)
        self.assertEqual(s["kind"], "verify queue")
        self.assertIn(("kill", pid, signal.SIGTERM), self.kills)
        (row,) = self.rows("job_overrun")
        self.assertEqual(row["data"]["kind"], "verify queue")
        self.assertRegex(row["data"]["why"], r"2 .*pending|2 record")

    def test_a_queue_with_no_runner_is_named_not_stopped(self):
        self.record("a" * 40)
        (s,) = overrun.tick(self.p)
        self.assertFalse(s["stopped"])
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
        self.assertEqual(len(overrun.tick(self.p, now=t0)), 1)
        self.assertEqual(overrun.tick(self.p, now=t0 + 600), [], "a respawned runner is not killed in a loop")
        self.assertEqual(len(self.terms()), 1)
        self.assertEqual([k[1] for k in self.terms()], [pid])


class OverrunTask(Base):
    def stop_one(self, label="lane verify", jid="a1b2c3", ran=2400):
        self.done(label, (600, 600, 600))
        st, raw = overrun._load(self.p)  # the typicals are cached 10 min: a kind that just got its rows is read again
        st.pop("typ", None)
        overrun._save(self.p, st, raw)
        self.job(label, ran=ran, jid=jid)
        (s,) = overrun.tick(self.p)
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
            (s,) = overrun.tick(self.p)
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


if __name__ == "__main__":
    unittest.main()
