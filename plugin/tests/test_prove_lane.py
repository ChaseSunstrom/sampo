"""T-3940: sampo task prove reads the changed tests from the task's lane and runs green there while the lane's branch
is unmerged; a merged or laneless task proves from the main tree as before."""
import json
import os
import shlex
import subprocess
import tempfile
import unittest

from helpers import ForemanTestCase

TEST = "import sys\nsys.exit(0 if open('app.txt').read().strip() == 'new' else 1)\n"


class ProveLane(ForemanTestCase):
    def git(self, *a, cwd=None):
        return subprocess.run(["git", "-C", cwd or self.repo, *a], check=True, capture_output=True, text=True).stdout

    def put(self, root, rel, text):
        with open(os.path.join(root, rel), "w") as f:
            f.write(text)

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.put(self.repo, "app.txt", "old\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")
        self.lane = os.path.join(self.tmp, "lane")
        self.git("worktree", "add", "-q", "-b", "foreman/lane", self.lane)
        self.tid = json.loads(self.fm("task", "new", "fix app", "--type", "FIX", "--tier", "S", "--ac", "ok :: true",
                                      "--step", "s", "--json", "--focus", cwd=self.lane).stdout)["id"]
        self.put(self.lane, "test_app.py", TEST)
        self.put(self.lane, "app.txt", "new\n")
        self.git("add", "test_app.py", "app.txt", cwd=self.lane)
        self.git("commit", "-qm", "fix", cwd=self.lane)

    def prove(self):
        return self.fm("task", "prove", self.tid, "--run", "python3 test_app.py", check=False)

    def test_an_unmerged_lane_proves_red_then_green_from_the_lane(self):
        r = self.prove()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("proved: fails without the change", r.stdout)

    def test_a_rule_that_passes_without_the_change_keeps_a_feature_open(self):  # T-14952
        from sampo import core as c
        p = c.find_project(self.repo)
        b = c.find_brief(p, self.tid)
        b.meta["type"] = "FEATURE"
        c.save_brief(p, b)
        self.assertIsNone(c.find_brief(c.find_project(self.repo), self.tid).proof_gap(), "no rule: a FEATURE owes no red run")
        for text, cmd in (("RULE: For every line, it is text.", "grep -q . app.txt"),
                          ("RULE: For every line, it is not old.", "python3 test_app.py")):
            self.fm("task", "ac", self.tid, "add", text, "--verify", cmd, cwd=self.lane)

        def gap():
            return c.find_brief(c.find_project(self.repo), self.tid).proof_gap() or ""
        self.assertIn("--run 'grep -q . app.txt' (a RULE criterion's own check", gap())
        self.assertNotEqual(self.fm("task", "prove", self.tid, "--run", "grep -q . app.txt", check=False).returncode, 0)
        self.assertIn("grep -q . app.txt", gap(), "green on both trees: the rule tests nothing")
        self.fm("task", "ac", self.tid, "rm", "2", cwd=self.lane)
        self.assertIn("test_app.py", gap(), "each rule answers for itself")
        self.assertEqual(self.prove().returncode, 0)
        self.assertEqual(gap(), "")

    def _broken_fixture(self, phase):
        from sampo import core as c
        self.put(self.lane, "test_app.py",
                 "import unittest\nfrom pathlib import Path\n"
                 "old = Path('app.txt').read_text().strip() == 'old'\n"
                 f"stage = {phase!r} if old else ''\n"
                 "if stage == 'import': unittest.absent_helper()\n"
                 "if stage == 'loader': import no_such_test_helper\n"
                 "class App(unittest.TestCase):\n"
                 "    @classmethod\n"
                 "    def setUpClass(cls):\n"
                 "        if stage == 'class': unittest.absent_helper()\n"
                 "    def setUp(self):\n"
                 "        if stage == 'setup': unittest.absent_helper()\n"
                 "    def test_app(self): self.assertTrue(True)\n")
        self.git("commit", "-am", phase, cwd=self.lane)
        r = self.fm("task", "prove", self.tid, "--run", "python3 -m unittest test_app", "--json", check=False)
        result = json.loads(r.stdout)
        self.assertIn(result["red"], (1, 5), result)  # unittest on 3.12 exits 5 when no test ran, even after a class error
        self.assertEqual(result["green"], 0, result)
        self.assertFalse(result["proved"], result)
        self.assertNotEqual(r.returncode, 0)
        brief = c.find_brief(c.find_project(self.repo), self.tid)
        self.assertIsNone(brief.red_green_cmd())
        self.assertIn("[inconclusive]", brief.section("Verification evidence"))

    def test_import_crash_is_not_a_regression_witness(self):
        self._broken_fixture("import")

    def test_setup_crash_is_not_a_regression_witness(self):
        self._broken_fixture("setup")

    def test_class_crash_is_not_a_regression_witness(self):
        self._broken_fixture("class")

    def test_loader_crash_is_not_a_regression_witness(self):
        self._broken_fixture("loader")

    def test_a_real_failure_in_the_body_still_proves_the_change(self):
        self.put(self.lane, "test_app.py",
                 "import unittest\nfrom pathlib import Path\n"
                 "class _FailedTest(unittest.TestCase):\n"
                 "    def test_app(self):\n"
                 "        self.assertEqual(Path('app.txt').read_text().strip(), 'new', 'setUp failed')\n")
        self.git("commit", "-am", "exercise the actual value", cwd=self.lane)
        r = self.fm("task", "prove", self.tid, "--run", "python3 -m unittest test_app", "--json", check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(json.loads(r.stdout)["proved"])

    def test_a_selector_unknown_to_the_old_runner_cannot_prove_a_repair(self):
        self.put(self.lane, "test_app.py",
                 "import sys\nif open('app.txt').read().strip() == 'old':\n"
                 "    sys.exit('run.py: no test matches test_app.Case.test_new')\n"
                 "print('Ran 1 test in 0.1s')\n")
        self.git("commit", "-am", "only the new runner accepts this selector", cwd=self.lane)
        r = self.prove()
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("not proved", r.stdout + r.stderr)
        from sampo import core as c
        brief = c.find_brief(c.find_project(self.repo), self.tid)
        self.assertIsNone(brief.red_green_cmd())
        self.assertIn("[inconclusive]", brief.section("Verification evidence"))

    def test_a_partial_selector_failure_is_no_witness_even_if_a_sibling_test_ran(self):
        from sampo import core as c
        cmd = "python3 plugin/tests/run.py test_old test_new"
        miss = "run.py: no test matches test_new\n"
        for output in (miss, miss + "Ran 1 test in 0.5s\nOK", "Ran 1 test in 0.1s\n" + miss):
            for code in (0, 1):
                self.assertTrue(c.incomplete_check(cmd, code, output))
        self.assertFalse(c.incomplete_check(cmd, 1, "AssertionError: 'run.py: no test matches test_new'\nRan 2 tests in 0.1s\n"))

    def test_an_absolute_cd_back_to_the_fixed_lane_cannot_run_both_checks_there(self):
        alias = os.path.join(self.tmp, "lane alias (fixed)")
        os.symlink(self.lane, alias)
        for index, command in enumerate((f"cd {shlex.quote(self.lane)}", f"cd -- {shlex.quote(alias)}")):
            marker = os.path.join(self.tmp, f"started-{index}")
            with self.subTest(command=command):
                cmd = f"{command} && touch {shlex.quote(marker)} && python3 test_app.py"
                r = self.fm("task", "prove", self.tid, "--run", cmd, check=False)
                self.assertNotEqual(r.returncode, 0)
                self.assertFalse(os.path.exists(marker), "the check already escaped the proof tree")
                self.assertRegex(r.stdout + r.stderr, "repo-relative|won't run")  # T-14024 refuses a cd it can't read before that

    def test_the_recorded_lane_is_still_the_wrong_directory_after_it_merges(self):
        self.git("merge", "--ff-only", "foreman/lane")
        cmd = f"cd {shlex.quote(self.lane)} && python3 test_app.py"
        r = self.fm("task", "prove", self.tid, "--run", cmd, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("repo-relative", r.stdout + r.stderr)

    def test_a_main_path_that_the_runner_maps_into_the_proof_tree_remains_valid(self):
        cmd = f"cd {shlex.quote(self.repo)} && python3 test_app.py"
        r = self.fm("task", "prove", self.tid, "--run", cmd, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("proved: fails without the change", r.stdout)

    def test_a_quoted_argument_mentioning_cd_does_not_change_the_directory(self):
        cmd = f"echo {shlex.quote('cd ' + self.lane)} && python3 test_app.py"
        r = self.fm("task", "prove", self.tid, "--run", cmd, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_similarly_named_directory_is_not_the_live_lane(self):
        folder = self.lane + "-fixtures"
        os.mkdir(folder)
        cmd = f"cd {shlex.quote(folder)} && cd {shlex.quote(self.repo)} && python3 test_app.py"  # (`cd -` is refused: T-14024)
        r = self.fm("task", "prove", self.tid, "--run", cmd, check=False)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_dirty_lane_is_refused(self):
        self.put(self.lane, "app.txt", "wip\n")
        r = self.prove()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("uncommitted", r.stdout + r.stderr)

    def test_a_start_point_recorded_late_in_a_lane_is_its_fork_not_its_head(self):
        # T-4069: a focus that kept no start point had evidence record HEAD, the fix commit: prove then carried no test
        from sampo import core as c
        p = c.find_project(self.lane)
        b = c.find_brief(p, self.tid)
        b.meta.pop("base", None)
        b.meta.pop("base_tree", None)
        c.save_brief(p, b)
        self.fm("task", "evidence", self.tid, "--run", "python3 test_app.py", cwd=self.lane)
        self.assertEqual(c.find_brief(p, self.tid).meta.get("base"), self.git("rev-parse", "HEAD").strip(),
                         "the main checkout's HEAD, where the lane forked")
        r = self.prove()
        self.assertIn("proved: fails without the change", r.stdout, r.stdout + r.stderr)

    def test_a_merged_lane_proves_from_the_main_tree(self):
        self.git("merge", "--ff-only", "foreman/lane")
        r = self.prove()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("proved: fails without the change", r.stdout)


class QueuedRedRun(unittest.TestCase):  # T-12394: a red run that waits out its cap for a CPU slot never started: it proves nothing
    def test_T12394_a_run_that_waits_out_its_cap_for_a_slot_returns_the_slot_message(self):
        import contextlib
        from unittest import mock
        from sampo import cli, core as c
        pool = mock.Mock(fcntl=True, SLOT_ENV="SAMPO_SLOT")
        pool.slot_count.return_value = 2

        @contextlib.contextmanager
        def no_slot(**kw):
            yield None

        pool.cpu_slot = no_slot
        root = tempfile.mkdtemp(prefix="t12394-")
        env = {k: v for k, v in os.environ.items() if k not in ("SAMPO_SLOT", "FOREMAN_SLOT")}
        with mock.patch.object(cli, "_run_timing", return_value=pool), mock.patch.dict(os.environ, env, clear=True):
            code, out = c.run_command(root, "true", 5)
        self.assertEqual(code, 124)
        self.assertEqual(out, c.SLOT_WAIT_MSG, "the queued run is named as one that never started")


if __name__ == "__main__":
    import unittest
    unittest.main()
