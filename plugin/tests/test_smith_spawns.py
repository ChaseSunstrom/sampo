"""T-6568: the git spawn budget of one fm code run. The PlanForm one-reading scenario (test_smith_small) spawned 274 git
processes, most of them repeated reads of the same answer (cat-file -t, rev-parse HEAD, diff --name-only). A git shim on
PATH logs each spawn; the run must stay under the budget, and the answers the run caches must not go stale."""
import collections
import os
import shutil
import subprocess
import tempfile
import unittest

import helpers  # noqa: F401  (puts plugin/lib on the import path)
from test_code import CLOSE, CodeCase, plan
from test_smith_small import DONE, FIX_EDIT, M_ONE, RULED

# the baseline was 274 spawns in a plain checkout (T-6568); a run works in a linked worktree now, where the kept answers did
# not hold: 557, then 176. The ceiling is set from the measured floor, never above 200
BUDGET = 190

SHIM = """#!/bin/sh
printf '%s\\n' "$*" >> "$SHIM_LOG"
exec "$REAL_GIT" "$@"
"""


def subcommand(argv):
    """The git subcommand of one logged argv: skips `-C <path>` and `-c <k=v>`."""
    words = argv.split()
    i = 0
    while i < len(words) and words[i].startswith("-"):
        i += 2 if words[i] in ("-C", "-c") else 1  # git's global options before the subcommand
    return words[i] if i < len(words) else ""


