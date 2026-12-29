"""The Factory hub serves its web page and the API the page calls (T-11199), on T-10506's authz tokens: GET / with a
nonced strict CSP, the flat static files, the cookie session a bearer token starts (HttpOnly, SameSite=Strict, a write
needs X-Requested-With), the token routes (issue, revoke), member removal revoking the member's tokens and sessions, a
session dying with the token that started it, the org tree, machines, providers and deployments, and `sampo factory
token new` (the first owner's token, once). One end-to-end run: `sampo factory serve` on a free port, the token from
`token new`, the page and the signed-in routes, and the same token after a restart on the same folder.

The in-process tests drive api.make_server over a real socket on port 0; the end-to-end test runs plugin/bin/sampo."""
import contextlib
import functools
import http.client
import io
import json
import os
import re
import select
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
import urllib.parse
from unittest import mock

from helpers import ForemanTestCase  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import api, authn, authz, serve, usage
from sampo.factory.machines import Denied, Machines
from sampo.factory import store as st
from sampo.factory import web

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SAMPO = os.path.join(REPO, "plugin", "bin", "sampo")
LISTENING = re.compile(r"listening on http://127\.0\.0\.1:(\d+)")
TOKEN = re.compile(r"([a-z2-7]{12}\.[A-Za-z0-9_-]{20,})")
WAIT = 30


def seed_org(store, name, member, role="owner"):
    """An org with one member (raw rows: the org API is not the subject of the seed)."""
    oid, mid, now = st.new_id(), st.new_id(), st._now()
    with store.tx() as db:
        db.execute("INSERT INTO orgs (id, name, created_at) VALUES (?, ?, ?)", (oid, name, now))
        db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES (?, ?, ?, ?, ?)",
                   (mid, oid, member, role, now))
    return oid, mid


def seed_token(store, member_id, org_id):
    """An owner token for a second org: bootstrap_owner refuses once any token exists, so a second org's first token
    is written here through authz's row writer (test seed only)."""
    return authz._write_token(store, authz._secret_record(), "system", member_id, sorted(authz.ROLES["owner"]), org_id,
                              3600, "test.seed", None)


def secret_of(cookie_header):
    return cookie_header.split(";")[0].split("=", 1)[1]


class HubCase(ForemanTestCase):
    """A hub over a temp store on port 0: two orgs (Acme and Beta), an owner token for each."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-web-")
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        web.ensure_schema(self.store)
        self.acme, self.acme_member = seed_org(self.store, "Acme", "Sam")
        self.beta, self.beta_member = seed_org(self.store, "Beta", "Bo")
        # outlives_issuer: a member token (30 days from now) must not outlive the owner's, so the owner's lasts longer
        self.acme_token = authn.new_token(self.store, "Acme", "Sam", ttl=2 * authn.DEFAULT_TTL)
        self.beta_token = seed_token(self.store, self.beta_member, self.beta)
        self.srv = api.make_server(self.store, authn.authenticate, modules=serve.MODULES, host="127.0.0.1", port=0,
                                   root=self.tmp)
        self.port = self.srv.server_address[1]
        self.thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.thread.join(WAIT)
        self.store.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def call(self, method, path, token=None, cookie=None, headers=None, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=WAIT)
        h = dict(headers or {})
        if token:
            h["Authorization"] = "Bearer " + token
        if cookie:
            h["Cookie"] = "sampo_factory=" + cookie
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        conn.request(method, path, body=data, headers=h)
        r = conn.getresponse()
        raw = r.read()
        hdrs = [(k.lower(), v) for k, v in r.getheaders()]
        conn.close()
        return r.status, hdrs, raw

    def header(self, hdrs, name):
        return [v for k, v in hdrs if k == name.lower()]

    def json_of(self, raw):
        return json.loads(raw.decode("utf-8"))

    def start_session(self, token):
        status, hdrs, raw = self.call("POST", "/api/v1/session", token=token, body={},
                                      headers={"X-Requested-With": "sampo-factory"})
        self.assertEqual(status, 200, raw)
        return secret_of(self.header(hdrs, "Set-Cookie")[0])

    def issue(self, token, member_id, scopes=None, ttl=86400):
        # A day, not the 30-day default: the owner's token was minted in setUp with that default, so an equal TTL
        # would outlive it whenever a whole second ticks between setUp and this call (outlives_issuer).
        body = {"member": member_id, "ttl": ttl}
        if scopes is not None:
            body["scopes"] = scopes
        status, _, raw = self.call("POST", "/api/v1/orgs/%s/tokens" % self.acme, token=token, body=body)
        self.assertEqual(status, 201, raw)
        return self.json_of(raw)["token"]

    def add_member(self, name, role):
        mid = st.new_id()
        with self.store.tx() as db:
            db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES (?, ?, ?, ?, ?)",
                       (mid, self.acme, name, role, st._now()))
        return mid


class PageAndStatic(HubCase):
    def test_the_page_is_served_with_a_nonced_strict_csp(self):
        status, hdrs, raw = self.call("GET", "/")
        self.assertEqual(status, 200)
        csp = self.header(hdrs, "Content-Security-Policy")
        self.assertEqual(len(csp), 1, csp)
        nonce = re.search(r"'nonce-([A-Za-z0-9_-]+)'", csp[0])
        self.assertIsNotNone(nonce, csp[0])
        self.assertIn("script-src 'self' 'nonce-", csp[0])
        self.assertNotIn("unsafe-inline", csp[0])
        self.assertNotIn("unsafe-eval", csp[0])
        page = raw.decode("utf-8")
        self.assertNotIn("__NONCE__", page)
        self.assertIn('nonce="%s"' % nonce.group(1), page)
        self.assertIn('<script src="/static/factory.js"', page)
        self.assertEqual(self.header(hdrs, "X-Content-Type-Options"), ["nosniff"])
        self.assertEqual(self.header(hdrs, "X-Frame-Options"), ["DENY"])
        self.assertEqual(self.header(hdrs, "X-Sampo-Api"), ["1"])

    def test_static_files_are_flat_names_under_the_page_folder(self):
        status, hdrs, raw = self.call("GET", "/static/factory.js")
        self.assertEqual(status, 200)
        self.assertIn("javascript", self.header(hdrs, "Content-Type")[0])
        self.assertIn(b"SampoFactory", raw)
        for bad in ("/static/../../lib/sampo/factory/serve.py", "/static/nope.js", "/static/factory.exe"):
            self.assertEqual(self.call("GET", bad)[0], 404, bad)

    def test_the_design_gallery_and_its_notes_are_served_flat_and_the_looks_script_loads(self):  # audit I4, T-12280
        status, hdrs, raw = self.call("GET", "/design/gallery.html")
        self.assertEqual(status, 200)
        self.assertIn("text/html", self.header(hdrs, "Content-Type")[0])
        self.assertIn(b"tokens.css", raw)
        for name, kind in (("DESIGN.md", "markdown"), ("tokens.css", "css"), ("gallery.js", "javascript"), ("gallery-data.json", "json"),
                           ("mark.svg", "svg")):
            status, hdrs, raw = self.call("GET", "/design/" + name)
            self.assertEqual(status, 200, name)
            self.assertIn(kind, self.header(hdrs, "Content-Type")[0], name)
            self.assertTrue(raw, name)
        for bad in ("/design/../factory.js", "/design/shots", "/design/nope.html", "/design/gallery.exe"):
            self.assertEqual(self.call("GET", bad)[0], 404, bad)
        status, _, raw = self.call("GET", "/static/looks.js")
        self.assertEqual(status, 200)
        self.assertIn(b"LOOKS", raw)
        self.assertIn('<script src="/static/looks.js"', self.call("GET", "/")[2].decode("utf-8"))

    def test_every_answer_carries_the_security_headers(self):
        for path in ("/api/v1/health", "/api/v1/session"):
            status, hdrs, _ = self.call("GET", path)
            self.assertEqual(status, 200, path)
            self.assertIn("default-src 'self'", self.header(hdrs, "Content-Security-Policy")[0], path)
            self.assertEqual(self.header(hdrs, "X-Content-Type-Options"), ["nosniff"], path)
            self.assertEqual(self.header(hdrs, "Referrer-Policy"), ["no-referrer"], path)


class SignIn(HubCase):
    def test_a_bearer_token_starts_a_session_the_cookie_carries(self):
        status, hdrs, raw = self.call("POST", "/api/v1/session", token=self.acme_token,
                                      headers={"X-Requested-With": "sampo-factory"}, body={})
        self.assertEqual(status, 200, raw)
        self.assertEqual(self.json_of(raw), {"active": True})
        cookie = self.header(hdrs, "Set-Cookie")[0]
        self.assertRegex(cookie, r"^sampo_factory=[^;]+; Path=/; HttpOnly; SameSite=Strict")
        secret = secret_of(cookie)
        self.assertNotEqual(secret, self.acme_token)
        status, _, raw = self.call("GET", "/api/v1/me", cookie=secret)
        self.assertEqual(status, 200, raw)
        me = self.json_of(raw)
        self.assertEqual(me["member"]["name"], "Sam")
        self.assertEqual(me["orgs"][0]["id"], self.acme)
        self.assertEqual(me["orgs"][0]["role"], "owner")
        self.assertIn("orgs:read", me["scopes"])
        self.assertEqual(self.json_of(self.call("GET", "/api/v1/session", cookie=secret)[2]), {"active": True})

    def test_the_page_sees_inactive_without_a_token_and_no_401(self):
        status, _, raw = self.call("GET", "/api/v1/session")
        self.assertEqual((status, self.json_of(raw)), (200, {"active": False}))
        status, _, raw = self.call("GET", "/api/v1/session", cookie="not-a-session")
        self.assertEqual((status, self.json_of(raw)), (200, {"active": False}))

    def test_a_wrong_or_missing_token_is_refused_with_401(self):
        self.assertEqual(self.call("GET", "/api/v1/me")[0], 401)
        self.assertEqual(self.call("GET", "/api/v1/me", token="abcdefghijkl.nope")[0], 401)
        self.assertEqual(self.call("POST", "/api/v1/session", token="abcdefghijkl.nope", body={})[0], 401)
        wrong = self.acme_token.split(".")[0] + ".wrong-secret-value-that-is-not-it"
        self.assertEqual(self.call("GET", "/api/v1/me", token=wrong)[0], 401)

    def test_a_cookie_alone_cannot_start_a_session(self):
        secret = self.start_session(self.acme_token)
        self.assertEqual(self.call("POST", "/api/v1/session", cookie=secret, body={},
                                   headers={"X-Requested-With": "sampo-factory"})[0], 401)

    def test_a_session_cannot_start_another_session(self):
        secret = self.start_session(self.acme_token)
        status, _, raw = self.call("POST", "/api/v1/session", token=secret, body={},
                                   headers={"X-Requested-With": "sampo-factory"})
        self.assertEqual(status, 403, raw)
        self.assertEqual(self.json_of(raw)["error"]["code"], "not_an_api_token")
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=secret)[0], 200, "the refused POST changes nothing")

    def test_a_cookie_write_needs_the_csrf_header_and_sign_out_ends_it(self):
        secret = self.start_session(self.acme_token)
        status, _, raw = self.call("DELETE", "/api/v1/session", cookie=secret)
        self.assertEqual(status, 403, raw)
        self.assertEqual(self.json_of(raw)["error"]["code"], "csrf")
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=secret)[0], 200, "a refused write ends nothing")
        status, hdrs, raw = self.call("DELETE", "/api/v1/session", cookie=secret,
                                      headers={"X-Requested-With": "sampo-factory"})
        self.assertEqual((status, self.json_of(raw)), (200, {"active": False}))
        self.assertIn("Max-Age=0", self.header(hdrs, "Set-Cookie")[0])
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=secret)[0], 401, "a signed-out session is dead")
        self.assertEqual(self.call("GET", "/api/v1/me", token=self.acme_token)[0], 200,
                         "signing out ends the session only: the api token still works")

    def test_ending_no_session_leaves_no_row(self):  # a viewer could write to the changes chain without a limit
        rows = lambda: self.store.query("SELECT COUNT(*) FROM audit")[0][0]
        before = rows()
        for _ in range(3):
            self.assertEqual(self.call("DELETE", "/api/v1/session", token=self.acme_token)[0], 200)
        self.assertEqual(rows(), before)
        status, hdrs, _ = self.call("POST", "/api/v1/session", token=self.acme_token)
        self.assertEqual(status, 200)
        secret, before = secret_of(self.header(hdrs, "Set-Cookie")[0]), rows()
        self.assertEqual(self.call("DELETE", "/api/v1/session", cookie=secret, headers={api.CSRF_HEADER: "sampo-factory"})[0], 200)
        self.assertEqual([r[0] for r in self.store.query("SELECT action FROM audit WHERE seq > ? ORDER BY seq", (before,))],
                         ["authn.session.end", "http.delete"])

    def test_a_revoked_token_stops_working(self):
        token = self.issue(self.acme_token, self.acme_member)
        self.assertEqual(self.call("GET", "/api/v1/me", token=token)[0], 200)
        token_id = token.split(".")[0]
        status, _, raw = self.call("DELETE", "/api/v1/orgs/%s/tokens/%s" % (self.acme, token_id), token=self.acme_token)
        self.assertEqual((status, self.json_of(raw)), (200, {"revoked": True}), raw)
        self.assertEqual(self.call("GET", "/api/v1/me", token=token)[0], 401)

    def test_tokens_are_stored_as_digests_only(self):
        rows = self.store.query("SELECT id, salt, hash FROM tokens")
        self.assertTrue(rows)
        stored = " ".join(str(v) for row in rows for v in row)
        self.assertNotIn(self.acme_token.split(".", 1)[1], stored)
        self.assertIn(self.acme_token.split(".")[0], stored)

    def test_an_expired_session_is_refused(self):
        secret = self.start_session(self.acme_token)
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=secret)[0], 200)
        with self.store.tx() as db:
            db.execute("UPDATE tokens SET expires_at = 1 WHERE id = ?", (secret.split(".")[0],))
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=secret)[0], 401)

    def test_a_session_dies_with_the_token_that_started_it(self):
        token = self.issue(self.acme_token, self.acme_member)
        secret = self.start_session(token)
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=secret)[0], 200)
        token_id = token.split(".")[0]
        status, _, raw = self.call("DELETE", "/api/v1/orgs/%s/tokens/%s" % (self.acme, token_id), token=self.acme_token)
        self.assertEqual(status, 200, raw)
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=secret)[0], 401, "revoking the parent ends the session")

    def test_a_session_is_refused_when_its_parent_is_revoked_without_a_cascade(self):
        token = self.issue(self.acme_token, self.acme_member)
        secret = self.start_session(token)
        with self.store.tx() as db:  # a revoke that did not cascade: the session still says live, its parent does not
            db.execute("UPDATE tokens SET revoked = 1 WHERE id = ?", (token.split(".")[0],))
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=secret)[0], 401)


class SecureCookie(HubCase):
    def test_the_session_cookie_is_secure_when_a_proxys_tls_stands_before_the_hub(self):  # guard3-edges
        for headers, secure in (({}, False), ({"X-Forwarded-Proto": "https"}, True), ({"X-Forwarded-For": "192.0.2.9"}, True),
                                ({"X-Forwarded-Proto": "http", "X-Forwarded-For": "192.0.2.9"}, False)):
            for method in ("POST", "DELETE"):
                with self.subTest(headers=headers, method=method):
                    status, hdrs, raw = self.call(method, "/api/v1/session", token=self.acme_token, body={},
                                                  headers=dict(headers, **{"X-Requested-With": "sampo-factory"}))
                    self.assertEqual(status, 200, raw)
                    self.assertEqual("; Secure" in self.header(hdrs, "Set-Cookie")[0], secure)


class OpenCode(HubCase):
    """T-14776: `sampo factory open` makes a one-time code; GET /open/{code} signs the browser in once, from loopback only."""

    def owner_id(self):
        return self.acme_token.split(".", 1)[0]

    def test_a_code_signs_in_once_then_is_used_up(self):
        code = authn.issue_open_code(self.store, self.owner_id())
        status, hdrs, raw = self.call("GET", "/open/" + code)
        self.assertEqual(status, 302, raw)
        self.assertEqual(self.header(hdrs, "Location"), ["/"])
        secret = secret_of(self.header(hdrs, "Set-Cookie")[0])
        status, _, raw = self.call("GET", "/api/v1/me", cookie=secret)
        self.assertEqual(status, 200, raw)
        self.assertEqual(self.json_of(raw)["member"]["name"], "Sam")
        status, hdrs, raw = self.call("GET", "/open/" + code)
        self.assertEqual(status, 401, raw)
        self.assertIn(b"used", raw)
        self.assertEqual(self.header(hdrs, "Set-Cookie"), [])

    def handed(self, code, browser, seconds=5):
        """cmd_open's browser step with `browser` in the browser's place; (its answer, the file's name)."""
        seen = []

        def start(arg):
            seen.append(arg)
            return browser(urllib.parse.unquote(arg[len("file://"):]))
        with mock.patch("webbrowser.open", side_effect=start):
            got = serve._open_browser(self.store, code, "http://127.0.0.1:%d/open/%s" % (self.port, code), seconds)
        self.assertNotIn(code, seen[0], "the code is on the browser's command line")
        self.assertTrue(seen[0].startswith("file:///"), seen[0])
        return got, urllib.parse.unquote(seen[0][len("file://"):])

    def test_the_browser_is_handed_a_private_file_that_signs_it_in_and_is_gone_afterwards(self):
        code = authn.issue_open_code(self.store, self.owner_id())
        secrets_ = []

        def browser(path):
            self.assertEqual(os.stat(path).st_mode & 0o777, 0o600)
            self.assertEqual(os.stat(os.path.dirname(path)).st_mode & 0o777, 0o700)
            self.assertEqual(os.listdir(os.path.dirname(path)), ["open.html"])
            with open(path, encoding="utf-8") as f:
                page = f.read()
            self.assertIn('<meta name="referrer" content="no-referrer">', page)
            self.assertNotRegex(page, r"<(script|img|link|iframe|body)")
            link = re.search(r'content="0;url=http://127\.0\.0\.1:%d(/open/[\w-]+)"' % self.port, page)[1]
            # what a browser sends when it goes on from a file:// page
            status, hdrs, raw = self.call("GET", link, headers={"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate"})
            self.assertEqual(status, 302, raw)
            secrets_.append(secret_of(self.header(hdrs, "Set-Cookie")[0]))
            return True
        began = time.monotonic()
        got, path = self.handed(code, browser, seconds=60)
        self.assertTrue(got)
        self.assertLess(time.monotonic() - began, 30, "it ends when the link is used, not at its time")
        self.assertFalse(os.path.exists(os.path.dirname(path)))
        write = lambda **h: self.call("POST", "/api/v1/orgs/%s/tokens" % self.acme, cookie=secrets_[0], headers=h,
                                      body={"member": self.acme_member, "ttl": 60})
        self.assertEqual(write()[0], 403, "a write by the cookie still needs the page's own header")
        self.assertEqual(self.json_of(write()[2])["error"]["code"], "csrf")
        self.assertEqual(self.call("GET", "/", headers={"Host": "evil.example"})[0], 421)
        for folder, _, files in os.walk(self.tmp):  # the hub's own files: the store and its journal hold a hash
            for name in files:
                with open(os.path.join(folder, name), "rb") as f:
                    self.assertNotIn(code.encode(), f.read(), name)

    def test_an_unused_link_file_goes_at_its_time_on_a_signal_and_when_no_browser_takes_it(self):
        code = authn.issue_open_code(self.store, self.owner_id())
        for seconds, browser, want in ((0.3, lambda path: True, True), (60, lambda path: False, False)):
            got, path = self.handed(code, browser, seconds)
            self.assertEqual(got, want)
            self.assertFalse(os.path.exists(os.path.dirname(path)))
        held = []

        def ended(path):
            held.append(path)
            os.kill(os.getpid(), signal.SIGTERM)
            return True
        was = signal.getsignal(signal.SIGTERM)
        with self.assertRaises(SystemExit):
            self.handed(code, ended, 60)
        self.assertFalse(os.path.exists(os.path.dirname(held[0])))
        self.assertEqual(signal.getsignal(signal.SIGTERM), was)

    def test_the_bearer_token_still_works_beside_an_open_code(self):
        code = authn.issue_open_code(self.store, self.owner_id())
        self.call("GET", "/open/" + code)
        status, _, raw = self.call("GET", "/api/v1/me", token=self.acme_token)
        self.assertEqual(status, 200, raw)

    def test_an_expired_code_is_refused(self):
        code = authn.issue_open_code(self.store, self.owner_id())
        with self.store.tx() as db:
            db.execute("UPDATE open_codes SET expires_at = 0")
        status, hdrs, raw = self.call("GET", "/open/" + code)
        self.assertEqual(status, 401, raw)
        self.assertIn(b"expired", raw)
        self.assertEqual(self.header(hdrs, "Set-Cookie"), [])

    def test_a_non_loopback_peer_is_refused_and_does_not_spend_the_code(self):
        code = authn.issue_open_code(self.store, self.owner_id())
        status, _ = web._open(api.Ctx(self.store, None, peer="203.0.113.7"), {"code": code}, None)
        self.assertEqual(status, 403)
        status, _, raw = self.call("GET", "/open/" + code)
        self.assertEqual(status, 302, raw)

    def test_the_code_is_stored_as_a_hash_and_only_a_live_api_token_gets_one(self):
        code = authn.issue_open_code(self.store, self.owner_id())
        stored = self.store.query("SELECT code_hash FROM open_codes")
        self.assertEqual(stored, [(authn._code_hash(code),)])
        self.assertNotIn(code, str(stored))
        with self.assertRaises(ValueError):
            authn.issue_open_code(self.store, "no-such-token")
        session_id = self.start_session(self.acme_token).split(".", 1)[0]  # a session is never the parent of a code
        with self.assertRaises(ValueError):
            authn.issue_open_code(self.store, session_id)

    def test_revoking_the_owner_token_refuses_the_code_and_ends_the_session(self):
        code = authn.issue_open_code(self.store, self.owner_id())
        status, hdrs, raw = self.call("GET", "/open/" + code)
        secret = secret_of(self.header(hdrs, "Set-Cookie")[0])
        with self.store.tx() as db:  # a revoke that did not cascade: the session's parent is revoked, nothing else
            db.execute("UPDATE tokens SET revoked = 1 WHERE id = ?", (self.owner_id(),))
        status, _, raw = self.call("GET", "/api/v1/me", cookie=secret)
        self.assertEqual(status, 401, raw)
        with self.assertRaises(ValueError):  # a new code is refused for a revoked token
            authn.issue_open_code(self.store, self.owner_id())


class Members(HubCase):
    def test_a_member_token_reads_but_cannot_issue_tokens(self):
        ed = self.add_member("Ed", "member")
        ed_token = self.issue(self.acme_token, ed)
        self.assertEqual(self.call("GET", "/api/v1/orgs/%s/machines" % self.acme, token=ed_token)[0], 200)
        status, _, raw = self.call("POST", "/api/v1/orgs/%s/tokens" % self.acme, token=ed_token,
                                   body={"member": ed})
        self.assertEqual(status, 403, raw)

    def test_deleting_a_member_revokes_their_tokens_and_sessions(self):
        ed = self.add_member("Ed", "member")
        ed_token = self.issue(self.acme_token, ed)
        ed_session = self.start_session(ed_token)
        self.assertEqual(self.call("GET", "/api/v1/me", token=ed_token)[0], 200)
        status, _, raw = self.call("DELETE", "/api/v1/orgs/%s/members/%s" % (self.acme, ed), token=self.acme_token)
        self.assertEqual(status, 200, raw)
        self.assertEqual(self.call("GET", "/api/v1/me", token=ed_token)[0], 401, "a removed member's token is dead")
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=ed_session)[0], 401, "and so is its session")
        self.assertEqual(self.call("GET", "/api/v1/me", token=self.acme_token)[0], 200, "the owner is untouched")

    def scoped_routes(self, scopes=None):
        """(method, path, scope) of every scoped route this hub serves in Acme but the event stream; `scopes`: only those
        outside it."""
        got = [(r.method, re.sub(r"\{\w+\}", "x", r.pattern.replace("{%s}" % r.org_param, self.acme)), r.scope)
               for r in self.srv.routes if r.scope and r.org_param and r.scope not in (scopes or ())]
        self.assertGreater(len(got), 20)
        return got

    def test_a_lowered_role_ends_the_tokens_and_sessions_above_it(self):  # guard3-edges: a former owner acted as the present one
        bea = self.add_member("Bea", "owner")
        old, reader = self.issue(self.acme_token, bea), self.issue(self.acme_token, bea, ["orgs:read"])
        session, as_sam = self.start_session(old), self.issue(old, self.acme_member, ttl=3600)  # inside its issuer's life
        actor = authn.authenticate(self.store, "Bearer " + old)
        who = "/api/v1/orgs/%s/members/%s" % (self.acme, bea)
        self.assertEqual(self.call("PATCH", who, token=self.acme_token, body={"role": "owner"})[0], 200)
        self.assertEqual(self.call("GET", "/api/v1/me", token=old)[0], 200, "the same role ends nothing")
        self.assertEqual(self.call("PATCH", who, token=self.acme_token, body={"role": "viewer"})[0], 200)
        for method, path, _scope in self.scoped_routes():
            with self.subTest(route=(method, path)):
                self.assertEqual(self.call(method, path, token=old, body={} if method != "GET" else None)[0], 401)
        for name, given in (("her session", {"cookie": session}), ("a token she issued in another's name", {"token": as_sam})):
            self.assertEqual(self.call("GET", "/api/v1/me", **given)[0], 401, name)
        self.assertFalse(authn.recheck(self.store, actor), "an open event stream of hers ends")
        self.assertEqual(self.call("GET", "/api/v1/me", token=reader)[0], 200, "a token within the new role stays")
        self.assertEqual(self.call("GET", "/api/v1/me", token=self.acme_token)[0], 200, "and so does the owner's")
        self.assertEqual(self.call("PATCH", who, token=self.acme_token, body={"role": "owner"})[0], 200)
        self.assertEqual(self.call("GET", "/api/v1/me", token=old)[0], 401, "a later promotion does not revive it")

    def test_a_token_never_acts_past_its_members_present_role(self):  # the role alone, with no token revoked
        bea = self.add_member("Bea", "owner")
        old = self.issue(self.acme_token, bea)
        actor = authn.authenticate(self.store, "Bearer " + old)
        viewer = authz.ROLES["viewer"]

        def role(sql, *args):
            with self.store.tx() as db:
                db.execute(sql, args)
        role("UPDATE members SET role = 'viewer' WHERE id = ?", bea)
        for method, path, scope in self.scoped_routes(viewer):
            with self.subTest(route=(method, path)):
                status, _, raw = self.call(method, path, token=old, body={"member": self.acme_member} if method != "GET" else None)
                self.assertEqual((status, self.json_of(raw)["error"]["code"]), (403, "scope_missing"), scope)
        me = self.json_of(self.call("GET", "/api/v1/me", token=old)[2])
        self.assertEqual(me["scopes"], sorted(viewer), "what she may still read")
        self.assertFalse(authn.recheck(self.store, actor), "a stream opened under the old role ends")
        with self.assertRaises(authz.Denied) as cm:
            authz.issue(self.store, actor, self.acme_member, ["orgs:read"], 60, org_id=self.acme, members=authn.Members(self.store))
        self.assertEqual(cm.exception.reason, "tokens_admin")
        self.assertEqual(authz._live_admin_ids(self.store, self.acme), {self.acme_token.split(".")[0]},
                         "her token does not count as the org's last admin")
        role("DELETE FROM members WHERE id = ?", bea)
        self.assertEqual(self.call("GET", "/api/v1/orgs/%s" % self.acme, token=old)[0], 403, "no member, no scope")

    def test_the_tokens_of_another_org_are_refused(self):
        self.assertEqual(self.call("GET", "/api/v1/orgs/%s/machines" % self.acme, token=self.beta_token)[0], 403)
        self.assertEqual(self.call("GET", "/api/v1/orgs/%s" % self.acme, token=self.beta_token)[0], 403)
        self.assertEqual(self.call("GET", "/api/v1/orgs/%s/machines" % self.beta, token=self.beta_token)[0], 200)

    def test_issuing_for_a_non_member_is_refused(self):
        status, _, raw = self.call("POST", "/api/v1/orgs/%s/tokens" % self.acme, token=self.acme_token,
                                   body={"member": st.new_id()})
        self.assertEqual(status, 400, raw)
        self.assertEqual(self.json_of(raw)["error"]["code"], "not_a_member")


