"""Sampo Factory orgs (T-10508): organizations, teams, members, roles, projects and repos over the route table.

The routes are driven through api.route_table([orgs]): the same Route objects the server matches with, so the path
match, the org parameter and the scope check are api.py's, not a copy. No socket is opened. Actors are stubs with a
member_id and a scope set; ROLE_SCOPES stands in for authz.ROLES (T-10506, not on this branch).

Caveat: events go to a list, not the real event stream, and the stub actor replaces authz's token check. The
criterion's "through the API" check over HTTP is test_factory_api's; authz's real scopes are open until T-10506 lands."""
import os
import shutil
import tempfile
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import api
from sampo.factory import orgs
from sampo.factory import store as st

URL = "https://example.invalid/acme/web.git"

# Stand-in for the role table of T-10506 (authz.ROLES): each role grants these scopes.
ROLE_SCOPES = {
    "owner": {"orgs:read", "orgs:write", "projects:write", "tokens:admin"},
    "admin": {"orgs:read", "orgs:write", "projects:write"},
    "maintainer": {"orgs:read", "projects:write"},
    "member": {"orgs:read"},
    "viewer": {"orgs:read"},
}


class StubActor:
    def __init__(self, member_id, scopes):
        self.member_id = member_id
        self.scopes = set(scopes)

    def can(self, scope, org_id=None):
        return scope in self.scopes


class Harness:
    """Dispatches like api.py: the route table matches the path, the scope is checked against the actor for the org
    the route names, then the handler runs with a ctx whose audit is the real store and whose emit is a recording
    sink (the real event stream is test_factory_api's)."""

    def __init__(self, store):
        self.store = store
        self.peer = "192.0.2.1"
        self.events = []
        self.routes = api.route_table([orgs])

    def ctx(self, actor):
        def audit(action, target, detail=None):
            return self.store.audit(actor.member_id if actor else "anonymous", action, target, detail)

        def emit(event_type, data=None, org_id=None):  # the same signature as api.Ctx.emit
            self.events.append((event_type, data, org_id))

        return type("Ctx", (), {"store": self.store, "actor": actor, "client": self.peer, "audit": staticmethod(audit),
                                "emit": staticmethod(emit)})()

    def call(self, method, path, body=None, actor=None):
        for route in self.routes:
            if route.method != method:
                continue
            params = route.match(path)
            if params is None:
                continue
            if route.scope is not None:
                if actor is None:
                    return 401, {"error": {"code": "unauthorized", "message": "a valid token is required"}}
                if not actor.can(route.scope, org_id=params.get(route.org_param) if route.org_param else None):
                    return 403, {"error": {"code": "scope_missing", "message": "needs " + route.scope}}
            return route.handler(self.ctx(actor), params, body or {})
        return 404, {"error": {"code": "not_found", "message": path}}


