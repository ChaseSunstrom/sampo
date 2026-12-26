"""The Factory's organization configuration layer (T-10572, k11 of T-10493): GET and PUT /api/v1/orgs/{org}/config over a
real socket, on the real org tables and authz tokens, and the Store-backed provider that replaces the file-backed one as
layers.org_provider.

An org owner sets and pins a key; a viewer reads and cannot write; a member of another org is refused; every write is in
the audit chain and the event stream; a bad key or value writes nothing."""
import http.client
import json
import os
import shutil
import tempfile
import threading
import unittest

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)
from test_factory_web import seed_org, seed_token

from sampo.factory import api, authn, authz, config, events, orgs
from sampo.factory import store as st
from sampo.knobs import layers

WAIT = 30
KEY = "budget.day"  # a registered float setting (cat_spend)


class ConfigCase(ForemanTestCase):
    """A hub over a temp store on port 0: Acme (an owner, a viewer, a member) and Beta (an owner)."""

    def setUp(self):
        super().setUp()
        self.dir = tempfile.mkdtemp(prefix="factory-config-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.store = st.Store(os.path.join(self.dir, "factory.db"))
        self.addCleanup(self.store.close)
        authn.ensure_schema(self.store)
        config.ensure_schema(self.store)
        events.ensure(self.store)
        self.acme = None
        self.acme_token = authn.new_token(self.store, "Acme", "Sam", ttl=2 * authn.DEFAULT_TTL)
        self.acme = self.store.query("SELECT id FROM orgs WHERE name = 'Acme'")[0][0]
        self.sam = self.store.query("SELECT id FROM members WHERE name = 'Sam'")[0][0]
        self.viewer_token = self.token_for("Vi", "viewer")
        self.member_token = self.token_for("Mo", "member")
        self.beta, beta_member = seed_org(self.store, "Beta", "Bo")
        self.beta_token = seed_token(self.store, beta_member, self.beta)
        self.srv = api.make_server(self.store, authn.authenticate, modules=[orgs, config], host="127.0.0.1", port=0,
                                   root=self.dir)
        self.port = self.srv.server_address[1]
        thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join, WAIT)
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def token_for(self, name, role):
        mid = st.new_id()
        with self.store.tx() as db:
            db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES (?, ?, ?, ?, ?)",
                       (mid, self.acme, name, role, st.now()))
        owner = authz.authenticate(self.store, "Bearer " + self.acme_token)
        return authz.issue(self.store, owner, mid, sorted(authz.role_scopes(role)), 86400, self.acme,
                           members=authn.Members(self.store))

    def call(self, method, path, token=None, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=WAIT)
        headers = {"Authorization": "Bearer " + token} if token else {}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        conn.request(method, path, body=data, headers=headers)
        r = conn.getresponse()
        raw = r.read()
        conn.close()
        return r.status, (json.loads(raw) if raw else None)

    def get(self, token, org=None):
        return self.call("GET", "/api/v1/orgs/%s/config" % (org or self.acme), token)

    def put(self, token, body, org=None):
        return self.call("PUT", "/api/v1/orgs/%s/config" % (org or self.acme), token, body)

    def audit_actions(self):
        return [r[0] for r in self.store.query("SELECT action FROM audit WHERE action LIKE 'config.%' ORDER BY seq")]

    def event_types(self):
        return [r[0] for r in self.store.query("SELECT type FROM events WHERE type LIKE 'config.%' ORDER BY seq")]


