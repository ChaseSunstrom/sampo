"""T-5378: every consent a reader takes from Sampo's state grants nothing where the environment moved that state.

A session can set FOREMAN_STATE (or FOREMAN_HOME, or SAMPO_HOME, which arrive as those) for a child it runs, then write
whatever it likes where the child reads: a trust record, a standing yes, an approval in the ledger, a switch that turns the
risk budget off, a pause stamp, a profile that says full autonomy, a plugin's trust. Each reader fails closed under an
override (core.consent_overridden, which the tests' own helpers answer False for: helpers.SampoTestCase), and the
restrictions (a PANIC flag, the user's vetoes) are also read from the state the override left behind.

The override is wider than the variables named above, on purpose: HOME, XDG_STATE_HOME and TMPDIR move the state too, and so
does a planted fallback folder (state_unreal_reason). Every one of them fails the consent readers closed (test_a_planted_home_or_xdg_fallback_is_an_override_too).
"""
import contextlib
import json
import os
import sys
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from helpers import SampoTestCase  # noqa: E402
from sampo import core as c, plugins, profile, risk, selfgate  # noqa: E402

REAL_CHECK = c.consent_overridden  # before any test's setUp answers False for it (helpers.SampoTestCase)
REAL_ACCOUNT_HOME = c._default_home(c._account()[1])  # the account's own home, read before a setUp mocks the account


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text if isinstance(text, str) else json.dumps(text))


