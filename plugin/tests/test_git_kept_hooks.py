"""The session, prompt and pane share ref answers, including invalidation on a new commit."""
import os
import subprocess
from unittest import mock

from helpers import ForemanTestCase
from sampo import core as c, hooks, watch


class HookAnswers(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.project = c.find_project(self.repo)

    def asked(self, fn):
        with mock.patch.object(subprocess, "run", wraps=subprocess.run) as seen:
            fn()
        self.assertIsNone(c.GIT_KEPT)
        return [args.args[0] for args in seen.call_args_list if args.args and
                set(args.args[0]) & {"rev-parse", "rev-list", "merge-base", "cherry"}]

    def start(self, name):
        return self.asked(lambda: hooks.session_start(dict(session_id=name, cwd=self.repo, source="startup")))

    def test_real_session_reuses_until_head_moves(self):
        self.assertTrue(self.start("s1210"))
        self.assertFalse(self.start("s1211"))
        subprocess.run(["git", "-C", self.repo, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
                        "commit", "-qm", "advance", "--allow-empty"], check=True)
        self.assertTrue(self.start("s1212"))
        self.assertFalse(self.start("s1213"))

    def test_pane_uses_session_cache_unchanged(self):
        self.start("s1214")
        path = os.path.join(self.project.dir, "cache", "git.json")
        self.assertTrue(os.path.isfile(path))
        def pane():
            with watch._git_kept(self.project):
                self.assertTrue(c.GIT_KEPT)
                key = next(key for key in c.GIT_KEPT if "rev-parse" in key)
                cwd, *args = key.split("\0")
                c._git(cwd, *args)
        self.assertFalse(self.asked(pane))

    def test_repeated_user_prompt_does_not_repeat_ref_subprocesses(self):
        def submit():
            hooks.user_prompt_submit(dict(session_id="s1215", cwd=self.repo, prompt="How is this task going?"))
        self.asked(submit)
        self.assertFalse(self.asked(submit))
