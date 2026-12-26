"""T-5110: every verb in cpu_budget.json's hot_verbs holds a speed promise. A hot verb with no row in
speed_promises.PROMISES fails here, naming it, so a verb added to the goal's budget cannot go unmeasured."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import helpers  # noqa: E402,F401  (puts plugin/lib on sys.path)
import speed_promises as sp  # noqa: E402
from sampo import cpubudget  # noqa: E402


class VerbBudgets(unittest.TestCase):
    def test_every_hot_verb_in_the_budget_has_a_promise_row(self):
        hot = cpubudget.load()["hot_verbs"]
        self.assertEqual(sp.missing_hot_verbs(hot), [], "a hot verb with no speed promise row")

    def test_a_hot_verb_with_no_row_fails_naming_it(self):
        promises = {"sampo next": {"argv": ["next"], "max_ratio": 20}}
        self.assertEqual(sp.missing_hot_verbs([["next"], ["task", "set"], ["lane", "list"]], promises), ["task set", "lane list"])

    def test_a_row_covers_a_verb_its_argv_starts_with_and_not_a_longer_one(self):
        promises = {"x": {"argv": ["task", "set", "T-0001", "priority=normal"], "max_ratio": 20}}
        self.assertEqual(sp.missing_hot_verbs([["task", "set"]], promises), [])
        self.assertEqual(sp.missing_hot_verbs([["task", "set", "extra"]], promises), ["task set extra"])
        self.assertEqual(sp.missing_hot_verbs([["task"]], promises), [])

    def test_the_new_rows_run_the_real_verbs_the_budget_names(self):
        for verb in ("task set", "task evidence", "lane list", "lease take", "outline", "sym"):
            self.assertIn(f"sampo {verb}", sp.PROMISES, verb)
            self.assertEqual(sp.PROMISES[f"sampo {verb}"]["argv"][:len(verb.split())], verb.split())


if __name__ == "__main__":
    unittest.main()
