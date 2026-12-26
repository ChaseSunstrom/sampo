"""T-10543: sampo check deliverable, a proof of a document or analysis by reading its file (never a model's opinion)."""
import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

from helpers import FM  # also puts plugin/lib on sys.path
from sampo import deliverable as d  # noqa: E402

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
RELS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

DOC = "# Summary\n\nThe market grew by a fifth in the period [cite:sales-2026].\n\n## Risks\n\nFew risks are known.\n"


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def xlsx(path, cells):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook xmlns="{MAIN}" xmlns:r="{RELS}"><sheets>'
                   '<sheet name="Summary" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
                   'relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="{MAIN}"><sheetData><row r="7">{cells}</row>'
                                               "</sheetData></worksheet>")


class DeliverableCheck(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="deliv-")
        self.addCleanup(scratch.cleanup)
        self.tmp = scratch.name
        self.notes = os.path.join(self.tmp, "notes")
        os.makedirs(self.notes)
        write(os.path.join(self.notes, "sales-2026"), "sales rose 21 percent\n")
        self.spec = {"kind": "DOCUMENT", "headings": ["Summary", "Risks"], "min_words": 5, "max_words": 200,
                     "cites": self.notes}

    def doc(self, text=DOC, name="report.md"):
        return write(os.path.join(self.tmp, name), text)

    def test_a_clean_document_passes(self):
        ok, problems = d.check(self.doc(), self.spec)
        self.assertTrue(ok, problems)
        self.assertEqual(problems, [])

    def test_a_missing_heading_fails(self):
        ok, problems = d.check(self.doc(DOC.replace("## Risks", "## Hazards")), self.spec)
        self.assertFalse(ok)
        self.assertIn("missing heading: Risks", problems)

    def test_a_placeholder_word_fails_and_ordinary_prose_passes(self):
        ok, problems = d.check(self.doc(DOC + "\nTODO: add the margin figures.\n"), self.spec)
        self.assertFalse(ok)
        self.assertTrue(any("placeholder" in p and "TODO" in p for p in problems), problems)
        ok, problems = d.check(self.doc(DOC + "\nWe will do it today, as todo lists go.\n"), self.spec)
        self.assertTrue(ok, problems)
        for bad in ("[insert figure]", "lorem ipsum dolor", "<placeholder>"):
            self.assertFalse(d.check(self.doc(DOC + bad + "\n"), self.spec)[0], bad)

    def test_a_bare_line_is_not_a_markdown_heading(self):
        # a markdown heading is a line starting with #; prose that only spells the heading does not count
        text = "# Summary\n\nThe market grew [cite:sales-2026].\n\nRisks\n\nFew are known for sure here.\n"
        ok, problems = d.check(self.doc(text), self.spec)
        self.assertFalse(ok)
        self.assertIn("missing heading: Risks", problems)

    def test_a_byte_order_mark_does_not_hide_the_first_heading(self):
        ok, problems = d.check(self.doc("\ufeff" + DOC), self.spec)
        self.assertTrue(ok, problems)

    def test_a_dollar_sign_reference_reads_the_cell(self):
        src = os.path.join(self.tmp, "data.csv")
        with open(src, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([["amount"], ["3"]])
        book = os.path.join(self.tmp, "analysis.xlsx")
        xlsx(book, '<c r="B7"><v>3</v></c>')
        spec = {"source": "data.csv", "table": {"cell": "Summary!$B$7", "agg": "sum", "column": "amount"}}
        self.assertTrue(d.check(book, spec)[0])

    def test_a_cell_with_no_cached_value_says_so(self):
        src = os.path.join(self.tmp, "data.csv")
        with open(src, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([["amount"], ["3"]])
        book = os.path.join(self.tmp, "analysis.xlsx")
        xlsx(book, '<c r="B7"><f>SUM(A1)</f></c>')
        ok, problems = d.check(book, {"source": "data.csv", "table": {"cell": "Summary!B7", "agg": "sum",
                                                                      "column": "amount"}})
        self.assertFalse(ok)
        self.assertIn("no cached value", problems[0])

    def test_a_citation_through_a_symlink_out_of_the_notes_folder_fails(self):
        outside = os.path.join(self.tmp, "outside-secret")
        write(outside, "secret\n")
        os.symlink(outside, os.path.join(self.notes, "linked"))
        ok, problems = d.check(self.doc(DOC.replace("sales-2026", "linked")), self.spec)
        self.assertFalse(ok, "a note must be a file inside the folder, not a link out of it")

    def test_an_unresolved_citation_fails(self):
        ok, problems = d.check(self.doc(DOC.replace("sales-2026", "missing-note")), self.spec)
        self.assertFalse(ok)
        self.assertTrue(any("missing-note" in p for p in problems), problems)
        ok, problems = d.check(self.doc(DOC.replace("sales-2026", "../secret")), self.spec)
        self.assertFalse(ok, "a citation must name a note, never a path")

    def test_the_word_bounds_are_checked(self):
        self.assertFalse(d.check(self.doc(), dict(self.spec, min_words=1, max_words=3))[0])
        self.assertFalse(d.check(self.doc(), dict(self.spec, min_words=500, max_words=1000))[0])

    def test_an_unknown_spec_key_is_refused_not_ignored(self):
        with self.assertRaises(d.DeliverableError):
            d.check(self.doc(), dict(self.spec, heading=["Summary"]))

    def test_a_spec_with_no_checks_is_refused(self):
        with self.assertRaises(d.DeliverableError):
            d.check(self.doc(), {"kind": "DOCUMENT"})

    def test_an_analysis_cell_that_recomputes_from_its_source_passes(self):
        src = os.path.join(self.tmp, "data.csv")
        with open(src, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([["region", "amount"], ["north", "10"], ["south", "32.5"]])
        book = os.path.join(self.tmp, "analysis.xlsx")
        xlsx(book, '<c r="B7"><v>42.5</v></c>')
        spec = {"kind": "ANALYSIS", "source": "data.csv",
                "table": {"cell": "Summary!B7", "agg": "sum", "column": "amount"}}
        ok, problems = d.check(book, spec)
        self.assertTrue(ok, problems)

    def test_an_analysis_cell_that_does_not_recompute_fails(self):
        src = os.path.join(self.tmp, "data.csv")
        with open(src, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([["region", "amount"], ["north", "10"], ["south", "32.5"]])
        book = os.path.join(self.tmp, "analysis.xlsx")
        xlsx(book, '<c r="B7"><v>40</v></c>')
        spec = {"kind": "ANALYSIS", "source": "data.csv",
                "table": {"cell": "Summary!B7", "agg": "sum", "column": "amount"}}
        ok, problems = d.check(book, spec)
        self.assertFalse(ok)
        self.assertTrue(any("42.5" in p for p in problems), problems)
        xlsx(book, '<c r="B7" t="s"><v>0</v></c>')
        self.assertFalse(d.check(book, spec)[0], "a text cell is not a recomputed number")

    def test_the_other_aggregates_recompute(self):
        src = os.path.join(self.tmp, "data.csv")
        with open(src, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([["amount"], ["2"], ["4"], ["9"]])
        book = os.path.join(self.tmp, "analysis.xlsx")
        for agg, value in (("count", 3), ("mean", 5), ("min", 2), ("max", 9)):
            xlsx(book, f'<c r="B7"><v>{value}</v></c>')
            spec = {"source": "data.csv", "table": {"cell": "Summary!B7", "agg": agg, "column": "amount"}}
            self.assertTrue(d.check(book, spec)[0], agg)

    def test_an_analysis_spec_with_a_document_check_is_refused(self):
        book = os.path.join(self.tmp, "analysis.xlsx")
        xlsx(book, '<c r="B7"><v>1</v></c>')
        with self.assertRaises(d.DeliverableError):
            d.check(book, {"headings": ["Summary"], "table": {"cell": "Summary!B7", "agg": "count", "column": "x"},
                           "source": "data.csv"})

    def command(self, *args):
        return subprocess.run([sys.executable, FM, "check", *args], cwd=self.tmp,
                              capture_output=True, text=True, timeout=20)

    def test_the_verb_exits_by_result_and_reads_a_spec_file_or_inline_json(self):
        path = self.doc(DOC.replace("## Risks", "## Hazards"))
        spec = json.dumps(self.spec)
        result = self.command("deliverable", path, "--spec", spec)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("missing heading: Risks", result.stdout)
        clean = self.doc(DOC, "clean.md")
        file = self.doc(spec, "checks.json")
        result = self.command("deliverable", clean, "--spec", file, "--json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), {"file": clean, "ok": True, "problems": []})
        for options in ([], ["--spec", "{not json"], ["--spec", spec, "--cell", "A!B7=1"],
                        ["--spec", '{"min_words":50,"min_words":1}']):
            bad = self.command("deliverable", clean, *options)
            self.assertEqual(bad.returncode, 2, (options, bad.stdout, bad.stderr))
            self.assertNotIn("Traceback", bad.stderr)

    def test_word_requires_a_heading_style_and_rejects_external_relationships(self):
        path = os.path.join(self.tmp, "report.docx")
        for style, expected in (("Heading1", True), ("Normal", False)):
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("word/document.xml",
                           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                           f'<w:body><w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr><w:r><w:t>Summary</w:t></w:r>'
                           '</w:p><w:p><w:r><w:t>One word.</w:t></w:r></w:p></w:body></w:document>')
            self.assertEqual(d.check(path, {"headings": ["Summary"], "min_words": 2})[0], expected)
        with zipfile.ZipFile(path, "a") as z:
            z.writestr("word/_rels/document.xml.rels", '<Relationships><Relationship TargetMode="External" '
                       'Target="https://example.invalid"/></Relationships>')
        with self.assertRaises(d.DeliverableError):
            d.check(path, {"min_words": 2})

    def test_local_links_resolve_and_unsafe_or_missing_targets_fail(self):
        self.doc("local evidence", "one file.txt")
        ok, problems = d.check(self.doc(DOC + "[a](one%20file.txt) ![b](notes/sales-2026)"), self.spec)
        self.assertTrue(ok, problems)
        for bad in ("[a](missing)", "[a](../note)", "[a](%2e%2e/note)", "[a](https://example.invalid)",
                    "[a](file:///tmp)", "[a](//server/data)", "[a](notes)", "[a](#unknown)", "[a][missing]",
                    "[cite:sales-2026](missing)", "<https://example.invalid>", '<a href="outside">foo</a>', "[a](unclosed"):
            self.assertFalse(d.check(self.doc(DOC + bad), self.spec)[0], bad)

    def test_citation_syntax_is_checked_even_when_the_marker_is_malformed(self):
        for bad in ("[cite:]", "[cite:missing", "[cite: ]", "[cite:sub\\note]", "[cite:[cite:sales-2026]]"):
            self.assertFalse(d.check(self.doc(DOC + bad), self.spec)[0], bad)

    def test_research_requires_a_local_note_on_each_claim(self):
        spec = {"kind": "RESEARCH", "cites": "notes"}
        claim = "Sales rose [cite:sales-2026]."
        self.assertTrue(d.check(self.doc("# Findings\n" + claim + "\n" + claim), spec)[0])
        for bad in ("# Title", "[cite:sales-2026]", claim + "\nUncited.", claim + " More.",
                    claim + "\nSales fell [cite:missing]."):
            self.assertFalse(d.check(self.doc(bad), spec)[0], bad)

    def test_all_requested_cells_must_recompute(self):
        self.doc("amount\n3\n5\n", "data.csv")
        book = os.path.join(self.tmp, "analysis.xlsm")
        tables = [{"cell": "'Summary'!B7", "agg": "mean", "column": "amount"},
                  {"cell": "Summary!C7", "agg": "count"}]
        spec = {"source": "data.csv", "table": tables}
        for count in (2, 3):
            xlsx(book, f'<c r="B7"><v>4</v></c><c r="C7"><v>{count}</v></c>')
            ok, problems = d.check(book, spec)
            self.assertEqual(ok, count == 2, problems)
            if problems:
                self.assertIn("Summary!C7", problems[0])

    def test_spec_refuses_null_kind_empty_headings_inverted_bounds_and_bad_table_fields(self):
        for bad in ({"kind": None, "min_words": 2}, {"headings": []}, {"min_words": 4, "max_words": 2},
                    {"min_words": True}, {"cites": "invalid\0name"}):
            with self.subTest(bad=bad), self.assertRaises(d.DeliverableError):
                d.check(self.doc(), bad)
        book = os.path.join(self.tmp, "analysis.xlsx")
        xlsx(book, '<c r="B7"><v>1</v></c>')
        self.doc("amount\n1\n", "data.csv")
        for changes in ({"columnn": "typo"}, {"cell": "Summary!B$7$"}, {"cell": "Summary!B0"},
                        {"agg": "eval"}, {"column": 42}):
            with self.subTest(changes=changes), self.assertRaises(d.DeliverableError):
                d.check(book, {"source": "data.csv", "table": {"cell": "Summary!B7", "agg": "count", **changes}})

    def test_malformed_or_nonfinite_csv_cannot_establish_a_result(self):
        book = os.path.join(self.tmp, "analysis.xlsx")
        xlsx(book, '<c r="B7"><v>1</v></c>')
        spec = {"source": "data.csv", "table": {"cell": "Summary!B7", "agg": "sum", "column": "amount"}}
        for text in ("amount,amount\n0,1", "amount\n1,2", "amount\ninf", "amount\n1e308\n1e308",
                     "amount\n", "amount\nnot-a-number", 'amount\n"1'):
            self.doc(text, "data.csv")
            with self.subTest(text=text), self.assertRaises(d.DeliverableError):
                d.check(book, spec)

    def test_paths_cannot_escape_the_folder_through_a_symlink(self):
        with tempfile.TemporaryDirectory() as outside:
            note = write(os.path.join(outside, "note"), "a\n1\n")
            os.symlink(outside, os.path.join(self.tmp, "alias"))
            os.symlink(note, os.path.join(self.tmp, "copy.md"))
            path = self.doc("[cite:note]")
            with self.assertRaises(d.DeliverableError):
                d.check(path, {"cites": "alias"})
            with self.assertRaises(d.DeliverableError):
                d.check(os.path.join(self.tmp, "copy.md"), {"min_words": 0})
            self.assertFalse(d.check(self.doc("[note](alias/note)"), {"min_words": 1})[0])
            book = os.path.join(self.tmp, "analysis.xlsx")
            xlsx(book, '<c r="B7"><v>1</v></c>')
            for src in (note, "alias/note"):
                with self.assertRaises(d.DeliverableError):
                    d.check(book, {"source": src, "table": {"cell": "Summary!B7", "agg": "count"}})

    def test_a_research_claim_cannot_use_the_brief_itself_or_an_empty_note(self):
        path = self.doc("Sales rose [cite:report.md].")
        self.assertFalse(d.check(path, {"kind": "RESEARCH", "cites": "."})[0])
        write(os.path.join(self.notes, "blank"), "")
        self.assertFalse(d.check(self.doc("Sales rose [cite:blank]."), {"kind": "RESEARCH", "cites": "notes"})[0])

    def test_a_spec_file_cannot_escape_through_a_symlink(self):
        with tempfile.TemporaryDirectory() as outside:
            target = write(os.path.join(outside, "spec.json"), '{"min_words":1}')
            os.symlink(target, os.path.join(self.tmp, "alias.json"))
            result = self.command("deliverable", self.doc("Text"), "--spec", "alias.json")
            self.assertEqual(result.returncode, 2, result.stderr + result.stdout)

    def test_corrupt_inputs_and_external_workbook_links_are_refused(self):
        path = self.doc("broken", "data.xlsx")
        spec = {"source": "data.csv", "table": {"cell": "Summary!B7", "agg": "count"}}
        self.doc("amount\n1\n", "data.csv")
        with self.assertRaises(d.DeliverableError):
            d.check(path, spec)
        xlsx(path, '<c r="B7"><v>1</v></c>')
        with zipfile.ZipFile(path, "a") as z:
            z.writestr("_rels/.rels", '<Relationships><Relationship Target="file:///outside"/></Relationships>')
        with self.assertRaises(d.DeliverableError):
            d.check(path, spec)
        path = os.path.join(self.tmp, "data.docx")
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("word/document.xml", "<!DOCTYPE test><test/>")
        with self.assertRaises(d.DeliverableError):
            d.check(path, {"min_words": 0})

    def test_the_cli_stays_on_the_local_check_and_reports_a_changed_source(self):
        book = os.path.join(self.tmp, "analysis.xlsx")
        xlsx(book, '<c r="B7"><f>SUM(A1:A2)</f><v>42</v></c>')
        check = {"source": "data.csv", "table": {"cell": "Summary!B7", "agg": "sum", "column": "amount"}}
        args = ("deliverable", book, "--spec", json.dumps(check), "--json")
        self.doc("amount\n22\n20\n", "data.csv")
        self.assertEqual(self.command(*args).returncode, 0)
        self.doc("amount\n22\n21\n", "data.csv")
        result = self.command(*args)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("43", json.loads(result.stdout)["problems"][0])
        self.assertEqual(self.command(*args, "--backtest", "1").returncode, 2)
        self.assertEqual(self.command(*args, "--spec", "{}").returncode, 2)
        self.assertNotEqual(self.command("office", book, "--spec", "{}").returncode, 0)


if __name__ == "__main__":
    unittest.main()
