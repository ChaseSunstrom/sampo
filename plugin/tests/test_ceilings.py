"""T-3777: sampo ceilings lists every ponytail ceiling in plugin/ with a live measure or 'unmeasured', and a ceiling that
binds opens its own task with the numbers."""
import os
import tempfile
import unittest
from unittest import mock

from helpers import SampoTestCase

from sampo import ceilings
from sampo import core as c


class Register(unittest.TestCase):
    def test_a_note_is_a_row_with_its_file_line_and_innermost_symbol(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "lib"))
            src = ("TOP = 1  # ponytail: a module-level note\n"
                   "class K:\n"
                   "    def m(self):\n"
                   "        return 2  # embeddings if synonyms start to matter\n"
                   "def plain():\n"
                   "    # add when the list grows past ten\n"
                   "    return 3\n")
            with open(os.path.join(root, "lib", "mod.py"), "w", encoding="utf-8") as f:
                f.write(src)
            got = ceilings.rows(root)
        self.assertEqual([(r["id"], r["line"]) for r in got],
                         [("lib/mod.py:<module>", 1), ("lib/mod.py:m", 4), ("lib/mod.py:plain", 6)])
        self.assertEqual(got[1]["text"], "return 2  # embeddings if synonyms start to matter")

    def test_tests_and_caches_are_not_scanned_and_a_file_that_does_not_parse_keeps_its_notes(self):
        with tempfile.TemporaryDirectory() as root:
            for d in ("tests", "__pycache__"):
                os.makedirs(os.path.join(root, d))
                with open(os.path.join(root, d, "x.py"), "w", encoding="utf-8") as f:
                    f.write("# ponytail: not a ceiling\n")
            with open(os.path.join(root, "broken.py"), "w", encoding="utf-8") as f:
                f.write("def (:  # ponytail: still a note\n")
            got = ceilings.rows(root)
        self.assertEqual([(r["id"], r["line"]) for r in got], [("broken.py:<module>", 1)])

    def test_a_note_in_an_extensionless_script_is_a_row_and_prose_in_a_doc_is_not(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "hooks"))
            with open(os.path.join(root, "hooks", "compact"), "w", encoding="utf-8") as f:
                f.write("CAP = 1  # ponytail: a cap\n")
            with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
                f.write("add when the list grows past ten\n")
            got = ceilings.rows(root)
        self.assertEqual([(r["id"], r["line"]) for r in got], [("hooks/compact:<module>", 1)])

    def test_the_real_plugin_has_its_named_first_rows(self):
        ids = {r["id"] for r in ceilings.rows()}
        self.assertIn("lib/sampo/recall.py:_tokens", ids)  # T-3777: recall.py:52, the first row named
        self.assertIn("lib/sampo/relate.py:<module>", ids)

    def test_the_big_cli_and_lanes_files_are_read_and_a_file_over_the_cap_is_named(self):
        ids = {r["id"] for r in ceilings.rows()}  # T-3777: cli.py and lanes.py are over the old 1 MB cap, so 26 notes were lost
        self.assertTrue(any(i.startswith("lib/sampo/cli.py:") for i in ids))
        self.assertTrue(any(i.startswith("lib/sampo/lanes.py:") for i in ids))
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "lib"))
            with open(os.path.join(root, "lib", "big.py"), "w", encoding="utf-8") as f:
                f.write("X = 1  # ponytail: a note in a file over the cap\n" + "# filler\n" * 50)
            skipped = []
            with mock.patch.object(ceilings, "MAX_BYTES", 100):
                got = ceilings.rows(root, skipped=skipped)
        self.assertEqual(got, [])
        self.assertEqual(skipped, ["lib/big.py"])


