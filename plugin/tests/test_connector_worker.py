"""An unattended worker and the tools of `sampo mcp`: the server runs outside the worker's sandbox, so what its tools may do is
kept in files the worker can't write, every tool that writes, sends or grants is judged by the PreToolUse hook, and a worker
calls only the connector a person gave its task."""
# map-links: plugin/lib/sampo/hooks.py plugin/lib/sampo/mcp.py plugin/lib/sampo/serve.py plugin/lib/sampo/connectors/taskuse.py plugin/hooks/hooks.json
import json
import os
import re
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c, hooks, mcp, serve
from sampo.connectors import fake, gateway, outbox, perms, registry, taskuse

# What each tool of the server does. A new tool goes red here until somebody says which it is; the write tools T-13192 brings
# are named already.
READS = {"state", "next", "profile", "recall", "research_list", "research_read", "task_show", "checks", "find", "lib_suggest",
         "lib_search", "lib_show", "outline", "impact", "why", "sym", "fail", "logs", "data", "trace", "out", "exam_scorecard",
         "genesis_status", "triggers", "goal", "calibration", "which", "proof", "grants", "card_find", "card_show",
         "card_call",  # a read card, refused twice when it writes, and run in the cards' own jail
         "batch"}  # refuses every tool below by name
WRITES = {"connector_call": "sends", "do": "runs a routine's verbs", "decide": "sends its prompt to a model and books it",
          "task_new": "writes", "task_log": "writes", "task_set": "writes, grants", "task_ac": "writes", "task_evidence": "runs",
          "task_finish": "runs", "capture": "writes", "intake": "writes", "lane": "writes",
          "tree": "starts and stops a paid job (its status, plan and list only read)"}


class EveryTool(ForemanTestCase):
    def test_every_tool_that_writes_sends_or_grants_is_judged_by_the_hook(self):
        with open(os.path.join(c.PLUGIN_ROOT, "hooks", "hooks.json"), encoding="utf-8") as f:
            rows = [r for r in json.load(f)["hooks"]["PreToolUse"] if r.get("matcher")]
        served = {t[0] for t in mcp.TOOLS} | {t[0] for t in getattr(mcp, "WRITES", ())}
        self.assertEqual(served - READS - set(WRITES), set(), "say in this test what a new tool does")
        for name in WRITES:
            with self.subTest(tool=name):
                seen = [r for r in rows if re.fullmatch(r["matcher"], hooks.MCP_PREFIX + name)]
                self.assertTrue(seen, "no PreToolUse matcher names it")
                self.assertEqual({h.get("onFailure") for r in seen for h in r["hooks"]}, {"block"})
        self.assertLessEqual(set(WRITES) & {t[0] for t in mcp.TOOLS}, set(mcp.BATCH_REFUSED), "batch would carry it unseen")


