"""T-12211: a deployment to an environment that belongs to a machine: the hub queues it, the machine checks, builds and deploys it, each
step at most once, and only onto a target of its owner's own list."""
import json
import os
import stat
import time
from unittest import mock

from helpers import ForemanTestCase, busy_factor
from test_factory_web import HubCase

from sampo.factory import deploy_jobs, targets
from sampo.factory.machines import Machines

# map-links: plugin/lib/sampo/factory/deploy_jobs.py plugin/lib/sampo/factory/deploy.py plugin/lib/sampo/factory/orders.py
JOBS = targets.JOBS_PATH


class Hub(HubCase):
    def setUp(self):
        super().setUp()
        hub = Machines(self.store)
        got = hub.enroll(hub.issue_enrollment(self.acme), "box")
        self.mid, self.token = got["machine_id"], got["token"]
        self.report([{"name": "web-prod", "kind": "compose", "project": "web"}])
        self.org = "/api/v1/orgs/%s" % self.acme
        self.project = self.api("POST", "/projects", 201, name="web")["id"]
        self.api("POST", "/environments", 201, project="web", name="prod", machine=self.mid, target_ref="web-prod")

    def report(self, places):
        Machines(self.store).report(self.token, self.mid, {"sessions": [], "lanes": [], "trains": [], "tasks": {}, "targets": places})

    def api(self, method, path, want=200, token=None, **body):
        status, _, raw = self.call(method, self.org + path, token=token or self.acme_token, body=body or None)
        self.assertEqual(status, want, raw)
        return self.json_of(raw)

    def machine(self, path=JOBS, want=200, **body):
        status, _, raw = self.call("POST", path, token=self.token, body=body)
        self.assertEqual(status, want, raw)
        return self.json_of(raw)

    def jobs(self):
        return [(j["op"], j["spec"]) for j in self.machine()["jobs"]]

    def answer(self, ok=True, output=""):
        """The machine runs the one job it is given: its answer moves the deployment on."""
        job, = self.machine()["jobs"]
        self.machine(JOBS + "/%s/result" % job["id"], ok=ok, output=output)
        return job["op"]

    def status(self):
        return [(d["ref"], d["status"]) for d in self.api("GET", "/deployments")["deployments"]]

    def test_a_deployment_walks_its_steps_on_the_machine(self):
        env, = self.api("GET", "/environments")["environments"]
        self.assertEqual((env["target_kind"], env["machine"], env["machine_name"]), ("compose", self.mid, "box"))
        dep = self.api("POST", "/deployments", 201, project="web", env="prod", ref="v1")
        self.assertEqual(dep["status"], "queued")
        self.assertEqual(self.jobs(), [("gate", {"target": "web-prod", "ref": "v1"})], "the hub names a target and a ref, nothing else")
        self.assertEqual(self.jobs(), [("gate", {"target": "web-prod", "ref": "v1"})], "given again until it is answered")
        self.assertEqual(self.status(), [("v1", "gating")])
        self.assertEqual([self.answer(output="12 tests\npassed"), self.answer(), self.answer()], ["gate", "build", "deploy"])
        self.assertEqual((self.status(), self.jobs()), ([("v1", "live")], []))
        row, = self.api("GET", "/deployments")["deployments"]
        self.assertEqual(row["gate"], "ok")
        self.assertIn("gate: ok\n12 tests\npassed\n", row["log"])
        self.api("POST", "/deployments", 201, project="web", env="prod", ref="v2")
        self.api("POST", "/deployments", 400, project="web", env="prod", ref="v3")  # one at a time
        [self.answer() for _ in range(3)]
        serving = self.api("GET", "/deployments")["deployments"][0]["id"]
        self.api("POST", "/deployments/%s/rollback" % serving, 201)
        self.assertEqual(self.jobs(), [("rollback", {"target": "web-prod", "ref": "v1"})], "what was live is neither judged nor built again")
        self.answer()
        self.assertEqual(self.status(), [("v1", "live"), ("v2", "rolled_back"), ("v1", "live")])

    def test_a_red_gate_a_failed_step_and_a_failed_roll_back_leave_what_serves(self):
        self.api("POST", "/deployments", 201, project="web", env="prod", ref="v1")
        [self.answer() for _ in range(3)]
        self.api("POST", "/deployments", 201, project="web", env="prod", ref="v2")
        job, = self.machine()["jobs"]
        self.answer(False, "running\ntest_orders failed")
        self.assertEqual((self.jobs(), self.status()[0]), ([], ("v2", "failed")))
        self.assertEqual(self.api("GET", "/deployments")["deployments"][0]["gate"], "red: test_orders failed")
        self.machine(JOBS + "/%s/result" % job["id"], ok=True)  # the first answer stands
        self.assertEqual(self.status()[0], ("v2", "failed"))
        self.api("POST", "/deployments", 201, project="web", env="prod", ref="v3")
        [self.answer() for _ in range(3)]
        self.api("POST", "/deployments/%s/rollback" % self.api("GET", "/deployments")["deployments"][0]["id"], 201)
        self.answer(False, "no such image")
        self.assertEqual(self.status()[:2], [("v1", "failed"), ("v3", "live")])

    def test_who_may_and_which_machine(self):
        other = Machines(self.store)
        theirs = other.enroll(other.issue_enrollment(self.beta), "theirs")
        for want, body in ((404, {"machine": theirs["machine_id"], "target_ref": "web-prod"}), (404, {"machine": ["x"], "target_ref": "web-prod"}),
                           (400, {"machine": self.mid, "target_ref": "other"}), (400, {"machine": self.mid, "target_ref": ["web-prod"]})):
            with self.subTest(body=body):
                self.api("POST", "/environments", want, project="web", name="next", **body)
        self.assertEqual(len(self.api("GET", "/environments")["environments"]), 1)
        member = self.add_member("Mara", "maintainer")
        token = self.issue(self.acme_token, member)
        dep = self.api("POST", "/deployments", 201, token=token, project="web", env="prod", ref="v1")["id"]
        status, _, _ = self.call("POST", JOBS + "/%s-gate/result" % dep, token=theirs["token"], body={"ok": True})
        self.assertEqual(status, 404, "another machine can't answer for this one")
        self.answer()  # the gate; then she loses the project before the machine builds
        self.api("PUT", "/projects/%s/roles/%s" % (self.project, member), role="viewer")
        self.assertEqual((self.jobs(), self.status()), ([], [("v1", "failed")]))
        self.assertIn("may no longer deploy", self.api("GET", "/deployments")["deployments"][0]["log"])
        self.api("PUT", "/projects/%s/roles/%s" % (self.project, member), role="maintainer")
        self.api("POST", "/deployments", 201, token=token, project="web", env="prod", ref="v2")
        self.api("PATCH", "/members/%s" % member, role="viewer")
        self.assertEqual((self.jobs(), self.status()[0]), ([], ("v2", "failed")), "withdrawn before anything ran")

    def test_rights_lost_after_the_build_stop_the_deploy_but_not_a_step_that_was_given(self):  # the Factory reader's point
        member = self.add_member("Mara", "maintainer")
        token = self.issue(self.acme_token, member)
        self.api("POST", "/deployments", 201, token=token, project="web", env="prod", ref="v1")
        self.answer(), self.answer()
        self.api("PATCH", "/members/%s" % member, role="viewer")
        self.assertEqual((self.jobs(), self.status()), ([], [("v1", "failed")]))
        self.api("PATCH", "/members/%s" % member, role="maintainer")
        token = self.issue(self.acme_token, member)
        self.api("POST", "/deployments", 201, token=token, project="web", env="prod", ref="v2")
        self.answer(), self.answer()
        self.assertEqual(self.jobs()[0][0], "deploy")
        self.api("DELETE", "/members/%s" % member)
        self.assertEqual(self.jobs()[0][0], "deploy", "it may be running: its end is still wanted")
        self.answer()
        self.assertEqual(self.status()[0], ("v2", "live"))

    def test_a_target_serves_one_environment(self):
        got = self.api("POST", "/environments", 409, project="web", name="next", machine=self.mid, target_ref="web-prod")
        self.assertEqual(got["error"]["code"], "target_taken")

    def test_a_deploy_that_went_through_after_it_was_given_up_is_said(self):
        self.api("POST", "/deployments", 201, project="web", env="prod", ref="v1")
        self.answer(), self.answer()
        job, = self.machine()["jobs"]
        with self.store.tx() as db:
            db.execute("UPDATE machine_deployments SET moved_at = moved_at - ?", (deploy_jobs.SILENT + 1,))
        self.assertEqual(self.status(), [("v1", "failed")])
        self.machine(JOBS + "/%s/result" % job["id"], ok=True)
        row, = self.api("GET", "/deployments")["deployments"]
        self.assertEqual(row["status"], "failed")
        self.assertIn("went through after all", row["log"])

    def test_who_may_deploy_one_project_does_not_reach_another_ones_target(self):  # the guard reader's point
        other = self.api("POST", "/projects", 201, name="notes")["id"]
        member = self.add_member("Mara", "maintainer")
        token = self.issue(self.acme_token, member)
        self.api("PUT", "/projects/%s/roles/%s" % (other, member), role="owner")
        self.api("PUT", "/projects/%s/roles/%s" % (self.project, member), role="viewer")
        self.api("POST", "/environments", 400, token=token, project="notes", name="prod", machine=self.mid, target_ref="web-prod")
        self.report([{"name": "web-prod", "kind": "compose", "project": self.project}, {"name": "notes-prod", "kind": "compose", "project": other}, {"name": "old", "kind": "compose"}])
        self.api("POST", "/environments", 201, token=token, project="notes", name="prod", machine=self.mid, target_ref="notes-prod")  # an id names it too
        self.api("POST", "/environments", 400, token=token, project="notes", name="more", machine=self.mid, target_ref="web-prod")
        self.api("POST", "/environments", 400, token=token, project="notes", name="more", machine=self.mid, target_ref="old")

    def test_a_machine_that_is_away_gets_nothing_late_and_the_environment_is_free_again(self):
        self.api("POST", "/deployments", 201, project="web", env="prod", ref="v1")
        with self.store.tx() as db:
            db.execute("UPDATE machine_deployments SET at = at - ?", (deploy_jobs.TTL + 1,))
        self.assertEqual((self.jobs(), self.status()), ([], [("v1", "failed")]))
        self.api("POST", "/deployments", 201, project="web", env="prod", ref="v2")
        self.assertEqual(self.jobs()[0][0], "gate")
        with self.store.tx() as db:
            db.execute("UPDATE machine_deployments SET at = at - 9000, moved_at = moved_at - ?", (deploy_jobs.SILENT + 1,))
        self.assertEqual(self.status()[0], ("v2", "failed"))
        self.assertIn("gave no answer", self.api("GET", "/deployments")["deployments"][0]["log"])

    def test_a_renamed_project_keeps_its_machine(self):
        self.api("PATCH", "/projects/%s" % self.project, name="shopfront")
        self.api("POST", "/deployments", 201, project="shopfront", env="prod", ref="v1")
        self.assertEqual(self.jobs(), [("gate", {"target": "web-prod", "ref": "v1"})])

    def test_an_environment_of_no_machine_still_has_no_runner(self):
        self.api("POST", "/environments", 201, project="web", name="old", target_kind="docker", target_ref="web")
        self.assertEqual(self.api("POST", "/deployments", 503, project="web", env="old", ref="v1")["error"]["code"], "no_runner")

    def test_the_machines_tick_runs_each_step_once(self):
        ran, hub = [], self

        class Client:
            def post(self, path, body):
                status, _, raw = hub.call("POST", path, token=hub.token, body=body)
                hub.assertEqual(status, 200, raw)
                return json.loads(raw)
        self.api("POST", "/deployments", 201, project="web", env="prod", ref="v1")
        with mock.patch.object(deploy_jobs, "run", side_effect=lambda job, deadline: ran.append(job["op"]) or targets.Result(True, 0, "fine")):
            for _ in range(5):
                targets.agent_tick(Client(), None, journal_path=os.path.join(self.tmp, "journal.json"))
        self.assertEqual((ran, self.status()), (["gate", "build", "deploy"], [("v1", "live")]))