class FactoryOrgs(unittest.TestCase):
    def setUp(self):
        clean = mock.patch.object(orgs, "_guess_state", {"failures": 0, "since": None, "inflight": 0, "peers": {}})
        clean.start()
        self.addCleanup(clean.stop)
        self.tmp = tempfile.mkdtemp(prefix="factory-orgs-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        orgs.ensure_schema(self.store)
        self.h = Harness(self.store)
        self.token = orgs.new_bootstrap_token(self.store)
        status, body = self.h.call("POST", "/api/v1/bootstrap", {
            "token": self.token, "org_name": "Acme", "owner_name": "Ada"})
        self.assertEqual(status, 201, body)
        self.org = body["org"]
        self.owner = StubActor(body["owner"], ROLE_SCOPES["owner"])
        self.h.events.clear()

    def member(self, name, role):
        status, body = self.h.call("POST", "/api/v1/orgs/%s/members" % self.org,
                                   {"name": name, "role": role}, self.owner)
        self.assertEqual(status, 201, body)
        return StubActor(body["id"], ROLE_SCOPES[role])

    def audit_actions(self):
        return [r[0] for r in self.store.query("SELECT action FROM audit ORDER BY seq")]

    def test_bootstrap_token_is_stored_as_a_digest_and_works_once(self):
        digest_rows = self.store.query("SELECT digest, salt FROM bootstrap")
        self.assertEqual(len(digest_rows), 1)
        self.assertNotIn(self.token, digest_rows[0][0])
        status, body = self.h.call("POST", "/api/v1/bootstrap", {
            "token": self.token, "org_name": "Second", "owner_name": "Eve"})
        self.assertEqual(status, 409, body)
        self.assertEqual(body["error"]["code"], "bootstrap_used")
        status, body = self.h.call("POST", "/api/v1/bootstrap", {
            "token": "wrong", "org_name": "Third", "owner_name": "Ed"})
        self.assertEqual(status, 403, body)  # a wrong guess learns nothing about the used state

    def test_bootstrap_refuses_a_wrong_token_and_creates_nothing(self):
        other = tempfile.mkdtemp(prefix="factory-orgs-fresh-")
        self.addCleanup(shutil.rmtree, other, True)
        fresh = st.Store(os.path.join(other, "factory.db"))
        self.addCleanup(fresh.close)
        orgs.ensure_schema(fresh)
        h = Harness(fresh)
        orgs.new_bootstrap_token(fresh)
        armed = fresh.query("SELECT COUNT(*) FROM audit")[0][0]  # the arming row only
        status, body = h.call("POST", "/api/v1/bootstrap", {"token": "wrong", "org_name": "X", "owner_name": "Y"})
        self.assertEqual(status, 403, body)
        self.assertEqual(body["error"]["code"], "bootstrap_refused")
        status, body = h.call("POST", "/api/v1/bootstrap", {"token": "x" * 5000, "org_name": "X", "owner_name": "Y"})
        self.assertEqual(status, 403, body)
        self.assertEqual(fresh.query("SELECT COUNT(*) FROM orgs")[0][0], 0)
        self.assertEqual(fresh.query("SELECT COUNT(*) FROM audit")[0][0], armed)

    def test_an_unarmed_store_and_a_wrong_token_get_the_same_reply(self):  # T-14049
        replies = []
        for armed in (False, True):
            other = tempfile.mkdtemp(prefix="factory-orgs-reply-")
            self.addCleanup(shutil.rmtree, other, True)
            s = st.Store(os.path.join(other, "factory.db"))
            self.addCleanup(s.close)
            orgs.ensure_schema(s)
            if armed:
                orgs.new_bootstrap_token(s)
            status, body = Harness(s).call("POST", "/api/v1/bootstrap",
                                           {"token": "wrong", "org_name": "X", "owner_name": "Y"})
            self.assertEqual(s.query("SELECT COUNT(*) FROM orgs")[0][0], 0)
            replies.append((status, body))
        self.assertEqual(replies[0], replies[1])
        self.assertEqual(replies[0][1]["error"]["code"], "bootstrap_refused")

    def test_bootstrap_guesses_are_capped_while_scrypt_runs(self):
        # each guess holds 16 MiB in scrypt: with every slot in flight, one more guess is answered 503 at once
        other = tempfile.mkdtemp(prefix="factory-orgs-cap-")
        self.addCleanup(shutil.rmtree, other, True)
        fresh = st.Store(os.path.join(other, "factory.db"))
        self.addCleanup(fresh.close)
        orgs.ensure_schema(fresh)
        orgs.new_bootstrap_token(fresh)
        h = Harness(fresh)
        held = [orgs._guess_slots.acquire(blocking=False) for _ in range(orgs.GUESS_SLOTS)]
        self.addCleanup(lambda: [orgs._guess_slots.release() for _ in held if _])
        status, body = h.call("POST", "/api/v1/bootstrap", {"token": "wrong", "org_name": "X", "owner_name": "Y"})
        self.assertEqual(status, 503, body)
        self.assertEqual(body["error"]["code"], "busy")
        self.assertEqual(fresh.query("SELECT COUNT(*) FROM orgs")[0][0], 0)

    def test_bootstrap_guesses_are_rate_limited(self):
        other = tempfile.mkdtemp(prefix="factory-orgs-limit-")
        self.addCleanup(shutil.rmtree, other, True)
        fresh = st.Store(os.path.join(other, "factory.db"))
        self.addCleanup(fresh.close)
        orgs.ensure_schema(fresh)
        token = orgs.new_bootstrap_token(fresh)
        h = Harness(fresh)
        clock = [1000.0]
        patch_clock = mock.patch.object(orgs, "_clock", lambda: clock[0])
        patch_clock.start()
        self.addCleanup(patch_clock.stop)
        guess = {"org_name": "X", "owner_name": "Y"}
        for _ in range(orgs.GUESS_LIMIT):
            status, body = h.call("POST", "/api/v1/bootstrap", dict(guess, token="wrong"))
            self.assertEqual(status, 403, body)
        # past the limit: the correct token and a wrong one both get 429, and no org is created
        with mock.patch.object(orgs, "_digest", side_effect=AssertionError("limited attempt ran scrypt")):
            for attempt in (token, "wrong", "x" * 5000):
                status, body = h.call("POST", "/api/v1/bootstrap", dict(guess, token=attempt))
                self.assertEqual(status, 429, body)
                self.assertEqual(body["error"]["code"], "rate_limited")
        self.assertEqual(fresh.query("SELECT COUNT(*) FROM orgs")[0][0], 0)
        # the window runs out: the correct token works once, and the owner exists
        clock[0] += orgs.GUESS_WINDOW_S
        status, body = h.call("POST", "/api/v1/bootstrap", dict(guess, token=token))
        self.assertEqual(status, 201, body)
        self.assertEqual(fresh.query("SELECT COUNT(*) FROM orgs")[0][0], 1)
        # used state is hidden while limited: a call with the used token gets 429, not 409
        for _ in range(orgs.GUESS_LIMIT):
            status, body = h.call("POST", "/api/v1/bootstrap", dict(guess, token="wrong"))
            self.assertEqual(status, 403, body)
        status, body = h.call("POST", "/api/v1/bootstrap", dict(guess, token=token))
        self.assertEqual(status, 429, body)
        self.assertEqual(body["error"]["code"], "rate_limited")
        self.assertEqual(fresh.query("SELECT COUNT(*) FROM orgs")[0][0], 1)


    def test_inflight_reservations_do_not_overrun_the_last_guess(self):
        one, all_ = orgs.GUESS_LIMIT - 1, orgs.GUESS_LIMIT_ALL - 1
        for state, second in ((dict(failures=one, peers={"a": [one, 0]}), "a"), (dict(failures=all_, peers={}), "b")):
            with self.subTest(second=second):
                orgs._guess_state.update(state, since=orgs._clock())
                orgs._check_guess_limit("a", reserve=True)
                with self.assertRaises(orgs.Refused) as refusal:
                    orgs._check_guess_limit(second, reserve=True)
                self.assertEqual(refusal.exception.status, 429)
                orgs._finish_guess("a", False)
                self.assertEqual(orgs._guess_state["inflight"], 0)
                orgs._check_guess_limit(second)

    def test_one_strangers_guesses_do_not_keep_the_first_owner_out(self):  # the second Factory reading
        other = tempfile.mkdtemp(prefix="factory-orgs-peers-")
        self.addCleanup(shutil.rmtree, other, True)
        fresh = st.Store(os.path.join(other, "factory.db"))
        self.addCleanup(fresh.close)
        orgs.ensure_schema(fresh)
        token, h, clock = orgs.new_bootstrap_token(fresh), Harness(fresh), [1000.0]
        guess = {"org_name": "X", "owner_name": "Y", "token": "wrong"}
        with mock.patch.object(orgs, "_clock", lambda: clock[0]), mock.patch.object(orgs, "_digest", lambda secret, salt: secret):
            self.assertEqual([h.call("POST", "/api/v1/bootstrap", guess)[0] for _ in range(orgs.GUESS_LIMIT + 1)],
                             [403] * orgs.GUESS_LIMIT + [429])
            for n in range(orgs.GUESS_LIMIT, orgs.GUESS_LIMIT_ALL):  # many strangers: the cap for all of them together
                h.peer = "198.51.100.%d" % n
                self.assertEqual(h.call("POST", "/api/v1/bootstrap", guess)[0], 403)
            h.peer = "203.0.113.9"
            self.assertEqual(h.call("POST", "/api/v1/bootstrap", guess)[0], 429)
            clock[0] += orgs.GUESS_WINDOW_S
            orgs._check_guess_limit("192.0.2.1")
            self.assertEqual(orgs._guess_state["peers"], {}, "the window's end forgets the addresses")
        h.peer = "192.0.2.1"
        for _ in range(orgs.GUESS_LIMIT):
            h.call("POST", "/api/v1/bootstrap", guess)
        self.assertEqual(h.call("POST", "/api/v1/bootstrap", dict(guess, token=token))[0], 429)
        h.peer = "203.0.113.9"
        self.assertEqual(h.call("POST", "/api/v1/bootstrap", dict(guess, token=token))[0], 201, "the owner's own address")

    def test_a_name_with_hidden_or_direction_characters_is_refused_and_another_orgs_name_is_not_told(self):  # the second reading
        for bad in ("a\x9b2Jb", "a\u202eb", "a\u200bb", "a\u2028b", "a\u2066b", "a\x7fb"):
            for path, key in (("/api/v1/orgs", "name"), ("/api/v1/orgs", "owner_name"), ("/api/v1/orgs/%s/teams" % self.org, "name")):
                with self.subTest(bad=ascii(bad), key=key):
                    status, body = self.h.call("POST", path, {"name": "Good", "owner_name": "Good", key: bad}, self.owner)
                    self.assertEqual((status, body["error"]["code"]), (400, "bad_input"))
        self.assertEqual(self.h.call("POST", "/api/v1/orgs", {"name": "Zo\u00eb \u65e5\u672c \U0001f600", "owner_name": "O"}, self.owner)[0], 201)
        name = self.store.query("SELECT name FROM orgs WHERE id = ?", (self.org,))[0][0]
        status, body = self.h.call("POST", "/api/v1/orgs", {"name": name, "owner_name": "O"}, self.owner)
        self.assertEqual((status, body["error"]["code"]), (409, "name_refused"))
        self.assertNotIn(name, body["error"]["message"])
        self.assertNotIn("exists", body["error"]["message"])

    def test_owner_creates_org_team_member_project_and_repo(self):
        status, body = self.h.call("POST", "/api/v1/orgs", {"name": "Beta", "owner_name": "Bea"}, self.owner)
        self.assertEqual(status, 201, body)
        status, body = self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "core"}, self.owner)
        self.assertEqual(status, 201, body)
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "web"}, self.owner)
        self.assertEqual(status, 201, body)
        project = body["id"]
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects/%s/repos" % (self.org, project),
                                   {"name": "web", "url": URL}, self.owner)
        self.assertEqual(status, 201, body)
        status, body = self.h.call("GET", "/api/v1/orgs/%s/teams" % self.org, actor=self.owner)
        self.assertEqual([t["name"] for t in body["teams"]], ["core"])

    def test_a_viewer_holding_the_write_scope_still_cannot_write(self):
        viewer = self.member("Vic6", "viewer")
        holding = StubActor(viewer.member_id, {"orgs:read", "orgs:write", "projects:write"})
        status, body = self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "x"}, holding)
        self.assertEqual(status, 403, body)
        self.assertEqual(body["error"]["code"], "read_only")
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "x"}, holding)
        self.assertEqual(body["error"]["code"], "read_only")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM teams")[0][0], 0)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM projects")[0][0], 0)

    def test_a_viewer_cannot_create_an_org_even_holding_the_scope(self):
        viewer = self.member("Vic7", "viewer")
        holding = StubActor(viewer.member_id, {"orgs:read", "orgs:write"})
        status, body = self.h.call("POST", "/api/v1/orgs", {"name": "Gamma", "owner_name": "G"}, holding)
        self.assertEqual(status, 403, body)
        self.assertEqual(body["error"]["code"], "read_only")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM orgs")[0][0], 1)

    def test_viewer_cannot_write_but_can_read(self):
        viewer = self.member("Vic", "viewer")
        status, body = self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "nope"}, viewer)
        self.assertEqual(status, 403, body)
        self.assertEqual(body["error"]["code"], "scope_missing")
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "nope"}, viewer)
        self.assertEqual(status, 403, body)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM teams")[0][0], 0)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM projects")[0][0], 0)
        status, body = self.h.call("GET", "/api/v1/orgs/%s/members" % self.org, actor=viewer)
        self.assertEqual(status, 200, body)

    def test_admin_cannot_grant_a_role_above_its_own(self):
        admin = self.member("Ann", "admin")
        status, body = self.h.call("POST", "/api/v1/orgs/%s/members" % self.org,
                                   {"name": "Olive", "role": "owner"}, admin)
        self.assertEqual(status, 403, body)
        self.assertEqual(body["error"]["code"], "role_limit")
        status, body = self.h.call("POST", "/api/v1/orgs/%s/members" % self.org,
                                   {"name": "Vic2", "role": "viewer"}, admin)
        self.assertEqual(status, 201, body)

    def test_invalid_input_is_refused_with_the_error_shape(self):
        status, body = self.h.call("POST", "/api/v1/orgs/%s/members" % self.org,
                                   {"name": "Zed", "role": "superuser"}, self.owner)
        self.assertEqual(status, 400, body)
        self.assertEqual(body["error"]["code"], "bad_role")
        status, body = self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "core"}, self.owner)
        self.assertEqual(status, 201, body)
        status, body = self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "core"}, self.owner)
        self.assertEqual(status, 409, body)
        self.assertEqual(body["error"]["code"], "exists")
        status, body = self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "bad\x1b]52;c;x\x07"}, self.owner)
        self.assertEqual(status, 400, body)
        self.assertEqual(body["error"]["code"], "bad_input")
        status, body = self.h.call("POST", "/api/v1/orgs/nosuch/teams", {"name": "x"}, self.owner)
        self.assertEqual(status, 404, body)
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects/nosuch/repos" % self.org,
                                   {"name": "r", "url": URL}, self.owner)
        self.assertEqual(status, 404, body)

    def test_an_org_outside_the_callers_membership_is_refused_on_every_route(self):
        status, beta = self.h.call("POST", "/api/v1/orgs", {"name": "Beta", "owner_name": "Bea"}, self.owner)
        self.assertEqual(status, 201, beta)
        bea = StubActor(beta["owner"], ROLE_SCOPES["owner"])
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % beta["id"], {"name": "p"}, bea)
        self.assertEqual(status, 201, body)
        # the Acme owner holds the scopes; the org in the path is not theirs
        for method, path, body_in in [
                ("GET", "/api/v1/orgs/%s/members", None),
                ("GET", "/api/v1/orgs/%s/teams", None),
                ("POST", "/api/v1/orgs/%s/teams", {"name": "x"}),
                ("POST", "/api/v1/orgs/%s/members", {"name": "x", "role": "viewer"}),
                ("POST", "/api/v1/orgs/%s/projects", {"name": "x"})]:
            status, body = self.h.call(method, path % beta["id"], body_in, self.owner)
            self.assertEqual(status, 403, (method, path, body))
            self.assertEqual(body["error"]["code"], "not_a_member", (method, path, body))
        status, body = self.h.call("GET", "/api/v1/orgs/%s/members" % beta["id"], actor=bea)
        self.assertEqual(status, 200, body)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM teams WHERE org_id = ?", (beta["id"],))[0][0], 0)

    def test_url_ok_refuses_a_signed_port_that_an_older_urlsplit_casts(self):  # T-11310: "-0" and "+1" cast to ints there
        real = orgs.urllib.parse.urlsplit

        def casting(url):  # the parse of an interpreter whose port cast takes a sign: the netloc keeps the port text
            parsed = real(url.replace(":-", ":").replace(":+", ":"))
            return types.SimpleNamespace(scheme=parsed.scheme, path=parsed.path, hostname=parsed.hostname, port=parsed.port,
                                         netloc=url.partition("//")[2].partition("/")[0])
        with mock.patch.object(orgs.urllib.parse, "urlsplit", casting):
            for url in ["ssh://git@example.invalid:-0/acme/web.git", "ssh://git@example.invalid:+1/acme/web.git"]:
                self.assertFalse(orgs._url_ok(url), url)
            self.assertTrue(orgs._url_ok("ssh://git@example.invalid:2222/acme/web.git"))

    def test_repo_url_must_be_a_web_or_ssh_url(self):
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "web"}, self.owner)
        project = body["id"]
        for url in ["--upload-pack=touch /tmp/x", "ext::sh -c touch% /tmp/x", "file:///etc", "-oProxyCommand=x",
                    "ssh://user@-oProxyCommand=x/acme", "https://u@-h.example.invalid/x.git",
                    "-oProxyCommand=x@example.invalid:acme/web.git", "git@a@-h.example.invalid:acme/web.git",
                    "git@example.invalid:-acme/web.git", "ssh://-oProxyCommand=x@example.invalid/acme",
                    "https://tok123@example.invalid/acme/web.git", "ssh://%2doProxyCommand=x@example.invalid/acme",
                    "git@example.invalid:acme::x.git", "https://example.invalid/acme/web.git%0a-x",
                    "https://example.invalid/-acme/web.git",
                    "ssh://git@example.invalid:-p/acme/web.git",  # T-14015: a port that is not a number is an option
                    "ssh://git@example.invalid:-0/acme/web.git", "ssh://git@example.invalid:+1/acme/web.git",  # T-11310
                    "ssh://-p@example.invalid/acme/web.git", "ssh://git@-h.example.invalid:22/acme/web.git",  # T-13610
                    "https://ci:hunter2@example.invalid/acme/web.git",  # pragma: allowlist secret
                    "ssh://git:hunter2@example.invalid/acme/web.git"]:  # pragma: allowlist secret
            status, body = self.h.call("POST", "/api/v1/orgs/%s/projects/%s/repos" % (self.org, project),
                                       {"name": "r", "url": url}, self.owner)
            self.assertEqual(status, 400, (url, body))
            self.assertEqual(body["error"]["code"], "bad_url")
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects/%s/repos" % (self.org, project),
                                   {"name": "r", "url": "https://example.invalid/acme/web.git\n-x"}, self.owner)
        self.assertEqual(status, 400, body)  # a control character is refused as bad input before the URL check
        self.assertEqual(body["error"]["code"], "bad_input")
        for url in ["ssh://git@example.invalid:2222/acme/web.git", "https://example.invalid:8443/acme/web.git"]:
            self.assertTrue(orgs._url_ok(url), url)  # a numeric port is still a URL
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects/%s/repos" % (self.org, project),
                                   {"name": "r", "url": "git@example.invalid:acme/web.git"}, self.owner)
        self.assertEqual(status, 201, body)

    def test_text_that_cannot_be_encoded_is_refused_not_a_500(self):
        status, body = self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "bad\ud800"}, self.owner)
        self.assertEqual(status, 400, body)
        self.assertEqual(body["error"]["code"], "bad_input")
        fresh = tempfile.mkdtemp(prefix="factory-orgs-utf-")
        self.addCleanup(shutil.rmtree, fresh, True)
        s = st.Store(os.path.join(fresh, "factory.db"))
        self.addCleanup(s.close)
        orgs.ensure_schema(s)
        h = Harness(s)
        orgs.new_bootstrap_token(s)
        status, body = h.call("POST", "/api/v1/bootstrap", {"token": "\ud800", "org_name": "X", "owner_name": "Y"})
        self.assertEqual(status, 403, body)
        self.assertEqual(body["error"]["code"], "bootstrap_refused")

    def test_arming_the_bootstrap_token_is_audited(self):
        fresh = tempfile.mkdtemp(prefix="factory-orgs-arm-")
        self.addCleanup(shutil.rmtree, fresh, True)
        s = st.Store(os.path.join(fresh, "factory.db"))
        self.addCleanup(s.close)
        orgs.ensure_schema(s)
        orgs.new_bootstrap_token(s)
        self.assertEqual(s.query("SELECT action FROM audit")[0][0], "bootstrap.arm")
        self.assertEqual(s.verify_chain(), (True, None))

    def test_role_names_are_the_authz_roles(self):
        # authz (T-10506) is not on trunk yet: the role set is pinned here, and the tie to authz runs once it lands
        self.assertEqual(orgs.ROLE_NAMES, ("viewer", "member", "maintainer", "admin", "owner"))
        try:
            from sampo.factory import authz
        except ImportError:
            return
        self.assertEqual(set(orgs.ROLE_NAMES), set(authz.ROLES))

    def test_every_write_is_audited_chained_and_emitted(self):
        before = self.store.query("SELECT COUNT(*) FROM audit")[0][0]
        self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "core"}, self.owner)
        self.member("Mo", "member")
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "web"}, self.owner)
        self.h.call("POST", "/api/v1/orgs/%s/projects/%s/repos" % (self.org, body["id"]),
                    {"name": "web", "url": URL}, self.owner)
        after = self.store.query("SELECT COUNT(*) FROM audit")[0][0]
        self.assertEqual(after - before, 4)
        self.assertEqual(self.store.verify_chain(), (True, None))
        self.assertEqual([e[0] for e in self.h.events],
                         ["team.created", "member.added", "project.created", "repo.added"])
        self.assertEqual(self.audit_actions()[-4:], ["team.create", "member.add", "project.create", "repo.add"])

    def test_an_org_event_is_emitted_under_its_org(self):
        # a stream shows only its actor's orgs: an event with org_id None reaches no stream at all (T-6407: every
        # write is in the event stream)
        self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "core"}, self.owner)
        self.assertEqual([e[2] for e in self.h.events], [self.org])

    def test_refused_writes_leave_no_row_and_no_event(self):
        viewer = self.member("Vic3", "viewer")
        self.h.events.clear()
        before = self.store.query("SELECT COUNT(*) FROM audit")[0][0]
        self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "x"}, viewer)
        self.h.call("POST", "/api/v1/orgs/%s/members" % self.org, {"name": "y", "role": "owner"}, viewer)
        self.assertEqual(self.h.events, [])
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit")[0][0], before)

    def test_owner_changes_and_removes_members_and_deletes_teams(self):
        vic = self.member("Vic4", "viewer")
        status, body = self.h.call("PATCH", "/api/v1/orgs/%s/members/%s" % (self.org, vic.member_id),
                                   {"role": "member"}, self.owner)
        self.assertEqual(status, 200, body)
        self.assertEqual(self.store.query("SELECT role FROM members WHERE id = ?", (vic.member_id,))[0][0], "member")
        status, body = self.h.call("DELETE", "/api/v1/orgs/%s/members/%s" % (self.org, vic.member_id), actor=self.owner)
        self.assertEqual(status, 200, body)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM members WHERE id = ?", (vic.member_id,))[0][0], 0)
        status, body = self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "core"}, self.owner)
        self.assertEqual(status, 201, body)
        status, body = self.h.call("DELETE", "/api/v1/orgs/%s/teams/%s" % (self.org, body["id"]), actor=self.owner)
        self.assertEqual(status, 200, body)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM teams")[0][0], 0)

    def test_the_last_owner_cannot_be_demoted_or_removed(self):
        status, body = self.h.call("PATCH", "/api/v1/orgs/%s/members/%s" % (self.org, self.owner.member_id),
                                   {"role": "admin"}, self.owner)
        self.assertEqual(status, 409, body)
        self.assertEqual(body["error"]["code"], "last_owner")
        status, body = self.h.call("DELETE", "/api/v1/orgs/%s/members/%s" % (self.org, self.owner.member_id),
                                   actor=self.owner)
        self.assertEqual(status, 409, body)
        self.assertEqual(body["error"]["code"], "last_owner")
        self.assertEqual(self.store.query("SELECT role FROM members WHERE id = ?", (self.owner.member_id,))[0][0], "owner")
        second = self.member("Ow2", "owner")
        status, body = self.h.call("PATCH", "/api/v1/orgs/%s/members/%s" % (self.org, self.owner.member_id),
                                   {"role": "admin"}, self.owner)
        self.assertEqual(status, 200, body)
        status, body = self.h.call("DELETE", "/api/v1/orgs/%s/members/%s" % (self.org, second.member_id), actor=second)
        self.assertEqual(status, 409, body)
        self.assertEqual(body["error"]["code"], "last_owner")

    def test_admin_cannot_change_or_remove_an_owner(self):
        admin = self.member("Ann2", "admin")
        status, body = self.h.call("PATCH", "/api/v1/orgs/%s/members/%s" % (self.org, self.owner.member_id),
                                   {"role": "viewer"}, admin)
        self.assertEqual(status, 403, body)
        self.assertEqual(body["error"]["code"], "role_limit")
        status, body = self.h.call("DELETE", "/api/v1/orgs/%s/members/%s" % (self.org, self.owner.member_id), actor=admin)
        self.assertEqual(status, 403, body)
        self.assertEqual(self.store.query("SELECT role FROM members WHERE id = ?", (self.owner.member_id,))[0][0], "owner")

    def test_team_members_are_added_listed_and_removed_with_their_checks(self):  # T-11173
        status, body = self.h.call("POST", "/api/v1/orgs/%s/teams" % self.org, {"name": "core"}, self.owner)
        self.assertEqual(status, 201, body)
        base = "/api/v1/orgs/%s/teams/%s/members" % (self.org, body["id"])
        ann, vic = self.member("Ann", "member"), self.member("Vic", "viewer")
        self.assertEqual(self.h.call("POST", base, {"member": ann.member_id}, vic)[0], 403)  # a viewer never writes
        status, body = self.h.call("POST", base, {"member": ann.member_id}, self.owner)
        self.assertEqual(status, 201, body)
        self.assertEqual(self.h.call("POST", base, {"member": ann.member_id}, self.owner)[0], 409)
        self.assertEqual(self.h.call("POST", base, {"member": "m-nobody"}, self.owner)[0], 404)
        status, body = self.h.call("GET", base, actor=ann)
        self.assertEqual([m["name"] for m in body["members"]], ["Ann"])
        outsider = StubActor("m-outsider", ROLE_SCOPES["owner"])  # another org's member: no read of this org
        self.assertEqual(self.h.call("GET", base, actor=outsider)[0], 403)
        self.assertEqual(self.h.call("DELETE", base + "/" + ann.member_id, actor=self.owner)[0], 200)
        self.assertEqual(self.h.call("DELETE", base + "/" + ann.member_id, actor=self.owner)[0], 404)
        self.assertEqual(self.audit_actions().count("team.member_add"), 1)
        self.assertEqual(self.audit_actions().count("team.member_remove"), 1)

    def test_a_project_and_its_repo_are_read_renamed_and_deleted_with_their_checks(self):  # T-11173
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "web"}, self.owner)
        project = body["id"]
        self.assertEqual(self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "api"}, self.owner)[0], 201)
        base = "/api/v1/orgs/%s/projects/%s" % (self.org, project)
        status, body = self.h.call("POST", base + "/repos", {"name": "web", "url": URL}, self.owner)
        repo_url = base + "/repos/" + body["id"]
        status, body = self.h.call("GET", base, actor=self.owner)
        self.assertEqual(body, {"id": project, "name": "web"})
        vic = self.member("Vic", "viewer")
        self.assertEqual(self.h.call("PATCH", base, {"name": "site"}, vic)[0], 403)
        self.assertEqual(self.h.call("PATCH", base, {"name": "api"}, self.owner)[0], 409)  # the other project's name
        self.assertEqual(self.h.call("PATCH", base, {"name": "site"}, self.owner)[1]["name"], "site")
        self.assertEqual(self.h.call("GET", repo_url, actor=vic)[0], 200)
        new_url = "https://example.invalid/acme/site.git"
        self.assertEqual(self.h.call("PATCH", repo_url, {"url": new_url}, self.owner)[1]["url"], new_url)
        self.assertEqual(self.h.call("PATCH", repo_url, {}, self.owner)[0], 400)
        self.assertEqual(self.h.call("DELETE", repo_url, actor=vic)[0], 403)
        outsider = StubActor("m-outsider", ROLE_SCOPES["owner"])
        self.assertEqual(self.h.call("GET", base, actor=outsider)[0], 403)
        self.assertEqual(self.h.call("DELETE", base, actor=self.owner)[0], 200)
        self.assertEqual(self.h.call("GET", base, actor=self.owner)[0], 404)
        self.assertEqual(self.h.call("GET", repo_url, actor=self.owner)[0], 404)  # its repos went with it
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM repos")[0][0], 0)
        for action in ("project.update", "repo.update", "project.delete"):
            self.assertIn(action, self.audit_actions())

    def test_projects_and_repos_are_listed_for_a_viewer(self):
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "web"}, self.owner)
        project = body["id"]
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects/%s/repos" % (self.org, project),
                                   {"name": "web", "url": URL}, self.owner)
        self.assertEqual(status, 201, body)
        viewer = self.member("Vic5", "viewer")
        status, body = self.h.call("GET", "/api/v1/orgs/%s/projects" % self.org, actor=viewer)
        self.assertEqual(status, 200, body)
        self.assertEqual([p["name"] for p in body["projects"]], ["web"])
        status, body = self.h.call("GET", "/api/v1/orgs/%s/projects/%s/repos" % (self.org, project), actor=viewer)
        self.assertEqual(status, 200, body)
        self.assertEqual([r["url"] for r in body["repos"]], [URL])


