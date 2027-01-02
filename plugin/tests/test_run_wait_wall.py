"""T-4582: run.py's summary says the wall-clock time the run spent with a job waiting for a slot, and its share of the
run, before the figure summed over its worker threads (which, with -j 8, adds up to about 8 times the wall)."""
import contextlib
import json
import math
import os
import tempfile
import threading
import time
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

import run
from sampo import cli, core as c, lanes


class WorkNotWait(unittest.TestCase):
    """T-16033: the whole suite's limit is its work's at the most load, whatever the load is as it starts (waits for a slot
    are load, and come later), and the run is given that limit."""

    def test_the_run_gets_the_same_limit_at_no_load_and_at_high_load(self):
        want = math.ceil(3 * 9000 / 2 * cli.SIZED_MARGIN)  # 9000 s of work on 2 slots
        need = SimpleNamespace(returncode=0, stdout=json.dumps({"seconds": 9000, "slots": 2, "known": 1}))
        with tempfile.TemporaryDirectory() as wt:
            os.makedirs(os.path.join(wt, "plugin", "tests"))
            with open(os.path.join(wt, "plugin", "tests", "run.py"), "w") as f:
                f.write("\ndef estimate_suite(times, jobs):\n    pass\n")
            for factor in (1, 30):
                with self.subTest(factor=factor), \
                        mock.patch.object(c, "load_scaled", side_effect=lambda s: s * factor), \
                        mock.patch.object(lanes.subprocess, "run", return_value=need), \
                        mock.patch.object(lanes, "cpu_env", return_value={}), \
                        mock.patch.object(lanes, "_pm_strict_landing", return_value=False), \
                        mock.patch.object(c, "run_command", return_value=(0, "OK")) as started:
                    lanes._pm_first_run(SimpleNamespace(dir="ignored"), wt, "2" * 40, "python3 plugin/tests/run.py", 3600, {})
                    self.assertEqual(started.call_args.args[2], want)


class WaitWall(ForemanTestCase):
    def test_two_jobs_waiting_at_once_sum_twice_and_count_once_in_wall(self):
        spans = [(10.0, 110.0), (10.0, 110.0)]
        self.assertEqual(run.wall_wait(spans), 100.0)
        waits = {"a": 100.0, "b": 100.0}
        self.assertEqual(sum(waits.values()), 200.0)
        note = run.waited_note(waits, spans, 400.0)
        self.assertIn("waited 100 s of 400 s wall for a slot (25%)", note)
        self.assertIn("200 s summed over jobs", note)

    def test_the_union_joins_overlapping_and_keeps_apart_the_disjoint(self):
        self.assertEqual(run.wall_wait([]), 0.0)
        self.assertEqual(run.wall_wait([(0.0, 10.0), (5.0, 20.0), (30.0, 40.0)]), 30.0)
        self.assertEqual(run.wall_wait([(30.0, 40.0), (0.0, 10.0), (5.0, 20.0)]), 30.0)  # order does not matter
        self.assertEqual(run.wall_wait([(0.0, 50.0), (10.0, 20.0)]), 50.0)  # one span inside another
        self.assertEqual(run.wall_wait([(5.0, 5.0), (9.0, 3.0)]), 0.0)  # empty or backwards: nothing

    def test_the_wall_figure_comes_before_the_summed_one(self):
        note = run.waited_note({"a": 300.0, "b": 300.0}, [(0.0, 300.0), (0.0, 300.0)], 600.0)
        self.assertLess(note.index("wall for a slot"), note.index("summed over jobs"))
        self.assertTrue(note.startswith("; waited 300 s of 600 s wall for a slot (50%)"))

    def test_a_run_that_waited_little_in_wall_says_nothing(self):
        self.assertEqual(run.waited_note({"a": 4.0}, [(0.0, 4.0)], 100.0), "")
        self.assertEqual(run.waited_note({}, [], 100.0), "")
        # many threads, a short wall: the summed figure alone is no reason to speak
        self.assertEqual(run.waited_note({c: 3.0 for c in "abcdefgh"}, [(0.0, 3.0)] * 8, 100.0), "")

    def test_a_wait_without_any_run_wall_still_names_both_figures(self):
        note = run.waited_note({"a": 10.0}, [(0.0, 10.0)], 0.0)  # a zero wall must not divide by zero
        self.assertIn("waited 10 s", note)
        self.assertIn("for a slot", note)

    def test_the_share_never_reads_over_a_hundred_percent(self):
        note = run.waited_note({"a": 60.0}, [(0.0, 60.0)], 50.0)  # a clock skew between t0 and the spans
        self.assertIn("(100%)", note)

    def test_run_one_keeps_each_class_wait_as_a_span_and_two_at_once_overlap(self):
        @contextlib.contextmanager
        def slot(wait, small=False, low=False, narrow=False):
            time.sleep(0.2)  # both threads queue at the same moment, as on a pool with no free slot
            yield 0

        with mock.patch.object(run, "WAIT_SPANS", []), mock.patch.object(run, "WAITED", {}), \
                mock.patch.object(run, "cpu_slot", slot), \
                mock.patch.object(run, "_run_one", lambda cid, k, t, d, s: (cid, 1, "", 1, 0.0)):
            ts = [threading.Thread(target=run.run_one, args=(c, [])) for c in ("t.A", "t.B")]
            for t in ts:
                t.start()
            for t in ts:
                t.join()
            summed, wall = sum(run.WAITED.values()), run.wall_wait(run.WAIT_SPANS)
            self.assertEqual(len(run.WAIT_SPANS), 2)
        self.assertGreaterEqual(summed, 0.38)
        self.assertGreaterEqual(wall, 0.19)
        self.assertLess(wall, summed * 0.75)  # about half: the two waits overlapped

    def test_the_record_carries_the_wall_wait_beside_the_summed_one(self):
        with mock.patch.object(run, "WAITED", {"a": 10.0, "b": 10.0}), mock.patch.object(run, "HELD", {}), \
                mock.patch.object(run, "WAIT_SPANS", [(1.0, 11.0), (1.0, 11.0)]):
            got = run.slot_fields(100.0, 160.0)
        self.assertEqual(got["waited_s"], 20.0)
        self.assertEqual(got["waited_wall_s"], 10.0)


