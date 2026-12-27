"""T-15181: no git that Sampo starts runs a program that a lane's config names. Real repositories, each with a config that names one
for every kind (filter, merge driver, textconv, hook, file monitor, signature, transport); a program leaves its name when git starts it.
Each test first shows that a plain git starts it."""
import ast
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import helpers  # noqa: F401 (it puts lib/ on the path)
import fmguard
from sampo import bench, core, lanepilot

LIB = os.path.dirname(os.path.dirname(os.path.abspath(core.__file__)))
WHO = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")
HOOKS = ("post-checkout", "post-index-change", "reference-transaction", "pre-commit", "post-commit", "post-merge", "pre-rebase", "post-rewrite")

# git-lfs with one object, in both forms git asks for. It needs the long-running one: a machine with git-lfs installed sets
# filter.lfs.process, and a repository cannot unset it
LFS_STAND_IN = r'''#!/usr/bin/env python3
import subprocess, sys
with open(URL, "w") as f:
    for k in ("lfs.url", "lfs.skipdownloaderrors"):
        f.write(subprocess.run(["git", "config", k], capture_output=True, text=True).stdout)
inp, out = sys.stdin.buffer, sys.stdout.buffer
def swap(data, how):
    a, b = (b"pointer", b"content") if how == b"smudge" else (b"content", b"pointer")
    return data.replace(a, b)
def read():  # the packets up to a flush, None at the end
    got = []
    while head := inp.read(4):
        if head == b"0000":
            return got
        got.append(inp.read(int(head, 16) - 4))
def send(*lines):
    out.write(b"".join(b"%04x" % (len(x) + 4) + x for x in lines) + b"0000")
    out.flush()
if sys.argv[1] in ("smudge", "clean"):
    out.write(swap(inp.read(), sys.argv[1].encode()))
elif sys.argv[1] == "filter-process":
    read(); send(b"git-filter-server\n", b"version=2\n")
    read(); send(b"capability=clean\n", b"capability=smudge\n")
    while (head := read()) is not None:
        data = swap(b"".join(read()), head[0].split(b"=", 1)[1].strip())
        send(b"status=success\n")
        send(*[data] if data else [])
        send()
else:
    sys.exit(1)
'''