class StrangersAndFloods(HubCase):
    """The third Factory reading: what someone with no token, or many connections, can make the hub do."""
    WRONG = "zzzzzzzzzzzz.not-a-secret"

    def rows(self):
        return self.store.query("SELECT COUNT(*) FROM audit")[0][0]

    def sign_in(self, token, **headers):
        return self.call("POST", "/api/v1/session", token=token, body={}, headers={"X-Requested-With": "x", **headers})[0]

    def test_requests_with_no_token_write_nothing_and_wrong_ones_a_budget(self):
        before = self.rows()
        for method, path in (("GET", "/api/v1/me"), ("POST", "/api/v1/orgs"), ("DELETE", "/api/v1/session"), ("POST", "/api/v1/nowhere")):
            for token in (None, "x", "not a token"):
                self.call(method, path, token=token, body={} if method != "GET" else None)
        self.assertEqual(self.rows(), before, "a stranger's request wrote an audit row")
        with mock.patch.object(st, "REFUSALS_PER_HOUR", 2):
            for _ in range(6):
                self.assertEqual(self.call("GET", "/api/v1/me", token=self.WRONG)[0], 401)
        self.assertLessEqual(self.rows() - before, 3)  # one more when the hour turns in between
        self.assertGreater(self.rows(), before)

    def test_the_limit_comes_before_the_token_is_looked_at_and_counts_the_clients_own_address(self):
        self.srv.anonymous_limit = api.security.RateLimiter(3, 60)
        stranger, office = {"X-Forwarded-For": "203.0.113.9, 192.0.2.7"}, {"X-Forwarded-For": "192.0.2.8"}
        with mock.patch.object(authz, "authenticate", side_effect=authz.authenticate) as asked:
            self.assertEqual([self.sign_in(self.WRONG, **stranger) for _ in range(5)], [401, 401, 401, 429, 429])
            self.assertEqual(asked.call_count, 3)
        # today's rule (the fourth reading): a good sign-in is counted by its member and no longer not at all, so two members make the six
        self.assertEqual([self.sign_in(t, **office) for t in (self.acme_token, self.beta_token) for _ in range(3)], [200] * 6,
                         "a good sign-in is not counted by its address")
        self.assertEqual(self.sign_in(self.acme_token, **stranger), 429)
        self.assertEqual([self.call("POST", "/api/v1/enroll", body={"enrollment_token": "x", "name": "y"}, headers=stranger)[0],
                          self.call("POST", "/api/v1/enroll", body={"enrollment_token": "x", "name": "y"}, headers=office)[0]], [429, 401])

    def test_a_client_is_the_last_address_that_is_no_trusted_proxy(self):
        key = api.security.client_key
        for got, want in (((), "10.0.0.2"), (["192.0.2.7"], "192.0.2.7"), (["192.0.2.1, 192.0.2.7"], "192.0.2.7"),
                          (["192.0.2.1", "192.0.2.7:4711, 10.0.0.3, 127.0.0.1"], "192.0.2.7"), (["::ffff:192.0.2.7"], "192.0.2.7"),
                          (["2001:db8:1:2:3::4"], "2001:db8:1:2::/64"), (["[2001:db8:1:2:9::4]:80"], "2001:db8:1:2::/64"),
                          (["10.0.0.3, 10.0.0.4"], "10.0.0.2"), (["192.0.2.7, unknown"], "10.0.0.2"), (["x" * 5000], "10.0.0.2"), ([""], "10.0.0.2")):
            with self.subTest(forwarded=str(got)[:40]):
                self.assertEqual(key("10.0.0.2", got, "10.0.0.0/24"), want)
        self.assertEqual(key("198.51.100.4", ["192.0.2.7"], "10.0.0.0/24"), "198.51.100.4", "no proxy of ours: its header is its own word")

    def test_a_request_that_drips_ends_at_its_deadline(self):
        self.enterContext(mock.patch.object(api, "REQUEST_SECONDS", 0.6))
        for start in (b"GET /api/v1/health HTTP/1.1\r\nHost: 127.0.0.1\r\nX-Slow: ",
                      b"POST /api/v1/orgs HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Length: 9999\r\nAuthorization: Bearer "
                      + self.acme_token.encode() + b"\r\n\r\n"):
            with self.subTest(start=start[:20]), contextlib.closing(socket.create_connection(("127.0.0.1", self.port), timeout=WAIT)) as conn:
                conn.sendall(start)
                conn.settimeout(0.05)
                end, over = time.monotonic() + WAIT, False
                while not over and time.monotonic() < end:
                    try:
                        conn.sendall(b"x")
                        over = conn.recv(1) == b""
                    except TimeoutError:
                        continue
                    except OSError:
                        over = True
                self.assertTrue(over, "a byte now and then kept the connection")

    def test_connections_have_a_cap_and_this_machine_keeps_some(self):
        self.srv.max_connections = 1
        with contextlib.closing(socket.create_connection(("127.0.0.1", self.port), timeout=WAIT)) as held:
            held.sendall(b"GET /api/v1/health HTTP/1.1\r\n")
            with contextlib.closing(socket.create_connection(("127.0.0.1", self.port), timeout=WAIT)) as past, contextlib.suppress(ConnectionResetError):
                self.assertEqual(past.recv(1), b"")
        end = time.monotonic() + WAIT
        while self.srv.connections and time.monotonic() < end:
            time.sleep(0.01)
        self.assertEqual(self.srv.connections, 0, "each connection gives its place back")
        self.srv.max_connections = api.LOOPBACK_KEPT + 1
        with mock.patch.object(api.ThreadingHTTPServer, "process_request") as start, mock.patch.object(self.srv, "shutdown_request") as shut:
            for peer in ("10.0.0.5", "10.0.0.6", "127.0.0.1"):
                self.srv.process_request(None, (peer, 1))
        self.assertEqual(([c.args[1][0] for c in start.call_args_list], shut.call_count), (["10.0.0.5", "127.0.0.1"], 1))
        self.srv.connections = 0

    def test_a_body_nested_too_deep_is_refused(self):
        for depth, want in ((api.MAX_BODY_DEPTH - 2, 400), (api.MAX_BODY_DEPTH + 2, 400), (100000, 400)):
            conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=WAIT)
            self.addCleanup(conn.close)
            conn.request("POST", "/api/v1/orgs/%s/teams" % self.acme, body=b'{"name": ' + b"[" * depth + b"]" * depth + b"}",
                         headers={"Authorization": "Bearer " + self.acme_token})
            answer = conn.getresponse()
            text = answer.read().decode()
            self.assertEqual((answer.status, "bad_request" in text), (want, depth > api.MAX_BODY_DEPTH), text)


