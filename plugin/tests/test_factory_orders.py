"""T-12761: orders from the Factory's page to a machine: who may give one, what a machine takes, and that each runs at most once."""
import json
import os
import sys
import time
from unittest import mock

from helpers import ForemanTestCase, busy_factor
from test_factory_web import HubCase

from sampo import core
from sampo.factory import orders, targets
from sampo.factory.machines import Machines

JOBS = targets.JOBS_PATH
LANES = [{"task": "T-7", "title": "Search box", "project": "shop", "stage": "review"}]
QUEUE = [{"id": "T-8", "title": "Opening hours", "project": "shop"}]


class Orders(HubCase):
    def setUp(self):
        super().setUp()
        self.mid, self.token = self.enroll(self.acme)
        self.report(["raise", "hold", "merge", "pause"])

    def enroll(self, org):
        hub = Machines(self.store)
        got = hub.enroll(hub.issue_enrollment(org), "box-" + org[:6])
        return got["machine_id"], got["token"]

    def report(self, takes, **more):
        Machines(self.store).report(self.token, self.mid, {"sessions": [], "lanes": LANES, "trains": [], "tasks": {}, "queue": QUEUE, "orders": takes, **more})

    def give(self, token=None, machine=None, org=None, **body):
        status, _, raw = self.call("POST", "/api/v1/orgs/%s/machines/%s/orders" % (org or self.acme, machine or self.mid), token=token or self.acme_token, body=body)
        return status, self.json_of(raw)

    def shown(self):
        return self.json_of(self.call("GET", "/api/v1/orgs/%s/orders" % self.acme, token=self.acme_token)[2])["orders"]

    def pull(self, token=None):
        status, _, raw = self.call("POST", JOBS, token=token or self.token, body={})
        return status, self.json_of(raw)

    def test_an_order_goes_to_its_machine_and_its_result_comes_back(self):
        status, got = self.give(action="hold", project="shop", task="T-7")
        self.assertEqual((status, got["order"]["state"]), (201, "waiting"), got)
        oid = got["order"]["id"]
        other, other_token = self.enroll(self.acme)
        self.assertEqual(self.pull(other_token)[1], {"jobs": []}, "another machine's")
        for _ in range(2):  # given again until its result is in: the machine's journal runs it once
            self.assertEqual(self.pull()[1]["jobs"], [{"id": oid, "seq": 1, "op": "hold", "kind": "sampo", "spec": {"project": "shop", "task": "T-7"}}])
        self.assertEqual(self.shown()[0]["state"], "sent")
        post = lambda token, body: self.call("POST", "%s/%s/result" % (JOBS, oid), token=token, body=body)[0]
        self.assertEqual(post(other_token, {"ok": True}), 404)
        self.assertEqual(post(self.token, {"ok": "yes"}), 400)
        self.assertEqual(post(self.token, {"ok": True, "output": "T-7 blocked\x1b[2J\n"}), 200)
        self.assertEqual(post(self.token, {"ok": False, "output": "again"}), 200)
        row = self.shown()[0]
        self.assertEqual((row["state"], row["output"], row["task"], row["machine_name"]), ("done", "T-7 blocked[2J", "T-7", "box-" + self.acme[:6]), "the first answer stands")
        self.assertEqual(self.pull()[1], {"jobs": []})
        self.assertEqual([a for a, in self.store.query("SELECT action FROM audit WHERE action LIKE 'machine.order%' ORDER BY seq")], ["machine.order", "machine.order.result"])

    def test_who_may_give_which_order(self):
        want = {"viewer": (403, 403), "member": (403, 403), "maintainer": (201, 403), "admin": (201, 201), "owner": (201, 201)}
        for role, (hold, merge) in want.items():
            with self.subTest(role=role):
                token = self.issue(self.acme_token, self.add_member("m-" + role, role)) if role != "owner" else self.acme_token
                self.assertEqual(self.give(token, action="hold", project="shop", task="T-7")[0], hold)
                self.assertEqual(self.give(token, action="merge", project="shop", task="T-7")[0], merge)
        self.assertIn(self.give(self.beta_token, action="hold", project="shop", task="T-7")[0], (403, 404), "another org's owner")
        self.assertEqual(self.call("POST", JOBS, token=self.acme_token, body={})[0], 401, "a member's token is no machine's")

    def test_only_what_the_machine_takes_and_reported(self):
        for body, status, code in (({"action": "rm"}, 400, "invalid"), ({"action": ["hold"]}, 400, "invalid"), ({"action": "resume"}, 409, "not_taken"),
                                   ({"action": "hold", "project": "shop", "task": "T-9"}, 404, "not_found"),
                                   ({"action": "hold", "project": "other", "task": "T-7"}, 404, "not_found"),
                                   ({"action": "hold", "project": None, "task": "T-7"}, 404, "not_found"),
                                   ({"action": "hold", "project": "shop", "task": "--force"}, 404, "not_found")):
            with self.subTest(body=body):
                got = self.give(**body)
                self.assertEqual((got[0], got[1]["error"]["code"]), (status, code))
        self.assertEqual(self.give(action="raise", project="shop", task="T-8")[0], 201, "a queued task")
        self.assertEqual(self.give(action="pause")[1]["order"]["task"], None)
        self.report([])
        self.assertEqual(self.give(action="pause")[0], 409)
        self.assertEqual(self.give(machine="nope", action="pause")[0], 404)

    def test_an_order_nobody_fetched_in_time_is_not_run_later(self):
        self.give(action="pause")
        with self.store.tx() as db:
            db.execute("UPDATE machine_orders SET at = at - ?", (orders.TTL + 1,))
        self.assertEqual(self.pull()[1], {"jobs": []})
        self.assertEqual(self.shown()[0]["state"], "not taken")

    def test_a_member_gives_so_many_a_minute(self):
        with mock.patch.object(orders, "PER_MEMBER_MINUTE", 2):
            self.assertEqual([self.give(action="pause")[0] for _ in range(3)], [201, 201, 429])

    def test_the_agents_tick_runs_it_once_and_posts_what_came_of_it(self):
        self.give(action="hold", project="shop", task="T-7")
        ran, hub = [], self

        class Client:
            def post(self, path, body):
                status, _, raw = hub.call("POST", path, token=hub.token, body=body)
                hub.assertEqual(status, 200, raw)
                return json.loads(raw)
        journal = os.path.join(self.tmp, "journal.json")
        with mock.patch.object(orders, "run", side_effect=lambda job, deadline: ran.append(job["op"]) or targets.Result(True, 0, "blocked")):
            for _ in range(2):
                targets.agent_tick(Client(), None, journal_path=journal)
        self.assertEqual(ran, ["hold"])
        self.assertEqual((self.shown()[0]["state"], self.shown()[0]["output"]), ("done", "blocked"))

    def member(self, name, role):
        """(member id, token) of a new member of the org."""
        mid = self.add_member(name, role)
        return mid, self.issue(self.acme_token, mid)

    def lowered(self, member, project):
        """`member` is made a viewer of the registered project of this name."""
        pid = "p-" + project.lower().replace(" ", "")
        with self.store.tx() as db:
            db.execute("INSERT OR IGNORE INTO projects (id, org_id, name, created_at) VALUES (?, ?, ?, '2026')", (pid, self.acme, project))
            db.execute("INSERT INTO project_roles (project_id, member_id, role, granted_by, created_at) VALUES (?, ?, 'viewer', 'x', '2026')", (pid, member))

    def test_a_role_on_the_project_holds_back_an_order_on_its_task(self):
        """Review of S-A2: the org's scope alone was asked, so a maintainer lowered to viewer on a project steered its tasks."""
        member, token = self.member("Mara", "maintainer")
        self.report(["hold", "pause"], lanes=[dict(LANES[0], project=p) for p in ("shop", "web-shop-0a1b2c", "other-0a1b2c")])
        self.assertEqual(self.give(token, action="hold", project="shop", task="T-7")[0], 201, "no such project is registered")
        self.lowered(member, "shop")
        self.lowered(member, "Web shop")
        for project in ("shop", "web-shop-0a1b2c"):  # a machine names a project by its folder and six more characters
            with self.subTest(project=project):
                status, got = self.give(token, action="hold", project=project, task="T-7")
                self.assertEqual((status, got.get("error", {}).get("code")), (403, "project_role"))
        self.assertEqual(self.give(token, action="hold", project="other-0a1b2c", task="T-7")[0], 201)
        self.assertEqual(self.give(token, action="pause")[0], 201, "it names no project")
        self.assertEqual(self.give(action="hold", project="shop", task="T-7")[0], 201, "an owner of the org")

    def test_an_order_is_withdrawn_when_its_giver_may_no_longer_give_it(self):
        def removed(member, token):
            self.assertEqual(self.call("DELETE", "/api/v1/orgs/%s/members/%s" % (self.acme, member), token=self.acme_token)[0], 200)

        def demoted(member, token):
            with self.store.tx() as db:  # the role alone: its token is still live
                db.execute("UPDATE members SET role = 'member' WHERE id = ?", (member,))

        def signed_out(member, token):
            with self.store.tx() as db:
                db.execute("UPDATE tokens SET revoked = 1 WHERE id = ?", (token.split(".")[0],))

        for i, gone in enumerate((removed, demoted, signed_out, lambda member, token: self.lowered(member, "shop"))):
            with self.subTest(i=i):
                member, token = self.member("Giver %d" % i, "maintainer")
                self.assertEqual(self.give(token, action="hold", project="shop", task="T-7")[0], 201)
                gone(member, token)
                self.assertEqual(self.pull()[1], {"jobs": []})
                self.assertEqual(self.shown()[0]["state"], "withdrawn")
        self.assertEqual(len(self.store.query("SELECT 1 FROM audit WHERE action = 'machine.order.withdrawn'")), 4)
        self.assertEqual(self.give(action="hold", project="shop", task="T-7")[0], 201)
        self.assertEqual(len(self.pull()[1]["jobs"]), 1, "one whose giver still may")

    def test_a_fetched_order_of_a_member_who_left_is_not_given_again(self):
        member, token = self.member("Mara", "maintainer")
        oid = self.give(token, action="hold", project="shop", task="T-7")[1]["order"]["id"]
        self.assertEqual(len(self.pull()[1]["jobs"]), 1)
        self.call("DELETE", "/api/v1/orgs/%s/members/%s" % (self.acme, member), token=self.acme_token)
        self.assertEqual(self.pull()[1], {"jobs": []})
        self.assertEqual(self.shown()[0]["state"], "sent", "it may have run: the machine says")
        self.call("POST", JOBS + "/%s/result" % oid, token=self.token, body={"ok": True, "output": "held"})
        self.assertEqual(self.shown()[0]["state"], "done")

    def test_a_merge_is_started_until_the_machine_says_how_it_ended(self):
        def given():
            oid = self.give(action="merge", project="shop", task="T-7")[1]["order"]["id"]
            self.pull()
            return oid

        def post(oid, **body):
            self.assertEqual(self.call("POST", JOBS + "/%s/result" % oid, token=self.token, body=body)[0], 200)
            return next((o["state"], o["output"], bool(o["done_at"])) for o in self.shown() if o["id"] == oid)
        first, second = given(), given()
        self.assertEqual(post(first, started=True, output="the merge has started"), ("started", "the merge has started", False))
        self.assertEqual(post(first, ok=False, output="T-7 has no review"), ("failed", "T-7 has no review", True))
        self.assertEqual(post(first, started=True, output="the merge has started"), ("failed", "T-7 has no review", True), "the journal's repeat undoes nothing")
        self.assertEqual(post(second, ok=True, output="landed"), ("done", "landed", True), "its start was never heard of")
        self.assertEqual([json.loads(d)["state"] for d, in self.store.query("SELECT detail FROM audit WHERE action = 'machine.order.result' ORDER BY seq")],
                         ["started", "failed", "done"])

    def test_a_started_merge_says_when_its_machine_is_offline(self):
        oid = self.give(action="merge", project="shop", task="T-7")[1]["order"]["id"]
        self.pull()
        self.call("POST", JOBS + "/%s/result" % oid, token=self.token, body={"started": True, "output": "the merge has started"})
        self.assertEqual((self.shown()[0]["state"], self.shown()[0]["machine_state"]), ("started", "online"))
        with self.store.tx() as db:
            db.execute("UPDATE machines SET last_seen = last_seen - 3600 WHERE id = ?", (self.mid,))
        self.assertEqual((self.shown()[0]["state"], self.shown()[0]["machine_state"]), ("started", "offline"), "before anything has noted it")
        with self.store.tx() as db:
            db.execute("UPDATE machines SET presence = 'revoked' WHERE id = ?", (self.mid,))
        self.assertEqual(self.shown()[0]["machine_state"], "revoked")

    def test_a_held_task_with_no_lane_can_be_released(self):
        """A held task leaves the queue, and one with no lane was then in no list: nothing could release it from the page."""
        takes, held = ["hold", "release"], [{"id": "T-9", "title": "Gift notes", "project": "shop"}]
        self.report(takes)
        self.assertEqual(self.give(action="release", project="shop", task="T-9")[0], 404)
        self.report(takes, held=held)
        row = self.json_of(self.call("GET", "/api/v1/orgs/%s/machines" % self.acme, token=self.acme_token)[2])["machines"][0]
        self.assertEqual(row.get("held"), held)
        self.assertEqual(self.give(action="release", project="shop", task="T-9")[0], 201)
        self.assertEqual(self.give(action="hold", project="shop", task="T-9")[0], 404, "it is held")


