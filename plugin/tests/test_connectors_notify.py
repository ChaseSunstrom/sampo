"""T-10537 (c5 of T-10492): a run message goes to the notify command as before, and also to each notify target (a
connector set with `sampo connect notify-to`). A target that fails is recorded in meta for the doctor and never stops the
run; with no targets the command path is unchanged."""
import os
import time
from unittest import mock

from helpers import ForemanTestCase

from fixtures import fake_http_service as fhs
from sampo import core as c
from sampo import serve
from sampo.connectors import http, registry  # http registers the kind the notify targets use


class NotifySafety(ForemanTestCase):
    """T-12661. All permissions live in a temporary project. No HTTP server or real connector call."""

    def setUp(self):
        super().setUp()
        self.enterContext(mock.patch.dict(os.environ, {"SAMPO_LANE_CHILD": "", "FOREMAN_LANE_CHILD": "",
                                                       "FOREMAN_SESSION_ID": "fixture-main"}))
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.path = registry.store_path(self.p)
        kind = registry.Kind()
        kind.name = "offline"
        kind.actions = {name: registry.Action("send", ("path", "body")) for name in ("one", "two", "three")}
        kind.actions["read"] = registry.Action("read", ("path",))
        self.enterContext(mock.patch.dict(registry._KINDS, {kind.name: kind}))
        self.enterContext(mock.patch.object(kind, "call", side_effect=AssertionError("no connector calls")))
        self.enterContext(mock.patch("sampo.connectors.gateway._bounded", side_effect=AssertionError("no sends")))
        self.conn = registry.add(self.path, "box", kind.name, config={"mode.one": "auto"})
        self.target = {"connector": "box", "action": "one", "param": "body", "args": {"path": "/ok"}}

    def test_a_message_in_the_outbox_is_held_without_credit_or_a_failure(self):
        from sampo.connectors import gateway
        c.update_meta(self.p, notify_to=[self.target], notify_to_result={"box": {"ok": False, "fails": 2}})
        with mock.patch.object(gateway, "call", return_value=gateway.Result("draft", data={"draft": True})) as submit:
            serve._notify_targets(self.p, "fixture")
        submit.assert_called_once()
        result = c.read_meta(self.p)["notify_to_result"]["box"]
        self.assertFalse(result["ok"])
        self.assertIn("held", result["error"])
        self.assertEqual(result["fails"], 2)

    def test_a_tampered_target_is_refused_without_echoing_arguments(self):
        from sampo.connectors import gateway
        secret = "sk-live-" + "a1" * 16
        for changed in (dict(action="read", param="path", args={}), dict(action="unknown"),
                        dict(param="path"), dict(args={"body": "private"}), dict(args={"unknown": "private"}),
                        dict(args={"path": secret}), dict(args={"path": ["private"]}), dict(args=[])):
            with self.subTest(field=next(iter(changed))), mock.patch.object(gateway, "call") as call:
                c.update_meta(self.p, notify_to=[dict(self.target, **changed)])
                serve._notify_targets(self.p, "sample")
                call.assert_not_called()
                result = c.read_meta(self.p)["notify_to_result"]["box"]
                self.assertFalse(result["ok"])
                self.assertNotIn(secret, result["error"])
                self.assertNotIn("private", result["error"])

    def test_a_tampered_target_is_recorded_even_when_another_targets_counter_is_damaged(self):
        from sampo.connectors import gateway
        self.configure("--action", "one", "--arg", "path=/ok")
        registry.add(self.path, "second", self.conn.kind, config={"mode.one": "auto"})
        bad = dict(self.target, args={"unknown": "private"})
        c.update_meta(self.p, notify_to=[bad, dict(bad, connector="second")],
                      notify_to_result={"box": {"ok": False, "fails": 2}, "second": {"fails": "broken"}})
        with mock.patch.object(gateway, "call") as call:
            serve._notify(self.p, "sample")
        call.assert_not_called()
        results = c.read_meta(self.p)["notify_to_result"]
        self.assertEqual(results["box"]["fails"], 3)
        self.assertEqual(results["second"]["fails"], 1)
        for result in results.values():
            self.assertFalse(result["ok"])
            self.assertNotIn("private", result["error"])

    def test_a_tampered_target_with_duplicate_entries_cannot_dispatch_either_one(self):
        from sampo.connectors import gateway
        c.update_meta(self.p, notify_to=[self.target, dict(self.target, action="two")])
        with mock.patch.object(gateway, "call") as call:
            serve._notify_targets(self.p, "sample")
        call.assert_not_called()
        self.assertFalse(c.read_meta(self.p)["notify_to_result"]["box"]["ok"])

    def test_valid_target_uses_local_declaration_and_pins_the_connector_at_the_gateway(self):
        from sampo.connectors import gateway
        c.update_meta(self.p, notify_to=[self.target])
        with mock.patch.object(registry.Connector, "listed_actions", side_effect=AssertionError("discovery")), \
                mock.patch.object(gateway, "call", return_value=gateway.Result("done")) as call:
            serve._notify_targets(self.p, "sample")
        call.assert_called_once()
        self.assertEqual(call.call_args.args[3:], ({"path": "/ok", "body": "sample"}, "role:notify"))
        self.assertEqual(call.call_args.kwargs["expected"], self.conn)
        self.assertTrue(c.read_meta(self.p)["notify_to_result"]["box"]["ok"])

    def test_changed_connector_cannot_inherit_a_validated_target(self):
        from sampo.connectors import gateway
        changed = registry.Connector("box", self.conn.kind, {"mode.one": "ask"})
        with mock.patch.object(registry, "get", return_value=changed), \
                mock.patch.object(gateway, "mode", side_effect=AssertionError("checked after routing")):
            result = gateway.call(self.path, "box", "one", {}, "role:notify", expected=self.conn)
        self.assertEqual(result.status, "failed")
        self.assertIn("changed", result.error)

    def configure(self, *words):
        from sampo import cli
        with mock.patch.object(cli, "resolve", return_value=self.p), mock.patch.object(cli, "out"):
            return serve.cmd_notify_to(mock.Mock(), ["box", *words])

    def test_replacing_a_target_retires_each_old_grant_and_preserves_other_policies(self):
        from sampo.connectors import perms
        self.configure("--action", "one")
        perms.set_rule(self.path, "box", "allow", "two", "role:notify")
        perms.set_rule(self.path, "box", "allow", "one", "role:other")
        perms.set_rule(self.path, "box", "deny", "read", "role:notify")
        c.update_meta(self.p, notify_to=[self.target, dict(self.target, action="two"), dict(self.target, action="read")])
        self.configure("--action", "three")
        self.assertEqual(perms.decide(self.path, "box", "one", "role:notify"), "ask")
        self.assertEqual(perms.decide(self.path, "box", "two", "role:notify"), "ask")
        self.assertEqual(perms.decide(self.path, "box", "three", "role:notify"), "allow")
        self.assertEqual(perms.decide(self.path, "box", "one", "role:other"), "allow")
        self.assertEqual(perms.decide(self.path, "box", "read", "role:notify"), "deny")
        self.assertEqual([t["action"] for t in c.read_meta(self.p)["notify_to"]], ["three"])

    def test_replacing_a_target_with_the_first_duplicate_action_still_retires_the_other(self):
        from sampo.connectors import perms
        self.configure("--action", "one")
        perms.set_rule(self.path, "box", "allow", "two", "role:notify")
        c.update_meta(self.p, notify_to=[self.target, dict(self.target, action="two")])
        self.configure("--action", "one")
        self.assertEqual([t["action"] for t in c.read_meta(self.p)["notify_to"]], ["one"])
        self.assertEqual(perms.decide(self.path, "box", "one", "role:notify"), "allow")
        self.assertEqual(perms.decide(self.path, "box", "two", "role:notify"), "ask")

    def test_replacing_a_target_starts_a_new_failure_count_only_for_a_changed_target(self):
        from sampo import doctor
        self.configure("--action", "one", "--arg", "path=/old")
        old = {"box": {"fails": 3, "error": "old failure"}, "other": {"fails": 1}}
        c.update_meta(self.p, notify_to_result=old)
        self.configure("--action", "one", "--arg", "path=/old")
        self.assertEqual(c.read_meta(self.p)["notify_to_result"], old)
        self.assertEqual(doctor.check_notify([self.p]).status, "WARN")
        self.configure("--action", "one", "--arg", "path=/new")
        self.assertEqual(c.read_meta(self.p)["notify_to_result"], {"other": old["other"]})
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")

    def test_replacing_a_target_during_delivery_preserves_the_new_targets_failures(self):
        from sampo import doctor
        from sampo.connectors import gateway
        self.configure("--action", "one", "--arg", "path=/old")

        def replace_before_success(*args, **kw):
            self.configure("--action", "one", "--arg", "path=/new")
            c.update_meta(self.p, notify_to_result={"box": {"fails": 3, "error": "new failure"}})
            return gateway.Result("done")

        with mock.patch.object(gateway, "call", side_effect=replace_before_success) as call:
            serve._notify_targets(self.p, "sample")
        call.assert_called_once()
        self.assertEqual(call.call_args.args[3]["path"], "/old")
        self.assertEqual(c.read_meta(self.p)["notify_to"][0]["args"]["path"], "/new")
        self.assertEqual(c.read_meta(self.p)["notify_to_result"]["box"], {"fails": 3, "error": "new failure"})
        self.assertEqual(doctor.check_notify([self.p]).status, "WARN")

    def test_replacing_a_target_never_overrides_a_stricter_rule_or_a_lane_refusal(self):
        from sampo.connectors import perms
        self.configure("--action", "one")
        for effect in ("ask", "deny"):
            perms.set_rule(self.path, "box", effect, "two", "role:notify")
            before = perms.rules(self.path, "box")
            with self.assertRaises(registry.ConnectorError):
                self.configure("--action", "two")
            self.assertEqual(perms.rules(self.path, "box"), before)
        with mock.patch.dict(os.environ, {"SAMPO_LANE_CHILD": "1"}), self.assertRaises(registry.ConnectorError):
            self.configure("--action", "three")
        self.assertEqual(c.read_meta(self.p)["notify_to"][0]["action"], "one")

    def test_replacing_a_target_checks_the_current_connector_under_the_rules_lock(self):
        from sampo.connectors import perms
        stale = registry.Connector("box", self.conn.kind, {"mode.one": "ask"})
        with mock.patch.object(registry, "get", return_value=stale), self.assertRaises(registry.ConnectorError):
            self.configure("--action", "one")
        self.assertFalse(perms.rules(self.path, "box"))
        self.assertFalse(c.read_meta(self.p).get("notify_to"))

    def test_removing_a_target_does_not_erase_a_deny(self):
        from sampo.connectors import perms
        self.configure("--action", "one")
        perms.set_rule(self.path, "box", "deny", "one", "role:notify")
        self.configure("--off")
        self.assertEqual(perms.decide(self.path, "box", "one", "role:notify"), "deny")
        self.assertFalse(c.read_meta(self.p)["notify_to"])

    def test_replacing_a_target_never_grants_before_the_target_write(self):
        from sampo.connectors import perms
        self.configure("--action", "one")
        with mock.patch.object(c, "write_meta", side_effect=OSError("interrupted")), self.assertRaises(OSError):
            self.configure("--action", "two")
        self.assertFalse(perms.rules(self.path, "box"))
        self.assertEqual(c.read_meta(self.p)["notify_to"][0]["action"], "one")

    def test_replacing_a_target_with_ambiguous_prior_actions_cannot_expand_access(self):
        from sampo.connectors import perms
        c.update_meta(self.p, notify_to=[dict(self.target, action="*")])
        perms.set_rule(self.path, "box", "deny", "*", "role:other")
        with self.assertRaises(registry.ConnectorError):
            self.configure("--action", "two")
        self.assertEqual(perms.decide(self.path, "box", "two", "role:notify"), "ask")
        self.assertEqual(perms.decide(self.path, "box", "one", "role:other"), "deny")