class OnTheMachine(ForemanTestCase):
    def setUp(self):
        super().setUp()
        self.gate = os.path.join(self.tmp, "check.sh")
        with open(self.gate, "w") as f:
            f.write('#!/bin/sh\necho "$SAMPO_DEPLOY_TARGET $SAMPO_DEPLOY_REF $1"\n[ "$SAMPO_DEPLOY_REF" = v1 ]\n')
        os.chmod(self.gate, 0o755)
        self.web = {"project": "web", "kind": "compose", "spec": {"project": "web", "file": "/srv/web/compose.yml"}, "build": True, "gate": [self.gate, "fast"]}

    def allow(self, got, mode=0o600):
        path = deploy_jobs.targets_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump(got, f)
        os.chmod(path, mode)

    def step(self, op, target="web", ref="v1"):
        return targets.run_job({"id": "x", "op": op, "kind": "target", "spec": {"target": target, "ref": ref}}, time.monotonic() + 30 * busy_factor())

    def test_it_deploys_nowhere_until_its_owner_lists_a_target_with_a_gate(self):
        with self.assertRaisesRegex(ValueError, "lists no such target"):
            self.step("gate")
        self.assertEqual(deploy_jobs.reported(), [])
        for bad in ({k: v for k, v in self.web.items() if k != "gate"}, {k: v for k, v in self.web.items() if k != "project"}, dict(self.web, gate=[]), dict(self.web, gate=["check.sh"]), dict(self.web, kind="shell"),
                    dict(self.web, more=1), dict(self.web, spec=None), ["web"]):
            with self.subTest(bad=bad):
                self.allow({"web": bad})
                self.assertEqual(deploy_jobs.reported(), [])
                with self.assertRaises(ValueError):
                    self.step("deploy")
        self.allow({"web": self.web}, 0o666)
        self.assertEqual(deploy_jobs.reported(), [], "a file that others may write is no list")
        self.assertTrue(os.stat(deploy_jobs.targets_path()).st_mode & stat.S_IWOTH)
        self.allow({"web": self.web})
        self.assertEqual(deploy_jobs.reported(), [{"name": "web", "kind": "compose", "project": "web"}], "no path and no gate leaves the machine")

    def test_the_gate_says_whether_a_ref_may_go_on(self):
        self.allow({"web": self.web})
        self.assertEqual(self.step("gate"), {"ok": True, "code": 0, "output": "web v1 fast\n"})
        self.assertEqual(self.step("gate", ref="v2")["ok"], False)
        key = "-----BEGIN PRIVATE KEY-----\n" + "QUJD" * 2500 + "\n-----END PRIVATE KEY-----"
        with mock.patch.object(targets, "_execute", return_value=(1, key)):
            self.assertNotIn("QUJDQUJD", self.step("gate")["output"], "masked before it is cut")
        self.step("gate")
        for ref in ("-v", "a b", "v1;x", "../v1", "", None, ["v1"]):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                self.step("gate", ref=ref)

    def test_each_kind_is_run_with_its_own_spec_and_the_ref(self):
        asked = []

        class Fake:
            def run(self, op, spec, deadline=None):
                asked.append((op, spec))
                return targets.Result(True, 0, "")
        docker = {"project": "shop", "kind": "docker", "spec": {"name": "shop", "image": "registry.example.test/shop"}, "gate": [self.gate]}
        unit = {"project": "api", "kind": "systemd", "spec": {"unit": "api.service"}, "gate": [self.gate]}
        self.allow({"web": self.web, "shop": docker, "api": unit})
        with mock.patch.object(targets, "runner_for", return_value=Fake()), mock.patch.object(targets, "allowed_units", return_value={"api.service": "/srv/api"}):
            for name in ("web", "shop", "api"):
                self.assertTrue(self.step("gate", name)["ok"])
            for op, name in (("build", "web"), ("build", "shop"), ("deploy", "web"), ("deploy", "shop"), ("deploy", "api"), ("rollback", "shop"), ("rollback", "api")):
                self.assertTrue(self.step(op, name)["ok"])
            with mock.patch.object(targets, "allowed_units", return_value={"api.service": None}):
                self.step("rollback", "api")
            with self.assertRaisesRegex(ValueError, "unknown step"):
                self.step("logs")
        self.assertEqual([op for op, _ in asked], ["build", "deploy", "deploy", "deploy", "deploy", "deploy", "rollback"], "a target with no build step is not built here")
        self.assertEqual(asked[0][1], {"project": "web", "file": "/srv/web/compose.yml", "tag": "v1", "previous_tag": "v1"})
        self.assertEqual(asked[2][1]["image"], "registry.example.test/shop:v1")

    def test_the_machine_itself_holds_a_ref_to_its_gate_and_a_roll_back_to_what_was_live(self):
        """A hub that skips the gate, or calls a new ref a roll back, moves nothing here."""
        self.allow({"web": dict(self.web, build=False), "shop": self.web})
        fake = mock.Mock()
        fake.run.return_value = targets.Result(True, 0, "")
        with mock.patch.object(targets, "runner_for", return_value=fake):
            for op in ("build", "deploy"):
                with self.assertRaisesRegex(ValueError, "gate has not passed v1"):
                    self.step(op)
            self.step("gate")
            with self.assertRaisesRegex(ValueError, "gate has not passed v1"):
                self.step("deploy", "shop")  # another target's green is not its own
            with self.assertRaisesRegex(ValueError, "never live"):
                self.step("rollback")
            self.assertTrue(self.step("deploy")["ok"] and self.step("rollback")["ok"])
            with self.assertRaisesRegex(ValueError, "gate has not passed v1"):
                self.step("deploy")  # the name may stand for something else by now
            self.step("gate")
            os.unlink(self.gate)
            self.assertFalse(self.step("gate")["ok"])
            with self.assertRaisesRegex(ValueError, "gate has not passed v1"):
                self.step("deploy")  # a later red takes the green back
            self.assertTrue(self.step("rollback")["ok"])
        self.assertEqual(fake.run.call_count, 3)

    def test_no_refusal_tells_the_hub_a_path_or_value_of_the_owners(self):
        """The Factory reader's point 11: the list, the image's name and the units were read outside the one place that keeps this."""
        shop = {"project": "shop", "kind": "docker", "spec": {"name": "shop", "image": "/srv/secret-place"}, "gate": [self.gate]}
        unit = {"project": "api", "kind": "systemd", "spec": {"unit": "api.service"}, "gate": [self.gate]}
        self.allow({"shop": shop, "api": unit})
        for name in ("shop", "api"):
            deploy_jobs._note(name, "passed", "v1", True), deploy_jobs._note(name, "live", "v1", True)
        steps = [("deploy", "shop"), ("rollback", "api"), ("deploy", "gone")]
        said = []
        with mock.patch.object(targets, "allowed_units", side_effect=ValueError("/srv/secret-place is no list")), self.assertLogs("sampo.factory.deploy_jobs", "WARNING"):
            for op, name in steps:
                with self.assertRaises(ValueError) as e:
                    self.step(op, name)
                said.append(str(e.exception))
            self.allow({"shop": dict(shop, gate=["/srv/secret-place", 5])})
            with self.assertRaises(ValueError) as e:
                self.step("gate", "shop")
            said.append(str(e.exception))
        self.assertNotRegex(" ".join(said), r"secret-place|/state/")

    def test_a_record_that_can_not_be_written_undoes_no_deploy_and_passes_no_gate(self):  # point 12
        self.allow({"web": self.web})
        self.step("gate")
        fake = mock.Mock()
        fake.run.return_value = targets.Result(True, 0, "up")
        with mock.patch.object(targets, "runner_for", return_value=fake), mock.patch("sampo.core.write_atomic", side_effect=OSError(28, "no space left")), \
                self.assertLogs("sampo.factory.deploy_jobs", "WARNING"):
            self.assertEqual(self.step("deploy")["ok"], True, "the new ref runs")
            self.assertEqual(self.step("gate")["ok"], False)

    def test_the_owners_other_lists_still_hold(self):
        self.allow({"web": self.web})
        self.step("gate")
        with self.assertRaisesRegex(ValueError, "refuses its own entry") as e, self.assertLogs("sampo.factory.deploy_jobs", "WARNING") as logs:
            self.step("deploy")
        self.assertNotIn("/srv", str(e.exception), "the hub is not told the owner's paths")
        self.assertIn("is not one a Factory job may touch", logs.output[0])
