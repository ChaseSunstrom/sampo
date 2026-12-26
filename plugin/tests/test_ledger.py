"""T-6821 step 6 (T-6316): the lead's calls per lane are measured from the ledger, not from transcripts. T-5708's
lanes.landing already counts the lead's subagent stops between a builder's return and its landing; this pins that count
per lane, over several lanes, and leaves the pilot's own events out. Built, not re-built: the measure is T-5708's."""
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo import core as c
from sampo import lanes

LEAD = "sess-lead"


class FullSuiteCommands(unittest.TestCase):
    def test_deadlines_and_worker_counts_do_not_narrow_full_coverage(self):
        from sampo import ledger
        for cmd in ("python3 plugin/tests/run.py -j 1 --timeout 520 --deadline 1650",
                    "tests/run.py --deadline=900 --timeout=90 -j2",
                    "python3 ./plugin/tests/run.py --whole"):
            self.assertTrue(ledger._full_suite(cmd), cmd)
            self.assertTrue(ledger._complete_results({"results": [{"cmd": cmd, "exit": 0}]}))
            for suffix in (" test_cpu", " -k unit", " --estimate", " --last", " --shard=1/2",
                           " -p test.py", " --timeout=0", " --deadline=no", " -j", " || true", "\ntrue"):
                self.assertFalse(ledger._full_suite(cmd + suffix), suffix)
                self.assertFalse(ledger._complete_results({"results": [{"cmd": cmd + suffix, "exit": 0}]}))
        for cmd in ("python3 /tmp/other/plugin/tests/run.py", "other/tests/run.py", "echo plugin/tests/run.py",
                    "UNRELATED=x python3 plugin/tests/run.py", "python3 ../plugin/tests/run.py",
                    "SAMPO_CACHE_FULL=1 python3 plugin/tests/run.py"):
            self.assertFalse(ledger._full_suite(cmd), cmd)


class LeadCallsPerLane(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.t0 = int(time.time()) - 3600
        self.clock = {"t": self.t0}
        patch = mock.patch.object(c, "now", lambda: c.iso(self.clock["t"]))
        patch.start()
        self.addCleanup(patch.stop)

    def at(self, minutes):
        self.clock["t"] = self.t0 + minutes * 60

    def lead_calls(self, tid, n):
        for _ in range(n):
            c.log_event(self.p, "subagent", task=tid, data={}, session=LEAD)

    def test_the_lead_calls_between_a_return_and_its_landing_are_counted_per_lane(self):
        c.log_event(self.p, "builder_mark", task="T-0001", data={"returned": True}, session=LEAD)
        self.at(1)
        self.lead_calls("T-0001", 3)
        self.at(5)
        c.log_event(self.p, "lane_landed", task="T-0001", data={}, session=LEAD)
        c.log_event(self.p, "builder_mark", task="T-0002", data={"returned": True}, session=LEAD)
        self.at(6)
        c.log_event(self.p, "lane_landed", task="T-0002", data={}, session=LEAD)
        landing = lanes.landing(self.p)
        self.assertEqual(landing["landed"], 2)
        self.assertEqual(landing["turns_per_lane"], 1.5, "3 lead calls on one lane and none on the other: mean 1.5")

    def test_a_pilot_call_is_not_a_lead_call(self):
        c.log_event(self.p, "builder_mark", task="T-0001", data={"returned": True}, session=LEAD)
        self.at(1)
        c.log_event(self.p, "subagent", task="T-0001", data={}, session="pilot-T-0001")
        self.at(2)
        c.log_event(self.p, "lane_landed", task="T-0001", data={}, session=LEAD)
        self.assertEqual(lanes.landing(self.p)["turns_per_lane"], 0.0)

    def test_the_stats_verb_prints_the_count_it_read_from_the_ledger(self):
        c.log_event(self.p, "builder_mark", task="T-0001", data={"returned": True}, session=LEAD)
        self.at(1)
        self.lead_calls("T-0001", 2)
        self.at(2)
        c.log_event(self.p, "lane_landed", task="T-0001", data={}, session=LEAD)
        out = self.fm("lane", "stats").stdout
        self.assertIn("lead turns per landed lane: 2.0", out)


if __name__ == "__main__":
    unittest.main()
