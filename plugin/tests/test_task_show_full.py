"""T-4924: `sampo task show ID --full` prints the brief and its story (what --story prints) in one call. Two sessions
reached for it and found only --story, which prints the ledger alone."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c


class TaskShowFull(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = json.loads(self.fm("task", "new", "Show the whole task", "--type", "FEATURE", "--tier", "S",
                                      "--ac", "shows :: true", "--step", "print it", "--json").stdout)["id"]
        self.fm("focus", self.tid)
        self.fm("task", "log", "a note on the way")

    def test_grep_prints_the_matching_lines_of_the_same_show_numbered(self):  # T-11688
        for show in ((), ("--story",), ("--section", "Steps")):
            lines = self.fm("task", "show", self.tid, *show).stdout.splitlines()
            want = [f"{n}:{ln}" for n, ln in enumerate(lines, 1) if "print it" in ln or "a note" in ln]
            self.assertTrue(want, show)
            self.assertEqual(self.fm("task", "show", self.tid, *show, "--grep", "print it|a note").stdout.splitlines(), want)
        self.assertEqual(self.fm("task", "show", "--grep", "print it", self.tid).stdout,
                         self.fm("task", "show", self.tid, "--grep=print it").stdout, "the text is no task id, wherever it stands")

    def test_grep_takes_plain_text_that_is_no_pattern_and_says_when_nothing_matches(self):  # T-11688
        self.fm("task", "log", "called f(x and stopped")
        self.assertIn("called f(x", self.fm("task", "show", self.tid, "--grep", "f(x").stdout)
        r = self.fm("task", "show", self.tid, "--grep", "nowhere at all")
        self.assertEqual(r.stdout, "")
        self.assertIn(f"no line of {self.tid} matches", r.stderr)
        got = json.loads(self.fm("task", "show", self.tid, "--grep", "f(x", "--json").stdout)
        self.assertEqual((got["id"], len(got["lines"])), (self.tid, 1))
        self.assertIn("called f(x", got["lines"][0]["text"])

    def test_full_exits_zero_and_holds_the_brief_then_the_story(self):
        r = self.fm("task", "show", self.tid, "--full")
        self.assertEqual(r.returncode, 0, r.stderr)
        brief = self.fm("task", "show", self.tid).stdout
        story = self.fm("task", "show", self.tid, "--story").stdout
        self.assertTrue(brief and story, "both halves exist to compare")
        self.assertTrue(r.stdout.startswith(brief), "the brief comes first, as plain show prints it")
        self.assertTrue(r.stdout.endswith(story), "the story follows, as --story prints it")
        self.assertIn("## Steps", r.stdout, "the brief's sections are in it")
        self.assertIn("a note on the way", r.stdout, "the story's log is in it")

    def test_story_with_full_is_full_not_the_story_alone(self):
        full = self.fm("task", "show", self.tid, "--full").stdout
        self.assertEqual(self.fm("task", "show", self.tid, "--story", "--full").stdout, full)
        self.assertIn("## Steps", full)

    def test_full_json_is_the_brief_detail_with_the_story_under_story(self):
        d = json.loads(self.fm("task", "show", self.tid, "--full", "--json").stdout)
        self.assertEqual(d["id"], self.tid)
        self.assertIn("criteria", d, "the brief's JSON is kept")
        self.assertEqual(d["story"], json.loads(self.fm("task", "show", self.tid, "--story", "--json").stdout))

    def test_full_writes_nothing(self):
        path = c.find_brief(c.find_project(self.repo), self.tid).path
        with open(path) as f:
            before = f.read()
        self.fm("task", "show", self.tid, "--full")
        self.fm("task", "show", self.tid, "--full")
        with open(path) as f:
            self.assertEqual(f.read(), before, "a read: a second run changes nothing")

    def test_full_on_an_unknown_id_fails_like_show(self):
        r = self.fm("task", "show", "T-9999", "--full", check=False)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("no task T-9999", r.stderr)

    def test_diff_prints_the_stat_then_the_brief_in_one_call(self):  # T-7937: the routine's git diff --stat, then the task
        with open(os.path.join(self.repo, "README.md"), "a") as f:  # a tracked file (git_repo's template) with a change
            f.write("one more line\n")
        r = self.fm("task", "show", self.tid, "--diff", "--full")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("README.md", r.stdout)
        self.assertIn("1 file changed", r.stdout)
        self.assertTrue(r.stdout.index("1 file changed") < r.stdout.index("## Steps"), "the diff comes first, then the brief")
        full = self.fm("task", "show", self.tid, "--full").stdout
        self.assertTrue(r.stdout.endswith(full), "the full brief and story follow, as --full prints them alone")

    def test_diff_with_no_changes_says_so(self):
        r = self.fm("task", "show", self.tid, "--diff")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("no working-tree changes", r.stdout)
        self.assertIn("staged and untracked files are not listed", r.stdout, "a staged-only change must not read as none")
        self.assertIn("## Steps", r.stdout)

    def test_diff_with_json_keeps_stdout_valid_json(self):
        r = self.fm("task", "show", self.tid, "--diff", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["id"], self.tid)
        self.assertIn("no working-tree changes", r.stderr)

    def test_diff_with_several_ids_stops_before_any_brief_when_git_fails(self):  # AC: the stat's failure stops every id's brief
        shutil.rmtree(os.path.join(self.repo, ".git"))
        r = self.fm("task", "show", self.tid, self.tid, "--diff", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("## Steps", r.stdout)

    def test_diff_stops_the_show_when_git_fails(self):  # a failing first step: its error, no brief, the exit code of git
        shutil.rmtree(os.path.join(self.repo, ".git"))  # the project's repo is gone: git has no repository to diff
        r = self.fm("task", "show", self.tid, "--diff", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("## Steps", r.stdout, "the brief is not printed after a failed diff")
        self.assertIn("git", r.stderr.lower())

    def test_diff_with_a_missing_first_id_stops_before_any_brief(self):  # T-7937: the routine stops at a failed id too
        r = self.fm("task", "show", "T-9999", self.tid, "--diff", check=False)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("T-9999", r.stderr, "the missing id is named")
        self.assertNotIn("## Steps", r.stdout, "the real task's brief is not printed after the error")

    def test_diff_when_git_cannot_run_says_so_and_shows_no_brief(self):  # no git on PATH is an error, not a traceback
        from sampo import cli
        args = types.SimpleNamespace(id=["T-1"], diff=True, json=False)
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(cli.subprocess, "run", side_effect=FileNotFoundError(2, "No such file or directory", "git")), \
                mock.patch.object(cli, "need_brief") as brief, contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = cli.task_show(types.SimpleNamespace(root=self.tmp), args)
        self.assertNotEqual(rc, 0)
        self.assertIn("git", err.getvalue())
        self.assertEqual(out.getvalue(), "")
        brief.assert_not_called()

    def test_diff_gives_git_a_time_limit_and_reports_a_timeout(self):  # a git that hangs must not hang the show
        from sampo import cli
        args = types.SimpleNamespace(id=["T-1"], diff=True, json=False)
        err = io.StringIO()
        with mock.patch.object(cli.subprocess, "run", side_effect=subprocess.TimeoutExpired(["git", "diff", "--stat"], 30)) as run, \
                mock.patch.object(cli, "need_brief") as brief, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            rc = cli.task_show(types.SimpleNamespace(root=self.tmp), args)
        self.assertEqual(run.call_args.kwargs.get("timeout"), 30, "the limit is 30 s, passed to git")
        self.assertEqual(rc, 124, "a timeout is its own exit code, not git's 1 (no match)")
        self.assertIn("timed out", err.getvalue())
        brief.assert_not_called()

    def test_diff_with_an_undecodable_file_name_still_shows_the_stat(self):  # a raw non-UTF-8 name must not crash the show
        name = os.path.join(os.fsencode(self.repo), b"f\xff.txt")
        with open(name, "wb") as f:
            f.write(b"one\n")
        git = ["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run([*git, "add", "-A"], check=True, capture_output=True)
        subprocess.run([*git, "commit", "-qm", "add a raw name"], check=True, capture_output=True)
        with open(name, "ab") as f:
            f.write(b"two\n")
        r = self.fm("task", "show", self.tid, "--diff")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("1 file changed", r.stdout)
        self.assertIn("## Steps", r.stdout)

    def test_diff_runs_git_in_the_projects_root_without_inherited_git_vars(self):  # `-p PROJECT` from another directory
        from sampo import cli                                                      # diffs that project, and GIT_DIR can't redirect it
        args = types.SimpleNamespace(id=["T-1"], diff=True, json=False)
        ok = subprocess.CompletedProcess(["git"], 0, stdout=" a | 1 +\n", stderr="")
        with mock.patch.dict(os.environ, {"GIT_DIR": "/elsewhere/.git"}), \
                mock.patch.object(cli.subprocess, "run", return_value=ok) as run, mock.patch.object(cli, "need_brief"), \
                mock.patch.object(cli, "_show_one"), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            cli.task_show(types.SimpleNamespace(root=self.tmp), args)
        cmd = [a for a in run.call_args_list[-1].args[0]]
        self.assertEqual(cmd[cmd.index("-C") + 1], self.tmp)
        self.assertNotIn("GIT_DIR", run.call_args_list[-1].kwargs["env"])

    def test_the_help_says_what_full_adds(self):
        helped = " ".join(self.fm("task", "show", "--help").stdout.split())  # argparse wraps lines; join them
        self.assertIn("--full the brief, then its story", helped)


if __name__ == "__main__":
    unittest.main()
