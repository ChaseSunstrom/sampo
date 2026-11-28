"""T-6607: the standing steers of batch T-6607, each as a rule plus a check (standing intent 8: every lesson becomes code).
Each check reads the rule where it lives, so an edit that drops the rule turns its check red. The steers without a
checkable rule (kith held, the usage cap that expired 2026-11-25, the open-ended cost and runner work) are not here:
they are blocked in the task with their reasons."""
import os
import unittest

from helpers import PLUGIN, read_text

TEMPLATES = os.path.join(PLUGIN, "templates")
GENESIS = os.path.join(TEMPLATES, "genesis.md")
INTENT = os.path.join(TEMPLATES, "standing-intent.md")
NEXT_SKILL = os.path.join(PLUGIN, "skills", "next", "SKILL.md")
DEBUG_SKILL = os.path.join(PLUGIN, "skills", "debug-test", "SKILL.md")


def flat(path):
    return " ".join(read_text(path).split())


class StandingSteers(unittest.TestCase):
    def test_T_3052_build_on_existing_and_the_genesis_of_genesis(self):  # build_on_existing
        genesis = flat(GENESIS)
        self.assertIn("MUST: build on what exists.", genesis)
        self.assertIn("find the existing code, tools, catalog rows and checklists", genesis)
        self.assertIn("the genesis of genesis", genesis)  # a change to how Sampo thinks is written into the template
        self.assertIn("build on what exists", flat(INTENT).lower())

    def test_T_3315_the_framework_reviews_itself_in_any_project(self):  # framework_catalog_review
        genesis = flat(GENESIS)
        self.assertIn("MUST: the framework reviews itself.", genesis)
        self.assertIn("Its catalogs, checklists, rule sets, stages and measures", genesis)
        self.assertIn("in any project, not only Sampo", genesis)
        self.assertIn("what it cannot yet see", genesis)

    def test_T_3491_after_a_task_review_its_result_and_go_on(self):  # post_task_review
        # the always-on rules sit at their size cap (test_rules_headroom), so the rule lives in the skill that runs at a task's end
        nxt = flat(NEXT_SKILL)
        self.assertIn("review the result for gaps", nxt)
        self.assertIn("no stop to report while work remains", nxt)
        self.assertIn("the loop repeats on what the task just built", nxt)

    def test_T_5727_a_failed_command_gets_its_root_cause_not_a_helper_script(self):  # root_cause_on_failure
        debug = flat(DEBUG_SKILL)
        self.assertIn("A failed command gets the same: its root cause", debug)
        self.assertIn("no helper script to route around it", debug)


if __name__ == "__main__":
    unittest.main()
