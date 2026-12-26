"""T-10554, T-10541, T-14941: the words and the queue wired to the stage table: the next-task pick passes over a task that waits for
the person and takes the next one, and each new verb is reached from the command line."""
# map-links: plugin/lib/sampo/core.py plugin/lib/sampo/cli.py plugin/lib/sampo/mcp.py plugin/lib/sampo/hitl.py
import json

from test_hitl_policy import Fixture

from sampo import core as c
from sampo import hitl


class Wired(Fixture):
    def waits(self, tid, autonomy="standard"):
        return c.waits_on_user(c.find_brief(self.p, tid), (), autonomy, self.p.root)

    def test_a_task_that_waits_at_a_stage_is_passed_over_and_the_next_is_free(self):
        first, second = self.task(), self.task()
        self.assertIsNone(self.waits(first))
        self.task_key(first, "build", "ask")
        self.assertIn("awaiting your yes at the build stage", self.waits(first))
        self.assertIsNone(self.waits(second))
        self.assertIn("awaiting your yes", self.waits(first, "full"), "the stage asks in full autonomy too")

    def test_a_large_plan_waits_by_default_and_the_persons_auto_frees_it(self):
        tid = self.task("M")
        b = c.find_brief(self.p, tid)
        b.meta["tier"] = "L"
        c.save_brief(self.p, b)
        self.assertEqual(self.waits(tid), "plan approval")
        self.project(plan="auto")
        self.assertEqual(self.waits(tid), "plan approval", "no words of the user's set that entry")
        self.settings(org_stages={"plan": "notify"})
        self.assertEqual(self.waits(tid), "plan approval", "an organization's tightening frees nothing")
        self.project(plan={"mode": "auto", "granted": "a-mac:plan"})
        self.assertEqual(self.waits(tid), "plan approval", "a key nobody spent here")
        c.update_meta(self.p, gate_grants=["a-mac:plan:project"])
        self.assertIsNone(self.waits(tid))
        self.project(plan="ask")
        self.assertEqual(self.waits(tid), "plan approval")

    def test_the_users_own_prompt_is_their_yes_the_moment_it_is_captured(self):
        self.project(intake="ask")
        words = "the mailer gives up when the server is busy"
        c.log_event(self.p, "prompt", data={"text": words, "mode": "default", "headless": False}, session="s-1", seal=c.prompt_sealer()[0])
        ids = [json.loads(self.fm("capture", "--new", "--anyway", text, "--json").stdout)["id"] for text in (words, words + " and delete it")]
        self.assertIsNone(self.waits(ids[0]))
        self.assertIn("intake stage", self.waits(ids[1]))

    def test_a_higher_tier_drops_a_plan_entry_no_words_set(self):
        tid = self.task()
        self.fm("gate", "set", "plan", "auto", "--task", tid)
        self.fm("task", "set", tid, "tier=L")
        self.assertNotIn("stage_plan", c.find_brief(self.p, tid).meta)

    def test_focus_a_lane_and_the_idle_start_hold_a_waiting_task_too(self):
        from sampo import lanes
        tid = self.task()
        b = c.find_brief(self.p, tid)
        self.assertTrue(lanes._idle_ready(b, set(), "standard", self.p.root))
        self.task_key(tid, "build", "ask")
        b = c.find_brief(self.p, tid)
        self.assertFalse(lanes._idle_ready(b, set(), "standard", self.p.root))
        r = self.fm("focus", tid, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("awaiting your yes at the build stage", r.stdout + r.stderr)
        r = self.fm("lane", "brief", tid, check=False)
        self.assertIn("awaiting your yes at the build stage", r.stdout + r.stderr)
        meta = c.find_brief(self.p, tid).meta
        self.assertFalse(meta.get("builder") or meta.get("lane"), "no builder was briefed")

    def test_a_plan_file_names_connectors_and_a_lane_may_not(self):
        import os
        tid = self.task()
        path = os.path.join(self.tmp, "plans.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump([{"id": tid, "replan": True, "criteria": ["it works :: true"], "steps": ["do it"], "connectors": ["ops:read"]}], f)
        self.fm("task", "plan", "--file", path)
        meta = c.find_brief(self.p, tid).meta
        self.assertEqual((meta["connectors"], "connectors_ok" in meta), (["ops:read"], False))

    def test_the_new_words_reach_their_verbs(self):
        self.project(build="ask")
        tid = self.task()
        out = self.fm("gate", "pending").stdout
        self.assertIn(f"build    {tid} task", out)
        (card,) = hitl.pending_asks(self.p)
        self.assertNotEqual(self.fm("gate", "answer", card["id"], "yes", check=False).returncode, 0, "a pipe is no person")
        self.assertIn("opened build", self.fm("gate", "log").stdout)
        self.assertIn("Rule", self.fm("gate", "rules", "ask", "plan", "FIX").stdout)
        self.assertIn("No joint plan", self.fm("bus", "plan").stdout)
        self.fm("orders", "add", "--at", "mon-fri 09:00", "--tz", "Europe/Berlin", "Read the mail")
        self.assertIn("at mon-fri 09:00 Europe/Berlin", self.fm("orders", "list").stdout)
        self.assertNotEqual(self.fm("orders", "add", "--at", "25:00", "x", check=False).returncode, 0)

    def test_connector_call_works_for_the_active_task_alone(self):
        from sampo import mcp
        from sampo.connectors import fake, perms, registry  # noqa: F401  registers the fake kind
        path = registry.store_path(self.p)
        registry.add(path, "ops", "fake")
        text, bad = mcp._call(self.p, "connector_call", {"connector": "ops", "action": "read"})
        self.assertEqual((bad, "no active task" in text), (True, True))
        tid = self.task()
        b = c.find_brief(self.p, tid)
        b.meta.update(status="active", connectors=["ops:read"], connectors_ok=["ops:read"])
        c.save_brief(self.p, b)
        c.update_meta(self.p, connector_tasks={tid: ["ops:read"]})  # the yes, where a worker cannot write it
        perms.set_rule(path, "ops", "allow", "read", f"task:{tid}")
        text, bad = mcp._call(self.p, "connector_call", {"connector": "ops", "action": "read", "args": {"key": "k"}})
        self.assertEqual((bad, json.loads(text)["status"]), (False, "done"))
        self.assertTrue(mcp._call(self.p, "connector_call", {"connector": "ops", "action": "act"})[1])
