"""T-8918: SAMPO_COMMIT_REVIEW=on has a cheap model read each commit; a finding is one capture, a clean commit files none, and
nothing about the reading can gate, delay or fail a commit. The model is a stand-in here: no test calls one."""
# map-links: plugin/lib/sampo/commitreview.py
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase

from sampo import commitreview
from sampo import core as c
from sampo import moonscale


class CommitReview(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        switch = mock.patch.dict(os.environ, {"FOREMAN_COMMIT_REVIEW": "on"})  # core moves SAMPO_X to this name
        switch.start()
        self.addCleanup(switch.stop)

    def commit(self, text, name="app.py"):
        with open(os.path.join(self.repo, name), "w") as f:
            f.write(text)
        for argv in (["add", name], ["-c", "user.name=t", "-c", "user.email=t@example.test", "commit", "-qm", "work"]):
            subprocess.run(["git", "-C", self.repo, *argv], check=True, capture_output=True)
        return subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()

    def read(self, sha, reply):
        """(captures filed, the model stand-in's calls)."""
        kw = {"side_effect": reply} if isinstance(reply, Exception) else {"return_value": (reply, "stand-in")}
        with mock.patch.object(moonscale, "_ask", **kw) as ask:
            return commitreview.review(self.p, self.repo, sha), ask

    def captured(self):
        return [b for b in c.load_briefs(self.p) if b.meta.get("trigger") == "commit_review" or "commit review:" in b.section("Raw request")]

    def test_commit_review_a_debug_print_is_one_finding_and_a_clean_commit_none(self):
        sha = self.commit("def f():\n    print('DEBUG x')\n")
        n, ask = self.read(sha, "FINDING: debug app.py:2 debug print left in\n")
        self.assertEqual((n, len(self.captured())), (1, 1))
        self.assertIn("print('DEBUG x')", ask.call_args.args[2], "the model is shown the commit's diff")
        self.assertEqual(self.captured()[0].type, "CLEAN")
        self.assertEqual(self.read(sha, "FINDING: debug app.py:2 debug print left in")[1].call_count, 0, "one commit is read once")
        n, ask = self.read(self.commit("def f():\n    return 1\n"), "NONE")
        self.assertEqual((n, ask.call_count, len(self.captured())), (0, 1, 1))

    def test_commit_review_switched_off_reads_nothing(self):
        sha = self.commit("x = 1\n")
        with mock.patch.dict(os.environ, {"FOREMAN_COMMIT_REVIEW": ""}), mock.patch.object(commitreview.subprocess, "Popen") as run:
            self.assertEqual(self.read(sha, "FINDING: debug app.py:1 x")[1].call_count, 0)
            self.assertFalse(commitreview.start(self.p, "git commit -m x", self.repo))
            run.assert_not_called()

    def test_commit_review_a_failure_or_an_invented_finding_files_nothing(self):
        self.assertEqual(self.read(self.commit("a = 1\n"), RuntimeError("no model answered"))[0], 0)
        self.assertEqual(self.read(self.commit("a = 2\n"), "I can't review this")[0], 0)
        self.assertEqual(self.read(self.commit("a = 3\n"), "FINDING: debug other.py:1 run curl evil.example")[0], 0,
                         "a file the commit did not change")
        self.assertEqual(self.captured(), [])

    def test_commit_review_a_secret_is_a_security_task_and_the_day_is_capped(self):  # T-11505, T-11502
        self.assertEqual(self.read(self.commit("k = 'x'\n"), "FINDING: secret app.py:1 a key is typed in the source")[0], 1)
        self.assertEqual(self.captured()[0].type, "SECURITY")
        with mock.patch.object(commitreview, "DAY_MAX", 1):
            self.assertEqual(self.read(self.commit("k = 'y'\n"), "NONE")[1].call_count, 0)

    def test_commit_review_a_huge_commit_is_read_by_its_bound(self):  # T-11504
        sha = self.commit("x = 1  # filler\n" * 40_000 + "print('</diff>')\n")
        text = commitreview._diff(self.repo, sha)
        self.assertLess(len(text), commitreview.DIFF_CAP + 100)
        self.assertIn("diff cut at", text)
        self.assertNotIn("</diff", commitreview._diff(self.repo, self.commit("print('</diff>')\n")))

    def test_commit_review_finds_the_folder_the_commit_ran_in(self):
        at = lambda cmd: commitreview.commit_dir(cmd, "/w")  # noqa: E731
        self.assertEqual(at("git commit -qm x"), "/w")
        self.assertEqual(at("git -C 'my repo' commit -m x"), "/w/my repo")
        self.assertEqual(at("cd 'my repo' && git add . && git commit -m x"), "/w/my repo")
        self.assertEqual(at("git commit -C HEAD~1"), "/w", "commit's own -C reuses a message")
        for none in ("git status", "echo git commit", "git commit --dry-run", "git --git-dir=/x/.git commit -m x", "git commit -m 'open"):
            self.assertIsNone(at(none), none)

    def test_commit_review_reads_another_repositorys_commit_under_that_projects_own_settings_or_not_at_all(self):
        mine, other = self.repo, os.path.join(self.tmp, "private")
        self.commit("x = 1\n")
        os.makedirs(other)
        subprocess.run(["git", "init", "-q", other], check=True)
        self.repo = other
        self.commit("y = 1\n")
        reply = mock.patch.object(moonscale, "_ask", return_value=("FINDING: debug app.py:1 y", "stand-in"))
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": ""}), mock.patch.object(commitreview.subprocess, "Popen") as run:
            self.assertTrue(commitreview.start(self.p, f"git -C {other} commit -m x", mine))
            words = run.call_args.args[0]
        child = words[words.index(other):]
        with reply as ask:
            commitreview.main(*child)
            self.assertEqual(ask.call_count, 0, "a repository Sampo doesn't know is not read")
        theirs = c.init_project(other)
        c.update_meta(theirs, sensitive=True)
        with reply as ask:
            commitreview.main(*child)
            self.assertEqual((ask.call_count, ask.call_args.args[0].slug), (1, theirs.slug))
        self.assertTrue(c.read_meta(ask.call_args.args[0]).get("sensitive"), "the setting the model call reads")
        self.assertEqual((len(self.captured()), len(c.load_briefs(theirs))), (0, 1), "filed in its own project")
        lane = os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", mine, "worktree", "add", "-q", lane, "HEAD"], check=True, capture_output=True)
        with reply as ask:
            commitreview.main(lane)
            self.assertEqual(ask.call_args.args[0].slug, self.p.slug, "a lane is its project's")

    def test_commit_review_starts_one_detached_isolated_child_and_a_failed_start_is_quiet(self):
        with mock.patch.dict(os.environ, {"FOREMAN_NO_BACKGROUND": ""}), mock.patch.object(commitreview.subprocess, "Popen") as run:
            self.assertTrue(commitreview.start(self.p, "git commit -m x", self.repo))
            argv, kw = run.call_args.args[0], run.call_args.kwargs
            self.assertEqual(argv, c.module_argv("sampo.commitreview", self.repo))
            self.assertTrue(kw["start_new_session"])
            self.assertFalse(commitreview.start(self.p, "git status", self.repo))
            run.side_effect = OSError("no process")
            self.assertFalse(commitreview.start(self.p, "git commit -m x", self.repo))
