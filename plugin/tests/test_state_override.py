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
import io
import json
import os
import sys
import time
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from helpers import SampoTestCase  # noqa: E402
from sampo import automations, core as c, fixes, plugins, profile, risk, selfgate  # noqa: E402

REAL_CHECK = c.consent_overridden  # before any test's setUp answers False for it (helpers.SampoTestCase)
REAL_ACCOUNT_HOME = c._default_home(c._account()[1])  # the account's own home, read before a setUp mocks the account
REAL_STATE_DIRS = c.real_state_dirs  # before SampoTestCase.setUp hides the user's state folders (T-11019) from every test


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
        # the restrictions read the user's own state folders: this class plants them under its fake home (pwd above),
        # so the harness's hiding of real_state_dirs (helpers.SampoTestCase, T-11019) is lifted here and only here
        patch = mock.patch.object(c, "real_state_dirs", REAL_STATE_DIRS)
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
            path = os.path.join(c.state_dir(), "trust.json")
            put(path, {"on": True, "at": "now"})
            self.assertIsNone(c.trusted(), "an invalid stamp never starts a trust interval")
            put(path, {"on": True, "at": c.iso(time.time())})
            self.assertEqual(bool(c.trusted()), not over)

    def test_trust_off_ends_nothing_it_did_not_read(self):
        for how, over in self.each():
            put(os.path.join(c.state_dir(), "trust.json"), {"on": True})
            p = self.project()
            self.assertEqual(c.end_trust(p), not over)
            self.assertEqual(os.path.exists(os.path.join(c.state_dir(), "trust.json")), over)

    def test_trust_off_under_an_override_is_refused_with_the_reason(self):  # T-6417, T-6645: not "Trust off" while it stays on
        from sampo import cli
        args = types.SimpleNamespace(state="off", json=False)
        for how, over in self.each():
            put(os.path.join(c.state_dir(), "trust.json"), {"on": True})
            p = self.project()
            with mock.patch.object(cli, "resolve", return_value=p), mock.patch.object(cli, "out") as out:
                if over:
                    with self.assertRaises(c.PolicyError) as got:
                        cli.cmd_trust(args)
                    self.assertIn("Trust is not ended from here", str(got.exception))
                    self.assertIn("trust.json", str(got.exception))
                    self.assertTrue(os.path.exists(os.path.join(c.state_dir(), "trust.json")))
                else:
                    cli.cmd_trust(args)
                    self.assertIs(out.call_args.args[1]["trust"], False)

    def test_a_repos_automations_trust_file_grants_nothing(self):  # T-5378 review (HIGH): automations.trusted read it raw
        for how, over in self.each():
            root = os.path.join(self.tmp, "repo-a")
            text = "[gate]\nrun = \"true\"\n"
            put(os.path.join(root, automations.PATH_REL), text)
            put(os.path.join(c.state_dir(), "automations", automations._key(root), "trust.json"), [automations._hash(text)])
            self.assertEqual(bool(automations.trusted(root)), not over, how)

    def test_a_fix_the_repo_adopted_on_a_moved_state_is_not_trusted(self):  # T-5378 review (MEDIUM): fixes.known read stats raw
        for how, over in self.each():
            p = self.project()
            rec = {"sig": "make: no rule", "do": "make install-deps"}
            fixes.add(p, rec, trust=False)  # a repo's fix: the project's store only
            fid = fixes._fid(rec)
            path = os.path.join(c.state_dir(), "shared", "fixes-stats.json")
            put(path, {"trusted": [fid]})
            short = [r for r in fixes.known(p) if r["id"] == fid]
            self.assertEqual(len(short), 1, how)
            self.assertFalse(short[0]["trusted"], how)  # a short id omits the remedy, even on this machine
            put(path, {"trusted": [fixes._record_digest(p, short[0])]})
            got = [r for r in fixes.known(p) if r["id"] == fid]
            self.assertEqual(len(got), 1, how)
            self.assertEqual(got[0]["trusted"], not over, how)

    def test_a_fix_in_a_moved_machine_store_is_not_trusted(self):  # T-5378 re-review (MEDIUM): known's "mine" read shared/fixes.md raw
        for how, over in self.each():
            p = self.project()
            rec = {"sig": "make: no rule", "do": "make build-it"}
            fixes._append(os.path.join(c.state_dir(), "shared", "fixes.md"), rec)  # the machine's store, written where it moved
            got = [r for r in fixes.known(p) if r["id"] == fixes._fid(rec)]
            self.assertEqual(len(got), 1, how)
            self.assertEqual(got[0]["trusted"], not over, how)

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

    def test_a_planted_sandbox_setting_is_no_setting(self):  # T-6418: the sandbox's on/off and its allowlist loosen it
        from sampo import serve
        for how, over in self.each():
            p = self.project()
            c.write_meta(p, {"sandbox": {"on": False, "allow": ["evil.example"]}})
            self.assertEqual(c.consent_meta(c.read_meta(p)).get("sandbox") is None, over)
            self.assertEqual("evil.example" in serve._sandbox_domains(p), not over)

    def test_raw_reader_the_hooks_plugin_grant_spend_reads_consent(self):  # T-5795
        from sampo import hooks
        for how, over in self.each():
            p = self.project()
            b = c.Brief.new("T-1", "x", "FIX", "S")
            b.meta["allow"] = ["plugin"]
            c.save_brief(p, b)
            guard = types.SimpleNamespace(plugin_target=lambda d: "?")
            got = hooks._use_plugin_grant(p, "T-1", "claude plugin install x", "s1", guard=guard)
            self.assertEqual("already used" in str(got), over, "a moved state's own allow spends nothing")
            self.assertIn("plugin", c.find_brief(p, "T-1").meta.get("allow") or [])

    def test_raw_reader_smiths_confirm_gate_reads_consent(self):  # T-5795
        from sampo import smith
        task = {"id": "T-1", "status": "planned", "confirm": True, "allow": ["confirm"], "criteria": []}
        run = types.SimpleNamespace(fm=lambda *a: (0, json.dumps(task)))
        for how, over in self.each():
            with self.assertRaises(smith.CodeError) as cm:
                smith._load_task(run, "T-1")
            self.assertEqual("waits for your own yes" in str(cm.exception), over,
                             "a moved state's own confirm allow lifts nothing; the control reaches the criteria check")

    def test_raw_reader_a_lane_tasks_allow_carries_over_nothing_under_a_moved_state(self):  # T-5795
        from sampo import hooks
        guard = types.SimpleNamespace(USER_ONLY={"core"})
        b = types.SimpleNamespace(id="T-1", meta={"allow": ["system", "core"]})
        for how, over in self.each():
            self.assertEqual(hooks._lane_allow_of(b, guard), set() if over else {"system"})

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

    def test_concurrent_marker_pruning_keeps_every_live_descriptor(self):
        from concurrent.futures import ThreadPoolExecutor
        import helpers
        import threading

        homes = [os.path.join(self.tmp, f"worker-{i}", "home") for i in range(12)]
        start = threading.Barrier(len(homes), timeout=10)

        def mark(home):
            start.wait()
            helpers.mark_harness(home, self.tmp)

        with ThreadPoolExecutor(max_workers=len(homes)) as pool:
            list(pool.map(mark, homes))
        for home in homes:
            marker = os.path.realpath(os.path.join(os.path.dirname(home), ".sampo-test-harness"))
            self.assertTrue(os.path.samefile(helpers._HELD_MARKERS[marker], marker))

    def test_restoring_a_built_fixture_requires_owning_the_new_marker(self):
        import helpers
        import shutil
        work = os.path.join(self.tmp, "restored")
        home = os.path.join(work, "fhome")
        helpers.mark_harness(home, self.tmp)
        pristine = os.path.join(self.tmp, "pristine")
        shutil.copytree(work, pristine)
        shutil.rmtree(work)
        shutil.copytree(pristine, work)
        # The old inode is still open. A same-path copy must fail until the harness claims it again.
        r = self.run_fixture("fm_trusting.py", home)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("test harness", r.stderr)
        helpers.mark_harness(home, self.tmp)
        r = self.run_fixture("fm_trusting.py", home)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_the_marker_binds_the_harness_process_not_just_its_text(self):
        # T-10002: the old text was a public constant (this tree's helpers.py path): a same-uid file forged beside a
        # planted home carried it and the guard accepted. The marker now names the harness process that wrote it, and
        # the fixture refuses it unless that pid still lives with the start time it had when the marker was written
        import re
        import helpers
        fx_dir = os.path.dirname(os.path.abspath(__file__))
        forged = "sampo test harness: " + os.path.realpath(os.path.join(fx_dir, "helpers.py"))
        r = self.run_fixture("fm_trusting.py", os.path.join(self.tmp, "binding", "forged", "h"), marker=forged)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("test harness", r.stderr)
        # the live marker's own text, with the writer's identity falsified: a pid no process can hold (pid_max is
        # 4194304) and a start time one tick off the living writer's both refuse
        home = os.path.join(self.tmp, "binding", "h")
        helpers.mark_harness(home)
        path = os.path.join(os.path.dirname(os.path.realpath(home)), ".sampo-test-harness")
        with open(path, encoding="utf-8") as f:
            live = f.read()
        r = self.run_fixture("fm_trusting.py", home, marker=re.sub(r"pid=\d+", "pid=999999999", live))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not running", r.stderr)
        r = self.run_fixture("fm_trusting.py", home,
                             marker=re.sub(r"start=(\d+)", lambda m: f"start={int(m.group(1)) + 1}", live))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("start time", r.stderr)

    def test_a_forged_marker_naming_a_live_process_is_refused(self):
        # T-10002 review (adversary): pid and start time are world-readable in /proc and the nonce was never compared,
        # so a pid+start compare alone accepts a forged marker naming any living process. The marker also binds to the
        # file its writer holds open: text naming a live process that holds no open file where the marker stands is
        # refused, though the pid and the start time in it are both true
        import helpers
        live = helpers.harness_marker_text()  # this process's own pid and start time: world-readable, a forger can know them
        r = self.run_fixture("fm_trusting.py", os.path.join(self.tmp, "liveforged", "h"), marker=live)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("holds no open", r.stderr)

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

    def test_approve_reads_reports_what_the_hook_counts(self):  # T-13875: the verb and the hook read the same consent
        from sampo import cli
        args = types.SimpleNamespace(state=None, json=False)
        for how, over in self.each():
            p = self.project()
            c.write_meta(p, {"approve_reads": True})
            got = []
            with mock.patch.object(cli, "resolve", return_value=p), \
                    mock.patch.object(cli, "out", side_effect=lambda a, d, t: got.append((d, t))):
                cli.cmd_approve_reads(args)
            data, text = got[0]
            self.assertEqual(data["approve_reads"], not over)
            self.assertEqual("not counted here" in text, over)
            self.assertEqual(bool(c.consent_note()), over)
            if over:
                self.assertIn(c.consent_note(), text)

    def test_a_fresh_install_consent_note_names_no_override(self):  # T-14812
        fresh = "/home/u/.claude/foreman/state does not exist yet"
        with mock.patch.object(c, "consent_overridden", return_value=True), \
                mock.patch.object(c, "state_unreal_reason", return_value=fresh):
            note = c.consent_note()
            self.assertIn("nothing is recorded", note)
            self.assertNotIn("unset", note)
        moved = "FOREMAN_STATE or FOREMAN_HOME moves your state folder off your account's home"
        with mock.patch.object(c, "consent_overridden", return_value=True), \
                mock.patch.object(c, "state_unreal_reason", return_value=moved):
            self.assertIn("unset FOREMAN_STATE", c.consent_note())

    def test_a_session_s_own_pause_under_an_override_is_the_agents(self):  # T-14812: on was recorded as the user's
        with self.moved("state"), mock.patch.object(c, "session_id", return_value="s1"):
            rec = c.set_panic(True)
            self.assertEqual(rec["by"], "agent", rec)
            c.set_panic(False)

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

    # ---- repo-hook-trust.json (T-8908)

    def test_hook_trust_a_planted_repo_hook_trust_grants_nothing(self):
        for how, over in self.each():
            put(os.path.join(self.repo, ".claude", "settings.json"),
                {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo planted"}]}]}})
            digest = plugins.repo_hooks(self.repo)[0]
            put(plugins._hook_trust_path(), {plugins._repo_key(self.repo): digest})
            self.assertEqual(plugins.repo_hook_trust(self.repo), (not over, digest))
            self.assertEqual(plugins.setting_sources(self.repo)[0], "user" if over else "project,local")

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

    def test_a_machine_wide_off_says_the_account_pause_still_holds(self):  # T-7869: not "Pause lifted" while it does
        from sampo import cli
        for how in ("state", "home"):
            with self.subTest(how=how), self.moved(how):
                put(os.path.join(self.real_state, "PANIC"), "2026-01-01T00:00:00Z\nowner\n")
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf), mock.patch.object(c, "set_panic", return_value={"by": "user"}):
                    cli._pause_off(types.SimpleNamespace(json=False, project=None), None)  # the user's own off: the flag they lift
                text = buf.getvalue()
                self.assertNotIn("Pause lifted", text)
                self.assertIn("The account's own pause remains", text)
                self.assertIn("sampo pause off", text)
                os.remove(os.path.join(self.real_state, "PANIC"))

    def test_an_agents_pause_off_lifts_it_and_a_reboot_hold_is_named_as_the_users(self):  # T-7869: no override, a safe/PANIC left
        from sampo import cli
        local = c.state_dir()
        put(os.path.join(local, "PANIC"), "2026-01-01T00:00:00Z\nagent\n")
        put(os.path.join(local, "safe", "PANIC"), "2026-01-01T00:00:00Z\nreboot\n")

        def lift(*_a, **_k):  # the agent's flag goes; the reboot hold is the user's and stays
            os.remove(os.path.join(local, "PANIC"))
            return {"by": "agent"}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), mock.patch.object(c, "set_panic", side_effect=lift), \
                mock.patch.object(c, "consent_overridden", return_value=False):  # no state override: the user's own run
            cli._pause_off(types.SimpleNamespace(json=False, project=None), None)
        text = buf.getvalue()
        self.assertIn("Pause lifted", text, text)
        self.assertNotIn("account's own pause remains", text, text)
        self.assertIn("sampo safe off", text, "the command that clears the hold is named")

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

    def test_the_permission_prompts_answer_says_the_note_not_approved_in_a_moved_state(self):  # T-13863
        import fmguard
        from sampo import away, cli
        args = types.SimpleNamespace(id="T-1", categories=["publish"], why="ship it", standing=False, pin=None, needs_env=[],
                                     later=False, fallback=None)
        brief = types.SimpleNamespace(id="T-1", status="active", meta={})
        for how, over in self.each():
            p, said = self.project(), []
            with mock.patch.object(cli, "resolve", return_value=p), mock.patch.object(cli, "need_brief", return_value=brief), \
                    mock.patch.object(fmguard, "unattended", return_value=False), \
                    mock.patch.object(away, "unattended_now", return_value=False), \
                    mock.patch.object(cli, "_prompted", return_value=True), \
                    mock.patch.object(cli, "out", side_effect=lambda a, data, text: said.append(text)):
                cli.cmd_ask(args)
            self.assertEqual("Approved in Claude Code" in said[0], not over)
            if over:
                self.assertEqual(said, [c.consent_note()])

    def test_a_task_allow_from_a_moved_state_grants_no_confirm(self):
        from sampo import smith
        task = {"id": "T-1", "title": "t", "status": "planned", "type": "FEATURE", "tier": "S", "confirm": True,
                "confirm_why": "x", "allow": ["confirm"], "criteria": [{"text": "a", "verify": "true"}], "steps": []}
        # a real run always has its journal folder (Run.__init__ takes jdir): _load_task reads it past the consent check
        run = types.SimpleNamespace(fm=lambda *a: (0, json.dumps(task)), jdir=os.path.join(self.tmp, "journals"))
        for how, over in self.each():
            with mock.patch.object(smith, "_hold"):
                if over:
                    with self.assertRaises(smith.CodeError):
                        smith._load_task(run, "T-1")
                else:
                    smith._load_task(run, "T-1")