class _Worker(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.path = registry.store_path(self.p)
        fake.reset()
        registry.add(self.path, "ops", "fake")
        self.tid = self.task()
        perms.set_rule(self.path, "ops", "allow", "*", f"task:{self.tid}")

    def task(self, kind="FEATURE", status="active"):
        tid = json.loads(self.fm("task", "new", "a thing", "--type", kind, "--tier", "S", "--json").stdout)["id"]
        self.brief(tid, status=status)
        return tid

    def brief(self, tid, **keys):
        b = c.find_brief(self.p, tid)
        b.meta.update(keys)
        c.save_brief(self.p, b)

    def give(self, tid, *entries):
        """What `sampo connect use` by the person leaves: the brief's line, and the record a worker can't write."""
        self.brief(tid, connectors=list(entries), connectors_ok=list(entries))
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            taskuse.give(meta, tid, entries)
            c.write_meta(self.p, meta)

    def judged(self, name="connector_call", /, env=None, **ti):
        """The hook's refusal of the call, or "" when it lets it through."""
        ti = ti or {"connector": "ops", "action": "read"}
        r = self.hook("PreToolUse", {"tool_name": hooks.MCP_PREFIX + name, "tool_input": ti}, env=env)
        said = json.loads(r.stdout)["hookSpecificOutput"] if r.stdout.strip() else {}
        if said.get("permissionDecision") == "deny":
            return said["permissionDecisionReason"]
        return r.stderr if r.returncode else ""

    def as_worker(self, tid=None):
        return {"FOREMAN_UNATTENDED": "1", "FOREMAN_DRIVE_TASK": tid or self.tid}


class DenyList(_Worker):
    def test_the_connectors_and_what_waits_for_a_yes_are_never_a_workers_to_write(self):
        other = os.path.join(c.projects_dir(), "other")
        os.makedirs(other)
        before = registry.list_all(self.path)
        denied = serve._sandbox_denied(self.p, "")
        for path in (self.path, os.path.join(other, registry.FILE), gateway.pending_path(self.path), outbox.outbox_path(self.path)):
            with self.subTest(path=path):
                self.assertIn(path, denied)
                self.assertTrue(os.path.isfile(path), "a deny binds only what is there")
        self.assertNotIn(os.path.join(other, gateway.PENDING), denied, "no connector there, so nothing held could run")
        self.assertEqual(registry.list_all(self.path), before, "a store that is there stays as it is")
        self.assertEqual(registry.list_all(os.path.join(other, registry.FILE)), [])
        self.assertEqual((gateway.pending(self.path), outbox.held(self.path)), ([], []))


class ConnectorCall(_Worker):
    def test_a_worker_calls_only_what_a_person_gave_its_task(self):
        self.assertIn("connect use", self.judged(env=self.as_worker()), "a task with no line")
        self.brief(self.tid, connectors=["ops"], connectors_ok=["ops"])
        self.assertIn("connect use", self.judged(env=self.as_worker()), "a line the worker's own code can write gives nothing")
        self.give(self.tid, "ops:read")
        self.assertEqual(self.judged(env=self.as_worker()), "")
        self.assertIn("connect use", self.judged(env=self.as_worker(), connector="ops", action="act"))
        self.assertIn("connect use", self.judged(env=self.as_worker(), connector="none", action="read"), "one that can't be read")

    def test_a_worker_never_calls_for_another_task(self):
        mine = self.task(status="queued")
        self.give(self.tid, "ops")
        self.assertIn(mine, self.judged(env=self.as_worker(mine)), "the active task here is not the one it was started for")

    def test_the_server_refuses_the_worker_too(self):
        def call():
            return json.loads(mcp._call(self.p, "connector_call", {"connector": "ops", "action": "read"})[0])["status"]
        self.brief(self.tid, connectors=["ops"], connectors_ok=["ops"])
        self.assertEqual(call(), "pending", "a person's session: the call waits for them")
        with mock.patch.dict(os.environ, self.as_worker()):
            self.assertEqual(call(), "denied")
            self.give(self.tid, "ops:read")
            self.assertEqual(call(), "done")

    def test_it_is_judged_as_an_upload_is(self):
        self.assertEqual(self.judged(), "", "a person's own session")
        key = "sk-ant-" + "api03-" + "Zq8" * 30
        self.assertIn("secret", self.judged(connector="ops", action="send", args={"to": "x", "text": key}))
        self.assertIn("can't read", self.judged(connector=["ops"], action="read"))
        c.update_meta(self.p, sensitive=True)
        self.assertIn("sensitive", self.judged())
        self.assertIn("sensitive", self.judged("decide", kind="k", prompt="q", choices=["a", "b"]))

    def test_a_task_without_code_sends_nothing_a_person_has_not_seen(self):
        self.brief(self.tid, status="queued")
        self.task(kind="MESSAGE")
        self.assertEqual(self.judged(), "", "a read is no send")
        self.assertEqual(self.judged(connector="ops", action="send"), "", "its mode is ask: a person sees it first")
        registry.add(self.path, "auto", "fake", {"mode.send": "auto"})
        self.assertIn("can't send", self.judged(connector="auto", action="send"))

    def test_a_check_that_fails_refuses(self):
        with mock.patch.object(taskuse, "refusal", side_effect=RuntimeError("x")), mock.patch.object(hooks, "log_error"):
            why = hooks._server_tool_denial({"tool_name": hooks.MCP_PREFIX + "connector_call", "cwd": self.repo,
                                             "tool_input": {"connector": "ops", "action": "read"}})
        self.assertIn("refused", why)


class Routines(_Worker):
    def test_a_worker_runs_a_routine_in_its_sandbox_and_not_through_the_server(self):
        self.assertIn("Bash", self.judged("do", env=self.as_worker(), name="mod-test"))
        with mock.patch.dict(os.environ, self.as_worker()), mock.patch.object(mcp, "_fm", return_value=("ran", False)) as ran:
            text, bad = mcp._call(self.p, "do", {"name": "mod-test"})
        self.assertEqual((bad, "Bash" in text, ran.called), (True, True, False))

    def test_a_routine_is_judged_as_the_command_it_is(self):
        pl = {"tool_name": hooks.MCP_PREFIX + "do", "tool_input": {"name": "sweep-lanes"}}
        self.assertTrue(hooks.mcp_write_as_bash(pl))
        self.assertEqual((pl["tool_name"], pl["tool_input"]["command"], pl["via"]), ("Bash", "sampo do sweep-lanes", "MCP"))
        self.assertEqual(self.judged("do", name="sweep-lanes"), "")