class FactoryProjectRoles(unittest.TestCase):
    """T-10617: roles per project (owner, maintainer, reviewer, developer, viewer) decide who can file, approve, merge,
    deploy and change settings; an org owner or admin owns every project, anyone else holds the role given on the project
    or the default of their org role."""

    member = FactoryOrgs.member  # the same org, owner and member helper as the class above
    audit_actions = FactoryOrgs.audit_actions

    def setUp(self):
        FactoryOrgs.setUp(self)
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "web"}, self.owner)
        self.assertEqual(status, 201, body)
        self.project = body["id"]
        self.h.events.clear()

    def roles_path(self, member=None):
        base = "/api/v1/orgs/%s/projects/%s/roles" % (self.org, self.project)
        return base + ("/" + member if member else "")

    def roles(self, actor=None):
        status, body = self.h.call("GET", self.roles_path(), actor=actor or self.owner)
        self.assertEqual(status, 200, body)
        return {r["name"]: r for r in body["roles"]}, body

    def add_repo(self, actor, name="web"):
        return self.h.call("POST", "/api/v1/orgs/%s/projects/%s/repos" % (self.org, self.project),
                           {"name": name, "url": URL}, actor)

    def test_the_default_project_role_follows_the_org_role(self):
        for name, role in (("Ann", "admin"), ("Mia", "maintainer"), ("Mel", "member"), ("Vic", "viewer")):
            self.member(name, role)
        by_name, _ = self.roles()
        self.assertEqual({n: by_name[n]["role"] for n in by_name},
                         {"Ada": "owner", "Ann": "owner", "Mia": "maintainer", "Mel": "developer", "Vic": "viewer"})
        self.assertFalse(any(r["explicit"] for r in by_name.values()))

    def test_each_role_holds_what_the_one_below_it_does_and_one_thing_more(self):
        _, body = self.roles()
        can = body["permissions"]
        self.assertEqual({r: [a for a, ok in can[r].items() if ok] for r in can}, {
            "viewer": [], "developer": ["file"], "reviewer": ["file", "approve"],
            "maintainer": ["file", "approve", "merge", "deploy"],
            "owner": ["file", "approve", "merge", "deploy", "settings"]})
        self.assertEqual(list(orgs.PROJECT_ROLES), ["viewer", "developer", "reviewer", "maintainer", "owner"])

    def test_a_project_owner_gives_a_role_and_it_shows_with_what_the_member_may_do(self):
        mia = self.member("Mia", "maintainer")
        status, body = self.h.call("PUT", self.roles_path(mia.member_id), {"role": "reviewer"}, self.owner)
        self.assertEqual((status, body["role"]), (200, "reviewer"), body)
        by_name, _ = self.roles()
        self.assertEqual((by_name["Mia"]["role"], by_name["Mia"]["explicit"], by_name["Mia"]["org_role"]),
                         ("reviewer", True, "maintainer"))
        _, mine = self.roles(actor=mia)
        self.assertEqual(mine["you"]["role"], "reviewer")
        self.assertEqual(mine["you"]["can"], {"file": True, "approve": True, "merge": False, "deploy": False,
                                              "settings": False})

    def test_a_project_role_below_the_org_default_holds_back_a_member_on_that_project_only(self):
        mia = self.member("Mia", "maintainer")
        self.h.call("PUT", self.roles_path(mia.member_id), {"role": "viewer"}, self.owner)
        self.assertEqual(self.roles(actor=mia)[1]["you"]["can"]["deploy"], False)
        status, body = self.h.call("POST", "/api/v1/orgs/%s/projects" % self.org, {"name": "other"}, self.owner)
        other = body["id"]
        status, body = self.h.call("GET", "/api/v1/orgs/%s/projects/%s/roles" % (self.org, other), actor=mia)
        self.assertEqual(body["you"]["role"], "maintainer", "another project keeps the org default")

    def test_settings_are_a_project_owners_only_and_repos_are_settings(self):
        mia = self.member("Mia", "maintainer")  # holds projects:write, but a maintainer of the project, not an owner
        status, body = self.add_repo(mia)
        self.assertEqual((status, body["error"]["code"]), (403, "project_role"), body)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM repos")[0][0], 0)
        self.h.call("PUT", self.roles_path(mia.member_id), {"role": "owner"}, self.owner)
        self.assertEqual(self.add_repo(mia)[0], 201)

    def test_only_a_project_owner_may_set_or_remove_roles(self):
        mia = self.member("Mia", "maintainer")
        vic = self.member("Vic", "viewer")
        for actor in (mia, vic):
            status, body = self.h.call("PUT", self.roles_path(vic.member_id), {"role": "owner"}, actor)
            self.assertIn(status, (403,), body)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM project_roles")[0][0], 0)
        admin = self.member("Ann", "admin")
        self.assertEqual(self.h.call("PUT", self.roles_path(mia.member_id), {"role": "reviewer"}, admin)[0], 200)
        status, body = self.h.call("DELETE", self.roles_path(mia.member_id), actor=mia)
        self.assertEqual((status, body["error"]["code"]), (403, "project_role"), body)

    def test_an_org_owner_or_admin_has_nothing_to_set(self):
        ann = self.member("Ann", "admin")
        status, body = self.h.call("PUT", self.roles_path(ann.member_id), {"role": "viewer"}, self.owner)
        self.assertEqual((status, body["error"]["code"]), (409, "org_owner"), body)

    def test_refused_role_changes_say_why_and_write_nothing(self):
        mia = self.member("Mia", "maintainer")
        self.h.events.clear()
        before = self.store.query("SELECT COUNT(*) FROM audit")[0][0]
        cases = [(self.roles_path(mia.member_id), {"role": "king"}, 400, "bad_role"),
                 (self.roles_path(mia.member_id), {}, 400, "bad_role"),
                 (self.roles_path("nosuchmember"), {"role": "viewer"}, 404, "not_found"),
                 ("/api/v1/orgs/%s/projects/nosuch/roles/%s" % (self.org, mia.member_id), {"role": "viewer"}, 404,
                  "not_found")]
        for path, body, status, code in cases:
            with self.subTest(path=path, body=body):
                got, out = self.h.call("PUT", path, body, self.owner)
                self.assertEqual((got, out["error"]["code"]), (status, code), out)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit")[0][0], before)
        self.assertEqual(self.h.events, [])

    def test_removing_a_role_gives_the_org_default_back_and_a_second_removal_is_a_404(self):
        mia = self.member("Mia", "maintainer")
        self.h.call("PUT", self.roles_path(mia.member_id), {"role": "viewer"}, self.owner)
        status, body = self.h.call("DELETE", self.roles_path(mia.member_id), actor=self.owner)
        self.assertEqual((status, body["removed"]), (200, True), body)
        self.assertEqual(self.roles()[0]["Mia"]["role"], "maintainer")
        self.assertEqual(self.h.call("DELETE", self.roles_path(mia.member_id), actor=self.owner)[0], 404)

    def test_every_role_change_is_audited_chained_and_emitted(self):
        mia = self.member("Mia", "maintainer")
        self.h.events.clear()
        self.h.call("PUT", self.roles_path(mia.member_id), {"role": "reviewer"}, self.owner)
        self.h.call("DELETE", self.roles_path(mia.member_id), actor=self.owner)
        self.assertEqual(self.audit_actions()[-2:], ["project.role_set", "project.role_removed"])
        self.assertEqual([e[0] for e in self.h.events], ["project.role_set", "project.role_removed"])
        self.assertEqual({e[2] for e in self.h.events}, {self.org})
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_a_removed_member_loses_their_project_roles(self):
        mia = self.member("Mia", "maintainer")
        self.h.call("PUT", self.roles_path(mia.member_id), {"role": "reviewer"}, self.owner)
        self.h.call("DELETE", "/api/v1/orgs/%s/members/%s" % (self.org, mia.member_id), actor=self.owner)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM project_roles")[0][0], 0)

    def test_another_module_asks_check_project_action_for_a_project_by_name_or_id(self):
        mia = self.member("Mia", "maintainer")
        mel = self.member("Mel", "member")
        for ref in ("web", self.project):
            self.assertIsNone(orgs.check_project_action(self.store, mia, self.org, ref, "deploy"), ref)
            status, body = orgs.check_project_action(self.store, mel, self.org, ref, "deploy")
            self.assertEqual((status, body["error"]["code"]), (403, "project_role"), ref)
        self.assertIsNone(orgs.check_project_action(self.store, mel, self.org, "not-registered", "deploy"),
                          "a name that is no project has no roles: its scope alone decides")

    def test_org_roles_that_the_project_table_defaults_cover_are_all_the_org_roles(self):
        self.assertEqual(set(orgs.ORG_DEFAULT_PROJECT_ROLE), set(orgs.ROLE_NAMES))
        self.assertTrue(set(orgs.ORG_DEFAULT_PROJECT_ROLE.values()) <= set(orgs.PROJECT_ROLES))


