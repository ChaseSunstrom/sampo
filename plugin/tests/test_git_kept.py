"""T-5118: a read-only verb's ref-only git answers (rev-parse, rev-list, merge-base, cherry, worktree list) are kept in the
project's cache/git.json while git's refs stand still, so a verb that asks what the last call asked starts no git; a moved
ref asks again; a verb that may write refs never reuses an answer. git is counted by a wrapper first on PATH."""
# map-links: plugin/lib/sampo/cli.py plugin/lib/sampo/watch.py plugin/lib/sampo/core.py
import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from unittest import mock

from helpers import ForemanTestCase

from sampo import watch
from sampo import core as c

REF_ONLY = ("rev-parse", "rev-list", "merge-base", "cherry", "worktree list")


class GitProbe(ForemanTestCase):
    def setUp(self):
        super().setUp()
        real = shutil.which("git")
        bindir = os.path.join(self.tmp, "gitbin")
        os.makedirs(bindir)
        self.log = os.path.join(self.tmp, "git.log")
        with open(os.path.join(bindir, "git"), "w") as f:
            f.write(f'#!/bin/sh\necho "$@" >> "{self.log}"\nexec "{real}" "$@"\n')
        os.chmod(os.path.join(bindir, "git"), 0o755)
        self.env = {"PATH": bindir + os.pathsep + os.environ["PATH"]}
        self.fm("init")

    def asked(self):
        """The ref-only git calls logged since the last call to this, as lines."""
        try:
            with open(self.log) as f:
                lines = f.read().splitlines()
            os.remove(self.log)
        except OSError:
            return []
        return [x for x in lines if any(k in x for k in REF_ONLY)]

    def run_verb(self, *argv):
        self.fm(*argv, env=self.env)
        return self.asked()

    def cache(self):
        return os.path.join(c.find_project(self.repo).dir, "cache", "git.json")


