"""T-10780: why lanes land one at a time. Four measured causes, one class each: judge lanes that arrive one by one while a
land runs each took a train of their own and restarted the land (JudgeWindow, JudgeWindowCarry); a close re-ran the
criteria the train had judged on the same code (CloseReuse); the closes ran one at a time (CloseParallel); and a ship's
wait for the bench lock was a bare flock that the land's next train won again (BenchFair). Fakes for the clock, the nap
and the closes: no real load, no real sleep."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on the path)
from helpers import ForemanTestCase
from test_express_lane import ExpressBase
from test_lane_land import CLEAN_CMD  # noqa: F401

import test_close_step_times as base
from sampo import cli
from sampo import core as c
from sampo import train

JUDGES = ("plugin/lib/sampo/train.py", "plugin/lib/sampo/lanes.py", "plugin/lib/sampo/bisecthunk.py")
WHEN = "2026-01-01T00:00:00"


class WindowBase(ExpressBase):
    """A live land run in this process, on a fake clock: lanes are accepted while it runs (`script`: (fake seconds,
    callback) pairs, run by the fake nap and after each train), and the trains it took are recorded."""

    def setUp(self):
        super().setUp()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        self.p = c.find_project(self.repo)
        self.fm("lane", "mode", "live")
        self.clock, self.script, self.trained, self.n = [10000.0], [], [], 0
        self.changed = []

    def accept(self, name, text="x = 1\n"):
        """A finished lane, accepted now: it joins the running land through --first (as `sampo lane accept` queues it)."""
        self.n += 1
        tid = self.lane(50 + self.n, name, text=text, when=WHEN)
        self.audited(tid)
        self.returned(tid, f"Lane {tid}")
        train.first_ids(self.p, [tid])
        return tid

    def due(self):
        while self.script and self.script[0][0] <= self.clock[0]:
            self.script.pop(0)[1]()

    def nap(self, s):
        self.clock[0] += max(s, 1) * 10  # 10 times what was asked: the window is crossed in a few naps
        self.due()

    def land(self, window, after=None, changed=False):
        """The land's result; `after`: {train number: callback} run when that train ends (a lane accepted meanwhile)."""
        real = train.train

        def trained(p, main, ids, *a, **k):
            self.trained.append(sorted(ids))
            got = real(p, main, ids, *a, **k)
            (after or {}).get(len(self.trained), lambda: None)()
            self.due()
            return got
        err = io.StringIO()
        env = {"SAMPO_JUDGE_WINDOW_S": str(window)}
        with mock.patch.dict(os.environ, env), mock.patch.object(train, "train", trained), \
                mock.patch.object(train, "_now", lambda: self.clock[0]), mock.patch.object(train, "_nap", self.nap), \
                mock.patch.object(train, "_close", lambda p, main, tid, *a, **k: ("", f"{tid} closed")), \
                mock.patch.object(train.CodeWatch, "changed", lambda s: changed), \
                mock.patch.object(sys, "stderr", err), self.in_project():
            got = train.land(self.p, self.repo)
        self.err = err.getvalue()
        return got

    def ready_lane(self, n, name, text="x = 1\n"):
        tid = self.lane(n, name, text=text, when=WHEN)
        self.audited(tid)
        self.returned(tid, f"Lane {tid}")
        return tid


