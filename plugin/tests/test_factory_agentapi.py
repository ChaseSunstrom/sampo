"""Explicitly assigned, single-use Factory proposals. All actors and data live in the local test store."""
import json
from unittest import mock

from test_factory_settings_ui import SettingsBrowser
from sampo.factory import authn, authz, config
from sampo.factory import store as st


class AgentFixture(SettingsBrowser):
    def setUp(self):
        super().setUp()
        self.path = f"/api/v1/orgs/{self.acme}/requests"
        self.member = st.new_id()
        with self.store.tx() as db:
            db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES (?, ?, 'Ada', 'member', ?)",
                       (self.member, self.acme, st.now()))
        self.owner = authn.authenticate(self.store, "Bearer " + self.acme_token)
        self.cookie = authn.start_session(self.store, self.owner)
        self.agent = self.issue(["projects:write", "config:read"])
        self.provider = config.StoreOrgProvider(self.store)

    def issue(self, scopes):
        return authz.issue(self.store, self.owner, self.member, scopes, 3600, self.acme, members=authn.Members(self.store))

    def api(self, method, token=None, suffix="", body=None, status=200):
        code, _, raw = self.call(method, self.path + suffix, token=token, body=body,
                                 cookie=None if token else self.cookie, headers={"X-Requested-With": "sampo-factory"})
        self.assertEqual(code, status, raw)
        return json.loads(raw)

    def ask(self, key="budget.day"):
        return self.api("POST", body={"action": "ask", "agent": self.member, "key": key})["id"]

    def propose(self, req, value, status=200, token=None):
        self.api("POST", token or self.agent, "/propose", {"id": req, "value": value}, status)

    def decide(self, req, action, status=200):
        body = {"id": req, "action": action}
        if action != "dismiss":
            body["review"] = self.api("GET")["mine"]["review"]
        self.api("POST", body=body, status=status)


class AgentAPI(AgentFixture):
    def test_scope_assignment_approval_once_and_audit(self):
        req = self.ask()
        self.assertEqual(self.api("GET", self.agent)["assigned"][0]["key"], "budget.day")
        self.propose(req, 5, 403, self.issue(["config:read"]))
        self.propose(req, 5, 403, self.issue(["projects:write"]))
        self.propose(req, 5, 403, self.issue(["projects:write", "config:read", "orgs:read"]))
        self.propose(req, 5, 403, self.beta_token)
        self.propose(req, 5, 403, self.acme_token)
        self.propose(req, 5)
        self.propose(req, 6, 409)
        self.api("POST", body={"id": req, "action": "approve", "review": req}, status=409)
        self.api("POST", self.agent, body={"id": req, "action": "approve"}, status=403)
        self.api("POST", self.acme_token, body={"id": req, "action": "approve"}, status=403)
        self.assertEqual(self.provider.read(self.acme), {})
        self.decide(req, "approve")
        self.assertEqual(self.provider.read(self.acme), {"budget.day": 5.0})
        self.decide(req, "approve", 409)
        self.decide(req, "undo")
        self.assertEqual(self.provider.read(self.acme), {})
        self.decide(req, "undo", 409)
        self.assertEqual(self.store.query("SELECT actor, action FROM audit WHERE target = ? ORDER BY seq", (req,)),
                         [(self.acme_member, "agent.ask"), (self.member, "agent.propose"),
                          (self.acme_member, "agent.approve"), (self.acme_member, "agent.undo")])

    def test_stale_approval_undo_and_revoked_agent(self):
        req = self.ask()
        self.propose(req, 7)
        self.provider.write(self.acme, "budget.day", 12)
        self.decide(req, "approve", 409)
        self.decide(req, "dismiss")
        req = self.ask()
        self.propose(req, 8)
        self.decide(req, "approve")
        self.provider.write(self.acme, "budget.day", 4)
        self.decide(req, "undo", 409)
        self.decide(req, "dismiss")
        req = self.ask()
        self.propose(req, 5)
        with self.store.tx() as db:
            db.execute("UPDATE tokens SET revoked=1 WHERE id=?", (self.agent.split(".")[0],))
        self.decide(req, "approve", 403)
        self.assertEqual(self.provider.read(self.acme), {"budget.day": 4})

    def test_demoting_the_proposer_before_approval_leaves_the_setting_untouched(self):
        req = self.ask()
        self.propose(req, 7)
        with self.store.tx() as db:
            db.execute("UPDATE members SET role='viewer' WHERE id=?", (self.member,))
        self.decide(req, "approve", 403)
        self.assertEqual(self.provider.read(self.acme), {})
        self.assertEqual(self.api("GET")["mine"]["phase"], "proposed")

    def test_revoked_proposer_parent_blocks_approval_with_an_independent_live_session(self):
        members = authn.Members(self.store)
        parent = authz.issue(self.store, self.owner, self.acme_member, sorted(self.owner.scopes),
                             3600, self.acme, members=members)
        issuer = authn.authenticate(self.store, "Bearer " + parent)
        # Authentication can cross a second boundary. Give the child a shorter lifetime, keeping the
        # issuer's expiry check active so only the subsequent revocation can invalidate the proposal.
        issued = self.store.query("SELECT issued_at FROM tokens WHERE id=?", (issuer.token_id,))[0][0]
        scopes = ["projects:write", "config:read"]
        with mock.patch.object(authz, "_now", return_value=issued + 1):
            with self.assertRaises(authz.Denied) as denied:
                authz.issue(self.store, issuer, self.member, scopes, 3600, self.acme, members=members)
            self.assertEqual(denied.exception.reason, "outlives_issuer")
            child = authz.issue(self.store, issuer, self.member, scopes, 1800, self.acme, members=members)
        req = self.ask()
        self.propose(req, 7, token=child)
        with self.store.tx() as db:
            db.execute("UPDATE tokens SET revoked=1 WHERE id=?", (issuer.token_id,))
        self.decide(req, "approve", 403)
        self.assertEqual(self.provider.read(self.acme), {})
        self.assertEqual(self.api("GET")["mine"]["phase"], "proposed")

    def test_wrong_assignee_and_demoted_owner_cannot_complete_an_open_request(self):
        req = self.ask()
        other = st.new_id()
        with self.store.tx() as db:
            db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES (?, ?, 'Jo', 'member', ?)",
                       (other, self.acme, st.now()))
        token = authz.issue(self.store, self.owner, other, ["projects:write", "config:read"], 3600, self.acme,
                            members=authn.Members(self.store))
        self.assertFalse(self.api("GET", token)["assigned"])
        self.propose(req, 6, 409, token)
        self.propose(req, 5)
        with self.store.tx() as db:
            db.execute("UPDATE members SET role='viewer' WHERE id=?", (self.acme_member,))
        self.decide(req, "approve", 403)
        self.assertEqual(self.provider.read(self.acme), {})

    def test_view_is_only_an_ordered_set_of_builtin_links(self):
        req = self.ask("workspace.links")
        for bad in (["unknown"], ["tasks", "tasks"], [{"path": "tasks"}], "tasks"):
            self.propose(req, bad, 400)
        self.propose(req, ["tasks", "lanes"])
        self.assertEqual(self.api("GET")["links"], [])
        self.decide(req, "approve")
        self.assertEqual(self.api("GET")["links"], ["tasks", "lanes"])
        self.decide(req, "undo")
        self.assertEqual(self.api("GET")["links"], [])


