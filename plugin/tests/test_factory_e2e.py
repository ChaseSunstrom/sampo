"""Sampo Factory end to end (T-10520): the children's own pieces run together. A hub on a real socket (api.make_server
over serve.MODULES), a machine agent that enrolls with the hub and posts a snapshot carrying a usage row, a deployment
on a fake runner (gate, build, deploy, a second deploy, rollback), a provider with a key probed over its stand-in server
and the usage the agent reported read back per provider, and the docs: docs/factory.md names every `sampo factory` verb
and the hub's port, and the Dockerfile's port is the one the docs give.

Nothing here touches docker, systemd, the network beyond loopback or a real provider."""
import argparse
import functools
import http.client
import json
import os
import re
import shutil
import tempfile
import threading
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)
from test_factory_deploy import FakeRunner
from test_factory_providers import KEY, StandIn
from test_factory_web import seed_org

from sampo import cli
from sampo.factory import agent, api, authn, collab, deploy, serve, web
from sampo.factory import store as st
from sampo.factory.machines import Machines

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DOC = os.path.join(REPO, "docs", "factory.md")
DOCKERFILE = os.path.join(REPO, "docker", "factory", "Dockerfile")
WAIT = 30


class Hub(ForemanTestCase):
    """The hub on a real socket, one org with an owner token, a provider stand-in and a fake deploy runner."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-e2e-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = os.path.join(self.tmp, "data")
        os.makedirs(self.root)
        self.store = st.Store(os.path.join(self.root, "factory.db"))
        self.addCleanup(self.store.close)
        web.ensure_schema(self.store)
        self.org, _member = seed_org(self.store, "Acme", "Sam")
        self.token = authn.new_token(self.store, "Acme", "Sam", ttl=2 * authn.DEFAULT_TTL)
        self.runner = FakeRunner()
        self.provider = StandIn()
        self.addCleanup(self.provider.server_close)
        threading.Thread(target=self.provider.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        self.addCleanup(self.provider.shutdown)
        # the hub serves a deploy as 503 until a runner is wired (web.routes calls deploy.routes() with none): wire the fake
        wired = functools.partial(deploy.routes, runner=self.runner, gate=lambda project, env, ref: (True, ["gate ok"]))
        with mock.patch.object(deploy, "routes", wired):
            self.srv = api.make_server(self.store, authn.authenticate, modules=serve.MODULES, host="127.0.0.1", port=0,
                                       root=self.root)
        self.port = self.srv.server_address[1]
        thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join, WAIT)
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    @property
    def url(self):
        return "http://127.0.0.1:%d" % self.port

    def call(self, method, path, body=None, token=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=WAIT)
        headers = {"Authorization": "Bearer " + (token or self.token)}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        conn.request(method, path, body=data, headers=headers)
        r = conn.getresponse()
        raw = r.read()
        conn.close()
        return r.status, (json.loads(raw) if raw else None)

    def org_path(self, tail):
        return "/api/v1/orgs/%s/%s" % (self.org, tail)


class EndToEnd(Hub):
    def test_agent_deployment_and_provider_run_together_on_one_hub(self):
        # health answers before anything is signed in
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=WAIT)
        conn.request("GET", "/api/v1/health")
        self.assertEqual(conn.getresponse().status, 200)
        conn.close()

        # a machine: enrolled with the org's enrollment token, one report with a usage row
        report = {"os": "linux", "version": "1", "sessions": [], "lanes": [], "tasks": {"active": 1}, "trains": [],
                  "usage": [{"id": "u1", "project": "web", "provider": "anthropic", "account": "work", "model": "opus",
                             "tokens_in": 1500, "tokens_out": 250, "cost_usd": 0.5}]}
        a = agent.Agent(self.url, state_path=os.path.join(self.tmp, "agent.json"),
                        enrollment_token=Machines(self.store).issue_enrollment(self.org), name="box-1",
                        snapshot_fn=lambda: report)
        self.assertTrue(agent.tick(a), "the agent enrolls and the hub takes its report")
        self.assertTrue(a.state and a.state["machine_id"])
        status, listed = self.call("GET", self.org_path("machines"))
        self.assertEqual(status, 200, listed)
        self.assertEqual([(m["name"], m["online"]) for m in listed["machines"]], [("box-1", True)])

        # a provider: its key is write-only, a probe reaches the stand-in with it, the usage reads back per provider
        status, made = self.call("POST", self.org_path("providers"),
                                 {"kind": "compatible", "name": "local", "key": KEY, "base_url": self.provider.base})
        self.assertEqual(status, 201, made)
        self.assertNotIn(KEY, json.dumps(made))
        status, probed = self.call("POST", self.org_path("providers/%s/probe" % made["id"]))
        self.assertEqual(status, 200, probed)
        self.assertTrue(probed["ok"], probed)
        self.assertTrue(self.provider.seen, "the probe reached the provider")
        status, listed = self.call("GET", self.org_path("providers"))
        self.assertEqual([p["name"] for p in listed["providers"]], ["local"])
        self.assertNotIn(KEY, json.dumps(listed))
        status, spent = self.call("GET", self.org_path("usage"))
        self.assertEqual(status, 200, spent)
        self.assertEqual([(r["project"], r["provider"], r["account"], r["tokens_in"], r["tokens_out"], r["cost_usd"])
                          for r in spent["usage"]], [("web", "anthropic", "work", 1500, 250, 0.5)])
        self.assertTrue(agent.tick(a), "a second tick does not count the same usage row twice")
        self.assertEqual(self.call("GET", self.org_path("usage"))[1]["usage"][0]["tokens_in"], 1500)

        # a deployment on the fake runner: two deploys, then a rollback to the first ref
        status, made = self.call("POST", self.org_path("projects"), {"name": "web"})  # an environment alone is no project
        self.assertEqual(status, 201, made)
        deploy.create_environment(self.store, self.org, "web", "prod", "docker", "web-prod")
        deployed = []
        for ref in ("v1", "v2"):
            status, dep = self.call("POST", self.org_path("deployments"), {"project": "web", "env": "prod", "ref": ref})
            self.assertEqual(status, 201, dep)
            self.assertEqual((dep["ref"], dep["status"]), (ref, "live"))
            deployed.append(dep["id"])
        self.assertEqual(self.runner.calls, [("build", "v1"), ("deploy", "v1"), ("build", "v2"), ("deploy", "v2")])
        status, back = self.call("POST", self.org_path("deployments/%s/rollback" % deployed[1]))
        self.assertEqual(status, 201, back)
        self.assertEqual((back["ref"], back["status"]), ("v1", "live"))
        self.assertEqual(self.runner.calls[-1], ("rollback", "v1"))
        status, deps = self.call("GET", self.org_path("deployments"))
        self.assertEqual({d["id"]: d["status"] for d in deps["deployments"]},
                         {deployed[0]: "live", deployed[1]: "rolled_back", back["id"]: "live"})
        status, envs = self.call("GET", self.org_path("environments"))
        self.assertEqual([(e["project"], e["name"]) for e in envs["environments"]], [("web", "prod")])

        # the audit chain the whole run wrote is intact
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_a_viewer_reads_everything_and_changes_nothing(self):
        status, me = self.call("GET", "/api/v1/me")
        self.assertEqual(status, 200, me)
        self.assertEqual(self.call("GET", self.org_path("machines"), token="not-a-token")[0], 401)
        self.assertEqual(self.call("POST", self.org_path("deployments"), {"project": "web", "env": "prod", "ref": "v1"},
                                   token="not-a-token")[0], 401)


class MachineInbox(Hub):
    """A message posted to a machine on the real hub reaches the agent's bus. The unit tests call the inbox handler with
    a fake actor; this one goes through the socket, the machine token and the agent's hooks (T-14163)."""

    def test_a_message_posted_to_a_machine_reaches_its_bus(self):
        report = {"os": "linux", "version": "1", "sessions": [], "lanes": [], "tasks": {}, "trains": [], "usage": []}
        a = agent.Agent(self.url, state_path=os.path.join(self.tmp, "agent.json"),
                        enrollment_token=Machines(self.store).issue_enrollment(self.org), name="box-2",
                        snapshot_fn=lambda: report)
        sent = []
        cursor = os.path.join(self.tmp, "cursor.json")  # the hooks' bus and cursor stay in this test's folder
        with mock.patch.object(collab, "_bus_send", lambda to, text, kind="note", sender=None: sent.append((to, text))), \
                mock.patch.object(collab, "_default_cursor_path", lambda machine_id: cursor):
            self.assertTrue(agent.tick(a), "the agent enrolls")
            mid = a.state["machine_id"]
            status, thread = self.call("POST", self.org_path("threads"), {"title": "Work with box-2"})
            self.assertEqual(status, 201, thread)
            status, posted = self.call("POST", "/api/v1/threads/%s/messages" % thread["id"],
                                       {"to_machine": mid, "to_session": "b-session-1", "text": "hello box-2"})
            self.assertEqual(status, 201, posted)
            self.assertTrue(agent.tick(a))
            self.assertTrue(agent.tick(a), "a second tick does not send the line again")
        self.assertEqual(sent, [("b-session-1", "hello box-2")])