class BootstrapBurn(unittest.TestCase):
    """T-14014 (T-11299): the claim that burns the bootstrap token commits with the org it creates, so a refused bootstrap
    (here, an org name already taken) leaves the token usable for the next attempt."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-burn-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        orgs.ensure_schema(self.store)
        self.token = orgs.new_bootstrap_token(self.store)
        self.ctx = types.SimpleNamespace(store=self.store, actor=None, audit=lambda *a, **k: None,
                                         emit=lambda *a, **k: None)
        self.handler = {(m, p): fn for m, p, _s, fn in orgs.routes()}[("POST", "/api/v1/bootstrap")]

    def boot(self, org_name):
        return self.handler(self.ctx, {}, {"token": self.token, "org_name": org_name, "owner_name": "owner"})

    def test_a_refused_bootstrap_does_not_burn_the_token(self):
        with self.store.tx() as db:
            db.execute("INSERT INTO orgs (id, name, created_at) VALUES ('o-taken', 'acme', '2026-01-01T00:00:00Z')")
        status, body = self.boot("acme")
        self.assertEqual((status, body["error"]["code"]), (409, "exists"))
        status, body = self.boot("beta")
        self.assertEqual(status, 201, body)
        self.assertEqual(self.store.query("SELECT used_at IS NOT NULL FROM bootstrap WHERE id = 1"), [(1,)])


class BootstrapRotate(unittest.TestCase):
    """T-13552 (T-11175): a lost, unused bootstrap token is replaced. The old secret is refused at once, the new one creates
    the first owner, and a spent token cannot be rotated."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-rotate-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        orgs.ensure_schema(self.store)
        self.token = orgs.new_bootstrap_token(self.store)
        self.ctx = types.SimpleNamespace(store=self.store, actor=None, audit=lambda *a, **k: None,
                                         emit=lambda *a, **k: None)
        self.handler = {(m, p): fn for m, p, _s, fn in orgs.routes()}[("POST", "/api/v1/bootstrap")]

    def boot(self, org_name):
        return self.handler(self.ctx, {}, {"token": self.token, "org_name": org_name, "owner_name": "owner"})

    def test_rotate_replaces_an_unused_token_and_refuses_the_old_one(self):
        new = orgs.rotate_bootstrap_token(self.store)
        self.assertEqual(self.boot("acme")[0], 403, "the old token is refused at once")
        self.token = new
        self.assertEqual(self.boot("acme")[0], 201)

    def test_a_spent_token_cannot_be_rotated(self):
        self.assertEqual(self.boot("acme")[0], 201)
        with self.assertRaises(st.StoreError):
            orgs.rotate_bootstrap_token(self.store)


