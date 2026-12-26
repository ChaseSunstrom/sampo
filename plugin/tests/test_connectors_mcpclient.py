"""T-10535 (c7 of T-10492): an MCP server is a connector. An `mcp` connector runs one stdio server from its configured command,
lists the server's tools as its actions, classes each tool read, act or send by its access.TOOL key (a tool with no key is
act), runs a tool through Connector.call, and stops the server when a call times out. The server is fixtures/fake_mcp_server.py."""
import json
import os
import re
import shlex
import sys
import time
import unittest
from unittest import mock

from helpers import ForemanTestCase

from sampo.connectors import mcpclient, perms, registry

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "fake_mcp_server.py")
COMMAND = f"{shlex.quote(sys.executable)} {shlex.quote(FIXTURE)}"


class PermissionFirst(unittest.TestCase):
    """T-12585. Neither discovery nor delivery can touch a server, even on a test failure."""
    def setUp(self):
        self.entry = {"kind": "mcp", "config": {"access.echo": "read"}, "secret_refs": ["FIXTURE_REF"], "perms": []}
        self.store = {"connectors": {"docs": self.entry}}
        self.enterContext(mock.patch.object(registry, "_load", return_value=self.store))
        self.lookup = self.enterContext(mock.patch.object(registry, "_secret", return_value="fixture-value"))
        self.discovery = self.enterContext(mock.patch.object(mcpclient.Mcp, "actions_for",
                                                            return_value={"echo": registry.Action("read")}))
        self.run_tool = self.enterContext(mock.patch.object(mcpclient.Mcp, "call", return_value={"ok": True}))
        self.conn = registry.get("fixture", "docs")

    def rule(self, effect, action):
        self.entry["perms"].append({"effect": effect, "action": action, "actor": "role:tester"})

    def invoke(self, action="echo"):
        return self.conn.call(action, {}, {}, path="fixture", actor="role:tester")

    def test_default_ask_and_stronger_refusals_never_resolve_or_discover(self):
        with self.assertRaisesRegex(registry.ConnectorError, "no rule allows"):
            self.invoke()
        self.rule("allow", "*")
        self.rule("ask", "echo")
        with self.assertRaisesRegex(registry.ConnectorError, "no rule allows"):
            self.invoke()
        self.rule("deny", "access:read")
        with self.assertRaisesRegex(registry.ConnectorError, "deny"):
            self.invoke()
        self.assertEqual(perms.who("fixture", "docs", "echo", "role:tester"), {"role:tester": "deny"})
        self.lookup.assert_not_called()
        self.discovery.assert_not_called()
        self.run_tool.assert_not_called()

    def test_allowed_actions_still_need_matching_discovery_and_a_secret(self):
        self.rule("allow", "access:read")
        self.lookup.return_value = ""
        with self.assertRaisesRegex(registry.ConnectorError, "needs the secret"):
            self.invoke()
        self.discovery.assert_not_called()
        self.lookup.return_value = "fixture-value"
        self.discovery.return_value = {}
        with self.assertRaisesRegex(registry.ConnectorError, "has no action"):
            self.invoke()
        self.discovery.return_value = {"echo": registry.Action("act")}
        with self.assertRaises(registry.ConnectorError):
            self.invoke()
        self.run_tool.assert_not_called()
        self.discovery.return_value = {"echo": registry.Action("read")}
        self.assertTrue(self.invoke()["ok"])
        self.run_tool.assert_called_once()
        self.assertEqual(self.run_tool.call_args.args[-1], {"FIXTURE_REF": "fixture-value"})

    def test_gateway_denied_or_off_never_looks_up_secrets_or_lists_tools(self):
        from sampo.connectors import gateway
        self.rule("deny", "access:read")
        with mock.patch.object(gateway, "_bounded") as run:
            for mode, effect in (("auto", "deny"), ("off", "allow")):
                self.entry["config"]["mode.echo"] = mode
                self.entry["perms"][0]["effect"] = effect
                res = gateway.call("fixture", "docs", "echo", {}, "role:tester", environ={})
                self.assertEqual(res.status, "denied")
            run.assert_not_called()
        self.lookup.assert_not_called()
        self.discovery.assert_not_called()

    def test_a_pending_call_waits_for_approval_before_discovery(self):
        from sampo.connectors import gateway
        with mock.patch.object(gateway, "_bounded") as run, mock.patch.object(gateway, "_store"):
            res = gateway.call("fixture", "docs", "echo", {}, "role:tester", environ={})
            self.assertEqual(res.status, "pending")
            run.assert_not_called()
        self.discovery.assert_not_called()

    def test_gateway_confirms_the_allowed_action_before_execution(self):
        from sampo.connectors import gateway
        self.rule("allow", "access:read")
        self.discovery.return_value = {}
        with mock.patch.object(gateway, "_bounded") as run:
            res = gateway.call("fixture", "docs", "echo", {}, "role:tester", environ={})
            self.assertEqual(res.status, "failed")
            self.assertIn("has no action", res.error)
            run.assert_not_called()

    def test_outbox_rejections_do_not_discover_send_parameters(self):
        from sampo.connectors import outbox
        self.entry["config"] = {"access.echo": "send", "mode.echo": "draft"}
        self.discovery.return_value = {"echo": registry.Action("send")}
        with mock.patch.object(outbox, "_locked", side_effect=AssertionError("must not store a draft")):
            with self.assertRaisesRegex(registry.ConnectorError, "no rule allows"):
                outbox.submit("fixture", "docs", "echo", {}, "role:tester", {})
            self.rule("deny", "access:send")
            with self.assertRaisesRegex(registry.ConnectorError, "deny"):
                outbox.submit("fixture", "docs", "echo", {}, "role:tester", {})
            self.entry["config"]["mode.echo"] = "auto"
            self.entry["perms"][0]["effect"] = "allow"
            with mock.patch.object(perms, "in_lane", return_value=True), self.assertRaises(registry.ConnectorError):
                outbox.submit("fixture", "docs", "echo", {}, "role:tester", {})
        self.lookup.assert_not_called()
        self.discovery.assert_not_called()
        self.run_tool.assert_not_called()

    def test_a_revoked_grant_leaves_the_dynamic_draft_held_without_discovery(self):
        from sampo.connectors import outbox
        self.entry["config"] = {"access.echo": "send", "mode.echo": "draft"}
        self.discovery.return_value = {"echo": registry.Action("send", ("text",))}
        self.rule("allow", "access:send")
        data = {}
        # T-14752. A person edits this draft after revocation, even when a lane runs the suite.
        self.enterContext(mock.patch.object(perms, "in_lane", return_value=False))
        self.enterContext(mock.patch.object(outbox, "_locked"))
        self.enterContext(mock.patch.object(outbox, "_load", return_value=data))
        save = self.enterContext(mock.patch.object(outbox, "_save"))
        self.enterContext(mock.patch.object(outbox, "_deliver", side_effect=AssertionError("no delivery")))
        draft = outbox.submit("fixture", "docs", "echo", {"text": "test"}, "role:tester", {})
        self.discovery.assert_called_once()
        save.assert_called_once()
        self.lookup.reset_mock()
        self.discovery.reset_mock()
        self.entry["perms"][0]["effect"] = "deny"
        with self.assertRaisesRegex(registry.ConnectorError, "deny"):
            outbox.edit("fixture", draft["id"], {"text": "updated"})
        with self.assertRaisesRegex(registry.ConnectorError, "deny"):
            outbox.send("fixture", draft["id"], {})
        save.assert_called_once()
        self.assertEqual(data["drafts"][draft["id"]]["status"], outbox.HELD)
        self.lookup.assert_not_called()
        self.discovery.assert_not_called()
        self.run_tool.assert_not_called()

    def test_a_changed_definition_cannot_lend_its_grant_to_an_old_server(self):
        self.entry["config"] = {"access.echo": "read", "command": "changed"}
        self.rule("allow", "*")
        with self.assertRaises(registry.ConnectorError):
            self.invoke()
        self.lookup.assert_not_called()
        self.discovery.assert_not_called()
        self.run_tool.assert_not_called()


