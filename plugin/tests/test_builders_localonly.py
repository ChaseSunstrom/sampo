"""Independent builders and the opt-in local-only policy. No real processes, servers or projects."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

import helpers  # noqa: F401  (puts plugin/lib on sys.path)
from sampo import core as c
from sampo import ideas, lanes, models, moonscale, serve, shadow


class Isolated(unittest.TestCase):
    def patch(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def setUp(self):
        self.patch(mock.patch.dict(os.environ, SAMPO_LOCAL_ONLY="0", FOREMAN_LOCAL_ONLY="1"))
        self.patch(mock.patch.object(c, "refuse_if_paused"))
        self.patch(mock.patch.object(c, "launch_target", return_value=None))
        self.patch(mock.patch.object(models, "local_off", return_value=False))
        self.spawn = self.patch(mock.patch("subprocess.Popen", side_effect=AssertionError("unexpected process")))
        for name in ("subprocess.run", "socket.getaddrinfo", "socket.create_connection", "sampo.models.secret",
                     "sampo.shadow._OPEN.open", "sampo.models._LOCAL_OPENER.open"):
            self.patch(mock.patch(name, side_effect=AssertionError("unexpected " + name)))


class Metadata(Isolated):
    LOCAL = dict(name="basalt", kind="openai", base_url="http://localhost:8080/v1", model="local-chat")

    def test_smith_phase_note_uses_the_bound_profile_without_discovering_servers(self):
        from sampo import smallcards
        profile = dict(self.LOCAL)
        with mock.patch.object(models, "_config", return_value=("basalt", {"basalt": profile})), \
                mock.patch.object(c, "find_project", return_value=None), \
                mock.patch.object(moonscale, "_generative", side_effect=AssertionError("unrelated server probes")), \
                mock.patch.object(smallcards.playbooks, "route", return_value=(None, None, ["card"])), \
                mock.patch.object(smallcards, "_stored_variant", return_value="try this") as variant:
            self.assertIn("try this", smallcards.phase_note(dict(profile), "FIX"))
            for changes in ({"model": "other"}, {"key_env": "KEY"}, {"base_url": "http://127.0.0.1:1111"},
                            {"name": "missing"}, {"avoid": ["text"]}):
                self.assertEqual(smallcards.phase_note(dict(profile, **changes), "FIX"), "")
            profile["avoid"] = ["text"]
            self.assertEqual(smallcards.phase_note(profile, "FIX"), "")
            variant.assert_called_once_with("card", "basalt")

    def test_phase_routes_the_newest_kept_card_without_a_second_model_search(self):
        from sampo import smallcards
        profile = dict(self.LOCAL)
        book = "references/fix/example.md"
        row = dict(playbook=book, profile="basalt", title="use newest", when="now", steps=[],
                   example="ex", check="pass", traps=[])
        data = [dict(row, title="replaced"), row, dict(row, title="other profile", profile="another")]
        with mock.patch.object(models, "_config", return_value=("basalt", {"basalt": profile})), \
                mock.patch.object(c, "find_project", return_value=None), \
                mock.patch.object(moonscale, "_generative", side_effect=AssertionError("unrelated server probes")), \
                mock.patch.object(smallcards.playbooks, "route", return_value=(None, None, [book])), \
                mock.patch.object(smallcards.playbooks, "listed", return_value=[book]), \
                mock.patch.object(smallcards, "rows", return_value=data) as read:
            note = smallcards.phase_note(profile, "FIX")
            self.assertIn("use newest", note)
            self.assertNotIn("replaced", note)
            self.assertNotIn("other profile", note)
            self.assertEqual(smallcards.phase_note(dict(profile, model="other"), "FIX"), "")
            read.assert_called_once_with()

    def test_keyed_or_remote_review_profiles_do_not_read_keys_or_probe(self):
        with mock.patch.object(moonscale, "_is_down", return_value=False), mock.patch.object(moonscale, "_up") as up:
            for profile in (dict(self.LOCAL, key_env="MOON_KEY"), dict(self.LOCAL, base_url="http://host.invalid")):
                self.assertIsNone(moonscale._usable(profile, False))
            up.assert_not_called()

    def test_metadata_uses_the_same_pinned_opener_as_inference(self):
        from sampo import smaller
        with mock.patch.object(models, "_key_opener") as opener:
            res = opener.return_value.open.return_value.__enter__.return_value
            res.status = 200
            self.assertTrue(moonscale._up(self.LOCAL, None))
            res.read.return_value = b'{"data":[]}'
            with mock.patch.object(models, "_gpu_take", return_value=(None, None)), \
                    mock.patch.object(models, "_gpu_give"), mock.patch.object(models, "_ollama_ps", return_value=None), \
                    mock.patch.object(models, "_send", side_effect=AssertionError("no served model")):
                self.assertEqual(smaller.probe(self.LOCAL)["status"], "cannot-serve")
            self.assertEqual(opener.call_count, 2)
            for call in opener.call_args_list:
                self.assertEqual(call.args[0], ("http", "localhost", 8080, ("127.0.0.1", "::1")))


class Lane(Isolated):
    def test_only_a_configured_loopback_code_profile_can_be_selected(self):
        valid = dict(Metadata.LOCAL, purposes=["code"])
        profiles = [dict(valid, name="own", own=True, base_url="http://host.invalid/v1"),
                    dict(valid, name="paid", price={"out": 1}), dict(valid, name="plan", purposes=["plan"]), valid]
        with mock.patch.object(c, "read_meta", return_value={}) as meta, \
                mock.patch.object(models, "_config", return_value=("paid", {r["name"]: r for r in profiles})), \
                mock.patch.object(moonscale, "_generative", return_value=[]), \
                mock.patch.object(moonscale, "_usable", return_value=valid) as probe:
            self.assertEqual(lanes.local_profile(None), "basalt")
            probe.assert_called_once_with(valid, False, require_model=True)
            meta.return_value = {"sensitive": True}
            self.assertIsNone(lanes.local_profile(None))

    def test_no_recovery_worker_or_automatic_pilot(self):
        from sampo import pilotsig
        b = SimpleNamespace(id="T-0123", status="planned", meta={"builder_runner": "codex"})
        with mock.patch.object(lanes, "builder_runner", return_value="codex"), \
                mock.patch.object(lanes, "local_launch") as launch, mock.patch("sampo.recover.refuse_held"):
            with self.assertRaisesRegex(c.PolicyError, "local-only"):
                lanes._headless_spawn(None, b, "", "")
            launch.assert_not_called()
            with self.assertRaisesRegex(c.PolicyError, "local-only"):
                lanes._local_brief(None, b)
        with mock.patch.dict(os.environ, FOREMAN_NO_BACKGROUND=""), mock.patch.object(pilotsig, "enabled", return_value=True), \
                mock.patch.object(c, "panicked", return_value=False), mock.patch.object(c, "read_meta", return_value={}):
            self.assertTrue(pilotsig._off(None))

    def test_recheck_the_saved_profile_even_when_another_profile_is_eligible(self):
        b = c.Brief.new("T-0123", "local job", "FEATURE", "S", status="planned")
        b.meta.update(builder_model="local", builder_local="basalt", builder=c.now())
        b.meta["builder_local_contract"] = lanes._local_contract(b)
        profiles = {"other": dict(Metadata.LOCAL, name="other")}
        with mock.patch("sampo.recover.refuse_held"), mock.patch.object(c, "read_meta", return_value={}), \
                mock.patch.object(models, "_config", return_value=("other", profiles)) as cfg:
            with self.assertRaisesRegex(c.PolicyError, "local-only"):
                lanes._local_brief(None, b)
            profiles["basalt"] = dict(Metadata.LOCAL)
            self.assertEqual(lanes._local_brief(None, b), "basalt")
            profiles["basalt"]["key_env"] = "MY_KEY"
            with self.assertRaisesRegex(c.PolicyError, "local-only"):
                lanes._local_brief(None, b)
            cfg.side_effect = models.ModelError("malformed")
            with self.assertRaisesRegex(c.PolicyError, "local-only"):
                lanes._local_brief(None, b)

    def test_refused_local_work_never_resets_or_hands_over_to_a_cli(self):
        b = SimpleNamespace(id="T-0123")
        with mock.patch.object(c, "find_brief", side_effect=AssertionError("must stop before editing the lane")):
            lanes._local_escalate(None, b, "", "refused", "scope", "", "unused", "base")


class EscalatedStart(unittest.TestCase):
    """T-6046: the Claude builder after a local one starts by itself, unless something else may be in the lane."""

    def start(self, held="", runner=False, worker=False, status="planned", path="/brief.md", spawn=None):
        b = SimpleNamespace(id="T-0123", status=status, meta={})
        with mock.patch.object(c, "find_brief", return_value=b), mock.patch("sampo.serve._worker_holds", return_value=worker), \
                mock.patch.object(lanes, "_run_takes", return_value=runner), \
                mock.patch.object(lanes, "_apply_hold", return_value=held or None), \
                mock.patch.object(lanes, "_relaunch_lane", return_value="/lane"), \
                mock.patch.object(lanes, "_headless_spawn", side_effect=spawn or [4321]) as spawned:
            got = lanes._escalated_start(None, b, "/main", path)
        self.called = spawned.call_count
        return got

    def test_it_starts_headless_when_the_lane_is_free(self):
        self.assertEqual(self.start(), ("started headless (pid 4321)", ""))

    def test_a_live_runner_a_worker_a_hold_or_a_closed_task_starts_nothing(self):
        for over, why in (({"runner": True}, lanes.RUN_TAKES),({"worker": True}, "queue worker"), ({"held": "paused"}, "paused"),
                          ({"status": "done"}, "closed"), ({"status": "blocked"}, "the task is blocked"),
                          ({"status": "active"}, "the task is active"), ({"path": ""}, "brief")):
            with self.subTest(over=over):
                started, held = self.start(**over)
                self.assertEqual((started, self.called), ("", 0))
                self.assertIn(why, held)

    def test_a_refused_start_says_why(self):
        self.assertEqual(self.start(spawn=c.PolicyError("the guard did not answer")), ("", "the guard did not answer"))


class IdeaChildren(Isolated):
    def test_claude_and_codex_jobs_stop_before_account_or_budget_work(self):
        with mock.patch.object(ideas.budget, "estimate", side_effect=AssertionError("unexpected budget")), \
                mock.patch.object(ideas, "fresh_cwd", side_effect=AssertionError("unexpected child setup")):
            with self.assertRaisesRegex(ValueError, "local-only"):
                ideas.run_child("ideas", "system", "prompt", "haiku", 2)
            for codex in (False, True):
                with self.assertRaisesRegex(OSError, "local-only"):
                    ideas.run_children([(["codex" if codex else "claude", "-p"], "input", "test")],
                                       2, "audit", codex_review=codex, extra_env={"FOREMAN_LOCAL_ONLY": "0"})
        self.spawn.assert_not_called()

    def test_shared_launcher_rejects_prebuilt_clis_but_keeps_the_pinned_lane_model(self):
        prefix = [sys.executable, os.path.join(c.PLUGIN_ROOT, "bin", "sampo")]
        cmd = prefix + lanes.local_argv("basalt", "T-42")[1:]
        for argv in (["claude", "-p"], ["env", "codex", "exec"], prefix + lanes.local_argv("cli", "T-42", worker=True)[1:],
                     cmd + ["--worker", "cli"], [sys.executable, "other", *cmd[2:]]):
            with self.subTest(argv=argv), self.assertRaisesRegex(OSError, "local-only"):
                ideas._popen(argv, 2, env={"FOREMAN_LOCAL_ONLY": "0"})
        with self.assertRaisesRegex(OSError, "local-only"):
            ideas._popen(cmd, 2, executable="other")
        with mock.patch.object(models, "local_off", return_value=True), self.assertRaisesRegex(OSError, "local-only"):
            ideas._popen(cmd, 2)
        self.spawn.assert_not_called()
        self.spawn.side_effect = None
        original = {"PATH": "/test", "SAMPO_LOCAL_ONLY": "0"}
        with mock.patch.object(c, "write_atomic"), mock.patch.object(ideas, "_starttime", return_value=1):
            for resume in (True, False):
                argv = prefix + lanes.local_argv("basalt", "T-42", resume=resume)[1:]
                ideas._popen(argv, 2, env=original)
                self.assertEqual("1", self.spawn.call_args.kwargs["env"]["FOREMAN_LOCAL_ONLY"])
                self.assertEqual(argv, self.spawn.call_args.args[0])
            self.assertNotIn("FOREMAN_LOCAL_ONLY", original)
            with mock.patch.dict(os.environ, FOREMAN_LOCAL_ONLY="0"):
                with self.assertRaisesRegex(OSError, "local-only"):
                    ideas._popen(["claude", "-p"], 2, env={"SAMPO_LOCAL_ONLY": "1"})
                ideas._popen(["claude", "-p"], 2, env=original)
                self.assertIs(original, self.spawn.call_args.kwargs["env"])

    def test_genuinely_local_ideas_disable_the_haiku_fallback(self):
        args = SimpleNamespace(model="local", booked=[], timeout=2)
        with mock.patch.dict(os.environ, SAMPO_LOCAL_ONLY="1", FOREMAN_LOCAL_ONLY="0"), \
                mock.patch.object(moonscale, "_ask", return_value=("text", "basalt")) as ask:
            self.assertEqual("text", ideas._child(args, None, "system", "prompt", "test"))
            self.assertEqual("local", ask.call_args.kwargs.get("writer"))
            self.assertEqual([{"detail": "test", "model": "basalt"}], args.booked)


class ServePlanner(Isolated):
    def test_absent_route_defers_before_budget_and_pool_admission(self):
        with mock.patch.object(models, "planner_profile", return_value=None), \
                mock.patch.object(serve, "_plan_reservation", side_effect=AssertionError("reservation")), \
                mock.patch.object(serve, "_plan_check", side_effect=AssertionError("budget")), \
                mock.patch.dict(serve._PLAN_HALT, until=0), mock.patch("builtins.print"):
            pool = mock.Mock()
            self.assertFalse(serve._plan_start(None, pool, {}, "T-42", "haiku"))
            pool.submit.assert_not_called()
            with self.assertRaisesRegex(models.PlanDeferred, "local-only"):
                serve._haiku_plan("plan")

    def test_already_admitted_cli_job_is_checked_again_at_execution(self):
        with mock.patch.dict(os.environ, SAMPO_LOCAL_ONLY="1", FOREMAN_LOCAL_ONLY="0"), \
                mock.patch.object(c, "find_brief", side_effect=AssertionError("read work before preflight")):
            for choice in (None, {"kind": "openai", "base_url": "https://remote.invalid/v1", "own": True}):
                with self.assertRaisesRegex(models.PlanDeferred, "local-only"):
                    serve._plan_worker(None, "T-42", "haiku", choice)

    def test_explicit_local_planning_and_ordinary_defaults_remain_available(self):
        profile = {"name": "basalt", "base_url": "http://127.0.0.1:8080/v1", "kind": "openai", "model": "qwen"}
        with mock.patch.object(models, "planner_profile", return_value=profile) as select, \
                mock.patch.object(models, "profile_unmetered", return_value=True), \
                mock.patch.object(serve, "_direct_plan", return_value="ok") as plan, \
                mock.patch.dict(serve._PLAN_HALT, until=0), mock.patch("builtins.print"):
            self.assertEqual("ok", serve._haiku_plan("plan"))
            self.assertEqual(profile, plan.call_args.args[0])
            pool = mock.Mock()
            self.assertTrue(serve._plan_start(None, pool, {}, "T-42", "haiku"))
            self.assertEqual(profile, pool.submit.call_args.args[-1])
            select.return_value = None
            with mock.patch.dict(os.environ, FOREMAN_LOCAL_ONLY="0"):
                self.assertIsNone(serve._planning_profile(False))


class ServeSessions(Isolated):
    def test_queued_serial_and_wrapped_cli_sessions_are_refused_before_registration(self):
        project = SimpleNamespace(root="/fixture")
        pressure = self.patch(mock.patch.object(lanes, "queue_pressure", return_value=""))
        with mock.patch.object(c, "read_meta", return_value={}), mock.patch.object(serve, "_run_hands", return_value={}):
            for cmd in (["claude", "-p"], ["sampo", "code", "--worker", "other"], ["sandbox", "claude"]):
                with self.assertRaisesRegex(c.PolicyError, "local-only"):
                    serve._launch_session(project, "T-42", cmd, env={"FOREMAN_LOCAL_ONLY": "0"})
            self.spawn.assert_not_called()
            with mock.patch.dict(os.environ, FOREMAN_LOCAL_ONLY="0"):
                with self.assertRaisesRegex(c.PolicyError, "local-only"):
                    serve._launch_session(project, "T-42", ["claude"], env={"SAMPO_LOCAL_ONLY": "1"})
                pressure.assert_not_called()
                self.spawn.side_effect = None
                self.assertIs(self.spawn.return_value, serve._launch_session(project, "T-42", ["claude"]))
                pressure.assert_called_once_with(project)

    def test_no_service_writes_or_detached_agent_handoffs(self):
        from sampo import cli
        p = SimpleNamespace(slug="test")
        with mock.patch.object(c, "find_project", side_effect=AssertionError("project creation")), \
                self.assertRaisesRegex(c.PolicyError, "local-only"):
            serve.cmd_serve(SimpleNamespace(args=["start", "/fixture"]))
        with mock.patch.object(serve, "_run_active", side_effect=AssertionError("run lock")), \
                mock.patch.object(serve, "_run_unit_path", side_effect=AssertionError("service")), \
                mock.patch.object(cli, "task_packet", side_effect=AssertionError("handoff")):
            with self.assertRaisesRegex(c.PolicyError, "local-only"):
                serve.start(p)
            with self.assertRaisesRegex(c.PolicyError, "local-only"):
                serve.run_service_on(p, [])
            self.assertIn("local-only", serve._failover(p, SimpleNamespace(id="T-42"), "other"))

    def test_service_controls_and_shadow_preview_still_work(self):
        with mock.patch.object(serve, "status_lines", return_value=["idle"]) as status, \
                mock.patch.object(serve, "stop_all", return_value=[]) as stop, \
                mock.patch.object(serve, "run_service_off", return_value=[]) as off, \
                mock.patch.object(serve, "_run_unit_path", return_value="/absent"), \
                mock.patch.object(serve, "_run_unit_loaded", return_value=False), mock.patch("builtins.print"):
            serve.cmd_serve(SimpleNamespace(args=["status"]))
            serve.cmd_serve(SimpleNamespace(args=["stop"], all=True))
            p = SimpleNamespace(slug="test", dir=tempfile.mkdtemp())  # its stop leaves a mark in the state folder (S-04)
            serve.cmd_run_service(SimpleNamespace(service="off"), p)
            serve.cmd_run_service(SimpleNamespace(service="status"), p)
            status.assert_called_once()
            stop.assert_called_once()
            off.assert_called_once_with(p)
        with mock.patch.object(serve, "_check_run_args"), mock.patch.object(serve, "_cmd_shadow", return_value=42), \
                mock.patch.object(serve, "_UNIT_MARK", None, create=True), \
                mock.patch.object(serve, "_inhibit", side_effect=AssertionError("run setup")):
            self.assertEqual(42, serve._run_with_resources(SimpleNamespace(shadow=True), None))
            with self.assertRaisesRegex(c.PolicyError, "local-only"):
                serve._run_with_resources(SimpleNamespace(shadow=False), None)

    def test_local_code_handoff_is_still_pinned_and_inherits_the_restriction(self):
        p = SimpleNamespace(root="/fixture")
        b = SimpleNamespace(id="T-42")
        args = SimpleNamespace(runner=None, max_usd=None, stall_usd=None, permission_mode=None, _lock_fd=5)
        local = dict(name="basalt", kind="openai", model="qwen", base_url="http://127.0.0.1:8080/v1")
        remote = dict(local, name="bogus", own=True, base_url="https://remote.invalid/v1")
        self.spawn.side_effect = None
        self.spawn.return_value.poll.return_value = 0
        with mock.patch.object(serve, "_sandbox_wanted", return_value=False), \
                mock.patch.object(models, "_config", return_value=(None, {"bogus": remote, "basalt": local})), \
                mock.patch.object(c, "find_brief", return_value=b), mock.patch.object(c, "log_event"), \
                mock.patch.object(serve, "_contract_ok", return_value=True), mock.patch.object(serve, "_same_contract"), \
                mock.patch.object(serve, "_code_pin", return_value="digest") as pin, \
                mock.patch.object(serve, "_watch", return_value=(0, "")), mock.patch.object(serve, "CodeLane") as lane:
            lane.return_value.configure_mock(path="/fixture.lanes/T-42", why="")
            serve._code_failover(p, b, args, float("inf"))
            self.assertEqual(pin.call_args_list, [mock.call(p, b, local)] * 2, "the local profile, before the lane is made and after")
            cmd = self.spawn.call_args.args[0]
            self.assertEqual("basalt", cmd[cmd.index("--model") + 1])
            self.assertEqual("digest", cmd[cmd.index("--local-handoff") + 1])
            self.assertEqual("1", self.spawn.call_args.kwargs["env"]["FOREMAN_LOCAL_ONLY"])


class ShadowChild(Isolated):
    def test_a_fresh_child_home_carries_the_restriction_and_no_caller_credentials(self):
        with mock.patch.dict(os.environ, ANTHROPIC_API_KEY="do-not-copy"):
            for new, old in (("0", "1"), ("1", "0")):
                with mock.patch.dict(os.environ, SAMPO_LOCAL_ONLY=new, FOREMAN_LOCAL_ONLY=old):
                    env = shadow._child_env("/scratch", {"GIT_AUTHOR_NAME": "fixture"})
                    self.assertEqual("1", env.get("SAMPO_LOCAL_ONLY"))
                    self.assertEqual("/scratch", env["HOME"])
                    self.assertNotIn("FOREMAN_HOME", env)
                    self.assertNotIn("ANTHROPIC_API_KEY", env)
                    self.assertEqual("fixture", env["GIT_AUTHOR_NAME"])
            with mock.patch.dict(os.environ, FOREMAN_LOCAL_ONLY="0"):
                self.assertNotIn("SAMPO_LOCAL_ONLY", shadow._child_env("/scratch"))

    def test_a_key_or_prebuilt_relay_and_local_off_are_refused_before_throwaway_work(self):
        with mock.patch.object(shadow, "skip_reason", return_value=None), \
                mock.patch.object(shadow, "throwaway", side_effect=AssertionError("started a tree")):
            for kwargs in ({"relay": "http://127.0.0.1:1234"}, {"key": "K", "relay": "http://localhost"}):
                child, why = shadow.run("T-42", "/lane", "S", "verify", "idle", **kwargs)
                self.assertIsNone(child)
                self.assertIn("local-only", why)
            with mock.patch.object(models, "local_off", return_value=True):
                self.assertIsNone(shadow.run("T-42", "/lane", "S", "verify", "idle")[0])

    def test_a_shadow_without_the_job_sandbox_is_skipped_with_its_reason(self):  # T-14881
        with mock.patch.object(shadow, "skip_reason", return_value=None), \
                mock.patch.object(shadow, "throwaway", side_effect=AssertionError("started a tree")), \
                mock.patch("sampo.sandbox.available", return_value=(False, "no bwrap on PATH")):
            child, why = shadow.run("T-42", "/lane", "S", "verify", "idle", who="basalt")
        self.assertIsNone(child)
        self.assertEqual("skipped: the job sandbox is not here (no bwrap on PATH)", why)

    def test_shadow_code_starts_only_with_a_constrained_environment(self):
        self.spawn.side_effect = None
        with mock.patch.object(shadow, "skip_reason", return_value=None), \
                mock.patch("sampo.sandbox.available", return_value=(True, "bwrap 0.9")), \
                mock.patch.object(shadow, "throwaway", return_value="/tree"), \
                mock.patch.object(shadow.tempfile, "mkdtemp", return_value="/scratch"), \
                mock.patch.object(shadow, "_seed", return_value=True), mock.patch.object(shadow, "_git_identity", return_value={}), \
                mock.patch.object(shadow, "_check_child", return_value=True) as guard:
            child, why = shadow.run("T-42", "/lane", "S", "verify", "idle", who="basalt")
            self.assertIsNone(why)
            self.assertIs(self.spawn.return_value, child)
            self.assertEqual("1", guard.call_args.args[1].get("SAMPO_LOCAL_ONLY"))
            self.assertEqual("1", self.spawn.call_args.kwargs["env"].get("SAMPO_LOCAL_ONLY"))
            cmd = self.spawn.call_args.args[0]
            self.assertEqual("basalt", cmd[cmd.index("--model") + 1])


class ShadowEndpoints(Isolated):
    LOCAL = "http://localhost:8080/v1"
    REMOTE = "https://remote.invalid/v1"

    def test_a_local_label_cannot_authorize_a_lan_probe_dns_or_key_lookup(self):
        lan = [("local", self.REMOTE, "K"), ("spoof", "https://a.localhost/v1", None)]
        probe = mock.Mock(return_value="idle")
        self.assertEqual([], shadow.lan_servers([dict(own=True, name="local", base_url=self.REMOTE)]))
        got = shadow.pick(lan=lan, loopback=[self.REMOTE, "http://0.0.0.0/", self.LOCAL], local_on=True, probe=probe)
        self.assertEqual(("idle", self.LOCAL, True), (got["state"], got["url"], got["loopback"]))
        probe.assert_called_once_with(self.LOCAL)
        probe.reset_mock()
        self.assertEqual("absent", shadow.server_state([self.REMOTE], probe=probe))
        with mock.patch.object(models, "local_off", return_value=True):
            got = shadow.pick(lan=[], loopback=[self.LOCAL], local_on=True, probe=probe)
            self.assertEqual("none", got["state"])
        probe.assert_not_called()

    def test_direct_probes_recheck_the_url_and_pin_localhost(self):
        for url, key in ((self.REMOTE, None), (self.LOCAL, "key"), ("http://router.localhost", None),
                         ("http://localhost@remote.invalid", None)):
            with self.subTest(url=url):
                self.assertEqual("absent", shadow.probe_state(url, key))
        with mock.patch.object(models, "_key_opener") as opener:
            opener.return_value.open.return_value.read.return_value = b'{"data":[{"id":"qwen"}]}'
            self.assertEqual("idle", shadow.probe_state(self.LOCAL))
            untrusted = mock.Mock()
            self.assertEqual("qwen", shadow.served_model([self.REMOTE, self.LOCAL], opener=untrusted))
            untrusted.assert_not_called()
            self.assertEqual(2, opener.call_count)
            for call in opener.call_args_list:
                self.assertEqual(("http", "localhost", 8080, ("127.0.0.1", "::1")), call.args[0])

    def test_relay_created_before_the_restriction_must_not_keep_forwarding(self):
        with mock.patch.object(shadow, "ThreadingHTTPServer") as bind:
            with self.assertRaisesRegex(models.ModelError, "local-only"):
                shadow.relay(self.LOCAL, "key")
            bind.assert_not_called()
        handler = mock.Mock(path="/v1/models", headers={})
        handler.server.relay_cfg = (self.REMOTE, "/v1", "key")
        shadow._RelayHandler._proxy(handler, "GET")
        self.assertEqual(403, handler.send_error.call_args.args[0])

    def test_a_stale_watcher_selection_cannot_supply_a_key_or_remote_upstream(self):
        with mock.patch.object(shadow, "pick", return_value=dict(state="idle", loopback=True, key_env="K",
                                                                url=self.REMOTE, who="cached")), \
                mock.patch.object(shadow, "skip_log", side_effect=lambda p, b, reason: reason), \
                mock.patch.object(shadow, "_comparison_base", side_effect=AssertionError("stale selection")):
            why = shadow._watch_build(None, None, "/main", "tip", "verify", 60, 0, loop=True)
            self.assertIn("local-only", why)
