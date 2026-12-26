"""T-10549 (c8 of T-10491): unattended runs of a task that is not a code change. `sampo lane brief` on a DOCUMENT, ANALYSIS,
OPS or MESSAGE task opens its task workspace and names the worker role, with no code worktree and no lane; a kind that
asks first (an outward one: OPS, MESSAGE) stops with a pending approval, and the brief says nothing is sent until a
person approves the draft."""
# map-links: plugin/lib/sampo/lanes.py
import json
import os
import unittest

from helpers import ForemanTestCase

from sampo import cli
from sampo import core as c
from sampo import work

first = lambda text: json.JSONDecoder().raw_decode(text)[0]  # noqa: E731 — --focus prints its own lines after the JSON


class LaneNonCode(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def new(self, type_, title="Write the weekly status report"):
        return first(self.fm("task", "new", title, "--type", type_, "--tier", "S", "--ac", "the file is there :: true",
                             "--step", "write it", "--json").stdout)["id"]

    def brief(self, tid, *extra):
        return json.loads(self.fm("lane", "brief", tid, "--json", *extra).stdout)

    def task(self, tid):
        return cli.need_brief(self.p, tid)

    def test_a_document_brief_opens_in_the_task_workspace_with_the_worker_role(self):
        tid = self.new("DOCUMENT")
        out = self.brief(tid)
        ws = work.path(tid, project=self.p)
        self.assertEqual(out["workspace"], ws)
        self.assertTrue(os.path.isdir(ws), "the workspace is made by the brief")
        self.assertEqual(out["role"], "worker")
        self.assertIn('subagent_type: "sampo:worker"', out["agent"])
        self.assertNotIn("isolation", out["agent"], "no code worktree for a document")
        self.assertTrue(out["path"].startswith(ws + os.sep), "the brief sits in the workspace")
        with open(out["path"], encoding="utf-8") as f:
            text = f.read()
        self.assertIn(ws, text, "the worker is told its folder")
        self.assertIn("no placeholder text left", text, "and what done means for the kind")
        self.assertFalse(self.task(tid).meta.get("lane"), "no lane and no worktree were made")
        self.assertNotIn(tid, self.fm("lane", "list").stdout)

    def test_a_document_does_not_ask_and_has_nothing_pending(self):
        tid = self.new("DOCUMENT")
        out = self.brief(tid)
        self.assertEqual(out["policy"], "auto")
        self.assertIsNone(out["approval"])
        self.assertIsNone(self.task(tid).meta.get("approval"))

    def test_an_ask_first_kind_stops_with_a_pending_approval_and_sends_nothing(self):
        tid = self.new("MESSAGE", "Send the Monday digest to the team")
        out = self.brief(tid)
        self.assertEqual(out["policy"], "ask")
        self.assertEqual(out["approval"], "pending")
        self.assertEqual(out["sent"], [], "nothing is sent")
        t = self.task(tid)
        self.assertEqual((t.meta.get("approval"), t.meta.get("draft")), ("pending", True))
        with open(out["path"], encoding="utf-8") as f:
            text = f.read()
        self.assertIn("draft", text.lower())
        self.assertIn("pending approval", text, "the brief says the send waits for a person")
        self.assertTrue(any(e.get("event") == "noncode_approval" and e.get("task") == tid for e in c.ledger_events(self.p)),
                        "the stop is on the ledger, where the history reads it")

    def test_the_project_policy_table_can_not_open_an_outward_kind(self):
        meta = os.path.join(self.p.dir, "meta.json")
        with open(meta, encoding="utf-8") as f:
            cur = json.load(f)
        cur["kind_policy"] = {"OPS": "ask", "MESSAGE": "auto"}
        with open(meta, "w", encoding="utf-8") as f:
            json.dump(cur, f)
        tid = self.new("MESSAGE", "Tell the team the release is out")
        self.assertEqual(self.brief(tid)["approval"], "pending", "a message goes out only after a yes, whatever the table says")

    def test_a_second_brief_keeps_the_same_workspace_and_one_pending_ask(self):
        tid = self.new("OPS", "Rotate the staging certificate")
        first_ = self.brief(tid)
        with open(os.path.join(first_["workspace"], "notes.md"), "w", encoding="utf-8") as f:
            f.write("kept")
        second = self.brief(tid)
        self.assertEqual(second["workspace"], first_["workspace"])
        self.assertIn("notes.md", work.produced(tid, project=self.p), "what the worker made is not touched")
        asks = [e for e in c.ledger_events(self.p) if e.get("event") == "noncode_approval" and e.get("task") == tid]
        self.assertEqual(len(asks), 1, "asked once, not once per brief")

    def test_a_code_task_still_takes_the_builder_route(self):
        tid = first(self.fm("task", "new", "Fix a thing", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                            "--step", "s", "--json").stdout)["id"]
        out = self.brief(tid)
        self.assertNotIn("role", out)
        self.assertIn("sampo:builder", out["agent"])


if __name__ == "__main__":
    unittest.main()
