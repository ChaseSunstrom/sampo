"""T-13603 (part of T-10242): `sampo runway [--json]` on a live project: the queue, the urgent count, closes per day
(7 d and 24 h), arrivals per day and a one-line verdict; help --all lists it under Reports."""
import json
import os
import time

from helpers import ForemanTestCase

from sampo import core as c


class RunwayCli(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def seed(self, rows):
        """rows: (days ago, event, task); written raw, oldest first."""
        with open(os.path.join(self.p.dir, "ledger.jsonl"), "a", encoding="utf-8") as f:
            for d, ev, task in rows:
                f.write(json.dumps({"ts": c.iso(time.time() - d * 86400), "event": ev, "task": task, "data": {}}) + "\n")

    def test_prints_the_queue_the_rates_and_a_verdict(self):
        self.fm("task", "new", "first thing", "--type", "FIX", "--tier", "S")
        self.seed([(6, "task_new", "T-9001"), (5, "capture", "T-9001"), (4, "task_done", "T-9001"),
                   (3, "task_new", "T-9002"), (2, "task_done", "T-9002"), (1, "task_done", "T-9003")])
        out = self.fm("runway").stdout
        for want in ("Queue:", "Urgent:", "Closes/day", "Unverified closes", "Arrivals/day", "Verdict:"):
            self.assertIn(want, out)

    def test_json_carries_the_same_fields(self):
        self.seed([(6, "task_new", "T-9001"), (4, "task_done", "T-9001")])
        d = json.loads(self.fm("runway", "--json").stdout)
        for k in ("queue", "urgent", "closes_per_day_7d", "closes_per_24h", "arrivals_per_day", "arrivals_per_24h",
                  "days_to_drain", "verdict"):
            self.assertIn(k, d)

    def test_help_all_lists_it_under_reports(self):
        text = self.fm("help", "--all").stdout
        self.assertIn("runway", text)
        self.assertLess(text.index("Reports"), text.index("runway"))

    def test_closes_without_proof_cannot_forecast_delivery(self):
        self.fm("task", "new", "Check delivery", "--type", "FIX", "--tier", "S")
        self.seed([(7, "task_new", "T-9001")] + [(0.1, "task_done", f"T-{i+1000}") for i in range(40)])
        d = json.loads(self.fm("runway", "--json").stdout)
        self.assertEqual(d["closes_per_24h"], 0)
        self.assertEqual(d["unverified_closes_7d"], {}, "a missing task is not a close")
        self.assertIsNone(d["days_to_drain"])
