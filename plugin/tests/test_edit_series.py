"""T-14745: exercise reviewed series through the CLI with real, local Git bundles."""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from helpers import ForemanTestCase
from sampo import core as c


class EditSeries(ForemanTestCase):
    repo_seed = ("base", (("one.txt", "old one\n"), ("two.txt", "old two\n")))

    def git(self, *args, source=False):
        root = self.source if source else self.repo
        return subprocess.check_output(["git", "-C", root, *args], encoding="utf-8").removesuffix("\n")

    def setUp(self):
        super().setUp()
        self.fm("init")
        self.tid = self.fm_json("task", "new", "Update both notes", "--type", "CLEAN", "--tier", "S",
                                "--scope", "one.txt", "--scope", "two.txt", "--ac", "notes :: grep new one.txt",
                                "--step", "update notes", "--focus")["id"]
        self.manifest = Path(self.tmp, "series.json")
        self.args = ("edit", "--series", str(self.manifest))
        self.base = self.git("rev-parse", "HEAD")
        self.branch = self.git("branch", "--show-current")
        self.unchanged()
        self.source = shutil.copytree(self.repo, Path(self.tmp, "source"))
        self.groups = []
        for name in ("one", "two"):
            parent = self.git("rev-parse", "HEAD", source=True)
            (self.source / f"{name}.txt").write_text(f"new {name} café\n", encoding="utf-8")
            self.git("commit", "-qam", f"Change {name}", "-m", f"Reviewed note · {name}",
                     "--author", "Series Author <series@example.invalid>", "--date", "2025-10-01T12:30:00+05:30", source=True)
            self.groups.append(dict(bundle=f"{name}.bundle", base=parent, tip=self.git("rev-parse", "HEAD", source=True),
                                    tree=self.git("rev-parse", "HEAD^{tree}", source=True)))
            self.git("bundle", "create", Path(self.tmp, f"{name}.bundle"), "HEAD", "^" + parent, source=True)

    def write(self, groups):
        data = json.dumps(dict(base=self.base, branch=self.branch, groups=groups), indent=2).encode() + b"\n"
        self.manifest.write_bytes(data)
        return hashlib.sha256(data).hexdigest()

    def unchanged(self):
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def added_series(self):
        self.git("checkout", "-q", "-b", "added", self.base, source=True)
        self.newfile = Path(self.repo, "new.txt")
        self.text = "a new note\n"
        (self.source / "new.txt").write_text(self.text)
        (self.source / "one.txt").write_text("change one\n")
        self.git("add", "one.txt", "new.txt", source=True)
        self.git("commit", "-qm", "Add a reviewed note", source=True)
        self.git("bundle", "create", Path(self.tmp, "add.bundle"), "HEAD", "^" + self.base, source=True)
        group = dict(bundle="add.bundle", base=self.base, tip=self.git("rev-parse", "HEAD", source=True),
                     tree=self.git("rev-parse", "HEAD^{tree}", source=True))
        self.expected = group["tree"]
        return (*self.args, "--apply-series", self.write([group]))

    def test_empty_scope_allows_preview_but_cannot_publish_a_commit(self):
        c.change_brief(c.find_project(self.repo), self.tid, lambda b: b.meta.pop("scope", None))  # task set refuses it on a running task
        digest = self.write(self.groups)
        apply = (*self.args, "--apply-series", digest)
        self.assertEqual(self.fm_json(*self.args)["completed"], 0)
        refused = self.fm(*apply, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("non-empty task scope", refused.stderr + refused.stdout)
        self.unchanged()
        self.fm("task", "set", self.tid, "scope=one.txt,two.txt")
        self.assertEqual(self.fm_json(*apply)["completed"], 2)
        tip = self.git("rev-parse", "HEAD")
        c.change_brief(c.find_project(self.repo), self.tid, lambda b: b.meta.pop("scope", None))
        self.assertEqual(self.fm_json(*apply)["completed"], 2)
        self.assertEqual(self.git("rev-parse", "HEAD"), tip)

    def test_added_file_needs_scope_and_commits_alongside_a_tracked_change(self):
        apply = self.added_series()
        self.assertEqual(self.fm_json(*self.args)["total"], 1)
        refused = self.fm(*apply, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("scope", refused.stderr + refused.stdout)
        self.unchanged()
        self.fm("task", "set", self.tid, "scope+=new.txt")
        self.fm(*apply)
        self.assertEqual(self.newfile.read_text(), self.text)
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), self.expected)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.fm(*apply)
        self.assertEqual(self.git("rev-parse", "HEAD^"), self.base)

    def test_matching_untracked_or_ignored_file_is_never_taken_as_a_series_edit(self):
        apply = self.added_series()
        self.fm("task", "set", self.tid, "scope+=new.txt")
        self.assertEqual(self.fm_json(*self.args)["total"], 1)
        self.newfile.write_text(self.text)
        self.assertNotEqual(self.fm(*apply, check=False).returncode, 0)
        self.assertEqual(self.newfile.read_text(), self.text)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.newfile.unlink()
        with Path(self.repo, ".git/info/exclude").open("a") as f:
            f.write("\nnew.txt\n")
        self.assertNotEqual(self.fm(*apply, check=False).returncode, 0)
        self.assertFalse(self.newfile.exists())
        self.unchanged()

    def test_hook_refusal_after_intent_keeps_the_commit_resumable(self):
        apply = self.added_series()
        self.fm("task", "set", self.tid, "scope+=new.txt")
        hook = Path(self.tmp, "myhooks/pre-commit")
        hook.parent.mkdir()
        self.git("config", "core.hooksPath", str(hook.parent))
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o700)
        self.assertNotEqual(self.fm(*apply, check=False).returncode, 0)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertIn(" A new.txt", self.git("status", "--porcelain").splitlines())
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")
        hook.write_text("#!/bin/sh\nexit 0\n")
        self.fm(*apply)
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), self.expected)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_interrupted_addition_can_resume_after_the_index_lock_is_released(self):
        apply = self.added_series()
        self.fm("task", "set", self.tid, "scope+=new.txt")
        lock = Path(self.repo, ".git/index.lock")
        lock.write_text("busy")
        refused = self.fm(*apply, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("index.lock", refused.stderr + refused.stdout)
        self.assertEqual(lock.read_text(), "busy")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertEqual(self.newfile.read_text(), self.text)
        lock.unlink()
        self.newfile.write_text("different work\n")
        self.assertNotEqual(self.fm(*apply, check=False).returncode, 0)
        self.assertEqual(self.newfile.read_text(), "different work\n")
        self.newfile.write_text(self.text)
        self.fm(*apply)
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), self.expected)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_preview_cannot_publish_and_approval_is_for_the_exact_manifest_bytes(self):
        digest = self.write(self.groups)
        refs = self.git("show-ref")
        preview = self.fm_json(*self.args)
        self.assertEqual([preview[k] for k in ("digest", "base", "branch", "completed", "total")],
                         [digest, self.base, self.branch, 0, 2])
        self.unchanged()
        self.assertEqual(self.git("show-ref"), refs)
        self.manifest.write_bytes(self.manifest.read_bytes() + b"\n")
        self.assertNotEqual(self.fm(*self.args, "--apply-series", digest, check=False).returncode, 0)
        self.unchanged()

    def test_swapping_the_second_bundle_after_preview_refuses_before_any_commit(self):
        self.write(self.groups)
        digest = self.fm_json(*self.args)["digest"]
        second = Path(self.tmp, "two.bundle")
        reviewed = second.read_bytes()
        shutil.copyfile(Path(self.tmp, "one.bundle"), second)
        self.assertEqual(hashlib.sha256(self.manifest.read_bytes()).hexdigest(), digest)
        refused = self.fm(*self.args, "--apply-series", digest, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("group 2: tip not advertised", refused.stderr + refused.stdout)
        self.unchanged()
        second.write_bytes(reviewed)
        self.fm(*self.args, "--apply-series", digest)
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), self.groups[-1]["tree"])

    def test_wrong_second_group_tree_prevents_even_the_first_commit(self):
        self.write(self.groups)
        self.assertEqual(self.fm_json(*self.args)["total"], 2)
        first, second = self.groups
        digest = self.write([first, dict(second, tree=first["tree"])])
        refused = self.fm(*self.args, "--apply-series", digest, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("tree", (refused.stderr + refused.stdout).lower())
        self.unchanged()

    def test_scope_stop_between_commits_in_one_bundle_resumes_without_replaying_the_first(self):
        first, second = self.groups
        self.git("bundle", "create", Path(self.tmp, "both.bundle"), "HEAD", "^" + self.base, source=True)
        digest = self.write([dict(second, bundle="both.bundle", base=self.base)])
        apply = (*self.args, "--apply-series", digest)
        self.fm("task", "set", self.tid, "scope=one.txt")
        refused = self.fm(*apply, check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), first["tree"])
        self.assertEqual(self.git("rev-parse", "HEAD^"), self.base)
        self.assertEqual(self.git("status", "--porcelain"), "")
        landed = self.git("rev-parse", "HEAD")
        self.assertIn("series stopped at commit 2", refused.stderr + refused.stdout)
        self.assertIn(f"1/2 commits landed, HEAD {landed}", refused.stderr + refused.stdout)
        self.fm("task", "set", self.tid, "scope+=two.txt")
        self.assertEqual(self.fm_json(*self.args)["completed"], 1)
        self.fm(*apply)
        self.assertEqual(self.git("rev-parse", "HEAD^"), landed)
        self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), second["tree"])
        self.assertEqual(self.git("status", "--porcelain"), "")
        log = ("log", "--reverse", "--format=%an <%ae> %aI%n%B", self.base + "..HEAD")
        self.assertEqual(self.git(*log), self.git(*log, source=True))
        self.assertEqual(self.fm_json(*self.args)["completed"], 2)
