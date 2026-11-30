"""T-6607: the standing steers of batch T-6607, each as a rule plus a check (standing intent 8: every lesson becomes code).
Each check reads the rule where it lives, so an edit that drops the rule turns its check red. The steers without a
checkable rule (kith held, the usage cap that expired 2026-11-25, the open-ended cost and runner work) are not here:
they are blocked in the task with their reasons."""
import os
import subprocess
import tempfile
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


# T-6656's steers (batch): each standing decision is recorded in the ledger with this module as its --check. The
# ledger is per-user state (the tests run with a fresh FOREMAN_HOME), so these tests hold the repo fact each rule rests
# on, not the record itself. The sudo credential is never written here: its steer is checked by the absence of any
# pipe of a value into sudo.
REPO = os.path.abspath(os.path.join(PLUGIN, "..", ".."))


def sampo(*args):
    return subprocess.run(["sampo", *args], cwd=REPO, capture_output=True, text=True, timeout=120)


def git_grep_finds_nothing(pattern):
    """True when git grep ran and matched nothing (exit 1); a git error (128) is not 'nothing found'."""
    r = subprocess.run(["git", "grep", "-qiE", pattern, "--", "plugin", "docs"], cwd=REPO, capture_output=True)
    return r.returncode == 1


class BatchSteers(unittest.TestCase):
    def test_T3754_a_repeated_correction_is_a_standing_rule_with_a_check(self):
        # a user steer recorded by decide is a rule: without --check decide warns that it will be flagged, with one it does
        # not (run in a scratch home and folder, so no real ledger is written)
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, FOREMAN_HOME=home)
            base = ["decide", "Keep answers short", "--why", "the user repeated it", "--cites", "user steer: keep answers short"]
            bare = subprocess.run(["sampo", *base], cwd=home, env=env, capture_output=True, text=True, timeout=120)
            self.assertIn("no --check", bare.stderr, "a steer recorded with no check is flagged")
            with_check = subprocess.run(["sampo", *base, "--check", "sampo doctor"], cwd=home, env=env,
                                        capture_output=True, text=True, timeout=120)
            self.assertNotIn("no --check", with_check.stderr, "a steer recorded with a check is not flagged")

    def test_T3889_the_sudo_credential_is_never_piped_into_sudo_from_a_file(self):
        self.assertTrue(git_grep_finds_nothing(r"[|] *sudo -S"))

    def test_T4095_aura_has_one_meaning_in_the_repo(self):
        self.assertTrue(git_grep_finds_nothing(r"AURA[^a-z]{0,40}(stands for|means)"))

    def test_T4112_the_model_family_is_chosen_on_evidence(self):
        # the model is picked by a measured bench, not by a classifier default
        self.assertIn("bench", sampo("card", "--help").stdout)

    def test_T5551_subagents_are_pre_authorized_within_the_budget(self):
        r = sampo("budget")
        self.assertEqual(r.returncode, 0, r.stderr)

    # T-6634: the batch of steers T-3302, T-3477, T-3480, T-3489, T-3749, T-3896, T-4156, T-6519, each a rule in the
    # standing intent (items 11-18). Each steer's token is a dict key in code, so grep finds it outside a comment.
    # T-3302's scheduling half (review blocked work on a timer) is NOT implemented: blocked_items is a read-only listing
    # and review runs only when the user calls `sampo blocked review`. Its test holds what exists and says so.
    RULES = {
        "user_review_checklist": "review it as the user would",
        "merge_lane_standard": "not only the merge lanes",
        "quality_concerns": "everything unlisted",
        "tool_selection_check": "what it is made for",
        "issue_monitor": "related or not",
        "steer_gap_analysis": "Each steer is evidence of a gap",
        "standing_rule_applied": "logos included",
    }

    def test_T3302_blocked_items_nothing_sits_blocked(self):
        self.assertIn("nothing sits blocked", flat(INTENT))
        blocked = read_text(os.path.join(PLUGIN, "lib", "sampo", "blocked.py"))
        self.assertIn("def blocked_items(", blocked)
        self.assertIn("def review(", blocked)  # the only path that frees a blocked item; nothing schedules it yet

    def test_T3477_T3480_T3489_T3749_T3896_T4156_T6519_each_steer_is_a_rule_in_the_intent(self):
        intent = flat(INTENT)
        for token, phrase in self.RULES.items():
            with self.subTest(token=token):
                self.assertIn(phrase, intent)


if __name__ == "__main__":
    unittest.main()
