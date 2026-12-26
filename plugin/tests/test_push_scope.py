"""T-4521: a push GitHub refuses because the token has no workflow scope is the user's line, not a bare git error. kith's CI
workflow could not be pushed, the session moved it to a local branch and went on, and the user heard about it only in
passing. release.scope_line names the refusal as a 'needs you' line with the one login command; any other refusal stays
the plain git error."""
import shutil
import tempfile
import types
import unittest
from unittest import mock

from test_hooks import HookCase  # sets plugin/lib on sys.path before the sampo imports below
import helpers  # noqa: F401  T-8434: puts the lib folder on sys.path before sampo imports, so the module runs alone
from sampo import cli, release
from sampo import core as c

GITHUB_SCOPE = (" ! [remote rejected] HEAD -> main (refusing to allow a Personal Access Token to create or update workflow "
                "`.github/workflows/ci.yml` without `workflow` scope)")
GITHUB_SCOPE_OLD = "refusing to allow an OAuth App to create or update workflow `ci.yml` without `workflow` scope"


def project(case):
    """A stub project with a state folder of its own: the ship stage keeps the day's risk count there."""
    d = tempfile.mkdtemp()
    case.addCleanup(shutil.rmtree, d, ignore_errors=True)
    return types.SimpleNamespace(root=".", dir=d, slug="x")


class PushRefused(unittest.TestCase):
    """T-4521: _push_main itself raises the 'needs you' line for a missing scope and records the refused push. read_meta
    gives a project with no stage rules: _push_main asks the ship stage first, and that reads the project's meta."""

    def refuse(self, tid):
        p = project(self)
        brief = types.SimpleNamespace(id="T-1", meta={}, append_log=lambda text: None)
        with mock.patch.object(release, "_spend"), \
                mock.patch.object(release, "_git", side_effect=Exception(GITHUB_SCOPE)), \
                mock.patch.object(release.c, "read_meta", return_value={}), \
                mock.patch.object(release, "_push_landed", return_value=False), \
                mock.patch.object(release.c, "lock"), \
                mock.patch.object(release.c, "find_brief", return_value=brief), \
                mock.patch.object(release.c, "save_brief"), \
                mock.patch.object(release.c, "log_event") as log, \
                mock.patch.object(release.c, "update_meta"):
            with self.assertRaises(cli.UsageError) as got:
                release._push_main(p, tid, "abc", "origin", "me")
        return str(got.exception), log

    def test_a_refused_push_raises_the_needs_you_line_and_records_the_refusal(self):
        text, log = self.refuse("T-1")
        self.assertTrue(text.startswith("needs you:"), text)
        self.assertIn("gh auth refresh -h github.com -s workflow", text)
        self.assertEqual(log.call_args[0][1], "push_refused")

    def test_the_standing_ship_path_raises_the_needs_you_line_too(self):
        text, _ = self.refuse(release.c.STANDING_SHIP)
        self.assertTrue(text.startswith("needs you:"), text)


class ShipHold(unittest.TestCase):
    """T-10554: the project's ship stage holds the push, before the grant is spent and before git runs."""

    def test_a_ship_stage_that_is_off_refuses_the_push_before_anything_is_spent(self):
        p = project(self)
        with mock.patch.object(release.c, "read_meta", return_value={"stages": {"ship": {"mode": "off"}}}), \
                mock.patch.object(release.c, "find_brief", return_value=None), \
                mock.patch.object(release, "_spend") as spend, mock.patch.object(release, "_git") as git:
            with self.assertRaises((cli.UsageError, c.PolicyError)) as got:
                release._push_main(p, release.c.STANDING_SHIP, "abc", "origin", "me")
        self.assertIn("the ship stage is off", str(got.exception))
        spend.assert_not_called()
        git.assert_not_called()


