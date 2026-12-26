"""Exercise the CLI in a new project, then train and score local synthetic outcomes."""
# map-links: plugin/lib/sampo/steward_exam.py, plugin/lib/sampo/steward.py, plugin/lib/sampo/cli.py
import json

from helpers import SampoTestCase
from test_steward_exam import Exam
from sampo import core as c, steward_head as head


class Status(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def test_status_distinguishes_no_data_from_a_scored_local_head(self):
        empty = json.loads(self.fm("steward", "status", "--json").stdout)
        self.assertEqual(empty["source"], "priors only")
        self.assertEqual(set(empty["heads"]), set(head.HEADS))
        self.assertIsNone(empty["heads"]["intake-type"]["heldout"])
        self.assertIsNone(empty["last_train"])
        self.assertIn("stall", empty["rules"])
        Exam.plant(self, self.p)
        self.fm("steward", "train")
        exam = json.loads(self.fm("steward", "exam", "--json").stdout)
        result = json.loads(self.fm("steward", "status", "--json").stdout)
        self.assertEqual(result["source"], "local")
        self.assertEqual(result["exam"], exam["run"])
        self.assertTrue(c.parse_ts(result["last_train"]))
        row = result["heads"]["intake-type"]
        self.assertEqual((row["rows"], row["heldout"], row["rule"], row["mode"]), (20, 1, .5, "shadow"))
        self.assertEqual(row["p50_ms"], exam["heads"]["intake-type"]["p50_ms"])
        self.assertIn("100.0% vs 50.0%", self.fm("steward", "status").stdout)

    def test_status_never_prints_untrusted_exam_text_or_invented_scores(self):
        c.log_event(self.p, "steward_exam", data=dict(run="PRIVATE", heads={"intake-type": {
            "heldout": True, "rule": 8, "p50_ms": -1, "baseline": "PRIVATE"}}))
        text = self.fm("steward", "status", "--json").stdout
        self.assertNotIn("PRIVATE", text)
        row = json.loads(text)["heads"]["intake-type"]
        self.assertEqual((row["heldout"], row["rule"], row["p50_ms"]), (None, None, None))