class Measures(SampoTestCase):
    def setUp(self):
        super().setUp()
        self.fm("task", "new", "Probe the register", "--type", "FIX", "--tier", "S", "--ac", "x :: true", "--step", "s",
                "--focus")
        self.p = c.find_project(self.repo)

    def test_an_unmeasured_row_reads_unmeasured_and_a_measured_one_says_its_numbers(self):
        rs = [{"id": "lib/x.py:f", "file": "lib/x.py", "line": 3, "symbol": "f", "text": "ponytail: x"},
              {"id": "lib/sampo/relate.py:<module>", "file": "lib/sampo/relate.py", "line": 23, "symbol": "<module>",
               "text": "MAX_TASKS = 150  # ponytail"}]
        with mock.patch.dict(ceilings.MEASURES, {"lib/sampo/relate.py:<module>": ("open tasks", "tasks", 2, lambda p: 5)}):
            got = ceilings.check(self.p, rs)
        self.assertIsNone(got[0]["measure"])
        self.assertEqual(got[1]["measure"], {"label": "open tasks", "value": 5, "unit": "tasks", "threshold": 2,
                                             "binds": True})

    def test_a_measure_that_raises_leaves_its_row_unmeasured_with_the_reason(self):
        rs = [{"id": "lib/x.py:f", "file": "lib/x.py", "line": 3, "symbol": "f", "text": "ponytail: x"}]

        def boom(p):
            raise OSError("git is gone")
        with mock.patch.dict(ceilings.MEASURES, {"lib/x.py:f": ("files", "files", 1, boom)}):
            got = ceilings.check(self.p, rs)
        self.assertIsNone(got[0]["measure"])
        self.assertIn("git is gone", got[0]["unmeasured_why"])

    def test_a_binding_ceiling_opens_one_task_with_its_numbers_and_a_second_sweep_asks_once(self):
        rs = [{"id": "lib/x.py:f", "file": "lib/x.py", "line": 3, "symbol": "f", "text": "ponytail: cap at 2"}]
        with mock.patch.dict(ceilings.MEASURES, {"lib/x.py:f": ("files in the repo", "files", 2, lambda p: 9)}):
            checked = ceilings.check(self.p, rs)
            first = ceilings.bind(self.p, checked)
            second = ceilings.bind(self.p, checked)
        self.assertEqual([new for _, new in first], [True])
        self.assertEqual([new for _, new in second], [False])
        task = c.load_briefs(self.p)
        titles = [b.title for b in task if "Ceiling binds" in b.title]
        self.assertEqual(len(titles), 1)
        self.assertIn("files in the repo is 9 files, past 2", titles[0])
        self.assertIn("lib/x.py:3", titles[0])

    def test_a_row_that_does_not_bind_opens_nothing(self):
        rs = [{"id": "lib/x.py:f", "file": "lib/x.py", "line": 3, "symbol": "f", "text": "ponytail: x"}]
        with mock.patch.dict(ceilings.MEASURES, {"lib/x.py:f": ("files", "files", 10, lambda p: 9)}):
            self.assertEqual(ceilings.bind(self.p, ceilings.check(self.p, rs)), [])

    def test_the_kickoff_row_measures_the_widest_open_scope_not_the_repo(self):
        fake = [mock.Mock(status="active", meta={"scope": ["a", "b", "c"]}),
                mock.Mock(status="done", meta={"scope": ["x"] * 9})]
        with mock.patch.object(c, "load_briefs", return_value=fake):
            self.assertEqual(ceilings.MEASURES["lib/sampo/kickoff.py:<module>"][3](self.p), 3)

    def test_which_and_recall_misses_are_live_measures_counted_from_their_records(self):  # T-14173
        c.log_event(self.p, "tool_search", data={"need": "x", "sources": ["skills"], "hits": {"skills": 0}, "failed": []})
        c.log_event(self.p, "tool_search", data={"need": "y", "sources": ["skills"], "hits": {"skills": 2}, "failed": []})
        c.log_event(self.p, "recall_miss", data={"words": 3})
        rs = [{"id": "lib/sampo/which.py:<module>", "file": "lib/sampo/which.py", "line": 12, "symbol": "<module>",
               "text": "ponytail: lexical"},
              {"id": "lib/sampo/recall.py:_tokens", "file": "lib/sampo/recall.py", "line": 53, "symbol": "_tokens",
               "text": "ponytail: lexical recall"}]
        got = ceilings.check(self.p, rs)
        self.assertEqual([g["measure"]["value"] for g in got], [1, 1])  # only the zero-hit search, the one miss
        self.assertFalse(any("unmeasured_why" in g for g in got))

    def test_recall_itself_records_a_question_it_has_no_passage_for_and_only_that(self):  # T-14173
        self.fm("capture", "Render the kiosk timetable twice as fast")
        measure = ceilings.MEASURES["lib/sampo/recall.py:_tokens"][3]
        self.assertIn("kiosk", self.fm("recall", "--ask", "kiosk timetable").stdout)
        self.assertEqual(measure(self.p), 0, "an answered question is no miss")
        self.fm("recall", "--ask", "zyzzyva quokka xylem", check=False)
        self.assertEqual(measure(self.p), 1)

    def test_a_binding_ceiling_opens_its_task_from_the_verb_without_a_flag(self):
        import argparse
        fake = [{"id": "lib/x.py:f", "file": "lib/x.py", "line": 3, "symbol": "f", "text": "ponytail: cap at 2"}]
        with mock.patch.dict(ceilings.MEASURES, {"lib/x.py:f": ("files in the repo", "files", 2, lambda p: 9)}), \
                mock.patch.object(ceilings, "rows", return_value=fake), \
                mock.patch("os.getcwd", return_value=self.repo):
            ceilings.cmd(argparse.Namespace(json=False))
        self.assertEqual(len([b for b in c.load_briefs(self.p) if "Ceiling binds" in b.title]), 1)

    def test_the_verb_lists_rows_with_their_state(self):
        out = self.fm("ceilings").stdout
        self.assertIn("lib/sampo/relate.py:23", out)  # the row is named
        self.assertIn("unmeasured", out)
        self.assertIn("ceilings;", out)


if __name__ == "__main__":
    unittest.main()
