"""T-5225. Stop's own project record feeds the measure reader and the weekly status line."""
# map-links: plugin/lib/sampo/holdscore.py plugin/lib/sampo/measure.py plugin/lib/sampo/cli.py
import json
import os
import time
from unittest import mock

from test_concerns_hold import Case
from sampo import concerns, core as c, measure


class HoldMeasures(Case):
    def test_a_real_stop_scores_at_one_hour_and_status_reports_without_tasks(self):
        self.assertNotIn("Holds", self.fm("status").stdout)
        self.prompt()
        cid = self.book()
        self.assertTrue(self.held(self.stop()))
        event, = c.ledger_events(self.p, ("concern_hold",))
        self.assertEqual(event["data"]["concerns"], [cid])
        at = c.parse_ts(event["ts"]).timestamp()
        self.assertIsNone(measure.summary(self.p, "ignored-holds", 7, at + 3599)["value"])
        self.assertEqual(measure.summary(self.p, "ignored-holds", 7, at + 3600)["value"], 1)
        self.assertEqual(measure.summary(self.p, "false-holds", 7, at + 3600)["value"], 0)
        self.assertIn("1 pending", self.fm("status").stdout)
        self.assertNotIn("Holds", self.fm("status", "--line").stdout)

    def test_false_share_and_ignored_count_exclude_pending_and_use_their_own_bounds(self):
        self.make_task()
        self.assertNotIn("Holds (7 d)", self.fm("status").stdout)
        now = time.time()
        ids = [self.book(str(i), f"private concern {i}", at=c.iso(now - 8000)) for i in range(4)]
        c.log_event(self.p, "concern_hold", ts=c.iso(now - 7200), data={"concerns": ids[:3]})
        c.log_event(self.p, "concern_hold", ts=c.iso(now - 600), data={"concerns": ids[3:]})
        for cid, kind in zip(ids, ("split", "answer")):
            c.append_line(os.path.join(self.p.dir, concerns.CONCERNS),
                          json.dumps(dict(event=kind, concern=cid, ts=c.iso(now - 7000))))
        for name, value, bound in (("false-holds", 0.33, "0.33"), ("ignored-holds", 1, "0")):
            got = self.fm("measure", name, "--max", bound, "--json", check=False)
            self.assertEqual(got.returncode, 1)
            data = json.loads(got.stdout)
            self.assertEqual((data["median"], data["verdict"]), (value, "misses --max " + bound))
            self.assertNotIn("private concern", got.stdout)
            self.assertIn(data["unit"], self.fm("measure", name, "--max", "1").stdout)
        lines = [s for s in self.fm("status").stdout.splitlines() if s.startswith("Holds")]
        self.assertEqual(len(lines), 1)
        for word in ("7 d", "1 acted", "1 false", "1 ignored", "1 pending"):
            self.assertIn(word, lines[0])

    def test_help_names_the_four_project_measures(self):
        text = self.fm("measure", "--help").stdout
        for name in ("avoidable-steers", "avoidable-steers-change", "false-holds", "ignored-holds"):
            self.assertIn(name, text)

    def test_no_scored_holds_cannot_pass_a_zero_bound(self):
        for name in ("false-holds", "ignored-holds"):
            got = self.fm("measure", name, "--max", "0", "--json", check=False)
            self.assertEqual(got.returncode, 1)
            self.assertIsNone(json.loads(got.stdout)["median"])

    def test_a_broken_hold_reader_does_not_break_status(self):
        from sampo import cli, holdscore
        with mock.patch.object(holdscore, "score", side_effect=OSError("broken")) as read, mock.patch("builtins.print") as output:
            cli._holds_line(self.p)
        read.assert_called_once()
        output.assert_not_called()