class KeptGit(GitProbe):
    # Plain rev-parse HEAD is a direct file read. Use --verify without -q to exercise the Git caches.
    def test_a_ui_pass_never_caches_merge_trials_blame_or_grep(self):
        name = "read-cache.txt"
        with open(os.path.join(self.repo, name), "w") as f:
            f.write("word one\n")
        subprocess.run(["git", "-C", self.repo, "add", name], check=True)
        subprocess.run(["git", "-C", self.repo, "commit", "-qm", "read fixture"], check=True)
        commands = (("grep", "word", "--", name), ("blame", "--", name), ("merge-tree", "--write-tree", "HEAD", "HEAD"))
        with c.git_seen(), mock.patch("subprocess.run", wraps=subprocess.run) as run:
            for args in commands:
                with self.subTest(verb=args[0]):
                    for _ in range(2):
                        result = c._git(self.repo, *args, proc=True)
                        self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(sum(args[0] in call.args[0] for call in run.call_args_list), 2)
            for _ in range(2):
                self.assertTrue(c._git(self.repo, "rev-parse", "--verify", "HEAD"))
            self.assertEqual(sum("rev-parse" in call.args[0] for call in run.call_args_list), 1)

    def test_ref_cache_is_replaceable_after_a_crash(self):
        with mock.patch.object(c, "write_atomic", wraps=c.write_atomic) as write:
            with watch._git_kept(c.find_project(self.repo)):
                c.GIT_KEPT["example"] = "answer"
        self.assertEqual(write.call_args.args[0], self.cache())
        self.assertIs(write.call_args.kwargs.get("durable", True), False)

    def test_a_read_only_verb_repeated_with_the_refs_still_asks_git_nothing(self):
        first = self.run_verb("next")
        self.assertTrue(first, "the first call asks git its ref questions")
        self.assertTrue(os.path.exists(self.cache()))
        self.assertEqual(self.run_verb("next"), [], "the same call again, refs standing still: no git started")
        self.assertEqual(self.run_verb("state"), [], "the state view reuses the same answers")

    def test_a_moved_ref_asks_again(self):
        self.run_verb("next")
        self.assertEqual(self.run_verb("next"), [])
        subprocess.run(["git", "-C", self.repo, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit",
                        "--allow-empty", "-qm", "moves HEAD"], check=True)
        self.asked()
        self.assertTrue(self.run_verb("next"), "HEAD moved: its ref answers are asked again")
        self.assertEqual(self.run_verb("next"), [], "and kept again under the new stamp")

    def test_a_changed_index_is_not_a_ref_only_query(self):
        p = c.find_project(self.repo)
        seen = []
        for text in ("first", "second"):
            Path(self.repo, "example").write_text(text)
            subprocess.run(["git", "-C", self.repo, "add", "example"], check=True)
            with c.git_kept_scope(p):
                seen.append(c._git(self.repo, "rev-parse", ":example").strip())
        self.assertTrue(all(seen))
        self.assertNotEqual(seen[0], seen[1])

    def test_a_malformed_answer_is_reasked(self):
        p = c.find_project(self.repo)
        with c.git_kept_scope(p):
            expected = c._git(self.repo, "rev-parse", "--verify", "HEAD")
        cache = Path(self.cache())
        data = json.loads(cache.read_text())
        key = "\0".join((self.repo, "rev-parse", "--verify", "HEAD"))
        self.assertEqual(data["answers"][key], [0, expected, ""])
        data["answers"][key] = [0, {"broken": True}, ""]
        cache.write_text(json.dumps(data))
        with c.git_kept_scope(p):
            self.assertEqual(c._git(self.repo, "rev-parse", "--verify", "HEAD"), expected)

    def test_a_fresh_query_and_a_write_never_reuse_the_scope(self):
        p = c.find_project(self.repo)
        with c.git_kept_scope(p):
            first = c._git(self.repo, "rev-parse", "--verify", "HEAD")
            self.assertTrue(first)
            count = len(c.GIT_KEPT)
            c._git(self.repo, "branch", "fixture", "HEAD")
            self.assertEqual(len(c.GIT_KEPT), count)
            self.assertEqual(c._git(self.repo, "rev-parse", "fixture", fresh=True), first)
            self.assertEqual(len(c.GIT_KEPT), count)

    def test_the_pane_keeps_its_answers_through_the_same_function_and_file(self):
        p = c.find_project(self.repo)
        self.assertIs(c.GIT_KEPT, None)
        with watch._git_kept(p):
            self.assertIsNotNone(c.GIT_KEPT)
            c._git(self.repo, "rev-parse", "--verify", "HEAD")
        self.assertIs(c.GIT_KEPT, None)
        with open(self.cache()) as f:
            self.assertIn("rev-parse", f.read())

    def test_a_scope_inside_another_is_the_outer_ones(self):
        p = c.find_project(self.repo)
        with c.git_kept_scope(p):
            outer = c.GIT_KEPT
            with c.git_kept_scope(p):
                self.assertIs(c.GIT_KEPT, outer)
            self.assertIs(c.GIT_KEPT, outer, "leaving the inner scope keeps the outer's")
        self.assertIs(c.GIT_KEPT, None)


class ReadOnlyVerbs(GitProbe):  # T-5118: the read-only verbs enter the kept scope; a verb that may write never does
    def entered(self, cmd, action=None, **flags):
        from sampo import cli
        args = argparse.Namespace(cmd=cmd, action=action, project=c.find_project(self.repo).slug,
                                  **{"repair": False, "restore_state": False, **flags})
        with cli._read_only_git(args):
            return c.GIT_KEPT is not None

    def test_every_read_only_verb_enters_the_kept_scope(self):
        from sampo import cli
        for cmd, action in sorted(cli._READ_ONLY_VERBS, key=str):
            with self.subTest(verb=cmd, action=action):
                self.assertTrue(self.entered(cmd, action))

    def test_ref_writing_verbs_and_doctor_repairs_never_enter_it(self):
        for cmd, action, flags in (("next", None, {}), ("lane", "new", {}), ("lane", "land", {}), ("check", "run", {}),
                                   ("doctor", None, {"repair": True}), ("doctor", None, {"restore_state": True})):
            with self.subTest(verb=cmd, action=action, flags=flags):
                self.assertFalse(self.entered(cmd, action, **flags))

    def test_check_affected_enters_only_its_read_only_why_form(self):  # T-5118: `check affected '<cmd>'` writes the template
        self.assertTrue(self.entered("check", "run", affected=True, why=True), "check --affected --why only reads")
        self.assertFalse(self.entered("check", "run", affected=True), "check --affected runs tests and records evidence")
        self.assertFalse(self.entered("check", "affected"), "check affected '<cmd>' stores or shows a template")
