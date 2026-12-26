#!/usr/bin/env python3
# FEATURE T-1169: a file already dirty when the task was focused stays out of its commit unless finish gets --with FILE
import os
import subprocess

from helpers import ForemanTestCase


class DirtyAtFocus(ForemanTestCase):
    def write(self, name, text, old=False):
        path = os.path.join(self.repo, name)
        with open(path, "w") as f:
            f.write(text)
        if old:  # the user's own work predates the task (T-1177: a file written as it starts is the task's)
            os.utime(path, (os.path.getmtime(path) - 600,) * 2)

    def git(self, *a):
        return subprocess.run(["git", "-C", self.repo, *a], capture_output=True, text=True, check=True).stdout

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.write("mine.py", "a = 0\n")
        self.write("clean.py", "b = 0\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "files")
        self.write("mine.py", "a = 1  # the user's own\n", old=True)  # dirty before the focus
        self.fm("task", "new", "T", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        self.write("mine.py", "a = 2\n")  # the task edits it too
        self.write("clean.py", "b = 1\n")

    def finish(self, *extra):
        return self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true", "--commit", "Do it", *extra)

    def committed(self):
        return self.git("show", "--name-only", "--format=").splitlines()

    def test_dirty_file_is_named_and_left_out(self):
        r = self.finish()
        self.assertEqual(self.committed(), ["clean.py"])
        self.assertIn("mine.py", r.stdout)
        self.assertIn("--with", r.stdout)
        self.assertIn("mine.py", self.git("status", "--porcelain"))

    def test_a_tracked_file_deleted_after_the_focus_is_committed_as_a_deletion(self):
        # T-2268: an rm after the focus is the task's change; one made before it is not
        os.remove(os.path.join(self.repo, "clean.py"))
        self.finish()
        self.assertIn("clean.py", self.committed())
        self.assertNotIn("clean.py", self.git("ls-files"))

    def test_a_rename_by_rm_commits_the_old_name_too(self):
        # T-2268: git's rename detection listed only the new name, so the rm of the old one was left out
        self.write("clean.py", "b = 0\n")  # as at the focus: the move reads as a pure rename
        os.rename(os.path.join(self.repo, "clean.py"), os.path.join(self.repo, "renamed.py"))
        self.finish()
        self.assertEqual(sorted(self.git("show", "--no-renames", "--name-only", "--format=").splitlines()), ["clean.py", "renamed.py"])
        self.assertEqual(self.git("status", "--porcelain").count("clean.py"), 0)

    def test_auto_with_commits_the_named_file_once_after_its_background_check(self):
        base = self.git("rev-parse", "HEAD").strip()
        self.fm("task", "auto", "T-0001", "--step", "1", "--audit", "self", "--run", "true", "--background",
                "--commit", "Do it", "--with", "mine.py")
        self.assertEqual(self.git("rev-parse", "HEAD^").strip(), base)
        self.assertEqual(sorted(self.committed()), ["clean.py", "mine.py"])

    def test_with_commits_it(self):
        self.finish("--with", "mine.py")
        self.assertEqual(sorted(self.committed()), ["clean.py", "mine.py"])

    def test_old_brief_without_a_snapshot_commits_both(self):
        from sampo import core as c
        p = c.find_project(self.repo, create=False)
        os.remove(os.path.join(p.dir, "audits", "T-0001.dirty.json"))
        self.finish()
        self.assertEqual(sorted(self.committed()), ["clean.py", "mine.py"])

    def test_a_file_an_earlier_task_edited_is_not_the_users(self):
        # task A leaves CHANGELOG uncommitted; B edits it and commits it
        path = os.path.join(self.repo, "CHANGELOG.md")
        self.write("CHANGELOG.md", "a\n")  # T-0001 edits it through the tool the hooks watch
        self.hook("PostToolUse", {"tool_name": "Write", "tool_input": {"file_path": path}, "tool_response": {}})
        self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true")
        self.fm("task", "new", "B", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        self.write("CHANGELOG.md", "a\nb\n")
        self.fm("task", "finish", "T-0002", "--audit", "self", "--run", "true", "--commit", "B")
        self.assertIn("CHANGELOG.md", self.committed())

    def test_odd_paths_and_with_spellings(self):
        for n in ("a, b.txt", "x #y.txt"):
            self.write(n, "0\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "odd")
        self.fm("task", "finish", "T-0001", "--audit", "self", "--run", "true")
        for n in ("a, b.txt", "x #y.txt"):
            self.write(n, "1\n", old=True)
        self.fm("task", "new", "O", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        for n in ("a, b.txt", "x #y.txt"):
            self.write(n, "2\n")
        self.fm("task", "finish", "T-0002", "--audit", "self", "--run", "true", "--commit", "O",
                "--with", "./a, b.txt", "--with", os.path.join(self.repo, "x #y.txt"))
        self.assertEqual(sorted(self.committed()), ["a, b.txt", "x #y.txt"])



class EditedUnderAnotherTask(ForemanTestCase):
    """T-1235: a file edited before this task was focused (under another task) and not touched since: finish committed
    nothing and didn't say so. It names it now, and --with commits it."""
    write, git, finish, committed = DirtyAtFocus.write, DirtyAtFocus.git, DirtyAtFocus.finish, DirtyAtFocus.committed

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.write("other.py", "c = 0\n")
        self.write("clean.py", "b = 0\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "files")
        self.write("other.py", "c = 1\n", old=True)  # edited under another task, never while T-0001 is focused
        self.fm("task", "new", "T", "--type", "FEATURE", "--tier", "S", "--ac", "ok :: true", "--step", "s", "--focus")
        self.write("clean.py", "b = 1\n")

    def test_an_untouched_uncommitted_file_is_named_as_left_out(self):
        r = self.finish()
        self.assertEqual(self.committed(), ["clean.py"])
        self.assertIn("other.py", r.stdout)
        self.assertIn("--with", r.stdout)

    def test_with_commits_an_untouched_uncommitted_file(self):
        self.finish("--with", "other.py")
        self.assertEqual(sorted(self.committed()), ["clean.py", "other.py"])


if __name__ == "__main__":
    import unittest
    unittest.main()
