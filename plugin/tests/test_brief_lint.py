"""T-14455 (recurrence batch 5, K31): a criterion, verify command or brief clause that can only pass after its own land
is refused when it is written. Batch 19's accept was blocked by an "on trunk" criterion (a land cannot precede its own
accept), so the lint names the forms: a merge-base ancestor check against trunk, a branch --merged or --contains on trunk,
and the text "on trunk" or "landed". Checks that pass before the land (trunk into the lane, a diff against main) stay."""
import unittest
from types import SimpleNamespace
from unittest import mock

from helpers import PLUGIN
from sampo import cli
from sampo import core as c


class BriefLint(unittest.TestCase):
    def test_an_ancestor_check_against_trunk_is_refused(self):
        for cmd in ("git merge-base --is-ancestor T-1-lane foreman/build",
                    "git merge-base --is-ancestor HEAD main",
                    "git merge-base --is-ancestor HEAD origin/main",
                    "git branch --merged foreman/build --list foreman/T-1 | grep -q .",
                    "git branch --contains HEAD --list main | grep -q ."):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(c.post_land_lint(cmd, "T-1"), "a check on trunk passes only after the land")

    def test_a_full_ref_or_a_quoted_trunk_name_is_refused_too(self):  # review (adversary, LOW): the name is not bare
        for cmd in ("git merge-base --is-ancestor T-1 refs/heads/main",
                    "git merge-base --is-ancestor T-1 refs/remotes/origin/foreman/build",
                    "git merge-base --is-ancestor T-1 'main'",
                    "git merge-base --is-ancestor T-1 \"master\""):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(c.post_land_lint(cmd, "T-1"))

    def test_a_page_on_the_main_menu_is_not_a_trunk_claim(self):  # review (edge, MEDIUM): a false positive
        self.assertIsNone(c.post_land_lint("the link is on the main page"))

    def test_a_command_substitution_of_the_trunk_is_refused(self):  # review (adversary, LOW)
        self.assertIsNotNone(c.post_land_lint('git merge-base --is-ancestor HEAD "$(git rev-parse main)"'))

    def test_text_that_needs_the_land_is_refused(self):
        for text in ("the lane's commit is on trunk", "T-1 is merged to main", "the change has landed on foreman/build"):
            with self.subTest(text=text):
                self.assertIsNotNone(c.post_land_lint(text, "T-1"))

    def test_checks_that_pass_before_the_land_stay_allowed(self):
        for cmd in ("git merge-base --is-ancestor main HEAD", "git diff --stat main..HEAD",
                    "git branch --merged main", "git branch --contains abc123 --list main",
                    "git merge-base --is-ancestor abc123 origin/main", "git merge-base --is-ancestor HEAD main-old",
                    "the badge displays landed changes", "this change is not on trunk", "checks run on trunk",
                    "the patch landed in the lane", "git merge-base --is-ancestor HEAD main || true",
                    "python3 plugin/tests/run.py test_x.Y", "git log -1 --format=%H",
                    "sampo task evidence T-1 --step 1 --run \"true\""):
            with self.subTest(cmd=cmd):
                self.assertIsNone(c.post_land_lint(cmd), "a check the lane can pass before its land is allowed")

    def test_a_prerequisite_or_unknown_task_can_already_be_on_trunk(self):
        for text in ("T-1773 is merged to main", "git merge-base --is-ancestor foreman/T-1773 foreman/build",
                     "git branch --merged main --list foreman/T-1773 | grep -q ."):
            self.assertIsNone(c.post_land_lint(text))
            self.assertIsNone(c.post_land_lint(text, "T-17730"))
            self.assertIsNotNone(c.post_land_lint(text, "T-1773"))
            cli._refuse_post_land([text], tid="T-1800")

    def captured(self):
        # Exercise the evidence check and the actual numbered sections on an unsaved brief.
        b = c.Brief.new("T-9001", "Review a change", "FIX", "S", status="captured")
        b.detached = True
        return b

    def test_bad_or_scalar_criteria_are_judged_before_mutation(self):
        for crit in ("T-9001 is on trunk", ["ok", None], 123, {"title": "ok"}):
            b = self.captured()
            before = b.render()
            with self.assertRaises(c.PolicyError):
                cli._plan_into(b, {}, crit, ["work"])
            self.assertEqual(b.render(), before)

    def test_one_string_criterion_is_stored_as_one_unit(self):
        b = self.captured()
        cli._plan_into(b, {}, "ready :: true", [])
        self.assertEqual(b.status, "planned")
        self.assertEqual([a.text.split(" — verify with ")[0] for a in b.acceptance()], ["ready"])
        self.assertEqual(b.verify_cmds(), [(1, "true")])

    def test_own_lane_cannot_be_a_post_merge_requirement_on_either_writer(self):
        p = SimpleNamespace(root=PLUGIN)
        for verify in ("git merge-base --is-ancestor foreman/T-9001 foreman/build",
                       "git -C . merge-base --is-ancestor refs/heads/foreman/T-9001 main",
                       'git merge-base --is-ancestor "$(git rev-parse HEAD)" foreman/build',
                       "git diff --check && git merge-base --is-ancestor foreman/T-9001 foreman/build"):
            with self.subTest(verify=verify):
                args = SimpleNamespace(why=None, evidence=None, rest=[], action="add", id="T-9001", arg="ready", verify=verify)
                with (mock.patch.object(cli, "_lane_of", return_value=None),
                      mock.patch.object(cli, "_step_texts", return_value=[]),
                      mock.patch.object(cli, "_scope_of", return_value=[]),
                      mock.patch.object(cli, "mutate", side_effect=AssertionError("attempted mutation")),
                      self.assertRaisesRegex(cli.UsageError, "before it can be accepted")):
                    cli.task_ac(p, args)
                b = self.captured()
                before = b.render()
                with self.assertRaisesRegex(c.PolicyError, "before it can be accepted"):
                    cli._plan_into(b, {}, ["ready :: " + verify], ["work"])
                self.assertEqual(b.render(), before)

    def test_an_absolute_git_directory_is_checked_against_the_selected_lane(self):
        lane = "/fixtures/T-9002 parent/work"
        p = SimpleNamespace(root="/fixtures/main")
        for verify in (f'git -C "{lane}" merge-base --is-ancestor HEAD foreman/build',
                       f"git -C '{lane}/.' branch --contains HEAD --list main | grep -q ."):
            with self.subTest(verify=verify):
                args = SimpleNamespace(why=None, evidence=None, rest=[], action="add", id="T-9001", arg="ready", verify=verify)
                with (mock.patch.object(cli, "_lane_of", return_value=lane),
                      mock.patch.object(cli, "_criteria_tree", return_value=lane),
                      mock.patch.object(cli, "_step_texts", return_value=[]),
                      mock.patch.object(cli, "_scope_of", return_value=[]),
                      mock.patch.object(cli, "mutate", side_effect=AssertionError("attempted mutation")),
                      self.assertRaisesRegex(cli.UsageError, "before it can be accepted")):
                    cli.task_ac(p, args)
                b = self.captured()
                before = b.render()
                with self.assertRaisesRegex(c.PolicyError, "before it can be accepted"):
                    cli._plan_into(b, {}, ["ready :: " + verify], ["work"], root=lane)
                self.assertEqual(before, b.render())

    def test_only_a_literal_reference_to_this_tree_is_treated_like_git_in_place(self):
        root = "/fixtures/T-9002/lane"
        check = "merge-base --is-ancestor HEAD main"
        own = f"git -C {root} {check}"
        with mock.patch("os.getcwd", return_value=root):
            self.assertIsNotNone(c.post_land_lint(own, "T-9001"))
            self.assertTrue(c.brief_lint(f"1. Ready :: git diff --check && {own}", "T-9001"))
            for path in ("/fixtures/another", root + "-other", "../another", '"$lane"', root + "/link/.."):
                self.assertIsNone(c.post_land_lint(f"git -C {path} {check}", "T-9001"))
            for other in (own.replace("HEAD", "foreman/T-9002"), own + " || true", f"echo '{own}'"):
                self.assertIsNone(c.post_land_lint(other, "T-9001"))

    def test_prerequisites_negation_and_shell_text_are_not_the_lane_ancestry_check(self):
        for cmd in ("git -C . merge-base --is-ancestor foreman/T-9002 main",
                    "git -C ../another merge-base --is-ancestor HEAD main",
                    "echo 'x && git merge-base --is-ancestor HEAD main'",
                    "git merge-base --is-ancestor HEAD main && true || true",
                    "git diff --check && git merge-base --is-ancestor main HEAD"):
            self.assertIsNone(c.post_land_lint(cmd, "T-9001"), cmd)

    def test_an_automatic_plan_is_refused_before_any_mutation(self):
        for criterion in ["the lane is on trunk :: true", "ready :: git merge-base --is-ancestor HEAD main"]:
            b = self.captured()
            before = b.render()
            with self.assertRaisesRegex(c.PolicyError, "before it can be accepted"):
                cli._plan_into(b, {}, [criterion], ["work"])
            self.assertEqual(b.render(), before)

    def test_the_write_path_refuses_it_for_a_verify_and_for_a_text(self):  # wired at task new and ac add
        p = SimpleNamespace(root=PLUGIN)
        with self.assertRaises(cli.UsageError):
            cli._refuse_unrunnable(p, ["git merge-base --is-ancestor HEAD foreman/build"])
        with self.assertRaises(cli.UsageError):
            cli._refuse_post_land(["the lane is on trunk"])
        cli._refuse_post_land(["the lane's tests pass"])  # a clean text is written as before


if __name__ == "__main__":
    unittest.main()
