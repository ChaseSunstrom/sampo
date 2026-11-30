"""T-4896: a multi-line --step is kept whole (its bullets were dropped on read, the CURRENT mark went with them).
T-5555: an audit's text is kept whole in the task file and the ledger (it was cut at 200 to 300 characters; a report
finding's issue is kept whole, while its fix and confidence stay fields of their own, as T-5953 keeps them)."""
import json

from helpers import ForemanTestCase

from sampo import core as c
from sampo import lanes as slanes


LONG = " ".join(f"w{i:03d}" for i in range(150))  # about 1,000 characters: past every cut the audit path had


class T4896StepKeepsEveryLine(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_t4896_a_multi_line_step_keeps_its_bullets_and_its_current_mark(self):
        tid = json.loads(self.fm("task", "new", "Cleanup", "--type", "FIX", "--tier", "S", "--ac", "a :: true",
                                 "--step", "Delete the following:\n- data/a.csv\n- data/b.csv", "--json").stdout)["id"]
        steps = json.loads(self.fm("task", "show", tid, "--json").stdout)["steps"]
        self.assertEqual(len(steps), 1)
        self.assertIn("data/a.csv", steps[0]["text"])
        self.assertIn("data/b.csv", steps[0]["text"])
        self.assertTrue(steps[0]["current"], "the CURRENT mark stays on the step, not on its last bullet")

    def test_t4896_a_step_added_after_a_multi_line_one_keeps_both(self):
        tid = json.loads(self.fm("task", "new", "Cleanup", "--type", "FIX", "--tier", "S", "--ac", "a :: true",
                                 "--step", "Run:\n- one\n- two", "--step", "Then check", "--json").stdout)["id"]
        steps = json.loads(self.fm("task", "show", tid, "--json").stdout)["steps"]
        self.assertEqual([s["text"] for s in steps], ["Run: - one - two", "Then check"])
        self.assertTrue(steps[0]["current"])

    def test_t4896_an_edited_step_with_bullets_keeps_its_words_too(self):
        tid = json.loads(self.fm("task", "new", "Cleanup", "--type", "FIX", "--tier", "S", "--ac", "a :: true",
                                 "--step", "Run one", "--json").stdout)["id"]
        self.fm("task", "step", tid, "edit", "1", "Run:\n- one\n- two")
        steps = json.loads(self.fm("task", "show", tid, "--json").stdout)["steps"]
        self.assertEqual(steps[0]["text"], "Run: - one - two")


class T5555AuditKeepsWholeText(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = json.loads(self.fm("task", "new", "Fix login", "--type", "FIX", "--tier", "S", "--json").stdout)["id"]
        self.fm("task", "step", self.tid, "add", "fix")
        self.report = f"{self.tmp}/report.md"

    def brief(self):
        return c.find_brief(c.find_project(self.repo), self.tid)

    def ledger_audits(self):
        return [e for e in c.ledger_events(c.find_project(self.repo), ["audit"]) if e.get("task") == self.tid]

    def test_t5555_a_typed_audit_result_is_kept_whole_in_the_task_file_and_the_ledger(self):
        self.fm("task", "audit", self.tid, "intent", "reviewed the diff", LONG)
        rows = [x for x in self.brief().evidence() if c._AUDIT_RE.match(x)]
        self.assertEqual(len(rows), 1)
        self.assertIn(LONG, rows[0])
        self.assertEqual(self.ledger_audits()[-1]["data"]["result"], LONG)

    def test_t5555_a_report_finding_and_its_what_i_tried_are_kept_whole(self):
        how = " ".join(f"h{i:03d}" for i in range(60))  # over 300 characters
        finding = LONG  # an issue over 1,000 characters (its fix and confidence follow an em dash, as a finding's do)
        with open(self.report, "w", encoding="utf-8") as f:
            f.write(f"## lens: edge: ok\nWhat I tried: {how}\n\n- LOW — a.py:3 — {finding} — check it first — high\n")
        self.fm("task", "audit", self.tid, "--from-review", self.report)
        with open(self.report, encoding="utf-8") as f:
            row = slanes.review_audits(f.read())[0]
        self.assertEqual(row["how"], how)
        self.assertEqual(row["result"], "1 finding: LOW " + finding)
        rows = [x for x in self.brief().evidence() if c._AUDIT_RE.match(x)]
        self.assertIn(finding, rows[0])
        self.assertIn(how, rows[0])
        last = self.ledger_audits()[-1]["data"]
        self.assertEqual(last["how"], how)
        self.assertEqual(last["result"], "1 finding: LOW " + finding)
