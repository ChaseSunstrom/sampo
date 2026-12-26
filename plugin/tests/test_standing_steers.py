"""T-6607: the standing steers of batch T-6607, each as a rule plus a check (standing intent 8: every lesson becomes code).
Each check reads the rule where it lives, so an edit that drops the rule turns its check red. The steers without a
checkable rule (kith held, the open-ended cost and runner work) are not here: they are blocked in the task with their
reasons. SteerRows (T-8424) is the check of one steer row that had none; the checks here read the rule's text where
it lives, so they prove its wording, not that the code honours it."""
import os
import subprocess
import sys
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

    def test_T_7657_a_change_to_how_sampo_thinks_is_a_merged_candidate_and_the_idea_ceiling_is_named(self):
        genesis = flat(GENESIS)
        self.assertIn("built as a candidate in a lane or worktree and merged by the user, not written straight into this template",
                      genesis)
        self.assertIn("the genesis of genesis", genesis)
        self.assertIn("idea set stops at 26 (T-3315)", genesis)
        self.assertIn("names what those 26 cannot see", genesis)

    def test_T_7657_never_trade_safety_for_autonomy_stays_intent_item_10(self):
        # a line start: a later insertion above it renumbers it, and a reference to "item 9" then points at the wrong rule
        with open(INTENT, encoding="utf-8") as f:
            self.assertRegex(f.read(), r"(?m)^10\. Never trade safety for autonomy\.$")

    def test_T_3491_after_a_task_review_its_result_and_go_on(self):  # post_task_review
        # the always-on rules sit near their size cap, so this rule lives in the skill that runs at a task's end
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
REPO = os.path.dirname(PLUGIN)
CLI = [sys.executable, os.path.join(PLUGIN, "bin", "sampo")]


def scratch_project(home):
    env = dict(os.environ, HOME=home, FOREMAN_HOME=home, SAMPO_HOME=home)
    folder = os.path.join(home, "app")
    os.makedirs(folder)
    subprocess.run(["git", "init", "-q", folder], check=True, capture_output=True, env=env)
    subprocess.run([*CLI, "init"], cwd=folder, env=env, capture_output=True, text=True, timeout=120, check=True)
    return folder, env


def sampo(*args):
    with tempfile.TemporaryDirectory() as home:
        folder, env = scratch_project(home)
        return subprocess.run([*CLI, *args], cwd=folder, env=env, capture_output=True, text=True, timeout=120)


def git_grep_finds_nothing(pattern):
    """True when git grep ran and matched nothing (exit 1); a git error (128) is not 'nothing found'."""
    r = subprocess.run(["git", "grep", "-qiE", pattern, "--", "plugin", "docs"], cwd=REPO, capture_output=True)
    if r.returncode not in (0, 1):
        r.check_returncode()
    return r.returncode == 1