class OnTheMachine(ForemanTestCase):
    """The machine has the last word: no file, no order."""

    def allow(self, text):
        os.makedirs(core.state_dir(), exist_ok=True)
        with open(orders.orders_path(), "w", encoding="utf-8") as f:
            f.write(text)

    def job(self, op, **spec):
        return {"id": "j", "op": op, "kind": "sampo", "spec": spec}

    def test_it_takes_none_until_its_owner_lists_them(self):
        self.assertEqual(orders.reported(), [])
        with self.assertRaisesRegex(ValueError, "does not take"):
            orders.run(self.job("pause"))
        self.allow('{"take": ["pause", "raise"]}')
        self.assertEqual(orders.reported(), ["raise", "pause"])
        for bad in ('{"take": ["rm"]}', '{"take": "pause"}', '["pause"]', '{"take": ["pause"], "x": 1}', "{"):
            with self.subTest(bad=bad):
                self.allow(bad)
                self.assertEqual(orders.reported(), [])
                with self.assertRaises(ValueError):
                    orders.run(self.job("pause"))

    def test_each_order_is_one_fixed_verb(self):
        self.allow(json.dumps({"take": list(orders.ACTIONS)}))
        shop, secret = mock.Mock(slug="shop"), mock.Mock(slug="secret")
        with mock.patch.object(core, "all_projects", return_value=[(shop, {}), (secret, {"sensitive": True})]):
            said = {op: orders._argv(self.job(op, project="shop", task="T-7"))[2:] for op in orders.ACTIONS}
            for spec in ({"project": "secret", "task": "T-7"}, {"project": "none", "task": "T-7"}, {"project": "shop", "task": "-p"}, {"project": "shop"}, None):
                with self.subTest(spec=spec), self.assertRaises(ValueError):
                    orders._argv({"op": "hold", "spec": spec})
        self.assertEqual(said, {
            "raise": ["-p", "shop", "task", "set", "T-7", "priority=urgent"], "lower": ["-p", "shop", "task", "set", "T-7", "priority=normal"],
            "hold": ["-p", "shop", "task", "block", "T-7", "held from the Factory"], "release": ["-p", "shop", "task", "unblock", "T-7"],
            "merge": ["-p", "shop", "lane", "merge", "T-7"], "pause": ["pause", "on"], "resume": []}, "go on is no verb: see the pause's own test")

    def test_the_verbs_are_ones_that_sampo_has(self):
        from sampo import cli
        parser = cli._build_parser()
        for op, (_, verb) in orders.ACTIONS.items():
            with self.subTest(op=op):
                if op == "resume":
                    continue
                parser.parse_args(["-p", "shop"] + ["T-7" if w is orders.TASK else w for w in verb])

    def test_what_was_held_from_the_factory_is_reported_until_it_is_let_go(self):
        self.allow(json.dumps({"take": ["hold", "release"]}))
        shop, brief = mock.Mock(slug="shop"), mock.Mock(id="T-9", title="Gift notes", status="blocked")
        with mock.patch.object(core, "all_projects", return_value=[(shop, {})]), mock.patch.object(core, "find_brief", return_value=brief) as find, \
                mock.patch.object(targets, "_execute", return_value=(0, "ok")) as ran:
            self.assertEqual(orders.held(), [])
            self.assertFalse(find.called, "nothing is read when nothing is held")
            orders.run(self.job("hold", project="shop", task="T-9"))
            self.assertEqual(orders.held(), [{"id": "T-9", "title": "Gift notes", "project": "shop"}])
            ran.return_value = (1, "no")
            orders.run(self.job("release", project="shop", task="T-9"))
            self.assertEqual(len(orders.held()), 1, "it was refused")
            ran.return_value = (0, "ok")
            orders.run(self.job("release", project="shop", task="T-9"))
            self.assertEqual(orders.held(), [])
            orders.run(self.job("hold", project="shop", task="T-9"))
            brief.status = "planned"  # let go at the machine
            self.assertEqual(orders.held(), [])
            brief.status = "blocked"  # and held there for a reason of its own
            self.assertEqual(orders.held(), [])

    def test_go_on_lifts_only_the_pause_that_came_from_the_factory(self):
        """`sampo pause off` with no session is the person's own word: it also lifts an emergency stop and each project's pause."""
        self.allow(json.dumps({"take": ["pause", "resume"]}))
        self.enterContext(mock.patch.dict(os.environ))
        for name in core.SESSION_ENV:  # the agent's service has none, and a person at a terminal has none
            os.environ.pop(name, None)
        flag = os.path.join(core.state_dir(), "PANIC")
        self.assertFalse(orders.run(self.job("resume")).ok, "nothing is paused")
        core.set_panic(True, hard=True)
        with mock.patch.object(targets, "_execute") as ran:
            got = orders.run(self.job("pause"))
            self.assertEqual((got.ok, ran.called), (True, False), "it is paused already, by someone else")
            got = orders.run(self.job("resume"))
            self.assertEqual((got.ok, ran.called), (False, False))
        self.assertIn("set at the machine", got.output)
        self.assertTrue(os.path.exists(flag))
        core.set_panic(False)

        def pause_on(step, left):
            self.assertEqual(list(step.argv)[2:], ["pause", "on"])
            with mock.patch.dict(os.environ, step.env):
                core.set_panic(True)
            return 0, "Paused"
        with mock.patch.object(targets, "_execute", side_effect=pause_on):
            self.assertTrue(orders.run(self.job("pause")).ok)
            self.assertTrue(os.path.exists(flag))
            self.assertTrue(orders.run(self.job("resume")).ok)
            self.assertFalse(os.path.exists(flag))
            orders.run(self.job("pause"))
            core.set_panic(True)  # the person pauses it too
            self.assertFalse(orders.run(self.job("resume")).ok)
            self.assertTrue(os.path.exists(flag))

    def test_the_orders_do_what_they_say_to_a_real_task(self):
        """Each command run for real: with the runner replaced, a call that could not even start passed every test."""
        self.allow(json.dumps({"take": list(orders.ACTIONS)}))
        self.enterContext(mock.patch.dict(os.environ))
        for name in core.SESSION_ENV:
            os.environ.pop(name, None)
        task = self.fm_json("task", "new", "Gift notes", "--type", "FIX", "--tier", "S", "--ac", "ok :: true", "--step", "s")["id"]
        shop = core.find_project(self.repo)

        def order(op):
            got = targets.run_job(self.job(op, project=shop.slug, task=task), None)
            self.assertTrue(got["ok"], got)
            return core.find_brief(shop, task)
        self.assertEqual(order("raise").meta["priority"], "urgent")
        self.assertEqual(order("lower").meta["priority"], "normal")
        self.assertEqual(order("hold").status, "blocked")
        self.assertEqual(orders.held(), [{"id": task, "title": "Gift notes", "project": shop.slug}])
        self.assertNotEqual(order("release").status, "blocked")
        self.assertEqual(orders.held(), [])
        order("pause")
        self.assertTrue(core.panicked())
        order("resume")
        self.assertFalse(core.panicked())

    def test_go_on_lifts_nothing_when_the_pause_changed_after_it_looked(self):
        self.allow(json.dumps({"take": ["pause", "resume"]}))
        self.enterContext(mock.patch.dict(os.environ))
        for name in core.SESSION_ENV:
            os.environ.pop(name, None)
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": orders.PAUSED_BY}):
            core.set_panic(True)
        lift = core.set_panic

        def person_first(on, **kw):  # their pause lands between the look and the lift
            lift(True)
            return lift(on, **kw)
        with mock.patch.object(core, "set_panic", side_effect=person_first):
            got = orders.run(self.job("resume"))
        self.assertFalse(got.ok, got)
        self.assertIn("changed at the machine", got.output)
        self.assertTrue(core.panicked())

    def test_go_on_never_lifts_an_emergency_stop_a_session_set_for_the_person(self):
        """Second review of S-A2: over the Factory's pause it keeps the Factory's record and turns it hard."""
        self.allow(json.dumps({"take": ["pause", "resume"]}))
        self.enterContext(mock.patch.dict(os.environ))
        self.enterContext(mock.patch.object(core, "consent_overridden", return_value=False))  # as on a machine: a stamp counts
        flag = os.path.join(core.state_dir(), "PANIC")

        def session(name):
            for key in core.SESSION_ENV:
                os.environ.pop(key, None)
            if name:
                os.environ["CLAUDE_CODE_SESSION_ID"] = name

        def stop_now():  # the emergency stop, typed by a session for its person
            session("s-1")
            core.stamp_pause("s-1")
            core.set_panic(True, hard=True, for_user=True)
            session(None)

        def pause_on(step, left):
            with mock.patch.dict(os.environ, step.env):
                core.set_panic(True)
            return 0, "Paused"
        session(None)
        for first, then in ((lambda: orders.run(self.job("pause")), stop_now), (stop_now, lambda: orders.run(self.job("pause")))):
            with mock.patch.object(targets, "_execute", side_effect=pause_on):
                first()
                then()
                got = orders.run(self.job("resume"))
            self.assertFalse(got.ok, got)
            self.assertIn("set at the machine", got.output)
            self.assertTrue(core.panicked(hard=True))
            os.remove(flag)

    def merge(self, code, scope=True):
        """Order a merge whose command is `code` here, run for real: (what the hub is told, how the system was asked to start it)."""
        self.allow('{"take": ["merge"]}')
        asked = []

        def in_scope(argv):
            asked.append(list(argv))
            return ["env", *argv] if scope else list(argv)
        with mock.patch.object(core, "worker_scope_argv", side_effect=in_scope), mock.patch.object(orders, "_argv", return_value=[sys.executable, "-c", code]):
            return targets.run_job(self.job("merge", project="shop", task="T-7"), time.monotonic() + 5 * busy_factor()), asked

    def end(self):
        """What the ticks post of the merge, once it has ended."""
        posts = []

        class Client:
            def post(self, path, body):
                posts.append((path, body))
        until = time.monotonic() + 20 * busy_factor()
        while not posts and time.monotonic() < until:
            orders.agent_tick(Client(), None)
            time.sleep(0.05)
        orders.agent_tick(Client(), None)
        self.assertEqual([p for p, _ in posts], [JOBS + "/j/result"], "posted once")
        return posts[0][1]

    def test_a_merge_runs_outside_the_agents_unit_and_its_end_is_posted(self):
        """Review of S-A2: it ran in the agent's own unit, which a restart of the agent ends, and it was called done once started."""
        self.enterContext(mock.patch.dict(os.environ, DBUS_SESSION_BUS_ADDRESS="unix:path=/x", XDG_RUNTIME_DIR="/run/x"))
        got, asked = self.merge("import os; os.environ['DBUS_SESSION_BUS_ADDRESS'], os.environ['XDG_RUNTIME_DIR']\n"  # a scope is asked for over them
                                "print('T-7 has no review'); raise SystemExit(3)")
        self.assertEqual((got.get("started"), "ok" in got), (True, False), got)
        self.assertEqual(len(asked), 1, "it is started in a scope of its own")
        self.assertNotIn("restart", got["output"])
        end = self.end()
        self.assertEqual((end["ok"], end["code"]), (False, 3))
        self.assertIn("T-7 has no review", end["output"])

    def test_a_merge_that_lands_is_done_and_a_host_with_no_scope_says_so(self):
        got, _ = self.merge("print('landed')", scope=False)
        self.assertIn("a restart of the agent stops it", got["output"])
        self.assertTrue(self.end()["ok"])

    def test_an_agent_that_ends_just_after_it_started_a_merge_does_not_call_it_failed(self):
        journal, posts = os.path.join(self.tmp, "journal.json"), []

        class Client:
            def post(self, path, body):
                posts.append(body)
                return {"jobs": []}
        self.merge("print('landed')")
        with open(journal, "w", encoding="utf-8") as f:  # as it was when the agent ended: started, with no result
            json.dump({"jobs": {"j": {"state": "started"}}, "applied": {}}, f)
        targets.agent_tick(Client(), None, journal_path=journal)
        self.assertEqual((posts[0].get("started"), "ok" in posts[0]), (True, False), posts)
        self.assertTrue(self.end()["ok"])

    def test_a_merge_that_was_cut_short_is_no_success(self):
        got, _ = self.merge("import os, signal; up = os.getppid()\n"  # its keeper alone, never this test
                            "if b'factory.orders' in open('/proc/%d/cmdline' % up, 'rb').read(): os.kill(up, signal.SIGKILL)")
        self.assertTrue(got.get("started"), got)
        end = self.end()
        self.assertFalse(end["ok"])
        self.assertIn("cut short", end["output"])