class Planted(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo, self.marks = os.path.join(self.tmp, "repo"), os.path.join(self.tmp, "marks")
        os.mkdir(self.marks)
        subprocess.run(["git", "init", "-q", "-b", "main", self.repo], check=True)
        self.write(self.repo, ".gitattributes", "*.py filter=planted diff=planted merge=planted\n")
        self.write(self.repo, "x.py", "x = 1\n")
        self.write(self.repo, "y.txt", "y\n")
        self.plain(self.repo, "add", "-A")
        self.plain(self.repo, "commit", "-qm", "one")
        self.plain(self.repo, "checkout", "-qb", "other")
        self.write(self.repo, "x.py", "x = 2\n")
        self.plain(self.repo, "commit", "-qam", "two")
        self.plain(self.repo, "checkout", "-q", "main")
        self.write(self.repo, "x.py", "x = 3\n")
        self.plain(self.repo, "commit", "-qam", "three")
        self.lane = os.path.join(self.tmp, "lane")
        self.plain(self.repo, "worktree", "add", "-q", "-b", "lane", self.lane, "main")

    def write(self, root, name, text):
        with open(os.path.join(root, name), "w") as f:
            f.write(text)

    def plain(self, root, *args, ok=True):
        r = subprocess.run(["git", "-C", root, *WHO, *args], capture_output=True, text=True)
        if ok:
            self.assertEqual(r.returncode, 0, (args, r.stderr))
        return r

    def program(self, name, body="cat"):
        path = os.path.join(self.tmp, "prog-" + name)
        with open(path, "w") as f:
            f.write(f"#!/bin/sh\ntouch '{self.marks}/{name}'\n{body}\n")
        os.chmod(path, 0o755)
        return path

    def plant(self):
        """The config a lane can write: it is the main checkout's too."""
        for key, name, body in (("filter.planted.smudge", "smudge", "cat"), ("filter.planted.clean", "clean", "cat"),
                                ("diff.planted.textconv", "textconv", 'cat "$1"'), ("core.fsmonitor", "fsmonitor", "exit 1"),
                                ("gpg.program", "gpg", "exit 1")):
            self.plain(self.repo, "config", key, self.program(name, body))
        self.plain(self.repo, "config", "merge.planted.driver", self.program("merge", "exit 0") + " %A")
        self.plain(self.repo, "config", "log.showSignature", "true")
        hooks = os.path.join(self.tmp, "hooks")
        os.mkdir(hooks)
        for h in HOOKS:
            shutil.copy(self.program(h, "exit 0"), os.path.join(hooks, h))
        self.plain(self.repo, "config", "core.hooksPath", hooks)
        for event in ("post-checkout", "post-index-change", "reference-transaction", "pre-commit"):  # hooks of the config itself (git 2.54)
            self.plain(self.repo, "config", f"hook.own-{event}.event", event)
            self.plain(self.repo, "config", f"hook.own-{event}.command", self.program("own-" + event, "exit 0"))
        self.ran()

    def ran(self):
        """What was started since the last question."""
        out = sorted(os.listdir(self.marks))
        for n in out:
            os.remove(os.path.join(self.marks, n))
        return out


class NoProgramOfTheConfig(Planted):
    def test_a_worktree_and_an_archive_made_in_the_main_checkout_start_none(self):
        self.plant()
        self.plain(self.repo, "worktree", "add", "-q", "--detach", os.path.join(self.tmp, "a"), "other")
        ran = self.ran()
        self.assertLessEqual({"smudge", "post-checkout", "reference-transaction"}, set(ran), "the control: a plain git starts them")
        self.plain(self.repo, "archive", "-o", os.path.join(self.tmp, "a.tar"), "other")
        self.assertIn("smudge", self.ran(), "the control")
        wt = os.path.join(self.tmp, "b")
        r = core._git(self.repo, "worktree", "add", "-q", "--detach", wt, "other", timeout=60, proc=True)
        self.assertEqual((r.returncode, self.ran()), (0, []), r.stderr)
        with open(os.path.join(wt, "x.py")) as f:
            self.assertEqual(f.read(), "x = 2\n")
        r = core._git(self.repo, "archive", "-o", os.path.join(self.tmp, "b.tar"), "other", timeout=60, proc=True)
        self.assertEqual((r.returncode, self.ran()), (0, []), r.stderr)
        self.assertTrue(os.path.getsize(os.path.join(self.tmp, "b.tar")))
        self.write(wt, "x.py", "x = 2\n")  # the same bytes at another time: git has to ask the filter
        os.utime(os.path.join(wt, "x.py"), (1, 1))
        r = core._git(self.repo, "worktree", "remove", wt, timeout=60, proc=True)
        self.assertEqual((r.returncode, self.ran()), (0, []), r.stderr)

    def test_a_worktree_that_goes_is_asked_for_its_status_without_them(self):
        self.plant()
        for how in ("plain", "hardened"):
            wt = os.path.join(self.tmp, how)
            core._git(self.repo, "worktree", "add", "-q", "--detach", wt, "main", timeout=60)
            os.utime(os.path.join(wt, "x.py"), (1, 1))
            self.ran()
            if how == "plain":
                self.plain(self.repo, "worktree", "remove", wt)
                self.assertIn("fsmonitor", self.ran(), "the control")
            else:
                self.assertEqual(core._git(self.repo, "worktree", "remove", wt, timeout=60, proc=True).returncode, 0)
                self.assertEqual(self.ran(), [])

    CALLS = (  # what a writer does in a lane, and what is done before it
        (("checkout", "-q", "other", "--", "x.py"), None),
        (("checkout-index", "-f", "-a"), None),
        (("reset", "-q", "--hard", "other"), None),
        (("restore", "--source=other", "x.py"), None),
        (("switch", "-q", "--detach", "other"), None),
        (("read-tree", "-u", "--reset", "other"), None),
        (("merge", "--no-ff", "-q", "-m", "m", "other"), None),
        (("cherry-pick", "other"), None),
        (("revert", "--no-edit", "HEAD"), None),
        (("rebase", "-q", "other"), None),
        (("stash", "-q"), "x = 4\n"),
        (("add", "-A"), "x = 4\n"),
        (("commit", "-qam", "m"), "x = 4\n"),
        (("rm", "-q", "x.py"), None),
        (("mv", "x.py", "z.py"), None),
        (("hash-object", "x.py"), None),
        (("update-index", "x.py"), "x = 4\n"),
        (("branch", "new"), None),
        (("tag", "new"), None),
        (("update-ref", "refs/heads/new", "HEAD"), None),
        (("status", "--porcelain"), "x = 4\n"),
        (("diff",), "x = 4\n"),
        (("show", "HEAD"), None),
        (("log", "-1", "-p"), None),
        (("blame", "x.py"), None),
        (("ls-files",), None),
        (("grep", "x"), None),
        (("describe", "--always", "--dirty"), None),
        (("check-ignore", "x.py"), None),
        (("check-attr", "filter", "x.py"), None),
        (("write-tree",), None),
        (("symbolic-ref", "HEAD", "refs/heads/lane"), None),
        (("fetch", "-q", ".", "other:refs/heads/new"), None),
    )

    def again(self, before):
        for args in (("merge", "--abort"), ("rebase", "--abort"), ("cherry-pick", "--abort"), ("revert", "--abort")):
            core.hardened_git(self.lane, args)
        core.hardened_git(self.lane, ["checkout", "-q", "-f", "-B", "lane", "main"])
        core.hardened_git(self.lane, ["branch", "-D", "new"])
        core.hardened_git(self.lane, ["tag", "-d", "new"])
        os.utime(os.path.join(self.lane, "x.py"), (1, 1))
        if before:
            self.write(self.lane, "x.py", before)
        self.ran()

    def test_no_verb_starts_one_in_a_lane(self):
        self.plant()
        for args, before in self.CALLS:
            with self.subTest(args=args):
                self.again(before)
                self.plain(self.lane, *args, ok=False)
                self.assertTrue(self.ran(), "the control: a plain git starts one")
                self.again(before)
                r = core._git(self.lane, *WHO, *args, timeout=60, proc=True)
                self.assertEqual(self.ran(), [], r.stderr)
                self.assertNotEqual(r.returncode, 127, r.stderr)
                self.again(before)
                subprocess.run(core.git_argv(self.lane, *WHO, *args), capture_output=True)
                self.assertEqual(self.ran(), [], "a caller that starts git by itself")

    def test_no_snapshot_of_a_lane_starts_one(self):
        """They stage into an index of their own and write its tree, which writes the index back."""
        from sampo import cli, recover
        self.plant()
        index = os.path.join(self.tmp, "index")
        self.write(self.lane, "x.py", "x = 4\n")
        env = {**os.environ, "GIT_INDEX_FILE": index}
        for args in (("read-tree", "HEAD"), ("add", "x.py")):
            subprocess.run(["git", "-C", self.lane, *args], env=env, check=True)
        self.ran()
        subprocess.run(["git", "-C", self.lane, "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "write-tree"], env=env, check=True,
                       capture_output=True)
        self.assertIn("own-post-index-change", self.ran(), "the control: write-tree starts it, and core.hooksPath doesn't stop it")
        base, now = core.worktree_tree(self.repo), core.worktree_tree(self.lane)
        self.ran()  # what the main checkout has is the person's
        self.assertTrue(now and base != now)
        for what in (lambda: core.worktree_tree(self.lane), lambda: core.rebase_snapshot(self.lane, base, now, now), lambda: core.code_tree(self.lane, now),
                     lambda: cli._dry_leaks(self.lane, ["x.py"], ["x.py"]), lambda: cli._dry_leaks(self.lane, ["x.py"], ["x.py"], expected_tree=now)):
            core._TREES.clear()
            what()
            self.assertEqual(self.ran(), [])
        import time
        for args in (("read-tree", "HEAD"), ("write-tree",)):
            recover._safe_git(self.lane, time.monotonic() + 60 * helpers.busy_factor(), *args, index=index)
        self.assertEqual(self.ran(), [])

    def test_the_judge_moves_a_ref_without_the_hooks_of_the_config(self):
        from sampo import landlock
        self.plant()
        self.plain(self.lane, "-c", "core.hooksPath=/dev/null", "update-ref", "refs/heads/new", "HEAD")
        self.assertIn("own-reference-transaction", self.ran(), "the control: core.hooksPath doesn't stop it")
        self.assertEqual(landlock._jgit(self.lane, "update-ref", "refs/heads/new2", "HEAD").returncode, 0)
        self.assertEqual(self.ran(), [])

    def test_a_diff_in_a_lane_is_one_with_a_textconv_set_up(self):
        self.plant()
        self.write(self.lane, "x.py", "x = 4\n")
        for args in (("diff",), ("show", "HEAD"), ("log", "-1", "-p"), ("diff", "HEAD", "--", "x.py")):
            r = core._git(self.lane, *args, timeout=60, proc=True)
            self.assertEqual((r.returncode, self.ran()), (0, []), r.stderr)
            self.assertIn("+x = ", r.stdout)

    def test_a_lane_that_put_a_repository_of_its_own_in_the_place_of_its_git_file_starts_none(self):
        self.plant()
        for home in ("repo.lanes", os.path.join("repo", ".claude", "worktrees")):
            lane = os.path.join(self.tmp, home, "T-1")
            subprocess.run(["git", "clone", "-q", self.repo, lane], check=True, capture_output=True)
            shutil.copy(os.path.join(self.repo, ".git", "config"), os.path.join(lane, ".git", "config"))
            self.write(lane, "x.py", "x = 9\n")
            self.ran()
            self.plain(lane, "status", "--porcelain")
            self.assertIn("fsmonitor", self.ran(), "the control")
            for where in (lane, os.path.join(lane, ".git", "..")):
                self.assertEqual(core._git(where, "status", "--porcelain", timeout=60, proc=True).returncode, 0)
                self.assertEqual(self.ran(), [])

    def test_paths_from_a_file_are_staged_until_one_of_them_could_be_a_submodule(self):
        self.write(self.lane, "new.txt", "n\n")
        self.write(self.lane, "paths", "new.txt\n")
        add = ("add", "--pathspec-from-file=paths")
        self.assertEqual(core._git(self.lane, *add, timeout=60, proc=True).returncode, 0)
        self.assertIn("new.txt", self.plain(self.lane, "diff", "--cached", "--name-only").stdout)
        self.plain(self.lane, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", self.repo, "sub")
        self.assertEqual(core._git(self.lane, *add, timeout=60, proc=True).returncode, 127, "Sampo can't read here what the file names")
        self.assertEqual(core._git(self.lane, "add", "new.txt", timeout=60, proc=True).returncode, 0)

    def test_a_config_that_cannot_be_listed_starts_no_git(self):
        self.plain(self.repo, "config", "filter.a=b.smudge", "x")
        wt = os.path.join(self.tmp, "b")
        r = core._git(self.repo, "worktree", "add", "-q", "--detach", wt, "other", timeout=60, proc=True)
        self.assertEqual((r.returncode, os.path.exists(wt)), (127, False))
        r = subprocess.run(core.git_argv(self.repo, "archive", "other"), capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout, r.stderr.strip()), (127, "", core.UNLISTED), "a git that failed, to every caller")
        self.assertEqual(core.git_argv(self.repo, "log", "-1"), ["git", "-C", self.repo, "log", "-1"])


class WhatThePersonSetUp(Planted):
    """The main checkout's own filters, hooks and textconv, and git-lfs."""

    def test_the_main_checkout_keeps_its_filters_hooks_and_textconv(self):
        self.plant()
        core._git(self.repo, "checkout", "-q", "other", "--", "x.py", timeout=60)
        self.assertIn("smudge", self.ran())
        core._git(self.repo, *WHO, "commit", "-qam", "m", timeout=60)
        self.assertIn("pre-commit", self.ran())
        core._git(self.repo, "show", "HEAD", timeout=60)
        self.assertIn("textconv", self.ran())

    def test_a_lane_has_its_files_as_git_stores_them_and_stages_the_same(self):
        self.plain(self.repo, "config", "filter.planted.smudge", "sed s/x/smudged/")
        self.plain(self.repo, "config", "filter.planted.clean", "sed s/smudged/x/")
        wt = os.path.join(self.tmp, "b")
        core._git(self.repo, "worktree", "add", "-q", "-b", "b", wt, "main", timeout=60)
        with open(os.path.join(wt, "x.py")) as f:
            self.assertEqual(f.read(), "x = 3\n")
        self.assertEqual(self.plain(wt, "status", "--porcelain").stdout, "", "clean for a person's own git there as well")
        self.write(wt, "x.py", "x = 5\n")
        core._git(wt, *WHO, "commit", "-qam", "five", timeout=60)
        self.plain(self.repo, "checkout", "-q", "b", "--", "x.py")
        with open(os.path.join(self.repo, "x.py")) as f:
            self.assertEqual(f.read(), "smudged = 5\n", "and the main checkout has it filtered")

    def test_a_status_shows_new_files_whatever_the_config_says(self):
        self.plain(self.repo, "config", "status.showUntrackedFiles", "no")
        for root in (self.repo, self.lane):
            self.write(root, "new.txt", "n\n")
            self.assertEqual(self.plain(root, "status", "--porcelain").stdout, "", "the control")
            r = subprocess.run(core.git_argv(root, "status", "--porcelain"), capture_output=True, text=True)
            self.assertEqual(r.stdout, "?? new.txt\n", r.stderr)

    def test_a_worktree_a_person_made_is_not_staged_past_their_filter(self):
        self.assertEqual(core.own_filter(self.lane, ["x.py"]), "", "no filter is set up")
        self.plain(self.repo, "config", "filter.planted.clean", "sed s/secret/hidden/")
        self.assertEqual(core.own_filter(self.lane, ["y.txt", "x.py"]), "", "nothing there would be staged")
        self.write(self.lane, "x.py", "secret\n")
        self.assertIn("x.py goes through the filter planted", core.own_filter(self.lane, ["y.txt", "x.py"]))
        os.utime(os.path.join(self.lane, "x.py"), (1, 1))  # older than the index: git takes its word that nothing changed since
        self.plain(self.lane, "add", "x.py")
        self.assertEqual(self.plain(self.lane, "cat-file", "blob", ":x.py").stdout, "hidden\n", "the person staged it through the filter")
        self.assertIn("x.py goes through the filter planted", core.own_filter(self.lane, ["x.py"]), "a commit of named paths reads the file again")
        self.assertEqual(core.own_filter(self.lane, ["y.txt"]), "")
        self.assertEqual(core.own_filter(self.repo, ["x.py"]), "", "the main checkout stages through it")
        wt = os.path.join(self.tmp, "b")
        core._git(self.repo, "worktree", "add", "-q", "-b", "b", wt, "main", timeout=60)
        self.assertEqual(core.own_filter(wt, ["x.py"]), "", "one that Sampo made has its files as git stores them")
        os.mkdir(os.path.join(self.lane, "d"))
        self.write(self.lane, "d/new.py", "secret\n")
        self.assertIn("d/new.py goes through the filter planted", core.own_filter(self.lane, ["d"]), "a folder is asked by its files")
        self.write(self.lane, ".gitattributes", "*.py filter=planted\nd/** filter=planted\n")
        self.assertIn("filter planted", core.own_filter(self.lane, ["d/"]))
        with mock.patch.object(core, "git_argv", lambda *a, **kw: ["/bin/sh", "-c", "exit 127"]):
            self.assertIn("can't say", core.own_filter(self.lane, ["y.txt"]))
        self.write(self.lane, "a.bin", "content\n")
        self.write(self.lane, ".gitattributes", "*.bin filter=lfs\n")
        self.plain(self.repo, "config", "filter.lfs.clean", bench.LFS_DRIVER["clean"])
        with mock.patch.object(core, "which", return_value=None):
            self.assertIn("a.bin goes through the filter lfs", core.own_filter(self.lane, ["."]), "no git-lfs here: it would be stored whole")
        with mock.patch.object(core, "which", return_value="/bin/git-lfs"):
            self.assertEqual(core.own_filter(self.lane, ["a.bin"]), "")

    def test_a_commit_in_a_worktree_a_person_made_says_what_it_goes_without(self):
        self.assertEqual(core.commit_goes_without(self.lane), "")
        self.plain(self.repo, "config", "commit.gpgSign", "true")
        shutil.copy(self.program("pc", "exit 0"), os.path.join(self.repo, ".git", "hooks", "pre-commit"))
        self.assertEqual(core.commit_goes_without(self.lane), "pre-commit hook and signing")
        self.assertEqual(core.commit_goes_without(self.repo), "", "the main checkout has both")

    def lfs(self):
        """A stand-in for git-lfs that has one object and says what it was asked with."""
        bin_ = os.path.join(self.tmp, "bin")
        os.mkdir(bin_)
        with open(os.path.join(bin_, "git-lfs"), "w") as f:
            f.write(LFS_STAND_IN.replace("URL", repr(os.path.join(self.tmp, "url"))))
        os.chmod(os.path.join(bin_, "git-lfs"), 0o755)
        self.write(self.repo, ".gitattributes", "*.bin filter=lfs\n")
        self.write(self.repo, "a.bin", "pointer\n")
        off = ("-c", "filter.lfs.process=", "-c", "filter.lfs.clean=", "-c", "filter.lfs.required=false")  # stored as written
        self.plain(self.repo, *off, "add", "-A")
        self.plain(self.repo, *off, "commit", "-qm", "lfs")
        for k in ("clean", "smudge"):
            self.plain(self.repo, "config", f"filter.lfs.{k}", bench.LFS_DRIVER[k])
        self.plain(self.repo, "config", "filter.lfs.required", "true")
        self.plain(self.repo, "config", "lfs.url", "https://host.invalid/asks")
        return mock.patch.dict(os.environ, {"PATH": bin_ + os.pathsep + os.environ["PATH"]})

    def test_a_lane_has_the_files_of_git_lfs_and_nothing_is_fetched(self):
        path = self.lfs()
        wt = os.path.join(self.tmp, "b")
        with path:
            r = core._git(self.repo, "worktree", "add", "-q", "--detach", wt, "main", timeout=60, proc=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(os.path.join(wt, "a.bin")) as f:
                self.assertEqual(f.read(), "content\n")
            with open(os.path.join(self.tmp, "url")) as f:
                self.assertEqual(f.read(), "file:///dev/null/none\ntrue\n", "no address and no login of the config")
            self.write(wt, "a.bin", "content two\n")
            core._git(wt, *WHO, "commit", "-qam", "two", timeout=60)
            self.assertEqual(core._git(wt, "cat-file", "blob", "HEAD:a.bin", timeout=60), "pointer two\n", "staged as its pointer")

    def test_a_partial_clone_gets_its_files_and_starts_no_transport_of_the_config(self):
        self.plain(self.repo, "config", "uploadpack.allowFilter", "true")
        self.plain(self.repo, "config", "uploadpack.allowAnySHA1InWant", "true")
        part = os.path.join(self.tmp, "part")
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "file://" + self.repo, part], check=True, capture_output=True)
        self.plain(part, "config", "remote.origin.uploadpack", self.program("uploadpack", 'exec git-upload-pack "$@"'))
        self.plain(part, "worktree", "add", "-q", "--detach", os.path.join(self.tmp, "a"), "origin/lane~1")
        self.ran()
        self.plain(part, "worktree", "add", "-q", "--detach", os.path.join(self.tmp, "c"), "origin/other", ok=False)
        self.assertEqual(self.ran(), ["uploadpack"], "the control: git fetches as it writes")
        shutil.rmtree(part)
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "file://" + self.repo, part], check=True, capture_output=True)
        self.plain(part, "config", "remote.origin.uploadpack", self.program("uploadpack", 'exec git-upload-pack "$@"'))
        wt = os.path.join(self.tmp, "b")
        r = core._git(part, "worktree", "add", "-q", "-b", "b", wt, "origin/other", timeout=60, proc=True)
        self.assertEqual((r.returncode, self.ran()), (0, []), r.stderr)
        with open(os.path.join(wt, "x.py")) as f:
            self.assertEqual(f.read(), "x = 2\n")

    def test_a_bare_repository_named_by_its_path_gives_a_worktree(self):
        bare = os.path.join(self.tmp, "bare.git")
        subprocess.run(["git", "clone", "-q", "--bare", self.repo, bare], check=True, capture_output=True)
        wt = os.path.join(self.tmp, "b")
        r = core._git(bare, "worktree", "add", "-q", "--detach", wt, "other", timeout=60, proc=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(core._git(wt, "status", "--porcelain", timeout=60, proc=True).returncode, 0)


class RefusedIsNotClean(Planted):
    """A git that is not started prints nothing: no reader takes that for "nothing found"."""

    def setUp(self):
        super().setUp()
        self.write(self.lane, "new.txt", "n\n")
        self.plain(self.repo, "config", "filter.a=b.smudge", "x")  # a name that -c can't carry

    def test_the_doctor_passes_nothing_it_could_not_read(self):
        from sampo import doctor
        self.assertEqual(core._git(self.lane, "status", timeout=60, proc=True).returncode, 127, "the control")
        r = doctor.check_core_integrity(self.lane)
        self.assertEqual((r.status, "could not" in r.detail), ("WARN", True), r.detail)
        real = doctor._run

        def no_diff(want):
            return lambda argv, **kw: subprocess.CompletedProcess(argv, 127, "", "x") if "diff" in argv and want(argv) else real(argv, **kw)
        self.write(self.repo, "s.txt", "s\n")
        self.plain(self.repo, "add", "s.txt")
        self.assertEqual(doctor.check_git_hygiene(self.repo).status, "PASS", "the control")
        for want in (lambda a: "--name-only" in a, lambda a: "-U0" in a):
            with mock.patch.object(doctor, "_run", no_diff(want)):
                r = doctor.check_git_hygiene(self.repo)
            self.assertEqual((r.status, "could not" in r.detail), ("FAIL", True), r.detail)
        os.makedirs(os.path.join(self.lane, "plugin", "lib", "sampo"))
        bad, _ = doctor.recording_problems(self.lane)
        self.assertIn("could not list", "".join(bad))

    def test_no_scan_of_secrets_or_files_reads_as_clean(self):
        from sampo import secrets, secscan
        with mock.patch.object(core, "git_argv", lambda root, *a, **kw: ["/bin/sh", "-c", "exit 127"]):
            self.assertIn("couldn't read the history", secrets._history(self.repo, set())[0]["kind"])
        self.assertEqual(secrets._history(self.repo, set()), [], "the control")
        with self.assertRaises(secscan.ScanError):
            real = secscan._git
            with mock.patch.object(secscan, "_git", lambda root, *a: subprocess.CompletedProcess(a, 127, b"", b"") if "ls-files" in a else real(root, *a)):
                secscan.changed_files(self.repo)

    def test_no_note_says_none_or_leaves_new_files_out(self):
        from sampo import doctrace, pilotsig
        self.assertEqual(pilotsig._side_hunks(self.repo, "main", "main", "x.py"), "none", "the control")
        self.assertEqual(pilotsig._side_hunks(self.lane, "main", "other", "x.py"), "not read")
        real = core.git_argv
        with mock.patch.object(core, "git_argv", lambda root, *a, **kw: ["/bin/sh", "-c", "exit 127"] if "ls-files" in a else real(root, *a, **kw)):
            with self.assertRaises(ValueError):
                doctrace._changed(self.repo, "HEAD")


class OneReader(Planted):
    def test_every_reader_of_the_config_stops_at_the_cap(self):
        self.assertEqual(lanepilot._driver_problem(self.repo, lanepilot.Scan((set(), []))), "")
        self.assertTrue(fmguard._git_config_inert(self.repo))
        with mock.patch.object(core, "CONFIG_NAMES_MAX", 8):
            self.assertIsNone(core.config_list(self.repo, timeout=60))
            self.assertIn("could not be listed", lanepilot._driver_problem(self.repo, lanepilot.Scan((set(), []))))
            self.assertFalse(fmguard._git_config_inert(self.repo))

    def test_the_keys_of_one_folder_are_never_taken_for_anothers(self):
        """Two threads list two folders: whatever is between their steps, each gets its own drivers."""
        other = os.path.join(self.tmp, "o")
        subprocess.run(["git", "init", "-q", other], check=True)
        self.plain(self.repo, "config", "filter.mine.clean", "x")
        self.plain(other, "config", "filter.theirs.clean", "x")
        core._DRIVERS.clear()
        real, inside = core._config_sig, []

        def between(root):  # the other thread's whole turn, right after this one has the stat of its config
            sig = real(root)
            if root == self.repo and not inside:
                inside.append(1)
                core.driver_args(other, lfs=True)
            return sig
        core.driver_args(self.repo)
        self.assertEqual([len(x) for x in (core._LISTED,)], [1], "one value, so it is read and written whole")
        with mock.patch.object(core, "_config_sig", between):
            got = core.driver_args(self.repo, lfs=True)
        self.assertIn("filter.mine.clean=", got)
        self.assertNotIn("filter.theirs.clean=", got)

    def test_the_values_are_cut_too_where_the_names_are_short(self):
        self.write(self.tmp, "long", "[a]\n\tb = " + "v" * 4000 + "\n")
        with open(os.path.join(self.repo, ".git", "config"), "a") as f:
            f.write("[include]\n" + f"\tpath = {self.tmp}/long\n" * 50)
        with mock.patch.object(core, "CONFIG_NAMES_MAX", 100_000):
            self.assertIsNotNone(core.driver_args(self.repo), "fifty short names")
            self.assertIn("could not be listed", lanepilot._driver_problem(self.repo, lanepilot.Scan((set(), []))))

    def test_the_guard_reads_scopes_and_names_as_before(self):
        self.plain(self.repo, "config", "diff.x.textconv", "cat")
        self.assertFalse(fmguard._git_config_inert(self.repo))
        self.plain(self.repo, "config", "--unset", "diff.x.textconv")
        self.assertTrue(fmguard._git_config_inert(self.repo))
        self.assertFalse(fmguard._git_config_inert(os.path.join(self.tmp, "none")))


class NoneByHand(unittest.TestCase):
    def test_no_caller_writes_files_out_with_a_command_line_of_its_own(self):
        found = []
        for d, _, names in os.walk(LIB):
            for n in names:
                if n.endswith(".py"):
                    with open(os.path.join(d, n), encoding="utf-8") as f:
                        text = f.read()
                    if not re.search(r"\bgit\b.*\n?.*[\"'](archive|worktree)[\"']", text):
                        continue
                    tree = ast.parse(text)
                    for x in ast.walk(tree):
                        if isinstance(x, ast.List) and x.elts and isinstance(x.elts[0], ast.Constant) and x.elts[0].value == "git":
                            words = [e.value for e in x.elts if isinstance(e, ast.Constant)]
                            if "archive" in words or "worktree" in words and {"add", "remove"} & set(words):
                                found.append(f"{n}:{x.lineno}")
        self.assertEqual(found, [], "through core._git, core.git_argv or core.hardened_git")
