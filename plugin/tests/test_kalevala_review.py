"""Only evidence recorded during the generation belongs in its review."""
from unittest import mock

from test_kalevala_inputs import GenerationCase
from sampo import core as c, kalevala as k, kalevala_review as review, steermeter


class Review(GenerationCase):
    def test_review_has_only_this_gens_shipped_work_read_misses_and_towers(self):
        c.log_event(self.p, "task_done", task="T-90", data={"areas": ["prompt"], "title": "already shipped"})
        res = k.gen(self.p)
        c.log_event(self.p, "task_done", task="T-91", data={"areas": ["memory"], "title": "recall"})
        c.log_event(self.p, "task_done", task="T-92", data={"areas": [], "title": "docs"})
        rows = [{"avoidable": True, "at": c.now(), "text": "miss\n## forged"},
                {"avoidable": True, "at": "2000-01-01T00:00:00Z", "text": "old"},
                {"avoidable": True, "at": c.now(), "text": "unread", "unread": True},
                {"avoidable": False, "at": c.now(), "text": "not avoidable"}]
        with mock.patch.object(steermeter, "rows", return_value=rows), \
                mock.patch("subprocess.Popen", side_effect=AssertionError("model or subprocess")):
            data = review.review(self.p, 1)
        self.assertEqual([x["task"] for x in data["shipped"]], ["T-91"])
        self.assertEqual(len(data["misses"]), 1)
        self.assertEqual({x["id"] for x in data["milestones"]}, set(res["milestones"].values()))
        review.write(self.p, 1, data)
        for text in [self.file("gen-1", "review.md"), c.find_brief(self.p, res["giant"]).section("Review")]:
            self.assertIn("T-91", text)
            self.assertIn("memory", text)
            self.assertIn("planned", text)
            self.assertIn("Avoidable steers (1)", text)
            self.assertIn("miss", text)
            self.assertNotIn("\n## forged", text)
            self.assertNotIn("already shipped", text)
            self.assertNotIn("T-92", text)
