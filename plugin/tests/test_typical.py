"""T-5228: each command, event and the train has a measured typical time: the median of its last passing runs (None under
3), a red run never counting; over_typical names a live job only past SLOW_X its typical and SLOW_OVER_S over it."""
import time
import unittest.mock as mock

from helpers import ForemanTestCase

from sampo import core as c
from sampo import selfcheck

CMD = "python3 plugin/tests/run.py"


class Typical(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.now = time.time()

    def at(self, ago):
        """Log the events in the past by `ago` seconds (the ledger stamps each line with c.now)."""
        return mock.patch.object(c, "now", return_value=c.iso(self.now - ago))

    def check(self, s, cmd=CMD, exit=0, ago=600):
        with self.at(ago):
            c.log_event(self.p, "check_run", data={"results": [{"cmd": cmd, "exit": exit, "s": s}]})

    def evidence(self, s, result="exit 0 · Ran 3 tests", ago=600):
        with self.at(ago):
            c.log_event(self.p, "evidence", task="T-1", data={"step": 1, "cmd": CMD, "result": result, "s": s})

    def typical(self, **kw):
        return selfcheck.typical_of(self.p, self.now, **kw)

    def test_a_command_takes_the_median_of_its_passing_runs(self):
        for s in (10, 30, 20):
            self.check(s)
        self.assertEqual(self.typical(cmd=CMD), 20)

    def test_under_three_passing_runs_there_is_no_typical(self):
        self.check(10)
        self.check(20)
        self.assertIsNone(self.typical(cmd=CMD))

    def test_a_red_run_never_counts(self):
        for s in (10, 20, 30):
            self.check(s)
        self.check(999, exit=1)  # the command's own red run
        self.evidence(888, result="✗ exit 1 · FAILED (failures=1)")  # a red evidence line
        with self.at(600):  # a red run stops early: the green command's own seconds in it don't count either
            c.log_event(self.p, "check_run", data={"results": [{"cmd": CMD, "exit": 0, "s": 777},
                                                               {"cmd": "other", "exit": 1, "s": 1}]})
        self.assertEqual(self.typical(cmd=CMD), 20)

    def test_timed_evidence_counts_and_untimed_evidence_does_not(self):
        self.evidence(10)
        self.evidence(20)
        with self.at(600):
            c.log_event(self.p, "evidence", task="T-1", data={"step": 1, "cmd": CMD, "result": "exit 0"})
        self.assertIsNone(self.typical(cmd=CMD), "two timed runs and an untimed one: under 3, no typical")
        self.check(30)
        self.assertEqual(self.typical(cmd=CMD), 20)

    def test_a_cached_pass_is_not_a_timed_run(self):
        self.check(10)
        self.check(20)
        with self.at(600):  # a gate reused from an earlier pass: s is 0 and it carries its since
            c.log_event(self.p, "check_run", data={"results": [{"cmd": CMD, "exit": 0, "s": 0.0,
                                                               "since": "d9ea18a01", "tree": "t"}]})
        self.assertIsNone(self.typical(cmd=CMD))
        self.check(30)
        self.assertEqual(self.typical(cmd=CMD), 20)

    def test_only_the_last_twenty_passing_runs_count(self):
        for s in range(1, 26):  # oldest first: the last 20 are 6..25, whose median is 16
            self.check(s, ago=(26 - s) * 60)
        self.assertEqual(self.typical(cmd=CMD), 16)

    def test_runs_older_than_a_week_do_not_count(self):
        for _ in range(3):
            self.check(10, ago=8 * 86400)
        self.assertIsNone(self.typical(cmd=CMD))
        for _ in range(3):
            self.check(10)
        self.assertEqual(self.typical(cmd=CMD), 10)

    def test_an_event_is_its_typical_s(self):
        for s in (5, 7, 9):
            c.log_event(self.p, "ship_test", data={"cmd": "x", "exit": 0, "s": s})
        self.assertEqual(self.typical(event="ship_test"), 7)
        self.assertEqual(self.typical(event="ship_test"), selfcheck.typical_s(self.p, "ship_test", self.now))

    def test_the_train_is_the_median_of_its_land_train_seconds(self):
        for sec in (100, 300):
            c.log_event(self.p, "land_train", data={"land": "L1", "train": 1, "lanes": ["T-1"], "seconds": sec})
        self.assertIsNone(self.typical(train=True), "two trains: no typical yet")
        c.log_event(self.p, "land_train", data={"land": "L2", "train": 2, "lanes": ["T-2"], "seconds": 200})
        self.assertEqual(self.typical(train=True), 200)

    def test_failed_or_empty_trains_do_not_establish_a_successful_typical(self):
        for extra in (dict(lanes=[]), dict(lanes=["T-1"], exit=1), dict(lanes=["T-1"], seconds=True)):
            data = dict(seconds=4)
            data.update(extra)
            c.log_event(self.p, "land_train", data=data)
        self.assertIsNone(self.typical(train=True))

    def test_bad_timings_and_nonzero_evidence_are_not_history(self):
        for value in (-1, 0, True, 82):
            self.evidence(value, result="exit 1" if value == 82 else "exit 0")
        self.assertIsNone(self.typical(cmd=CMD))

    def test_over_typical_needs_both_the_ratio_and_the_seconds(self):
        self.assertFalse(selfcheck.over_typical(100, None), "no typical: never over")
        self.assertFalse(selfcheck.over_typical(150, 100), "exactly 1.5x is not past it")
        self.assertFalse(selfcheck.over_typical(151, 100), "past 1.5x but only 51 s over: SLOW_OVER_S is 60")
        self.assertTrue(selfcheck.over_typical(161, 100))
        self.assertFalse(selfcheck.over_typical(16, 10), "1.6x of a 10 s typical is 6 s over: not a slow job")
        self.assertFalse(selfcheck.over_typical(900, 600))
        self.assertTrue(selfcheck.over_typical(901, 600))
