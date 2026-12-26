"""T-5084: what a live-mode train runs in front (sampo/livegate.py): the mode switch, the front/behind split of the
configured checks, a lane's own green check, and the tests both a lane and trunk reach since their merge-base."""
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli, livegate
from sampo import core as c

SUITE = "python3 plugin/tests/run.py"
META = {"affected": SUITE + " {names}"}


class Mode(ForemanTestCase):
    def test_a_project_with_no_train_mode_is_gated(self):
        self.fm("init")
        self.assertEqual(livegate.mode(c.find_project(self.repo)), "gated")

    def test_meta_train_mode_switches_and_full_gate_forces_gated(self):
        self.fm("init")
        p = c.find_project(self.repo)
        c.update_meta(p, train_mode="live")
        self.assertEqual(livegate.mode(p), "live")
        with mock.patch.dict(os.environ, {"FOREMAN_FULL_GATE": "1"}):
            self.assertEqual(livegate.mode(p), "gated")
        with mock.patch.dict(os.environ, {"FOREMAN_FULL_GATE": "0"}):
            self.assertEqual(livegate.mode(p), "live")
        c.update_meta(p, train_mode="gated")
        self.assertEqual(livegate.mode(p), "gated")


class Split(ForemanTestCase):
    def split(self, checks, **meta):
        return livegate.split(checks, {**META, "path": self.repo, **meta})

    def test_the_suite_stays_in_front_and_the_rest_behind_in_configured_order(self):
        self.assertEqual(self.split(["lint", SUITE, "typecheck", "doctor"]),
                         ([SUITE], ["lint", "typecheck", "doctor"]))

    def test_front_checks_join_the_suite_in_configured_order(self):
        front, behind = self.split(["lint", SUITE, "typecheck", "doctor"], front_checks=["doctor", "lint"])
        self.assertEqual(front, ["lint", SUITE, "doctor"])
        self.assertEqual(behind, ["typecheck"])

    def test_a_single_front_check_may_be_a_string(self):
        self.assertEqual(self.split(["lint", SUITE], front_checks="lint"), (["lint", SUITE], []))

    def test_a_front_check_that_is_not_configured_still_runs_in_front(self):
        front, behind = self.split([SUITE, "lint"], front_checks=["smoke", "smoke"])
        self.assertEqual(front, [SUITE, "smoke"])
        self.assertEqual(behind, ["lint"])

    def test_the_input_list_is_left_alone(self):
        checks = ["lint", SUITE]
        self.split(checks, front_checks=["smoke"])
        self.assertEqual(checks, ["lint", SUITE])


class OwnGreen(ForemanTestCase):
    def own(self, tip, **meta):
        return livegate.own_green(mock.Mock(meta=meta), tip)

    def test_only_a_green_check_at_the_same_tip(self):
        self.assertTrue(self.own("abc", check_state="green", check_tip="abc"))
        self.assertFalse(self.own("def", check_state="green", check_tip="abc"))
        for state in ("red", "running", "cut_off", None):
            self.assertFalse(self.own("abc", check_state=state, check_tip="abc"), state)
        self.assertFalse(self.own("abc"))

    def test_an_unknown_tip_is_never_green(self):
        self.assertFalse(self.own("", check_state="green", check_tip=""))
        self.assertFalse(self.own(None, check_state="green"))


