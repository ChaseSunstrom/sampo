"""T-10550 (c9 of T-10491): `sampo work history` lists each task that is not a code change, and each run of a standing order
that made one, newest first, with its status, the reason it is in that status and the evidence it left; a run that waits on
a person says which draft or which ask it waits on."""
# map-links: plugin/lib/sampo/workhist.py
import json
import os
import unittest

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c
from sampo import orders
from sampo import work
from sampo import workhist

first = lambda text: json.JSONDecoder().raw_decode(text)[0]  # noqa: E731 — --focus prints its own lines after the JSON


class WorkHistory(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def new(self, type_, title, stamp=None):
        tid = first(self.fm("task", "new", title, "--type", type_, "--tier", "S", "--ac", "the file is there :: true",
                            "--step", "write it", "--json").stdout)["id"]
        if stamp:  # a fixed "updated" time: the sort is by it, and a second's clock would make a tie
            b = cli.need_brief(self.p, tid)
            b.meta["updated"] = stamp
            c.save_brief(self.p, b, touch=False)
        return tid

    def rows(self):
        return workhist.rows(self.p)

    def row(self, tid):
        return next(r for r in self.rows() if r["id"] == tid)

    def test_it_lists_the_non_code_tasks_and_no_code_task_newest_first(self):
        old = self.new("DOCUMENT", "Write the handbook", "2026-12-01T10:00:00Z")
        code = self.new("FIX", "Fix a thing", "2026-12-02T10:00:00Z")
        new = self.new("ANALYSIS", "Analyse the failures", "2026-12-03T10:00:00Z")
        mid = self.new("OPS", "Rotate the certificate", "2026-12-02T09:00:00Z")
        ids = [r["id"] for r in self.rows()]
        self.assertEqual(ids, [new, mid, old])
        self.assertNotIn(code, ids)
        self.assertEqual({r["id"]: r["kind"] for r in self.rows()}, {new: "ANALYSIS", mid: "OPS", old: "DOCUMENT"})

    def test_a_row_has_its_status_reason_and_evidence(self):
        tid = self.new("DOCUMENT", "Write the handbook")
        d = work.workspace(tid, project=self.p)
        for name in ("handbook.md", "appendix.md"):
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write("text")
        c.log_event(self.p, "task_block", task=tid, data={"reason": "needs the Q3 numbers from finance"})
        b = cli.need_brief(self.p, tid)
        b.meta["status"] = "blocked"
        c.save_brief(self.p, b)
        r = self.row(tid)
        self.assertEqual(r["status"], "blocked")
        self.assertIn("Q3 numbers", r["reason"])
        self.assertEqual(r["evidence"]["files"], ["appendix.md", "handbook.md"])
        self.assertIsNone(r["waits_on"], "a block on a fact is not a wait on a person's yes")

    def test_a_task_with_no_event_says_where_it_stands_not_nothing(self):
        r = self.row(self.new("ANALYSIS", "Analyse the failures"))
        self.assertEqual(r["status"], "planned")
        self.assertTrue(r["reason"], "a reason is always given")
        self.assertEqual(r["evidence"]["files"], [])

    def test_a_run_waiting_on_a_person_says_which_draft_it_waits_on(self):
        tid = self.new("MESSAGE", "Send the Monday digest to the team")
        self.fm("lane", "brief", tid)  # the ask is raised: pending approval
        with open(os.path.join(work.workspace(tid, project=self.p), "digest-draft.md"), "w", encoding="utf-8") as f:
            f.write("Hello team")
        r = self.row(tid)
        self.assertEqual(r["approval"], "pending")
        self.assertIn("digest-draft.md", r["waits_on"], "the draft it waits on, by name")
        self.assertIn("approval", r["waits_on"])
        self.assertIn("waits on a person", workhist.text([r]))

    def test_a_run_waiting_before_its_draft_exists_names_the_ask(self):
        tid = self.new("OPS", "Rotate the staging certificate")
        self.fm("lane", "brief", tid)
        w = self.row(tid)["waits_on"]
        self.assertIn("ask", w)
        self.assertIn("no draft yet", w)

    def test_an_order_run_shows_its_order(self):
        self.fm("orders", "add", "--every", "1d", "--kind", "DOCUMENT", "Write the weekly status report")
        orders.run(self.p, now=1_000_000)
        (r,) = self.rows()
        self.assertEqual(r["order"], 1)
        self.assertEqual(r["kind"], "DOCUMENT")
        self.assertIn("order 1", workhist.text([r]))

    def test_the_verb_prints_the_rows_and_an_empty_history_says_so(self):
        out = self.fm("work", "history").stdout
        self.assertIn("No non-code work yet", out)
        tid = self.new("DOCUMENT", "Write the handbook")
        data = json.loads(self.fm("work", "history", "--json").stdout)
        self.assertEqual([r["id"] for r in data["rows"]], [tid])
        self.assertIn(tid, self.fm("work", "history").stdout)


if __name__ == "__main__":
    unittest.main()
