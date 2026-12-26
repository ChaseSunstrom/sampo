"""T-10667 (part c of T-5952): closing an expanded task says whether the plan the cheap model wrote was kept."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/specexpand.py
import json

import helpers  # noqa: F401
from helpers import ForemanTestCase

from sampo import core as c
from sampo import specexpand

SPEC = "Tidy the notes\nfiles:\nac: the notes are tidy :: true\navoid: a second format\n"


class ExpansionClose(ForemanTestCase):
    def test_the_verb_and_a_close_reach_the_ledger(self):
        """End to end: a task expanded, finished and closed is a kept pair in what `task expand --pairs` prints."""
        tid = json.loads(self.fm("task", "new", "Tidy the notes", "--type", "CLEAN", "--tier", "S", "--ac",
                                 "the notes are tidy :: true", "--step", "tidy the notes", "--focus", "--json").stdout)["id"]
        specexpand.record_pair(c.find_project(self.repo), c.find_brief(c.find_project(self.repo), tid), "haiku", SPEC)
        self.fm("task", "step", tid, "done", "1", "--evidence", "true", "ok")
        self.fm("task", "ac", tid, "check", "1", "--evidence", "true", "ok")
        self.fm("task", "audit", tid, "self", "checked the diff", "no findings")
        r = self.fm("task", "done", tid, check=False)
        self.assertEqual(c.find_brief(c.find_project(self.repo), tid).status, "done", r.stdout + r.stderr)
        out = json.loads(self.fm("task", "expand", "--pairs", "--json").stdout)
        self.assertEqual((out["pairs"], out["kept"], out["open"]), (1, 1, 0))

    def test_expand_without_an_id_or_a_spec_says_both_forms(self):
        r = self.fm("task", "expand", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--pairs", r.stdout + r.stderr)
