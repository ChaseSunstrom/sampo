"""T-5234. Delayed project-wide evidence must not mute a useful class for another session's unrelated message."""
# map-links: plugin/lib/sampo/ahead.py
import json
import os
from unittest import mock

from test_ahead import Ahead, book, stamp
from sampo import ahead, core as c, steermeter


class Elsewhere(Ahead):
    def message(self, sid, text, age):
        row = dict(session=sid, uuid=text, at=stamp(age), text=text, kind="steer", root="R1")
        c.append_line(os.path.join(self.p.dir, steermeter.STEERS), json.dumps(row))

    def test_wait_for_own_session_then_use_first_other_inside_window(self):
        book(self.p, "recent", hours=.2)
        book(self.p, "earlier", hours=1)
        self.message("s2", "related later correction", .65)
        self.message("s3", "first correction from elsewhere", .8)
        self.message("s4", "another recent request", .1)
        self.model("YES")
        self.assertEqual(ahead.score(self.p)["scored"], 1)
        self.assertIn("first correction from elsewhere", str(self.prompts[0]))
        self.assertNotIn("outcome", self.rows()[0])
        self.assertTrue(self.rows()[1]["elsewhere"])
        self.assertEqual(self.rows()[1]["outcome"], "hit")

    def test_own_session_wins_and_a_woken_row_counts_as_said_anyway(self):
        book(self.p, hours=1)
        ahead.act(self.p, "A-1", "woke", session="s1")
        self.message("s2", "an earlier unrelated message", .9)
        self.message("s1", "please finish this item", .6)
        self.model("YES")
        ahead.score(self.p)
        self.assertIn("please finish this item", str(self.prompts[0]))
        self.assertEqual(self.rows()[0]["outcome"], "said_anyway")
        self.assertFalse(self.rows()[0].get("elsewhere"))

    def test_other_sessions_outside_window_do_not_prevent_stale(self):
        book(self.p, hours=7)
        self.message("s2", "too late for that prediction", 6)
        self.model("YES")
        self.assertEqual(ahead.score(self.p)["stale"], 1)
        self.assertFalse(self.prompts)

    def test_elsewhere_miss_does_not_mute_before_or_after_trim(self):
        self.hits["unpushed"] = "pending"
        for i in range(11):
            book(self.p, f"A-{i}", hours=1)
        self.message("s2", "independent question over here", .9)
        self.model(*(["NO"] * 10 + ["YES"]))
        for _ in range(3):
            ahead.score(self.p)
        self.assertEqual([r.get("outcome") for r in self.rows()], ["miss"] * 10 + ["hit"])
        self.assertEqual(ahead.classes(self.p)[0]["scored"], 1)
        with mock.patch.object(ahead, "ROWS_MAX", 100), mock.patch.object(ahead, "ROWS_KEEP", 50):
            self.assertTrue(ahead.trim(self.p))
        cls, = ahead.classes(self.p)
        self.assertEqual((cls["hit"], cls["miss"], cls["muted"]), (1, 0, False))
