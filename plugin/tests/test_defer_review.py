"""T-5263. The hourly tick revives due work, preserving a new hold, unfinished captures and Genesis inputs."""
# map-links: plugin/lib/sampo/deferral.py, plugin/lib/sampo/night.py, plugin/lib/sampo/cli.py
import datetime
import json
import os
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase
from sampo import blocked, cli, core as c, deferral, night


class Fixture(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.record = Path(self.p.dir, "deferred_review.json")

    def seed(self, n, condition="", reason="pending", ac=True, **meta):
        tid = f"T-{n:04d}"
        b = c.Brief.new(tid, "Fixture " + tid, "FEATURE", "S", status="deferred")
        b.meta.update(meta)
        if ac:
            b.add_ac("test passes", "true")
        if condition:
            b.meta["revisit"] = condition
        b.append_log("deferred: " + reason + (f" (revisit {condition})" if condition else ""))
        c.save_brief(self.p, b)
        return tid

    def get(self, tid):
        return c.find_brief(self.p, tid)


class Review(Fixture):
    def test_hourly_tick_with_a_broken_blocked_review_and_a_capture(self):
        self.fm("capture", "Export the weekly report as CSV")
        self.fm("task", "defer", "T-0001", "waiting for interest", "--until", "match")
        self.fm("capture", "export weekly reports as a CSV, a customer asked")
        f = Path(self.repo, "contract")
        f.write_text("one")
        changed = self.seed(2, deferral.parse(self.repo, "when contract changes"))
        f.write_text("two")
        self.seed(3, status="dropped")
        closed = self.seed(4, "closed T-3")
        waiting = self.seed(5, "closed T-6")
        held = self.seed(6, "2020-01-01", source="genesis-anticipation")
        with mock.patch.object(blocked, "due", side_effect=OSError("busy")):
            result = {"notes": []}
            night._review_tasks(self.p, result)
            self.assertEqual(set(result["revived"]), {"T-0001", changed, closed})
            self.assertIn("busy", str(result["notes"]))
            self.assertNotIn(held, self.record.read_text())
            self.assertFalse(deferral.review_due(self.p))
            previous = c.parse_ts(json.loads(self.record.read_text())["at"])
            with mock.patch.object(c, "clock", return_value=previous + datetime.timedelta(minutes=59)):
                skipped = {"notes": []}
                night._review_tasks(self.p, skipped)
                self.assertNotIn("revived", skipped)
            with mock.patch.object(c, "clock", return_value=previous + datetime.timedelta(hours=1)):
                self.assertTrue(deferral.review_due(self.p))
        self.assertEqual(self.get("T-0001").status, "captured")
        for tid in (changed, closed):
            self.assertEqual(self.get(tid).status, "planned")
            self.assertNotIn("revisit", self.get(tid).meta)
            self.assertIn("revived:", self.get(tid).section("Log"))
        self.assertEqual(self.get(waiting).status, "deferred")
        self.assertEqual(self.get(held).status, "deferred")
        events = list(c.ledger_events(self.p, ("task_revived",)))
        self.assertCountEqual([r["task"] for r in events], result["revived"])

    def test_check_lists_far_overdue_and_bare_but_never_genesis_and_dry_run_changes_nothing(self):
        far = self.seed(1, (datetime.date.today() + datetime.timedelta(days=8)).isoformat())
        late = self.seed(2, "2020-01-01")
        bare = self.seed(3)
        held = self.seed(4, source="genesis-anticipation")
        waiting = self.seed(5, "match")
        result = self.fm("deferred", "check", check=False)
        self.assertEqual(result.returncode, 1)
        for tid in (far, late, bare):
            self.assertIn(tid, result.stdout)
        for tid in (held, waiting):
            self.assertNotIn(tid, result.stdout)
        listed = self.fm("deferred", "list").stdout
        self.assertIn(waiting, listed)
        self.assertNotIn(held, listed)
        preview = self.fm_json("deferred", "review", "--dry-run")
        self.assertEqual([x["id"] for x in preview["revived"]], [late])
        self.assertFalse(self.record.exists())
        self.assertEqual(self.get(late).status, "deferred")
        for tid in (far, bare):
            self.fm("task", "defer", tid, "waiting", "--until", "match")
        self.fm("deferred", "review")
        self.assertEqual(self.get(late).status, "planned")
        self.assertFalse(deferral.check(self.p))
        self.fm("deferred", "check")

    def test_unrecognized_conditions_are_reported_and_never_revived(self):
        ids = [self.seed(i, text) for i, text in enumerate(("!", "2026-15-33", "usage under 0"), 1)]
        review = deferral.review(self.p)
        self.assertEqual(sorted(review["bare"]), ids)
        self.assertFalse(review["revived"])

    def test_concurrent_change_survives_an_old_snapshot_and_a_corrupt_record_is_rechecked(self):
        tid = self.seed(1, "2020-01-01")
        self.record.write_text("{")
        self.assertTrue(deferral.review_due(self.p))
        real = cli.mutate
        def racing(*args, **kw):
            b = self.get(tid)
            b.meta["revisit"] = "match"
            c.save_brief(self.p, b)
            return real(*args, **kw)
        with mock.patch.object(cli, "mutate", side_effect=racing):
            self.assertFalse(deferral.review(self.p)["revived"])
        self.assertEqual(self.get(tid).meta["revisit"], "match")
        self.assertEqual(self.get(tid).status, "deferred")
        self.assertFalse(list(c.ledger_events(self.p, ("task_revived",))))