class OrgConfigRoutes(ConfigCase):
    def test_an_owner_sets_a_key_and_reads_it_back_in_its_type(self):
        status, body = self.put(self.acme_token, {"key": KEY, "value": "7.5"})  # a string: cleaned by the key's type
        self.assertEqual(status, 200, body)
        self.assertEqual(body["config"], {KEY: 7.5})
        status, body = self.get(self.acme_token)
        self.assertEqual((status, body["config"], body["pins"]), (200, {KEY: 7.5}, {}))
        self.assertEqual(body["org"], self.acme)

    def test_an_owner_pins_a_key_with_a_reason_and_the_pin_shows(self):
        self.put(self.acme_token, {"key": KEY, "value": 4})
        status, body = self.put(self.acme_token, {"key": KEY, "pin": True, "why": "the finance cap"})
        self.assertEqual(status, 200, body)
        pin = self.get(self.acme_token)[1]["pins"][KEY]
        self.assertEqual((pin["by"], pin["why"]), (self.sam, "the finance cap"))
        self.assertRegex(pin["at"], r"^\d{4}-\d\d-\d\dT")
        self.assertEqual(self.get(self.acme_token)[1]["config"], {KEY: 4.0})

    def test_a_value_and_its_pin_can_go_in_one_write_and_an_unpin_clears_it(self):
        self.assertEqual(self.put(self.acme_token, {"key": KEY, "value": 9, "pin": True, "why": "w"})[0], 200)
        self.assertIn(KEY, self.get(self.acme_token)[1]["pins"])
        self.put(self.acme_token, {"key": KEY, "pin": False})
        body = self.get(self.acme_token)[1]
        self.assertEqual((body["config"], body["pins"]), ({KEY: 9.0}, {}))

    def test_a_viewer_reads_and_cannot_write(self):
        self.put(self.acme_token, {"key": KEY, "value": 3})
        status, body = self.get(self.viewer_token)
        self.assertEqual((status, body["config"]), (200, {KEY: 3.0}))
        status, body = self.put(self.viewer_token, {"key": KEY, "value": 99})
        self.assertEqual((status, body["error"]["code"]), (403, "scope_missing"))
        self.assertEqual(self.get(self.acme_token)[1]["config"], {KEY: 3.0}, "the refused write changed nothing")

    def test_a_member_reads_and_cannot_write(self):
        self.assertEqual(self.get(self.member_token)[0], 200)
        self.assertEqual(self.put(self.member_token, {"key": KEY, "value": 1})[0], 403)

    def test_a_member_of_another_org_sees_nothing_and_writes_nothing(self):
        self.put(self.acme_token, {"key": KEY, "value": 3})
        self.assertEqual(self.get(self.beta_token)[0], 403)
        self.assertEqual(self.put(self.beta_token, {"key": KEY, "value": 1})[0], 403)
        self.assertEqual(self.get(self.beta_token, org=self.beta)[1]["config"], {}, "Beta's own layer is empty")
        self.assertEqual(self.get(self.acme_token, org=self.beta)[0], 403, "an Acme owner has no say in Beta either")

    def test_no_token_is_a_401(self):
        self.assertEqual(self.get(None)[0], 401)
        self.assertEqual(self.put(None, {"key": KEY, "value": 1})[0], 401)

    def test_every_write_is_in_the_audit_chain_and_the_event_stream(self):
        self.put(self.acme_token, {"key": KEY, "value": 5})
        self.put(self.acme_token, {"key": KEY, "pin": True, "why": "cap"})
        self.put(self.acme_token, {"key": KEY, "pin": False})
        self.put(self.acme_token, {"key": KEY, "unset": True})
        self.assertEqual(self.audit_actions(), ["config.set", "config.pin", "config.unpin", "config.unset"])
        self.assertEqual(self.event_types(), ["config.changed"] * 4)
        self.assertEqual(self.store.verify_chain(), (True, None))
        detail = json.loads(self.store.query("SELECT detail FROM audit WHERE action = 'config.pin'")[0][0])
        self.assertEqual((detail["org"], detail["key"], detail["why"]), (self.acme, KEY, "cap"))
        rows = self.store.query("SELECT org_id, data FROM events WHERE type = 'config.changed' ORDER BY seq")
        self.assertEqual({r[0] for r in rows}, {self.acme}, "stored under the org, so its streams show it")
        self.assertEqual([json.loads(r[1])["action"] for r in rows], ["set", "pin", "unpin", "unset"])
        self.assertNotIn("value", json.loads(rows[0][1]), "an event names the change, not the value")

    def test_a_read_writes_no_audit_row_and_no_event(self):
        self.get(self.acme_token)
        self.assertEqual((self.audit_actions(), self.event_types()), ([], []))

    def test_the_events_reach_a_stream_of_the_org(self):
        self.put(self.acme_token, {"key": KEY, "value": 5})
        frames = events.Stream(self.store, [self.acme], 0).next_frames()
        self.assertEqual(len(frames), 1)
        self.assertIn(b"event: config.changed", frames[0])
        self.assertEqual(events.Stream(self.store, [self.beta], 0).next_frames(), [], "Beta's stream shows none")

    def test_refused_writes_leave_no_row_and_no_event(self):
        bad = [
            ({"key": "no.such.setting", "value": 1}, "bad_key"),
            ({"key": KEY, "value": "plenty"}, "bad_value"),
            ({"key": KEY, "value": -1}, "bad_value"),
            ({"key": KEY}, "bad_request"),
            ({"key": KEY, "value": 1, "unset": True}, "bad_request"),
            ({"key": KEY, "unset": True, "pin": True}, "bad_request"),
            ({"key": KEY, "value": 1, "pin": "yes"}, "bad_request"),
            ({"key": KEY, "value": 1, "pin": True, "why": 5}, "bad_request"),
            ({"key": KEY, "value": 1, "pin": True, "why": "x" * 400}, "bad_request"),
            ({"value": 1}, "bad_request"),
            ({"key": 7, "value": 1}, "bad_request"),
            ([1, 2], "bad_request"),
            ({"key": KEY, "pin": True}, "not_set"),  # nothing to pin
        ]
        for body, code in bad:
            with self.subTest(body=body):
                status, out = self.put(self.acme_token, body)
                self.assertEqual(out["error"]["code"], code, (status, out))
                self.assertIn(status, (400, 409))
        self.assertEqual((self.audit_actions(), self.event_types()), ([], []))
        self.assertEqual(self.get(self.acme_token)[1]["config"], {})

    def test_a_refusal_never_echoes_the_value(self):
        secret = "hunter2-not-a-number"
        _, out = self.put(self.acme_token, {"key": KEY, "value": secret})
        self.assertNotIn(secret, json.dumps(out))

    def test_a_value_over_the_limit_is_refused(self):
        status, out = self.put(self.acme_token, {"key": "autonomy.level", "value": "x" * 5000})
        self.assertEqual(status, 400, out)

    def test_unsetting_a_key_removes_it_and_its_pin_and_unsetting_nothing_changes_nothing(self):
        self.put(self.acme_token, {"key": KEY, "value": 5, "pin": True, "why": "w"})
        self.put(self.acme_token, {"key": KEY, "unset": True})
        body = self.get(self.acme_token)[1]
        self.assertEqual((body["config"], body["pins"]), ({}, {}))
        before = len(self.audit_actions())
        status, _ = self.put(self.acme_token, {"key": KEY, "unset": True})
        self.assertEqual(status, 200)
        self.assertEqual(len(self.audit_actions()), before, "no row for a no-op")

    def test_setting_the_same_value_again_is_recorded_as_a_write_but_keeps_the_pin(self):
        self.put(self.acme_token, {"key": KEY, "value": 5, "pin": True, "why": "w"})
        self.put(self.acme_token, {"key": KEY, "value": 6})
        body = self.get(self.acme_token)[1]
        self.assertEqual((body["config"], list(body["pins"])), ({KEY: 6.0}, [KEY]))

    def test_the_routes_and_their_scopes(self):
        table = {(m, p): scope for m, p, scope, _ in config.routes()}
        self.assertEqual(table, {("GET", "/api/v1/orgs/{org}/requests"): "config:read",
                                 ("POST", "/api/v1/orgs/{org}/requests"): "config:write",
                                 ("POST", "/api/v1/orgs/{org}/requests/propose"): "projects:write",
                                 ("GET", "/api/v1/orgs/{org}/config"): "config:read",
                                 ("GET", "/api/v1/orgs/{org}/config/schema"): "config:read",
                                 ("PUT", "/api/v1/orgs/{org}/config"): "config:write"})

    def test_roles_hold_the_config_scopes_a_viewer_reads_and_an_admin_writes(self):
        for role in authz.ROLES:
            self.assertIn("config:read", authz.ROLES[role], role)
        self.assertNotIn("config:write", authz.ROLES["viewer"])
        self.assertNotIn("config:write", authz.ROLES["member"])
        self.assertNotIn("config:write", authz.ROLES["maintainer"])
        self.assertIn("config:write", authz.ROLES["admin"])
        self.assertIn("config:write", authz.ROLES["owner"])

    def test_the_schema_is_applied_once_under_its_module_name(self):
        self.assertFalse(config.ensure_schema(self.store))
        self.assertEqual(self.store.query("SELECT version FROM schema_registry WHERE module = 'org_config'"), [(1,)])


