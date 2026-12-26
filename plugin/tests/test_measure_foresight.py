"""T-5235. Foresight event windows survive local prediction file rotation."""
# map-links: plugin/lib/sampo/measure.py plugin/lib/sampo/ahead.py
import json
from unittest import mock

from test_ahead import Ahead, book, stamp
from sampo import ahead, core as c


class Foresight(Ahead):
    def share(self, name, want):
        args = ("measure", "foresight-" + name, "--window", "1")
        got = self.fm(*args, "--json")
        row = json.loads(got.stdout)
        self.assertEqual((row["median"], row["unit"]), (want, "share"))
        self.assertEqual(self.fm(*args, "--min", ".9", check=False).returncode, 1)
        self.assertIn(str(want), self.fm(*args, "--min", str(want)).stdout)

    def test_projection_and_windows_survive_trim(self):
        for i, how in enumerate(("woke", "stale", "captured", "dropped")):
            book(self.p, str(i), hours=1, text="private prediction")
            ahead.act(self.p, str(i), how, session="s1", why="private explanation")
        book(self.p, "5", hours=8, kind="tell")
        ahead.settle(self.p)
        self.hits["unpushed"] = "pending"
        self.steer("private reply", hours=.5)
        self.model("YES", "NO", "unknown", "unknown", "unknown", "unknown")
        ahead.score(self.p)
        ahead.score(self.p)
        events = list(c.ledger_events(self.p, ("ahead_score", "ahead_acted")))
        self.assertEqual(len(events), 10)
        self.assertNotIn("private", json.dumps(events))
        acted, scored = [next(e["data"] for e in events if e["event"] == k and e["data"]["row"] == "0")
                          for k in ("ahead_acted", "ahead_score")]
        base = dict(probe="unpushed", row="0", root="R1")
        self.assertEqual(acted, dict(base, verdict="confirmed", kind="do", session="s1", how="woke"))
        self.assertEqual(scored, dict(base, outcome="said_anyway", elsewhere=False))
        c.log_event(self.p, "ahead_acted", data=acted, ts=stamp(48))
        c.log_event(self.p, "ahead_score", data=scored, ts=stamp(48))
        with mock.patch.object(ahead, "ROWS_MAX", 100), mock.patch.object(ahead, "ROWS_KEEP", 50):
            self.assertTrue(ahead.trim(self.p))
        self.assertFalse(self.rows())
        self.share("acted", .5)
        self.share("right", .5)
        self.share("scored", .4)

    def test_empty_needs_a_bound_to_fail(self):
        for metric in ("acted", "right", "scored"):
            args = ("measure", "foresight-" + metric)
            self.assertIn("no ", self.fm(*args).stdout)
            self.assertEqual(self.fm(*args, "--min", "0", check=False).returncode, 1)
