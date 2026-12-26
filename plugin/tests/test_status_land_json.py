"""sampo status --json carries the land's day medians (T-5066, a child of T-4307): accept_to_live_median_s and
accept_to_pushed_median_s over the last 24 h, from the same raw land_train and ship_done events `sampo measure` reads, null
where no lane landed. A scratch project and hand-written ledger events; no real ledger, path or name."""
import json
import statistics
import time

from helpers import ForemanTestCase

from sampo import core as c
from sampo import measure


class StatusLandJson(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def train(self, at, accepted, land="L1"):
        c.log_event(self.p, "land_train", data={"land": land, "train": 1, "lanes": list(accepted), "seconds": 1.0,
                                                "gate_s": 1.0, "wait_s": 0.0, "at": at, "accepted": accepted})

    def ship(self, start, end, exit=0):
        c.log_event(self.p, "ship_done", task="T-0001", data={"head": "a" * 7, "pushed": "b" * 7, "start": start,
                                                              "end": end, "exit": exit})

    def land(self):
        out = self.fm("status", "--json").stdout
        return json.loads(out)["land"]

    def test_empty_ledger_gives_a_land_key_with_null_medians(self):
        got = self.land()
        self.assertEqual(got["accept_to_live_median_s"], None)
        self.assertEqual(got["accept_to_pushed_median_s"], None)

    def test_live_median_over_24_h_is_the_median_of_each_lanes_accept_to_the_train(self):
        at = self.now - 3600
        # accept to train: 1800 s, 1200 s and 600 s, so the median is 1200 s
        self.train(at, {"T-0001": at - 1800, "T-0002": at - 1200, "T-0003": at - 600})
        self.assertEqual(self.land()["accept_to_live_median_s"], 1200.0)
        self.assertIsNone(self.land()["accept_to_pushed_median_s"])

    def test_pushed_median_is_the_median_of_the_same_measure_sampo_measure_reads(self):
        at = self.now - 3600
        self.train(at, {"T-0001": at - 600})
        self.ship(at + 100, at + 400)
        got = self.land()
        want = statistics.median(measure.values(self.p, "accept-to-pushed", 1, now=time.time()))
        self.assertEqual(got["accept_to_pushed_median_s"], round(want, 1))

    def test_events_older_than_24_h_are_left_out(self):
        at = self.now - 2 * 86400
        self.train(at, {"T-0001": at - 600})
        self.ship(at + 100, at + 400)
        got = self.land()
        self.assertIsNone(got["accept_to_live_median_s"])
        self.assertIsNone(got["accept_to_pushed_median_s"])

    def test_the_key_is_not_in_the_line_or_the_status_bar_read(self):
        at = self.now - 3600
        self.train(at, {"T-0001": at - 600})
        line = self.fm("status", "--line").stdout
        self.assertNotIn("accept_to_live", line)