# one run.py of this fixture: JOBS classes in turn, each taking a CPU slot for HOLD s, then its record's slot fields
CHILD = """
import json, sys, time
sys.path.insert(0, sys.argv[1])
import run
run._ORIGIN["v"] = sys.argv[2]
_wait = run._slot_sleep  # cpu_slot's poll between slot attempts: the first one means this run is queued for a slot
def _announce(*args):
    if not _announce.said:
        _announce.said = True
        print("queued", flush=True)  # the parent starts the land run once every ordinary run says so (no sleep stands in for it)
    return _wait(*args)
_announce.said = False
run._slot_sleep = _announce
t0 = time.time()
for _ in range(int(sys.argv[3])):
    a = time.monotonic()
    with run.cpu_slot(wait=120, poll=0.01):
        b = time.monotonic()
        run.WAIT_SPANS.append((a, b))
        run.WAITED[len(run.WAITED)] = b - a
        time.sleep(float(sys.argv[4]))
        run.HELD[len(run.HELD)] = float(sys.argv[4])
print(json.dumps(run.slot_fields(t0, time.time())))
"""


class LandShare(ForemanTestCase):
    """T-10676: eight ordinary runs and one land run share one CPU slot, SAMPO_SLOT_PRIORITY=0 inherited by every one of them
    (train._spawn_check's low-priority checks do): the land run's slot wait share, waited_wall_s over seconds in its record,
    is at most half of an ordinary run's. 2026-12-04: a fast merge's probe waited 1012 of 1038 s for a slot."""
    JOBS, HOLD = 6, 0.05

    def slot_env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SAMPO_SLOT", "FOREMAN_SLOT"))}
        env.update(XDG_RUNTIME_DIR=self.tmp, SAMPO_SLOTS="1", SAMPO_SLOT_PRIORITY="0")
        return env

    def start(self, origin):
        import subprocess
        import sys
        p = subprocess.Popen([sys.executable, "-c", CHILD, run.HERE, origin, str(self.JOBS), str(self.HOLD)], env=self.slot_env(),
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(lambda: p.poll() is None and (p.kill(), p.wait()))
        return p

    def queued(self, p):
        """The child's first line, sent when its first slot poll starts (cpu_slot's wait, after a slot was refused); a child
        that never queues fails in 120 s."""
        import select
        if not select.select([p.stdout], [], [], 120)[0]:
            self.fail("a run never reached its slot wait")
        return p.stdout.readline().strip()

    def done(self, p):
        out, err = p.communicate(timeout=120)
        self.assertEqual(p.returncode, 0, err)
        return json.loads(out.strip().splitlines()[-1])

    def test_a_land_run_waits_at_most_half_the_share_of_an_ordinary_run_under_the_same_load(self):
        # Hold the one slot until all ordinary runs are waiting, then enqueue the land before
        # opening it. A sleep cannot guarantee this ordering when spawning under load.
        with mock.patch.dict(os.environ, self.slot_env(), clear=True), run.cpu_slot(wait=120, poll=0.01) as slot:
            self.assertIsNotNone(slot, "the parent must occupy the slot for the queue to form")
            ordinary = [self.start("builder") for _ in range(8)]
            for p in ordinary:
                self.assertEqual(self.queued(p), "queued")
            land = self.start("land")
            self.assertEqual(self.queued(land), "queued")
        land_rec = self.done(land)
        recs = [self.done(p) for p in ordinary]
        share = lambda r: r["waited_wall_s"] / r["seconds"]
        mean = sum(share(r) for r in recs) / len(recs)
        print(f"\nLandShare: slot wait share of a land run {share(land_rec):.0%} ({land_rec['waited_wall_s']} of "
              f"{land_rec['seconds']} s, kind {land_rec['kind']}), of the eight ordinary runs {mean:.0%} on average")
        self.assertEqual(land_rec["kind"], "priority")
        self.assertEqual({r["kind"] for r in recs}, {"normal"})
        self.assertLessEqual(share(land_rec), mean / 2)