class StoreOrgProvider(ConfigCase):
    """The provider the Factory installs as layers.org_provider: the settings layers read and write an org's layer
    through the store, and the knobs resolve sees the org's value."""

    def setUp(self):
        super().setUp()
        self.old = layers.org_provider
        self.addCleanup(setattr, layers, "org_provider", self.old)
        self.provider = config.install(self.store)

    def test_install_replaces_the_file_provider(self):
        self.assertIs(layers.org_provider, self.provider)

    def test_layers_set_and_resolve_go_through_the_store(self):
        layers.set("org", KEY, 8, org=self.acme)
        self.assertEqual(self.get(self.acme_token)[1]["config"], {KEY: 8.0})
        got = layers.resolve(KEY, org=self.acme)
        self.assertEqual((got.value, got.layer), (8.0, "org"))
        self.assertEqual(layers.resolve(KEY, org=self.beta).layer, "default", "Beta's layer does not see Acme's")

    def test_a_value_the_route_wrote_is_what_layers_reads(self):
        self.put(self.acme_token, {"key": KEY, "value": 2.5})
        self.assertEqual(self.provider.read(self.acme), {KEY: 2.5})
        self.assertEqual(self.provider.read(self.beta), {})

    def test_layers_unset_removes_it(self):
        layers.set("org", KEY, 8, org=self.acme)
        layers.unset("org", KEY, org=self.acme)
        self.assertEqual(self.provider.read(self.acme), {})

    def test_a_write_through_the_provider_keeps_the_pin_on_the_key(self):
        self.put(self.acme_token, {"key": KEY, "value": 8, "pin": True, "why": "w"})
        self.provider.write(self.acme, KEY, 6.0)
        self.assertIn(KEY, self.provider.pins(self.acme))
        self.assertEqual(self.provider.read(self.acme), {KEY: 6.0})

    def test_orgs_lists_the_orgs_with_a_layer(self):
        self.put(self.acme_token, {"key": KEY, "value": 8})
        self.assertEqual(self.provider.orgs(), [self.acme])

    def test_the_file_provider_has_the_same_methods(self):
        for name in ("read", "write", "unset", "orgs"):
            self.assertTrue(callable(getattr(layers.FileOrgProvider, name)), name)
            self.assertTrue(callable(getattr(config.StoreOrgProvider, name)), name)


if __name__ == "__main__":
    unittest.main()