class BootstrapRevoke(unittest.TestCase):
    """T-11175: an armed, unused bootstrap token can be revoked. The secret is refused at once, the store can never be
    armed again, a spent token cannot be revoked, and nothing is revoked when nothing is armed."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-revoke-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        orgs.ensure_schema(self.store)
        self.token = orgs.new_bootstrap_token(self.store)
        self.ctx = types.SimpleNamespace(store=self.store, actor=None, audit=lambda *a, **k: None,
                                         emit=lambda *a, **k: None)
        self.handler = {(m, p): fn for m, p, _s, fn in orgs.routes()}[("POST", "/api/v1/bootstrap")]

    def boot(self, org_name):
        return self.handler(self.ctx, {}, {"token": self.token, "org_name": org_name, "owner_name": "owner"})

    def test_a_revoked_token_is_refused_and_the_store_cannot_be_armed_again(self):
        orgs.revoke_bootstrap_token(self.store)
        status, body = self.boot("acme")
        self.assertEqual((status, body["error"]["code"]), (403, "bootstrap_refused"))
        with self.assertRaises(st.StoreError):
            orgs.new_bootstrap_token(self.store)
        with self.assertRaises(st.StoreError):
            orgs.rotate_bootstrap_token(self.store)
        with self.assertRaises(st.StoreError):
            orgs.revoke_bootstrap_token(self.store)
        self.assertEqual(self.store.query("SELECT used_at FROM bootstrap WHERE id = 1"), [(None,)])

    def test_a_spent_token_cannot_be_revoked(self):
        self.assertEqual(self.boot("acme")[0], 201)
        with self.assertRaises(st.StoreError):
            orgs.revoke_bootstrap_token(self.store)

    def test_nothing_is_revoked_when_nothing_is_armed(self):
        fresh_dir = tempfile.mkdtemp(prefix="factory-revoke-fresh-")
        self.addCleanup(shutil.rmtree, fresh_dir, True)
        fresh = st.Store(os.path.join(fresh_dir, "factory.db"))
        self.addCleanup(fresh.close)
        orgs.ensure_schema(fresh)
        with self.assertRaises(st.StoreError):
            orgs.revoke_bootstrap_token(fresh)
        self.assertEqual(fresh.query("SELECT COUNT(*) FROM bootstrap"), [(0,)])


class BootstrapCommand(unittest.TestCase):
    """T-11175: `sampo factory bootstrap` is the operator's arming surface: arm prints once and refuses a second arm,
    rotate replaces the unused token, revoke ends it and the store stays unarmed."""

    def test_arm_rotate_and_revoke_through_the_command(self):
        import contextlib
        import io
        from sampo.factory import serve
        tmp = tempfile.mkdtemp(prefix="factory-bootstrap-cmd-")
        self.addCleanup(shutil.rmtree, tmp, True)
        store = st.Store(os.path.join(tmp, serve.DB_NAME))
        orgs.ensure_schema(store)
        store.close()

        def run(cmd):
            args = types.SimpleNamespace(bootstrap_cmd=cmd, data=tmp)
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = serve.cmd_bootstrap(args)
            return rc, out.getvalue().splitlines(), err.getvalue()

        rc, lines, _ = run("arm")
        self.assertEqual((rc, len(lines)), (0, 2))  # the header, then the secret once
        rc, _, err = run("arm")
        self.assertEqual(rc, 2)
        self.assertIn("already armed", err)
        rc, lines, _ = run("rotate")
        self.assertEqual((rc, len(lines)), (0, 2))  # the header, then the secret once
        rc, lines, _ = run("revoke")
        self.assertEqual((rc, lines[0].split(":")[0]), (0, "sampo factory"))
        store = st.Store(os.path.join(tmp, serve.DB_NAME))
        self.addCleanup(store.close)
        self.assertEqual(store.query("SELECT digest FROM bootstrap WHERE id = 1"), [(orgs.REVOKED,)])
        rc, _, err = run("rotate")
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
