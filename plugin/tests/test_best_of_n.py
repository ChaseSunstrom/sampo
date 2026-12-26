"""T-4192. Observed prefixes of the same local, serial Smith search. No parallel builders."""
# map-links: plugin/lib/sampo/smith.py plugin/lib/sampo/localruns.py plugin/lib/sampo/lanes.py
import json
import time
from unittest import mock

from test_code import CodeCase, RIGHT, RUN, WRONG1, journal_text, plan
from helpers import ForemanTestCase
from sampo import core as c, landlock, localruns


class SearchRun(CodeCase):
    def test_second_green_stops_drawing_and_one_owner_runs_the_live_verify(self):
        available, why = landlock.available()
        if not available:
            self.skipTest(why)
        fake = self.serve("openai", plan(), WRONG1, RIGHT, RUN)
        self.code("make calc.add add", "--model", "fake", "--no-commit", "--search", "5")
        self.assertEqual(len(fake.seen), 4)
        self.assertEqual(self.task()["status"], "done")
        self.assertIn("return a + b", self.calc())
        records = [json.loads(line) for line in journal_text(self).splitlines()]
        self.assertEqual([row["outcome"] for row in records if row.get("event") == "candidate"], ["red", "green"])
        self.assertEqual(sum(row["kind"] == "start" for row in records), 1)
        self.assertTrue(any(row["kind"] == "verify" and row["label"] == "verify" and not row["failed"] for row in records))
        result = self.fm_json("lane", "local", "--stats")["search"]
        self.assertEqual(result["paired"], 1)
        self.assertEqual(result["rates"], {"1": 0, "3": 1, "5": 1})
        self.assertNotIn("calc", json.dumps(result))

    def test_repeat_then_success_still_reports_the_first_search_as_incomplete(self):
        available, why = landlock.available()
        if not available:
            self.skipTest(why)
        self.serve("openai", plan(), WRONG1, WRONG1, WRONG1, RIGHT, RUN)
        self.code("make calc.add add", "--model", "fake", "--no-commit", "--search", "5")
        self.assertEqual(self.task()["status"], "done")
        result = self.fm_json("lane", "local", "--stats")["search"]
        self.assertEqual((result["paired"], result["incomplete"]), (0, 1))
        self.assertIsNone(result["rates"]["5"])

    def test_no_opt_in_no_measurement(self):
        self.serve("openai", plan(), RIGHT, RUN)
        self.code("make calc.add add", "--model", "fake", "--no-commit")
        result = self.fm_json("lane", "local", "--stats")["search"]
        self.assertEqual(result["paired"], 0)
        self.assertIsNone(result["rates"]["1"])


class Prefixes(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_identical_cohort_and_no_credit_for_retries_timeouts_or_absent_prefixes(self):
        now = int(time.time())
        for tid, first in enumerate((1, 3, 4, 0, None, False, 6), 1):
            c.log_event(self.p, "local_search", task=f"T-{tid:04d}", data={"n": 5, "first_green": first}, ts=c.iso(now))
        for tid, offset in ((4, 0), (5, 0), (8, 60), (9, -86401)):
            c.log_event(self.p, "local_search", task=f"T-{tid:04d}", data={"n": 5, "first_green": 1}, ts=c.iso(now + offset))
        result = localruns.search_rates(self.p, 1, now)
        self.assertEqual((result["paired"], result["incomplete"]), (4, 3))
        self.assertEqual(result["rates"], {"1": 0.25, "3": 0.5, "5": 0.75})
        with mock.patch.object(localruns.time, "time", return_value=now):
            text = localruns.stats_text(self.p, days=1)
        self.assertIn("4 paired tasks", text)
        self.assertIn("N=3 50%", text)
        self.assertIn("3 incomplete", text)

    def test_missing_observations_never_report_zero_success(self):
        with mock.patch.object(c, "ledger_events", return_value=[]):
            self.assertIn("no paired tasks", localruns.stats_text(self.p))
