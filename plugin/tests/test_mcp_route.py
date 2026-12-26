"""T-13185: Sampo's reads go through its MCP server. A Bash call that runs a read the MCP server also serves (task show,
state, find, which, recall, why, sym, outline, logs, checks) gets a one-line note naming the MCP tool, once per session
per verb, and is never blocked; each such read is counted by route (cli or mcp) in the ledger."""
import json
import os
import unittest

from helpers import ForemanTestCase

from sampo import core as c


def bash(cmd, sid="t13185-s1"):
    return {"session_id": sid, "tool_name": "Bash", "tool_input": {"command": cmd}}


class McpRouteNudge(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")

    def test_nudge_names_the_mcp_tool_once_per_session_per_verb(self):
        from sampo import hooks
        note = hooks._mcp_route_note(bash("sampo task show T-0001 --full"))
        self.assertIn("`mcp__plugin_sampo_sampo__task_show`", note)
        self.assertNotIn("\n", note, "one line")
        self.assertEqual(hooks._mcp_route_note(bash("sampo task show T-0002")), "", "once per session per verb")
        self.assertIn("`mcp__plugin_sampo_sampo__state`", hooks._mcp_route_note(bash("sampo state")),
                      "another verb is named on its first run")
        self.assertIn("`mcp__plugin_sampo_sampo__find`", hooks._mcp_route_note(bash("fm find --rank", sid="t13185-s2")),
                      "another session is told again, and the fm alias counts")

    def test_nudge_stays_silent_on_verbs_the_server_does_not_serve(self):
        from sampo import hooks
        for cmd in ("sampo next", "sampo task new FIX:x --tier S", "sampo task finish T-0001", "git status",
                    "grep -rn sampo ."):
            self.assertEqual(hooks._mcp_route_note(bash(cmd, sid="t13185-quiet")), "", cmd)

    def test_nudge_reads_a_chain_and_never_the_flags_or_ids(self):
        from sampo import hooks
        note = hooks._mcp_route_note(bash("cd /x && sampo which lint | head -3; sampo logs --tail 5", sid="t13185-chain"))
        self.assertIn("`mcp__plugin_sampo_sampo__which`", note)
        self.assertIn("`mcp__plugin_sampo_sampo__logs`", note)
        self.assertNotIn("lint", note)
        self.assertNotIn("--tail", note)

    def test_the_call_is_never_blocked(self):
        for cmd in ("sampo task show T-0001", "sampo state"):
            proc = self.hook("PreToolUse", bash(cmd, sid="t13185-block"))
            self.assertEqual(proc.returncode, 0, cmd)
            self.assertNotIn('"permissionDecision": "deny"', proc.stdout, cmd)
            self.assertNotIn('"decision": "block"', proc.stdout, cmd)
        named = self.hook("PreToolUse", bash("sampo task show T-0009", sid="t13185-named"))
        self.assertIn("mcp__plugin_sampo_sampo__task_show", named.stdout, "the hook names the tool")


class McpRouteCount(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)

    def route_rows(self):
        path = os.path.join(self.p.dir, "ledger.jsonl")
        with open(path, encoding="utf-8") as f:
            rows = [json.loads(x) for x in f if x.strip()]
        return [r for r in rows if r.get("event") == "read_route"]

    def test_count_reads_by_route_per_session(self):
        from sampo import hooks
        hooks._read_route(bash("sampo state && sampo task show T-1", sid="t13185-c1"), self.p)
        hooks._read_route({"session_id": "t13185-c1", "tool_name": "mcp__plugin_sampo_sampo__find",
                           "tool_input": {"query": "x"}}, self.p)
        hooks._read_route(bash("sampo next", sid="t13185-c2"), self.p)  # not a served read: no row
        hooks._read_route(bash("sampo task finish T-1", sid="t13185-c2"), self.p)
        got = sorted((r["session_id"], r["data"]["route"], r["data"]["read"]) for r in self.route_rows())
        self.assertEqual(got, [("t13185-c1", "cli", "state"), ("t13185-c1", "cli", "task_show"),
                               ("t13185-c1", "mcp", "find")])

    def test_count_comes_from_the_pretooluse_hook_too(self):
        self.hook("PreToolUse", bash("sampo outline plugin/lib/sampo/hooks.py", sid="t13185-hook"))
        rows = [r for r in self.route_rows() if r["session_id"] == "t13185-hook"]
        self.assertEqual([(r["data"]["route"], r["data"]["read"]) for r in rows], [("cli", "outline")])
        self.assertNotIn("hooks.py", json.dumps(rows), "the command's text is never kept")


class McpRouteShare(unittest.TestCase):
    def test_the_line_gives_the_mcp_share_of_the_served_reads(self):  # T-13185: cost --route-share
        from sampo import cost
        rows = [{"event": "read_route", "data": {"route": r, "read": "x"}} for r in ("cli", "cli", "cli", "mcp")]
        rows += [{"event": "read_route", "data": "not a route"}, "not a row"]  # a malformed row counts for neither route
        self.assertEqual(cost.route_line(rows), "reads the MCP server serves: 1 of 4 by MCP (25%), 3 by the CLI")
        self.assertEqual(cost.route_line([]), "no reads the MCP server serves in the window")