class JudgeWindow(WindowBase):
    """T-10780: judge lanes ready one at a time inside the window train together in one train; window 0: each alone."""

    def trickle(self, window):
        o1 = self.ready_lane(1, "1.txt")
        box = {}

        def j1():
            box["j1"] = self.accept(JUDGES[0])
            self.script += [(self.clock[0] + 100, lambda: box.update(o2=self.accept("2.txt"))),
                            (self.clock[0] + 200, lambda: box.update(j2=self.accept(JUDGES[1])))]
        after = {1: j1}
        if not window:  # no nap happens with the window shut: the rest arrive when the second train ends
            after[2] = lambda: [self.script.pop(0)[1]() for _ in list(self.script)]
        got = self.land(window, after)
        return o1, box, got

    def test_judge_lanes_ready_inside_the_window_train_together_in_one_train(self):
        o1, box, got = self.trickle(300)
        self.assertEqual(self.trained, [[o1], [box["o2"]], sorted([box["j1"], box["j2"]])], self.err)
        self.assertEqual(sorted(got["landed"]), sorted([o1, box["o2"], box["j1"], box["j2"]]), got)
        self.assertIn("collecting such lanes", self.err)

    def test_with_the_window_at_zero_each_judge_lane_trains_alone_as_before(self):
        o1, box, got = self.trickle(0)
        self.assertEqual(self.trained[:2], [[o1], [box["j1"]]], self.err)
        self.assertNotIn("collecting such lanes", self.err)
        self.assertEqual([t for t in self.trained if box["j2"] in t], [[box["j2"]]], "alone")

    def test_the_ordinary_lanes_train_while_the_window_is_open_and_the_land_waits_when_only_judges_are_left(self):
        o1, box, got = self.trickle(300)
        self.assertLess(self.trained.index([box["o2"]]), self.trained.index(sorted([box["j1"], box["j2"]])),
                        "the ordinary lane did not wait for the window")

    def test_the_lands_own_queue_at_its_start_is_due_at_once(self):
        j = self.ready_lane(1, JUDGES[0])
        o = self.ready_lane(2, "2.txt")
        got = self.land(300)
        self.assertEqual(self.trained, [[j], [o]], self.err)
        self.assertEqual(self.clock[0], 10000.0, "no waiting for a window")
        self.assertEqual(sorted(got["landed"]), sorted([j, o]))

    def test_the_window_is_read_from_the_environment_and_a_bad_value_is_the_default(self):
        for raw, want in (("0", 0.0), ("45", 45.0), ("-3", 0.0), ("junk", train.JUDGE_WINDOW_S), ("nan", train.JUDGE_WINDOW_S), ("1e9", 3600.0)):
            with mock.patch.dict(os.environ, {"SAMPO_JUDGE_WINDOW_S": raw}):
                self.assertEqual(train._judge_window(), want, raw)
        with mock.patch.dict(os.environ):
            os.environ.pop("SAMPO_JUDGE_WINDOW_S", None)
            self.assertEqual(train._judge_window(), 300.0)


class JudgeWindowCarry(WindowBase):
    """T-10780: the ready stamps survive a restart (the window does not start again), and a judge lane ready longer
    than the window leads at once."""

    def carried(self, age):
        """A restarted land's queue: a judge lane ready `age` fake seconds, and an ordinary one."""
        j = self.ready_lane(1, JUDGES[0])
        o = self.ready_lane(2, "2.txt")
        train.first_ids(self.p, [j, o])
        train._restart_carry(self.p, [j, o], (), {j: self.clock[0] - age})
        return j, o

    def test_a_judge_lane_ready_longer_than_the_window_leads_at_once(self):
        j, o = self.carried(400)
        self.land(300)
        self.assertEqual(self.trained, [[j], [o]], self.err)

    def test_a_judge_lane_inside_its_window_waits_while_the_ordinary_lane_trains(self):
        j, o = self.carried(100)
        self.land(300)
        self.assertEqual(self.trained, [[o], [j]], self.err)
        self.assertGreaterEqual(self.clock[0], 10000.0 + 200, "the land waited out the rest of the window, not a whole one")
        self.assertLess(self.clock[0], 10000.0 + 300 + 40)

    def test_the_stamps_go_through_the_carry_file_and_only_for_the_lanes_left_ready(self):
        train._restart_carry(self.p, ["T-1", "T-2"], ["T-1"], {"T-1": 5.5, "T-9": 1.0})
        got = train._restart_carry(self.p)
        self.assertEqual(got, {"ready": ["T-1", "T-2"], "alone": ["T-1"], "stamps": {"T-1": 5.5}})
        self.assertEqual(train._restart_carry(self.p), {"ready": [], "alone": [], "stamps": {}}, "taken once")

    def test_a_hand_edited_carry_is_read_as_far_as_it_makes_sense(self):
        d = os.path.join(self.p.dir, "land-first")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "carry"), "w") as f:
            f.write('{"ready": ["T-1", 5], "stamps": {"T-1": "soon", "T-2": 3, "T-3": true, "T-4": NaN, "7": 1.5}}')
        got = train._restart_carry(self.p)
        self.assertEqual(got["ready"], ["T-1"])
        self.assertEqual(got["stamps"], {"T-2": 3.0, "7": 1.5})

    def test_a_land_that_restarts_hands_the_stamp_on(self):
        j, o = self.carried(100)
        o2 = self.ready_lane(3, "3.txt")
        self.land(300, None, changed=True)
        self.assertEqual(self.trained, [[o, o2]], "only the ordinary lanes trained: the judge lane is still collecting")
        left = train._restart_carry(self.p)
        self.assertEqual(left["ready"], [j])
        self.assertEqual(left["stamps"], {j: 10000.0 - 100})