class PushHeld(unittest.TestCase):
    """T-6756: a refused push is an open concern in the meta until a push lands: it is written there on refusal and
    cleared by the push that lands, so the 'needs you' line is held on every surface, not raised once."""

    def test_a_refused_push_is_held_in_the_meta_with_its_sha_and_need(self):
        p = project(self)
        with mock.patch.object(release, "_spend"), \
                mock.patch.object(release, "_git", side_effect=Exception(GITHUB_SCOPE)), \
                mock.patch.object(release.c, "read_meta", return_value={}), \
                mock.patch.object(release, "_push_landed", return_value=False), \
                mock.patch.object(release.c, "lock"), \
                mock.patch.object(release.c, "find_brief", return_value=types.SimpleNamespace(
                    id="T-1", meta={}, append_log=lambda text: None)), \
                mock.patch.object(release.c, "save_brief"), \
                mock.patch.object(release.c, "log_event"), \
                mock.patch.object(release.c, "update_meta") as upd:
            with self.assertRaises(cli.UsageError):
                release._push_main(p, "T-1", "abc", "origin", "me")
        self.assertEqual(upd.call_args.kwargs["push_refused"]["sha"], "abc")
        self.assertIn("workflow scope", upd.call_args.kwargs["push_refused"]["need"])

    def test_a_push_that_lands_clears_the_held_refusal(self):
        p = project(self)
        with mock.patch.object(release, "_spend"), \
                mock.patch.object(release, "_git", return_value=None), \
                mock.patch.object(release.c, "read_meta", return_value={"push_refused": {"sha": "abc"}}), \
                mock.patch.object(release.c, "update_meta") as upd:
            release._push_main(p, "T-1", "abc", "origin", "me")
        self.assertIsNone(upd.call_args.kwargs["push_refused"])


    def test_a_push_of_an_unrelated_commit_keeps_the_held_refusal(self):
        """T-6756 review: a push that lands some other sha does not close the refusal held for abc."""
        p = project(self)
        with mock.patch.object(release, "_spend"), \
                mock.patch.object(release, "_git", return_value=None), \
                mock.patch.object(release.c, "read_meta", return_value={"push_refused": {"sha": "abc"}}), \
                mock.patch.object(release.c, "_git", return_value=types.SimpleNamespace(returncode=1)), \
                mock.patch.object(release.c, "update_meta") as upd:
            release._push_main(p, "T-1", "xyz", "origin", "me")
        upd.assert_not_called()

    def test_a_push_of_a_later_commit_built_on_the_refused_sha_closes_it(self):
        p = project(self)
        with mock.patch.object(release, "_spend"), \
                mock.patch.object(release, "_git", return_value=None), \
                mock.patch.object(release.c, "read_meta", return_value={"push_refused": {"sha": "abc"}}), \
                mock.patch.object(release.c, "_git", return_value=types.SimpleNamespace(returncode=0)), \
                mock.patch.object(release.c, "update_meta") as upd:
            release._push_main(p, "T-1", "xyz", "origin", "me")
        self.assertIsNone(upd.call_args.kwargs["push_refused"])

    def test_a_held_record_that_cannot_be_written_still_raises_the_line(self):
        """T-6756 review: a busy ledger must not hide the needs-you line behind a lock timeout."""
        p = project(self)
        with mock.patch.object(release, "_spend"), \
                mock.patch.object(release, "_git", side_effect=Exception(GITHUB_SCOPE)), \
                mock.patch.object(release.c, "read_meta", return_value={}), \
                mock.patch.object(release, "_push_landed", return_value=False), \
                mock.patch.object(release.c, "lock"), \
                mock.patch.object(release.c, "find_brief", return_value=types.SimpleNamespace(
                    id="T-1", meta={}, append_log=lambda text: None)), \
                mock.patch.object(release.c, "save_brief"), \
                mock.patch.object(release.c, "log_event"), \
                mock.patch.object(release.c, "update_meta", side_effect=release.c.LockTimeout("busy")):
            with self.assertRaises(cli.UsageError) as got:
                release._push_main(p, "T-1", "abc", "origin", "me")
        self.assertTrue(str(got.exception).startswith("needs you:"))


class HeldLine(HookCase):
    """T-6756: a refused push's line is on the state every status surface reads, until a push that carries it lands."""

    def test_the_held_line_is_in_the_state_and_the_statusline_until_cleared(self):
        self.fm("init")
        p = self.project()
        c.update_meta(p, push_refused={"sha": "abc", "need": "needs you: run the login once", "task": "T-1", "at": "x"})
        st = c.state_dict(p)
        self.assertEqual(st["push_held"], "needs you: run the login once")
        self.assertIn("needs you: run the login once", c.render_state(st))
        self.assertIn("push refused", c.progress_line(st, 200))
        c.update_meta(p, push_refused=None)
        self.assertIsNone(c.state_dict(p)["push_held"])


class ScopeLine(unittest.TestCase):
    def test_a_missing_workflow_scope_is_a_needs_you_line_with_the_login_command(self):
        line = release.scope_line(GITHUB_SCOPE)
        self.assertIsNotNone(line)
        self.assertTrue(line.startswith("needs you:"), line)
        self.assertIn("gh auth refresh -h github.com -s workflow", line)
        self.assertIn("nothing landed", line)

    def test_an_oauth_app_refusal_is_named_the_same_way(self):
        self.assertIsNotNone(release.scope_line(GITHUB_SCOPE_OLD))

    def test_any_other_refusal_is_not_a_scope_line(self):
        self.assertIsNone(release.scope_line(" ! [rejected] HEAD -> main (non-fast-forward)"))
        self.assertIsNone(release.scope_line("fatal: could not read Username for 'https://github.com'"))
        self.assertIsNone(release.scope_line(""))
        self.assertIsNone(release.scope_line(None))
