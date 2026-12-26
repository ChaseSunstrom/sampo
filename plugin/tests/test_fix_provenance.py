"""K03 (recurrence batch 6): every known fix says who put it there and what shows it works, and a fix taught as a
command must name a sampo or fm verb that exists: an unbuilt mechanism is not a fix."""
import os

from helpers import ForemanTestCase

from sampo import core as c
from sampo import fixes


class FixProvenance(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def stored(self):
        out = []
        for path in fixes.stores(self.p):
            if os.path.exists(path):
                out += fixes.read(path)
        return out

    def test_a_learned_fix_says_it_was_learned_and_the_command_that_passed(self):
        fixes.add(self.p, {"sig": "sed: unknown command: ','", "do": "run the sed with a delimiter",
                           "cmd": "sed -e 's/,/;/'", "failed": "sed -e 's/,/x/'"}, by="learned")
        rec = next(r for r in self.stored() if r.get("sig") == "sed: unknown command: ','")
        self.assertEqual(rec.get("by"), "learned")
        self.assertEqual(rec.get("cmd"), "sed -e 's/,/;/'", "the command that passed is the evidence")

    def test_a_fix_taught_with_fm_fix_add_says_taught_and_its_run_command_is_evidence(self):
        self.teach("AssertionError: 0 != 1", "--do", "read the refires count first", "--run", "python3 plugin/tests/run.py test_recall.Recurring")
        rec = next(r for r in self.stored() if "refires" in r.get("do", ""))
        self.assertEqual(rec.get("by"), "taught")
        self.assertEqual(rec.get("cmd"), "python3 plugin/tests/run.py test_recall.Recurring")

    def test_a_repo_fix_is_marked_repo_until_a_person_trusts_it(self):
        fixes.add(self.p, {"sig": "make: no rule", "do": "run make inside the repo", "cmd": "make x"}, trust=False)
        rec = next(r for r in self.stored() if r.get("sig") == "make: no rule")
        self.assertEqual(rec.get("by"), "repo")

    def test_a_taught_fix_naming_a_verb_that_does_not_exist_is_refused(self):
        r = self.fm("fix", "add", "unknown verb error", "--do", "run sampo teleport the lane first", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("teleport", r.stderr + r.stdout)
        self.assertFalse([x for x in self.stored() if "teleport" in x.get("do", "")], "nothing is stored for it")

    def test_a_repo_fix_cannot_supply_its_own_origin(self):
        fixes.add(self.p, {"sig": "failed build", "do": "repair build", "by": "learned"}, trust=False)
        self.assertEqual(fixes.known(self.p)[0]["by"], "repo")

    def test_unknown_run_is_refused_but_real_commands_outside_search_are_valid(self):
        result = self.fm("fix", "add", "bad retry", "--do", "try again", "--run", "fm teleport", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--run", result.stderr + result.stdout)
        self.assertEqual(self.stored(), [])
        self.assertEqual(fixes._unknown_verbs("run sampo release"), [])
        self.assertEqual(fixes._unknown_verbs("wait until sampo finishes"), [])

    def test_a_taught_fix_naming_a_real_verb_is_kept(self):
        r = self.fm("fix", "add", "stale plan error", "--do", "run sampo task show to read the plan", check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue([x for x in self.stored() if "task show" in x.get("do", "")])
        self.assertFalse(fixes.known(self.p)[0]["trusted"])