class SpawnBudget(CodeCase):
    def test_one_reading_run_spawns_at_most_the_budget(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        shim = os.path.join(d, "git")
        with open(shim, "w") as fh:
            fh.write(SHIM)
        os.chmod(shim, 0o755)
        log = os.path.join(d, "spawns.log")
        f = self.serve("openai", *[plan(M_ONE)] * 3, {"text": RULED}, FIX_EDIT, DONE, CLOSE)
        self.addCleanup(f.close)
        r = self.code("fix add", "--model", "fake", check=False,
                      env={"PATH": d + os.pathsep + os.environ.get("PATH", ""), "REAL_GIT": shutil.which("git"),
                           "SHIM_LOG": log})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(log) as fh:
            argvs = fh.read().splitlines()
        counts = collections.Counter(subcommand(a) for a in argvs)
        top = ", ".join(f"{name} {n}" for name, n in counts.most_common(6))
        self.assertGreater(len(argvs), 0, "the git shim saw no spawn: PATH did not reach the run")
        self.assertLessEqual(len(argvs), BUDGET, f"{len(argvs)} git spawns, budget {BUDGET}; top: {top}")


class GitAnswerCache(unittest.TestCase):
    """The answers the run keeps: a commit or a moved HEAD is never answered from the old one, and an object that is
    missing is never kept as missing (it may be written a moment later)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = os.path.join(self.tmp, "r")
        os.makedirs(self.repo)
        self.git("init", "-q")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "one")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True, check=True).stdout

    def test_an_empty_merge_range_skips_log_only_until_head_moves(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo import core

        base = self.git("rev-parse", "HEAD").strip()
        task = SimpleNamespace(id="T-0001", meta={"base": base})
        with mock.patch.object(core, "_git", wraps=core._git) as git:
            self.assertEqual(core.merged_in(self.repo, task), {})
            self.assertFalse([call for call in git.call_args_list if call.args[1] == "log"])
        with open(os.path.join(self.repo, "other.py"), "w") as f:
            f.write("changed = True")
        self.git("add", "other.py")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "Merge T-0002: other task")
        self.assertEqual(core.merged_in(self.repo, task), {"other.py": "T-0002"})

    def test_the_branch_is_git_s_own_answer_and_costs_no_process(self):
        from unittest import mock
        from sampo import core
        asked = lambda root: subprocess.run(["git", "-C", root, "branch", "--show-current"], capture_output=True, text=True).stdout.strip()  # noqa: E731
        lane = os.path.join(self.tmp, "lane-b")  # setUp's worktree already sits at self.tmp/lane
        self.git("worktree", "add", "-q", "-b", "a/b.c", lane)
        for root, step in ((self.repo, ()), (lane, ()), (self.repo, ("checkout", "-q", "-b", "other")), (lane, ("branch", "-m", "a/b.c", "d"))):
            if step:
                self.git(*step)
            with mock.patch("subprocess.Popen", side_effect=AssertionError("a git process")):
                got = core.branch_now(root)
            self.assertTrue(got)
            self.assertEqual(got, asked(root))
        self.git("checkout", "-q", "--detach")
        self.assertEqual((core.branch_now(self.repo), asked(self.repo)), ("", ""), "detached")
        self.git("checkout", "-q", "--orphan", "new")
        self.assertEqual((core.branch_now(self.repo), asked(self.repo)), ("new", "new"), "a branch with no commit yet")
        self.assertEqual(core.branch_now(self.tmp), "", "no repository")

    def test_a_commit_is_seen_by_the_next_head_read(self):
        from sampo import core
        before = core._git(self.repo, "rev-parse", "HEAD").strip()
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "two")
        after = core._git(self.repo, "rev-parse", "HEAD").strip()
        self.assertNotEqual(before, after)
        self.assertEqual(after, self.git("rev-parse", "HEAD").strip())

    def test_only_types_of_present_loose_objects_are_keyed(self):
        from sampo import core
        a = self.git("rev-parse", "HEAD").strip()
        b = self.git("rev-parse", "HEAD^{tree}").strip()
        self.assertIsNotNone(core._loose_type_key(self.repo, ("cat-file", "-t", a)))
        for args in (("cat-file", "-t", "HEAD"), ("cat-file", "-t", "a" * 40), ("cat-file", "-t", a[:10]),
                     ("rev-parse", "HEAD"), ("diff", "--name-only", a, b), ("diff", "--name-only", a),
                     ("diff", "--cached", a, b), ("diff", "--name-only", a, "--", "calc.py"),
                     ("log", f"{a}..HEAD"), ("log", f"{a}..{b}"), ("log", "--format=%H %s", f"{a}..{b}")):
            self.assertIsNone(core._loose_type_key(self.repo, args), args)
        for flag in ("--all", "--branches", "--not", "--since=1.day", "--output=/tmp/x", "--stat"):
            self.assertIsNone(core._loose_type_key(self.repo, ("log", flag, a)), flag)
            self.assertIsNone(core._loose_type_key(self.repo, ("diff", flag, a, b)), flag)

    def test_a_recreated_repo_is_not_answered_from_the_old_one(self):
        from sampo import core
        args = ("cat-file", "-t", self.git("rev-parse", "HEAD").strip())
        self.assertEqual(core._git(self.repo, *args), "commit\n")
        os.rename(os.path.join(self.repo, ".git"), os.path.join(self.repo, ".git-old"))
        self.git("init", "-q")
        self.assertNotEqual(core._git(self.repo, *args, proc=True).returncode, 0)

    def test_replace_refs_packed_refs_and_pruned_objects_are_live(self):
        from sampo import core
        a = self.git("hash-object", "-w", ".git/HEAD").strip()
        args = ("cat-file", "-t", a)
        self.assertEqual(core._git(self.repo, *args), "blob\n")
        self.git("update-ref", "refs/replace/" + a, "HEAD^{tree}")
        self.assertEqual(core._git(self.repo, *args), "tree\n")
        self.git("pack-refs", "--all")
        self.assertEqual(core._git(self.repo, *args), "tree\n")
        self.git("update-ref", "-d", "refs/replace/" + a)
        self.assertEqual(core._git(self.repo, *args), "blob\n")
        os.unlink(os.path.join(self.repo, ".git", "objects", a[:2], a[2:]))
        self.assertNotEqual(core._git(self.repo, *args, proc=True).returncode, 0)

    def test_fresh_bypasses_a_cached_answer_and_errors_are_not_saved(self):
        from unittest import mock
        from sampo import core
        args = ("cat-file", "-t", self.git("rev-parse", "HEAD").strip())
        with mock.patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 1)):
            self.assertEqual(core._git(self.repo, *args, proc=True).returncode, 124)
        self.assertEqual(core._git(self.repo, *args), "commit\n")
        with mock.patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 1)):
            self.assertEqual(core._git(self.repo, *args, proc=True).stdout, "commit\n")
            self.assertEqual(core._git(self.repo, *args, proc=True, fresh=True).returncode, 124)

    def test_an_alternate_index_is_resolved_afresh(self):
        from unittest import mock
        from sampo import core
        with open(os.path.join(self.repo, "file"), "w") as f:
            f.write("tracked")
        self.git("add", "file")
        tree = self.git("write-tree").strip()
        with mock.patch.dict(os.environ, GIT_INDEX_FILE=os.path.join(self.tmp, "other")):
            self.git("read-tree", tree)
            self.git("update-index", "--assume-unchanged", "file")
            with open(os.path.join(self.repo, "file"), "w") as f:
                f.write("changed")
            self.assertEqual(core.worktree_tree(self.repo), tree)
        self.assertNotEqual(core.worktree_tree(self.repo), tree)

    def test_a_missing_object_is_not_kept_as_missing(self):
        from sampo import core
        blob = "hello\n"
        sha = subprocess.run(["git", "-C", self.repo, "hash-object", "-w", "--stdin"], input=blob, capture_output=True,
                             text=True, check=True).stdout.strip()
        # a sha that is not in the repo yet: asked before, then written, then asked again
        absent = subprocess.run(["git", "-C", self.repo, "hash-object", "--stdin"], input="later\n",
                                capture_output=True, text=True, check=True).stdout.strip()
        self.assertNotEqual(core._git(self.repo, "cat-file", "-t", absent, proc=True).returncode, 0)
        subprocess.run(["git", "-C", self.repo, "hash-object", "-w", "--stdin"], input="later\n", capture_output=True,
                       text=True, check=True)
        self.assertEqual(core._git(self.repo, "cat-file", "-t", absent).strip(), "blob")
        self.assertEqual(core._git(self.repo, "cat-file", "-t", sha).strip(), "blob")


class LaneAnswers(GitAnswerCache):
    """The same answers in a linked worktree, and the ones that follow from HEAD and full hashes: whatever moves HEAD, a
    ref, a replacement or the worktree itself, the kept answer is the one git gives when it is asked afresh.
    reruns: the base's own cases, in the linked worktree."""

    def setUp(self):
        super().setUp()
        self.main, self.repo = self.repo, os.path.join(self.tmp, "lane")
        subprocess.run(["git", "-C", self.main, "worktree", "add", "-q", "-b", "lane", self.repo], check=True)

    # they rename or read .git as a folder: a plain checkout's cases
    test_a_recreated_repo_is_not_answered_from_the_old_one = None
    test_replace_refs_packed_refs_and_pruned_objects_are_live = None
    test_an_alternate_index_is_resolved_afresh = None

    def commit(self, where, name):
        with open(os.path.join(where, name), "w") as f:
            f.write(name)
        subprocess.run(["git", "-C", where, "add", name], check=True)
        subprocess.run(["git", "-C", where, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", name], check=True)

    def same(self, why):
        """Every kept question, asked twice and then afresh, in both checkouts."""
        from sampo import core
        for root in (self.repo, self.main):
            head = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            for args in (("rev-parse", "HEAD"), ("rev-parse", "--verify", "-q", "HEAD"), ("symbolic-ref", "-q", "HEAD"),
                         ("rev-parse", "--path-format=absolute", "--git-common-dir"),
                         ("rev-parse", "--path-format=absolute", "--git-path", "index"), ("rev-parse", "HEAD^{tree}"),
                         ("merge-base", "HEAD", self.first), ("merge-base", "--is-ancestor", "HEAD", self.first),
                         ("rev-list", "--count", f"{self.first}..HEAD"),
                         ("diff", "--name-only", "--no-renames", "-z", self.first, head or self.first)):
                got = [core._git(root, *args, proc=True, fresh=fresh, timeout=30) for fresh in (False, False, True)]
                self.assertEqual({(r.returncode, r.stdout) for r in got}, {(got[2].returncode, got[2].stdout)},
                                 (why, root, args))

    def test_every_move_of_head_or_a_ref_is_seen(self):
        self.first = self.git("rev-parse", "HEAD").strip()
        self.same("at the start")
        for why, do in (("a commit in the lane", lambda: self.commit(self.repo, "a.txt")),
                        ("a commit in the main checkout", lambda: self.commit(self.main, "b.txt")),
                        ("a merge", lambda: self.git("-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-edit",
                                                     self.trunk)),
                        ("packed refs", lambda: self.git("pack-refs", "--all")),
                        ("the lane's ref moved from outside", lambda: subprocess.run(
                            ["git", "-C", self.main, "update-ref", "refs/heads/lane", self.first], check=True)),
                        ("a detached HEAD", lambda: self.git("checkout", "-q", "-f", "--detach", self.trunk)),
                        ("another branch", lambda: self.git("checkout", "-q", "-b", "other")),
                        ("a replaced commit", lambda: self.git("replace", self.trunk, self.first)),
                        ("no replacement", lambda: self.git("replace", "-d", self.trunk)),
                        ("an unborn branch", lambda: self.git("symbolic-ref", "HEAD", "refs/heads/unborn"))):
            self.trunk = subprocess.run(["git", "-C", self.main, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            do()
            self.same(why)

    def test_questions_with_more_in_them_are_asked_each_time(self):
        from sampo import core
        a = self.git("rev-parse", "HEAD").strip()
        for args in (("rev-parse", "main"), ("rev-parse", "HEAD@{1}"), ("rev-parse", "HEAD:x"), ("rev-parse", a[:10]),
                     ("rev-list", "--count", "--all"), ("rev-list", a), ("rev-list", "--count", "--since=1.day", "HEAD"),
                     ("merge-base", "HEAD", "main"), ("diff", "--name-only", "--no-renames", a), ("diff", "--name-only", a, a),
                     ("diff", "--no-renames", a, a), ("diff", "--name-only", "--no-renames", a, a, "--", "x"),
                     ("symbolic-ref", "HEAD", "refs/heads/x"), ("log", a), ()):
            self.assertIsNone(core._same_key(self.repo, args), args)

    def test_a_worktree_made_again_or_pointed_elsewhere_is_read_again(self):
        from sampo import core
        self.assertEqual(core.main_worktree(self.repo), os.path.realpath(self.main))
        other = os.path.join(self.tmp, "elsewhere")
        os.makedirs(other)
        for args in (("init", "-q"), ("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x"),
                     ("worktree", "add", "-q", "-b", "w", os.path.join(self.tmp, "w"))):
            subprocess.run(["git", "-C", other, *args], check=True)
        shutil.copy(os.path.join(self.tmp, "w", ".git"), os.path.join(self.repo, ".git"))
        self.assertEqual(core.main_worktree(self.repo), os.path.realpath(other))
        with open(os.path.join(self.repo, ".git"), "w") as f:
            f.write("gitdir: /nowhere\n")
        self.assertIsNone(core.main_worktree(self.repo))

    def test_the_tree_of_the_files_is_read_each_time_and_written_once(self):
        from unittest import mock
        from sampo import core
        self.commit(self.repo, "a.txt")
        path = os.path.join(self.repo, "a.txt")
        first, real, wrote = core.worktree_tree(self.repo), subprocess.run, []

        def spy(cmd, *a, **k):
            wrote.append(cmd) if "write-tree" in cmd else None
            return real(cmd, *a, **k)
        with mock.patch.object(subprocess, "run", spy):
            self.assertEqual(core.worktree_tree(self.repo), first)
            self.assertEqual(wrote, [])
            with open(path, "w") as f:
                f.write("A.txt")  # the same size
            changed = core.worktree_tree(self.repo)
            self.assertNotEqual(changed, first)
            with open(os.path.join(self.repo, "new"), "w") as f:
                f.write("x")
            self.assertNotIn(core.worktree_tree(self.repo), (first, changed))
            os.unlink(os.path.join(self.repo, "new"))
            self.assertEqual(core.worktree_tree(self.repo), changed)

    def test_a_tree_that_was_pruned_is_written_again(self):
        from sampo import core
        self.commit(self.repo, "a.txt")
        with open(os.path.join(self.repo, "a.txt"), "w") as f:
            f.write("not committed")
        tree = core.worktree_tree(self.repo)
        os.unlink(os.path.join(self.main, ".git", "objects", tree[:2], tree[2:]))
        self.assertEqual(core.worktree_tree(self.repo), tree)
        self.assertEqual(self.git("cat-file", "-t", tree).strip(), "tree")

    def test_a_removed_lane_inside_the_main_checkout_fails_as_git_does(self):
        from sampo import core
        nested = os.path.join(self.main, ".claude", "worktrees", "gone")
        subprocess.run(["git", "-C", self.main, "worktree", "add", "-q", "-b", "gone", nested], check=True)
        questions = (("rev-parse", "HEAD"), ("symbolic-ref", "-q", "HEAD"), ("rev-parse", "HEAD^{tree}"),
                     ("rev-parse", "--path-format=absolute", "--git-common-dir"),
                     ("rev-parse", "--path-format=absolute", "--git-path", "index"))
        for args in questions:
            self.assertEqual(core._git(nested, *args, proc=True).returncode, 0, args)
        subprocess.run(["git", "-C", self.main, "worktree", "remove", "--force", nested], check=True)
        for args in questions:
            real = subprocess.run(["git", "-C", nested, *args], capture_output=True, text=True)
            self.assertNotEqual(real.returncode, 0)
            self.assertEqual((core._git(nested, *args, proc=True).returncode, core._git(nested, *args)), (real.returncode, ""), args)

    def test_a_ref_planted_in_the_worktrees_own_git_folder_is_not_read(self):
        from sampo import core
        old = self.git("rev-parse", "HEAD").strip()
        self.commit(self.repo, "a.txt")
        own = os.path.join(self.main, ".git", "worktrees", "lane")
        for ref, planted in (("refs/heads/lane", old), ("refs/bisect/bad", old)):
            os.makedirs(os.path.dirname(os.path.join(own, ref)), exist_ok=True)
            with open(os.path.join(own, ref), "w") as f:
                f.write(planted + "\n")
        for where in ("loose", "packed"):
            real = self.git("rev-parse", "HEAD").strip()
            self.assertNotEqual(real, old)
            self.assertEqual((core._git_head(self.repo), core._git(self.repo, "rev-parse", "HEAD").strip()), (real, real), where)
            self.git("pack-refs", "--all")
        with open(os.path.join(own, "HEAD"), "w") as f:
            f.write("ref: refs/bisect/bad\n")  # a ref of the worktree's own is read there, and only there
        self.assertEqual(core._git_head(self.repo), self.git("rev-parse", "HEAD").strip())

    def test_an_index_of_the_same_bytes_is_asked_for_its_submodules_once(self):
        from unittest import mock
        from sampo import core
        real, asked = subprocess.run, []

        def run(cmd, *a, **kw):
            asked.extend([1] * ("ls-files" in cmd))
            return real(cmd, *a, **kw)
        core._GITLINKS.clear()
        head = self.git("rev-parse", "HEAD").strip()
        with mock.patch.object(subprocess, "run", side_effect=run):
            self.assertTrue(core.worktree_tree(self.repo))
            with open(os.path.join(self.repo, "one.txt"), "w") as f:
                f.write("x")  # a new file is not in the index yet
            self.assertTrue(core.worktree_tree(self.repo))
            self.assertEqual(len(asked), 1)
            index = self.git("rev-parse", "--path-format=absolute", "--git-path", "index").strip()
            self.git("update-index", "--add", "--cacheinfo", f"160000,{head},sub")
            sub = os.path.join(self.repo, "sub")
            os.makedirs(sub)
            for there in (True, False):  # the index lists it now, and its folder is looked at each time
                got = core._submodules_off(self.repo, "add", ("--dry-run", "--", "."), env=dict(os.environ, GIT_INDEX_FILE=index))
                self.assertEqual(":(top,exclude,literal)sub" in got[1], there, got)
                if there:
                    os.rmdir(sub)
            self.assertEqual(len(asked), 2)

    def test_a_setting_changed_in_any_config_file_asks_again(self):
        from unittest import mock
        from sampo import core
        a = self.git("rev-parse", "HEAD").strip()
        self.commit(self.repo, "a.txt")
        self.commit(self.repo, "b.txt")
        args = ("diff", "--name-only", "--no-renames", a, self.git("rev-parse", "HEAD").strip())
        order = os.path.join(self.tmp, "order")
        with open(order, "w") as f:
            f.write("b.txt\n")
        home = os.path.join(self.tmp, "home")
        os.makedirs(home)
        with mock.patch.dict(os.environ, HOME=home, XDG_CONFIG_HOME=os.path.join(home, ".config")):
            self.assertEqual(core._git(self.repo, *args), "a.txt\nb.txt\n")
            with open(os.path.join(home, ".gitconfig"), "w") as f:
                f.write(f"[diff]\n\torderFile = {order}\n")
            self.assertEqual(core._git(self.repo, *args), "b.txt\na.txt\n")
            os.unlink(os.path.join(home, ".gitconfig"))
            self.assertEqual(core._git(self.repo, *args), "a.txt\nb.txt\n")
            self.git("config", "extensions.worktreeConfig", "true")
            self.assertEqual(core._git(self.repo, *args), "a.txt\nb.txt\n")
            self.git("config", "--worktree", "diff.orderFile", order)
            self.assertEqual(core._git(self.repo, *args), "b.txt\na.txt\n")

    def test_a_held_tree_is_this_checkouts_and_this_threads_until_it_is_let_go(self):
        import threading
        from sampo import core
        real = core.worktree_tree(self.repo)
        core.hold_tree(self.repo, "f" * 40)
        self.addCleanup(core.hold_tree)
        self.assertEqual(core.worktree_tree(self.repo), "f" * 40)
        self.assertNotEqual(core.worktree_tree(self.main), "f" * 40)
        seen = []
        t = threading.Thread(target=lambda: seen.append(core.worktree_tree(self.repo)))
        t.start()
        t.join()
        self.assertEqual(seen, [real])
        core.hold_tree()
        self.assertEqual(core.worktree_tree(self.repo), real)

    def test_a_stretch_that_holds_a_tree_gives_back_what_was_held_before_it(self):  # T-16034: also when it raises
        from sampo import core
        self.addCleanup(core.hold_tree)
        real = core.worktree_tree(self.repo)
        with core.tree_held(self.repo, None):
            self.assertEqual(core.worktree_tree(self.repo), real, "no tree: the files are read")
        for before in (None, "a" * 40):
            core.hold_tree(self.repo, before)
            with self.assertRaises(ValueError), core.tree_held(self.repo, "b" * 40):
                self.assertEqual(core.worktree_tree(self.repo), "b" * 40)
                raise ValueError
            self.assertEqual(core.worktree_tree(self.repo), before or real)


if __name__ == "__main__":
    unittest.main()