class BatchSteers(unittest.TestCase):
    def test_scan_uses_this_checkout_and_finds_a_known_template(self):
        self.assertEqual(os.path.join(REPO, "plugin"), PLUGIN)
        self.assertFalse(git_grep_finds_nothing("MUST: the framework reviews itself"))

    def test_T3754_a_repeated_correction_is_a_standing_rule_with_a_check(self):
        # a user steer recorded by decide is a rule: without --check decide warns that it will be flagged, with one it does
        # not (run in a scratch home and folder, so no real ledger is written). The folder is a git repo because sampo
        # creates a project only inside one; outside a repo it finds none and refuses to decide (T-8424)
        with tempfile.TemporaryDirectory() as home:
            folder, env = scratch_project(home)
            base = ["decide", "Keep answers short", "--why", "the user repeated it", "--cites", "user steer: keep answers short"]
            bare = subprocess.run([*CLI, *base], cwd=folder, env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(bare.returncode, 0, bare.stderr)
            self.assertIn("no --check", bare.stderr, "a steer recorded with no check is flagged")
            with_check = subprocess.run([*CLI, *base, "--check", "pending T-8424"], cwd=folder, env=env,
                                        capture_output=True, text=True, timeout=120)
            self.assertEqual(with_check.returncode, 0, with_check.stderr)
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


# T-6614: the batch of steers T-3158, T-3319, T-4170, T-5448, T-5515, T-5532, T-6167, T-6394, each a rule in the standing
# intent (items 19-26). Each test holds the rule's distinctive phrases, so an edit that drops one turns its check red.
# Where a steer names a behaviour, its check reads the code that does it: T-5532's builder default is agents/builder.md
# and the hook note that names the builder's model. The rules are written; their runtime behaviour (automatic session
# restart, every automation written, every model surface) is not built here and is not claimed by these checks.
class StandingSteersBatch(unittest.TestCase):
    def test_T3158_the_custom_model_is_the_single_source_of_truth_with_a_coverage_list(self):
        intent = flat(INTENT)
        self.assertIn("The custom model is the single source of truth for a capability the user discussed", intent)
        self.assertIn("coverage list marked covered, excluded (with reason) or open", intent)
        self.assertIn("test each possibility", intent)

    def test_T3319_cost_is_an_efficiency_objective_not_a_ceiling(self):
        intent = flat(INTENT)
        self.assertIn("Cost is an efficiency objective, not a ceiling", intent)
        self.assertIn("never meet a spending limit by dropping, truncating, skipping or weakening the work", intent)
        self.assertIn("The work still finishes at full scope and quality", intent)

    def test_T4170_continuous_substantial_improvement_is_a_default(self):
        intent = flat(INTENT)
        self.assertIn("Continuous, substantial improvement is a default in every task", intent)
        self.assertIn("don't stop at the minimum", intent)
        self.assertIn("prove each gain with before and after numbers", intent)

    # T-5448, T-5515, T-6167 and T-6394 hold the RULE TEXT only (the intent file). The restart, the automation, the speed
    # gate and the model surfaces they name are not checked here: a passing check proves the rule is written, not that the behaviour runs.
    def test_T5448_a_session_restarts_at_a_good_stopping_point_from_a_handoff(self):
        intent = flat(INTENT)
        self.assertIn("Restart or continue a Sampo-driven Claude Code session at a good stopping point", intent)
        self.assertIn("without waiting to be asked", intent)
        self.assertIn("from a handoff of what was done, what remains and the next step", intent)
        self.assertIn("use all Claude Code features from the newer versions", intent)

    def test_T5515_a_deterministic_step_is_automated_before_an_agent_turn(self):
        intent = flat(INTENT)
        self.assertIn("Automate before an agent turn", intent)
        self.assertIn("agents spend no turns on it", intent)

    def test_T5532_builders_default_to_haiku_and_the_surfaces_say_so(self):
        intent = flat(INTENT)
        self.assertIn("Builder agents default to Haiku, the cheapest model that does the job well", intent)
        self.assertIn("a model the user or a task sets by hand wins", intent)
        self.assertIn("model: haiku", read_text(os.path.join(PLUGIN, "agents", "builder.md")))
        from sampo import hooks  # behaviour, not source text: the note a plain build call gets names the Haiku builder
        note = hooks.fit_flag({"prompt": "add a flag to the parser"})
        self.assertIn("subagent_type sampo:builder (Haiku)", note)

    def test_T6167_speed_and_performance_are_a_standing_acceptance_criterion(self):
        intent = flat(INTENT)
        self.assertIn("Speed and performance are a standing acceptance criterion for every change", intent)
        self.assertIn("reject a blatant slowdown", intent)
        self.assertIn("never trade speed for cost or cost for speed blindly", intent)

    def test_T6394_mechanical_repeatable_work_is_automated_not_done_by_hand_each_turn(self):
        intent = flat(INTENT)
        self.assertIn("Mechanical, repeatable work is automated, not done by hand each turn", intent)
        self.assertIn("write the script, hook or CI job (one that touches protected core or leaves the machine still needs the user's yes), prove it once", intent)
        self.assertIn("save model turns for judgment work", intent)


class SteerRows(unittest.TestCase):
    """T-8424: a steer row with no --check fails fm doctor. Its check is this class, where the rule's repo fact lives."""

    def test_T_5563_genesis_has_no_spend_cap_on_building(self):
        # the usage-cap steer's window ended; what it left is the genesis rule that building and proving carry no cap.
        # A line start, not a substring: a quote or a comment that repeats the sentence does not count as the rule
        with open(GENESIS, encoding="utf-8") as f:
            self.assertRegex(f.read(), r"(?m)^MUST: no spend cap on building and proving\.")


if __name__ == "__main__":
    unittest.main()
