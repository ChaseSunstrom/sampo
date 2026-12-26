"""Sampo Factory deployments (T-10511): environments, the gate, the status state machine, rollback and logs.

The runner is a FakeRunner: no docker, compose or systemd is touched."""
import os
import shutil
import tempfile
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import deploy as dp
from sampo.factory import store as st
from sampo.factory import web


class FakeRunner:
    """Records every call as (method, ref). fail_on names a method that raises, to test the failure path."""

    def __init__(self, fail_on=(), output=None):
        self.calls = []
        self.fail_on = set(fail_on)
        self.output = output or {}

    def _run(self, what, spec):
        self.calls.append((what, spec["ref"]))
        if what in self.fail_on:
            raise RuntimeError("%s failed" % what)
        if what in self.output:
            return self.output[what]
        return "%s %s ok\n" % (what, spec["ref"])

    def build(self, spec):
        return self._run("build", spec)

    def deploy(self, spec):
        return self._run("deploy", spec)

    def rollback(self, spec):
        return self._run("rollback", spec)

    def logs(self, spec, since=0):
        return ""


class Deployments(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-deploy-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        self.events = []
        self.runner = FakeRunner()
        self.d = dp.Deployer(self.store, self.runner, emit=lambda kind, data: self.events.append((kind, data)))
        dp.create_environment(self.store, "o1", "web","prod", "docker", "web-prod")

    def status(self, dep_id):
        return self.store.query("SELECT status FROM deployments WHERE id = ?", (dep_id,))[0][0]

    def moves(self):
        return [(d["from"], d["to"]) for k, d in self.events if k == "deploy.updated"]

    def test_schema_applies_once_and_constructing_again_is_safe(self):
        dp.Deployer(self.store, self.runner)
        self.assertEqual(self.store.query("SELECT version FROM schema_registry WHERE module = 'deploy'"), [(1,)])

    def test_deploy_moves_queued_gating_building_deploying_live(self):
        dep = self.d.deploy("o1", "web","prod", "v1")
        self.assertEqual(self.status(dep), "live")
        self.assertEqual(self.moves(), [("queued", "gating"), ("gating", "building"),
                                        ("building", "deploying"), ("deploying", "live")])
        self.assertEqual(self.runner.calls, [("build", "v1"), ("deploy", "v1")])
        kinds = [k for k, _ in self.events]
        self.assertEqual(kinds[-1], "deploy.finished")
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_red_gate_stops_before_build(self):
        self.d = dp.Deployer(self.store, self.runner, gate=lambda project, env, ref: (False, ["unit tests red"]),
                             emit=lambda kind, data: self.events.append((kind, data)))
        dep = self.d.deploy("o1", "web","prod", "v1")
        self.assertEqual(self.status(dep), "failed")
        self.assertEqual(self.moves(), [("queued", "gating"), ("gating", "failed")])
        self.assertEqual(self.runner.calls, [])
        self.assertIn("unit tests red", self.store.query("SELECT gate FROM deployments WHERE id = ?", (dep,))[0][0])

    def test_passing_gate_lets_the_deploy_through(self):
        self.d = dp.Deployer(self.store, self.runner, gate=lambda project, env, ref: (True, []),
                             emit=lambda kind, data: self.events.append((kind, data)))
        dep = self.d.deploy("o1", "web","prod", "v2")
        self.assertEqual(self.status(dep), "live")

    def test_runner_error_marks_failed_with_its_log(self):
        self.runner = FakeRunner(fail_on=["build"])
        self.d = dp.Deployer(self.store, self.runner)
        dep = self.d.deploy("o1", "web","prod", "v1")
        self.assertEqual(self.status(dep), "failed")
        self.assertEqual(self.runner.calls, [("build", "v1")])
        self.assertIn("build failed", self.store.query("SELECT log FROM deployments WHERE id = ?", (dep,))[0][0])

    def test_rollback_redeploys_the_previous_live_ref(self):
        first = self.d.deploy("o1", "web","prod", "v1")
        second = self.d.deploy("o1", "web","prod", "v2")
        # live -> rolled_back is the only move out of live, so a superseded deploy stays live until a rollback
        self.assertEqual(self.status(first), "live")
        self.assertEqual(self.status(second), "live")
        back = self.d.rollback("o1", "web", "prod")
        self.assertEqual(self.status(back), "live")
        self.assertEqual(self.status(second), "rolled_back")
        self.assertEqual(self.store.query("SELECT ref FROM deployments WHERE id = ?", (back,))[0][0], "v1")
        self.assertEqual(self.runner.calls[-1], ("rollback", "v1"))

    def test_rollback_without_a_previous_live_ref_is_refused(self):
        self.d.deploy("o1", "web","prod", "v1")
        with self.assertRaises(dp.DeployError):
            self.d.rollback("o1", "web", "prod")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM deployments")[0][0], 1)

    def test_only_listed_status_moves_are_allowed(self):
        dep = self.d.create("o1", "web","prod", "v1")
        self.assertEqual(self.status(dep), "queued")
        audited = self.store.query("SELECT COUNT(*) FROM audit")[0][0]
        for bad in ("live", "exploded"):
            with self.assertRaises(dp.DeployError):
                self.d.move(dep, bad)
        self.assertEqual(self.status(dep), "queued")
        self.d.move(dep, "gating")
        with self.assertRaises(dp.DeployError):
            self.d.move(dep, "live")
        self.d.move(dep, "failed")
        for bad in ("live", "gating", "rolled_back", "failed"):
            with self.assertRaises(dp.DeployError):
                self.d.move(dep, bad)
        self.assertEqual(self.status(dep), "failed")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit")[0][0], audited + 2)

    def test_log_read_since_returns_the_tail_and_the_next_offset(self):
        dep = self.d.deploy("o1", "web","prod", "v1")
        full = self.store.query("SELECT log FROM deployments WHERE id = ?", (dep,))[0][0]
        self.assertEqual(full, "build v1 ok\ndeploy v1 ok\n")
        text, nxt = self.d.logs("o1", dep,0)
        self.assertEqual((text, nxt), (full, len(full)))
        text, nxt = self.d.logs("o1", dep,len("build v1 ok\n"))
        self.assertEqual((text, nxt), ("deploy v1 ok\n", len(full)))
        self.assertEqual(self.d.logs("o1", dep,len(full) + 50), ("", len(full)))
        with self.assertRaises(dp.DeployError):
            self.d.logs("o1", dep,-1)

    def test_environments_are_validated(self):
        with self.assertRaises(dp.DeployError):
            dp.create_environment(self.store, "o1", "web","stage", "kubernetes", "x")
        with self.assertRaises(dp.DeployError):
            dp.create_environment(self.store, "o1", "web","prod", "docker", "web-prod")
        with self.assertRaises(dp.DeployError):
            self.d.deploy("o1", "web","nowhere", "v1")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM deployments")[0][0], 0)

    def test_runner_output_and_gate_reasons_are_redacted_before_storing(self):
        runner = FakeRunner(output={"build": "DB_PASSWORD=hunter2\n"})
        self.d = dp.Deployer(self.store, runner, gate=lambda p, e, r: (False, ["token=sk-live-9f8e7d6c"]))
        dep = self.d.deploy("o1", "web", "prod", "v1")
        row = self.store.query("SELECT gate, log FROM deployments WHERE id = ?", (dep,))[0]
        self.assertNotIn("sk-live-9f8e7d6c", row[0])
        self.assertNotIn("hunter2", row[1])
        self.d = dp.Deployer(self.store, runner)
        dep = self.d.deploy("o1", "web", "prod", "v2")
        self.assertNotIn("hunter2", self.d.logs("o1", dep, 0)[0])

    def test_bytes_output_is_stored_as_text(self):
        self.d = dp.Deployer(self.store, FakeRunner(output={"build": b"build bytes ok\n"}))
        dep = self.d.deploy("o1", "web", "prod", "v1")
        self.assertEqual(self.d.logs("o1", dep, 0)[0], "build bytes ok\ndeploy v1 ok\n")

    def test_refs_and_names_that_look_like_flags_are_refused(self):
        for bad in ("--privileged", "-v", "v1 x", "v1\nrm", "a;b", "x" * 300):
            with self.assertRaises(dp.DeployError):
                self.d.create("o1", "web", "prod", bad)
        with self.assertRaises(dp.DeployError):
            dp.create_environment(self.store, "o1", "web", "canary", "docker", "-v /x:/y")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM deployments")[0][0], 0)

    def test_one_deploy_in_flight_per_environment(self):
        self.d.create("o1", "web", "prod", "v1")
        with self.assertRaises(dp.DeployError):
            self.d.deploy("o1", "web", "prod", "v2")
        with self.assertRaises(dp.DeployError):
            self.d.rollback("o1", "web", "prod")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM deployments")[0][0], 1)

    def test_failed_rollback_leaves_the_current_deploy_serving(self):
        self.d.deploy("o1", "web", "prod", "v1")
        second = self.d.deploy("o1", "web", "prod", "v2")
        self.runner = FakeRunner(fail_on=["rollback"])
        self.d = dp.Deployer(self.store, self.runner)
        back = self.d.rollback("o1", "web", "prod")
        self.assertEqual(self.status(back), "failed")
        self.assertEqual(self.status(second), "live")
        self.assertIn("rollback failed", self.d.get("o1", back)["log"])

    def test_a_gate_that_raises_fails_closed(self):
        def broken(project, env, ref):
            raise RuntimeError("ci unreachable")
        self.d = dp.Deployer(self.store, self.runner, gate=broken)
        dep = self.d.deploy("o1", "web", "prod", "v1")
        self.assertEqual(self.status(dep), "failed")
        self.assertEqual(self.runner.calls, [])
        self.assertIn("gate error", self.store.query("SELECT gate FROM deployments WHERE id = ?", (dep,))[0][0])

    def test_repeated_rollbacks_walk_back_and_never_return_to_a_rolled_back_ref(self):
        for ref in ("v1", "v2", "v3"):
            self.d.deploy("o1", "web", "prod", ref)

        def served():
            return self.store.query("SELECT ref FROM deployments WHERE org = 'o1' AND project = 'web' AND env = 'prod' "
                                    "AND status = 'live' ORDER BY rowid DESC")[0][0]

        self.d.rollback("o1", "web", "prod")  # v3 out, v2 in
        self.assertEqual(served(), "v2")
        self.d.rollback("o1", "web", "prod")  # v2 out, v1 in: never forward to v3 or back to v2
        self.assertEqual(served(), "v1")
        with self.assertRaises(dp.DeployError):
            self.d.rollback("o1", "web", "prod")  # v2 and v3 were both rolled back: nothing earlier to go to
        self.assertEqual(served(), "v1")

    def test_a_runner_interrupt_marks_the_row_failed_and_frees_the_environment(self):
        class Interrupted(FakeRunner):
            def build(self, spec):
                raise KeyboardInterrupt()
        self.d = dp.Deployer(self.store, Interrupted(), emit=lambda kind, data: self.events.append((kind, data)))
        with self.assertRaises(KeyboardInterrupt):
            self.d.deploy("o1", "web", "prod", "v1")
        self.assertEqual(self.store.query("SELECT status FROM deployments")[0][0], "failed")
        self.d = dp.Deployer(self.store, FakeRunner())
        self.assertEqual(self.status(self.d.deploy("o1", "web", "prod", "v2")), "live")

    def test_an_event_listener_that_raises_does_not_strand_the_deploy(self):
        def boom(kind, data):
            raise RuntimeError("listener down")
        self.d = dp.Deployer(self.store, self.runner, emit=boom)
        self.assertEqual(self.status(self.d.deploy("o1", "web", "prod", "v1")), "live")

    def test_an_operator_can_abandon_a_stuck_deploy_of_its_own_org_only(self):
        stuck = self.d.create("o1", "web", "prod", "v1")
        with self.assertRaises(dp.DeployError):
            self.d.deploy("o1", "web", "prod", "v2")
        with self.assertRaises(dp.NotFound):
            self.d.abandon("o2", stuck)
        self.d.abandon("o1", stuck)
        self.assertEqual(self.status(stuck), "failed")
        self.assertEqual(self.status(self.d.deploy("o1", "web", "prod", "v2")), "live")
        with self.assertRaises(dp.DeployError):
            self.d.abandon("o1", stuck)

    def test_a_gate_returning_one_reason_as_a_string(self):
        self.d = dp.Deployer(self.store, self.runner, gate=lambda p, e, r: (False, "tests red"))
        dep = self.d.deploy("o1", "web", "prod", "v1")
        self.assertEqual(self.store.query("SELECT gate FROM deployments WHERE id = ?", (dep,))[0][0], "tests red")

    def test_a_red_gate_with_falsy_non_string_reasons_fails_closed_without_raising(self):
        for reasons in (None, False, "", 0, ()):
            self.d = dp.Deployer(self.store, self.runner, gate=lambda p, e, r, x=reasons: (False, x))
            dep = self.d.deploy("o1", "web", "prod", "v1")
            self.assertEqual(self.status(dep), "failed")
            self.assertEqual(self.store.query("SELECT gate FROM deployments WHERE id = ?", (dep,))[0][0], "red")
        self.assertEqual(self.runner.calls, [])

    def test_an_abandon_while_the_runner_is_still_deploying_is_refused(self):
        outcome = []
        dep = self.d.create("o1", "web", "prod", "v1")

        class Racing(FakeRunner):
            def deploy(inner, spec):
                try:
                    self.d.abandon("o1", dep)
                except dp.DeployError as e:
                    outcome.append(str(e))
                return "deploy v1 ok\n"
        self.d = dp.Deployer(self.store, Racing(), emit=lambda kind, data: self.events.append((kind, data)))
        self.d.run(dep, "o1")
        self.assertEqual(len(outcome), 1)
        self.assertEqual(self.status(dep), "live")

    def test_the_stored_log_keeps_only_its_newest_text(self):
        self.addCleanup(setattr, dp, "LOG_CAP", dp.LOG_CAP)
        dp.LOG_CAP = 50
        self.d = dp.Deployer(self.store, FakeRunner(output={"build": "x" * 40 + "\n", "deploy": "y" * 40 + "\n"}))
        dep = self.d.deploy("o1", "web", "prod", "v1")
        log = self.d.get("o1", dep)["log"]
        self.assertEqual(len(log), 50)
        self.assertTrue(log.endswith("y" * 40 + "\n"))

    def test_a_target_may_not_climb_out_of_its_path(self):
        with self.assertRaises(dp.DeployError):
            dp.create_environment(self.store, "o1", "web", "canary", "compose", "stack/../../x.yml")


class Ctx:
    """The API's per-request context as the deploy handlers use it."""

    def __init__(self, store):
        self.store = store
        self.actor = type("Actor", (), {"member_id": "m-owner"})()
        self.events = []

    def emit(self, kind, data):
        self.events.append((kind, data))


class DeployRoutes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-deploy-routes-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        self.ctx = Ctx(self.store)
        dp.create_environment(self.store, "o1", "web","prod", "docker", "web-prod")

    def handler(self, method, pattern, runner=None):
        for m, p, scope, fn in dp.routes(runner=runner, gate=lambda project, env, ref: (True, [])):
            if (m, p) == (method, pattern):
                return scope, fn
        self.fail("no route %s %s" % (method, pattern))

    def test_route_table_names_patterns_and_scopes(self):
        table = [(m, p, s) for m, p, s, _ in dp.routes()]
        self.assertEqual(table, [
            ("POST", "/api/v1/orgs/{org}/projects/{project}/environments", "projects:write"),
            ("GET", "/api/v1/orgs/{org}/projects/{project}/environments", "orgs:read"),
            ("POST", "/api/v1/orgs/{org}/projects/{project}/deployments", "deploy:run"),
            ("POST", "/api/v1/orgs/{org}/projects/{project}/deployments/rollback", "deploy:run"),
            ("GET", "/api/v1/orgs/{org}/projects/{project}/deployments", "orgs:read"),
            ("GET", "/api/v1/orgs/{org}/deployments/{id}", "orgs:read"),
            ("GET", "/api/v1/orgs/{org}/deployments/{id}/logs", "orgs:read"),
            ("POST", "/api/v1/orgs/{org}/deployments/{id}/abandon", "deploy:run"),
        ])

    def test_rollback_needs_a_runner_but_not_a_gate(self):
        fn = [h for m, p, _, h in dp.routes(runner=FakeRunner())
              if (m, p) == ("POST", "/api/v1/orgs/{org}/projects/{project}/deployments/rollback")][0]
        status, body = fn(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod"})
        self.assertEqual((status, body["error"]["code"]), (404, "not_found"))

    def test_writes_without_a_runner_answer_503_and_reads_still_work(self):
        _, fn = self.handler("POST", "/api/v1/orgs/{org}/projects/{project}/deployments")
        status, body = fn(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod", "ref": "v1"})
        self.assertEqual((status, body["error"]["code"]), (503, "no_runner"))
        _, fn = self.handler("GET", "/api/v1/orgs/{org}/projects/{project}/environments")
        status, body = fn(self.ctx, {"org": "o1", "project": "web"}, None)
        self.assertEqual((status, [e["name"] for e in body["environments"]]), (200, ["prod"]))

    def test_writes_without_an_explicit_gate_refuse_to_deploy(self):
        fn = [h for m, p, _, h in dp.routes(runner=FakeRunner())
              if (m, p) == ("POST", "/api/v1/orgs/{org}/projects/{project}/deployments")][0]
        status, body = fn(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod", "ref": "v1"})
        self.assertEqual((status, body["error"]["code"]), (503, "no_gate"))
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM deployments")[0][0], 0)

    def test_deploy_through_the_handler_returns_the_live_row(self):
        runner = FakeRunner()
        _, fn = self.handler("POST", "/api/v1/orgs/{org}/projects/{project}/deployments", runner)
        status, body = fn(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod", "ref": "v1"})
        self.assertEqual(status, 201)
        self.assertEqual((body["status"], body["ref"], body["env"]), ("live", "v1", "prod"))
        self.assertEqual(self.ctx.events[-1][0], "deploy.finished")

    def test_a_rollback_of_a_deployment_that_no_longer_serves_changes_nothing(self):
        """The page asks its reader about the deployment it shows; one that went live since is not what was meant."""
        runner = FakeRunner()
        _, deploy = self.handler("POST", "/api/v1/orgs/{org}/projects/{project}/deployments", runner)
        first, second = [deploy(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod", "ref": ref})[1]["id"] for ref in ("v1", "v2")]
        _, roll = self.handler("POST", "/api/v1/orgs/{org}/projects/{project}/deployments/rollback", runner)
        calls = list(runner.calls)
        status, body = roll(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod", "deployment": first})
        self.assertEqual((status, body["error"]["code"]), (409, "not_live"))
        self.assertEqual(runner.calls, calls)
        status, body = roll(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod", "deployment": second})
        self.assertEqual((status, body["ref"]), (201, "v1"))
        with mock.patch.object(web, "_deploy_project", return_value=("web", None)):  # the page's route names the one it showed
            status, body = web._rollback({("POST", web._DEP + "/rollback"): roll})(self.ctx, {"org": "o1", "id": second}, {})
        self.assertEqual((status, body["error"]["code"]), (409, "not_live"))

    def test_unknown_environment_and_empty_rollback_answer_404(self):
        _, fn = self.handler("POST", "/api/v1/orgs/{org}/projects/{project}/deployments", FakeRunner())
        status, body = fn(self.ctx, {"org": "o1", "project": "web"}, {"env": "nowhere", "ref": "v1"})
        self.assertEqual((status, body["error"]["code"]), (404, "not_found"))
        _, fn = self.handler("POST", "/api/v1/orgs/{org}/projects/{project}/deployments/rollback", FakeRunner())
        status, body = fn(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod"})
        self.assertEqual((status, body["error"]["code"]), (404, "not_found"))

    def test_another_org_cannot_reach_a_deployment_or_its_environment(self):
        runner = FakeRunner()
        _, deploy = self.handler("POST", "/api/v1/orgs/{org}/projects/{project}/deployments", runner)
        _, body = deploy(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod", "ref": "v1"})
        dep_id = body["id"]
        _, get = self.handler("GET", "/api/v1/orgs/{org}/deployments/{id}", runner)
        _, logs = self.handler("GET", "/api/v1/orgs/{org}/deployments/{id}/logs", runner)
        _, rollback = self.handler("POST", "/api/v1/orgs/{org}/projects/{project}/deployments/rollback", runner)
        _, envs = self.handler("GET", "/api/v1/orgs/{org}/projects/{project}/environments")
        _, deps = self.handler("GET", "/api/v1/orgs/{org}/projects/{project}/deployments")
        status, out = get(self.ctx, {"org": "o2", "id": dep_id}, None)
        self.assertEqual((status, out["error"]["code"]), (404, "not_found"))
        status, out = logs(self.ctx, {"org": "o2", "id": dep_id, "query": {"since": "0"}}, None)
        self.assertEqual((status, out["error"]["code"]), (404, "not_found"))
        status, out = deploy(self.ctx, {"org": "o2", "project": "web"}, {"env": "prod", "ref": "v9"})
        self.assertEqual((status, out["error"]["code"]), (404, "not_found"))
        status, out = rollback(self.ctx, {"org": "o2", "project": "web"}, {"env": "prod"})
        self.assertEqual((status, out["error"]["code"]), (404, "not_found"))
        self.assertEqual(envs(self.ctx, {"org": "o2", "project": "web"}, None)[1]["environments"], [])
        self.assertEqual(deps(self.ctx, {"org": "o2", "project": "web"}, None)[1]["deployments"], [])
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM deployments WHERE org = 'o2'")[0][0], 0)
        self.assertEqual(get(self.ctx, {"org": "o1", "id": dep_id}, None)[1]["status"], "live")

    def test_logs_route_reads_since_and_refuses_a_bad_offset(self):
        runner = FakeRunner()
        _, deploy = self.handler("POST", "/api/v1/orgs/{org}/projects/{project}/deployments", runner)
        _, body = deploy(self.ctx, {"org": "o1", "project": "web"}, {"env": "prod", "ref": "v1"})
        _, logs = self.handler("GET", "/api/v1/orgs/{org}/deployments/{id}/logs", runner)
        status, out = logs(self.ctx, {"org": "o1", "id": body["id"], "query": {"since": "12"}}, None)
        self.assertEqual((status, out["log"]), (200, "deploy v1 ok\n"))
        status, out = logs(self.ctx, {"org": "o1", "id": body["id"], "query": {"since": "x"}}, None)
        self.assertEqual((status, out["error"]["code"]), (400, "invalid"))
        _, get = self.handler("GET", "/api/v1/orgs/{org}/deployments/{id}", runner)
        status, out = get(self.ctx, {"org": "o1", "id": "nope"}, None)
        self.assertEqual((status, out["error"]["code"]), (404, "not_found"))


if __name__ == "__main__":
    unittest.main()