class NotifyTargetsCase(ForemanTestCase):
    def setUp(self):
        super().setUp()
        env = mock.patch.dict(os.environ)  # a lane's session cannot grant an allow: run as a person, at the checkout
        env.start()
        self.addCleanup(env.stop)
        for key in ("SAMPO_LANE_CHILD", "FOREMAN_LANE_CHILD", "FOREMAN_SESSION_ID"):
            os.environ.pop(key, None)
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.server, self.base = fhs.start()
        fhs.REQUESTS.clear()

    def tearDown(self):
        fhs.stop(self.server)
        super().tearDown()

    def add_http(self, name, url, **config):
        cfg = {"url": url, "allow_private": True, "mode.post": "auto"}  # a mode is per action: post is the sending one
        cfg.update(config)
        return registry.add(registry.store_path(self.p), name, "http", config=cfg)

    def targets_result(self):
        return c.read_meta(self.p).get("notify_to_result") or {}

    def test_a_target_connector_receives_the_message_on_the_fake_http_service(self):
        self.add_http("web", self.base)
        self.fm("connect", "notify-to", "web", "--action", "post", "--arg", "path=/echo")
        serve._notify(self.p, "T-1 done: example")
        sent = fhs.REQUESTS[-1]
        self.assertEqual(sent["method"], "POST")
        self.assertEqual(sent["path"], "/echo")
        self.assertIn("T-1 done: example", sent["body"])
        self.assertTrue(self.targets_result()["web"]["ok"])
        self.assertEqual(self.targets_result()["web"]["fails"], 0)

    def test_the_message_also_goes_to_the_notify_command_when_both_are_set(self):
        self.add_http("web", self.base)
        self.fm("connect", "notify-to", "web", "--action", "post", "--arg", "path=/echo")
        self.fm("notify", "true")
        serve._notify(self.p, "both")
        self.assertIn("both", fhs.REQUESTS[-1]["body"])
        self.assertTrue(c.read_meta(self.p)["notify_result"]["ok"])

    def test_a_dead_target_is_counted_and_the_run_goes_on(self):
        self.add_http("dead", "http://127.0.0.1:9/")  # nothing listens on the discard port
        self.add_http("web", self.base)
        self.fm("connect", "notify-to", "dead", "--action", "post", "--arg", "path=/echo")
        self.fm("connect", "notify-to", "web", "--action", "post", "--arg", "path=/echo")
        self.fm("notify", "true")
        serve._notify(self.p, "x")
        serve._notify(self.p, "y")
        result = self.targets_result()
        self.assertFalse(result["dead"]["ok"])
        self.assertEqual(result["dead"]["fails"], 2)
        self.assertTrue(result["web"]["ok"], result)
        self.assertEqual(c.read_meta(self.p)["notify_result"]["fails"], 0)  # the command itself still ran and passed
        self.assertEqual(sum("y" in r["body"] for r in fhs.REQUESTS), 1)  # web got the second message

    def test_a_target_works_without_a_notify_command(self):
        self.add_http("web", self.base)
        self.fm("connect", "notify-to", "web", "--action", "post", "--arg", "path=/echo")
        serve._notify(self.p, "alone")
        self.assertIn("alone", fhs.REQUESTS[-1]["body"])
        self.assertIsNone(c.read_meta(self.p).get("notify"))

    def test_a_target_whose_call_is_held_is_recorded_and_nothing_is_sent(self):
        self.add_http("held", self.base)  # set up as a target while its send is auto ...
        self.fm("connect", "notify-to", "held", "--action", "post", "--arg", "path=/echo")
        os.remove(registry.store_path(self.p))  # ... then its connector is re-added with no grant or mode: the send is held
        self.add_http("held", self.base, **{"mode.post": "ask"})
        serve._notify(self.p, "held message")
        self.assertEqual(fhs.REQUESTS, [])
        self.assertFalse(self.targets_result()["held"]["ok"])
        self.assertIn("held", self.targets_result()["held"]["error"])

    def test_a_target_in_ask_mode_is_set_and_its_send_is_held_for_a_person(self):
        self.add_http("ask", self.base, **{"mode.post": "ask"})
        self.fm("connect", "notify-to", "ask", "--action", "post", "--arg", "path=/echo")
        self.assertEqual([t["connector"] for t in c.read_meta(self.p).get("notify_to")], ["ask"])
        serve._notify(self.p, "needs a yes")
        self.assertIn("held", self.targets_result()["ask"]["error"])
        self.assertEqual(fhs.REQUESTS, [])

    def test_a_target_in_a_mode_that_is_neither_auto_nor_ask_is_refused(self):
        self.add_http("off", self.base, **{"mode.post": "off"})
        bad = self.fm("connect", "notify-to", "off", "--action", "post", "--arg", "path=/echo", check=False)
        self.assertNotEqual(bad.returncode, 0)
        self.assertEqual(c.read_meta(self.p).get("notify_to"), None)

    def test_a_secret_shaped_fixed_argument_is_refused(self):
        self.add_http("web", self.base)
        bad = self.fm("connect", "notify-to", "web", "--action", "post", "--arg", "path=/echo",
                      "--arg", "token=sk-live-0123456789abcdefABCDEF", check=False)  # pragma: allowlist secret
        self.assertNotEqual(bad.returncode, 0)
        self.assertNotIn("sk-live", bad.stdout + bad.stderr)
        self.assertEqual(c.read_meta(self.p).get("notify_to"), None)

    def test_a_malformed_target_in_meta_never_stops_the_run(self):
        self.add_http("web", self.base)
        self.fm("connect", "notify-to", "web", "--action", "post", "--arg", "path=/echo")
        c.update_meta(self.p, notify_to=[{"action": "post"}, "junk", {"connector": ["x"], "action": "post", "param": "body"},
                                         {"connector": "web", "action": "post", "param": "body", "args": {"path": "/echo"}}])
        serve._notify(self.p, "still here")
        self.assertIn("still here", fhs.REQUESTS[-1]["body"])
        self.assertTrue(self.targets_result()["web"]["ok"])

    def test_the_doctor_warns_on_a_target_that_failed_three_times_in_a_row(self):
        from sampo import doctor
        c.update_meta(self.p, notify_to_result={"web": {"at": "x", "ok": False, "error": "boom", "fails": 3}})
        r = doctor.check_notify([self.p])
        self.assertEqual(r.status, "WARN")
        self.assertIn("web", r.detail)
        self.assertIn("boom", r.detail)
        c.update_meta(self.p, notify_to_result={"web": {"at": "x", "ok": False, "error": "boom", "fails": 2}})
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")

    def test_with_no_targets_the_command_path_is_unchanged(self):
        self.fm("notify", "exit 1")
        serve._notify(self.p, "x")
        self.assertEqual(c.read_meta(self.p)["notify_result"]["fails"], 1)
        self.assertEqual(self.targets_result(), {})
        self.assertEqual(fhs.REQUESTS, [])

    def test_notify_to_removes_a_target_and_refuses_an_unknown_connector(self):
        self.add_http("web", self.base)
        self.fm("connect", "notify-to", "web", "--action", "post", "--arg", "path=/echo")
        self.fm("connect", "notify-to", "--off", "web")
        serve._notify(self.p, "gone")
        self.assertEqual(fhs.REQUESTS, [])

    def test_removing_a_target_also_drops_its_recorded_failures(self):
        from sampo import doctor
        self.add_http("web", self.base)
        self.fm("connect", "notify-to", "web", "--action", "post", "--arg", "path=/echo")
        c.update_meta(self.p, notify_to_result={"web": {"at": "x", "ok": False, "error": "boom", "fails": 3}})
        self.fm("connect", "notify-to", "--off", "web")
        self.assertNotIn("web", self.targets_result())
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")
        bad = self.fm("connect", "notify-to", "nope", check=False)
        self.assertNotEqual(bad.returncode, 0)

    def test_a_held_send_is_not_a_failure_for_the_doctor(self):
        from sampo import doctor
        self.add_http("ask", self.base, **{"mode.post": "ask"})
        self.fm("connect", "notify-to", "ask", "--action", "post", "--arg", "path=/echo")
        for i in range(3):
            serve._notify(self.p, f"needs a yes {i}")
        self.assertEqual(self.targets_result()["ask"]["fails"], 0)
        self.assertIn("held", self.targets_result()["ask"]["error"])
        self.assertEqual(doctor.check_notify([self.p]).status, "PASS")

    def test_target_setup_failure_never_sends_or_stops_the_run(self):
        with mock.patch("sampo.connectors.gateway.call") as call, mock.patch("sys.stderr") as err:
            with mock.patch.object(c, "read_meta", side_effect=c.CorruptState("private")):
                serve._notify(self.p, "task")
                serve._notify_targets(self.p, "task")
            with mock.patch.object(c, "read_meta", return_value={"notify_to": [{"connector": "a"}]}), \
                    mock.patch.object(registry, "store_path", side_effect=OSError("private")):
                serve._notify(self.p, "task")
            call.assert_not_called()
            self.assertNotIn("private", str(err.mock_calls))
            self.assertIn("OSError", str(err.mock_calls))

    def test_all_targets_of_a_run_share_one_time_budget(self):
        for name in ("a", "b", "c"):
            self.add_http(name, self.base)
            self.fm("connect", "notify-to", name, "--action", "post", "--arg", "path=/echo")
        calls = []

        def slow(path, name, action, args, actor, **kw):
            calls.append(kw["timeout"])
            time.sleep(0.1)
            return mock.Mock(status="done", error=None)
        with mock.patch.object(serve, "TARGET_TIMEOUT", 0.15), mock.patch("sampo.connectors.gateway.call", side_effect=slow):
            serve._notify_targets(self.p, "x")
        self.assertEqual(len(calls), 2)  # the third target is not reached once the run's budget is spent
        self.assertLessEqual(calls[0], 0.15)
        self.assertLess(calls[1], calls[0])

    def test_a_target_removed_during_delivery_is_not_written_back(self):
        self.add_http("a", self.base)
        self.fm("connect", "notify-to", "a", "--action", "post", "--arg", "path=/echo")

        def off_during_send(path, name, action, args, actor, **kw):  # a notify-to --off that runs mid-delivery
            c.update_meta(self.p, notify_to=[], notify_to_result={})
            return mock.Mock(status="error", error="boom")
        with mock.patch("sampo.connectors.gateway.call", side_effect=off_during_send):
            serve._notify_targets(self.p, "x")
        self.assertNotIn("a", self.targets_result())
