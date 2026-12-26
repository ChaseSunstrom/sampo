"""T-10541: a task uses the connectors its brief's line names, with the rights the line narrows; the caller's own task is read from
the checkout it runs in; a sensitive project's tasks use none. T-10554: the outward stage holds or refuses a call, never frees one."""
import json
from types import SimpleNamespace
from unittest import mock

from helpers import ForemanTestCase

from sampo import core as c, hitl
from sampo.connectors import fake, gateway, perms, registry, taskuse


class TaskUse(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.fm("init")
        self.p = c.find_project(self.repo)
        self.path = registry.store_path(self.p)
        fake.reset()
        registry.add(self.path, "ops", "fake")
        registry.add(self.path, "other", "fake")
        self.tid = json.loads(self.fm("task", "new", "a thing", "--type", "FEATURE", "--tier", "S", "--json").stdout)["id"]

    def ran(self):
        """The actions that ran, from the ledger: the gateway calls a kind in a child process, so fake.CALLS stays empty here."""
        return [e["data"]["action"] for e in c.ledger_events(self.p, ["connector_call"]) if e["data"]["status"] == "done"]

    def line(self, *entries, approved=True):
        b = c.find_brief(self.p, self.tid)
        b.meta["connectors"] = list(entries)
        if approved:
            b.meta["connectors_ok"] = list(entries)
            self.record(*entries)
        c.save_brief(self.p, b)

    def record(self, *entries):
        """What a person's yes leaves beside the brief, where a worker's code can't write."""
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            taskuse.give(meta, self.tid, entries)
            c.write_meta(self.p, meta)

    def given(self):
        return c.read_meta(self.p).get(taskuse.GIVEN, {}).get(self.tid)

    def use(self, *words, **more):
        return taskuse.cmd_use(SimpleNamespace(project=self.p.slug, json=True), list(words))

    def test_a_line_nobody_approved_narrows_and_frees_nothing(self):  # review of S-A6
        perms.set_rule(self.path, "ops", "allow", "*", f"task:{self.tid}")
        self.line("ops:read", approved=False)
        self.assertEqual(self.call().status, "pending", "the rules count only for a line the person gave")
        self.assertEqual(self.call(action="act").status, "denied")
        b = c.find_brief(self.p, self.tid)
        b.meta["connectors_ok"] = ["ops:read"]
        b.meta["connectors"] = ["ops:read", "ops:act"]
        c.save_brief(self.p, b)
        self.assertEqual(self.call().status, "pending", "a brief alone, which a worker can write, is no yes")
        self.record("ops:read")
        self.assertEqual(self.call().status, "done")
        self.assertEqual(self.call(action="act").status, "pending", "an entry added later is not in their yes")

    def test_only_a_person_at_a_terminal_adds_an_entry(self):  # review of S-A6
        with mock.patch.object(hitl, "agent_session", return_value="an agent"), self.assertRaises(c.PolicyError):
            self.use(self.tid, "ops:read")
        self.assertEqual(taskuse.line_of(c.find_brief(self.p, self.tid)), [])
        self.line("ops:read", "other")
        with mock.patch.object(hitl, "agent_session", return_value="an agent"):
            self.use(self.tid, "other", "--off")
        self.assertEqual(taskuse.line_of(c.find_brief(self.p, self.tid)), [("ops", "read")], "taking one off is free")

    def test_a_plan_file_proposes_a_line_and_a_yes_to_that_plan_gives_it(self):  # review of S-A6
        b = c.find_brief(self.p, self.tid)
        with mock.patch.object(c, "caller_is_lane", return_value=True):
            self.assertIn("lane", taskuse.plan_problem(["ops:read"]))
        self.assertIn("NAME", taskuse.plan_problem(["not a name!"]))
        self.assertEqual(taskuse.plan_problem(["ops:read"]), "")
        b.meta["status"] = "planned"
        b.add_ac("it works", "true")
        b.add_step("do it")
        before = hitl.task_subject(b, "plan")
        taskuse.propose(b, ["ops:read"])
        self.assertNotEqual(hitl.task_subject(b, "plan"), before, "a yes to a plan covers its line")
        c.save_brief(self.p, b)
        c.update_meta(self.p, stages={"plan": "ask"})
        perms.set_rule(self.path, "ops", "allow", "read", f"task:{self.tid}")
        self.assertEqual(self.call().status, "pending")
        (card,) = hitl.file_asks(self.p)
        self.assertEqual(card["params"]["connectors"], "ops:read", "the ask shows the line")
        self.assertIn("it would use ops:read", self.typed("good morning"))
        self.assertIn("answered: yes", self.typed(f"yes {card['id']}"))
        self.assertEqual(self.call().status, "done")

    def typed(self, text):
        with c.lock(self.p.dir):
            meta = c.read_meta(self.p)
            notes = " ".join(hitl.resolve_asks(self.p, meta, text, doubt=lambda: ""))
            c.write_meta(self.p, meta)
        return notes

    def planned(self, *entries, tier="S"):
        """The open plan ask of the task with this line."""
        b = c.find_brief(self.p, self.tid)
        b.meta.update(status="planned", tier=tier, connectors=list(entries))
        b.add_ac("it works", "true")
        b.add_step("do it")
        c.save_brief(self.p, b)
        c.update_meta(self.p, stages={"plan": "ask"})
        return hitl.file_asks(self.p)[0]["id"]

    LONG = [f"connector-with-a-long-name-{i:02d}:action-with-a-very-long-name-that-goes-on-{i:02d}" for i in range(20)]

    def test_a_yes_gives_a_line_only_when_all_of_it_was_shown(self):  # security review of S-A6
        ask = self.planned(*self.LONG)
        said = self.typed("good morning")
        self.assertIn("20 connector entries, all hidden here", said)
        self.assertNotIn("connector-with", said, "a part of a list reads like all of it")
        self.assertIn("not answered", self.typed(f"yes {ask}"))
        meta = c.find_brief(self.p, self.tid).meta
        self.assertNotIn("connectors_ok", meta)
        self.assertIn("plan stage", hitl.task_wait(c.find_brief(self.p, self.tid)))
        with mock.patch.object(hitl, "_person_here", return_value=""):
            args = SimpleNamespace(project=self.p.slug, json=False, action="pending", words=[], task=None)
            with mock.patch("sampo.cli.out") as out:
                hitl.cmd_gate(args)
            for entry in self.LONG:
                self.assertIn(entry, out.call_args.args[2])
        self.assertIn("answered: yes", self.typed(f"yes {ask}"))
        self.assertEqual(c.find_brief(self.p, self.tid).meta["connectors_ok"], self.LONG)

    def test_a_first_yes_to_a_line_nobody_showed_shows_it(self):  # security review of S-A6
        ask = self.planned("ops:read", "other:act")
        said = self.typed(f"yes {ask}")
        self.assertIn("not answered", said)
        self.assertIn("ops:read, other:act", said)
        self.assertIn("answered: yes", self.typed(f"yes {ask}"))

    def test_a_channel_names_the_whole_line_or_how_much_it_hides(self):  # security review of S-A6
        sent = []
        self.enterContext(mock.patch.dict(hitl.CHANNELS))
        hitl.register("fake", lambda p, card, text: sent.append(text))
        self.planned(*self.LONG)
        c.update_meta(self.p, stages={"plan": {"mode": "ask", "channels": ["fake"]}})
        hitl.file_asks(self.p)
        self.assertIn("20 connector entries, all hidden here", sent[-1])
        self.assertIn("sampo gate answer", sent[-1])
        self.assertFalse(hitl.pending_asks(self.p)[0].get("shown"))

    def test_a_no_takes_back_what_an_earlier_yes_gave(self):  # security review of S-A6
        ask = self.planned("ops:read", tier="L")
        self.typed("good morning")
        self.typed(f"yes {ask}")
        meta = c.find_brief(self.p, self.tid).meta
        self.assertEqual((meta["approved"], meta["connectors_ok"], self.given()), (True, ["ops:read"], ["ops:read"]))
        self.assertIn("answered: no", self.typed(f"no {ask}"))
        b = c.find_brief(self.p, self.tid)
        self.assertEqual({k for k in ("approved", "approved_ask", "connectors_ok") if b.meta.get(k)}, set())
        self.assertIn("taken back", b.section("Log"))
        self.assertIsNone(self.given())
        self.assertEqual(self.call().status, "pending")
        b.meta["approved"] = True  # the user's yes by another way
        c.save_brief(self.p, b)
        self.typed(f"no {ask}")
        self.assertTrue(c.find_brief(self.p, self.tid).meta["approved"], "that one is not this ask's to take")

    def call(self, connector="ops", action="read", task=None, own=True):
        b = c.find_brief(self.p, self.tid)
        args = {"key": "k", "value": "v"} if action == "act" else {"key": "k"}
        with mock.patch.object(taskuse, "own_task", return_value=b if own else None):
            return taskuse.call(self.p, task or self.tid, connector, action, args)

    def test_the_line_lets_a_task_call_what_it_names_and_nothing_else(self):
        self.line("ops:read")
        for name in ("ops", "other"):
            perms.set_rule(self.path, name, "allow", "*", f"task:{self.tid}")
        self.assertEqual(self.call().status, "done")
        for connector, action in (("ops", "act"), ("other", "read")):
            res = self.call(connector, action)
            self.assertEqual((res.status, "connectors line" in res.error), ("denied", True))
        self.assertEqual(self.ran(), ["read"])

    def test_the_line_gives_no_right_the_rules_do_not(self):
        self.line("ops")
        self.assertEqual(self.call().status, "pending", "no rule: a person is asked")
        perms.set_rule(self.path, "ops", "deny", "read", f"task:{self.tid}")
        self.assertEqual(self.call().status, "denied")
        self.assertEqual(self.ran(), [])

    def test_a_claimed_task_and_a_task_with_no_line_ask_a_person(self):
        perms.set_rule(self.path, "ops", "allow", "read", f"task:{self.tid}")
        self.assertEqual(self.call().status, "pending", "no line, no rights of its own")
        self.line("ops:read")
        self.assertEqual(self.call(own=False).status, "pending", "the id is only a claim here")
        self.assertEqual(self.ran(), [])

    def test_a_line_that_can_not_be_read_covers_nothing(self):
        self.line("not a name!")
        self.assertEqual(self.call().status, "denied")

    def test_a_sensitive_project_serves_nothing(self):
        self.line("ops")
        perms.set_rule(self.path, "ops", "allow", "*")
        c.update_meta(self.p, sensitive=True)
        self.assertEqual(self.call().status, "denied")

    def test_use_sets_the_line_and_refuses_an_unknown_connector(self):
        self.assertNotEqual(self.fm("connect", "use", self.tid, "ops:read", check=False).returncode, 0, "a pipe is no person")
        with mock.patch.object(hitl, "_person_here", return_value=""):
            self.use(self.tid, "ops:read")
            self.assertEqual(taskuse.line_of(c.find_brief(self.p, self.tid)), [("ops", "read")])
            self.assertEqual((c.find_brief(self.p, self.tid).meta["connectors_ok"], self.given()), (["ops:read"], ["ops:read"]))
            with self.assertRaises(registry.ConnectorError):
                self.use(self.tid, "nosuch")
        self.fm("connect", "use", self.tid, "--off")
        meta = c.find_brief(self.p, self.tid).meta
        self.assertFalse({"connectors", "connectors_ok"} & set(meta))
        self.assertIsNone(self.given())


class OutwardStage(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.path = self.tmp + "/connectors.json"
        fake.reset()
        registry.add(self.path, "ops", "fake", config={"mode.act": "auto"})
        perms.set_rule(self.path, "ops", "allow", "*")

    def call(self, action, outward):
        args = {"key": "k", "value": "v"} if action == "act" else {"key": "k"}
        return gateway.call(self.path, "ops", action, args, "role:x", outward=outward).status

    def test_it_holds_or_refuses_what_acts_and_leaves_reads_alone(self):
        self.assertEqual([self.call("act", mode) for mode in (None, "auto", "notify", "ask", "off")],
                         ["done", "done", "done", "pending", "denied"])
        self.assertEqual([self.call("read", mode) for mode in ("ask", "off")], ["done", "done"])
