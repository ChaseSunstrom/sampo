"""T-10546. Workspace proof at task finish and its final task done transition."""
# map-links: plugin/lib/sampo/work.py, plugin/lib/sampo/deliverable.py, plugin/lib/sampo/cli.py
import contextlib
import hashlib
import json
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase
from test_deliverable import xlsx
from sampo import cli, core as c, kinds, work


class KindClose(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def new(self, kind="DOCUMENT", check="true"):
        self.kind = kind
        self.tid = json.loads(self.fm("task", "new", f"Prepare {kind}", "--type", kind, "--tier", "S",
                                      "--ac", "Reviewed the output :: " + check, "--json").stdout)["id"]
        self.ws = Path(work.path(self.tid, project=self.p))

    def brief(self):
        return c.find_brief(self.p, self.tid)

    def finish(self, *args, lens=True):
        rc = ("--lens", f"{self.kind}: Checked the summary against its sources") if lens else ()
        return self.fm("task", "finish", self.tid, "--audit", "Read the report and its inputs", *rc, *args, check=False)

    def refused(self, result, word):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(word, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotEqual(self.brief().status, "done")

    def document(self):
        self.ws.mkdir(parents=True, exist_ok=True)
        (self.ws / "notes").mkdir()
        self.note = self.ws / "notes/sales.txt"
        self.note.write_text("Sales increased by 21 percent.")
        self.report = self.ws / "report.md"
        self.report.write_text("# Summary\nSales rose [cite:sales.txt].\n")
        (self.ws / "checks.json").write_text(json.dumps({"headings": ["Summary"], "cites": "notes"}))

    def test_a_green_generic_check_cannot_finish_a_missing_document_or_a_worker_brief(self):
        self.new()
        self.refused(self.finish(lens=False), "deliverable")
        self.assertFalse(self.ws.exists())
        self.ws.mkdir(parents=True)
        (self.ws / "BRIEF.md").write_text("Only a worker assignment")
        self.refused(self.finish(), "deliverable")
        (self.ws / "empty.md").write_text("# Heading and no body\n")
        self.refused(self.finish(), "deliverable")

    def test_done_cannot_bypass_finish_even_with_checked_steps_and_a_self_audit(self):
        self.new()
        b = self.brief()
        b.add_evidence("true", "exit 0", ac=1, ran=True)
        b.check_ac(1)
        b.add_audit("self", "read the draft", "looks good")
        c.save_brief(self.p, b)
        self.refused(self.fm("task", "done", self.tid, check=False), "task finish")

    def test_document_requires_its_own_lens_and_checks_citations_then_records_the_exact_bytes(self):
        self.new()
        self.document()
        self.refused(self.finish(lens=False), kinds.get("DOCUMENT").lens)
        self.refused(self.finish("--lens", "DOCUMENT: <result>", lens=False), "lens")
        self.note.unlink()
        self.refused(self.finish(), "deliverable")
        self.note.write_text("Sales rose")
        before = self.brief().render()
        dry = self.finish("--dry")
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertEqual(self.brief().render(), before)
        ok = self.finish()
        self.assertEqual(ok.returncode, 0, ok.stderr)
        b = self.brief()
        self.assertEqual(b.status, "done")
        proof = b.section("Verification evidence")
        self.assertIn(kinds.get("DOCUMENT").lens, proof)
        self.assertIn("Checked the summary against its sources", proof)
        self.assertIn(hashlib.sha256(self.report.read_bytes()).hexdigest(), proof)
        self.assertIn("sources sha256", proof)
        self.assertNotIn("Sales rose", proof)

    def test_a_worker_edit_after_verification_cannot_receive_a_stale_audit(self):
        for target in ("notes/sales.txt", "notes/chart.csv", "report.md", "checks.json"):
            with self.subTest(target=target):
                self.new()
                self.document()
                (self.ws / "notes/chart.csv").write_text("revenue\n123")
                with self.report.open("a") as report:
                    report.write("[table](notes/chart.csv)\n")

                def edit(*args):
                    path = self.ws / target
                    path.write_bytes(path.read_bytes() + b" ")

                args = cli.build_parser().parse_args(["task", "finish", self.tid, "--audit", "read each source",
                                                      "--lens", "DOCUMENT: report agrees with sales"])
                with contextlib.chdir(self.repo), mock.patch.object(cli, "_close_advice", side_effect=edit), \
                        self.assertRaisesRegex(c.PolicyError, "changed"):
                    cli.cmd_task(args)
                self.assertNotEqual(self.brief().status, "done")
                self.assertNotIn(kinds.get("DOCUMENT").lens, self.brief().section("Verification evidence"))

    def test_redirected_workspace_or_source_is_not_proof(self):
        self.new()
        self.document()
        away = Path(self.tmp) / "private"
        away.write_text("sensitive fixture data")
        self.note.unlink()
        self.note.symlink_to(away)
        bad = self.finish()
        self.refused(bad, "deliverable")
        self.assertNotIn(away.read_text(), bad.stderr)
        moved = self.ws.rename(self.ws.with_suffix(".moved"))
        self.ws.symlink_to(moved)
        self.refused(self.finish(), "deliverable")

    def test_worker_brief_for_another_assignment_cannot_prove_this_task(self):
        self.new()
        self.document()
        brief = self.ws / "BRIEF.md"
        brief.write_text(work.brief("DOCUMENT", self.tid, "A different task", project=self.p))
        self.refused(self.finish(), "deliverable")
        brief.write_text(work.brief("DOCUMENT", self.tid, self.brief().title, self.brief().section("Raw request"), project=self.p))
        ok = self.finish()
        self.assertEqual(ok.returncode, 0, ok.stderr)

    def test_scope_picks_the_actual_document_and_rejects_a_decoy(self):
        self.new()
        b = self.brief()
        b.meta["scope"] = ["docs/result.md"]
        c.save_brief(self.p, b)
        (self.ws / "docs").mkdir(parents=True)
        (self.ws / "decoy.md").write_text("A different document")
        self.refused(self.finish(), "deliverable")
        (self.ws / "docs/result.md").write_text("The scoped output")
        ok = self.finish()
        self.assertEqual(ok.returncode, 0, ok.stderr)

    def test_analysis_recomputes_the_workbook_against_the_csv(self):
        self.new("ANALYSIS")
        self.ws.mkdir(parents=True)
        (self.ws / "amounts.csv").write_text("amount\n2\n3\n")
        book = self.ws / "analysis.xlsx"
        xlsx(book, '<c r="B7"><v>6</v></c>')
        self.refused(self.finish(), "checks.json")
        (self.ws / "checks.json").write_text(json.dumps({"source": "amounts.csv",
              "table": {"cell": "Summary!B7", "agg": "sum", "column": "amount"}}))
        self.refused(self.finish(), "deliverable")
        xlsx(book, '<c r="B7"><v>5</v></c>')
        ok = self.finish()
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn(kinds.get("ANALYSIS").lens, self.brief().section("Verification evidence"))

    def test_code_keeps_its_own_finish_path_and_research_keeps_its_note_requirement(self):
        self.new("FEATURE")
        ok = self.finish(lens=False)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertFalse(self.ws.exists())
        self.new("RESEARCH")
        self.refused(self.finish(lens=False), "Decision")
        self.fm("task", "set", self.tid, "--section", "Decision", "--text", "Recommendation based on previous data")
        self.assertIsNotNone(c._need_research({"p": self.p, "b": self.brief(), "shared": {"notes": None}}))

    def test_an_operations_report_needs_readback_and_a_real_undo_step(self):
        self.new("OPS")
        self.ws.mkdir(parents=True)
        report = self.ws / "operation.md"
        readback = "## Read-back\nThe fixture registry now lists two nodes.\n"
        undo = "## Undo\nRestore the previous registry file from backup.\n"
        report.write_text(readback)
        self.refused(self.finish(lens=False), "deliverable")
        for incomplete in (readback, undo, readback + "## Undo\n", readback + "## Undo\nTBD\n"):
            with self.subTest(report=incomplete):
                report.write_text(incomplete)
                self.refused(self.finish(), "undo")
        report.write_text(readback + undo)
        ok = self.finish()
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn(kinds.get("OPS").lens, self.brief().section("Verification evidence"))

    def test_an_operations_draft_waiting_on_a_person_cannot_close_on_a_claimed_readback(self):
        self.new("OPS")
        self.fm("lane", "brief", self.tid)
        (self.ws / "operation.md").write_text("## Read-back\nThe service reports green.\n## Undo\nRestore the backup.")
        self.refused(self.finish(), "approval")
        self.assertEqual(self.brief().meta["approval"], "pending")
        self.assertTrue(self.brief().meta["draft"])

    def draft(self):
        from sampo.connectors import outbox
        self.new("MESSAGE")
        self.ws.mkdir(parents=True)
        self.draft_file = self.ws / "draft.json"
        self.outbox_file = Path(self.p.dir) / outbox.FILE
        # A snapshot of the held draft, before any decision. No connector or permission is required.
        args = {"to": "fixture-recipient", "text": "Private fixture draft"}
        self.held = outbox._record("fixture", "send", "task:" + self.tid, args, "draft", outbox.HELD, c.now())
        self.draft_file.write_text(json.dumps(self.held))

    def receipts(self, *records):
        from sampo.connectors import outbox
        outbox._save(str(self.outbox_file), {"drafts": {r["id"]: r for r in records}})

    def test_a_message_never_closes_on_a_worker_claim_or_an_unresolved_or_unrelated_receipt(self):
        self.draft()
        self.draft_file.write_text(json.dumps(dict(self.held, status="sent")))
        self.refused(self.finish(lens=False), "draft")
        self.draft_file.write_text(json.dumps(self.held))
        terminal = dict(self.held, status="sent")
        for changes in ({"status": "held"}, {"status": "failed"}, {"status": "sending"}, {"mode": "auto"},
                        {"actor": "task:T-9999"}, {"created": "2010-01-01T00:00:00Z"},
                        {"args": dict(self.held["args"], to="someone-else")},
                        {"args": dict(self.held["args"], text="Changed body")}):
            with self.subTest(changes=changes):
                self.receipts(dict(terminal, **changes))
                before = self.outbox_file.read_bytes()
                bad = self.finish()
                self.refused(bad, "draft")
                self.assertNotIn("fixture-recipient", bad.stderr)
                self.assertNotIn("Private fixture draft", bad.stderr)
                self.assertEqual(before, self.outbox_file.read_bytes())
        self.receipts(terminal, dict(self.held, id="eeffbb00aa11"))
        self.refused(self.finish(), "draft")

    def test_a_task_bound_terminal_message_is_reviewed_without_sending_or_exposing_the_payload(self):
        for status in ("sent", "discarded"):
            with self.subTest(status=status):
                self.draft()
                self.receipts(dict(self.held, status=status))
                before = self.outbox_file.read_bytes()
                ok = self.finish()
                self.assertEqual(ok.returncode, 0, ok.stderr)
                self.assertEqual(before, self.outbox_file.read_bytes())
                b = self.brief()
                self.assertEqual(b.status, "done")
                proof = b.section("Verification evidence")
                self.assertIn(kinds.get("MESSAGE").lens, proof)
                self.assertIn(status, proof)
                self.assertIn(self.held["id"], proof)
                for private in ("Private fixture draft", "fixture-recipient"):
                    self.assertNotIn(private, b.render() + ok.stdout + ok.stderr)

    def test_an_older_decision_or_empty_message_does_not_settle_the_current_draft(self):
        self.draft()
        for wrong in (dict(self.held, actor="task:T-9999"), dict(self.held, mode="auto"),
                      dict(self.held, created="2000-01-01T00:00:00Z"),
                      dict(self.held, args={"to": "recipient", "text": " "})):
            with self.subTest(row=wrong):
                self.draft_file.write_text(json.dumps(wrong))
                self.receipts(dict(wrong, status="sent"))
                self.refused(self.finish(), "draft")
        self.draft_file.write_text(json.dumps(self.held))
        self.receipts(dict(self.held, status="sent"), dict(self.held, status="failed", id="abcc00ddff11"))
        self.refused(self.finish(), "draft")