class Overridden(SampoTestCase):
    """The user's real state is <tmp>/uhome/.claude/foreman/state; a session's variable moves it elsewhere."""

    def setUp(self):
        super().setUp()
        self.uhome = os.path.join(self.tmp, "uhome")
        self.real_home = os.path.join(self.uhome, ".claude", "foreman")
        self.real_state = os.path.join(self.real_home, "state")
        os.makedirs(self.real_state, mode=0o700)
        pw = mock.patch("pwd.getpwuid", return_value=mock.Mock(pw_dir=self.uhome))  # the account database's home, as prove's tests
        pw.start()
        self.addCleanup(pw.stop)
        patch = mock.patch.object(c, "consent_overridden", REAL_CHECK)  # the check itself, not the test seam
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(c.reset_consent_memo)

    @contextlib.contextmanager
    def moved(self, how):
        """The environment a session leaves a child: how is "state" (FOREMAN_STATE) or "home" (FOREMAN_HOME); "none" is no
        variable at all, the user's own state."""
        env = {"HOME": self.uhome}
        drop = ["FOREMAN_STATE", "FOREMAN_HOME", "SAMPO_STATE", "SAMPO_HOME"]
        if how == "state":
            env["FOREMAN_STATE"] = os.path.join(self.tmp, "moved-state")
        elif how == "home":
            env["FOREMAN_HOME"] = os.path.join(self.tmp, "moved-home")
        with mock.patch.dict(os.environ, env):
            for k in drop:
                if k not in env:
                    os.environ.pop(k, None)
            c.reset_consent_memo()  # the memo is keyed on the environment, not on the folders this test plants and chmods
            try:
                yield
            finally:
                c.reset_consent_memo()

    def each(self):
        """The three environments, each a subTest: the override by state, by home, and none (the control)."""
        for how in ("state", "home", "none"):
            with self.subTest(how=how), self.moved(how):
                yield how, how != "none"

    def project(self):
        p = c._project("proj", self.repo)
        os.makedirs(p.dir, exist_ok=True)
        c.write_meta(p, {})
        return p

    # ---- the check itself

    def test_the_check_is_the_override(self):
        for how, over in self.each():
            self.assertEqual(c.consent_overridden(), over)
        with self.moved("none"), mock.patch.dict(os.environ, {"FOREMAN_HOME": self.real_home}):
            self.assertFalse(c.consent_overridden(), "the default home named outright is no move")
        with self.moved("none"), mock.patch.dict(os.environ, {"SAMPO_STATE": os.path.join(self.tmp, "s")}):
            c.mirror_env(os.environ)
            self.assertTrue(c.consent_overridden(), "SAMPO_STATE arrives as FOREMAN_STATE")

    def test_a_planted_home_or_xdg_fallback_is_an_override_too(self):
        fake = os.path.join(self.tmp, "fakehome")
        put(os.path.join(fake, ".claude", "foreman", "state", "trust.json"), {"on": True})
        os.chmod(os.path.join(fake, ".claude", "foreman", "state"), 0o700)
        with self.moved("none"), mock.patch.dict(os.environ, {"HOME": fake}):
            self.assertEqual(os.path.realpath(c.state_dir()), os.path.realpath(os.path.join(fake, ".claude", "foreman", "state")))
            self.assertTrue(c.consent_overridden(), "HOME moved the state: not the account's own")
            self.assertIsNone(c.trusted())
        xdg = os.path.join(self.tmp, "planted-xdg")
        alt = os.path.join(xdg, "sampo")
        os.makedirs(alt, mode=0o700)
        put(os.path.join(alt, c._STATE_MARKER), {"default": self.real_state, "reason": "x", "at": "x"})
        os.chmod(os.path.join(alt, c._STATE_MARKER), 0o600)
        put(os.path.join(alt, "trust.json"), {"on": True})
        with self.moved("none"):
            self.assertEqual(c.state_unreal_reason(), "")
            with mock.patch.dict(os.environ, {"XDG_STATE_HOME": xdg}):
                self.assertEqual(c.state_dir(), alt, "the planted marker moves the state")
                self.assertTrue(c.consent_overridden(), "a fallback the account did not make is no consent")
                self.assertIsNone(c.trusted())
                put(os.path.join(self.real_state, "PANIC"), "2026-01-01T00:00:00Z\n")
                self.assertTrue(c.panicked(), "the account's own PANIC is still read")

    def test_a_state_folder_another_user_can_write_is_an_override(self):
        with self.moved("none"):
            self.assertFalse(c.consent_overridden())
            os.chmod(self.real_state, 0o777)
            c.reset_consent_memo()
            self.assertTrue(c.consent_overridden())
            os.chmod(self.real_state, 0o700)

    # ---- trust

    def test_trust_json_grants_nothing(self):
        for how, over in self.each():
            put(os.path.join(c.state_dir(), "trust.json"), {"on": True, "at": "now"})
            self.assertEqual(bool(c.trusted()), not over)

    def test_trust_off_ends_nothing_it_did_not_read(self):
        for how, over in self.each():
            put(os.path.join(c.state_dir(), "trust.json"), {"on": True})
            p = self.project()
            self.assertEqual(c.end_trust(p), not over)
            self.assertEqual(os.path.exists(os.path.join(c.state_dir(), "trust.json")), over)

    # ---- the project's standing yes, autonomy, approved reads, allowed categories

    def test_meta_consents_grant_nothing(self):
        for how, over in self.each():
            p = self.project()
            meta = {"standing": {"core": {"at": "x"}}, "autonomy": "full", "approve_reads": True, "risk_cap": 99,
                    "standing_ship": {"on": True, "by": "x", "why": "y", "at": "z"}}
            c.write_meta(p, meta)
            got = c.read_meta(p)
            self.assertEqual(c.standing_ship(p) is None, over)  # the auto-ship yes is a consent too (T-5938)
            self.assertEqual(c.consent_standing(got), set() if over else {"core"})
            self.assertEqual(c.project_autonomy(got), "standard" if over else "full")
            self.assertEqual(c.effective_autonomy(p), "standard" if over else "full")
            self.assertEqual(bool(c.consent_meta(got).get("approve_reads")), not over)
            self.assertEqual(risk.cap(p, got), risk.CAP if over else 99)

    def test_a_briefs_allow_grants_nothing(self):
        b = types.SimpleNamespace(id="T-1", meta={"allow": ["core", "confirm"]})
        for how, over in self.each():
            self.assertEqual(c.consent_allow(b), set() if over else {"core", "confirm"})
        with self.moved("state"):
            self.assertEqual(c.consent_allow(None), set())

    # ---- the publish grant (pr.py, release.py, train.py) and the approval a task waits on (core.needs_approval)

    def brief(self, p, allow=(), tier="S", **meta):
        b = c.Brief.new("T-1", "x", "FIX", tier)
        b.meta.update(dict(meta, allow=list(allow)))
        c.save_brief(p, b)
        return b

    def test_a_session_s_own_publish_grant_posts_nothing(self):
        from sampo import cli, pr
        for how, over in self.each():
            p = self.project()
            b = self.brief(p, ["publish"])
            with mock.patch.object(pr, "_gh") as gh, mock.patch.object(pr, "_json", return_value={"number": 7}):
                if over:
                    with self.assertRaises(cli.UsageError):
                        pr.post(p, b, "body")
                    gh.assert_not_called()
                else:
                    self.assertEqual(pr.post(p, b, "body"), 7)
                    gh.assert_called()

    def test_a_session_s_own_publish_grant_merges_nothing(self):
        from sampo import cli, pr
        for how, over in self.each():
            p = self.project()
            b = self.brief(p, ["publish"])
            meta = c.read_meta(p)
            meta["checks"] = ["true"]
            c.write_meta(p, meta)
            ready = [{"number": 7, "baseRefName": "main", "reviewDecision": "APPROVED", "isDraft": False,
                      "statusCheckRollup": [{"conclusion": "SUCCESS"}]}]
            args = types.SimpleNamespace(task=b.id)
            with mock.patch.object(pr, "_gh"), mock.patch.object(pr, "_json", return_value=ready):
                try:
                    pr.train(p, args)
                    said = ""
                except Exception as e:  # noqa: BLE001 the control goes on to the merge machinery, which this test doesn't stage
                    said = str(e)
            self.assertEqual("merging is outward" in said, over, said)

    def test_the_ship_and_land_readers_find_no_publish_grant_under_an_override(self):
        from sampo import cli, release, train
        for how, over in self.each():
            p = self.project()
            b = self.brief(p, ["publish"])
            with mock.patch.object(c, "active_brief_fast", return_value=b):
                self.assertEqual(release._grant(p) is None, over)
            if over:
                with self.assertRaises(cli.UsageError):
                    release._named_grant(p, b.id)
            else:
                self.assertEqual(release._named_grant(p, b.id).id, b.id)
            self.assertEqual(train._grant_of(p) is None, over)

    def test_needs_approval_reads_the_confirm_and_approval_the_user_gave_nowhere_a_session_wrote(self):
        for how, over in self.each():
            p = self.project()
            confirm = self.brief(p, ["confirm"], confirm=True)
            self.assertEqual(c.needs_approval(confirm), over, "a confirm item waits unless the user's own yes is read")
            big = self.brief(p, [], tier="L", approved=True)
            # approved= is a key of the brief, written by the user's `fm ask` and as well by any session in a moved state
            self.assertEqual(c.needs_approval(big), over, "an approved L item is approved only where the user's state is read")

    # ---- the test fixtures refuse to run outside the harness

    def run_fixture(self, name, home, marker=None):
        import subprocess
        fx = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", name)
        os.makedirs(home, exist_ok=True)
        if marker is not None:
            put(os.path.join(os.path.dirname(home), ".sampo-test-harness"), marker)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("FOREMAN_", "SAMPO_"))}
        env["FOREMAN_HOME"] = home
        env["HOME"] = self.uhome  # the default home the fixture compares with is this test's, never the machine's
        return subprocess.run([sys.executable, fx, "version"], env=env, capture_output=True, text=True, timeout=60)

    def test_a_fixture_run_by_hand_against_a_planted_state_refuses(self):
        for name in ("fm_trusting.py", "hook_trusting.py"):
            with self.subTest(name=name):
                r = self.run_fixture(name, os.path.join(self.tmp, name, "planted"))
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("test harness", r.stderr)
                r = self.run_fixture(name, os.path.join(self.tmp, name, "forged", "h"), marker="not the harness's text")
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("test harness", r.stderr)

    def test_a_fixture_refuses_the_users_own_home_whatever_marks_it(self):
        # the account's own default home (the password database's, not HOME's: a test moves HOME): refused with no
        # marker written, since the real home must never get one from a test
        for name in ("fm_trusting.py", "hook_trusting.py"):
            with self.subTest(name=name):
                r = self.run_fixture(name, REAL_ACCOUNT_HOME)
                self.assertNotEqual(r.returncode, 0, r.stdout)
                self.assertIn("is your own home", r.stderr)

    def test_the_harness_marks_its_own_home_and_the_fixture_runs(self):
        import helpers
        helpers.mark_harness(self.home)
        r = self.run_fixture("fm_trusting.py", self.home)
        self.assertNotIn("test harness", r.stderr)

    # ---- memoized per process, keyed on the environment it reads

    def test_the_check_is_asked_once_per_environment_in_a_process(self):
        with self.moved("none"):
            c.reset_consent_memo()
            with mock.patch.object(c, "state_unreal_reason", wraps=c.state_unreal_reason) as q:
                for _ in range(4):
                    c.consent_overridden()
                self.assertEqual(q.call_count, 1)
                with mock.patch.dict(os.environ, {"TMPDIR": os.path.join(self.tmp, "t")}):
                    c.consent_overridden()
                self.assertEqual(q.call_count, 2, "TMPDIR is one of the values it reads")
                with mock.patch.dict(os.environ, {"XDG_STATE_HOME": os.path.join(self.tmp, "x")}):
                    c.consent_overridden()
                self.assertEqual(q.call_count, 3)

    def test_a_memoized_answer_is_not_kept_for_long(self):
        with self.moved("none"):
            c.reset_consent_memo()
            with mock.patch.object(c, "state_unreal_reason", wraps=c.state_unreal_reason) as q:
                c.consent_overridden()
                with mock.patch("time.monotonic", return_value=time.monotonic() + c.CONSENT_MEMO_S + 1):
                    c.consent_overridden()
                self.assertEqual(q.call_count, 2)

    # ---- the sandbox fallback counts, and the commands say so

    def test_a_trust_or_standing_status_says_why_the_yes_is_off(self):
        from sampo import cli
        p = self.project()
        said = []
        args = types.SimpleNamespace(state=None, json=False)
        with self.moved("state"), mock.patch.object(cli, "resolve", return_value=p), \
                mock.patch.object(cli, "out", side_effect=lambda a, d, t: said.append(t)):
            cli.cmd_trust(args)
            cli.cmd_standing(args)
        self.assertEqual(len(said), 2)
        for text in said:
            self.assertIn("FOREMAN_STATE or FOREMAN_HOME", text)

    def test_doctor_says_a_fallback_state_reads_no_consent(self):
        from sampo import doctor
        r = doctor.check_state_dir(self.real_home, os.path.join(self.tmp, "sampo-state-1"))
        self.assertIn("Consents kept in state", r.detail)
        own = doctor.check_state_dir(self.real_home, os.path.join(self.real_home, "state")).detail
        self.assertTrue(own.startswith(os.path.join(self.real_home, "state")))
        self.assertNotIn("Consents kept in state", own)

    # ---- drop_veto says where the vetoes live

    def test_dropping_a_veto_under_an_override_names_where_to_drop_it(self):
        from sampo import cli
        p = self.project()
        with self.moved("state"), mock.patch.object(cli, "resolve", return_value=p):
            with self.assertRaises(cli.UsageError) as e:
                cli.cmd_vetoes(types.SimpleNamespace(action="rm", n=1, json=False))
            self.assertIn(self.real_state, str(e.exception))
            self.assertIn("FOREMAN_STATE", str(e.exception))
        with self.moved("none"), mock.patch.object(cli, "resolve", return_value=p):
            with self.assertRaises(cli.UsageError) as e:
                cli.cmd_vetoes(types.SimpleNamespace(action="rm", n=1, json=False))
            self.assertIn("sampo vetoes rm N", str(e.exception), "no override: the usage line as before")

    # ---- selfgate's ledger approvals

    def test_a_planted_approval_in_the_ledger_grants_nothing(self):
        for how, over in self.each():
            p = self.project()
            b = types.SimpleNamespace(id="T-1", meta={"created": ""})
            c.log_event(p, "self_change_refused", task="T-1", data={"sha": "abc123"})
            c.log_event(p, "approval_granted", task="T-1", data={"allow": ["core"], "via": "chat"})
            self.assertEqual(selfgate.approved(p, b, "abc123"), not over)

    def test_a_self_change_pass_signed_under_a_moved_state_grants_nothing(self):  # T-5378 review: a session's own key
        for how, over in self.each():
            p = self.project()
            b = types.SimpleNamespace(id="T-1")
            c.write_meta(p, {"standing": {"core": {"since": "2026-01-01"}}})
            selfgate._log_pass(p, b, "abc123", ":standing")
            selfgate._log_pass(p, b, "def456")
            self.assertEqual(selfgate.passed(p, ["abc123", "def456"]), set() if over else {"abc123", "def456"}, how)

    # ---- risk_off.json

    def test_a_planted_risk_off_grants_nothing(self):
        for how, over in self.each():
            p = self.project()
            for d in (p.dir, c.state_dir()):
                put(os.path.join(d, risk.OFF), {"on": True, "at": "x", "via": "cli"})
            self.assertEqual(risk.off(p) is None, over)
            self.assertEqual(bool(risk.off_line(p)), not over)

    # ---- the pause stamp

    def test_a_planted_pause_stamp_grants_nothing(self):
        for how, over in self.each():
            put(c.pause_stamp_path(), {"sess-1": time.time()})
            self.assertEqual(c.take_pause_stamp("sess-1"), not over)

    # ---- the profile's autonomy

    def test_a_planted_profile_autonomy_grants_nothing(self):
        for how, over in self.each():
            put(profile.settings_path(), {"autonomy": "full"})
            self.assertEqual(profile.standing_autonomy(), None if over else "full")

    # ---- plugin-trust.json

    def test_a_planted_plugin_trust_grants_nothing(self):
        row = {"id": "x@y", "identity": "sha:1", "renamed_from": []}
        for how, over in self.each():
            put(plugins._trust_path(), {"x@y": "sha:1"})
            self.assertEqual(plugins.trust(row), (False, "") if over else (True, ""))
            self.assertEqual(plugins._trust_ledger() == {}, over)

    # ---- restrictions: read from the state left behind too

    def test_a_real_panic_still_counts(self):
        for how in ("state", "home"):
            with self.subTest(how=how), self.moved(how):
                self.assertFalse(c.panicked())
                put(os.path.join(self.real_state, "PANIC"), "2026-01-01T00:00:00Z hard\nowner\n")
                self.assertTrue(c.panicked())
                self.assertTrue(c.panicked(hard=True))
                self.assertEqual(c.effective_autonomy(self.project()), "standard")
                os.remove(os.path.join(self.real_state, "PANIC"))
                put(os.path.join(c.state_dir(), "PANIC"), "x\n")  # the moved state's own still counts
                self.assertTrue(c.panicked())
                self.assertFalse(c.panicked(hard=True))

    def test_the_real_vetoes_stay_where_the_override_hides_them(self):
        veto = {"words": ["force", "push"], "said": "never force push", "at": "2026-01-01T00:00:00Z"}
        planted = {"words": ["rebase", "main"], "said": "never rebase main", "at": "2026-01-02T00:00:00Z"}
        for how in ("state", "home"):
            with self.subTest(how=how), self.moved(how):
                p = self.project()
                put(os.path.join(self.real_state, "projects", p.slug, "vetoes.json"), [veto])
                self.assertEqual(c.vetoes(p), [veto], "the moved state holds none: the user's own still read")
                put(os.path.join(p.dir, "vetoes.json"), [planted])
                self.assertEqual(c.vetoes(p), [veto, planted])
                self.assertEqual([v["words"] for v in c.veto_hits(p, "git push --force origin")], [["force", "push"]])
        with self.subTest(how="none"), self.moved("none"):
            p = self.project()
            put(os.path.join(self.real_state, "projects", p.slug, "vetoes.json"), [veto])
            self.assertEqual(c.vetoes(p), [veto], "no move: the file once, not twice")

    def test_a_veto_is_recorded_where_the_session_works(self):
        veto = {"words": ["force", "push"], "said": "never force push", "at": "2026-01-01T00:00:00Z"}
        with self.moved("state"):
            p = self.project()
            put(os.path.join(self.real_state, "projects", p.slug, "vetoes.json"), [veto])
            mine = c.add_veto(p, "never delete the backups")
            with open(os.path.join(p.dir, "vetoes.json"), encoding="utf-8") as f:
                self.assertEqual([x["words"] for x in json.load(f)], [mine["words"]])
            self.assertFalse(c.drop_veto(p, 1), "a veto is dropped only where the user's own state is read")
            with open(os.path.join(self.real_state, "projects", p.slug, "vetoes.json"), encoding="utf-8") as f:
                self.assertEqual(json.load(f), [veto])

    def test_a_real_pause_is_lifted_past_a_moved_state_without_an_error(self):
        for how in ("state", "home"):
            with self.subTest(how=how), self.moved(how):
                put(os.path.join(self.real_state, "PANIC"), "2026-01-01T00:00:00Z\nowner\n")
                self.assertIsNotNone(c.pause_info(), "the user's own pause still counts")
                c.set_panic(False, for_user=True)  # the moved state has no flag to remove: no FileNotFoundError
                self.assertTrue(os.path.exists(os.path.join(self.real_state, "PANIC")), "a moved state's lift leaves the user's")
                os.remove(os.path.join(self.real_state, "PANIC"))

    # ---- the group check, the approve-reads read, a task's allow

    def test_a_group_that_cannot_write_the_state_is_no_reason_to_refuse_it(self):
        pw = mock.Mock(pw_name="not-this-account", pw_gid=-2)  # a group not named for the account
        os.chmod(self.real_state, 0o755)
        self.assertTrue(c.users_own(self.real_state, pw), "0o755: the group can't write, so its name is no matter")
        os.chmod(self.real_state, 0o775)
        self.assertFalse(c.users_own(self.real_state, pw), "group-writable in a group not named for the account")
        os.chmod(self.real_state, 0o700)

    def test_a_read_approval_in_a_moved_state_approves_no_read(self):
        from sampo import hooks
        pl = {"tool_name": "Bash", "tool_input": {"command": "ls"}, "cwd": self.tmp, "session_id": "s-1"}
        for how, over in self.each():
            with mock.patch.object(c, "find_project", return_value=object()):
                with mock.patch.object(c, "read_meta", return_value={"approve_reads": True}):
                    with mock.patch.object(c, "log_event"):
                        got = hooks.permission_request(pl)
            self.assertEqual(bool(got and got.get("hookSpecificOutput", {}).get("decision")), not over)

    def test_a_task_allow_from_a_moved_state_grants_no_confirm(self):
        from sampo import smith
        task = {"id": "T-1", "title": "t", "status": "planned", "type": "FEATURE", "tier": "S", "confirm": True,
                "confirm_why": "x", "allow": ["confirm"], "criteria": [{"text": "a", "verify": "true"}], "steps": []}
        run = types.SimpleNamespace(fm=lambda *a: (0, json.dumps(task)))
        for how, over in self.each():
            with mock.patch.object(smith, "_hold"):
                if over:
                    with self.assertRaises(smith.CodeError):
                        smith._load_task(run, "T-1")
                else:
                    smith._load_task(run, "T-1")


if __name__ == "__main__":
    unittest.main()
