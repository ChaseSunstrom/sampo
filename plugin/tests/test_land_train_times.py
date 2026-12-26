"""T-5068: the land's summary names each train's time. One line per train with its gate minutes, its wait minutes and
its accept-to-live (the median, over its lanes, of the merge minus the accept), and a park or refusal line carries its
time of day, so a reader of the log tells how long a lane took and when it was parked without opening the ledger."""
# map-links: plugin/lib/sampo/train.py
import contextlib
import io
import time
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import train


class Brief:
    """A brief with only the accept time the train reads."""

    def __init__(self, accepted_at):
        self.meta = {"accepted_at": accepted_at}


class TrainRow(ForemanTestCase):
    def row(self, merged, by, wall=600.0, minutes=None):
        self.fm("init")
        p = c.find_project(self.repo)
        got = {"merged": merged, "left_out": [], "minutes": minutes or {"gate": 3.0}, "phases": {}}
        return train._train_times(p, "L-1", 1, got, by, wall)

    def test_a_train_row_carries_the_median_accept_to_live_in_minutes(self):
        now = time.time()
        by = {"T-1": Brief(now - 600), "T-2": Brief(now - 1200), "T-3": Brief(now - 1800)}
        row = self.row(["T-1", "T-2", "T-3"], by)
        self.assertAlmostEqual(row["live"], 20.0, delta=0.2, msg="the median of 10, 20 and 30 minutes")

    def test_rejected_timing_preserves_seconds_and_distinguishes_a_pre_gate_refusal(self):
        self.fm("init")
        p = c.find_project(self.repo)
        for extra, gate in [({"stage_s": {"gate": 91.23}, "phases": {"shape": 80.12}}, 91.2),
                            ({"minutes": {"gate": 1, "confirm": 0.5}, "stage_s": {"gate": -1}}, 90.0),
                            ({"stage_s": {"gate": True}}, 0.0), ({}, 0.0)]:
            with self.subTest(extra=extra):
                got = dict(merged=[], left_out=["T-1"], **extra)
                row = train._train_times(p, "L-1", 1, got, {}, 120.0)
                data = c.ledger_tail(p, 1, ["land_train"])[0]["data"]
                self.assertEqual(data["gate_s"], gate)
                self.assertAlmostEqual(data["wait_s"], 120.0 - gate)
                self.assertEqual(row["gate"], round(gate / 60, 1))
                if "phases" in extra:
                    self.assertEqual(data["phases"]["shape"], 80.1)

    def test_a_train_with_no_accept_times_has_no_accept_to_live(self):
        self.assertIsNone(self.row(["T-1"], {})["live"])

    def test_live_and_pushed_seconds_share_one_clamped_rule(self):  # T-7241: pushed_seconds used its own max(0.0, ...)
        self.assertEqual(train._span(10.0, 4.0), 6.0)
        self.assertEqual(train._span(4.0, 10.0), 0.0)
        self.assertEqual(train.live_seconds([(10.0, [4.0])]), [6.0])
        ship = {"event": "ship_done", "data": {"exit": 0, "start": 12.0, "end": 14.0}}
        self.assertEqual(train.pushed_seconds([ship], [(10.0, [4.0, 20.0])]), [10.0, 0.0])


class TrainLines(unittest.TestCase):
    def test_a_train_line_names_gate_wait_and_accept_to_live(self):
        line = train.train_line({"train": 2, "lanes": ["T-1", "T-2"], "gate": 3.5, "waiting": 1.2, "live": 14.6})
        self.assertEqual(line, "  Train 2: 2 lane(s), gate 3.5 min, waiting 1.2 min, accept-to-live 14.6 min")

    def test_a_train_without_an_accept_time_says_so_in_one_word(self):
        line = train.train_line({"train": 1, "lanes": ["T-1"], "gate": 3, "waiting": 2})
        self.assertEqual(line, "  Train 1: 1 lane(s), gate 3 min, waiting 2 min, accept-to-live n/a")

    def test_a_park_line_carries_the_time_of_day(self):
        at = time.mktime((2026, 12, 13, 14, 5, 0, 0, 0, -1))
        self.assertEqual(train.park_line("T-9", "its tests failed", at), "  parked T-9: its tests failed (at 14:05)")


class LandSummary(ForemanTestCase):
    def test_a_two_train_land_prints_a_line_each_and_the_park_with_its_time(self):
        got = {"landed": ["T-1", "T-2", "T-3"], "merged_earlier": [], "trains": 2, "closed": [], "settled": [],
               "hand": [], "parked": [("T-9", "red at its tip")], "stopped": None, "restart": False,
               "ship_asked": False, "ship_grant": None, "lines": [],
               "train_times": [{"train": 1, "lanes": ["T-1", "T-2"], "gate": 3, "waiting": 2, "live": 11.0},
                               {"train": 2, "lanes": ["T-3"], "gate": 4, "waiting": 0, "live": 5.5}]}
        buf = io.StringIO()
        with mock.patch.object(train, "land", return_value=got), contextlib.redirect_stdout(buf):
            train._land_report(c.find_project(self.repo), types.SimpleNamespace(json=False, batch=None), self.repo, 0.0)
        out = buf.getvalue()
        self.assertIn("Train 1: 2 lane(s), gate 3 min, waiting 2 min, accept-to-live 11.0 min", out)
        self.assertIn("Train 2: 1 lane(s), gate 4 min, waiting 0 min, accept-to-live 5.5 min", out)
        self.assertRegex(out, r"parked T-9: red at its tip \(at \d\d:\d\d\)")


class LandWatchTiming(ForemanTestCase):
    def test_measured_blame_survives_rounding_for_landed_and_refused_trains(self):
        self.fm("init")
        p = c.find_project(self.repo)
        for n, merged in enumerate((["T-1"], []), 1):
            got = {"merged": merged, "stage_s": {"gate": 1700.0}, "blame_s": 600.14, "minutes": {"confirm": 10.0}}
            train._train_times(p, "one", n, got, {}, 1750.0)
            data = c.ledger_tail(p, 10, ["land_train"])[-1]["data"]
            self.assertEqual((data["gate_s"], data["blame_s"]), (1700, 600.1))
            self.assertEqual(train.land_watch(p, "one", n)["stage"], "blame")
        with mock.patch.object(c, "log_event", side_effect=OSError("ledger busy")):
            train._train_times(p, "two", 2, got, {}, 1750.0)
        self.assertIsNone(train.land_watch(p, "two", 2))
        self.assertIsNone(train.land_watch(p, "one", 3))


if __name__ == "__main__":
    unittest.main()
