"""T-5181: five moons measures in sampo measure, read from the ledger events the fill writes: moons-kept (the newest kept
count of the grow, funnel and ground events in the window), moons-kept-per-day (that count's rise per UTC day, median), moons-grounded-share (the graded share of kept moons in the newest moons_ground event), moons-held (the median
held rate of the moons_held runs) and moons-drawn (the moons the moons_drawn events took, summed). Each prints its value in
its own unit (never minutes), exits 1 when it misses --min or --max, and exits 1 on an empty window only with a bound.
Hand-written ledger events in a scratch project; no model, no real ledger."""
import json
import time

from helpers import ForemanTestCase

from sampo import core as c
from sampo import measure

HOUR, DAY = 3600, 86400


class Moons(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def log(self, kind, data, ago_h=1.0):
        c.log_event(self.p, kind, data=data, ts=c.iso(self.now - ago_h * HOUR))

    def funnel(self, kept, ago_h=1.0):
        self.log("moons_funnel", {"stages": {"novelty": {"kept": kept, "rejected": 9}, "kill": {"kept": 50}}, "calls": 3,
                                  "stopped": "done", "models": {}, "method": "", "survivors": kept}, ago_h)

    def value(self, name, *args):
        got = self.fm("measure", name, "--json", *args, check=False)
        return got.returncode, json.loads(got.stdout)

    def test_kept_is_the_newest_kept_count_of_the_window_not_a_sum(self):
        self.funnel(5, 1)
        self.funnel(7, 5)
        self.funnel(100, 3 * 24)  # outside the one-day window
        self.log("moons_ground", {"kept": 12, "survivors": 9, "grounded": 0}, 0.5)
        self.log("moons_ground", {"kept": 40, "grounded": 0}, 0.2)  # an older row: its kept also counts the pool
        rc, d = self.value("moons-kept")
        self.assertEqual((rc, d["median"], d["count"], d["unit"]), (0, 9.0, 1, "moons kept"))
        self.assertNotIn("min", d["unit"].split())

    def test_kept_per_day_is_the_rise_of_the_newest_count_between_days_that_ran(self):
        def ev(ts, kept):
            return {"event": "moons_funnel", "ts": ts, "data": {"stages": {"novelty": {"kept": 1}}, "survivors": kept}}
        evs = [ev("2026-11-29T10:00:00Z", 99), ev("2026-11-30T12:00:00Z", 6), ev("2026-12-01T10:00:00Z", 4),
               ev("2026-12-01T20:00:00Z", 10), ev("2026-12-02T01:00:00Z", 18)]
        since = c.parse_ts("2026-11-30T00:00:00Z").timestamp()
        self.assertEqual(measure.MEASURES["moons-kept-per-day"](evs, since), [4.0, 8.0])
        self.assertEqual(self.value("moons-kept-per-day", "--window", "4")[1]["unit"], "moons kept per day")

    def test_grounded_share_reads_the_newest_ground_event_as_a_fraction(self):
        self.log("moons_ground", {"kept": 10, "grounded": 10, "new": 8, "partial": 1, "built": 1}, 30)  # older, outside a day
        self.log("moons_ground", {"kept": 10, "grounded": 2, "new": 3, "partial": 2, "built": 1}, 5)
        self.log("moons_ground", {"kept": 20, "grounded": 0, "new": 8, "partial": 4, "built": 0}, 2)
        rc, d = self.value("moons-grounded-share")
        self.assertEqual((rc, d["median"], d["unit"]), (0, 0.6, "graded share of kept moons"))

    def test_a_ground_event_with_no_kept_moon_is_no_row(self):
        self.log("moons_ground", {"kept": 0, "grounded": 0, "new": 0, "partial": 0, "built": 0})
        rc, d = self.value("moons-grounded-share", "--min", "0.1")
        self.assertEqual((rc, d["median"], d["count"]), (1, None, 0))

    def test_held_is_the_median_rate_of_the_runs_in_the_window(self):
        for rate, ago in ((0.9, 1), (0.7, 2), (0.5, 3), (0.1, 90)):
            self.log("moons_held", {"sample": 20, "held": int(rate * 20), "rate": rate}, ago)
        rc, d = self.value("moons-held")
        self.assertEqual((rc, d["median"], d["count"], d["unit"]), (0, 0.7, 3, "held rate"))

    def test_drawn_sums_the_draws_in_the_window(self):
        self.log("moons_drawn", {"gen": 4, "draws": [{"id": "C-1", "block": "gen-4"}, {"id": "C-2", "block": "gen-4"}]}, 2)
        self.log("moons_drawn", {"draws": [{"id": "C-3", "block": "M-07"}]}, 6)
        self.log("moons_drawn", {"draws": [{"id": "C-4", "block": "M-01"}]}, 80)
        rc, d = self.value("moons-drawn")
        self.assertEqual((rc, d["median"], d["unit"]), (0, 3.0, "moons drawn"))

    def test_a_miss_of_the_bound_exits_1_and_a_hit_exits_0(self):
        self.funnel(12)
        self.assertEqual(self.value("moons-kept", "--min", "10")[0], 0)
        self.assertEqual(self.value("moons-kept", "--min", "13")[0], 1)
        self.assertEqual(self.value("moons-kept", "--max", "11")[0], 1)

    def test_rolled_counts_and_live_counts_exclude_future_events(self):
        import os
        archive = os.path.join(self.p.dir, "archive")
        os.makedirs(archive, exist_ok=True)
        ts = c.iso(self.now - 600)
        with open(os.path.join(archive, "ledger-" + ts[:7] + ".jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"ts": ts, "event": "moons_funnel", "data": {"stages": {"novelty": {"kept": 4}}, "survivors": 4}}) + "\n")
        self.funnel(2)
        self.funnel(80, -1)
        self.assertEqual(measure.read(self.p, "moons-kept", 1, now=self.now), ([4.0], ""))

    def test_latest_grade_wins_at_a_shared_second_and_held_rate_is_a_fraction(self):
        self.log("moons_ground", {"kept": 4, "new": 1})
        self.log("moons_ground", {"kept": 4, "new": 3})
        for rate in (True, 2.0, -1, 0.75):
            self.log("moons_held", {"rate": rate})
        self.assertEqual(measure.read(self.p, "moons-grounded-share", 1), ([0.75], ""))
        self.assertEqual(measure.read(self.p, "moons-held", 1), ([0.75], ""))

    def test_an_empty_window_exits_1_only_with_a_bound(self):
        for name in ("moons-kept", "moons-kept-per-day", "moons-grounded-share", "moons-held", "moons-drawn"):
            with self.subTest(name=name):
                self.assertEqual(self.value(name)[0], 0)
                rc, d = self.value(name, "--max", "5")
                self.assertEqual((rc, d["median"]), (1, None))

    def test_the_text_line_names_the_unit(self):
        self.funnel(12)
        got = self.fm("measure", "moons-kept", check=False)
        self.assertIn("moons-kept: 12 moons kept", got.stdout)

    def test_the_minute_measures_are_unchanged(self):
        at = self.now - 3600
        c.log_event(self.p, "land_train", data={"land": "L1", "train": 1, "lanes": ["T-0001"], "seconds": 1.0, "gate_s": 1.0,
                                                "wait_s": 0.0, "at": at, "accepted": {"T-0001": at - 600}})
        got = self.fm("measure", "accept-to-live", check=False)
        self.assertIn("median 10.0 min over 1 lane(s)", got.stdout)
