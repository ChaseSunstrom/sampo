"""sampo measure steward-ms and steward-heldout (T-5129): the steward's speed and held-out score read from steward_exam
ledger events, held to --max / --min in their own units (ms, a 0..1 score), never minutes. Hand-planted events in a
scratch project; no real ledger."""
import json
import time

from helpers import ForemanTestCase

from sampo import core as c
from sampo import measure


class StewardMeasure(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def exam(self, heads, ago=60):
        """One steward_exam event: heads is {head: (p50_ms, heldout)}."""
        c.log_event(self.p, "steward_exam", data={"at": self.now - ago, "heads": {
            h: {"p50_ms": ms, "heldout": ho} for h, (ms, ho) in heads.items()}})

    def run_measure(self, *args):
        r = self.fm("measure", *args, check=False)
        return r.returncode, r.stdout

    def test_slowest_heads_p50_over_the_bound_exits_1_and_prints_ms(self):
        self.exam({"type": (3.0, 0.9), "tier": (8.0, 0.8)})
        rc, out = self.run_measure("steward-ms", "--max", "5", "--json")
        got = json.loads(out)
        self.assertEqual((rc, got["median"], got["unit"]), (1, 8.0, "ms"))
        self.assertIn("misses --max", got["verdict"])
        rc, text = self.run_measure("steward-ms", "--max", "5")
        self.assertIn("ms", text)
        self.assertNotIn("minutes", text)

    def test_slowest_head_under_the_bound_exits_0(self):
        self.exam({"type": (1.0, 0.9), "tier": (2.0, 0.8)})
        rc, out = self.run_measure("steward-ms", "--max", "5", "--json")
        self.assertEqual((rc, json.loads(out)["median"]), (0, 2.0))

    def test_heldout_reads_the_lowest_heads_score(self):
        self.exam({"type": (1.0, 0.95), "tier": (1.0, 0.7)})
        rc, out = self.run_measure("steward-heldout", "--min", "0.8", "--json")
        got = json.loads(out)
        self.assertEqual((rc, got["median"]), (1, 0.7))
        rc, out = self.run_measure("steward-heldout", "--min", "0.6", "--json")
        self.assertEqual(rc, 0)

    def test_no_exam_in_the_window_is_a_miss_bound_or_not(self):
        self.exam({"type": (1.0, 0.9)}, ago=3 * 86400)  # outside the one-day default window
        rc, _out = self.run_measure("steward-ms")
        self.assertEqual(rc, 1)
        rc, _out = self.run_measure("steward-heldout", "--min", "0.5")
        self.assertEqual(rc, 1)

    def test_junk_heads_are_left_out(self):
        c.log_event(self.p, "steward_exam", data={"at": self.now - 5, "heads": {"a": {"p50_ms": "slow", "heldout": True},
                                                                              "b": {"p50_ms": float("nan")}, "c": 7}})
        self.assertEqual(measure.values(self.p, "steward-ms", 1, now=self.now), [])
        self.assertEqual(measure.values(self.p, "steward-heldout", 1, now=self.now), [])

    def test_minute_measures_still_print_minutes(self):
        at = self.now - 3600
        c.log_event(self.p, "land_train", data={"land": "L1", "train": 1, "lanes": ["T-0001"], "seconds": 1.0,
                                                "gate_s": 1.0, "wait_s": 0.0, "at": at, "accepted": {"T-0001": at - 600}})
        got = json.loads(self.run_measure("accept-to-live", "--json")[1])
        self.assertEqual((got["unit"], got["median_min"]), ("min", 10.0))