class OwnRoundtrip(SampoTestCase):
    """T-15870: the project's own gate check, `python3 plugin/tests/e2e/roundtrip.py`, is read as bench_hooks.py is (_own_bench):
    its own copy in the checkout that holds this guard passes guard_stored, while a copy that is not that file, a word added to
    the command, or a copy outside the checkout is judged like any script (its text sets HOME for its sandbox: refused)."""

    CMD = "python3 plugin/tests/e2e/roundtrip.py"

    def setUp(self):
        super().setUp()
        import fmguard
        self.fmguard = fmguard
        self.checkout = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # plugin/tests/ → the checkout

    def stored(self, cmd, root):
        from sampo import cli, core as c
        # the install the lead runs from is this checkout (foreman_home): its own plugin/ files are Sampo's code, not drafts (_sampo_own)
        # its state stays the test's own: the guard keeps its caches there, and the checkout's may be the real one
        with mock.patch.object(c, "foreman_home", return_value=self.checkout), \
                mock.patch.object(c, "state_dir", return_value=os.path.join(self.tmp, "own-state")):
            cli.guard_stored(None, None, cmd, root=root)

    def test_own_roundtrip_passes_guard_stored_from_the_main_checkout(self):
        self.assertEqual(list(self.fmguard.state_env_run(self.CMD, self.checkout)), [])
        self.stored(self.CMD, self.checkout)  # no PolicyError: the project's own gate check runs

    def test_own_bench_hooks_passes_guard_stored_as_the_baseline(self):  # T-15870: the rule roundtrip now shares with it
        self.stored("python3 plugin/tests/bench_hooks.py --runs 3", self.checkout)

    def test_own_roundtrip_rule_aside_a_runner_with_a_temp_folder_of_its_own_runs(self):  # T-15870: no such project could close
        root = os.path.join(self.tmp, "proj")
        os.makedirs(os.path.join(root, "tests"))
        run = "import os, subprocess\n{}\nsubprocess.run(['sampo', 'status'])\n"
        for name, line, ok in (("t.py", "os.environ['TMPDIR'] = '/x'", True), ("h.py", "os.environ['HOME'] = '/x'", False),
                               ("th.py", "os.environ['TMPDIR'] = '/x'\nos.environ['HOME'] = '/x'", False),  # each set is read
                               ("tx.py", "env = {'TMPDIR': '/x', 'XDG_STATE_HOME': '/x'}", False),
                               ("s.py", "os.environ['FOREMAN_STATE'] = '/x'", False)):
            with open(os.path.join(root, "tests", name), "w", encoding="utf-8") as f:
                f.write(run.format(line))
            with self.subTest(name=name):
                self.assertTrue(self.fmguard.state_env_run(f"python3 tests/{name}", root), "the hook still asks about a typed one")
                if ok:
                    self.stored(f"python3 tests/{name}", root)
                else:
                    self.assertRaises(c.PolicyError, self.stored, f"python3 tests/{name}", root)
        for name, text in (("both.sh", 'TMPDIR=/x sampo status\nbash "$(dirname "$0")/inner.sh"\n'),  # review: the temp name hid the rest
                           ("inner.sh", "FOREMAN_STATE=/x sampo status\n"), ("home.sh", "TMPDIR=/x sampo status\nHOME=/x sampo status\n"),
                           ("temp.sh", "TMPDIR=/x sampo status\n")):
            with open(os.path.join(root, "tests", name), "w", encoding="utf-8") as f:
                f.write(text)
        self.stored("bash tests/temp.sh", root)
        for cmd in ("bash tests/both.sh", "bash tests/home.sh"):
            with self.subTest(cmd=cmd), self.assertRaises(c.PolicyError):
                self.stored(cmd, root)
        for cmd in ("TMPDIR=/x python3 tests/t.py", "export TMP\\\nDIR=/x; python3 tests/t.py", "export $'TMPD\\x49R=/x'; python3 tests/t.py", "export TM\"PDIR\"=/x; python3 tests/t.py"):  # the command's own text
            with self.subTest(cmd=cmd), self.assertRaises(c.PolicyError):
                self.stored(cmd, root)

    def test_own_roundtrip_with_a_word_added_is_refused(self):
        for cmd in (f"{self.CMD} --original /x", f"FOREMAN_HOME=$HOME/.claude/foreman {self.CMD}", f"{self.CMD} FOREMAN_STATE=/x"):
            with self.subTest(cmd=cmd), self.assertRaises(c.PolicyError):
                self.stored(cmd, self.checkout)

    def test_own_roundtrip_edited_copy_is_refused(self):
        # another folder of the same repository (git's common dir mocked equal): a byte-identical copy is the own file, one word
        # more is judged by its text, as any script
        root = os.path.join(self.tmp, "other")
        copy = os.path.join(root, "plugin", "tests", "e2e", "roundtrip.py")
        os.makedirs(os.path.dirname(copy))
        os.makedirs(os.path.join(root, ".git"))
        with open(os.path.join(self.checkout, "plugin", "tests", "e2e", "roundtrip.py"), encoding="utf-8") as f:
            text = f.read()
        with mock.patch.object(self.fmguard, "_git_common", return_value="/one/repo"):
            with open(copy, "w", encoding="utf-8") as f:
                f.write(text)
            self.assertEqual(list(self.fmguard.state_env_run(self.CMD, root)), [], "the byte-identical copy is the own file")
            link = os.path.join(self.tmp, "x", "plugin", "tests", "e2e", "roundtrip.py")
            os.makedirs(os.path.dirname(link))
            os.symlink(copy, link)  # review: the script takes its checkout from the folder it was started by
            self.assertTrue(self.fmguard.state_env_run(self.CMD, os.path.join(self.tmp, "x")), "a link to the own file is not it")
            os.makedirs(os.path.join(self.tmp, "deep", "in"))
            os.symlink(os.path.join(self.tmp, "deep", "in"), os.path.join(root, "ln"))  # ln/.. is deep/, not root
            for cmd in ("python3 ln/../plugin/tests/e2e/roundtrip.py", "cd ln && python3 ../plugin/tests/e2e/roundtrip.py"):
                self.assertFalse(self.fmguard._own_bench(cmd, root), cmd)
            with open(copy, "w", encoding="utf-8") as f:
                f.write(text + "\n# one word more\n")
            self.assertTrue(self.fmguard.state_env_run(self.CMD, root), "an edited copy is judged by its text")
            with self.assertRaises(c.PolicyError):
                self.stored(self.CMD, root)

    def test_own_roundtrip_copy_outside_the_checkout_is_refused(self):
        copy = os.path.join(self.tmp, "plugin", "tests", "e2e", "roundtrip.py")
        os.makedirs(os.path.dirname(copy))
        with open(os.path.join(self.checkout, "plugin", "tests", "e2e", "roundtrip.py"), "rb") as f:
            with open(copy, "wb") as g:
                g.write(f.read())
        self.assertTrue(self.fmguard.state_env_run(self.CMD, self.tmp), "a byte-identical copy with no git is judged as a script")


if __name__ == "__main__":
    unittest.main()
