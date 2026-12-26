"""T-10530 (c2 of T-10492): per-connector, per-action permissions with a read and act split. A rule says allow, ask or deny
for one connector, one action (a name, `*` or `access:read|act|send`) and one actor (`*`, `role:NAME` or `task:T-N`).
allowed() answers per connector, action and actor: deny wins over allow, anything no rule names asks a person, a read
grant never lets act or send through, and a missing secret is a named refusal. Rules live in connectors.json under the
connector, next to its config, and hold no secret value."""
import json
import os
from unittest import mock

from helpers import ForemanTestCase

from sampo import cli
from sampo.connectors import cmd as connect_cmd, fake, perms, registry

FAKE_TOKEN = "sk-live-0123456789abcdefABCDEF"  # pragma: allowlist secret


class Rules(ForemanTestCase):
    """The rule table on its own, against the fake kind (read, act, send) in a store path in the test's folder."""

    def setUp(self):
        super().setUp()
        self.path = os.path.join(self.tmp, "connectors.json")
        fake.reset()
        registry.add(self.path, "ops", "fake")

    def ask(self, action, actor, environ=None):
        return perms.allowed(self.path, "ops", action, actor, environ=environ)

    def test_no_rule_means_ask_for_every_action_and_actor(self):
        for action in ("read", "act", "send"):
            with self.subTest(action=action):
                self.assertEqual(self.ask(action, "role:reviewer"), "ask")
                self.assertEqual(self.ask(action, "task:T-10530"), "ask")

    def test_a_read_only_grant_lets_read_through_and_never_act_or_send(self):
        perms.set_rule(self.path, "ops", "allow", "access:read", actor="role:reviewer")
        self.assertEqual(self.ask("read", "role:reviewer"), "allow")
        self.assertEqual(self.ask("act", "role:reviewer"), "ask", "a read grant never lets act through")
        self.assertEqual(self.ask("send", "role:reviewer"), "ask", "a read grant never lets send through")

    def test_a_denied_act_is_refused_while_read_stays_allowed(self):
        perms.set_rule(self.path, "ops", "allow", "*")
        perms.set_rule(self.path, "ops", "deny", "access:act")
        self.assertEqual(self.ask("act", "task:T-1"), "deny")
        self.assertEqual(self.ask("read", "task:T-1"), "allow")
        self.assertEqual(self.ask("send", "task:T-1"), "allow")

    def test_deny_wins_over_allow_for_the_same_action_and_actor(self):
        perms.set_rule(self.path, "ops", "allow", "*")
        perms.set_rule(self.path, "ops", "deny", "send")
        self.assertEqual(self.ask("send", "task:T-1"), "deny")
        self.assertEqual(self.ask("read", "task:T-1"), "allow")
        perms.set_rule(self.path, "ops", "allow", "act", actor="role:ops")
        perms.set_rule(self.path, "ops", "deny", "act", actor="*")
        self.assertEqual(self.ask("act", "role:ops"), "deny", "a deny for everyone beats an allow for one role")

    def test_ask_outranks_a_broader_allow(self):
        perms.set_rule(self.path, "ops", "allow", "*")
        perms.set_rule(self.path, "ops", "ask", "access:send")
        self.assertEqual(self.ask("send", "task:T-1"), "ask")
        self.assertEqual(self.ask("read", "task:T-1"), "allow")

    def test_a_secret_shaped_actor_is_refused_and_writes_nothing(self):
        secret_role = "role:" + FAKE_TOKEN
        with self.assertRaises(registry.ConnectorError) as cm:
            perms.set_rule(self.path, "ops", "allow", "read", actor=secret_role)
        self.assertNotIn(FAKE_TOKEN, str(cm.exception))
        self.assertEqual(perms.rules(self.path, "ops"), [])
        with self.assertRaises(registry.ConnectorError):
            self.ask("read", secret_role)

    def test_an_actor_is_checked_even_when_no_rule_exists(self):
        with self.assertRaisesRegex(registry.ConnectorError, "everyone"):
            self.ask("read", "everyone")

    def test_the_wildcard_is_a_rule_word_and_never_a_caller(self):
        perms.set_rule(self.path, "ops", "allow", "*")
        perms.set_rule(self.path, "ops", "deny", "act", actor="role:reviewer")
        with self.assertRaisesRegex(registry.ConnectorError, "not \\*"):
            self.ask("act", "*")
        with self.assertRaisesRegex(registry.ConnectorError, "not \\*"):
            perms.decide(self.path, "ops", "act", "*")
        self.assertEqual(self.ask("act", "role:reviewer"), "deny", "a caller cannot skip the role's deny as `*`")
        self.assertEqual(perms.who(self.path, "ops", "act", "*"), {"*": "allow"}, "a query for * still answers")

    def test_an_allow_from_inside_a_lane_is_refused_and_a_deny_is_not(self):
        with mock.patch.dict(os.environ, {"SAMPO_LANE_CHILD": "1"}):
            with self.assertRaisesRegex(registry.ConnectorError, "person"):
                perms.guard_grant("allow")
            perms.guard_grant("deny")  # tightening is never refused

    def test_lane_grant_checks_also_use_the_shared_checkout_decision(self):
        with mock.patch.object(perms, "in_lane", return_value=False), mock.patch.object(perms.c, "caller_is_lane", return_value=True):
            for edit in ("allow", "ask", "revoke"):
                with self.assertRaisesRegex(registry.ConnectorError, "person"):
                    perms.guard_grant(edit)
            perms.guard_grant("deny")

    def test_who_prints_a_hand_written_escape_sequence_as_plain_text(self):
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        data["connectors"]["ops"]["perms"] = [{"effect": "allow", "action": "read", "actor": "role:\x1b[2Jx"}]
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        with mock.patch.object(connect_cmd, "_path", return_value=self.path), mock.patch.object(cli, "out") as out:
            perms.cmd_who(None, ["ops"])
            perms.cmd_who(None, ["ops", "read"])
        self.assertEqual(out.call_count, 2)
        for call in out.call_args_list:
            self.assertNotIn("\x1b", call.args[2])

    def test_a_connector_holds_at_most_max_rules(self):
        for i in range(perms.MAX_RULES):
            perms.set_rule(self.path, "ops", "allow", "read", actor=f"task:T-{i + 1}")
        with self.assertRaisesRegex(registry.ConnectorError, str(perms.MAX_RULES)):
            perms.set_rule(self.path, "ops", "allow", "read", actor="task:T-9999999")
        self.assertEqual(len(perms.rules(self.path, "ops")), perms.MAX_RULES)

    def test_a_role_and_a_task_id_match_only_themselves(self):
        perms.set_rule(self.path, "ops", "allow", "send", actor="role:ops")
        perms.set_rule(self.path, "ops", "allow", "read", actor="task:T-10530")
        self.assertEqual(self.ask("send", "role:ops"), "allow")
        self.assertEqual(self.ask("send", "task:T-10530"), "ask")
        self.assertEqual(self.ask("send", "role:opsx"), "ask", "a role matches exactly, not by prefix")
        self.assertEqual(self.ask("read", "task:T-10530"), "allow")
        self.assertEqual(self.ask("read", "task:T-10531"), "ask")
        self.assertEqual(self.ask("read", "role:ops"), "ask")

    def test_a_missing_secret_is_a_named_refusal_when_the_answer_is_allow(self):
        registry.add(self.path, "chat", "fake", secret_refs=["FAKE_TOKEN"])
        perms.set_rule(self.path, "chat", "allow", "read")
        with self.assertRaises(registry.ConnectorError) as cm:
            perms.allowed(self.path, "chat", "read", "task:T-1", environ={})
        self.assertIn("FAKE_TOKEN", str(cm.exception))
        self.assertEqual(perms.allowed(self.path, "chat", "read", "task:T-1", environ={"FAKE_TOKEN": FAKE_TOKEN}), "allow")
        self.assertEqual(perms.allowed(self.path, "chat", "act", "task:T-1", environ={}), "ask",
                         "a question that is not allow asks; the missing secret is named when the call would run")

    def test_an_unknown_action_or_connector_is_refused_by_name(self):
        with self.assertRaisesRegex(registry.ConnectorError, "delete-everything"):
            self.ask("delete-everything", "task:T-1")
        with self.assertRaisesRegex(registry.ConnectorError, "ghost"):
            perms.allowed(self.path, "ghost", "read", "task:T-1")
        with self.assertRaisesRegex(registry.ConnectorError, "delete-everything"):
            perms.set_rule(self.path, "ops", "allow", "delete-everything")
        self.assertEqual(perms.rules(self.path, "ops"), [], "a refused rule writes nothing")

    def test_a_bad_effect_or_actor_is_refused_and_writes_nothing(self):
        for effect, actor in (("permit", "*"), ("allow", "everyone"), ("allow", "task:T-x"), ("allow", "role:")):
            with self.subTest(effect=effect, actor=actor), self.assertRaises(registry.ConnectorError):
                perms.set_rule(self.path, "ops", effect, "read", actor=actor)
        self.assertEqual(perms.rules(self.path, "ops"), [])

    def test_rules_live_under_the_connector_and_hold_no_secret_value(self):
        registry.add(self.path, "chat", "fake", secret_refs=["FAKE_TOKEN"])
        with mock.patch.dict(os.environ, {"FAKE_TOKEN": FAKE_TOKEN}):
            perms.set_rule(self.path, "chat", "allow", "read", actor="role:reviewer")
        with open(self.path, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn(FAKE_TOKEN, text)
        entry = json.loads(text)["connectors"]["chat"]
        self.assertEqual(entry["perms"], [{"effect": "allow", "action": "read", "actor": "role:reviewer"}])
        conn = registry.get(self.path, "chat")
        self.assertEqual((conn.kind, conn.secret_refs), ("fake", ("FAKE_TOKEN",)), "the connector itself is untouched")

    def test_setting_the_same_action_and_actor_again_replaces_the_rule(self):
        perms.set_rule(self.path, "ops", "allow", "send", actor="role:ops")
        perms.set_rule(self.path, "ops", "deny", "send", actor="role:ops")
        self.assertEqual(perms.rules(self.path, "ops"), [{"effect": "deny", "action": "send", "actor": "role:ops"}])
        self.assertEqual(self.ask("send", "role:ops"), "deny")

    def test_revoke_removes_one_rule_and_a_missing_one_is_named(self):
        perms.set_rule(self.path, "ops", "allow", "read")
        perms.revoke(self.path, "ops", "read")
        self.assertEqual(self.ask("read", "task:T-1"), "ask")
        with self.assertRaisesRegex(registry.ConnectorError, "read"):
            perms.revoke(self.path, "ops", "read")

    def test_a_call_through_the_connector_is_answered_by_its_rules(self):
        """The observable path: Connector.call runs the kind only when the rules allow it for that actor."""
        conn = registry.get(self.path, "ops")
        perms.set_rule(self.path, "ops", "allow", "access:read", actor="role:reviewer")
        self.assertEqual(conn.call("read", {"key": "k"}, {}, path=self.path, actor="role:reviewer")["value"], None)
        with self.assertRaisesRegex(registry.ConnectorError, "sampo connect allow ops act"):
            conn.call("act", {"key": "k", "value": "v"}, {}, path=self.path, actor="role:reviewer")
        with self.assertRaisesRegex(registry.ConnectorError, "no rule allows it"):
            conn.call("read", {"key": "k"}, {}, path=self.path, actor="task:T-10530")
        perms.set_rule(self.path, "ops", "deny", "access:read", actor="role:reviewer")
        with self.assertRaisesRegex(registry.ConnectorError, "deny"):
            conn.call("read", {"key": "k"}, {}, path=self.path, actor="role:reviewer")
        self.assertEqual([c["action"] for c in fake.CALLS], ["read"], "only the allowed read ran")

    def test_a_malformed_stored_permission_is_refused_and_never_written_back(self):
        for bad in (5, "", 0, {}, ["x"], [{"effect": "allow", "action": "read"}]):
            with self.subTest(perms=bad):
                with open(self.path, encoding="utf-8") as f:
                    data = json.load(f)
                data["connectors"]["ops"]["perms"] = bad
                with open(self.path, "w", encoding="utf-8") as f:
                    json.dump(data, f)
                with self.assertRaisesRegex(registry.ConnectorError, "malformed"):
                    perms.set_rule(self.path, "ops", "allow", "read")
                with self.assertRaisesRegex(registry.ConnectorError, "malformed"):
                    perms.rules(self.path, "ops")
                with open(self.path, encoding="utf-8") as f:
                    self.assertEqual(json.load(f)["connectors"]["ops"]["perms"], bad, "the bad value is left as it was")

    def test_an_unopenable_lock_is_a_named_refusal_not_a_traceback(self):
        os.remove(self.path + ".lock")  # setUp's add made it; a directory in its place makes opening it fail
        os.mkdir(self.path + ".lock")
        with self.assertRaisesRegex(registry.ConnectorError, "lock"):
            perms.set_rule(self.path, "ops", "allow", "read")
        other = os.path.join(self.tmp, "other.json")
        os.mkdir(other + ".lock")
        with self.assertRaisesRegex(registry.ConnectorError, "lock"):
            registry.add(other, "chat", "fake")

    def test_a_store_hand_edited_past_the_cap_is_refused_and_left_as_it_was(self):
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        data["connectors"]["ops"]["perms"] = [
            {"effect": "allow", "action": "read", "actor": f"task:T-{i + 1}"} for i in range(perms.MAX_RULES + 1)]
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        with open(self.path, encoding="utf-8") as f:
            before = f.read()
        with self.assertRaisesRegex(registry.ConnectorError, "replace one"):
            perms.set_rule(self.path, "ops", "deny", "read", actor="role:reviewer")
        with self.assertRaisesRegex(registry.ConnectorError, "replace one"):
            perms.revoke(self.path, "ops", "read", actor="task:T-1")
        with open(self.path, encoding="utf-8") as f:
            self.assertEqual(f.read(), before)


class Verb(ForemanTestCase):
    """sampo connect allow, deny and who through the CLI."""

    def setUp(self):
        super().setUp()
        # A lane's session marks itself and refuses an allow (in_lane): these tests grant from the main checkout, so the
        # markers a lane run sets are cleared for them (T-10535: the class went red under a lane's test run only).
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        for key in ("SAMPO_LANE_CHILD", "FOREMAN_LANE_CHILD"):
            os.environ.pop(key, None)
        if (os.environ.get("FOREMAN_SESSION_ID") or "").startswith("lane-"):
            os.environ["FOREMAN_SESSION_ID"] = "sess-main"
        self.fm("init")
        self.fm("connect", "add", "ops", "--kind", "fake")

    def test_ask_and_revoke_change_only_the_named_rule(self):
        actor = "role:reviewer"
        self.fm("connect", "allow", "ops", "read")
        response = self.fm("connect", "ask", "ops", "read", "--for", actor, "--json")
        self.assertEqual(json.loads(response.stdout),
                         dict(connector="ops", action="read", actor=actor, effect="ask"))

        def answer():
            body = self.fm("connect", "who", "ops", "read", "--for", actor, "--json").stdout
            return json.loads(body)["answers"][actor]

        self.assertEqual(answer(), "ask")
        response = self.fm("connect", "revoke", "ops", "read", "--for", actor, "--json")
        self.assertEqual(json.loads(response.stdout),
                         dict(connector="ops", action="read", actor=actor, revoked=True))
        self.assertEqual(answer(), "allow")
        missing = self.fm("connect", "revoke", "ops", "read", "--for", actor, check=False)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("no rule", missing.stdout + missing.stderr)
        self.assertEqual(answer(), "allow")
        self.fm("connect", "revoke", "ops", "read")
        self.assertEqual(answer(), "ask")

    def test_a_lane_cannot_replace_or_remove_a_connector_denial(self):
        self.fm("connect", "deny", "ops", "send")
        for verb in ("ask", "revoke", "allow"):
            reply = self.fm("connect", verb, "ops", "send", env={"SAMPO_LANE_CHILD": "1"}, check=False)
            self.assertNotEqual(reply.returncode, 0, verb)
            self.assertIn("lane", reply.stdout + reply.stderr)
        self.assertEqual(json.loads(self.fm("connect", "who", "ops", "--json").stdout)["rules"],
                         [dict(effect="deny", action="send", actor="*")])

    def test_allow_deny_and_who_print_the_rules_and_the_answer(self):
        self.fm("connect", "allow", "ops", "read", "--for", "role:reviewer")
        self.fm("connect", "deny", "ops", "send")
        text = self.fm("connect", "who", "ops").stdout
        self.assertIn("role:reviewer", text)
        self.assertIn("allow", text)
        self.assertIn("deny", text)
        data = json.loads(self.fm("connect", "who", "ops", "send", "--json").stdout)
        self.assertEqual(data["answers"]["role:reviewer"], "deny", "deny wins over allow for send")
        self.assertEqual(data["answers"]["*"], "deny")
        one = json.loads(self.fm("connect", "who", "ops", "send", "--for", "task:T-10530", "--json").stdout)
        self.assertEqual(one["answers"], {"task:T-10530": "deny"}, "a task id gets the answer for itself")

    def test_a_bad_rule_is_refused_by_name_without_a_trace(self):
        r = self.fm("connect", "allow", "ops", "delete-everything", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("delete-everything", r.stdout + r.stderr)
        self.assertNotIn("allow", self.fm("connect", "who", "ops").stdout, "no rule was written")
