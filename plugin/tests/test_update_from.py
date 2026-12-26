"""T-5200: use a local ref on the installed branch. All repositories here are disposable fixtures."""
import contextlib
import io
import json
from unittest import mock

import test_update as fixtures
from sampo import cli, core as c, reach, update


class LocalUpdate(fixtures.Fixture):
    def setUp(self):
        super().setUp()
        self.quiet()
        self.project = c.find_project(self.app, create=True)
        self.target = self.release()
        self.git("fetch", "-q", "origin", "main:refs/heads/sampo-latest")
        self.git("remote", "remove", "origin")
        self.git("checkout", "-qb", "box")
        self.gitdir = self.git("rev-parse", "--absolute-git-dir")
        standin = mock.patch.object(reach, "tell", create=True, return_value=({"now": 1}, []))  # (counts, woken), as reach.tell returns
        self.tell = standin.start()
        self.addCleanup(standin.stop)

    def git(self, *args):
        return fixtures.git(self.app, *args)

    def call(self, *extra, ref="sampo-latest", code=0):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            got = cli.main(["update", "--repo", self.app, "--from", ref, "--json", *extra])
        self.assertEqual(got, code, out.getvalue())
        return json.loads(out.getvalue())

    def test_moves_only_installed_branch_and_undo_uses_the_same_record(self):
        with mock.patch.object(update, "_git", wraps=update._git) as git:
            self.assertEqual(self.call("--check")["status"], "plan")
            self.assertEqual(self.head(), self.first)
            self.assertFalse(update._record(self.gitdir))
            self.tell.assert_not_called()
            self.assertEqual(self.call()["status"], "updated")
            self.assertEqual(self.call()["status"], "current")
            self.assertNotIn("fetch", [x.args[1] for x in git.call_args_list])
        self.assertEqual(self.git("branch", "--show-current"), "box")
        self.assertEqual(self.head(), self.target)
        self.assertEqual(self.git("rev-parse", "main"), self.first)
        self.tell.assert_called_once_with(self.app, self.first, self.target)
        rec = update._record(self.gitdir)
        self.assertEqual((rec["from"], rec["to"], rec["status"]), (self.first, self.target, "applied"))
        events = c.ledger_events(self.project, ("update",))
        self.assertEqual([(x["data"]["from"], x["data"]["to"]) for x in events], [(self.first, self.target)])
        self.assertEqual(update.run(self.app, undo=True)["status"], "undone")
        self.assertEqual(self.head(), self.first)

    def refuse(self, phrase, **kw):
        before = self.head(), self.git("status", "--porcelain")
        r = self.call(code=1, **kw)
        self.assertEqual(r["status"], "refused")
        self.assertIn(phrase, r["why"])
        self.assertEqual(len(update.render(r).splitlines()), 1)
        self.assertEqual((self.head(), self.git("status", "--porcelain")), before)
        self.assertFalse(update._record(self.gitdir))
        self.assertFalse(c.ledger_events(self.project, ("update",)))
        self.tell.assert_not_called()

    def test_missing_dirty_and_diverged(self):
        self.refuse("absent", ref="absent")
        fixtures.put(self.app, "plugin/lib/sampo/core.py", "N = 3\n")
        self.refuse("uncommitted")
        self.git("commit", "-qam", "independent")
        self.refuse("diverged")

    def test_busy_and_detached(self):
        with update._locked(self.gitdir):
            self.refuse("already running")
        self.git("checkout", "-q", "--detach")
        self.refuse("detached")

    def test_fully_qualified_branch_is_exact_even_with_a_same_named_tag(self):
        self.git("tag", "sampo-latest", "main")
        self.refuse("ambiguous")
        r = self.call(ref="refs/heads/sampo-latest")
        self.assertEqual((r["status"], r["to"], self.head()), ("updated", self.target, self.target))
        self.assertEqual(r["reach"], {"now": 1})

    def test_undo_does_not_reset_another_branch_at_the_same_commit(self):
        self.call()
        self.git("checkout", "-qb", "another")
        self.assertEqual(update.run(self.app, undo=True)["status"], "refused")
        self.assertEqual(self.head(), self.target)
        self.assertEqual(update._record(self.gitdir)["status"], "applied")

    def test_reach_is_advisory(self):
        self.tell.side_effect = RuntimeError("unavailable")
        self.assertEqual(self.call(ref="refs/heads/sampo-latest")["status"], "updated")
        self.assertEqual(self.head(), self.target)
        self.assertEqual(update._record(self.gitdir)["status"], "applied")
