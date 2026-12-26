"""A criterion that came in through the heredoc of `sampo intake` is text to the Bash hook, so each place that later runs its
command asks the guard first: evidence, finish, accept, the lane merge and the train, the pilot's own test, the look at
trunk before a build, and a replay case."""
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase, git_repo
from sampo import bench, cli, core as c, lanepilot, lanes, train

BAD = "rm -rf ~/keep"


class StoredCriterion(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.repo = git_repo(self.tmp, "repo")
        self.fm("init", cwd=self.repo)
        self.keep = os.path.join(self.home, "keep")
        os.makedirs(self.keep)
        self.fm("intake", cwd=self.repo, input=f"FIX: tidy the notes\nDONE-WHEN: the notes are gone :: {BAD}\n")
        self.p = c.find_project(self.repo)
        self.b = c.load_briefs(self.p)[0]
        self.assertIn(BAD, self.b.section("Raw request"))
        self.b.add_ac("the notes are gone", BAD)  # what a planner makes of the line
        c.save_brief(self.p, self.b)

    def test_the_intake_stored_the_command(self):
        self.assertEqual([cmd for _, cmd in self.b.verify_cmds()], [BAD])

    def test_evidence_and_finish_refuse_it(self):
        self.fm("focus", self.b.id, cwd=self.repo, check=False)
        for args in (("task", "evidence", self.b.id, "--ac", "1"), ("task", "finish", self.b.id, "--audit", "read it whole")):
            with self.subTest(args=args[1]):
                r = self.fm(*args, cwd=self.repo, check=False)
                self.assertNotEqual(r.returncode, 0)
                self.assertTrue(os.path.isdir(self.keep), r.stdout + r.stderr)
        r = self.fm("task", "evidence", self.b.id, "--ac", "1", cwd=self.repo, check=False)
        self.assertIn("won't run the stored command", r.stdout + r.stderr)

    def test_every_runner_in_a_lane_refuses_it(self):
        lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "x", lane], check=True)
        self.b.meta.update(lane=lane, lane_branch="x")
        with mock.patch.object(c, "run_command", side_effect=AssertionError("it ran")), \
                mock.patch.object(train, "_criterion_status", side_effect=AssertionError("it ran")), \
                mock.patch("sampo.ideas._popen", side_effect=AssertionError("it ran")), mock.patch.object(c, "wait_for_load"):
            for p in (self.p, None):  # the train hands no project
                with self.assertRaisesRegex(c.PolicyError, "won't run the stored command"):
                    lanes._verify(self.b, p)
            self.assertIn("won't run the stored command", train._criteria_red(self.b, lane)[0][2])
            said = lanepilot._fix_test_tail(self.b, lane)
            self.assertTrue(said.startswith(lanepilot.TEST_NOT_RUN) and "won't run the stored command" in said, said)
            got = lanes.verify_at_head(self.p, self.b, self.repo)
            self.assertEqual((got[0], [n for n, _, _ in got[1]]), ([], [1]))
        self.assertTrue(os.path.isdir(self.keep))

    def test_a_script_is_read_in_the_folder_it_runs_in(self):
        """The lane's own check.sh is what runs: one that is new there, or changed there, is the one the guard reads."""
        lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.repo, "worktree", "add", "-q", "-b", "x", lane], check=True)
        for here, there, fine in (("true\n", BAD + "\n", False), (None, BAD + "\n", False), (BAD + "\n", "true\n", True)):
            for folder, text in ((self.repo, here), (lane, there)):
                path = os.path.join(folder, "check.sh")
                if text is None:
                    os.remove(path)
                else:
                    with open(path, "w") as f:
                        f.write(text)
            with self.subTest(main=here, lane=there):
                if fine:
                    cli.guard_criterion(self.b, lane, "bash check.sh")
                else:
                    with self.assertRaisesRegex(c.PolicyError, "won't run the stored command"):
                        cli.guard_criterion(self.b, lane, "bash check.sh")

    def test_a_replay_case_with_it_is_left_out(self):
        self.b.meta["status"] = "done"
        with mock.patch.object(c, "load_briefs", return_value=[self.b]), mock.patch.object(bench, "_commit", return_value=("HEAD", "HEAD")), \
                mock.patch.object(bench, "_safe_git", return_value=mock.Mock(stdout="test_a.py\0")), \
                mock.patch.object(bench, "validate", side_effect=AssertionError("it ran")):
            cases, skipped = bench.build(self.p)
        self.assertEqual(cases, [])
        self.assertIn("won't run the stored command", skipped[0])

    def test_an_ordinary_criterion_still_runs(self):
        with mock.patch.object(cli.c, "run_command", return_value=(0, "ok")) as run, mock.patch.object(c, "wait_for_load"), \
                mock.patch.object(self.b, "verify_cmds", return_value=[(1, "python3 -m unittest test_a"), (2, "grep -q x README.md")]):
            lanes._verify(self.b, where=self.repo)
        self.assertEqual(run.call_count, 2)