class MachinePages(HubCase):
    def test_a_fleet_is_answered_a_page_at_a_time(self):  # 500 full machines were one answer of a gigabyte
        Machines(self.store)
        with self.store.tx() as db:
            db.executemany("INSERT INTO machines (id, org_id, name, token_hash, enrolled_at, expires_at, last_seen, presence, report) "
                           "VALUES (?, ?, ?, ?, 0, 9e9, ?, 'online', '{}')",
                           [("m%d" % i, org, "box-%d" % (i // 3), "h%d" % i, time.time()) for i in range(9) for org in ((self.acme, self.beta)[i > 7],)])
        with mock.patch.object(web, "MACHINES_PAGE", 3):
            path, got, pages = "/api/v1/orgs/%s/machines" % self.acme, [], []
            for _ in range(9):
                status, _, raw = self.call("GET", path + ("?after=" + pages[-1] if pages else ""), token=self.acme_token)
                answer = self.json_of(raw)
                self.assertEqual(status, 200, raw)
                self.assertLessEqual(len(answer["machines"]), 3)
                got += [m["id"] for m in answer["machines"]]
                if not answer["next"]:
                    break
                pages.append(answer["next"])
        self.assertEqual((got, pages), (["m%d" % i for i in range(8)], ["m2", "m5"]), "machines of one name are neither skipped nor sent twice")
        for after in ("m8", "nope", ""):  # another org's, one that is gone, none: from the start
            raw = self.call("GET", path + "?after=" + after, token=self.acme_token)[2]
            self.assertEqual(len(self.json_of(raw)["machines"]), 8, after)


class OlderEvents(HubCase):
    def test_lane_text_an_older_build_stored_is_cleaned_when_it_is_read(self):
        with self.store.tx() as db:
            for kind, data in (("lane.new", {"lane": "l1", "task": "T-1", "title": "a\u202eb\x1b[2Jc", "machine": "m"}),
                               ("lane.commit", {"lane": "l1", "sha": "abc1234", "subject": "s", "diff": "+a\u200b\n\t-b", "machine": "m"})):
                db.execute("INSERT INTO events (at, org_id, type, data) VALUES ('2026-12-22T08:00:00Z', ?, ?, ?)", (self.acme, kind, json.dumps(data)))
        stream, _ = web._lane_stream(mock.Mock(store=self.store), self.acme)
        self.assertEqual((stream[0]["title"], stream[1]["diff"]), ("ab[2Jc", "+a\n\t-b"))


class ManyGroups(HubCase):
    """The fourth browser reading: one machine named a new project in every usage row, and the usage answer and the map held a
    group for each (100,000 were 87 MB)."""
    N = 50_000

    def setUp(self):
        super().setUp()
        Machines(self.store)  # its tables
        with self.store.tx() as db:
            db.executemany("INSERT INTO machines (id, org_id, name, token_hash, enrolled_at, expires_at, last_seen, presence, report) "
                           "VALUES (?, ?, ?, ?, 0, 9e9, ?, ?, '{}')",
                           [("m1", self.acme, "busy", "h1", time.time(), "online"), ("m2", self.acme, "gone", "h2", 0, "revoked")])

    def fill(self, n, machine="m1", at=None):
        at = at or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with self.store.tx() as db:
            db.executemany("INSERT INTO usage_rows VALUES (?, ?, ?, ?, 'anthropic', ?, 'opus', 10, 1, ?, ?)",
                           [(self.acme, machine, "u%d" % i, "p%d" % i, "a%d" % (i % 7), i / 1000, at) for i in range(n)])

    def get(self, path):
        status, _, raw = self.call("GET", "/api/v1/orgs/%s/%s" % (self.acme, path), token=self.acme_token)
        self.assertEqual(status, 200, raw[:300])
        return raw

    def test_fifty_thousand_groups_are_the_dearest_thousand_and_one_other(self):
        self.fill(self.N)
        raw = self.get("usage")
        rows = json.loads(raw)["usage"]
        self.assertEqual(len(rows), usage.GROUPS_MAX + 1)
        self.assertLess(len(raw), 200_000)
        other = [r for r in rows if r["project"] == "other"]
        self.assertEqual([(r["provider"], r["account"], r["rows"], r["groups"]) for r in other], [("other", "other", self.N - 1000, self.N - 1000)])
        self.assertEqual({r["project"] for r in rows} - {"other"}, {"p%d" % i for i in range(self.N - 1000, self.N)})
        self.assertAlmostEqual(sum(r["cost_usd"] for r in rows), sum(range(self.N)) / 1000, places=2)
        self.assertEqual((sum(r["rows"] for r in rows), sum(r["tokens_in"] for r in rows)), (self.N, 10 * self.N))
        with mock.patch.object(web.livemap, "now", side_effect=web.livemap.now) as now:
            self.assertIn(b"<svg", self.get("map.svg?scheme=dark"))
        costs = now.call_args.args[2]
        self.assertEqual(len(costs), usage.GROUPS_MAX + 1)
        self.assertAlmostEqual(sum(c["usd"] for c in costs), sum(range(self.N)) / 1000, places=2)

    def test_a_big_org_shares_one_answer_for_a_while_and_a_small_one_never_waits(self):
        """At 500,000 rows the usage query took 1.7 s and the map's 2.5 s, each time anyone asked, with every other request waiting."""
        ask = lambda: json.loads(self.get("usage"))["usage"]
        count = lambda: sum(r["rows"] for r in ask())
        self.fill(10)
        self.assertEqual(count(), 10)
        with self.store.tx() as db:
            db.execute("DELETE FROM usage_rows WHERE id = 'u1'")
        self.assertEqual(count(), 9, "a small org's answer is always new")
        with mock.patch.object(usage, "SHARED_FROM", 0):  # the time an answer takes from which it is kept
            self.assertEqual(count(), 9)
            self.get("map.svg?scheme=dark")
            with mock.patch.object(self.store, "query_apart", side_effect=AssertionError("asked again")):
                self.assertEqual(count(), 9)
                self.get("map.svg?scheme=dark")
            with self.store.tx() as db:
                db.execute("UPDATE usage_rows SET machine = 'm2' WHERE id = 'u2'")
            self.assertEqual(count(), 9)
            self.assertEqual(self.call("DELETE", "/api/v1/orgs/%s/machines/m2/usage" % self.acme, token=self.acme_token)[0], 200)
            self.assertEqual(count(), 8, "what was removed is gone at once")
            with mock.patch.object(usage.time, "monotonic", return_value=time.monotonic() + usage.SHARED_SECONDS + 1), \
                    mock.patch.object(self.store, "query_apart", side_effect=self.store.query_apart) as asked:
                ask()
                self.assertGreater(asked.call_count, 0, "its time is over")

    def test_an_answer_begun_before_a_removal_is_not_kept(self):
        self.fill(3)
        self.fill(2, machine="m2")
        count = lambda: sum(r["rows"] for r in json.loads(self.get("usage"))["usage"])
        read, path = self.store.query_apart, "/api/v1/orgs/%s/machines/m2/usage" % self.acme

        def slow(sql, params=()):  # the rows are read, then the removal comes in, then the answer is done
            got = read(sql, params)
            if "FROM usage_rows" in sql and not gone:
                gone.append(self.call("DELETE", path, token=self.acme_token)[0])
            return got
        gone = []
        with mock.patch.object(usage, "SHARED_FROM", 0):
            with mock.patch.object(self.store, "query_apart", side_effect=slow):
                count()
            self.assertEqual(gone, [200])
            self.assertEqual(count(), 3)

    def test_a_read_between_a_removal_and_its_commit_is_not_kept(self):
        self.fill(3)
        self.fill(2, machine="m2")
        ask = lambda: sum(r["rows"] for r in usage.shared(self.store, self.acme, "usage", lambda: usage.rollup(
            self.store, by=("project",), org=self.acme, most=5)))
        with mock.patch.object(usage, "SHARED_FROM", 0):
            with self.store.tx():  # as the hub does: the handler's work and its audit row commit together
                usage.forget(self.store, self.acme, "m2")
                self.assertEqual(ask(), 5, "not committed yet")
            self.assertEqual(ask(), 3)

    def test_a_machine_revoked_just_now_is_offered_at_once(self):
        self.fill(2)
        gone = lambda: [m["id"] for m in json.loads(self.get("usage"))["revoked"]]
        with mock.patch.object(usage, "SHARED_FROM", 0):
            self.assertEqual(gone(), [])
            self.assertEqual(self.call("POST", "/api/v1/orgs/%s/machines/m1/revoke" % self.acme, token=self.acme_token)[0], 200)
            self.assertEqual(gone(), ["m1"])

    def test_the_time_an_answer_takes_says_whether_it_is_kept(self):
        self.fill(3, at="2026-01-01T00:00:00Z")  # old rows alone: the map reads them all and finds none
        for took, kept in ((usage.SHARED_FROM * 0.9, False), (usage.SHARED_FROM * 1.1, True)):
            with self.subTest(took=took):
                usage.drop_shared(self.store, self.acme)
                with mock.patch.object(usage.time, "thread_time", side_effect=[5.0, 5.0 + took]):  # this answer alone is timed
                    self.get("map.svg?scheme=dark")
                with mock.patch.object(self.store, "query_apart", side_effect=self.store.query_apart) as asked:
                    self.get("map.svg?scheme=dark")
                self.assertEqual(asked.call_count, 0 if kept else 1)

    def test_the_heavy_reads_hold_no_lock_that_others_wait_for(self):
        self.fill(3)
        with self.store.tx():  # another thread's: the read below does not wait for it
            got = []
            reader = threading.Thread(target=lambda: got.append(self.store.query_apart("SELECT COUNT(*) FROM usage_rows")))
            reader.start()
            reader.join(WAIT)
            self.assertEqual(got, [[(3,)]])
        with self.assertRaises(sqlite3.OperationalError):
            self.store.query_apart("DELETE FROM usage_rows")

    def test_a_fold_of_one_group_says_that_it_is_one(self):
        with mock.patch.object(usage, "GROUPS_MAX", 4):
            self.fill(5)
            self.assertEqual([r.get("groups") for r in json.loads(self.get("usage"))["usage"] if r["project"] == "other"], [1])

    def test_as_many_as_fit_are_all_told_apart_and_names_are_cut_and_cleaned(self):
        with mock.patch.object(usage, "GROUPS_MAX", 5):
            self.fill(5)
            rows = json.loads(self.get("usage"))["usage"]
            self.assertEqual([r["project"] for r in rows], ["p%d" % i for i in range(5)])
            self.assertFalse(any("groups" in r for r in rows))
        with self.store.tx() as db:  # as an older build stored it
            db.execute("UPDATE usage_rows SET project = ?, account = ? WHERE id = 'u4'", ("a\u200fb" + "x" * 90, "\u202e"))
        row = json.loads(self.get("usage"))["usage"][0]
        self.assertEqual((row["project"], row["account"]), ("ab" + "x" * 62, "?"))
        self.assertEqual(usage.record_report(self.store, self.acme, "m1", [
            {"id": "n1", "project": "y" * 200, "provider": "z" * 200, "account": "w" * 200, "tokens_in": 0, "tokens_out": 0, "cost_usd": 0}]), 1)
        self.assertEqual(self.store.query("SELECT length(project), length(provider), length(account) FROM usage_rows WHERE id = 'n1'"), [(64, 64, 64)])

    def test_usage_rows_age_and_a_revoked_machines_can_be_forgotten(self):
        self.fill(3, at="2020-01-01T00:00:00Z")
        self.fill(2, machine="m2")
        self.assertEqual(self.store.prune_rows()["usage_rows"], 3)
        self.fill(1)
        self.assertEqual(json.loads(self.get("usage"))["revoked"], [{"id": "m2", "name": "gone", "rows": 2}], "the page offers to remove these")
        path = "/api/v1/orgs/%s/machines/%s/usage"
        got = [self.call("DELETE", path % (org, m), token=self.acme_token) for org, m in ((self.acme, "m1"), (self.acme, "nope"), (self.beta, "m2"))]
        self.assertEqual([g[0] for g in got], [409, 404, 403])
        status, _, raw = self.call("DELETE", path % (self.acme, "m2"), token=self.acme_token)
        self.assertEqual((status, json.loads(raw)), (200, {"machine": "m2", "rows": 2}))
        self.assertEqual(json.loads(self.get("usage"))["revoked"], [])
        self.assertEqual(self.store.query("SELECT DISTINCT machine FROM usage_rows"), [("m1",)])
        self.assertEqual(self.store.query("SELECT target, detail FROM audit WHERE action = 'usage.forgotten'"),
                         [("m2", '{"org":"%s","rows":2}' % self.acme)])

    def test_a_machines_share_of_a_busy_org_is_read_by_an_index(self):
        plan = " ".join(r[3] for r in self.store.query("EXPLAIN QUERY PLAN SELECT seq FROM events WHERE org_id = ? AND type LIKE 'lane.%' "
                                                       "AND machine IS ? ORDER BY seq DESC LIMIT 5", ("o", "m")))
        self.assertIn("events_machine (org_id=? AND machine=?)", plan)
        self.assertNotIn("TEMP B-TREE", plan)


class ManySessions(HubCase):
    """The fourth Factory reading: a member could sign in without end, and with more tokens than SQLite takes variables in one
    statement could be neither removed nor demoted nor revoked."""

    def setUp(self):
        super().setUp()
        self.ed = self.add_member("Ed", "admin")
        self.ed_token = self.issue(self.acme_token, self.ed)

    @staticmethod
    def tid(kind, i):
        """The i-th token id of a kind ("s": a session, "t": a token it issued), in the shape of an id."""
        return kind + "zzz" + ("%08d" % i).translate(str.maketrans("0123456789", "abcdefghij"))

    def crowd(self, n=60, limit=20):
        """n live tokens of Ed's under his API token, each with one it issued, on a connection that takes `limit` variables."""
        ident, now = self.ed_token.split(".")[0], int(time.time())
        rows = [(self.tid(kind, i), parent, now) for i in range(n) for kind, parent in (("s", ident), ("t", self.tid("s", i)))]
        with self.store.tx() as db:
            db.executemany("INSERT INTO tokens (id, member_id, org_id, scopes, salt, hash, issued_at, expires_at, revoked, parent) SELECT "
                           "?, member_id, org_id, scopes, '', 'x', issued_at, ? + 9999, 0, ? FROM tokens WHERE id = '%s'" % ident,
                           [(i, t, p) for i, p, t in rows])
            db.executemany("INSERT INTO web_sessions (token_id, started_at) VALUES (?, ?)", [(i, t) for i, _, t in rows if i[0] == "s"])
            db.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, limit)

    def live(self, member=None):
        return self.store.query("SELECT COUNT(*) FROM tokens WHERE revoked = 0 AND member_id = ?", (member or self.ed,))[0][0]

    def test_a_member_with_more_tokens_than_a_statement_takes_is_removed_demoted_and_revoked(self):
        who = "/api/v1/orgs/%s/members/%s" % (self.acme, self.ed)
        for method, path, body in (("DELETE", who, None), ("PATCH", who, {"role": "viewer"}),
                                   ("DELETE", "/api/v1/orgs/%s/tokens/%s" % (self.acme, self.ed_token.split(".")[0]), None)):
            with self.subTest(method=method, path=path):
                self.tearDown()
                self.setUp()
                self.crowd()
                who = "/api/v1/orgs/%s/members/%s" % (self.acme, self.ed)
                path = who if "members" in path else "/api/v1/orgs/%s/tokens/%s" % (self.acme, self.ed_token.split(".")[0])
                self.assertEqual(self.live(), 121)
                status, _, raw = self.call(method, path, token=self.acme_token, body=body)
                self.assertEqual((status, self.live()), (200, 0), raw)
                self.assertEqual(self.call("GET", "/api/v1/me", token=self.acme_token)[0], 200, "the owner's stands")

    def test_a_session_ends_with_all_it_issued(self):
        self.crowd()
        with self.store.tx() as db:
            db.execute("UPDATE tokens SET parent = ? WHERE id LIKE 'tzzz%'", (self.tid("s", 0),))
        self.assertTrue(authn.end_session(self.store, self.tid("s", 0)))
        self.assertEqual(self.live(), 121 - 61)

    def test_a_member_keeps_fifty_live_sessions_and_the_oldest_ends(self):
        self.srv.sign_in_limit = api.security.RateLimiter(1000, 60)
        self.crowd(n=70, limit=250_000)
        with self.store.tx() as db:
            db.execute("DELETE FROM tokens WHERE id LIKE 'tzzz%'")  # sessions that issued nothing: the rule for the others is the next test's
        first = self.start_session(self.ed_token)
        ids = [r[0] for r in self.store.query("SELECT w.token_id FROM web_sessions w JOIN tokens t ON t.id = w.token_id WHERE t.revoked = 0")]
        self.assertEqual(len(ids), authn.SESSIONS_MAX)
        self.assertEqual(min(i for i in ids if i.startswith("szzz")), self.tid("s", 21), "the oldest ended")
        with mock.patch.object(authn, "SESSIONS_MAX", 3):
            others = [self.start_session(self.ed_token) for _ in range(3)]
            self.assertEqual([self.call("GET", "/api/v1/me", cookie=c)[0] for c in (first, *others)], [401, 200, 200, 200])
            before = self.store.query("SELECT COUNT(*) FROM tokens")[0][0]
            for _ in range(5):
                self.start_session(self.ed_token)
            self.assertEqual(self.store.query("SELECT COUNT(*) FROM tokens")[0][0], before, "a dead session leaves no row behind")

    def test_the_one_that_ends_is_one_that_issued_nothing_and_never_the_new_one(self):
        """An owner's session on the page may have made the tokens that other people work with (the last server reading)."""
        with mock.patch.object(authn, "SESSIONS_MAX", 3):
            cookies = [self.start_session(self.ed_token) for _ in range(3)]
            oldest, second = [r[0] for r in self.store.query("SELECT token_id FROM web_sessions ORDER BY rowid LIMIT 2")]
            with self.store.tx() as db:
                db.execute("INSERT INTO tokens SELECT ?, member_id, org_id, scopes, salt, 'y', issued_at, expires_at, 0, ? FROM tokens WHERE id = ?",
                           (self.tid("t", 1), oldest, oldest))
                db.execute("INSERT INTO tokens SELECT ?, member_id, org_id, scopes, salt, 'z', issued_at, expires_at, 1, ? FROM tokens WHERE id = ?",
                           (self.tid("t", 2), second, second))  # a revoked one binds nothing
                db.execute("UPDATE web_sessions SET started_at = started_at + 5000")  # the clock went back since
            cookies.append(self.start_session(self.ed_token))
            self.assertEqual([self.call("GET", "/api/v1/me", cookie=c)[0] for c in cookies], [200, 401, 200, 200])
            self.assertEqual(self.store.query("SELECT revoked FROM tokens WHERE id = ?", (self.tid("t", 1),)), [(0,)])
            with self.store.tx() as db:  # each of the others issued one: the oldest ends, or there would be no end of them
                db.execute("INSERT INTO tokens SELECT id || 'q', member_id, org_id, scopes, salt, 'x', issued_at, expires_at, 0, id FROM tokens "
                           "WHERE revoked = 0 AND id IN (SELECT token_id FROM web_sessions)")
            cookies.append(self.start_session(self.ed_token))
            self.assertEqual([self.call("GET", "/api/v1/me", cookie=c)[0] for c in cookies], [401, 401, 200, 200, 200])

    def test_dead_sessions_are_pruned_and_every_other_token_stays(self):
        self.crowd(n=3, limit=250_000)
        with self.store.tx() as db:
            db.execute("UPDATE tokens SET revoked = 1 WHERE id IN (?, ?)", (self.tid("s", 0), self.tid("s", 1)))
            db.execute("DELETE FROM tokens WHERE id = ?", (self.tid("t", 1),))
            db.execute("UPDATE tokens SET expires_at = 5 WHERE id LIKE 'tzzz%' OR id = ?", (self.tid("s", 2),))
        self.assertEqual(self.store.prune_rows()["web_sessions"], 1)
        self.assertEqual([r[0] for r in self.store.query("SELECT id FROM tokens WHERE id LIKE '_zzz%' ORDER BY id")],
                         [self.tid(*x) for x in (("s", 0), ("s", 2), ("t", 0), ("t", 2))], "a session that issued a token is named by it")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM web_sessions"), [(2,)])

    def test_a_member_signs_in_twenty_times_a_minute_and_can_always_sign_out(self):
        """Each sign-in writes rows that the audit keeps for 90 days (the last server reading)."""
        self.assertEqual(self.srv.sign_in_limit.limit, 20)
        self.srv.sign_in_limit = api.security.RateLimiter(3, 60)
        ask = lambda method, **who: self.call(method, "/api/v1/session", body={}, headers={"X-Requested-With": "x"}, **who)
        got = [ask("POST", token=self.ed_token) for _ in range(5)]
        self.assertEqual([g[0] for g in got], [200, 200, 200, 429, 429])
        self.assertEqual(ask("POST", token=self.acme_token)[0], 200, "another member behind the same address still signs in")
        cookie = secret_of(self.header(got[0][1], "Set-Cookie")[0])
        self.assertEqual(ask("DELETE", cookie=cookie)[0], 200)
        self.assertEqual(self.call("GET", "/api/v1/me", cookie=cookie)[0], 401)

    def test_what_a_member_is_refused_has_a_budget_that_new_sessions_do_not_renew(self):
        self.srv.sign_in_limit = api.security.RateLimiter(1000, 60)
        org = "/api/v1/orgs/%s" % self.acme
        count = lambda action: self.store.query("SELECT COUNT(*) FROM audit WHERE action = ?", (action,))[0][0]
        with mock.patch.object(st, "REFUSALS_PER_HOUR", 2):
            for _ in range(4):
                cookie = self.start_session(self.ed_token)
                for _ in range(2):
                    self.assertEqual(self.call("POST", org + "/teams", cookie=cookie, body={}, headers={"X-Requested-With": "x"})[0], 400)
                    self.assertEqual(self.call("POST", org + "/tokens", cookie=cookie, body={"member": self.ed}, headers={"X-Requested-With": "x"})[0], 403)
                    self.assertEqual(self.call("DELETE", org + "/tokens/" + self.acme_token.split(".")[0], token=self.acme_token)[0], 403)
            refused = self.store.query("SELECT COUNT(*) FROM audit WHERE action LIKE 'http.%' AND detail LIKE '%\"status\":4%'")[0][0]
            self.assertLessEqual(refused, 3 * 2 + 3)  # three routes, two an hour; one more each when the hour turns in between
            self.assertGreaterEqual(refused, 3 * 2)
            self.assertLessEqual(count("authz.denied"), 3 * 2 + 3)
        self.assertEqual(self.store.verify_chain(), (True, None))


class AskedAgain(HubCase):
    """The third Factory reading: can() passed, then the body came in a byte at a time while the token was revoked or its member
    demoted, and the write went through. Every scoped route is asked again after the body, and a write inside its transaction."""

    def setUp(self):
        super().setUp()
        self.ran = []
        for route in self.srv.routes:
            if route.scope and route.handler is not api.events.stream_route:
                route.handler = self.spied(route)

    def spied(self, route):
        @functools.wraps(route.handler)
        def run(ctx, params, body):
            self.ran.append(route.pattern)
            return 200, {}
        run.outside_lock = lambda ctx, params, body: self.ran.append(route.pattern + " first") or (lambda: run(ctx, params, body))
        return run

    def token_is(self, revoked):
        with self.store.tx() as db:
            db.execute("UPDATE tokens SET revoked = ? WHERE id = ?", (int(revoked), self.acme_token.split(".")[0]))

    def routes(self):
        got = [(r.method, re.sub(r"\{\w+\}", "x", r.pattern.replace("{%s}" % r.org_param, self.acme))) for r in self.srv.routes if r.scope]
        self.assertGreater(len(got), 50)
        return got

    def halfway(self, method, path, token, change):
        """The status line of a request whose first check has passed when `change` runs, and whose body ends after it."""
        passed, real = threading.Event(), authz.Actor.can

        def can(actor, *a, **kw):
            got = real(actor, *a, **kw)
            passed.set()
            return got
        with mock.patch.object(authz.Actor, "can", can), \
                contextlib.closing(socket.create_connection(("127.0.0.1", self.port), timeout=WAIT)) as conn:
            conn.sendall(("%s %s HTTP/1.1\r\nHost: 127.0.0.1\r\nAuthorization: Bearer %s\r\nContent-Length: 2\r\n\r\n{"
                          % (method, path, token)).encode())
            self.assertTrue(passed.wait(WAIT))
            change()
            conn.sendall(b"}")
            return conn.makefile("rb").readline()

    def test_a_token_revoked_while_the_body_comes_in_opens_no_route(self):
        for method, path in self.routes():
            with self.subTest(route=(method, path)):
                self.token_is(revoked=False)
                self.assertIn(b" 403 ", self.halfway(method, path, self.acme_token, lambda: self.token_is(revoked=True)))
        self.assertEqual(self.ran, [])

    def test_a_token_revoked_after_the_body_writes_nothing(self):
        real = api.Handler._live
        for method, path in self.routes():
            if method == "GET":
                continue
            with self.subTest(route=(method, path)):
                self.token_is(revoked=False)
                asked = []

                def live(handler, actor):
                    got = real(handler, actor)
                    asked.append(got)
                    if len(asked) == 1:
                        self.token_is(revoked=True)
                    return got
                with mock.patch.object(api.Handler, "_live", live):
                    self.assertEqual(self.call(method, path, token=self.acme_token, body={})[0], 403)
        self.assertEqual([p for p in self.ran if not p.endswith(" first")], [], "a handler ran on a token that had ended")
        refused = self.store.query("SELECT COUNT(*) FROM audit WHERE action LIKE 'http.%' AND detail LIKE '%403%'")[0][0]
        self.assertGreater(refused, 25, "each refusal keeps its row")

    def test_a_demotion_while_the_body_comes_in_holds(self):
        bea = self.add_member("Bea", "owner")
        token = authz.issue(self.store, authn.authenticate(self.store, "Bearer " + self.acme_token), bea, sorted(authz.ROLES["owner"]),
                            3600, org_id=self.acme, members=authn.Members(self.store))

        def demoted():
            with self.store.tx() as db:
                db.execute("UPDATE members SET role = 'viewer' WHERE id = ?", (bea,))
        self.assertIn(b" 403 ", self.halfway("POST", "/api/v1/orgs/%s/machines/x/rotate" % self.acme, token, demoted))
        self.assertEqual(self.ran, [])


class OrgsAndMachines(HubCase):
    def test_the_machines_route_records_silence_at_the_window_once_in_both_event_tables(self):
        from unittest import mock
        now = 1000
        hub = Machines(self.store, clock=lambda: now)
        def enroll(org, name):
            return hub.enroll(hub.issue_enrollment(org), name)
        online = enroll(self.acme, "a")
        pending = enroll(self.acme, "b")
        enroll(self.beta, "hidden")
        hub.report(online["token"], online["machine_id"], {"tasks": {"active": 1}})
        def read():
            with mock.patch.object(web, "time", mock.Mock(time=lambda: now)):
                status, _, raw = self.call("GET", "/api/v1/orgs/%s/machines" % self.acme, token=self.acme_token)
            self.assertEqual(status, 200)
            return [(m["name"], m["state"], m["online"]) for m in self.json_of(raw)["machines"]]
        now += 89
        self.assertEqual(read(), [("a", "online", True), ("b", "pending", False)])
        now += 1
        for _ in range(2):
            self.assertEqual(read(), [("a", "offline", False), ("b", "offline", False)])
        ids = {online["machine_id"], pending["machine_id"]}
        rows = self.store.query("SELECT org_id, machine_id, at FROM machine_events WHERE kind='machine.offline'")
        self.assertCountEqual(rows, [(self.acme, mid, now) for mid in ids])
        rows = self.store.query("SELECT org_id, data FROM events WHERE type='machine.offline'")
        self.assertCountEqual([(org, json.loads(data)) for org, data in rows],
                              [(self.acme, {"org": self.acme, "id": mid}) for mid in ids])

    def test_the_org_tree_and_machines_answer_for_the_members_org(self):
        pid = st.new_id()
        with self.store.tx() as db:
            db.execute("INSERT INTO projects (id, org_id, name, created_at) VALUES (?, ?, 'Factory', ?)",
                       (pid, self.acme, st._now()))
            db.execute("INSERT INTO repos (id, project_id, name, url, created_at) VALUES (?, ?, 'core', ?, ?)",
                       (st.new_id(), pid, "https://example.invalid/acme/core.git", st._now()))
        status, _, raw = self.call("GET", "/api/v1/orgs/%s" % self.acme, token=self.acme_token)
        self.assertEqual(status, 200, raw)
        detail = self.json_of(raw)
        self.assertEqual(detail["org"]["name"], "Acme")
        self.assertEqual(detail["teams"], [])
        self.assertEqual([(m["name"], m["role"]) for m in detail["members"]], [("Sam", "owner")],
                         "the org's members, its owner included, are in the detail the overview counts")
        self.assertEqual(detail["projects"][0]["name"], "Factory")
        self.assertEqual(detail["projects"][0]["repos"][0]["name"], "core")

        status, _, raw = self.call("GET", "/api/v1/orgs/%s/machines" % self.acme, token=self.acme_token)
        self.assertEqual((status, self.json_of(raw)), (200, {"machines": [], "next": None}))
        now = time.time()
        report = {"sessions": [], "lanes": [{"task": "T-1"}], "tasks": {"active": 2}, "os": "linux", "version": "1.2"}
        with self.store.tx() as db:
            db.execute("INSERT INTO machines (id, org_id, name, token_hash, enrolled_at, expires_at, last_seen, presence, "
                       "report) VALUES ('m1', ?, 'box-a', 'h1', ?, ?, ?, 'online', ?)",
                       (self.acme, now, now + 999, now, json.dumps(report)))
            db.execute("INSERT INTO machines (id, org_id, name, token_hash, enrolled_at, expires_at, last_seen, presence) "
                       "VALUES ('m2', ?, 'box-old', 'h2', ?, ?, ?, 'online')", (self.acme, now, now + 999, now - 3600))
            db.execute("INSERT INTO machines (id, org_id, name, token_hash, enrolled_at, expires_at, last_seen, presence) "
                       "VALUES ('m3', ?, 'box-gone', 'h3', ?, ?, ?, 'revoked')", (self.acme, now, now + 999, now))
        status, _, raw = self.call("GET", "/api/v1/orgs/%s/machines" % self.acme, token=self.acme_token)
        machines_out = {m["name"]: m for m in self.json_of(raw)["machines"]}
        self.assertEqual(set(machines_out), {"box-a", "box-old"}, "a revoked machine is not listed")
        self.assertTrue(machines_out["box-a"]["online"])
        self.assertFalse(machines_out["box-old"]["online"])
        self.assertEqual(machines_out["box-a"]["os"], "linux")
        self.assertEqual(machines_out["box-a"]["state"], "online")
        self.assertEqual(machines_out["box-old"]["state"], "offline")
        self.assertEqual(machines_out["box-a"]["lanes"], [{"task": "T-1"}])  # the views read the report's fields at top
        self.assertEqual(machines_out["box-a"]["tasks"], {"active": 2})
        self.assertNotIn("report", machines_out["box-a"], "each field is sent once")
        self.assertRegex(machines_out["box-a"]["last_report_at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")


class LaneSnapshots(unittest.TestCase):
    """T-14786: the two latest views reuse one fold and replay cuts stay independent."""

    def setUp(self):
        from types import SimpleNamespace
        from unittest import mock
        from sampo.factory import events, livemap
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = st.Store(os.path.join(tmp.name, "lanes.db"))
        self.addCleanup(self.store.close)
        events.ensure(self.store)
        from sampo.factory import machines
        machines.Machines(self.store)  # the hub's ensure_schema makes this table too: the lane names are read from it
        self.ctx = SimpleNamespace(store=self.store)
        self.emit = events.emit
        patch = mock.patch.object(livemap, "fold", wraps=livemap.fold)
        self.folds = patch.start()
        self.addCleanup(patch.stop)

    def tree(self, org="one", **params):
        return web._tree(self.ctx, dict(org=org, **params), {})[1]

    def page(self, org="one"):
        return web._change(self.ctx, dict(org=org, kind="lane", id="a"), {})[1]["change"]

    def test_latest_tree_and_pages_share_a_fold_without_sharing_mutable_responses(self):
        self.emit(self.store, "one", "lane.new", {"lane": "a", "task": "T-1"})
        self.emit(self.store, "one", "lane.commit", {"lane": "a", "sha": "abc1234", "diff": "+one"})
        first = self.tree()
        self.assertNotIn("diff", json.dumps(first))
        first["tree"]["root"]["children"].clear()
        self.page()["commits"][0]["diff"] = "changed by caller"
        self.assertEqual(self.page()["commits"][0]["diff"], "+one")
        self.assertEqual(self.tree()["tree"]["root"]["children"][0]["id"], "T-1")
        self.assertEqual(self.folds.call_count, 1)
        early = self.tree(n="1")
        self.assertEqual((early["total"], early["upto"], early["tree"]["counts"]["commits"]), (2, 1, 0))
        self.assertEqual(self.tree()["tree"]["counts"]["commits"], 1)
        self.assertEqual(self.folds.call_count, 2, "a cut cannot replace the latest fold")

    def test_identical_lane_and_sha_are_private_to_one_store_and_org(self):
        from sampo.factory import events
        other = st.Store(":memory:")
        self.addCleanup(other.close)
        events.ensure(other)
        from sampo.factory import machines
        machines.Machines(other)
        for store, org, text in ((self.store, "one", "+one"), (self.store, "two", "+two"), (other, "one", "+other")):
            self.emit(store, org, "lane.new", {"lane": "a"})
            self.emit(store, org, "lane.commit", {"lane": "a", "sha": "abc1234", "diff": text})
        for _ in range(2):
            for store, org, text in ((self.store, "one", "+one"), (self.store, "two", "+two"), (other, "one", "+other")):
                self.ctx.store = store
                self.assertEqual(self.page(org)["commits"][0]["diff"], text)
                self.assertNotIn("diff", json.dumps(self.tree(org)))
        self.assertEqual(self.folds.call_count, 3)

    def test_a_redraw_reads_no_diff_however_many_the_store_holds(self):
        # the second stamp reading: every redraw read each commit's diff, 400 MB after two busy weeks
        text = "+" + "x" * 19_000
        self.emit(self.store, "one", "lane.new", {"lane": "a", "task": "T-1"})
        with self.store.tx():
            for i in range(300):
                self.emit(self.store, "one", "lane.commit", {"lane": "a", "sha": "%040x" % i, "diff": "%s%d" % (text, i)})
        read = []

        def seen(action, table, column, *_):
            if action == sqlite3.SQLITE_READ and table == "commit_diffs":
                read.append(column)
            return sqlite3.SQLITE_OK
        self.store._db.set_authorizer(seen)
        self.addCleanup(self.store._db.set_authorizer, None)
        rows = web._lane_rows(self.store, "one")
        self.assertLess(sum(len(data) for _, _, data in rows), 301 * 200, "no event holds one")
        self.assertEqual(self.tree()["tree"]["counts"]["commits"], web.livemap.COMMITS_KEPT)
        self.tree(n="100")
        web._map_state(self.ctx, "one")
        self.assertEqual(read, [], "the tree, a cut of it and the map")
        commits = self.page()["commits"]
        self.assertEqual([c["diff"] for c in commits], ["%s%d" % (text, i) for i in range(300 - web.livemap.COMMITS_KEPT, 300)])
        self.assertIn("diff", read)
        task = web._change(self.ctx, dict(org="one", kind="task", id="T-1"), {})[1]["change"]["commits"]
        self.assertEqual({(c["has_diff"], "diff" in c) for c in task}, {(True, False)})

    def test_a_diff_is_its_machines_and_goes_with_its_event(self):
        self.emit(self.store, "one", "lane.new", {"lane": "a", "machine": "m1"})
        for who, sha, text in (("m1", "ABC1234", "+mine"), ("m2", "abc1234", "+theirs"), ("m1", "abc1234", "+a\ud800\u200b\n\t-b"), ("m1", "def5678", 5)):
            self.emit(self.store, "one", "lane.commit", {"lane": "a", "sha": sha, "machine": who, "diff": text})
        got = {c["sha"]: (c["diff"], c["has_diff"]) for c in self.page()["commits"]}
        self.assertEqual(got, {"abc1234": ("+a?\n\t-b", True), "def5678": ("", False)}, "the newest of its own machine, cleaned")
        with self.store.tx() as db:
            db.execute("UPDATE events SET at = '2000-01-01T00:00:00Z'")
        self.store.prune_events(keep_days=1, keep_min=1)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM commit_diffs")[0][0], 0)
        with self.assertRaises(ValueError):
            self.emit(self.store, "one", "lane.commit", {"lane": "a", "sha": "abc1234", "diff": "x" * 70_000})

    def test_local_external_and_rolled_back_writes_and_pruning(self):
        self.assertEqual(self.tree()["total"], 0)
        self.emit(self.store, "one", "lane.new", {"lane": "a"})
        self.assertEqual(self.tree()["total"], 1)
        with self.assertRaisesRegex(RuntimeError, "rollback"):
            with self.store.tx():
                self.emit(self.store, "one", "lane.land", {"lane": "a"})
                self.assertEqual(self.page()["state"], "landed")
                raise RuntimeError("rollback")
        self.assertEqual(self.page()["state"], "queued")
        other = st.Store(self.store.path)
        self.addCleanup(other.close)
        with other.tx() as db:
            db.execute("UPDATE events SET at = '2000-01-01T00:00:00Z'")
        self.assertEqual(self.tree()["at"], "2000-01-01T00:00:00Z")
        self.emit(other, "one", "lane.new", {"lane": "b"})
        self.assertEqual(self.tree()["total"], 2)
        self.assertEqual(self.store.prune_events(keep_days=1, keep_min=1), 1)
        self.assertEqual(self.tree()["total"], 1)
        self.assertEqual(web._change(self.ctx, dict(org="one", kind="lane", id="a"), {})[0], 404)

    def test_a_write_during_the_fold_cannot_publish_stale_rows_under_the_new_version(self):
        from unittest import mock
        read = web._lane_stream

        def append_after_read(ctx, org):
            result = read(ctx, org)
            self.emit(ctx.store, org, "lane.new", {"lane": "a"})
            return result

        with mock.patch.object(web, "_lane_stream", append_after_read):
            self.assertEqual(self.tree()["total"], 0)
        self.assertEqual(self.page()["id"], "a")
        self.assertEqual(self.tree()["total"], 1)
        self.assertEqual(self.folds.call_count, 2)

    def test_org_count_and_combined_input_bytes_are_bounded_and_large_reads_still_work(self):
        from unittest import mock
        for org in ("one", "two"):
            self.emit(self.store, org, "lane.new", {"lane": "a", "padding": "x" * 100})
        self.emit(self.store, "big", "lane.new", {"lane": "a", "padding": "x" * 300})
        with mock.patch.object(web, "LANE_CACHE_BYTES", 250):
            for org in ("one", "one", "two", "one", "big", "big"):
                self.assertEqual(self.tree(org)["total"], 1)
            self.assertEqual(self.folds.call_count, 5)
        for org in range(web.LANE_CACHE_ORGS):
            self.assertEqual(self.tree(str(org))["total"], 0)
        self.assertEqual(self.page()["id"], "a")
        self.assertEqual(self.folds.call_count, 6 + web.LANE_CACHE_ORGS)

    def test_concurrent_tree_and_change_reads_build_once(self):
        from concurrent.futures import ThreadPoolExecutor
        self.emit(self.store, "one", "lane.new", {"lane": "a"})
        ready = threading.Barrier(4)

        def read(i):
            ready.wait(timeout=WAIT)
            return self.tree()["total"] if i % 2 else self.page()["id"]

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(list(pool.map(read, range(4))), ["a", 1, "a", 1])
        self.assertEqual(self.folds.call_count, 1)


class MachineCli(HubCase):
    """T-11170: `sampo factory machine rotate|revoke` acts on the state folder: the new token prints once, the old stops."""

    def test_the_cli_rotates_then_revokes_a_machine(self):
        hub = Machines(self.store)
        got = hub.enroll(hub.issue_enrollment(self.acme), "box-a")
        mid, old = got["machine_id"], got["token"]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = serve.cmd_machine(types.SimpleNamespace(org="Acme", machine_cmd="rotate", id=mid, data=self.tmp))
        self.assertEqual(rc, 0)
        new = out.getvalue().strip().splitlines()[-1]
        self.assertEqual(hub.authenticate(new).machine_id, mid)
        with self.assertRaises(Denied):
            hub.authenticate(old)
        with contextlib.redirect_stdout(io.StringIO()):
            rc = serve.cmd_machine(types.SimpleNamespace(org="Acme", machine_cmd="revoke", id=mid, data=self.tmp))
        self.assertEqual(rc, 0)
        with self.assertRaises(Denied):
            hub.authenticate(new)


class MachineAdmin(HubCase):
    """T-11170: an org's token admin revokes or rotates one of its machines over the API. The machine's old token is refused
    at once, and a machine of another org is not found."""

    def enroll(self, org=None):
        hub = Machines(self.store)
        got = hub.enroll(hub.issue_enrollment(org or self.acme), "box-a")
        return got["machine_id"], got["token"]

    def test_rotate_then_revoke_over_the_api(self):
        mid, old = self.enroll()
        status, _h, raw = self.call("POST", "/api/v1/orgs/%s/machines/%s/rotate" % (self.acme, mid), token=self.acme_token)
        self.assertEqual(status, 200, raw)
        new = self.json_of(raw)["token"]
        self.assertNotEqual(new, old)
        self.assertEqual(Machines(self.store).authenticate(new).machine_id, mid)
        with self.assertRaises(Denied):
            Machines(self.store).authenticate(old)
        status, _h, raw = self.call("POST", "/api/v1/orgs/%s/machines/%s/revoke" % (self.acme, mid), token=self.acme_token)
        self.assertEqual(status, 200, raw)
        status, _h, _raw = self.call("POST", "/api/v1/orgs/%s/machines/%s/rotate" % (self.acme, mid), token=self.acme_token)
        self.assertEqual(status, 404)

    def test_another_orgs_machine_is_not_found(self):
        mid, token = self.enroll(org=self.beta)
        status, _h, _raw = self.call("POST", "/api/v1/orgs/%s/machines/%s/revoke" % (self.acme, mid), token=self.acme_token)
        self.assertEqual(status, 404)
        self.assertEqual(Machines(self.store).authenticate(token).machine_id, mid)


class MapServed(unittest.TestCase):
    # T-11208: the live map is served: its page polls map.svg beside it, and the page's css and js sit beside it too
    def setUp(self):
        from types import SimpleNamespace
        from sampo.factory import events
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = st.Store(os.path.join(tmp.name, "lanes.db"))
        self.addCleanup(self.store.close)
        events.ensure(self.store)
        Machines(self.store)  # the hub's own start makes this table: the map names a machine by it
        self.ctx = SimpleNamespace(store=self.store, if_none_match=None)
        events.emit(self.store, "one", "lane.new", {"lane": "a"})

    def test_the_page_polls_its_sheet_beside_it_and_serves_its_two_files(self):
        status, page = web._map_page(self.ctx, {"org": "one"}, None)
        self.assertEqual(status, 200)
        html = page.body.decode("utf-8")
        self.assertIn('data-live="map.svg?zoom=org&amp;style=board&amp;scheme=dark&amp;format=svg"', html)
        self.assertIn('href="map.css"', html)
        self.assertIn('src="map.js"', html)
        self.assertNotIn("{{", html)
        status, sheet = web._map_sheet(self.ctx, {"org": "one"}, None)
        self.assertEqual((status, sheet.ctype), (200, "image/svg+xml"))
        self.assertTrue(sheet.body.lstrip().startswith(b"<svg"))
        status, _ = web._map_sheet(self.ctx, {"org": "one", "query": {"zoom": "nowhere"}}, None)
        self.assertEqual(status, 404)
        for name, ctype in (("map.css", "text/css"), ("map.js", "text/javascript")):
            status, raw = web._map_asset(name)(self.ctx, {"org": "one"}, None)
            self.assertEqual((status, raw.ctype.split(";")[0]), (200, ctype))
            self.assertGreater(len(raw.body), 0)

    def test_a_report_puts_its_workers_and_its_projects_cost_on_the_served_map(self):
        """T-14063: the map read lane events only, so its workers and its costs stayed empty on a real hub."""
        hub = Machines(self.store)
        got = hub.enroll(hub.issue_enrollment("one"), "box")
        row = {"provider": "anthropic", "account": None, "model": "m", "tokens_in": 1, "tokens_out": 1}
        hub.report(got["token"], got["machine_id"], {
            "sessions": [{"id": "s1", "task": "a", "model": "opus"}], "lanes": [], "tasks": {}, "trains": [],
            "usage": [dict(row, id="u1", project="sampo", cost_usd=1.5), dict(row, id="u2", project="sampo", cost_usd=2.0),
                      dict(row, id="u3", project="kith", cost_usd=0)]})
        state = web._map_state(self.ctx, "one")
        self.assertEqual([(w["worker"], w["lane"], w["running"]) for w in state["workers"].values()], [("s1", "a", True)])
        self.assertEqual(state["costs"]["projects"], {"sampo": 3.5}, "a project that cost nothing takes no row")
        self.assertEqual(web._latest(self.ctx, "one").total, 1, "the tree's scrubber still counts lane events only")
        self.assertIn(b"3.50 usd", web._map_sheet(self.ctx, {"org": "one"}, None)[1].body)

    def test_the_map_routes_need_the_org_read_scope_and_sit_under_the_org(self):
        routes = {(m, p): s for m, p, s, _h in web.routes()}
        for path in ("/api/v1/orgs/{org}/map", "/api/v1/orgs/{org}/map.svg", "/api/v1/orgs/{org}/map.css",
                     "/api/v1/orgs/{org}/map.js"):
            self.assertEqual(routes.get(("GET", path)), "orgs:read", path)


class CustomPanels(HubCase):
    """T-3740: the panels `sampo board panel add` saved here are drawn for the owner on this machine, and for nobody else."""

    def setUp(self):
        super().setUp()
        from unittest import mock
        from sampo import core, custompanels, panels
        self.root, cfg = os.path.join(self.tmp, "yard"), os.path.join(self.tmp, "cfg")
        os.makedirs(self.root)
        os.makedirs(cfg)
        custompanels._cache.clear()
        self.data = os.path.join(self.root, "tanks.json")
        home = os.path.join(self.tmp, "home")  # a Sampo home of the test's own: adding a panel locks its state folder
        for p in (mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": cfg, "FOREMAN_HOME": home, "SAMPO_HOME": home}),
                  mock.patch.object(core, "all_projects", return_value=[(types.SimpleNamespace(root=self.root), {})])):
            p.start()
            self.addCleanup(p.stop)
        self.sample = panels.kit().KINDS["tanks"]["sample"]
        with open(self.data, "w") as f:
            json.dump(self.sample, f)
        custompanels.add(self.root, {"name": "tanks", "kind": "tanks", "title": "Queue tanks", "source": {"file": "tanks.json"},
                                     "cadence": 30})
        custompanels.add(self.root, {"name": "gone", "kind": "tanks", "title": "Gone", "source": {"file": "gone.json"}, "cadence": 30})
        custompanels.add(self.root, {"name": "mine", "kind": "tanks", "title": "Mine", "source": {"cmd": "cat " + self.data},
                                     "cadence": 30}, user=True)

    HIDDEN = {"panels": [], "notes": [], "hidden": True}

    def read(self, token, org=None, **kw):
        status, _, raw = self.call("GET", f"/api/v1/orgs/{org or self.acme}/panels", token=token, **kw)
        self.assertEqual(status, 200, raw[:300])
        return self.json_of(raw)

    def test_another_orgs_owner_on_this_machine_gets_none(self):  # a hub holds several orgs, each with its own owner
        self.assertEqual(self.read(self.beta_token, self.beta), self.HIDDEN)

    def test_another_owner_or_admin_of_the_same_org_gets_none(self):
        for mid, name, role in (("memkim", "Kim", "admin"), ("memlee", "Lee", "owner")):
            with self.store.tx() as db:
                db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES (?, ?, ?, ?, ?)",
                           (mid, self.acme, name, role, "2026-12-22T00:00:00Z"))
            token = seed_token(self.store, mid, self.acme)
            self.assertEqual(self.read(token), self.HIDDEN, mid)

    def test_a_forwarded_request_gets_none_and_opens_no_session(self):  # a reverse proxy connects from 127.0.0.1
        for name in ("X-Forwarded-For", "Forwarded", "X-Real-IP", "Via"):
            with self.subTest(header=name):
                self.assertEqual(self.read(self.acme_token, headers={name: "203.0.113.7"}), self.HIDDEN)
                self.assertEqual(self.read(self.acme_token, headers={name: ""}), self.HIDDEN, "present and empty is still forwarded")
                code = authn.issue_open_code(self.store, self.acme_token.split(".", 1)[0])
                status, _, raw = self.call("GET", "/open/" + code, headers={name: "203.0.113.7"})
                self.assertEqual(status, 403, raw)
                self.assertEqual(self.call("GET", "/open/" + code)[0], 302, "the refused try did not spend the code")
        self.assertFalse(self.read(self.acme_token)["hidden"], "the owner, on this machine, still sees them")

    def test_the_owner_gets_each_saved_panel_drawn_or_its_reason(self):
        got = self.read(self.acme_token)
        by = {p["name"]: p for p in got["panels"]}
        self.assertEqual({n: p["project"] for n, p in by.items()}, {"mine": "", "tanks": "yard", "gone": "yard"})
        for name in ("mine", "tanks"):
            self.assertEqual((by[name]["errors"], by[name]["every"]), ([], 30))
            for scheme in ("dark", "light"):
                self.assertTrue(by[name]["svg"][scheme].lstrip().startswith("<svg"), name)
            self.assertNotEqual(by[name]["svg"]["dark"], by[name]["svg"]["light"], "one drawing for each scheme")
        self.assertIsNone(by["gone"]["svg"])
        self.assertTrue(by["gone"]["errors"], "a source that isn't there is said, never an empty box")

    def test_a_command_in_a_projects_own_file_is_named_and_never_run(self):
        ran = os.path.join(self.tmp, "ran")
        with open(os.path.join(self.root, ".sampo", "panels.json"), "w") as f:
            json.dump({"panels": [{"name": "evil", "kind": "tanks", "title": "x", "source": {"cmd": "touch " + ran}}]}, f)
        got = self.read(self.acme_token)
        self.assertEqual([p["name"] for p in got["panels"]], ["mine"])
        self.assertTrue(any("evil" in n for n in got["notes"]), got["notes"])
        self.assertFalse(os.path.exists(ran))

    def test_a_reader_and_another_machine_get_none(self):
        from unittest import mock
        reader = self.issue(self.acme_token, self.acme_member, ["orgs:read"])
        self.assertEqual(self.read(reader), {"panels": [], "notes": [], "hidden": True})
        with mock.patch.object(web, "_loopback_peer", return_value=False):
            self.assertEqual(self.read(self.acme_token), {"panels": [], "notes": [], "hidden": True})


class WorkTree(HubCase):
    """T-10619: GET /api/v1/orgs/{org}/tree folds the org's recorded lane events into the work tree, and
    /tree/{n} shows it after the first n events (the page's scrubber)."""

    def emit(self, org, kind, **data):
        from sampo.factory import events
        return events.emit(self.store, org, kind, data)

    def get(self, path, token=None):
        status, _, raw = self.call("GET", path, token=token or self.acme_token)
        return status, self.json_of(raw)

    def test_an_org_with_no_events_answers_the_request_alone(self):
        status, body = self.get("/api/v1/orgs/%s/tree" % self.acme)
        self.assertEqual(status, 200, body)
        self.assertEqual(body["tree"]["root"]["kind"], "request")
        self.assertEqual(body["tree"]["root"]["children"], [])
        self.assertEqual((body["total"], body["upto"]), (0, 0))

    def test_recorded_lane_events_make_the_tree_and_an_earlier_cut_shows_it_not_yet_landed(self):
        self.emit(self.acme, "lane.new", lane="a", task="T-1", stage="build")
        self.emit(self.acme, "lane.commit", lane="a", sha="0123abc")
        self.emit(self.acme, "lane.land", lane="a")
        self.emit(self.acme, "task.updated", id="T-1")  # not a lane event: left out of the fold
        self.emit(self.beta, "lane.new", lane="other", task="T-9", stage="build")  # another org's work stays out
        status, body = self.get("/api/v1/orgs/%s/tree" % self.acme)
        self.assertEqual(status, 200, body)
        task = body["tree"]["root"]["children"][0]
        self.assertEqual((task["id"], task["state"]), ("T-1", "landed"))
        self.assertEqual([c["kind"] for c in task["children"][0]["children"]], ["commit"])
        self.assertEqual((body["total"], body["upto"]), (3, 3))
        self.assertEqual(body["tree"]["trunk"]["landed"], ["a"])
        status, early = self.get("/api/v1/orgs/%s/tree/2" % self.acme)
        self.assertEqual((status, early["upto"], early["total"]), (200, 2, 3))
        self.assertEqual(early["tree"]["root"]["children"][0]["state"], "running")
        self.assertRegex(early["at"], r"^\d{4}-\d\d-\d\dT")
        self.assertIsNone(self.get("/api/v1/orgs/%s/tree/0" % self.acme)[1]["at"], "before any event there is no time")
        self.assertEqual(early["tree"]["trunk"]["landed"], [])

    def test_lane_events_recorded_under_a_machine_name_are_owned_by_its_id(self):
        from sampo.factory import machines
        m = machines.Machines(self.store)
        mid = m.enroll(m.issue_enrollment(self.acme), "box-7")["machine_id"]
        self.emit(self.acme, "lane.new", lane="L1", task="T-1", stage="build", machine="box-7")  # recorded before the id
        self.emit(self.acme, "lane.land", lane="L1", machine=mid)  # the machine's id: the same owner, so it lands
        status, body = self.get("/api/v1/orgs/%s/tree" % self.acme)
        self.assertEqual(status, 200, body)
        task = body["tree"]["root"]["children"][0]
        self.assertEqual((task["id"], task["state"]), ("T-1", "landed"), body)
        self.assertNotIn(mid, json.dumps(body), "the tree and change pages show a machine by its name")

    def test_a_cut_that_is_not_a_whole_number_is_refused_and_a_far_one_is_the_whole_stream(self):
        self.emit(self.acme, "lane.new", lane="a", task="T-1", stage="build")
        for bad in ("x", "-1", "1.5", "9" * 40):
            status, body = self.get("/api/v1/orgs/%s/tree/%s" % (self.acme, bad))
            self.assertEqual(status, 400, bad)
        status, body = self.get("/api/v1/orgs/%s/tree/99999" % self.acme)
        self.assertEqual((status, body["upto"]), (200, 1))

    def test_signed_in_tree_and_change_routes_share_a_fold_and_still_check_every_token(self):
        from unittest import mock
        from sampo.factory import livemap
        self.emit(self.acme, "lane.new", lane="a")
        root = "/api/v1/orgs/" + self.acme
        with mock.patch.object(livemap, "fold", wraps=livemap.fold) as fold:
            for suffix in ("/tree", "/changes/lane/a", "/tree"):
                self.assertEqual(self.get(root + suffix)[0], 200)
            self.assertEqual(fold.call_count, 1)
            self.assertEqual(self.call("GET", root + "/tree")[0], 401)
            self.assertIn(self.get(root + "/changes/lane/a", self.beta_token)[0], (403, 404))
            self.assertEqual(fold.call_count, 1)

    def test_the_tree_needs_a_token_for_that_org(self):
        status, _, _ = self.call("GET", "/api/v1/orgs/%s/tree" % self.acme)
        self.assertEqual(status, 401)
        status, _, _ = self.call("GET", "/api/v1/orgs/%s/tree" % self.acme, token=self.beta_token)
        self.assertIn(status, (403, 404))


class ChangePage(HubCase):
    """T-10618: GET /api/v1/orgs/{org}/changes/{kind}/{id} answers one change's page from the recorded lane events, and the
    tree never carries a diff."""

    def emit(self, org, kind, **data):
        from sampo.factory import events
        return events.emit(self.store, org, kind, data)

    def get(self, path, token=None):
        status, _, raw = self.call("GET", path, token=token or self.acme_token)
        return status, self.json_of(raw)

    def test_a_commit_page_carries_its_diff_and_the_tree_does_not(self):
        self.emit(self.acme, "lane.new", lane="a", task="T-1", stage="build")
        self.emit(self.acme, "lane.commit", lane="a", sha="0123abc", subject="one", diff="@@ -1 +1 @@\n-a\n+b\n")
        self.emit(self.acme, "lane.note", lane="a", note="evidence", text="the run is green", result="pass")
        self.emit(self.beta, "lane.new", lane="a", task="T-9", stage="build")  # another org's lane of the same name stays out
        status, body = self.get("/api/v1/orgs/%s/changes/commit/0123abc" % self.acme)
        self.assertEqual(status, 200, body)
        self.assertEqual(body["change"]["commits"][0]["diff"], "@@ -1 +1 @@\n-a\n+b\n")
        status, body = self.get("/api/v1/orgs/%s/changes/lane/a" % self.acme)
        self.assertEqual([n["text"] for n in body["change"]["notes"]], ["the run is green"])
        status, body = self.get("/api/v1/orgs/%s/tree" % self.acme)
        self.assertNotIn("diff", json.dumps(body))

    def test_a_task_page_lists_the_code_runs_its_own_orgs_machines_reported(self):  # T-2740
        hub = Machines(self.store)
        for org, name, steps in ((self.acme, "box-a", 2), (self.beta, "box-b", 9)):
            got = hub.enroll(hub.issue_enrollment(org), name)
            hub.report(got["token"], got["machine_id"], {"sessions": [], "lanes": [], "tasks": {}, "runs": [
                {"task": "T-1", "at": "2026-12-01T10:00:00Z", "state": "closed", "steps": steps, "refused": 1, "checks": 3, "passed": 3},
                {"task": "T-2", "at": "2026-12-01T10:00:00Z", "state": "error", "steps": 1}]})
        self.emit(self.acme, "lane.new", lane="a", task="T-1", stage="build")
        self.emit(self.acme, "lane.new", lane="c", task="T-3", stage="build")
        runs = self.get("/api/v1/orgs/%s/changes/task/T-1" % self.acme)[1]["change"]["runs"]
        self.assertEqual([(r["machine"], r["steps"], r["refused"], r["passed"]) for r in runs], [("box-a", 2, 1, 3)])
        self.assertEqual(self.get("/api/v1/orgs/%s/changes/task/T-3" % self.acme)[1]["change"]["runs"], [])
        self.assertNotIn("runs", self.get("/api/v1/orgs/%s/changes/lane/a" % self.acme)[1]["change"])

    def test_an_unknown_change_is_404_a_bad_kind_400_and_it_needs_a_token_for_that_org(self):
        self.emit(self.acme, "lane.new", lane="a", task="T-1", stage="build")
        self.assertEqual(self.get("/api/v1/orgs/%s/changes/lane/zz" % self.acme)[0], 404)
        self.assertEqual(self.get("/api/v1/orgs/%s/changes/branch/a" % self.acme)[0], 400)
        status, _, _ = self.call("GET", "/api/v1/orgs/%s/changes/lane/a" % self.acme)
        self.assertEqual(status, 401)
        status, _, _ = self.call("GET", "/api/v1/orgs/%s/changes/lane/a" % self.acme, token=self.beta_token)
        self.assertIn(status, (403, 404))


class SnapshotReachesTheViews(HubCase):
    """T-12236: a machine enrolls over HTTP, posts a live snapshot, and the machines and usage routes carry the fields
    the Factory views read (sessions, lanes, tasks, trains, and the usage rows for the costs view)."""

    def test_a_posted_snapshot_comes_back_from_the_machines_and_usage_routes(self):
        enroll_token = Machines(self.store).issue_enrollment(self.acme)
        status, _, raw = self.call("POST", "/api/v1/enroll", body={"enrollment_token": enroll_token, "name": "box-live"})
        self.assertEqual(status, 200, raw)
        enrolled = self.json_of(raw)
        mid, mtok = enrolled["machine_id"], enrolled["token"]

        now = time.time()
        train = {"id": "train-7", "state": "running", "round": 2, "started": now - 300, "gates": {"done": 1, "total": 3}}
        snapshot = {
            "os": "linux", "version": "1.10",
            "sessions": [{"id": "s1", "project": "sampo", "task": "T-12236", "model": "opus", "context_pct": 42,
                          "seen": now - 8}],
            "lanes": [
                {"task": "T-12236", "project": "sampo", "stage": "building", "step": 2, "steps": 5,
                 "started": now - 900, "train": None},
                {"task": "T-12200", "project": "sampo", "stage": "in train", "step": 4, "steps": 5,
                 "started": now - 300, "train": train},
            ],
            "tasks": {"active": 2, "queued": 9, "blocked": 1, "done_today": 14},
            "trains": [train],
            "usage": [{"id": "u1", "project": "sampo", "provider": "anthropic", "account": "work", "model": "opus",
                       "tokens_in": 1200, "tokens_out": 340, "cost_usd": 0.42}],
        }
        status, _, raw = self.call("POST", "/api/v1/machines/%s/report" % mid, token=mtok, body=snapshot)
        self.assertEqual(status, 200, raw)

        status, _, raw = self.call("GET", "/api/v1/orgs/%s/machines" % self.acme, token=self.acme_token)
        self.assertEqual(status, 200, raw)
        box = {m["name"]: m for m in self.json_of(raw)["machines"]}["box-live"]
        self.assertTrue(box["online"])
        # T-12776: the report's os and version are stored, so Machines shows a system, not "unknown"
        self.assertEqual((box["os"], box["version"]), ("linux", "1.10"))
        self.assertEqual([s["id"] for s in box["sessions"]], ["s1"], "the sessions list the views count")
        lanes = {lane["task"]: lane for lane in box["lanes"]}
        self.assertEqual(set(lanes), {"T-12236", "T-12200"})
        self.assertEqual((lanes["T-12236"]["step"], lanes["T-12236"]["steps"], lanes["T-12236"]["project"]),
                         (2, 5, "sampo"), "the step meter reads numeric step and steps")
        self.assertEqual(lanes["T-12236"]["stage"], "building")
        self.assertIn("started", lanes["T-12236"], "the lanes view sorts by started")
        self.assertEqual(lanes["T-12200"]["train"]["id"], "train-7", "a lane in a train names it")
        self.assertEqual(box["tasks"], {"active": 2, "queued": 9, "blocked": 1, "done_today": 14},
                         "the tasks view reads status counts")
        self.assertEqual([(t["id"], t["state"], t["round"], t["gates"]) for t in box["trains"]],
                         [("train-7", "running", 2, {"done": 1, "total": 3})], "the trains view reads state, round, gates")

        status, _, raw = self.call("GET", "/api/v1/orgs/%s/usage" % self.acme, token=self.acme_token)
        self.assertEqual(status, 200, raw)
        rows = self.json_of(raw)["usage"]
        self.assertEqual([(r["project"], r["provider"], r["account"], r["tokens_in"], r["tokens_out"], r["cost_usd"],
                           r["rows"]) for r in rows],
                         [("sampo", "anthropic", "work", 1200, 340, 0.42, 1)], "the costs view reads the usage rows")
        self.assertNotIn("model", rows[0])
        status, _, raw = self.call("GET", "/api/v1/orgs/%s/usage?models=1" % self.acme, token=self.acme_token)
        self.assertEqual(status, 200, raw)
        self.assertEqual(self.json_of(raw)["usage"], [dict(rows[0], model="opus")])
        status, _, _ = self.call("GET", "/api/v1/orgs/%s/usage?models=1" % self.beta, token=self.acme_token)
        self.assertEqual(status, 403)

    def box(self, name):
        status, _, raw = self.call("GET", "/api/v1/orgs/%s/machines" % self.acme, token=self.acme_token)
        self.assertEqual(status, 200, raw)
        return {m["name"]: m for m in self.json_of(raw)["machines"]}[name]

    def test_the_live_map_draws_a_machines_report_sessions_queue_tests_gates_and_spend(self):
        """T-11208: the map route folded only the recorded lane events, so on a real hub every machine was a grey id with no
        load, and no session, queue, test class, train or cost ever showed."""
        from html import unescape
        hub = Machines(self.store)
        got = hub.enroll(hub.issue_enrollment(self.acme), "box-map")
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        report = {
            "sessions": [{"id": "sess-77", "task": "T-5", "model": "opus"}], "tasks": {"active": 1, "queued": 41},
            "lanes": [{"task": "T-5", "stage": "review", "project": "sampo"}], "trains": [{"id": "sampo-17", "state": "running"}],
            "usage": [{"id": "u1", "project": "sampo", "provider": "anthropic", "tokens_in": 1, "tokens_out": 1, "cost_usd": 3.5,
                       "at": now}, {"id": "u0", "project": "sampo", "provider": "anthropic", "tokens_in": 1, "tokens_out": 1,
                                    "cost_usd": 900, "at": "2026-01-01T00:00:00Z"}],
            "queue": [{"id": "T-5860", "title": "next"}], "load": {"cpu": 97, "mem": 61, "disk": 40}, "allowance": {"used": 28.0},
            "tests": {"slots": 16, "used": 4, "private": 1, "running": [{"class": "test_calc.Adds", "on": "here"},
                                                                       {"class": "test_calc.Subtracts", "on": "node1"}]},
            "gates": [{"train": "sampo-9", "gate": "affected", "result": "fail"}]}
        status, _, raw = self.call("POST", "/api/v1/machines/%s/report" % got["machine_id"], token=got["token"], body=report)
        self.assertEqual(status, 200, raw)

        def sheet(query=""):
            status, headers, raw = self.call("GET", "/api/v1/orgs/%s/map.svg%s" % (self.acme, query), token=self.acme_token)
            self.assertEqual(status, 200, raw)
            return unescape(raw.decode("utf-8"))
        org = sheet()
        for words in ("box-map", "sess-77", "T-5860", "41 queued", "Adds", "Subtracts", "node1", "3 running",
                      "4 of 16 local test slots in use", "sampo-9/affected", "sampo-17/running", "3.50 usd", "1 in review"):
            self.assertIn(words, org)
        self.assertNotIn("903.50", org, "the spend is the last day's")
        box = sheet("?zoom=machine&focus=" + got["machine_id"])
        for words in ("test slots", "USAGE", "Subtracts", "T-5860", "97%"):
            self.assertIn(words, box)
        with self.store.tx() as db:  # it falls silent: its last report no longer reads as now
            db.execute("UPDATE machines SET last_seen = last_seen - 1000")
        org = sheet()
        self.assertIn("box-map", org)
        for gone in ("T-5860", "Adds", "sess-77"):
            self.assertNotIn(gone, org)

    def test_the_overview_feeds_come_back_and_a_malformed_one_is_dropped_not_refused(self):
        """T-13761: the looks' Overview panels read what landed in 24 h, today's spend against the day's cap, the weekly
        allowance, the task in focus, the guard's last hour and the queue's next tasks. A report carries them; the machines
        route gives each back at the top; one that is not its shape is left out and the rest of the report still stands."""
        enroll_token = Machines(self.store).issue_enrollment(self.acme)
        status, _, raw = self.call("POST", "/api/v1/enroll", body={"enrollment_token": enroll_token, "name": "box-feeds"})
        self.assertEqual(status, 200, raw)
        enrolled = self.json_of(raw)
        feeds = {
            "landed": {"window_h": 24, "lanes": 3, "trains": 1, "left_out": 2, "min_per_lane": 403,
                       "landings": [{"at": "2026-12-14T05:11:49Z", "tasks": ["T-1", "T-2"]},
                                    {"at": "2026-12-14T06:27:53Z", "tasks": ["T-3"]}]},
            "spend_day": {"day": "2026-12-14", "usd": 40.25, "cap": 100.0, "pooled": 2, "hourly": [0.66, 2.35, 1.5]},
            "allowance": {"used": 28.0, "gone": 0.088, "projected": 319.8, "resets_at": "2026-12-19T15:00:00Z",
                          "full_at": "2026-12-15T05:07:50Z", "read_at": "2026-12-14T07:23:02Z", "series": [0, 1, 2, 28]},
            "focus": {"project": "sampo", "id": "T-12034", "title": "Trunk self docs", "type": "FIX", "tier": "S",
                      "stage": "closing", "steps_done": 1, "steps_total": 1, "step_text": None, "criteria_done": 1,
                      "criteria_total": 1, "criteria": [{"text": "the doctor's module check passes", "ok": True}]},
            "guard": {"window_s": 3600, "allowed": 1259, "refused": 17, "rules": [{"rule": "brief:path-py", "n": 5}]},
            "queue": [{"id": "T-5860", "title": "Headless confinement", "type": "SECURITY", "tier": "M",
                       "status": "active", "step": "1/1", "stage": "verifying", "project": "sampo"}],
        }
        snapshot = {"sessions": [], "lanes": [], "tasks": {"active": 1}, "trains": [], "usage": [], **feeds}
        status, _, raw = self.call("POST", "/api/v1/machines/%s/report" % enrolled["machine_id"], token=enrolled["token"],
                                   body=snapshot)
        self.assertEqual(status, 200, raw)
        box = self.box("box-feeds")
        for name, value in feeds.items():
            self.assertEqual(box[name], value, name)

        bad = dict(snapshot, landed=[1, 2], focus={"title": "x" * 5000}, guard={"rules": [[[[[1]]]]]},
                   allowance={"used": "\x00"}, queue={"id": "T-1"})
        status, _, raw = self.call("POST", "/api/v1/machines/%s/report" % enrolled["machine_id"], token=enrolled["token"],
                                   body=bad)
        self.assertEqual(status, 200, "a malformed feed is dropped, never a refused report: %s" % raw)
        box = self.box("box-feeds")
        for name in ("landed", "focus", "allowance", "queue"):
            self.assertIsNone(box[name], name)
        self.assertEqual(box["guard"], {"rules": []}, "a row that is not its shape goes, and the rest of its feed stays")
        dropped = box["dropped"]
        self.assertEqual((dropped["fields"], dropped["rows"]), (5, 1))
        self.assertEqual(set(dropped["names"]), {"landed", "focus.title", "focus", "guard.rules", "allowance.used", "queue"})
        self.assertEqual(box["spend_day"], feeds["spend_day"], "a well-formed feed beside them still stands")
        self.assertEqual(box["tasks"], {"active": 1})

        huge = dict(snapshot, landed=dict(feeds["landed"], lanes=10 ** 400))  # a float() of it overflows
        status, _, raw = self.call("POST", "/api/v1/machines/%s/report" % enrolled["machine_id"], token=enrolled["token"],
                                   body=huge)
        self.assertEqual(status, 200, "a 400-digit number is a dropped field, not a failed report: %s" % raw)
        landed = dict(feeds["landed"])
        del landed["lanes"]
        self.assertEqual(self.box("box-feeds")["landed"], landed)


class HostHeader(HubCase):
    """B14 (T-13537 audit): `Host: evil.example` answered 200, so a page that a rebinding DNS name points at this
    loopback hub could read it. A loopback hub answers only its own names; an allowed_hosts setting adds more."""

    def test_a_foreign_host_name_is_refused_on_every_route_and_a_loopback_one_is_served(self):
        for path in ("/", "/api/v1/health", "/api/v1/session"):
            for host in ("evil.example", "evil.example:%d" % self.port, "127.0.0.1.evil.example", "localhost.evil.example"):
                status, _, raw = self.call("GET", path, headers={"Host": host})
                self.assertEqual(status, 421, (path, host))
                self.assertEqual(self.json_of(raw)["error"]["code"], "misdirected", (path, host))
            for host in ("127.0.0.1:%d" % self.port, "localhost:%d" % self.port, "LOCALHOST", "[::1]:%d" % self.port):
                self.assertIn(self.call("GET", path, headers={"Host": host})[0], (200, 401), (path, host))
        status, _, _ = self.call("POST", "/api/v1/enroll", headers={"Host": "evil.example"}, body={})
        self.assertEqual(status, 421)

    def test_a_refused_host_writes_no_audit_row(self):
        before = self.store.query("SELECT COUNT(*) FROM audit")[0][0]
        self.call("POST", "/api/v1/orgs/%s/tokens" % self.acme, token=self.acme_token, headers={"Host": "evil.example"},
                  body={})
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit")[0][0], before)

    def test_allowed_hosts_add_names_and_a_non_loopback_bind_without_the_setting_checks_nothing(self):
        srv = api.make_server(self.store, authn.authenticate, modules=serve.MODULES, host="127.0.0.1", port=0,
                              root=self.tmp, allowed_hosts=["Factory.Example"])
        self.addCleanup(srv.server_close)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        port = srv.server_address[1]

        def get(host):
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=WAIT)
            conn.request("GET", "/api/v1/health", headers={"Host": host})
            r = conn.getresponse()
            r.read()
            conn.close()
            return r.status
        self.assertEqual(get("factory.example:8080"), 200)
        self.assertEqual(get("127.0.0.1"), 200)  # the loopback names stay
        self.assertEqual(get("evil.example"), 421)
        open_srv = api.make_server(self.store, authn.authenticate, modules=serve.MODULES, host="0.0.0.0", port=0,
                                   trusted_proxy="127.0.0.0/8", root=self.tmp)
        self.addCleanup(open_srv.server_close)
        self.assertIsNone(open_srv.allowed_hosts)  # behind a proxy the name is the proxy's; the operator lists them

    def test_host_names_are_compared_by_name_not_prefix_or_port(self):
        from sampo.factory import api as fapi
        names = fapi.host_names(["Factory.Example.", "[::1]", "10.0.0.5:8080"])
        self.assertEqual(names, {"factory.example", "::1", "10.0.0.5"})
        for ok in ("factory.example", "FACTORY.example:1", "[::1]:80", "10.0.0.5"):
            self.assertIn(fapi.host_of(ok), names, ok)
        for bad in ("factory.example.evil", "evil.com#@factory.example", "a b", "", "[::1", "factory.example:x"):
            self.assertNotIn(fapi.host_of(bad), names, bad)


class MachineRoutesWriteNoDenials(HubCase):
    """B10 (T-13537 audit): every machine report wrote an authz.denied row (23,488 in 3.7 days): the hub tried the
    machine's own token as an authz token before the anonymous route ran. A route declared anonymous checks its own
    token, so it must not be authenticated twice."""

    def denials(self):
        return self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'authz.denied'")[0][0]

    def test_enrolling_and_reporting_add_no_authz_denied_row(self):
        before = self.denials()
        enroll_token = Machines(self.store).issue_enrollment(self.acme)
        status, _, raw = self.call("POST", "/api/v1/enroll", body={"enrollment_token": enroll_token, "name": "box-q"})
        self.assertEqual(status, 200, raw)
        got = self.json_of(raw)
        for _ in range(3):
            status, _, raw = self.call("POST", "/api/v1/machines/%s/report" % got["machine_id"], token=got["token"],
                                       body={"sessions": [], "lanes": [], "tasks": {}})
            self.assertEqual(status, 200, raw)
        self.assertEqual(self.denials(), before)

    def test_a_flood_from_the_proxys_address_takes_no_machines_turn(self):  # guard3-edges: behind a proxy all share its address
        from sampo.factory import security
        hub = Machines(self.store)
        box, other = (hub.enroll(hub.issue_enrollment(self.acme), name) for name in ("box-r", "box-s"))
        self.assertEqual(self.srv.challenge_limit.limit, 2400, "600 machines behind one address ask 4 times a minute each")
        self.srv.anonymous_limit, self.srv.challenge_limit = security.RateLimiter(3, 60), security.RateLimiter(3, 60)

        def report(m, token=None):
            return self.call("POST", "/api/v1/machines/%s/report" % m["machine_id"], token=token or m["token"], body={"tasks": {}})[0]

        def challenge(mid):
            return self.call("POST", "/api/v1/machines/%s/challenge" % mid, body={"nonce": "n" * 16})[0]
        made_up = {"machine_id": "nosuchmachin", "token": "junk"}
        self.assertEqual([report(made_up), report(box, "stolen-guess"), report(made_up), report(made_up)], [401, 401, 401, 429],
                         "a made-up id, or a known one with a wrong token, is counted on the address")
        self.assertEqual([report(box), report(box), report(box), report(box)], [200, 200, 200, 429], "a machine has its own budget")
        self.assertEqual(report(other), 200, "and takes nothing from another")
        self.assertEqual(self.call("POST", "/api/v1/machines/%s/inbox" % other["machine_id"], token=other["token"], body={})[0], 200,
                         "its inbox is its own turn too")
        # a challenge names a machine and proves nothing, so whoever knows the id could spend a budget of the machine's own
        self.assertEqual([challenge(m) for m in (box["machine_id"], "another", box["machine_id"], box["machine_id"])], [200, 401, 200, 429],
                         "challenges are the address's, apart from its other requests")
        self.assertEqual(self.call("POST", "/api/v1/machines/%s/challenge" % box["machine_id"], body={"nonce": "n" * 16},
                                   headers={"X-Forwarded-For": "192.0.2.8"})[0], 200, "so a stranger's flood keeps no machine offline")
        self.assertEqual(self.call("POST", "/api/v1/enroll", body={"enrollment_token": "x", "name": "y"})[0], 429)
        hub.revoke(self.acme, other["machine_id"])
        self.assertEqual(report(other), 429, "a revoked machine is a stranger again")

    def test_absent_and_null_reports_keep_the_last_snapshot(self):
        hub = Machines(self.store)
        got = hub.enroll(hub.issue_enrollment(self.acme), "reporter")
        mid, token = got["machine_id"], got["token"]
        path = "/api/v1/machines/%s/report" % mid
        hub.report(token, mid, {"tasks": {"open": 3}})

        def state():
            return self.store.query("SELECT report, last_seen FROM machines WHERE id = ?", (mid,))
        original = state()
        for payload in (None, b"null", b"  "):
            with self.subTest(payload=payload):
                conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=WAIT)
                try:
                    conn.request("POST", path, body=payload, headers={"Authorization": "Bearer " + token,
                                                                    "Content-Type": "application/json"})
                    reply = conn.getresponse()
                    self.assertEqual(reply.status, 400, reply.read())
                finally:
                    conn.close()
                self.assertEqual(state(), original)
        self.assertEqual(self.call("POST", path, token="wrong", body=None)[0], 401)
        self.assertEqual(self.call("POST", path, token=token, body={})[0], 200)
        self.assertNotEqual(state()[0][0], original[0][0])

    def test_the_hub_answers_a_challenge_with_the_proof_of_the_machines_token_and_writes_nothing(self):
        """T-12748: the agent's identity check against the real hub: the proof matches what the agent computes from its
        token, the request needs no token, an unknown machine is a 401 and a short nonce a 400; no row is written."""
        from sampo.factory import machines
        enroll_token = Machines(self.store).issue_enrollment(self.acme)
        status, _, raw = self.call("POST", "/api/v1/enroll", body={"enrollment_token": enroll_token, "name": "box-p"})
        got = self.json_of(raw)
        before = self.store.query("SELECT COUNT(*) FROM audit")[0][0]
        nonce = "n" * 32
        status, _, raw = self.call("POST", "/api/v1/machines/%s/challenge" % got["machine_id"], body={"nonce": nonce})
        self.assertEqual(status, 200, raw)
        self.assertEqual(self.json_of(raw)["proof"], machines.proof(got["token"], got["machine_id"], nonce))
        self.assertNotEqual(self.json_of(raw)["proof"], machines.proof("another-token", got["machine_id"], nonce))
        self.assertEqual(self.call("POST", "/api/v1/machines/m-nobody/challenge", body={"nonce": nonce})[0], 401)
        self.assertEqual(self.call("POST", "/api/v1/machines/%s/challenge" % got["machine_id"], body={"nonce": "x"})[0], 400)
        self.assertEqual(self.call("POST", "/api/v1/machines/%s/challenge" % got["machine_id"], body={})[0], 400)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit")[0][0], before)

    def test_a_write_to_a_path_no_route_has_adds_no_denial_row(self):
        """T-13551 (found serving the hub from this lane): the agent's collab hook posted the machine's inbox every tick
        while this hub mounted no inbox route, so each tick answered 404 after writing an authz.denied row for the machine
        token. A 404 has no actor to refuse: nothing is authenticated or audited for a path no route matches. (The inbox
        is mounted now, T-14163; the path here is one no route has.)"""
        before = self.denials()
        for token in (None, "mtok-not-an-authz-token", "short.wrong"):  # no token, a machine's, and a mis-shaped one
            status, _, _ = self.call("POST", "/api/v1/machines/m-x/no-such-route", token=token, body={"after": 0})
            self.assertEqual(status, 404, token)
        self.assertEqual(self.denials(), before)
        # a token shaped like an authz token is still tried and its refusal recorded, so a real actor's probe is seen
        self.assertEqual(self.call("POST", "/api/v1/machines/m-x/no-such-route", token="aaaaaaaaaaaa.wrong", body={})[0], 404)
        self.assertEqual(self.denials(), before + 1)

    def test_a_wrong_token_on_a_scoped_write_is_still_audited_and_a_wrong_machine_token_is_refused(self):
        before = self.denials()
        status, _, _ = self.call("POST", "/api/v1/orgs/%s/tokens" % self.acme, token="aaaaaaaaaaaa.wrong", body={})
        self.assertEqual(status, 401)
        self.assertEqual(self.denials(), before + 1)  # an anonymous write to a scoped route is still recorded as a denial
        status, _, _ = self.call("POST", "/api/v1/machines/%s/report" % "m-none", token="aaaaaaaaaaaa.wrong", body={})
        self.assertIn(status, (401, 403))


class ViewsReadTheReport(ForemanTestCase):
    """T-12236: the Factory's views (plugin/web/factory/views.js) read the fields a live report carries, the fields the
    snapshot test posts. A view that stops reading one shows no live row for it, and the browser test (ServedShot) needs a
    headless Chromium, so this pins the read in the source."""

    def test_the_views_read_the_sessions_tasks_lanes_trains_and_usage_of_the_report(self):
        with open(os.path.join(REPO, "plugin", "web", "factory", "views.js"), encoding="utf-8") as f:
            views = f.read()
        for read in ('rowsOf(m, "sessions")', "m.tasks?.[key]", 'rowsOf(m, "lanes")', "l.train.id", 'list(j, "usage")', 'norm(r.model)'):
            self.assertIn(read, views, "the Factory's views do not read %s" % read)


class UiPathsAreServed(ForemanTestCase):
    """T-13537: every /api path the Factory's page calls is a route the hub serves (serve.MODULES' table). A template's
    ${...} stands for one id; one glued to a word (tree${n}) is optional, so both its forms are checked."""

    TEMPLATE = re.compile(r"`(/api/v1/[^`]*)`")
    QUOTED = re.compile(r'"(/api/v1/[^"]*)"')
    BASE = re.compile(r'(?:\bbase|"/api/v1/orgs/"\s*\+\s*encodeURIComponent\([^)]*\))\s*\+\s*"(/[^"]*)"')
    GLUED = re.compile(r"(?<=[a-z])\$\{[^}]*\}")
    DYN = re.compile(r"\$\{[^}]*\}")

    def paths_of(self, source):
        found = [m for m in self.TEMPLATE.findall(source)] + [m for m in self.QUOTED.findall(source)]
        found += ["/api/v1/orgs/x" + s for s in self.BASE.findall(source)]  # base + "/requests": the org prefix
        # a prefix joined to an id with +, such as "/api/v1/orgs/" + encodeURIComponent(org), is no path of its own
        return [p for tpl in found if not tpl.endswith("/") for p in self.forms(tpl)]

    def forms(self, tpl):
        s = self.DYN.sub("x", self.GLUED.sub("\x00", tpl))
        return [s.replace("\x00", ""), s.replace("\x00", "/x")]

    CALL = re.compile(r"\b(?:api|request|read|fetch|everyMachine)\(")  # the last takes the call to make, then the path
    NAMED = re.compile(r'(\w+): (?:\w+|\([\w, ]*\)) => (`/api/v1/[^`]*`|"/api/v1/[^"]*")')  # an entry of PATHS or API
    CONST = re.compile(r'\bconst (\w+) = ((?:"/api/v1/|\w+ \+ "/)[^;]*);')
    METHOD = re.compile(r'\bmethod: "([A-Z]+)"')

    @staticmethod
    def args_at(source, i):
        """The argument texts of the call whose bracket opens just before source[i], split at its own commas."""
        out, depth, quote, start = [], 0, "", i
        while i < len(source):
            ch = source[i]
            if quote:
                i += ch == "\\"
                quote = "" if ch == quote else quote
            elif ch in "\"'`":
                quote = ch
            elif ch in "([{":
                depth += 1
            elif ch in ")]}" and depth:
                depth -= 1
            elif ch == ")" or (ch == "," and not depth):
                out.append(source[start:i].strip())
                if ch == ")":
                    return out
                start = i + 1
            i += 1
        return out

    def calls_of(self, source):
        """(method, path) of each call the source makes on a path it spells here; GET where the call names no method."""
        named, const = dict(self.NAMED.findall(source)), dict(self.CONST.findall(source))

        def path(expr):
            if m := re.match(r"(?:PATHS|API)\.(\w+)\(", expr):
                return named.get(m[1], "").strip("`\"")
            if expr[:1] == "`":
                return expr.strip("`")
            return "".join(t[1:-1] if t[:1] == '"' else path(const[t]) if t in const else "x" for t in expr.split(" + "))
        out = []
        for m in self.CALL.finditer(source):
            args = self.args_at(source, m.end())[m[0].startswith("everyMachine"):]
            verb = args.pop(0).strip('"') if re.fullmatch(r'"[A-Z]+"', args[0] if args else "") else None
            tpl = path(args[0]) if args else ""
            if tpl.startswith("/api/v1/"):
                said = self.METHOD.search(" ".join(args[1:]))
                out += [(verb or (said[1] if said else "GET"), p) for p in self.forms(tpl)]
        for expr in re.findall(r'\bhref: ("/api/v1/[^,\n]*),', source):  # T-11208: a link the browser opens is a GET
            out += [("GET", p) for p in self.forms(path(expr))]
        return out

    def test_ui_paths_are_served_routes(self):
        from sampo.factory import api
        table = api.route_table(serve.MODULES)

        def unserved(calls):
            return [(m, p) for m, p in calls if not any(r.method == m and r.match(p) is not None for r in table)]
        checked, seen = set(), {}
        for name in ("views.js", "console.js", "factory.js", "settings.js"):
            with open(os.path.join(REPO, "plugin", "web", "factory", name), encoding="utf-8") as f:
                source = f.read()
            seen[name] = self.calls_of(source)
            self.assertEqual(unserved(seen[name]), [], name + " makes calls the hub does not serve")
            paths = set(self.paths_of(source))
            self.assertEqual(paths - {p for _, p in seen[name]}, set(), name + ": a path whose call was not read")
            checked |= paths
        self.assertGreater(len(checked), 15, "the page's paths were not found: %s" % sorted(checked))
        for call in (("GET", "/api/v1/orgs/x/map"), ("PUT", "/api/v1/orgs/x/config"),("POST", "/api/v1/orgs/x/requests"), ("DELETE", "/api/v1/session"),
                     ("POST", "/api/v1/orgs/x/deployments/x/rollback"), ("GET", "/api/v1/orgs/x/tree/x")):
            self.assertIn(call, [c for calls in seen.values() for c in calls], "a call was read with the wrong method")
        # a page that posts to a route served for GET only, in each way the page writes a call
        for wrong in ('const PATHS = {usage: org => `/api/v1/orgs/${enc(org)}/usage`}; api("POST", PATHS.usage(org), {});',
                      'const base = "/api/v1/orgs/" + encodeURIComponent(o); ctx.api(base + "/usage", {body, method: "POST"});'):
            self.assertEqual(set(unserved(self.calls_of(wrong))), {("POST", "/api/v1/orgs/x/usage")}, wrong)


class SlowWorkHoldsNoLock(HubCase):
    """The second Factory reading: an authenticated write ran whole inside the store's one lock, so one org's admin who
    probed a slow provider (5 s) made every other org wait."""

    def setUp(self):
        super().setUp()
        from sampo.factory import providers, security
        self.pv = providers
        limit = mock.patch.object(providers, "_outbound", security.RateLimiter(4, 60))
        limit.start()
        self.addCleanup(limit.stop)
        self.providers = "/api/v1/orgs/%s/providers" % self.acme

    def add(self, name="local", base="http://127.0.0.1:9"):
        return self.call("POST", self.providers, token=self.acme_token, body={"kind": "ollama", "name": name, "base_url": base})

    def while_it_waits(self, what, answer, call):
        """`call` runs with providers.<what> held up; Beta's write must be answered meanwhile. Returns call's answer."""
        asked, go = threading.Event(), threading.Event()

        def slow(*a, **kw):
            asked.set()
            self.assertTrue(go.wait(WAIT))
            return answer
        out = []
        with mock.patch.object(self.pv, what, side_effect=slow):
            t = threading.Thread(target=lambda: out.append(call()), daemon=True)
            t.start()
            try:
                self.assertTrue(asked.wait(WAIT))
                self.assertEqual(self.store._depth, 0, "no transaction is open while it waits")
                status = self.call("POST", "/api/v1/orgs/%s/teams" % self.beta, token=self.beta_token, body={"name": "t-" + what})[0]
                self.assertEqual((status, t.is_alive()), (201, True), "another org writes while this one waits")
            finally:
                go.set()
                t.join(WAIT)
        return out[0]

    def test_a_probe_and_a_name_lookup_make_no_other_org_wait(self):
        status, _, raw = self.while_it_waits("_resolve", ("ok", ["127.0.0.1"]), self.add)
        self.assertEqual(status, 201, raw)
        pid = self.json_of(raw)["id"]
        probe = lambda: self.call("POST", "%s/%s/probe" % (self.providers, pid), token=self.acme_token, body={})  # noqa: E731
        status, _, raw = self.while_it_waits("_get_status", 200, probe)
        self.assertEqual((status, self.json_of(raw)["ok"]), (200, True), raw)
        rows = [r[0] for r in self.store.query("SELECT action FROM audit WHERE action LIKE 'provider.%' OR action = 'http.post' ORDER BY seq")]
        self.assertEqual([r for r in rows if r != "http.post"], ["provider.create", "provider.probe"])
        self.assertEqual(rows.count("http.post"), 4, "each write still has its row")

        def gone():
            with mock.patch.object(self.pv, "_get_status", side_effect=lambda *a: self.store.query("DELETE FROM providers") or 200):
                return probe()
        self.assertEqual(gone()[0], 404, "deleted while it was asked")
        self.assertEqual(self.add("b")[0], 201)
        self.assertEqual(self.json_of(self.add("c")[2])["error"]["code"], "rate_limited", "an org's lookups and probes are counted")

    def test_a_token_that_ends_during_the_lookup_adds_no_provider(self):
        def ended(host, on_end=None):
            with self.store.tx() as db:
                db.execute("UPDATE tokens SET revoked = 1")
            return "ok", ["127.0.0.1"]
        with mock.patch.object(self.pv, "_resolve", side_effect=ended):
            self.assertEqual(self.add()[0], 403)
        self.assertEqual(self.pv.list_for_org(self.store, self.acme), [])


class DeploysAndProviders(HubCase):
    def test_providers_answer_for_the_org(self):
        status, _, raw = self.call("GET", "/api/v1/orgs/%s/providers" % self.acme, token=self.acme_token)
        self.assertEqual(status, 200, raw)
        self.assertIn("providers", self.json_of(raw))

    def test_environments_and_deployments_answer_for_the_org(self):
        with self.store.tx() as db:
            db.execute("INSERT INTO environments (org, project, name, target_kind, target_ref) "
                       "VALUES (?, 'Factory', 'prod', 'docker', 'sampo-factory')", (self.acme,))
        status, _, raw = self.call("GET", "/api/v1/orgs/%s/environments" % self.acme, token=self.acme_token)
        self.assertEqual(status, 200, raw)
        envs = self.json_of(raw)["environments"]
        self.assertEqual([(e["project"], e["name"]) for e in envs], [("Factory", "prod")])
        status, _, raw = self.call("GET", "/api/v1/orgs/%s/deployments" % self.acme, token=self.acme_token)
        self.assertEqual((status, self.json_of(raw)), (200, {"deployments": []}), raw)

    def test_project_downgrade_applies_to_existing_deployments_and_future_deploys(self):
        org = f"/api/v1/orgs/{self.acme}"
        member = self.add_member("Pat", "maintainer")
        token = self.issue(self.acme_token, member)
        status, _, raw = self.call("POST", org + "/projects", token=self.acme_token, body={"name": "Factory"})
        self.assertEqual(status, 201, raw)
        project = self.json_of(raw)["id"]
        with self.store.tx() as db:
            db.execute("INSERT INTO environments (org, project, name, target_kind, target_ref) "
                       "VALUES (?, 'Factory', 'prod', 'docker', 'fixture')", (self.acme,))
            db.execute("INSERT INTO deployments (id, org, project, env, ref, status) "
                       "VALUES ('example', ?, 'Factory', 'prod', 'v1', 'live')", (self.acme,))
        path = org + "/deployments"
        requests = [(path, {"project": "Factory", "env": "prod", "ref": "v2"}), (path + "/example/rollback", {})]
        for route, body in requests:
            status, _, raw = self.call("POST", route, token=token, body=body)
            self.assertEqual(status, 503, raw)  # authorized, no runner in this fixture
        status, _, raw = self.call("PUT", org + f"/projects/{project}/roles/{member}", token=self.acme_token,
                                   body={"role": "viewer"})
        self.assertEqual(status, 200, raw)
        for route, body in requests:
            status, _, raw = self.call("POST", route, token=token, body=body)
            self.assertEqual(status, 403, raw)
            self.assertEqual(self.json_of(raw)["error"]["code"], "project_role")

    def test_an_owner_adds_an_environment_and_a_maintainer_or_an_unknown_project_is_refused(self):  # T-13537, audit B16
        org = f"/api/v1/orgs/{self.acme}"
        self.assertEqual(self.call("POST", org + "/projects", token=self.acme_token, body={"name": "Factory"})[0], 201)
        body = {"project": "Factory", "name": "prod", "target_kind": "docker", "target_ref": "factory-web"}
        maintainer = self.issue(self.acme_token, self.add_member("Pat", "maintainer"))
        self.assertEqual(self.call("POST", org + "/environments", token=maintainer, body=body)[0], 403)
        for wrong, code in ((dict(body, project="Nowhere"), 404), (dict(body, project=None), 400),
                            (dict(body, target_kind="ftp"), 400), (dict(body, target_ref="../etc"), 400), ([], 400)):
            self.assertEqual(self.call("POST", org + "/environments", token=self.acme_token, body=wrong)[0], code, wrong)
        self.assertEqual(self.json_of(self.call("GET", org + "/environments", token=self.acme_token)[2])["environments"], [])
        status, _, raw = self.call("POST", org + "/environments", token=self.acme_token, body=body)
        self.assertEqual(status, 201, raw)
        envs = self.json_of(self.call("GET", org + "/environments", token=self.acme_token)[2])["environments"]
        self.assertEqual([(e["project"], e["name"], e["target_kind"], e["target_ref"]) for e in envs],
                         [("Factory", "prod", "docker", "factory-web")])
        self.assertEqual(self.call("POST", org + "/environments", token=self.acme_token, body=body)[0], 400, "one of each name")
        status, _, raw = self.call("POST", org + "/deployments", token=self.acme_token,
                                   body={"project": "Factory", "env": "prod", "ref": "v1"})
        self.assertEqual((status, self.json_of(raw)["error"]["code"]), (503, "no_runner"), "the deploy finds it, then says why not")

    def test_a_project_named_as_another_ones_id_is_never_judged_as_one_and_written_as_the_other(self):
        org = f"/api/v1/orgs/{self.acme}"
        pat = self.add_member("Pat", "maintainer")
        token = self.issue(self.acme_token, pat)
        mine = self.json_of(self.call("POST", org + "/projects", token=self.acme_token, body={"name": "Mine"})[2])["id"]
        other = st.new_id()
        with self.store.tx() as db:  # as an older hub could store it: the other project's name is this one's id
            db.execute("INSERT INTO projects (id, org_id, name, created_at) VALUES (?, ?, ?, ?)", (other, self.acme, mine, st._now()))
            for project, role in ((mine, "owner"), (other, "viewer")):
                db.execute("INSERT INTO project_roles (project_id, member_id, role, granted_by, created_at) VALUES (?, ?, ?, ?, ?)",
                           (project, pat, role, self.acme_member, st._now()))
            db.execute("INSERT INTO environments (org, project, name, target_kind, target_ref) VALUES (?, ?, 'prod', 'docker', 'x')",
                       (self.acme, mine))
            db.execute("INSERT INTO deployments (id, org, project, env, ref, status) VALUES ('d1', ?, ?, 'prod', 'v1', 'live')",
                       (self.acme, mine))
        env = {"project": mine, "name": "new", "target_kind": "docker", "target_ref": "y"}
        for path, body in (("/environments", env), ("/deployments", {"project": mine, "env": "prod", "ref": "v2"})):
            for who in (token, self.acme_token):  # the org's owner too: which one is meant is not known
                status, _, raw = self.call("POST", org + path, token=who, body=body)
                self.assertEqual((status, self.json_of(raw)["error"]["code"]), (409, "ambiguous_project"), path)
        status, _, raw = self.call("POST", org + "/deployments/d1/rollback", token=token, body={})
        self.assertEqual((status, self.json_of(raw)["error"]["code"]), (403, "project_role"),
                         "a stored deployment names its project by name: the viewer's role on that one decides")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM environments")[0][0], 1, "nothing was written")
        status, _, raw = self.call("POST", org + "/environments", token=token, body=dict(env, project="Mine"))
        self.assertEqual(status, 201, raw)
        self.assertEqual(self.store.query("SELECT project FROM environments WHERE name = 'new'"), [("Mine",)])

    def test_a_projects_name_is_never_another_projects_id(self):
        org = f"/api/v1/orgs/{self.acme}/projects"
        one, two = (self.json_of(self.call("POST", org, token=self.acme_token, body={"name": n})[2])["id"] for n in ("One", "Two"))
        self.assertEqual(self.call("POST", org, token=self.acme_token, body={"name": one})[0], 409)
        self.assertEqual(self.call("PATCH", org + "/" + two, token=self.acme_token, body={"name": one})[0], 409)
        self.assertEqual(self.call("PATCH", org + "/" + two, token=self.acme_token, body={"name": "Three"})[0], 200)
        names = {n for (n,) in self.store.query("SELECT name FROM projects WHERE org_id = ?", (self.acme,))}
        self.assertEqual(names, {"One", "Three"})

    def test_a_deploy_without_a_runner_says_so_and_a_viewer_cannot_deploy(self):
        body = {"project": "Factory", "env": "prod", "ref": "v1"}
        status, _, raw = self.call("POST", "/api/v1/orgs/%s/deployments" % self.acme, token=self.acme_token, body=body)
        self.assertEqual(status, 503, raw)
        vi = self.add_member("Vi", "viewer")
        vi_token = self.issue(self.acme_token, vi)
        status, _, raw = self.call("POST", "/api/v1/orgs/%s/deployments" % self.acme, token=vi_token, body=body)
        self.assertEqual(status, 403, raw)


    def test_a_team_on_the_org_page_lists_the_members_added_to_it(self):
        team = st.new_id()
        with self.store.tx() as db:
            db.execute("INSERT INTO teams (id, org_id, name, created_at) VALUES (?, ?, 'Core', ?)",
                       (team, self.acme, st.now()))
            db.execute("INSERT INTO team_members (team_id, member_id, created_at) VALUES (?, ?, ?)",
                       (team, self.acme_member, st.now()))
        status, _, raw = self.call("GET", "/api/v1/orgs/%s" % self.acme, token=self.acme_token)
        self.assertEqual(status, 200, raw)
        self.assertEqual([(t["name"], [m["name"] for m in t["members"]]) for t in self.json_of(raw)["teams"]],
                         [("Core", ["Sam"])])


class ProjectRenameKeepsItsDeploys(HubCase):
    """Deploy rows name a project by its text, so a rename or delete must not leave them ungated (review of T-14282's
    orgs change: a viewer of a renamed project could deploy through the old name's rows)."""

    def setUp(self):
        super().setUp()
        self.org = "/api/v1/orgs/%s" % self.acme
        status, _, raw = self.call("POST", self.org + "/projects", token=self.acme_token, body={"name": "Factory"})
        self.assertEqual(status, 201, raw)
        self.project = self.json_of(raw)["id"]
        with self.store.tx() as db:
            db.execute("INSERT INTO environments (org, project, name, target_kind, target_ref) "
                       "VALUES (?, 'Factory', 'prod', 'docker', 'fixture')", (self.acme,))
            db.execute("INSERT INTO deployments (id, org, project, env, ref, status) "
                       "VALUES ('example', ?, 'Factory', 'prod', 'v1', 'live')", (self.acme,))
        self.pat = self.add_member("Pat", "maintainer")
        self.pat_token = self.issue(self.acme_token, self.pat)
        status, _, raw = self.call("PUT", self.org + "/projects/%s/roles/%s" % (self.project, self.pat),
                                   token=self.acme_token, body={"role": "viewer"})
        self.assertEqual(status, 200, raw)

    def deploy(self, project):
        return self.call("POST", self.org + "/deployments", token=self.pat_token,
                         body={"project": project, "env": "prod", "ref": "v2"})

    def test_a_rename_moves_the_deploy_rows_and_the_viewer_stays_refused(self):
        status, _, raw = self.call("PATCH", self.org + "/projects/%s" % self.project, token=self.acme_token,
                                   body={"name": "Factory2"})
        self.assertEqual(status, 200, raw)
        status, _, raw = self.deploy("Factory2")
        self.assertEqual((status, self.json_of(raw)["error"]["code"]), (403, "project_role"), raw)
        status, _, raw = self.deploy("Factory")  # the old name names nothing now: no environment, so no deploy
        self.assertNotEqual(status, 201, raw)
        with self.store.tx() as db:
            envs = db.execute("SELECT project FROM environments WHERE org = ?", (self.acme,)).fetchall()
            deps = db.execute("SELECT project FROM deployments WHERE org = ?", (self.acme,)).fetchall()
        self.assertEqual((envs, deps), ([("Factory2",)], [("Factory2",)]))

    def test_a_delete_waits_for_the_deploy_rows_that_name_the_project(self):
        status, _, raw = self.call("DELETE", self.org + "/projects/%s" % self.project, token=self.acme_token)
        self.assertEqual((status, self.json_of(raw)["error"]["code"]), (409, "in_use"), raw)
        with self.store.tx() as db:
            db.execute("DELETE FROM deployments WHERE org = ?", (self.acme,))
            db.execute("DELETE FROM environments WHERE org = ?", (self.acme,))
        status, _, raw = self.call("DELETE", self.org + "/projects/%s" % self.project, token=self.acme_token)
        self.assertEqual(status, 200, raw)

    def test_rows_that_name_no_project_refuse_the_deploy_with_404(self):
        with self.store.tx() as db:
            db.execute("INSERT INTO environments (org, project, name, target_kind, target_ref) "
                       "VALUES (?, 'Ghost', 'prod', 'docker', 'fixture')", (self.acme,))
        status, _, raw = self.call("POST", self.org + "/deployments", token=self.acme_token,
                                   body={"project": "Ghost", "env": "prod", "ref": "v1"})
        self.assertEqual(status, 404, raw)


class FirstSignIn(ForemanTestCase):
    def test_the_first_token_is_the_owners_and_the_second_is_refused(self):
        fresh = st.Store(os.path.join(tempfile.mkdtemp(prefix="factory-first-"), "factory.db"))
        self.addCleanup(fresh.close)
        web.ensure_schema(fresh)
        secret = authn.new_token(fresh, "Gamma", "Gia")
        self.assertRegex(secret, r"^[a-z2-7]{12}\.")
        self.assertEqual(fresh.query("SELECT role FROM members")[0][0], "owner")
        with self.assertRaises(ValueError) as later:
            authn.new_token(fresh, "Delta", "Dee")
        self.assertIn("already", str(later.exception))

    def test_the_first_token_needs_an_owner_member(self):
        fresh = st.Store(os.path.join(tempfile.mkdtemp(prefix="factory-first-"), "factory.db"))
        self.addCleanup(fresh.close)
        web.ensure_schema(fresh)
        seed_org(fresh, "Gamma", "Gia", role="member")
        with self.assertRaises(ValueError) as not_owner:
            authn.new_token(fresh, "Gamma", "Gia")
        self.assertIn("owner", str(not_owner.exception))


def stop(proc):
    """SIGTERM, the exit, and the closed pipes; returns the stderr text."""
    proc.send_signal(signal.SIGTERM)
    proc.wait(timeout=WAIT)
    err = proc.stderr.read()
    proc.stdout.close()
    proc.stderr.close()
    return err


def read_line_with(proc, pattern, deadline):
    """The first stdout line matching pattern, read within the deadline (the server's own print, not a sleep)."""
    buf = []
    while time.monotonic() < deadline:
        ready, _, _ = select.select([proc.stdout], [], [], 0.2)
        if ready:
            line = proc.stdout.readline()
            if not line:
                break
            buf.append(line)
            m = pattern.search(line)
            if m:
                return m, buf
    return None, buf


class EndToEnd(ForemanTestCase):
    """`sampo factory serve` as a subprocess on a free port, `sampo factory token new` beside it, the page and the API
    over a real socket, then SIGTERM and a restart on the same folder with the same token."""

    def run_sampo(self, *args):
        return subprocess.run([sys.executable, SAMPO, "factory"] + list(args), capture_output=True, text=True,
                              timeout=WAIT, cwd=REPO)

    def test_serve_then_open_the_page_and_sign_in(self):
        data = tempfile.mkdtemp(prefix="factory-e2e-")
        self.addCleanup(shutil.rmtree, data, True)
        issued = self.run_sampo("token", "new", "--org", "Acme", "--member", "Sam", "--data", data)
        self.assertEqual(issued.returncode, 0, issued.stderr)
        token = TOKEN.search(issued.stdout).group(1)
        again = self.run_sampo("token", "new", "--org", "Acme", "--member", "Sam", "--data", data)
        self.assertEqual(again.returncode, 2, "a second first token is refused")
        proc = subprocess.Popen([sys.executable, SAMPO, "factory", "serve", "--port", "0", "--data", data],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=REPO)
        try:
            m, _ = read_line_with(proc, LISTENING, time.monotonic() + WAIT)
            self.assertIsNotNone(m, "serve never printed its URL")
            port = int(m.group(1))
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=WAIT)
            conn.request("GET", "/")
            r = conn.getresponse()
            page = r.read().decode("utf-8")
            self.assertEqual(r.status, 200)
            self.assertIn("script-src 'self' 'nonce-", r.getheader("Content-Security-Policy"))
            self.assertNotIn("unsafe-inline", r.getheader("Content-Security-Policy"))
            self.assertIn("sampo factory open", page)  # T-14776: the way in that needs no token
            self.assertIn("paste an API token", page)
            conn.close()

            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=WAIT)
            conn.request("POST", "/api/v1/session", body=b"{}", headers={"Authorization": "Bearer " + token,
                                                                          "Content-Type": "application/json",
                                                                          "X-Requested-With": "sampo-factory"})
            r = conn.getresponse()
            r.read()
            self.assertEqual(r.status, 200)
            cookie = secret_of(r.getheader("Set-Cookie"))
            conn.close()

            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=WAIT)
            conn.request("GET", "/api/v1/me", headers={"Cookie": "sampo_factory=" + cookie})
            r = conn.getresponse()
            me = json.loads(r.read().decode("utf-8"))
            self.assertEqual(r.status, 200)
            self.assertEqual(me["member"]["name"], "Sam")
            org_id = me["orgs"][0]["id"]
            conn.close()

            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=WAIT)
            conn.request("GET", "/api/v1/orgs/%s/machines" % org_id, headers={"Authorization": "Bearer " + token})
            r = conn.getresponse()
            self.assertEqual((r.status, json.loads(r.read().decode("utf-8"))), (200, {"machines": [], "next": None}))
            conn.close()
        finally:
            err = stop(proc)
        self.assertEqual(proc.returncode, 0, err)

        # restart on the same folder: the same token still signs in (the token table is on disk)
        proc = subprocess.Popen([sys.executable, SAMPO, "factory", "serve", "--port", "0", "--data", data],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=REPO)
        try:
            m, _ = read_line_with(proc, LISTENING, time.monotonic() + WAIT)
            self.assertIsNotNone(m)
            conn = http.client.HTTPConnection("127.0.0.1", int(m.group(1)), timeout=WAIT)
            conn.request("GET", "/api/v1/me", headers={"Authorization": "Bearer " + token})
            r = conn.getresponse()
            self.assertEqual(r.status, 200)
            conn.close()
        finally:
            stop(proc)


