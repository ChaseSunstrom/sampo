"""T-10637: `sampo eta`, a measured completion estimate and the next bottleneck from the ledger: queue depth, the median and
p90 time to land with its sample size and window, the finish at the landed pace, the train round against its median,
the top stages by share of the total wait, and a before/after delta with --since. A scratch project; a ledger fixture
of pinned events gives a fixed answer. No model is called."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import eta

BASE = c.parse_ts("2026-12-01T00:00:00Z").timestamp()
NOW = BASE + 9 * 86400  # nine days on: the fixture sits inside the 30-day window
MIN = 60


class Eta(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.addCleanup(lambda: os.environ.pop("FOREMAN_NOW", None))

    def ev(self, ts, event, task=None, data=None):
        os.environ["FOREMAN_NOW"] = c.iso(ts)
        try:
            c.log_event(self.p, event, task=task, data=data or {})
        finally:
            os.environ.pop("FOREMAN_NOW", None)

    def landed(self, i, landing_s):
        """Task T-9<i>: made at BASE + i h, focused 1 min on, returned 2 min on, accepted 3 min on, landed landing_s
        after it was made, done a minute later."""
        tid, made = f"T-9{i:03d}", BASE + i * 3600
        for name, dt in (("task_new", 0), ("focus", MIN), ("builder_mark", 2 * MIN), ("accepted", 3 * MIN),
                         ("lane_landed", landing_s), ("task_done", landing_s + MIN)):
            self.ev(made + dt, name, tid, {"returned": True} if name == "builder_mark" else {})

    def fixture(self, n=25):
        """n landed tasks; task i lands 600 * (i + 1) s after it was made."""
        for i in range(n):
            self.landed(i, 600 * (i + 1))

    def open_tasks(self, count):
        for k in range(count):
            self.fm("task", "new", f"Open {k}", "--type", "FIX", "--tier", "S", "--ac", "works :: true", "--step", "do it",
                    env={"FOREMAN_NOW": c.iso(BASE + k)})

    def run_round(self, at, seconds):
        self.ev(at, "land_train", None, {"land": "L", "train": 1, "lanes": ["T-9000"], "seconds": seconds})

    def test_fixture_gives_fixed_numbers(self):
        self.fixture()
        self.open_tasks(2)
        self.run_round(BASE + 20 * 3600, 600)
        self.run_round(BASE + 21 * 3600, 1200)
        got = eta.compute(self.p, 30, now=NOW)
        self.assertEqual(got["queue"], 2)
        self.assertEqual(got["landing"], {"n": 25, "median_s": 7800.0, "p90_s": 13800.0})
        self.assertTrue(got["enough"])
        # 2 open tasks at 25 landed over 30 days: 2 / (25 / 30 days)
        self.assertEqual(got["finish_s"], 207360.0)
        self.assertEqual(got["round"], {"running": False, "elapsed_s": None, "median_s": 900.0, "n": 2})
        # land carries almost all of the wait; the other stages tie at 1 minute a task
        self.assertEqual(got["stages"][0], {"stage": "land", "share": 0.969})
        self.assertEqual(len(got["stages"]), 3)
        self.assertEqual(got["bottleneck"], "land")
        self.assertNotIn("delta", got)

    def test_the_speed_is_counted_in_tasks_not_in_landings(self):  # T-14452 (K30)
        self.fixture()
        self.ev(BASE - 40 * 86400, "task_new", "T-7000")  # the project is older than the window
        got = eta.compute(self.p, 30, now=BASE + 40 * 3600)
        self.assertEqual(got["speed"], {"last_day": 11, "per_day": 0.8, "days": 30})
        self.assertEqual(eta.lines(got)[0], "Speed: 11 task(s) done in the last 24 h, against 0.8 a day over 30 d")
        for i in range(3):  # a batch: one landing, three closes
            self.ev(BASE + 39 * 3600, "task_done", f"T-8{i:03d}")
        self.assertEqual(eta.compute(self.p, 30, now=BASE + 40 * 3600)["speed"]["last_day"], 14)

    def test_the_speed_holds_for_a_short_window_a_young_project_and_a_reopened_task(self):  # T-14452 review
        self.fixture()
        now = BASE + 40 * 3600
        half = eta.compute(self.p, 0.5, now=now)["speed"]
        self.assertEqual((half["last_day"], half["days"]), (11, 0.5), "the last day is 24 h though the window is 12 h")
        young = eta.compute(self.p, 30, now=now)
        self.assertEqual(young["speed"], {"last_day": 11, "per_day": 15.0, "days": 1.7}, "25 closes in 40 hours")
        self.assertIn("a day over 1.7 d", eta.lines(young)[0])
        self.open_tasks(1)
        self.ev(now - 60, "task_done", "T-0001")  # closed, and open again
        self.assertEqual(eta.compute(self.p, 30, now=now)["speed"]["last_day"], 11)

    def test_below_twenty_samples_says_so(self):
        self.fixture(5)
        got = eta.compute(self.p, 30, now=NOW)
        self.assertEqual(got["landing"]["n"], 5)
        self.assertFalse(got["enough"])
        self.assertIsNone(got["finish_s"])
        text = "\n".join(eta.lines(got))
        self.assertIn("below 20 samples: a count, not an estimate", text)
        self.assertIn("Finish: no estimate", text)

    def test_since_splits_the_landed_samples_at_the_commit(self):
        self.fixture()
        cut = BASE + 13 * 3600  # tasks 0..10 land before it, 11..24 after
        with mock.patch.object(eta, "_commit_time", return_value=cut):
            got = eta.compute(self.p, 30, since="abc123", now=NOW)
        d = got["delta"]
        self.assertEqual((d["before"]["n"], d["after"]["n"]), (11, 14))
        self.assertEqual(d["before"]["median_s"], 3600.0)
        self.assertEqual(d["after"]["median_s"], 11100.0)
        self.assertEqual(d["pct"], 208.3)
        self.assertIn("+208.3%", "\n".join(eta.lines(got)))

    def test_empty_ledger_reads_as_zero_samples(self):
        got = eta.compute(self.p, 30, now=NOW)
        self.assertEqual(got["landing"]["n"], 0)
        self.assertIsNone(got["bottleneck"])
        self.assertFalse(got["round"]["running"])
        self.assertIn("no task landed in the window", "\n".join(eta.lines(got)))

    def test_verb_prints_the_estimate_from_the_ledger(self):
        self.fixture()
        out = self.fm("eta", env={"FOREMAN_NOW": c.iso(NOW)}).stdout
        self.assertIn("Queue: 0 open task(s)", out)
        self.assertIn("Time to land (30 d window, task made to lane landed): n=25, median 2.2h, p90 3.8h", out)
        data = json.loads(self.fm("eta", "--json", env={"FOREMAN_NOW": c.iso(NOW)}).stdout)
        self.assertEqual(data["landing"]["n"], 25)

    def test_unknown_since_sha_is_an_error(self):
        self.fixture(3)
        res = self.fm("eta", "--since", "0000000000000000000000000000000000000000", check=False,
                      env={"FOREMAN_NOW": c.iso(NOW)})
        self.assertEqual(res.returncode, 1)
        self.assertIn("no commit", res.stderr)
