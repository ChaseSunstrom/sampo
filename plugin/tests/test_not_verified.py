#!/usr/bin/env python3
# FEATURE T-1159: fm task finish says what it did not verify: typed-evidence criteria, unchecked claims, waived checks
import json
import os
import unittest

from helpers import ForemanTestCase


class LinkedAdvice(unittest.TestCase):
    def warning(self, line):
        from unittest import mock
        from sampo import cli, core, map as smap
        brief = mock.Mock(id="T-1")
        brief.evidence.return_value = [line]
        links = {"tests": {"plugin/tests/test_fmshot.py": ["plugin/lib/sampo/shot.py"]}}
        with mock.patch.object(smap, "load", return_value=links), mock.patch.object(core, "read_meta", return_value={}):
            return cli._not_verified(mock.Mock(root=os.getcwd()), brief, ["plugin/lib/sampo/shot.py"])

    def test_passing_class_selector_names_the_linked_module(self):
        for name in ("test_fmshot", "test_fmshot.Capture", "test_fmshot::Capture"):
            self.assertIsNone(self.warning(f"- (ac 1) `python3 plugin/tests/run.py {name}` → exit 0 [ran]"))

    def test_failed_runs_and_text_mentions_do_not_clear_the_warning(self):
        for line in ("- `echo plugin/tests/test_fmshot.py` → exit 0 [ran]",
                     "- `python3 plugin/tests/run.py plugin/tests/test_fmshot.py` → exit 1 [ran]",
                     "- `python3 plugin/tests/run.py test_fmshot.Capture` → exit 0",
                     "- `python3 plugin/tests/run.py test_fmshot_extra` → exit 0 [ran]"):
            with self.subTest(line=line):
                self.assertIn("plugin/lib/sampo/shot.py", self.warning(line) or "")

    def test_browser_suite_links_to_the_discovery_code_it_calls(self):
        from pathlib import Path
        from sampo import map as smap
        self.assertIn("plugin/lib/sampo/shot.py",
                      smap._marked(str(Path(__file__).resolve().parents[2]), "plugin/tests/test_fmshot.py"))


class NotVerified(ForemanTestCase):
    def new(self, *acs):
        self.fm("init")
        args = ["task", "new", "One", "--type", "FEATURE", "--tier", "S", "--step", "a", "--focus"]
        for a in acs:
            args += ["--ac", a]
        self.fm(*args)

    def test_typed_criterion_and_unchecked_claim_are_listed(self):
        self.new("typed by hand", "ran :: true")
        out = self.fm("task", "finish", "T-0001", "--run", "true", "--audit", "self check",
                      "--claim", "unchecked: the docs are right").stdout
        block = out.split("Not verified", 1)[1]
        self.assertIn("criterion 1", block)
        self.assertIn("typed by hand", block)
        self.assertIn("the docs are right", block)
        self.assertNotIn("criterion 2", block)
        self.assertEqual(out.count("typed by hand"), 1, "listed once")
        self.assertNotIn("Check by hand", out)
        self.assertNotIn("Nothing needed from you", out)
        self.assertLess(block.index("the docs are right"), block.index("typed by hand"), "claims first")

    def test_a_skip_that_was_never_used_is_not_reported(self):
        self.new("ran :: true")
        out = self.fm("task", "finish", "T-0001", "--run", "true", "--audit", "self check",
                      "--skip-affected", "slow").stdout
        self.assertNotIn("Not verified", out)

    def test_a_fully_verified_close_prints_none(self):
        self.new("ran :: true")
        out = self.fm("task", "finish", "T-0001", "--run", "true", "--audit", "self check",
                      "--claim", "checked: it works :: true").stdout
        self.assertNotIn("Not verified", out)

    def test_json_carries_the_list(self):
        self.new("typed by hand")
        out = self.fm("task", "finish", "T-0001", "--run", "true", "--audit", "self check",
                      "--claim", "inferred: it scales", "--json").stdout
        nv = json.loads(out)["check_by_hand"]
        self.assertEqual(len(nv), 2)
        self.assertTrue(any("it scales" in x for x in nv))


if __name__ == "__main__":
    unittest.main()
