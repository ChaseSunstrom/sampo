"""T-5925: `fm task dissent ID resolve` answers a group of objections in one call and prints only what is left: the count,
not every open objection again (about 2 KB per call, 9 calls to clear two tasks). `resolve all "<how>"` answers every
open objection in one call, with one reason for the group."""
import json

from helpers import ForemanTestCase


class DissentResolveBatch(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        for text in ("cache is not cleared on logout", "token lacks expiry", "tests skip the timeout path", "typo in docs"):
            self.fm("task", "dissent", self.tid, "add", text)

    def open_numbers(self):
        out = json.loads(self.fm("task", "dissent", self.tid, "--json").stdout)
        return [x["n"] for x in out["open"]]

    def test_resolve_prints_the_count_left_not_every_open_objection(self):
        out = self.fm("task", "dissent", self.tid, "resolve", "1,2", "adopted: noted in the plan").stdout
        self.assertIn("2 open objection(s) left", out)
        self.assertNotIn("token lacks expiry", out, "the open objections are not reprinted after a resolve")
        self.assertNotIn("typo in docs", out)
        self.assertEqual(self.open_numbers(), [3, 4], "numbers are stable: only 1 and 2 were answered")

    def test_resolve_all_answers_every_open_objection_in_one_call(self):
        self.fm("task", "dissent", self.tid, "resolve", "2", "adopted: noted")  # one already answered
        out = self.fm("task", "dissent", self.tid, "resolve", "all", "rejected: out of scope for this task").stdout
        self.assertIn("0 open objection(s) left", out)
        self.assertEqual(self.open_numbers(), [])
        brief = self.fm("task", "show", self.tid).stdout
        self.assertEqual(brief.count("answered: rejected: out of scope for this task"), 3,
                         "one reason for the group: the three open objections, not the answered one again")
        self.assertEqual(brief.count("— answered:"), 4, "nothing stacked on the earlier answer")

    def test_resolve_all_records_one_dissent_event_for_the_group(self):
        self.fm("task", "dissent", self.tid, "resolve", "all", "rejected: out of scope")
        from sampo import core as c
        events = [e for e in c.ledger_events(c.find_project(self.repo), kinds=["dissent"]) if self.tid in json.dumps(e)]
        self.assertEqual(len(events), 5, "four adds and one batch resolve")

    def test_resolve_all_with_nothing_open_refuses_and_changes_nothing(self):
        self.fm("task", "dissent", self.tid, "resolve", "all", "adopted: noted")
        p = self.fm("task", "dissent", self.tid, "resolve", "all", "adopted: again", check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.fm("task", "show", self.tid).stdout.count("— answered:"), 4)
