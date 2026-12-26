"""T-3763: a task whose fix lives in a sibling repo the project vendors (yeerr's T-0018 edits ../music-fndr/app.py) can
use fm edit there when its scope names that file by its path outside the project. A file of that repo the scope does
not name is still refused, and so is a file the scope never named at all."""
# map-links: plugin/lib/sampo/edit.py
import json
import os

from helpers import ForemanTestCase


class ScopeRoots(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.sib = os.path.join(self.tmp, "music-fndr")
        os.makedirs(self.sib)
        for name in ("app.py", "other.py"):
            with open(os.path.join(self.sib, name), "w") as f:
                f.write("x = 1\n")

    def task(self, scope):
        tid = self.fm_json("task", "new", "Self-heal yt-dlp", "--type", "FIX", "--tier", "S", "--ac", "works :: true",
                           "--step", "s", "--scope", scope)["id"]
        self.fm("focus", tid)
        return tid

    def text(self, name):
        with open(os.path.join(self.sib, name), encoding="utf-8") as f:
            return f.read()

    def test_an_extra_root_file_the_scope_names_is_edited_and_its_sibling_is_refused(self):
        self.task("../music-fndr/app.py")
        self.fm("edit", input=json.dumps([{"file": "../music-fndr/app.py", "old": "x = 1", "new": "x = 2"}]))
        self.assertEqual(self.text("app.py"), "x = 2\n", "the named file of the sibling repo is written")
        p = self.fm("edit", input=json.dumps([{"file": "../music-fndr/other.py", "old": "x = 1", "new": "x = 2"}]),
                    check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("scope", p.stdout + p.stderr)
        self.assertEqual(self.text("other.py"), "x = 1\n", "a sibling file the scope does not name stays untouched")

    def test_extra_root_sub_apply_writes_the_sibling_file_the_scope_names_and_no_other(self):
        self.task("../music-fndr/app.py")
        self.fm("sub", "x = 1", "x = 2", "--glob", "../music-fndr/*.py", "--apply")
        self.assertEqual(self.text("app.py"), "x = 2\n", "the sibling file the scope names is written by fm sub")
        self.assertEqual(self.text("other.py"), "x = 1\n", "a sibling file the scope does not name is never matched")

    def test_extra_root_scope_glob_above_the_project_names_no_sibling_file_by_wildcard(self):
        for scope in ("..", "../*/app.py", "../**"):
            self.task(scope)
            p = self.fm("edit", input=json.dumps([{"file": "../music-fndr/app.py", "old": "x = 1", "new": "x = 2"}]),
                        check=False)
            self.assertNotEqual(p.returncode, 0, f"scope {scope!r} must not admit a sibling repo")
            self.assertEqual(self.text("app.py"), "x = 1\n")

    def test_extra_root_scope_naming_a_sibling_git_folder_writes_nothing_there(self):
        hooks = os.path.join(self.sib, ".git", "hooks")
        os.makedirs(hooks)
        with open(os.path.join(hooks, "post-commit"), "w") as f:
            f.write("x = 1\n")
        self.task("../music-fndr/.git/hooks/post-commit")
        p = self.fm("edit", input=json.dumps([{"file": "../music-fndr/.git/hooks/post-commit", "old": "x = 1",
                                               "new": "x = 2"}]), check=False)
        self.assertNotEqual(p.returncode, 0, "a sibling repo's .git folder is never written by fm edit")
        with open(os.path.join(hooks, "post-commit"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "x = 1\n")

    def test_extra_root_scope_naming_a_sibling_hook_or_ci_file_writes_nothing_there(self):
        hook = os.path.join(self.sib, ".githooks", "pre-commit")
        os.makedirs(os.path.dirname(hook))
        with open(hook, "w") as f:
            f.write("x = 1\n")
        self.task("../music-fndr/.githooks/pre-commit")
        p = self.fm("edit", input=json.dumps([{"file": "../music-fndr/.githooks/pre-commit", "old": "x = 1",
                                               "new": "x = 2"}]), check=False)
        self.assertNotEqual(p.returncode, 0, "a sibling repo's hook folder is never written by fm edit")
        self.assertEqual(self.text(".githooks/pre-commit"), "x = 1\n")

    def test_extra_root_scope_naming_a_link_into_a_sibling_git_folder_writes_nothing_there(self):
        hooks = os.path.join(self.sib, ".git", "hooks")
        os.makedirs(hooks)
        with open(os.path.join(hooks, "post-commit"), "w") as f:
            f.write("x = 1\n")
        os.symlink(os.path.join(hooks, "post-commit"), os.path.join(self.sib, "link.py"))
        self.task("../music-fndr/link.py")
        p = self.fm("edit", input=json.dumps([{"file": "../music-fndr/link.py", "old": "x = 1", "new": "x = 2"}]),
                    check=False)
        self.assertNotEqual(p.returncode, 0, "a link the scope names is resolved: its target in .git is refused")
        with open(os.path.join(hooks, "post-commit"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "x = 1\n")

    def test_an_extra_root_file_is_refused_when_no_scope_names_it(self):
        self.task("plugin/lib/sampo/hooks.py")
        p = self.fm("edit", input=json.dumps([{"file": "../music-fndr/app.py", "old": "x = 1", "new": "x = 2"}]),
                    check=False)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.text("app.py"), "x = 1\n")
