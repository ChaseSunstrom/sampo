"""T-1157: fm todo lists what only the user can do, each with what to type, and drops what is resolved."""
import json
import re
import unittest

from helpers import ForemanTestCase

from sampo import core as c


class Todo(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("task", "new", "One", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "x", "--focus")
        self.p = c.find_project(self.repo)

    def pend(self, items):
        meta = c.read_meta(self.p)
        meta["pending_approvals"] = items
        c.write_meta(self.p, meta)

    def test_empty_is_one_line(self):
        self.assertEqual(len(self.fm("todo").stdout.strip().splitlines()), 1)
        self.assertEqual(json.loads(self.fm("todo", "--json").stdout)["todo"], [])

    def test_pending_ask_and_user_block_listed_then_ask_gone_when_granted(self):
        self.pend([{"task": "T-0001", "allow": ["publish"], "why": "ship it", "session": "s", "at": c.now()}])
        self.fm("capture", "Two")
        self.fm("task", "block", "T-0002", "waiting on the user to log in")
        out = self.fm("todo").stdout
        self.assertIn("T-0001", out)
        self.assertIn("publish", out)
        self.assertIn("ship it", out)
        self.assertIn("yes", out)
        self.assertIn("T-0002", out)
        self.assertIn("log in", out)
        self.pend([])  # the user's yes: the hook consumes the request
        out = self.fm("todo").stdout
        self.assertNotIn("publish", out)
        self.assertIn("T-0002", out)

    def test_block_not_for_the_user_is_not_listed(self):
        self.fm("capture", "Two")
        self.fm("task", "block", "T-0002", "flaky network")
        self.assertNotIn("T-0002", self.fm("todo").stdout)

    def test_outward_decision_listed_and_json(self):
        self.fm("decide", "publish the beta", "--why", "w", "--kind", "outward")
        self.fm("decide", "rename a var", "--why", "w")
        out = json.loads(self.fm("todo", "--json").stdout)["todo"]
        self.assertEqual([e["kind"] for e in out], ["decision"])
        self.assertIn("publish the beta", out[0]["text"])
        self.assertIn("sampo decide --review", out[0]["command"])

    def test_reversed_decision_not_listed(self):
        self.fm("decide", "publish the beta", "--why", "w", "--kind", "outward")
        self.fm("decide", "hold the beta", "--why", "w", "--reverses", "publish the beta")
        self.assertNotIn("publish the beta", self.fm("todo").stdout)

    def test_old_decisions_counted_not_listed(self):
        self.fm("decide", "publish the beta", "--why", "w", "--kind", "outward")
        path = c.os.path.join(self.p.dir, "decisions.md")
        s = open(path).read()
        open(path, "w").write(re.sub(r"\| \d{4}-\d\d-\d\d \|", "| 2000-01-01 |", s))
        out = self.fm("todo").stdout
        self.assertNotIn("publish the beta", out)
        self.assertIn("1 older: sampo decide --review", out)

    def test_expired_ask_says_ask_again(self):
        self.pend([{"task": "T-0001", "allow": ["publish"], "why": "w", "session": "s", "at": "2000-01-01T00:00:00Z"}])
        out = self.fm("todo").stdout
        self.assertIn("expired: ask again", out)
        self.assertNotIn("reply", out)

    def test_a_refused_steer_never_settles_a_costly_decision_it_names(self):  # T-4917 review (maintainer)
        self.fm("decide", "Keep the gate on every merge", "--kind", "costly")
        self.fm("decide", "Gates may go", "--cites", "user steer 2026-11-20: gone", "--revisited", "gate on every merge")
        out = json.loads(self.fm("todo", "--json").stdout)["todo"]  # the steer's quote is too short: it settles nothing
        self.assertTrue(any("Keep the gate on every merge" in e["text"] for e in out), out)

    def test_user_words_and_no_false_matches(self):
        self.fm("capture", "Two")
        self.fm("capture", "Three")
        self.fm("task", "block", "T-0002", "needs credentials")
        self.fm("task", "block", "T-0003", "hit the token limit")
        out = self.fm("todo").stdout
        self.assertIn("T-0002", out)
        self.assertNotIn("T-0003", out)

    def test_queued_grants_come_first_with_what_they_unblock(self):  # T-2374
        self.pend([{"task": "T-0001", "allow": ["publish"], "why": "ship it", "session": "s", "at": c.now()}])
        self.fm("capture", "Two")
        self.fm("task", "block", "T-0002", "waiting on the user to log in")
        b = c.find_brief(self.p, "T-0001")
        b.set_section("Grant requests", '- [queued] {"alts":[],"at":"2026-01-01T00:00:00Z","cats":["plugin"],'
                                        '"fallback":"","miss":null,"pin":"a@m","what":"","why":"needs a"}\n')
        c.save_brief(self.p, b)
        out = json.loads(self.fm("todo", "--json").stdout)["todo"]
        self.assertEqual([e["kind"] for e in out][:2], ["grant", "ask"])
        self.assertIn("One", out[0]["unblocks"])
        self.assertIn("a@m", out[0]["command"])
        text = self.fm("todo").stdout
        self.assertLess(text.index("grant:"), text.index("ask:"))
        self.assertIn("unblocks", text)


if __name__ == "__main__":
    unittest.main()