class CloseReuse(ForemanTestCase):
    """T-10780: a close does not run a criterion again on the code a pass of that very command already judged: the pass
    stood on a tree that differs from the closing one only in what a close writes (CHANGELOG.md, the sync mirror), so
    the code tree is the same. A criterion nothing ran still runs, and the Close steps line says what was reused."""

    fixture, write, runs = base.CloseStepTimes.fixture, base.CloseStepTimes.write, base.CloseStepTimes.runs
    steps_of = base.CloseStepTimes.steps_of
    # not the fixture's copy of run.py: that sets TMPDIR, so an evidence run of it is refused (T-14024)
    CMD = "python3 -m unittest tests.test_calc"
    OTHER = "python3 -m unittest tests.test_calc.Calc"

    def setUp(self):
        super().setUp()
        self.write("plugin/tests/run.py", "")  # what reads a changed CHANGELOG at a close; with none the affected tests run again (T-10769)
        self.fixture()  # commits it too

    def task(self, *cmds):
        args = ["task", "new", "Change add", "--type", "FEATURE", "--tier", "S", "--step", "s", "--scope", f"calc.py,CHANGELOG.md,{c.MIRROR}"]
        for cmd in cmds:
            args += ["--ac", f"works :: {cmd}"]
        tid = self.fm_json(*args)["id"]
        self.fm("focus", tid)
        self.write("calc.py", base.SRC + "# tidy\n")
        self.fm("check", env={"FOREMAN_SENTINEL": "off"})  # the gates' pass on this code: the affected step is covered
        return tid

    def finish(self, tid):
        r = self.fm("task", "finish", tid, "--audit", "self", "--run", "true", check=False, env={"FOREMAN_SENTINEL": "off"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def test_a_close_runs_a_criterion_zero_times_when_its_command_passed_on_the_same_code_tree(self):
        tid = self.task(self.CMD)
        self.fm("task", "evidence", tid, "--ac", "1", "--run", self.CMD)
        ran = self.runs()
        self.write("CHANGELOG.md", "# Changelog\n\n- the change (T-1)\n")  # what a close writes: the tree moves, the code does not
        out = self.finish(tid)
        self.assertEqual(self.runs(), ran, "the criterion ran again on the code it had passed on\n" + out)
        verify = self.steps_of(out)[1]["verify"][1]
        self.assertIn("reused", verify or "", out)
        self.assertIn("Reused 1 run(s)", out)

    def test_code_that_changed_since_the_pass_still_runs_the_criterion(self):
        tid = self.task(self.CMD)
        self.fm("task", "evidence", tid, "--ac", "1", "--run", self.CMD)
        ran = self.runs()
        self.write("calc.py", base.SRC + "# tidy\n# changed after the pass\n")
        out = self.finish(tid)
        self.assertGreater(self.runs(), ran, out)
        self.assertNotIn("reused", self.steps_of(out)[1]["verify"][1] or "", out)

    def test_a_criterion_the_pass_did_not_run_still_runs_beside_the_one_it_did(self):
        tid = self.task(self.CMD, self.OTHER)
        self.fm("task", "evidence", tid, "--ac", "1", "--run", self.CMD)
        ran = self.runs()
        self.write("CHANGELOG.md", "# Changelog\n\n- the change (T-1)\n")
        out = self.finish(tid)
        self.assertEqual(self.runs(), ran + 1, "only the criterion nothing ran: " + out)
        self.assertIn("reused 1 of 3",self.steps_of(out)[1]["verify"][1] or "", out)

    def test_a_pass_on_another_world_or_a_failed_newer_run_is_not_reused(self):
        """Brief.passed_here reads the evidence line alone: exit 0, [ran], this world, and the newest line for the command."""
        tid = self.task(self.CMD)
        self.fm("task", "evidence", tid, "--ac", "1", "--run", self.CMD)
        b = cli.need_brief(self.p, tid)
        tree, world = c.worktree_id(self.p.root), c.world_here()
        code = lambda t: c.code_tree(self.p.root, t) == c.code_tree(self.p.root)  # noqa: E731
        self.assertTrue(b.passed_here(self.CMD, tree, world, code=code))
        self.assertIsNone(b.passed_here(self.CMD, tree, "elsewhere", code=code))
        self.assertIsNone(b.passed_here(self.CMD, "0" * 12, world, code=lambda t: False))


class CloseParallel(unittest.TestCase):
    """T-10780: queued closes run up to the closer's par at once; only the commit takes trunk's lock."""

    def test_four_one_second_closes_finish_in_under_two_and_a_half_seconds(self):
        closer = train._Closer(4)
        closer.work = lambda ids: time.sleep(1.0) or True
        t0 = time.monotonic()
        for t in ("T-1", "T-2", "T-3", "T-4"):
            closer.put([t])
        closer.join()
        took = time.monotonic() - t0
        self.assertLess(took, 2.5, took)
        self.assertTrue(closer.idle())

    def test_par_one_is_still_one_at_a_time(self):
        now, most, lock = [0], [0], threading.Lock()

        def work(ids):
            with lock:
                now[0] += 1
                most[0] = max(most[0], now[0])
            time.sleep(0.05)
            with lock:
                now[0] -= 1
            return True
        closer = train._Closer(1)
        closer.work = work
        for t in ("T-1", "T-2", "T-3"):
            closer.put([t])
        closer.join()
        self.assertEqual(most[0], 1)

    def test_a_close_that_raises_does_not_stop_the_others(self):
        ran = []

        def work(ids):
            ran.append(ids[0])
            if ids[0] == "T-2":
                raise RuntimeError("boom")
            return True
        closer = train._Closer(3)
        closer.work = work
        with contextlib.redirect_stderr(io.StringIO()):
            for t in ("T-1", "T-2", "T-3", "T-4"):
                closer.put([t])
            closer.join()
        self.assertEqual(sorted(ran), ["T-1", "T-2", "T-3", "T-4"])

    def test_the_criteria_run_with_no_lock_and_only_the_commit_takes_trunks(self):
        """The close's finish runs `task finish` with --defer-changelog (no lock); the commit alone is under the lock."""
        import inspect
        body = inspect.getsource(train._close)
        self.assertIn("--defer-changelog", body)
        self.assertNotIn("train_lock_closing", body, "the close's own run takes no trunk lock")
        self.assertIn("train_lock_closing", inspect.getsource(train._commit_close))


class BenchFair(unittest.TestCase):
    """T-10780 (d): the bench lock was a bare flock, so a ship that queued first lost it to every later arrival (the land's
    next train) and sat out its hold phase. c.fair_lock queues tickets (name = arrival time, pid, count; content = pid and
    start ticks): only the head polls the flock; a ticket whose process is gone is skipped; the timeout is c.lock's."""

    def setUp(self):
        self.d = self.enterContext(tempfile.TemporaryDirectory())
        self.order, self.threads = [], []

    def queue(self):
        q = os.path.join(self.d, "queue")
        return sorted(os.listdir(q)) if os.path.isdir(q) else []

    def until(self, cond, secs=10):
        end = time.monotonic() + secs
        while time.monotonic() < end:
            if cond():
                return
            time.sleep(0.01)
        self.fail("the condition did not hold")

    def waiter(self, name, hold=0.0, **kw):
        def run():
            with c.fair_lock(self.d, timeout=20, **kw):
                self.order.append(name)
                time.sleep(hold)
        t = threading.Thread(target=run, daemon=True)
        t.start()
        self.threads.append(t)
        return t

    def test_waiters_get_it_in_the_order_they_arrived_even_against_a_later_arrival(self):
        with c.fair_lock(self.d, timeout=5):
            self.waiter("first")
            self.until(lambda: len(self.queue()) == 1)
            self.waiter("second")
            self.until(lambda: len(self.queue()) == 2)
        # the holder lets go and asks again at once: a bare flock gives it back to the holder
        self.waiter("late")
        for t in self.threads:
            t.join(15)
        self.assertEqual(self.order, ["first", "second", "late"])
        self.assertEqual(self.queue(), [], "every ticket is gone when its owner is")

    def test_a_dead_ticket_ahead_is_skipped(self):
        gone = subprocess.Popen([sys.executable, "-c", "pass"])
        gone.wait()
        os.makedirs(os.path.join(self.d, "queue"))
        for i, rec in enumerate(({"pid": gone.pid, "ticks": 5}, {"pid": os.getpid(), "ticks": 1})):  # gone; a reused pid
            with open(os.path.join(self.d, "queue", f"{i:020d}-{rec['pid']}-0"), "w") as f:
                json.dump(rec, f)
        t0 = time.monotonic()
        with c.fair_lock(self.d, timeout=5):
            pass
        self.assertLess(time.monotonic() - t0, 3)
        self.assertEqual(self.queue(), [])

    def test_a_live_ticket_ahead_holds_it_back_until_the_timeout_and_the_ticket_goes(self):
        os.makedirs(os.path.join(self.d, "queue"))
        rec = {"pid": os.getpid(), "ticks": c.proc_ticks(os.getpid())}
        with open(os.path.join(self.d, "queue", f"{0:020d}-{os.getpid()}-0"), "w") as f:
            json.dump(rec, f)
        with self.assertRaises(c.LockTimeout):
            with c.fair_lock(self.d, timeout=0.5):
                self.fail("took it past a live ticket")
        self.assertEqual(len(self.queue()), 1, "only the planted ticket is left")

    def test_a_held_lock_past_the_timeout_still_raises_lock_timeout_and_leaves_no_ticket(self):
        with c.fair_lock(self.d, timeout=5):
            t0 = time.monotonic()
            with self.assertRaises(c.LockTimeout):
                with c.fair_lock(self.d, timeout=0.6):
                    pass
            self.assertLess(time.monotonic() - t0, 2.5)
        self.assertEqual(self.queue(), [])

    def test_queued_is_told_only_to_one_that_waits_and_turn_when_it_is_its_turn(self):
        told = []
        with c.fair_lock(self.d, timeout=5, queued=lambda: told.append("q"), turn=lambda: told.append("t")):
            pass
        self.assertEqual(told, ["t"], "free at once: its turn, no queue")
        told.clear()
        with c.fair_lock(self.d, timeout=5):
            self.waiter("w", queued=lambda: told.append("q"), turn=lambda: told.append("t"))
            self.until(lambda: "q" in told)
            self.assertEqual(told, ["q"])
        self.threads[0].join(10)
        self.assertEqual(told, ["q", "t"])

    def test_the_hook_bench_takes_the_fair_lock_with_the_same_hour(self):
        from sampo import selfgate as g
        got = []

        @contextlib.contextmanager
        def fake(directory, timeout=None, **kw):
            got.append((os.path.basename(directory), timeout, sorted(kw)))
            yield
        with mock.patch.object(c, "fair_lock", fake), mock.patch.object(g, "_bench", lambda t: ({}, {})):
            g._paired("base", "new")
        self.assertEqual(got[0][:2], ("bench", 3600))

    def test_a_ship_names_its_wait_for_the_bench_apart_so_its_hold_clock_starts_at_its_turn(self):
        from sampo import release
        from sampo import selfgate as g
        self.assertEqual(release.PHASES[release.PHASES.index("bench") + 1], "hold")
        self.assertGreaterEqual(release.ship_caps()["bench"], release.ship_caps()["hold"])
        said = []
        with mock.patch.object(release, "_phase", lambda args, name: said.append(name)):
            with release._bench_phases(object()):
                g.BENCH_PHASE("bench")
                g.BENCH_PHASE("hold")
        self.assertEqual(said, ["bench", "hold"])
        self.assertIsNone(g.BENCH_PHASE, "the hook is the ship's own for the hold only")


if __name__ == "__main__":
    unittest.main()