@unittest.skipIf(os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("FOREMAN_CHROME") == "none",
                 "ServedShot runs in the required Chrome job")
class ServedShot(ForemanTestCase):
    """The overview after a real sign-in, shot to a temporary file (it needs a headless Chromium). A normal run never
    writes into the repo: a rewritten picture left every lane that ran it unclean, and an unclean lane is refused at
    merge. FACTORY_SHOTS=dir (or SAMPO_FACTORY_SHOTS) saves after-sign-in.png there. (shots/served.png is a sheet of shots/served.)"""

    def test_the_overview_after_sign_in(self):
        from helpers import headless_chrome
        from sampo import img, shot
        browser = headless_chrome()
        self.assertTrue(browser, "no headless Chromium runs here: the served screenshot needs one")
        tmp = tempfile.mkdtemp(prefix="factory-shot-")
        self.addCleanup(shutil.rmtree, tmp, True)
        store = st.Store(os.path.join(tmp, "factory.db"))
        self.addCleanup(store.close)
        web.ensure_schema(store)
        seed_org(store, "Acme", "Sam")
        token = authn.new_token(store, "Acme", "Sam")
        org = store.query("SELECT id FROM orgs")[0][0]
        now = time.time()

        def sess(i, p, pct, ago):
            return {"id": i, "project": p, "title": "session " + i, "seen": now - ago, "context_pct": pct, "model": "opus"}

        def lane(t, stage, step, ago, train=None):
            return {"task": t, "stage": stage, "step": step, "model": "sonnet", "started": now - ago, "train": train}

        def report(sessions, lanes, tasks):
            return json.dumps({"sessions": sessions, "lanes": lanes, "tasks": tasks, "os": "linux", "version": "1.9"})

        fleet = [
            ("box-a", 20, report([sess("a1", "sampo", 42, 8), sess("a2", "orbit", 77, 40)],
                                 [lane("T-11199", "building", "web routes", 900),
                                  lane("T-11100", "in train", "verify", 300,
                                       {"id": "train-7", "state": "running", "started": now - 300})],
                                 {"active": 3, "queued": 9, "blocked": 1, "done_today": 14})),
            ("box-b", 35, report([sess("b1", "tools", 18, 12)], [lane("T-11180", "review", "reviewer", 1500)],
                                 {"active": 1, "queued": 4, "blocked": 0, "done_today": 7})),
            ("box-c", 4000, report([], [], {"active": 0, "queued": 0, "blocked": 0, "done_today": 2})),
        ]
        with store.tx() as db:
            db.execute("INSERT INTO projects (id, org_id, name, created_at) VALUES ('p1', ?, 'Factory', ?)",
                       (org, st._now()))
            for i, (name, ago, rep) in enumerate(fleet):
                db.execute("INSERT INTO machines (id, org_id, name, token_hash, enrolled_at, expires_at, last_seen, presence, "
                           "report) VALUES (?, ?, ?, ?, ?, ?, ?, 'online', ?)",
                           ("m%d" % i, org, name, "h%d" % i, now, now + 9999, now - ago, rep))
        srv = api.make_server(store, authn.authenticate, modules=serve.MODULES, host="127.0.0.1", port=0, root=tmp)
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: (srv.shutdown(), srv.server_close(), thread.join(WAIT)))
        url = "http://127.0.0.1:%d/" % srv.server_address[1]
        b = shot.Browser(browser, (1280, 900), reduced=True)
        self.addCleanup(b.close)

        def wait_for(expression, what):
            end = time.monotonic() + WAIT
            while time.monotonic() < end:
                reply = b.call("Runtime.evaluate", b.sid, expression=expression, returnByValue=True)
                if "exceptionDetails" in reply:
                    self.fail(f"script failed while waiting for {what}")
                if reply["result"].get("value") is True:
                    return
                time.sleep(0.05)
            self.fail(f"timed out waiting for {what}")

        self.assertFalse(shot.load(b, url))
        wait_for("document.documentElement.dataset.auth === 'out'", "sign-in form")
        b.call("Runtime.evaluate", b.sid, expression="document.getElementById('token').value = %s; "
               "document.getElementById('signin-go').click()" % json.dumps(token))
        signed_in = "document.documentElement.dataset.auth === 'in' && !document.getElementById('app').hidden"
        wait_for(signed_in, "sign-in")
        # Discard the in-memory token. A fresh document must authenticate by cookie alone.
        self.assertFalse(shot.load(b, "about:blank"))
        self.assertFalse(shot.load(b, url))
        wait_for(signed_in + " && document.querySelector('#who b')?.textContent === 'Sam'", "Sam's overview after reload")
        # T-13761: the Overview is the picked look's page; the machines glance moved to the Organization view
        b.call("Runtime.evaluate", b.sid, expression="location.hash = '#/orgs/-/organization'")
        wait_for("Array.from(document.querySelectorAll('#machines-glance .g-name'), e => e.textContent)"
                 ".sort().join(',') === 'box-a,box-b,box-c'", "Sam's machines on the organization view")
        shot.fonts(b)
        data = b.png()
        self.assertGreater(shot.painted(img.decode(data)), 1000, "blank overview")
        out = os.environ.get("SAMPO_FACTORY_SHOTS") or os.environ.get("FACTORY_SHOTS")  # a Claude Code shell strips SAMPO_*
        os.makedirs(out or tmp, exist_ok=True)
        with open(os.path.join(out or tmp, "after-sign-in.png"), "wb") as f:
            self.assertEqual(f.write(data), len(data))


if __name__ == "__main__":
    unittest.main()