class AgentConsole(AgentFixture):
    def test_browser_asks_then_reviews_applies_and_undoes(self):
        b, ev, until = self.open_settings(self.acme_token)
        ev("""findEl('[data-view="console"][href]').click()""")
        until("!!findEl('#ask-agent')")
        ev("findEl('#ask-target').value='budget.day'; findEl('#ask-agent').click()")
        until("!!findEl('#agent-waiting')")
        request = self.api("GET", self.agent)["assigned"][0]
        self.assertEqual((request["asker"], request["key"]), (self.acme_member, "budget.day"))
        self.propose(request["id"], 4.5)
        ev("findEl('#agent-refresh').click()")
        until("!!findEl('#agent-approve')")
        for scheme in ("light", "dark"):
            b.emulate((390, 844), 1, scheme=scheme, reduced=True)
            until(f"document.documentElement.dataset.scheme === '{scheme}'")
            self.assertTrue(ev("document.documentElement.scrollWidth <= innerWidth"))
            self.assertIn("4.5", ev("findEl('#agent-diff').innerText"))
        self.assertEqual(self.provider.read(self.acme), {})
        ev("findEl('#agent-approve').click()")
        until("!!findEl('#agent-undo')")
        self.assertEqual(self.provider.read(self.acme), {"budget.day": 4.5})
        ev("findEl('#agent-undo').click()")
        until("!!findEl('#agent-undone')")
        self.assertEqual(self.provider.read(self.acme), {})

    def test_approved_panel_contains_only_the_selected_org_views(self):
        req = self.ask("workspace.links")
        self.propose(req, ["tasks", "settings"])
        self.decide(req, "approve")
        _, ev, until = self.open_settings(self.acme_token)
        ev("""findEl('[data-view="console"][href]').click()""")
        until("!!findEl('#agent-links a')")
        self.assertEqual(ev("Array.from(document.querySelectorAll('#agent-links a'), a=>a.hash)"),
                         [f"#/orgs/{self.acme}/tasks", f"#/orgs/{self.acme}/settings"])