class Stdio(ForemanTestCase):
    """An mcp connector over the fake stdio server, in a store path in the test's folder."""

    def setUp(self):
        super().setUp()
        self.path = os.path.join(self.tmp, "connectors.json")
        mcpclient.forget()
        registry.add(self.path, "docs", "mcp", config={"command": COMMAND, "access.echo": "read"})
        self.conn = registry.get(self.path, "docs")
        perms.set_rule(self.path, "docs", "allow", "*")

    def run_tool(self, conn, action, args):
        return conn.call(action, args, {}, path=self.path, actor="role:tester")

    def test_the_server_lists_its_tools_as_actions(self):
        self.assertEqual(set(self.conn.actions), {"echo", "pid", "hang", "fail"})

    def test_a_tool_with_an_access_key_is_that_class_and_one_without_is_act(self):
        self.assertEqual(self.conn.actions["echo"].access, "read")
        self.assertEqual(self.conn.actions["pid"].access, "act")
        self.assertEqual(self.conn.actions["hang"].access, "act")

    def test_an_access_key_that_is_not_a_class_is_refused_by_name(self):
        registry.add(self.path, "bad", "mcp", config={"command": COMMAND, "access.echo": "write"})
        bad = registry.get(self.path, "bad")
        with self.assertRaisesRegex(registry.ConnectorError, "write"):
            bad.call("echo", {}, {}, path=self.path, actor="role:tester")

    def test_a_tool_runs_through_the_connector_call_and_returns_its_text(self):
        out = self.run_tool(self.conn, "echo", {"text": "hi"})
        self.assertTrue(out["ok"])
        self.assertEqual(json.loads(out["text"]), {"text": "hi"})

    def test_a_tool_runs_through_the_gateway_in_a_child_and_no_verb_calls_the_connector_itself(self):  # T-12588
        from sampo.connectors import gateway
        ran, bounded = [], gateway._bounded

        def spy(conn, action, *a):
            ran.append((conn.name, action))
            return bounded(conn, action, *a)
        rows = []
        with mock.patch.object(gateway, "_bounded", spy), \
                mock.patch.object(registry.Connector, "call", side_effect=AssertionError("the direct call ran a tool")):
            res = gateway.call(self.path, "docs", "echo", {"text": "hi"}, "role:tester", environ={}, ledger=rows.append)
        self.assertEqual((res.status, json.loads(res.data["text"])), ("done", {"text": "hi"}), res)
        self.assertEqual((ran, len(rows)), ([("docs", "echo")], 1), "bounded in a child, and on the ledger")
        # Connector.call stays the permission check of the outbox, which delivers what a person approved: no other module uses it
        lib = os.path.dirname(os.path.dirname(os.path.abspath(registry.__file__)))
        direct = set()
        for folder, _, names in os.walk(lib):
            for name in names:
                if name.endswith(".py"):
                    with open(os.path.join(folder, name), encoding="utf-8") as f:
                        if re.search(r"\bconn(?:ector)?\._?call\(", f.read()):
                            direct.add(name)
        self.assertEqual(direct, {"outbox.py"})

    def test_a_tool_that_reports_an_error_comes_back_not_ok(self):
        out = self.run_tool(self.conn, "fail", {})
        self.assertFalse(out["ok"])
        self.assertEqual(out["text"], "boom")

    def test_the_server_is_stopped_after_the_call(self):
        pid = int(self.run_tool(self.conn, "pid", {})["text"])
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)

    def test_an_unknown_action_is_refused_by_name(self):
        with self.assertRaisesRegex(registry.ConnectorError, "has no action"):
            self.run_tool(self.conn, "nope", {})

    def test_a_tool_no_rule_allows_is_refused(self):
        perms.revoke(self.path, "docs", "*")
        with self.assertRaisesRegex(registry.ConnectorError, "no rule allows"):
            self.run_tool(self.conn, "echo", {})

    def test_a_command_that_does_not_start_is_refused_by_name(self):
        registry.add(self.path, "gone", "mcp", config={"command": "/nonexistent/nope-mcp-server"})
        perms.set_rule(self.path, "gone", "allow", "*")
        gone = registry.get(self.path, "gone")
        with self.assertRaisesRegex(registry.ConnectorError, "can't start"):
            gone.call("echo", {}, {}, path=self.path, actor="role:tester")

    def test_a_dead_server_starts_once_and_its_failure_is_named(self):  # T-13960
        registry.add(self.path, "dead", "mcp", config={"command": "/nonexistent/nope-mcp-server"})
        dead = registry.get(self.path, "dead")
        with mock.patch.object(mcpclient, "_Session", wraps=mcpclient._Session) as spawn:
            self.assertEqual(dead.actions, {}, "the listing fails: no actions")
            self.assertEqual(dead.actions, {}, "the next listing names the same failure")
            self.assertEqual(spawn.call_count, 1, "a dead server is not started again at each listing")
        self.assertIn("can't start", registry.listing_failure("dead"))
        self.assertIsNone(registry.listing_failure("docs"), "a listing that works keeps no failure")

    def test_the_doctor_handshake_names_a_server_that_does_not_answer(self):  # T-13960
        from sampo import doctor
        registry.add(self.path, "dead", "mcp", config={"command": "/nonexistent/nope-mcp-server"})
        self.assertEqual(doctor._mcp_handshake(self.conn), "", "the fake server answers its handshake")
        self.assertIn("can't start", doctor._mcp_handshake(registry.get(self.path, "dead")))

    def test_a_write_to_a_server_that_stops_reading_is_stopped_at_the_timeout(self):
        # The server answers its handshake, then never reads again: a request bigger than the pipe buffer must not block.
        started = time.monotonic()
        with self.assertRaisesRegex(registry.ConnectorError, "timed out"):
            with mcpclient._Session({"command": COMMAND + " --stall", "timeout": 1}, {}, 1.0) as s:
                s.handshake()
                s.send({"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"text": "x" * 300_000}})
        self.assertLess(time.monotonic() - started, 10)

    def test_a_hung_server_is_killed_at_the_timeout(self):
        registry.add(self.path, "slow", "mcp", config={"command": COMMAND, "timeout": 1})
        perms.set_rule(self.path, "slow", "allow", "*")
        slow = registry.get(self.path, "slow")
        pidfile = os.path.join(self.tmp, "hang.pid")
        started = time.monotonic()
        with self.assertRaisesRegex(registry.ConnectorError, "timed out"):
            slow.call("hang", {"pidfile": pidfile}, {}, path=self.path, actor="role:tester")
        self.assertLess(time.monotonic() - started, 10)
        with open(pidfile, encoding="utf-8") as f:
            pid = int(f.read())
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)


class DiskListing(unittest.TestCase):  # T-14078: a tool listing kept on disk for the window, dropped when a server refuses a call
    def test_a_new_process_reads_the_listing_from_disk_and_starts_no_server(self):
        import tempfile
        cfg = {"command": "fake-server", "access.ping": "read"}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(mcpclient.core, "state_dir", return_value=d), \
                mock.patch.object(mcpclient, "_listed", return_value=[("ping", ("x",))]) as listed:
            mcpclient._TOOLS.clear()
            first = mcpclient.Mcp().actions_for(cfg, {})
            mcpclient._TOOLS.clear()  # a new process has no memory of the listing
            second = mcpclient.Mcp().actions_for(cfg, {})
            self.assertEqual(listed.call_count, 1, "the second process reads the disk, not the server")
            self.assertEqual(second["ping"], registry.Action("read", ("x",)), "access comes from the config")
            self.assertEqual(set(first), set(second))
            with open(os.path.join(d, "mcp-tools", os.listdir(os.path.join(d, "mcp-tools"))[0]), encoding="utf-8") as f:
                self.assertNotIn("fake-server", f.read(), "no config value is stored")