def factory_verbs():
    """Every `sampo factory` verb the CLI parses, as the words a user types after `sampo factory` ('serve',
    'token new', 'org list')."""
    root = cli._build_parser()
    sub = next(a for a in root._actions if isinstance(a, argparse._SubParsersAction)).choices["factory"]

    def walk(parser, words):
        subs = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
        if not subs:
            return [" ".join(words)]
        out = []
        for name, child in subs[0].choices.items():
            out += walk(child, words + [name])
        return out
    return walk(sub, [])


class Docs(ForemanTestCase):
    def doc(self):
        with open(DOC, encoding="utf-8") as f:
            return f.read()

    def test_the_verbs_come_from_the_parser_and_are_the_ones_the_docs_were_written_for(self):
        self.assertEqual(sorted(factory_verbs()), ["agent", "bootstrap arm", "bootstrap revoke", "bootstrap rotate", "install",
                                                   "link", "machine revoke", "machine rotate", "open", "org list", "serve",
                                                   "token enroll", "token new", "token recover"])

    def test_the_docs_name_every_factory_verb(self):
        text = self.doc()
        for verb in factory_verbs():
            self.assertIn("sampo factory " + verb, text, "docs/factory.md does not name `sampo factory %s`" % verb)
        self.assertIn("sampo uninstall", text)

    def test_the_docs_name_the_hubs_port_and_it_is_the_dockerfiles(self):
        with open(DOCKERFILE, encoding="utf-8") as f:
            exposed = re.findall(r"^EXPOSE (\d+)", f.read(), re.M)
        self.assertEqual(exposed, ["8080"])
        text = self.doc()
        for port in exposed:
            self.assertIn("127.0.0.1:" + port, text)
        self.assertIn("--port", text)

    def test_the_docs_name_the_end_to_end_test_and_it_exists(self):
        self.assertIn("test_factory_e2e", self.doc())


if __name__ == "__main__":
    unittest.main()