class Interaction(ForemanTestCase):
    """A repo whose affected map links each test to the sources its `# map-links:` line names. `main` is checked out at
    the trunk commit the lane is judged against; the lane is branch `lane`, cut before trunk moved on."""

    def git(self, *args):
        r = subprocess.run(["git", "-C", self.repo, "-c", "user.email=t@t", "-c", "user.name=t", *args], check=True,
                           capture_output=True, text=True)
        return r.stdout.strip()

    def commit(self, files, msg):
        for rel, body in files.items():
            path = os.path.join(self.repo, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(body)
        self.git("add", "-A")
        self.git("commit", "-qm", msg)
        return self.git("rev-parse", "HEAD")

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.fm("check", "affected", "python3 -m pytest -q {tests}")
        self.trunk = self.git("rev-parse", "--abbrev-ref", "HEAD")
        for name in ("alpha", "beta", "gamma", "delta"):
            self.commit({f"src/{name}.py": "N = 0\n",
                         f"tests/test_{name}.py": f"# map-links: src/{name}.py\n"}, f"add {name}")
        self.commit({"tests/test_alpha_beta.py": "# map-links: src/alpha.py src/beta.py\n"}, "shared test")
        self.commit({"tests/test_gamma_delta.py": "# map-links: src/gamma.py src/delta.py\n"}, "older shared test")
        self.commit({"src/delta.py": "N = 1\n"}, "trunk work from before the lane was cut")
        self.git("branch", "lane")

    def on_lane(self, files):
        self.git("checkout", "-q", "lane")
        tip = self.commit(files, "lane work")
        self.git("checkout", "-q", self.trunk)
        return tip

    def interaction(self, base, tip):
        return livegate.interaction(c.find_project(self.repo), self.repo, base, tip)

    def test_only_the_tests_both_the_lane_and_trunk_reach(self):
        tip = self.on_lane({"src/alpha.py": "N = 2\n", "src/gamma.py": "N = 2\n"})
        base = self.commit({"src/beta.py": "N = 2\n"}, "trunk moves")
        # test_alpha: the lane only; test_beta: trunk only; test_gamma_delta: trunk changed delta before the merge-base
        self.assertEqual(self.interaction(base, tip), ["tests/test_alpha_beta.py"])

    def test_the_names_are_sorted_and_a_changed_test_counts_for_its_side(self):
        tip = self.on_lane({"src/gamma.py": "N = 2\n", "src/alpha.py": "N = 2\n",
                            "tests/test_beta.py": "# map-links: src/beta.py\nX = 1\n"})
        base = self.commit({"src/delta.py": "N = 2\n", "src/beta.py": "N = 2\n"}, "trunk moves")
        self.assertEqual(self.interaction(base, tip),
                         ["tests/test_alpha_beta.py", "tests/test_beta.py", "tests/test_gamma_delta.py"])

    def test_apart_changes_share_no_test(self):
        tip = self.on_lane({"src/alpha.py": "N = 2\n"})
        base = self.commit({"src/delta.py": "N = 2\n"}, "trunk moves")
        self.assertEqual(self.interaction(base, tip), [])

    def test_a_trunk_that_has_not_moved_has_nothing_to_interact_with(self):
        base = self.git("rev-parse", "HEAD")
        tip = self.on_lane({"src/alpha.py": "N = 2\n", "src/beta.py": "N = 2\n"})
        self.assertEqual(self.interaction(base, tip), [])

    def test_on_the_merged_scratch_tree_a_test_the_lane_added_for_both_sources_is_found(self):
        tip = self.on_lane({"src/alpha.py": "N = 2\n",
                            "tests/test_new.py": "# map-links: src/alpha.py src/beta.py\n"})
        base = self.commit({"src/beta.py": "N = 2\n"}, "trunk moves")
        wt = os.path.join(os.path.dirname(self.repo), "merged")
        self.git("worktree", "add", "-q", "--detach", wt, base)
        self.git("-C", wt, "merge", "-q", "--no-ff", "-m", "merge lane", tip)
        p = c.find_project(self.repo)
        got = livegate.interaction(c.Project(p.slug, wt, p.dir, p.lane), self.repo, base, tip)
        self.assertEqual(got, ["tests/test_alpha_beta.py", "tests/test_new.py"])

    def test_another_runners_tests_are_left_to_its_own_gate(self):
        self.commit({"ui/panel.test.tsx": "// map-links: src/alpha.py src/beta.py\n"}, "ui test")
        p = c.find_project(self.repo)
        c.update_meta(p, affected_by={".tsx": "npm test {tests}"})
        self.git("branch", "-f", "lane")
        tip = self.on_lane({"src/alpha.py": "N = 2\n"})
        base = self.commit({"src/beta.py": "N = 2\n"}, "trunk moves")
        self.assertEqual(self.interaction(base, tip), ["tests/test_alpha_beta.py"])

    def test_a_commit_git_does_not_know_is_an_error_not_an_empty_set(self):
        tip = self.on_lane({"src/alpha.py": "N = 2\n"})
        with self.assertRaises(cli.UsageError):
            self.interaction("0" * 40, tip)

    def test_no_affected_command_is_an_error_not_an_empty_set(self):
        tip = self.on_lane({"src/alpha.py": "N = 2\n"})
        base = self.commit({"src/beta.py": "N = 2\n"}, "trunk moves")
        c.update_meta(c.find_project(self.repo), affected=None)
        with self.assertRaises(cli.UsageError):
            self.interaction(base, tip)

    def test_no_affected_command_is_an_error_even_when_trunk_has_not_moved(self):
        base = self.git("rev-parse", "HEAD")
        tip = self.on_lane({"src/alpha.py": "N = 2\n"})
        c.update_meta(c.find_project(self.repo), affected=None)
        with self.assertRaises(cli.UsageError):
            self.interaction(base, tip)


class SplitNoSuiteBehind(ForemanTestCase):  # T-7037: with no affected template, the rest still go behind the front gate
    def split(self, checks, **meta):
        return livegate.split(checks, {"path": self.repo, **meta})

    def test_with_no_suite_the_checks_go_behind_and_only_front_checks_stay_in_front(self):
        self.assertEqual(self.split(["lint", "doctor"]), ([], ["lint", "doctor"]))
        self.assertEqual(self.split(["lint", "doctor"], front_checks=["doctor"]), (["doctor"], ["lint"]))

    def test_a_no_suite_split_keeps_the_configured_order_behind(self):
        self.assertEqual(self.split(["typecheck", "lint", "doctor"]), ([], ["typecheck", "lint", "doctor"]))
