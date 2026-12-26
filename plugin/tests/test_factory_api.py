"""Sampo Factory HTTP server (T-10507): the route table, error shapes, the X-Sampo-Api header, the 1 MiB body limit,
the audit on each write and the server-sent event stream with Last-Event-ID replay. Every test talks over a real
socket to a server on port 0.

Contract under test (the Design's interfaces, T-6407):
  api.make_server(store, authenticate=fn, modules=[...]) -> ThreadingHTTPServer on 127.0.0.1 (port 0 by default)
  authenticate(store, authorization_header) -> an actor, or None (missing or wrong token)
  actor: .member_id, .orgs (org ids), .can(scope, org_id=None)
  route module: routes() -> [(method, pattern, scope, handler)], handler(ctx, params, body) -> (status, json-able)
  ctx: .store, .actor, .audit(action, target, detail), .emit(event_type, data, org_id)
  errors: {"error": {"code": ..., "message": ...}} with 401 unauthorized, 403 scope_missing, 404 not_found,
          400 bad_request, 413 too_large, 405 method_not_allowed, 500 internal, 503 busy
  every response carries X-Sampo-Api: 1; a body over 1 MiB is refused with 413 before it is read
  events.emit(store, org_id, type, data) -> seq; GET /api/v1/events streams server-sent events, replays after
  Last-Event-ID and only shows the actor's orgs
"""
import contextlib
import http.client
import io
import json
import os
import shutil
import socket
import sqlite3
import sys
import tempfile
import threading
import time
import traceback
import types
import unittest
from unittest import mock

from helpers import ForemanTestCase, busy_factor  # noqa: F401  (puts plugin/lib on sys.path)

from sampo.factory import api, authn
from sampo.factory import events
from sampo.factory import orgs
from sampo.factory import store as st

MIB = 1024 * 1024


class FakeActor:
    def __init__(self, member_id, orgs, scopes):
        self.member_id = member_id
        self.orgs = set(orgs)
        self.scopes = set(scopes)

    def can(self, scope, org_id=None):
        return scope in self.scopes and (org_id is None or org_id in self.orgs)


# A stand-in for T-10506's authz.authenticate, which is not on this branch: these tokens map to actors the way the real
# check will. The 401 and 403 below therefore prove the server's refusal path (no actor gives 401; an actor that
# cannot(scope, org) gives 403), not token verification. Pinning the real check is the follow-up once T-10506 lands.
TOKENS = {
    "Bearer tok-owner-a": FakeActor("m-owner", ["a"], ["orgs:read", "orgs:write", "projects:write"]),
    "Bearer tok-reader-b": FakeActor("m-reader", ["b"], ["orgs:read"]),
    "Bearer tok-machine": FakeActor("m-machine", [], ["machines:report"]),
    "Bearer tok-writer-b": FakeActor("m-writer-b", ["b"], ["orgs:read", "orgs:write"]),
}


def authenticate(store, header):
    return TOKENS.get(header)


def _create(ctx, params, body):
    name = body["name"]
    ctx.audit("thing.create", params["org"] + "/" + name, {"name": name})
    ctx.emit("thing.created", {"name": name}, org_id=params["org"])
    return 201, {"name": name}


def _list(ctx, params, body):
    return 200, {"org": params["org"], "things": []}


def _quiet(ctx, params, body):
    # a write that never calls ctx.audit: the server still records the request
    return 200, {"ok": True}


def _widget(ctx, params, body):
    return 201, {"org": params["org_id"]}


def _broken(ctx, params, body):
    raise OSError("disk full")  # a handler's own I/O error: answered 500 and audited, never swallowed


class ThingModule:
    @staticmethod
    def routes():
        return [
            ("POST", "/api/v1/orgs/{org}/things", "orgs:write", _create),
            ("GET", "/api/v1/orgs/{org}/things", "orgs:read", _list),
            ("POST", "/api/v1/orgs/{org}/quiet", "orgs:write", _quiet),
            ("POST", "/api/v1/orgs/{org}/echo", "orgs:write", lambda ctx, params, body: (200, body)),
            ("POST", "/api/v1/orgs/{org_id}/widgets", "orgs:write", _widget),
            ("POST", "/api/v1/orgs/{org}/broken", "orgs:write", _broken),
        ]


class FactoryApi(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-api-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        self.srv = api.make_server(self.store, authenticate=authenticate, modules=[ThingModule])
        self.port = self.srv.server_address[1]
        api.serve_in_background(self.srv)
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def _conn(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        self.addCleanup(conn.close)
        return conn

    def request(self, method, path, body=None, token=None, headers=None):
        conn = self._conn()
        hdrs = dict(headers or {})
        if token:
            hdrs["Authorization"] = token
        raw = None
        if body is not None:
            raw = json.dumps(body).encode()
            hdrs.setdefault("Content-Type", "application/json")
        conn.request(method, path, body=raw, headers=hdrs)
        resp = conn.getresponse()
        data = resp.read()
        return resp.status, resp.getheader("X-Sampo-Api"), json.loads(data) if data else None, resp

    # --- health, errors and the header ---

    def test_health_answers_without_a_token(self):
        status, ver, body, _ = self.request("GET", "/api/v1/health")
        self.assertEqual(status, 200)
        self.assertEqual(body, {"ok": True, "api": 1})
        self.assertEqual(ver, "1")

    def test_missing_token_is_401_with_error_shape(self):
        status, ver, body, _ = self.request("GET", "/api/v1/orgs/a/things")
        self.assertEqual(status, 401)
        self.assertEqual(body["error"]["code"], "unauthorized")
        self.assertIsInstance(body["error"]["message"], str)
        self.assertEqual(ver, "1")

    def test_wrong_token_is_401(self):
        status, _, body, _ = self.request("GET", "/api/v1/orgs/a/things", token="Bearer nope")
        self.assertEqual(status, 401)
        self.assertEqual(body["error"]["code"], "unauthorized")

    def test_outside_org_scope_is_403_scope_missing(self):
        # the reader holds orgs:read for org b only
        status, ver, body, _ = self.request("GET", "/api/v1/orgs/a/things", token="Bearer tok-reader-b")
        self.assertEqual(status, 403)
        self.assertEqual(body, {"error": {"code": "scope_missing", "message": body["error"]["message"]}})
        self.assertEqual(ver, "1")

    def test_missing_scope_in_own_org_is_403(self):
        # the reader is in org b and reads org b, but may not write
        status, _, body, _ = self.request("POST", "/api/v1/orgs/b/things", body={"name": "x"},
                                          token="Bearer tok-reader-b")
        self.assertEqual(status, 403)
        self.assertEqual(body["error"]["code"], "scope_missing")

    def test_unknown_route_is_404_with_error_shape(self):
        status, ver, body, _ = self.request("GET", "/api/v1/nope", token="Bearer tok-owner-a")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"]["code"], "not_found")
        self.assertEqual(ver, "1")

    def test_x_sampo_api_header_on_every_response(self):
        cases = [
            ("GET", "/api/v1/health", None, None),
            ("GET", "/api/v1/orgs/a/things", None, None),
            ("GET", "/api/v1/orgs/a/things", None, "Bearer tok-owner-a"),
            ("GET", "/api/v1/orgs/a/things", None, "Bearer tok-reader-b"),
            ("GET", "/api/v1/nope", None, "Bearer tok-owner-a"),
            ("POST", "/api/v1/orgs/a/things", {"name": "t1"}, "Bearer tok-owner-a"),
            ("DELETE", "/api/v1/health", None, None),
            ("HEAD", "/api/v1/health", None, None),
            ("OPTIONS", "/api/v1/orgs/a/things", None, None),
            ("POST", "/api/v1/nope", {}, "Bearer tok-owner-a"),
            ("PUT", "/api/v1/orgs/a/things", {}, "Bearer tok-owner-a"),
            ("POST", "/api/v1/orgs/a/things", {"name": "t2"}, "Bearer tok-reader-b"),
        ]
        for method, path, body, token in cases:
            with self.subTest(method=method, path=path, token=token):
                _, ver, _, _ = self.request(method, path, body=body, token=token)
                self.assertEqual(ver, "1")

    def test_wrong_method_is_405_with_error_shape(self):
        status, ver, body, _ = self.request("DELETE", "/api/v1/health")
        self.assertEqual(status, 405)
        self.assertEqual(body["error"]["code"], "method_not_allowed")
        self.assertEqual(ver, "1")

    def test_a_body_naming_nan_or_infinity_is_a_bad_request(self):
        # T-12696 review: json reads NaN and Infinity by default, and a stored NaN is JSON no browser parses
        for raw in (b'{"x": NaN}', b"[Infinity]", b'{"x": -Infinity}', b'{"x": 1e999}', b'{"x": -1e999}'):
            with self.subTest(body=raw):
                conn = self._conn()
                conn.request("POST", "/api/v1/orgs/a/things", body=raw,
                             headers={"Authorization": "Bearer tok-owner-a", "Content-Type": "application/json"})
                resp = conn.getresponse()
                body = json.loads(resp.read())
                self.assertEqual(resp.status, 400)
                self.assertEqual(body["error"]["code"], "bad_request")
                conn.close()

    def test_last_event_id_must_be_an_int_in_range(self):
        # an out-of-range id is refused before the stream headers go out, not after
        # "²" passes str.isdigit() but int() rejects it: it must get our 400 message, not int()'s ValueError text
        for bad in ("abc", str(2 ** 63), "-1", "²", "9" * 5000):
            with self.subTest(last_event_id=bad[:20]):
                conn = self._conn()
                conn.request("GET", "/api/v1/events",
                             headers={"Authorization": "Bearer tok-owner-a", "Last-Event-ID": bad})
                resp = conn.getresponse()
                body = json.loads(resp.read())
                self.assertEqual(resp.status, 400)
                self.assertEqual(body["error"]["code"], "bad_request")
                self.assertEqual(body["error"]["message"], "Last-Event-ID must be an integer seq from 0 to 2**63-1")
                conn.close()

    def test_last_event_id_at_the_int64_maximum_is_accepted(self):
        # 2**63-1 is the largest seq the store can hold: a valid cursor, so the stream answers 200 and waits
        conn = self._conn()
        conn.request("GET", "/api/v1/events",
                     headers={"Authorization": "Bearer tok-owner-a", "Last-Event-ID": str(2 ** 63 - 1)})
        self.assertEqual(conn.getresponse().status, 200)

    def test_bad_json_is_400_with_error_shape(self):
        conn = self._conn()
        conn.request("POST", "/api/v1/orgs/a/things", body=b"{not json",
                     headers={"Authorization": "Bearer tok-owner-a", "Content-Type": "application/json"})
        resp = conn.getresponse()
        body = json.loads(resp.read())
        self.assertEqual(resp.status, 400)
        self.assertEqual(body["error"]["code"], "bad_request")

    # --- the body limit ---

    def test_body_over_1_mib_is_413_before_it_is_read(self):
        # headers only: the server must refuse on Content-Length alone
        conn = self._conn()
        conn.putrequest("POST", "/api/v1/orgs/a/things")
        conn.putheader("Authorization", "Bearer tok-owner-a")
        conn.putheader("Content-Type", "application/json")
        conn.putheader("Content-Length", str(MIB + 1))
        conn.endheaders()
        resp = conn.getresponse()
        body = json.loads(resp.read())
        self.assertEqual(resp.status, 413)
        self.assertEqual(body["error"]["code"], "too_large")
        self.assertEqual(resp.getheader("X-Sampo-Api"), "1")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'thing.create'")[0][0], 0)

    def test_ordinary_routes_still_receive_an_empty_object_for_absent_or_null_input(self):
        for payload in (None, b"null"):
            with self.subTest(payload=payload):
                conn = self._conn()
                conn.request("POST", "/api/v1/orgs/a/echo", body=payload,
                             headers={"Authorization": "Bearer tok-owner-a", "Content-Type": "application/json"})
                reply = conn.getresponse()
                self.assertEqual(reply.status, 200)
                self.assertEqual(json.loads(reply.read()), {})

    def test_body_well_under_the_limit_reaches_the_handler(self):
        status, _, body, _ = self.request("POST", "/api/v1/orgs/a/things", body={"name": "x" * (10 * 1024)},
                                          token="Bearer tok-owner-a")
        self.assertEqual(status, 201)
        self.assertEqual(body["name"], "x" * (10 * 1024))

    # --- route table, audit and events on writes ---

    def test_handler_audit_and_event_are_recorded(self):
        status, _, body, _ = self.request("POST", "/api/v1/orgs/a/things", body={"name": "t1"},
                                          token="Bearer tok-owner-a")
        self.assertEqual((status, body), (201, {"name": "t1"}))
        rows = self.store.query("SELECT actor, action, target FROM audit WHERE action = 'thing.create'")
        self.assertEqual(rows, [("m-owner", "thing.create", "a/t1")])
        evs = self.store.query("SELECT org_id, type FROM events")
        self.assertEqual(evs, [("a", "thing.created")])
        self.assertEqual(self.store.verify_chain(), (True, None))

    def test_every_write_is_audited_even_without_a_handler_audit(self):
        self.request("POST", "/api/v1/orgs/a/quiet", body={}, token="Bearer tok-owner-a")
        rows = self.store.query("SELECT actor, detail FROM audit WHERE action = 'http.post'")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "m-owner")
        self.assertEqual(json.loads(rows[0][1])["status"], 200)

    def test_refused_write_is_audited_with_its_status(self):
        self.request("POST", "/api/v1/orgs/b/things", body={"name": "x"}, token="Bearer tok-reader-b")
        rows = self.store.query("SELECT actor, detail FROM audit WHERE action = 'http.post'")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "m-reader")
        self.assertEqual(json.loads(rows[0][1])["status"], 403)

    def test_authenticated_refused_writes_are_audited_with_their_status(self):
        owner = "Bearer tok-owner-a"
        for method, path, expected in [("POST", "/api/v1/orgs/a/nope", 404),
                                       ("PUT", "/api/v1/orgs/a/things", 405),
                                       ("POST", "/api/v1/orgs/a/broken", 500)]:
            with self.subTest(method=method, path=path):
                with mock.patch.object(traceback, "print_exc"):  # the 500 is printed, not the test's output
                    status, ver, body, _ = self.request(method, path, body={}, token=owner)
                self.assertEqual(status, expected)
                self.assertEqual(ver, "1")
        rows = self.store.query("SELECT actor, detail FROM audit WHERE action LIKE 'http.%' ORDER BY seq")
        self.assertEqual([(a, json.loads(d)["status"]) for a, d in rows],
                         [("m-owner", 404), ("m-owner", 405), ("m-owner", 500)])
        self.assertEqual(json.loads(rows[1][1])["route"], "/api/v1/orgs/{org}/things")

    def test_authenticated_413_is_audited(self):
        conn = self._conn()
        conn.putrequest("POST", "/api/v1/orgs/a/things")
        conn.putheader("Authorization", "Bearer tok-owner-a")
        conn.putheader("Content-Length", str(MIB + 1))
        conn.endheaders()
        self.assertEqual(conn.getresponse().status, 413)
        rows = self.store.query("SELECT detail FROM audit WHERE action = 'http.post'")
        self.assertEqual([json.loads(r[0])["status"] for r in rows], [413])

    def test_unauthenticated_write_is_not_audited(self):
        # an anonymous flood must not write rows: only a request that resolved to an actor is audited
        status, _, _, _ = self.request("POST", "/api/v1/orgs/a/things", body={"name": "x"})
        self.assertEqual(status, 401)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action LIKE 'http.%'")[0][0], 0)

    def test_anonymous_write_to_an_unknown_path_is_not_audited(self):
        status, _, _, _ = self.request("POST", "/api/v1/nope", body={})
        self.assertEqual(status, 404)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action LIKE 'http.%'")[0][0], 0)

    def test_write_is_audited_when_the_client_disconnects_after_the_handler(self):
        with mock.patch.object(api.Handler, "end_headers", side_effect=BrokenPipeError):
            with self.assertRaises((OSError, http.client.HTTPException)):
                self.request("POST", "/api/v1/orgs/a/things", body={"name": "t9"}, token="Bearer tok-owner-a")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'thing.create'")[0][0], 1)
        rows = self.store.query("SELECT detail FROM audit WHERE action = 'http.post'")
        self.assertEqual([json.loads(r[0])["status"] for r in rows], [201])

    def test_reads_are_not_audited(self):
        self.request("GET", "/api/v1/orgs/a/things", token="Bearer tok-owner-a")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action LIKE 'http.%'")[0][0], 0)

    def test_bad_last_event_id_is_ignored_outside_the_stream(self):
        status, _, _, _ = self.request("GET", "/api/v1/health", headers={"Last-Event-ID": "x"})
        self.assertEqual(status, 200)

    def test_a_write_whose_audit_row_fails_is_a_500_not_a_success(self):
        with mock.patch.object(self.store, "audit", side_effect=st.StoreError("locked")), \
                mock.patch.object(traceback, "print_exc"):
            status, _, body, _ = self.request("POST", "/api/v1/orgs/a/quiet", body={}, token="Bearer tok-owner-a")
        self.assertEqual(status, 500)
        self.assertEqual(body["error"]["message"], "the request could not be audited")

    def test_a_write_whose_row_fails_is_rolled_back_with_it(self):
        # the handler's write and its http row share one transaction: no write commits without its row
        real_audit = self.store.audit

        def audit(actor, action, target, detail=None):
            if action.startswith("http."):
                raise st.StoreError("locked")
            return real_audit(actor, action, target, detail)

        with mock.patch.object(self.store, "audit", side_effect=audit), \
                mock.patch.object(traceback, "print_exc"):
            status, _, _, _ = self.request("POST", "/api/v1/orgs/a/things", body={"name": "t7"},
                                           token="Bearer tok-owner-a")
        self.assertEqual(status, 500)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'thing.create'")[0][0], 0)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM events")[0][0], 0)

    def test_duplicate_content_length_is_400(self):
        conn = self._conn()
        conn.putrequest("POST", "/api/v1/orgs/a/things")
        conn.putheader("Authorization", "Bearer tok-owner-a")
        conn.putheader("Content-Length", "2")
        conn.putheader("Content-Length", "5")
        conn.endheaders()
        resp = conn.getresponse()
        self.assertEqual(resp.status, 400)
        self.assertEqual(json.loads(resp.read())["error"]["code"], "bad_request")

    def test_handler_oserror_is_500_with_error_shape_and_is_printed(self):
        with mock.patch.object(traceback, "print_exc") as printed:
            status, ver, body, _ = self.request("POST", "/api/v1/orgs/a/broken", body={}, token="Bearer tok-owner-a")
        self.assertEqual(status, 500)
        self.assertEqual(body["error"]["code"], "internal")
        self.assertEqual(ver, "1")
        printed.assert_called()

    # --- the org check and the request guards ---

    def test_org_check_reads_the_org_named_in_the_pattern(self):
        # the pattern names the org {org_id}: a token for org b may not write to org a
        status, _, body, _ = self.request("POST", "/api/v1/orgs/a/widgets", body={}, token="Bearer tok-writer-b")
        self.assertEqual(status, 403)
        self.assertEqual(body["error"]["code"], "scope_missing")
        status, _, body, _ = self.request("POST", "/api/v1/orgs/b/widgets", body={}, token="Bearer tok-writer-b")
        self.assertEqual((status, body), (201, {"org": "b"}))

    def test_chunked_body_is_refused_not_dropped(self):
        # the body would be unread: a 200 with the handler's {} would be a write of data the client never sent
        conn = self._conn()
        conn.putrequest("POST", "/api/v1/orgs/a/things")
        conn.putheader("Authorization", "Bearer tok-owner-a")
        conn.putheader("Transfer-Encoding", "chunked")
        conn.endheaders()
        resp = conn.getresponse()
        self.assertEqual(resp.status, 400)
        self.assertEqual(json.loads(resp.read())["error"]["code"], "bad_request")
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'thing.create'")[0][0], 0)

    def test_chunked_behind_an_empty_transfer_encoding_header_is_refused(self):
        # headers.get() returns the first of the two, which is empty: the handler would run with {}
        conn = self._conn()
        conn.putrequest("POST", "/api/v1/orgs/a/quiet")
        conn.putheader("Authorization", "Bearer tok-owner-a")
        conn.putheader("Transfer-Encoding", "")
        conn.putheader("Transfer-Encoding", "chunked")
        conn.endheaders()
        self.assertEqual(conn.getresponse().status, 400)

    def test_a_head_answer_has_no_body(self):
        # HEAD is a GET without the body: a health probe that sends HEAD must see the same 200 as GET
        for path, status in (("/api/v1/health", b"200"), ("/api/v1/nowhere", b"404")):
            with self.subTest(path=path):
                answer = self.raw(("HEAD %s HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n" % path).encode())
                head, _, body = answer.partition(b"\r\n\r\n")
                self.assertEqual(head.split(b"\r\n")[0].split(b" ")[1], status)
                self.assertIn(b"X-Sampo-Api: 1", head)
                self.assertEqual(body, b"")

    def test_a_method_the_api_does_not_know_answers_json_with_the_security_headers(self):  # T-13982: not the stdlib's HTML
        answer = self.raw(b"BREW / HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
        head, _, body = answer.partition(b"\r\n\r\n")
        self.assertIn(b" 501 ", head.split(b"\r\n")[0])
        self.assertIn(b"Content-Type: application/json", head)
        self.assertIn(b"X-Sampo-Api: 1", head)
        self.assertEqual(json.loads(body)["error"]["code"], "unsupported")

    def test_a_malformed_target_is_400_with_error_shape(self):
        answer = self.raw(b"GET http://[ HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
        head, _, body = answer.partition(b"\r\n\r\n")
        self.assertIn(b" 400 ", head.split(b"\r\n")[0])
        self.assertEqual(json.loads(body)["error"]["code"], "bad_request")

    def test_an_authenticated_write_to_a_malformed_target_is_audited(self):
        answer = self.raw(b"POST http://[ HTTP/1.1\r\nHost: 127.0.0.1\r\nAuthorization: Bearer tok-owner-a\r\n\r\n")
        self.assertIn(b" 400 ", answer.split(b"\r\n")[0])
        rows = self.store.query("SELECT detail FROM audit WHERE action = 'http.post'")
        self.assertEqual([json.loads(r[0])["status"] for r in rows], [400])

    def raw(self, request):
        """Send raw request bytes and return every byte the server sends before it closes."""
        with socket.create_connection(("127.0.0.1", self.port), timeout=5) as sock:
            sock.sendall(request)
            out = []
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    return b"".join(out)
                out.append(chunk)

    def test_a_write_whose_commit_fails_is_still_audited_as_500(self):
        real, failed = self.store.tx, []

        @contextlib.contextmanager
        def tx():
            with real() as db:
                yield db
                if self.store._depth == 1 and not failed:  # the request's outer transaction, once
                    failed.append(True)
                    raise sqlite3.OperationalError("disk full at commit")

        with mock.patch.object(self.store, "tx", tx), mock.patch.object(traceback, "print_exc"):
            status = self.request("POST", "/api/v1/orgs/a/quiet", body={}, token="Bearer tok-owner-a")[0]
        self.assertEqual(status, 500)
        rows = self.store.query("SELECT detail FROM audit WHERE action = 'http.post'")
        self.assertEqual([json.loads(r[0])["status"] for r in rows], [500])

    def test_a_write_whose_commit_fails_publishes_no_event_and_sends_no_2xx(self):
        # T-11174: an event is published only with its write's commit: the row shares the request's one transaction
        # and the answer is held until COMMIT, so a failed commit leaves no event and the client sees the 500
        real, failed = self.store.tx, []

        @contextlib.contextmanager
        def tx():
            with real() as db:
                yield db
                if self.store._depth == 1 and not failed:  # the request's outer transaction, once
                    failed.append(True)
                    raise sqlite3.OperationalError("disk full at commit")

        with mock.patch.object(self.store, "tx", tx), mock.patch.object(traceback, "print_exc"):
            status = self.request("POST", "/api/v1/orgs/a/things", body={"name": "t8"}, token="Bearer tok-owner-a")[0]
        self.assertEqual(status, 500)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM events")[0][0], 0)
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'thing.create'")[0][0], 0)

    def test_an_empty_content_length_is_400(self):
        conn = self._conn()
        conn.putrequest("POST", "/api/v1/orgs/a/quiet")
        conn.putheader("Authorization", "Bearer tok-owner-a")
        conn.putheader("Content-Length", "")
        conn.endheaders()
        self.assertEqual(conn.getresponse().status, 400)

    def test_a_zero_padded_content_length_is_read_as_its_number(self):
        # RFC 9110: 1*DIGIT, so leading zeros do not make a length too long (nor trip int()'s digit limit)
        for zeros in (20, 5000):
            with self.subTest(zeros=zeros):
                conn = self._conn()
                conn.putrequest("POST", "/api/v1/orgs/a/quiet")
                conn.putheader("Authorization", "Bearer tok-owner-a")
                conn.putheader("Content-Length", "0" * zeros + "2")
                conn.endheaders()
                conn.send(b"{}")
                self.assertLess(conn.getresponse().status, 300)

    def test_non_numeric_content_length_is_400(self):
        for bad in ("abc", "+2", "1_0", "9" * 40):
            with self.subTest(content_length=bad[:12]):
                conn = self._conn()
                conn.putrequest("POST", "/api/v1/orgs/a/things")
                conn.putheader("Authorization", "Bearer tok-owner-a")
                conn.putheader("Content-Length", bad)
                conn.endheaders()
                resp = conn.getresponse()
                self.assertEqual(resp.status, 400)
                self.assertEqual(json.loads(resp.read())["error"]["code"], "bad_request")

    def test_negative_content_length_is_400(self):
        conn = self._conn()
        conn.putrequest("POST", "/api/v1/orgs/a/things")
        conn.putheader("Authorization", "Bearer tok-owner-a")
        conn.putheader("Content-Length", "-5")
        conn.endheaders()
        resp = conn.getresponse()
        self.assertEqual(resp.status, 400)
        self.assertEqual(json.loads(resp.read())["error"]["code"], "bad_request")

    def test_deeply_nested_json_is_400_not_500(self):
        deep = b"[" * 100000 + b"]" * 100000
        conn = self._conn()
        conn.request("POST", "/api/v1/orgs/a/things", body=deep,
                     headers={"Authorization": "Bearer tok-owner-a", "Content-Type": "application/json"})
        resp = conn.getresponse()
        self.assertEqual(resp.status, 400)
        self.assertEqual(json.loads(resp.read())["error"]["code"], "bad_request")

    # --- the event stream ---

    def open_stream(self, token, last_event_id=None):
        conn = self._conn()
        hdrs = {"Authorization": token, "Accept": "text/event-stream"}
        if last_event_id is not None:
            hdrs["Last-Event-ID"] = str(last_event_id)
        conn.request("GET", "/api/v1/events", headers=hdrs)
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        self.assertTrue(resp.getheader("Content-Type", "").startswith("text/event-stream"))
        return resp

    @staticmethod
    def read_events(resp, n):
        out, cur = [], {}
        while len(out) < n:
            raw = resp.fp.readline()
            if raw == b"":  # the server closed the stream: readline() returns b'' forever, so fail instead of looping
                raise AssertionError("stream closed after %d of %d events" % (len(out), n))
            line = raw.decode("utf-8").rstrip("\r\n")
            if line == "":
                if cur:
                    out.append(cur)
                    cur = {}
                continue
            if line.startswith(":"):
                continue
            key, _, value = line.partition(": ")
            cur[key] = value
        return out

    def test_read_events_fails_at_end_of_stream_instead_of_spinning(self):
        resp = types.SimpleNamespace(fp=io.BytesIO(b"id: 1\nevent: task.updated\ndata: {}\n\n"))
        with self.assertRaises(AssertionError):
            self.read_events(resp, 2)

    def test_stream_replays_after_last_event_id(self):
        for i in range(3):
            events.emit(self.store, "a", "task.updated", {"n": i})
        resp = self.open_stream("Bearer tok-owner-a", last_event_id=1)
        got = self.read_events(resp, 2)
        self.assertEqual([e["id"] for e in got], ["2", "3"])
        self.assertEqual([e["event"] for e in got], ["task.updated", "task.updated"])
        self.assertEqual(json.loads(got[0]["data"])["data"], {"n": 1})
        self.assertEqual(json.loads(got[1]["data"])["seq"], 3)

    def test_last_event_id_past_the_newest_seq_replays_from_the_start(self):
        # an id past the newest event the actor may see: the client gets what it may see, not nothing
        events.emit(self.store, "a", "task.updated", {"n": 1})
        resp = self.open_stream("Bearer tok-owner-a", last_event_id=99)
        self.assertEqual([e["id"] for e in self.read_events(resp, 1)], ["1"])

    def test_stream_delivers_a_live_event(self):
        events.emit(self.store, "a", "machine.online", {"id": "m1"})
        resp = self.open_stream("Bearer tok-owner-a", last_event_id=0)
        first = self.read_events(resp, 1)
        self.assertEqual(first[0]["event"], "machine.online")
        events.emit(self.store, "a", "deploy.finished", {"id": "d1"})
        second = self.read_events(resp, 1)
        self.assertEqual(second[0]["id"], "2")
        self.assertEqual(second[0]["event"], "deploy.finished")

    def test_an_emit_wakes_an_open_stream_before_its_poll_is_due(self):  # T-11187
        with mock.patch.object(events, "POLL_SECONDS", 20.0), mock.patch.object(events, "IDLE_POLL_SECONDS", 20.0):
            resp = self.open_stream("Bearer tok-owner-a", last_event_id=0)
            time.sleep(0.3)  # the stream has pulled nothing and sleeps
            began = time.monotonic()
            events.emit(self.store, "a", "machine.online", {"id": "m1"})
            self.assertEqual(self.read_events(resp, 1)[0]["event"], "machine.online")
            self.assertLess(time.monotonic() - began, 10.0)
            events.emit(self.store, "a", "machine.offline", {"id": "m1"})  # wakes it once more, so the teardown is quick
            self.read_events(resp, 1)

    def test_a_stream_with_no_last_event_id_starts_at_the_newest_event(self):
        # replay is for missed events: a first connection has missed none, and the log is never pruned
        events.emit(self.store, "a", "task.updated", {"n": 1})  # seq 1, before the client ever connected
        resp = self.open_stream("Bearer tok-owner-a")
        events.emit(self.store, "a", "task.updated", {"n": 2})
        self.assertEqual([e["id"] for e in self.read_events(resp, 1)], ["2"])

    def test_stream_shows_only_the_actors_orgs(self):
        events.emit(self.store, "a", "task.updated", {"who": "a1"})
        events.emit(self.store, "b", "task.updated", {"who": "b1"})
        resp = self.open_stream("Bearer tok-reader-b", last_event_id=0)
        got = self.read_events(resp, 1)
        self.assertEqual(got[0]["id"], "2")
        self.assertEqual(json.loads(got[0]["data"])["org_id"], "b")

    def test_a_cursor_past_the_actors_newest_event_replays_whatever_other_orgs_hold(self):
        # judged against the store-wide newest seq, the answer would tell a token how far other orgs' events go
        events.emit(self.store, "b", "task.updated", {"n": 1})  # seq 1
        events.emit(self.store, "a", "task.updated", {"n": 2})  # seq 2
        events.emit(self.store, "a", "task.updated", {"n": 3})  # seq 3
        resp = self.open_stream("Bearer tok-reader-b", last_event_id=2)
        events.emit(self.store, "b", "task.updated", {"n": 4})  # seq 4
        self.assertEqual([e["id"] for e in self.read_events(resp, 2)], ["1", "4"])

    def test_a_row_that_is_not_json_is_skipped_and_printed(self):
        events.emit(self.store, "a", "task.updated", {"n": 1})  # seq 1
        with self.store.tx() as db:  # only an edit outside emit() can leave such a row
            db.execute("UPDATE events SET data = 'not json' WHERE seq = 1")
        events.emit(self.store, "a", "task.updated", {"n": 2})  # seq 2
        with self.store.tx() as db:  # nested past the recursion limit: json raises RecursionError, not ValueError
            db.execute("INSERT INTO events (at, org_id, type, data) VALUES ('x', 'a', 'task.updated', ?)",
                       ("[" * 200000,))
        events.emit(self.store, "a", "task.updated", {"n": 4})  # seq 4
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err):
            resp = self.open_stream("Bearer tok-owner-a", last_event_id=0)
            self.assertEqual([e["id"] for e in self.read_events(resp, 2)], ["2", "4"])
        self.assertIn("event 1", err.getvalue())
        self.assertIn("event 3", err.getvalue())

    def test_a_pull_that_only_skipped_bad_rows_does_not_pause_the_stream(self):
        # T-11380: 16 bad rows (a whole BATCH) in a row used to cost one poll pause each pull, about 1 s per 16 rows
        with self.store.tx() as db:
            for _ in range(events.BATCH * 3):
                db.execute("INSERT INTO events (at, org_id, type, data) VALUES ('x', 'a', 'task.updated', 'not json')")
        events.emit(self.store, "a", "task.updated", {"n": 1})
        stream = events.Stream(self.store, ["a"], 0)
        with mock.patch.object(sys, "stderr", io.StringIO()):
            self.assertEqual(stream.next_frames(), [])
            self.assertTrue(stream.pulled, "a pull that read rows says so: the next pull should not wait")
            self.assertEqual(stream.next_frames(), [])  # still bad rows
            self.assertEqual(stream.next_frames(), [])  # the last 16 bad rows
            self.assertEqual(len(stream.next_frames()), 1)  # the good one
            self.assertEqual(stream.next_frames(), [])
            self.assertFalse(stream.pulled, "nothing left: now the stream may sleep")

    def test_the_stream_loop_pulls_again_at_once_after_a_pull_of_bad_rows(self):
        with self.store.tx() as db:
            for _ in range(events.BATCH * 4):
                db.execute("INSERT INTO events (at, org_id, type, data) VALUES ('x', 'a', 'task.updated', 'not json')")
        events.emit(self.store, "a", "task.updated", {"n": 1})
        pauses = []
        with mock.patch.object(sys, "stderr", io.StringIO()), \
                mock.patch.object(events, "wait", lambda mark, s: (pauses.append(s), time.sleep(0.01))[1]):
            resp = self.open_stream("Bearer tok-owner-a", last_event_id=0)
            self.assertEqual([e["id"] for e in self.read_events(resp, 1)], [str(events.BATCH * 4 + 1)])
        # 64 bad rows are four pulls with no pause between them; the one pause allowed is the stream's own, after
        # the good frame (it may already have started by the time the client has read that frame)
        self.assertLessEqual(len(pauses), 1, pauses)

    def test_a_row_that_parses_but_whose_body_cannot_be_dumped_is_skipped(self):
        # a row that parses but whose frame cannot be dumped (the body nests it one level deeper than the row) must be
        # skipped, not end the stream. How deep json.dumps fails depends on the thread's stack, so the failure is
        # forced for that one row: the guard's behaviour is what is pinned.
        real_dumps = json.dumps

        def dumps(obj, *args, **kwargs):
            if isinstance(obj, dict) and obj.get("seq") == 2:
                raise RecursionError("stand-in for a body nested too deep to dump")
            return real_dumps(obj, *args, **kwargs)

        events.emit(self.store, "a", "task.updated", {"n": 1})  # seq 1
        with self.store.tx() as db:  # only an edit outside emit() can leave such a row
            db.execute("INSERT INTO events (at, org_id, type, data) VALUES ('x', 'a', 'task.updated', ?)", ('{"n": 2}',))
        events.emit(self.store, "a", "task.updated", {"n": 3})  # seq 3
        err = io.StringIO()
        with mock.patch.object(sys, "stderr", err), mock.patch.object(json, "dumps", dumps):
            resp = self.open_stream("Bearer tok-owner-a", last_event_id=0)
            self.assertEqual([e["id"] for e in self.read_events(resp, 2)], ["1", "3"])
        self.assertIn("event 2", err.getvalue())

    def test_a_zero_padded_last_event_id_is_read_as_its_number(self):
        events.emit(self.store, "a", "task.updated", {"n": 1})
        events.emit(self.store, "a", "task.updated", {"n": 2})
        resp = self.open_stream("Bearer tok-owner-a", last_event_id="0" * 30 + "1")
        self.assertEqual([e["id"] for e in self.read_events(resp, 1)], ["2"])

    def test_stream_stops_showing_an_org_left_mid_stream(self):
        TOKENS["Bearer tok-leaver"] = FakeActor("m-leaver", ["a", "b"], ["orgs:read"])
        self.addCleanup(TOKENS.pop, "Bearer tok-leaver", None)
        events.emit(self.store, "a", "task.updated", {"n": 1})  # seq 1
        resp = self.open_stream("Bearer tok-leaver", last_event_id=0)
        self.assertEqual(self.read_events(resp, 1)[0]["id"], "1")
        TOKENS["Bearer tok-leaver"].orgs = {"b"}  # the membership in a is left; the token itself stays valid
        time.sleep(2 * api.AUTH_RECHECK_SECONDS)  # the stream re-reads its actor within one recheck
        events.emit(self.store, "a", "task.updated", {"n": 2})  # seq 2: must not reach this stream
        events.emit(self.store, "b", "task.updated", {"n": 3})  # seq 3
        self.assertEqual(self.read_events(resp, 1)[0]["id"], "3")

    def test_idle_stream_sends_keepalive_comments(self):
        with mock.patch.object(api, "KEEPALIVE_SECONDS", 0.2):
            resp = self.open_stream("Bearer tok-owner-a")
            self.assertEqual(resp.fp.readline(), b": keepalive\n")

    def test_a_quiet_stream_polls_at_the_idle_rate_only_after_idle_after_seconds(self):
        self.assertEqual(api._poll_pause(0), events.POLL_SECONDS)
        self.assertEqual(api._poll_pause(api.IDLE_AFTER_SECONDS - 0.1), events.POLL_SECONDS)
        self.assertEqual(api._poll_pause(api.IDLE_AFTER_SECONDS), events.IDLE_POLL_SECONDS)

    def test_stream_refused_with_503_when_too_many_are_open(self):
        self.srv.stream_slots = threading.BoundedSemaphore(1)
        self.open_stream("Bearer tok-owner-a")  # holds the one slot
        status, _, body, _ = self.request("GET", "/api/v1/events", token="Bearer tok-owner-a")
        self.assertEqual(status, 503)
        self.assertEqual(body["error"]["code"], "busy")

    def test_one_member_cannot_hold_every_stream_slot(self):  # T-11287: the cap was per server only
        TOKENS["Bearer tok-other"] = FakeActor("m-other", ["a"], ["orgs:read"])
        self.addCleanup(TOKENS.pop, "Bearer tok-other", None)
        with mock.patch.object(api, "MAX_STREAMS_PER_ACTOR", 1):
            first = self.open_stream("Bearer tok-owner-a")  # holds this member's one slot
            status, _, body, _ = self.request("GET", "/api/v1/events", token="Bearer tok-owner-a")
            self.assertEqual((status, body["error"]["code"]), (503, "busy"))
            self.assertIn("member", body["error"]["message"])
            self.open_stream("Bearer tok-other")  # another member still gets a stream
            self.assertIsNotNone(first)

    def test_a_stream_past_its_maximum_age_ends_and_frees_its_slot(self):  # T-14049
        with mock.patch.object(api, "MAX_STREAM_AGE_SECONDS", 0.2):
            resp = self.open_stream("Bearer tok-owner-a")
            self.assertEqual(resp.read(), b"", "the hub ends the stream; the client reconnects with Last-Event-ID")
        end = time.monotonic() + 10 * busy_factor()
        while self.srv.streams_by_actor and time.monotonic() < end:
            time.sleep(0.01)
        self.assertEqual(self.srv.streams_by_actor, {})

    def test_stream_ends_quietly_when_the_store_closes(self):
        # the 200 is already out: the stream ends and nothing else is written into it
        resp = self.open_stream("Bearer tok-owner-a")
        with mock.patch.object(traceback, "print_exc"):
            self.store.close()
            self.assertEqual(resp.read(), b"")

    def test_stream_refused_without_orgs_read(self):
        status, ver, body, _ = self.request("GET", "/api/v1/events", token="Bearer tok-machine")
        self.assertEqual(status, 403)
        self.assertEqual(body["error"]["code"], "scope_missing")
        self.assertEqual(ver, "1")

    def test_stream_refused_without_a_token(self):
        status, _, body, _ = self.request("GET", "/api/v1/events")
        self.assertEqual(status, 401)
        self.assertEqual(body["error"]["code"], "unauthorized")

    def test_stream_ends_at_server_shutdown(self):
        resp = self.open_stream("Bearer tok-owner-a")
        self.srv.shutdown()  # the production path: sets closing, then stops the serve loop
        self.assertEqual(resp.read(), b"")  # the server closes the stream; read returns at EOF

    def _shutdown_within(self, srv, seconds):
        """Runs srv.shutdown() on a thread, so a shutdown that blocks fails the test rather than hanging it."""
        done = threading.Event()

        def stop():
            srv.shutdown()
            done.set()

        threading.Thread(target=stop, daemon=True).start()
        return done.wait(seconds)

    def test_shutdown_of_a_server_that_never_served_returns(self):
        srv = api.make_server(self.store, authenticate=authenticate, modules=[ThingModule])
        self.addCleanup(srv.server_close)
        self.assertTrue(self._shutdown_within(srv, 5), "shutdown() blocked on a serve loop that never ran")

    def test_a_serve_started_after_shutdown_returns_at_once(self):
        srv = api.make_server(self.store, authenticate=authenticate, modules=[ThingModule])
        self.addCleanup(srv.server_close)
        self.assertTrue(self._shutdown_within(srv, 5), "shutdown() blocked on a serve loop that never ran")
        serving = threading.Thread(target=srv.serve_forever, daemon=True)
        serving.start()
        serving.join(5)
        self.assertFalse(serving.is_alive(), "a serve loop started after shutdown kept serving")

    def test_stream_ends_when_its_token_is_revoked(self):
        TOKENS["Bearer tok-temp"] = FakeActor("m-temp", ["a"], ["orgs:read"])
        self.addCleanup(TOKENS.pop, "Bearer tok-temp", None)
        resp = self.open_stream("Bearer tok-temp")
        del TOKENS["Bearer tok-temp"]
        self.assertEqual(resp.read(), b"")  # the next re-check refuses the token and the stream closes

    def test_a_stream_recheck_uses_the_recheck_not_a_fresh_authenticate(self):  # T-11347
        """An authenticator with a `recheck` re-reads an open stream's actor through it: the secret is not authenticated
        (scrypt) again on every re-check. Only the stream's opening authenticates."""
        calls = {"authenticate": 0, "recheck": 0}

        def counting(store, header):
            calls["authenticate"] += 1
            return TOKENS.get(header)

        def recheck(store, actor):
            calls["recheck"] += 1
            return True

        counting.recheck = recheck
        self.srv.authenticate = counting
        TOKENS["Bearer tok-recheck"] = FakeActor("m-recheck", ["a"], ["orgs:read"])
        self.addCleanup(TOKENS.pop, "Bearer tok-recheck", None)
        self.open_stream("Bearer tok-recheck")
        time.sleep(2 * api.AUTH_RECHECK_SECONDS + 0.5)
        self.assertGreaterEqual(calls["recheck"], 1)
        self.assertEqual(calls["authenticate"], 1, "a re-check authenticated the secret again")



class RouteTable(unittest.TestCase):
    def test_scoped_route_with_a_param_must_name_its_org(self):
        with self.assertRaises(ValueError):
            api.Route("GET", "/api/v1/projects/{project}", "orgs:read", lambda c, p, b: (200, {}))

    def test_scoped_literal_path_without_an_org_is_refused(self):
        with self.assertRaises(ValueError):
            api.Route("POST", "/api/v1/projects", "orgs:write", lambda c, p, b: (200, {}))
        with self.assertRaises(ValueError):
            api.Route("POST", "/api/v1/things", "projects:write", lambda c, p, b: (200, {}))

    def test_event_stream_is_exempt_because_it_filters_by_its_actors_orgs(self):
        api.Route("GET", "/api/v1/events", "orgs:read", lambda c, p, b: (200, {}), self_scoped=True)
        self.assertTrue(any(r.pattern == "/api/v1/events" for r in api.route_table()))

    def test_the_orgs_module_mounts_with_its_self_checked_create_route(self):
        # POST /api/v1/orgs has a scope and no org segment: its handler checks the actor itself, so it is declared
        table = api.route_table()  # the default table, not a list passed in
        self.assertTrue(any(r.pattern == "/api/v1/orgs" and r.method == "POST" for r in table))

    def test_an_org_event_is_stored_under_its_org_so_streams_show_it(self):
        # a stream shows the events whose org_id is one of its actor's orgs: an org event stored with no org is lost
        from sampo.factory import orgs as orgs_mod
        tmp = tempfile.mkdtemp(prefix="org-events-")
        self.addCleanup(shutil.rmtree, tmp, True)
        store = st.Store(os.path.join(tmp, "factory.db"))
        self.addCleanup(store.close)
        orgs_mod.ensure_schema(store)
        token = orgs_mod.new_bootstrap_token(store)
        srv = api.make_server(store, authenticate=lambda s, h: None)
        api.serve_in_background(srv)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        conn = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=5)
        self.addCleanup(conn.close)
        conn.request("POST", "/api/v1/bootstrap", body=json.dumps(
            {"token": token, "org_name": "acme", "owner_name": "owner"}).encode(),
            headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        org_id = json.loads(resp.read())["org"]
        self.assertEqual(resp.status, 201)
        rows = store.query("SELECT org_id FROM events WHERE type = 'org.created'")
        self.assertEqual(rows, [(org_id,)])

    def test_a_default_server_serves_the_orgs_routes(self):
        tmp = tempfile.mkdtemp(prefix="default-table-")
        self.addCleanup(shutil.rmtree, tmp, True)
        store = st.Store(os.path.join(tmp, "factory.db"))
        self.addCleanup(store.close)
        srv = api.make_server(store, authenticate=lambda s, h: None)  # no modules: the default table
        api.serve_in_background(srv)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        conn = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=5)
        self.addCleanup(conn.close)
        complete = json.dumps({"org_name": "acme", "owner_name": "owner", "token": "t"}).encode()
        conn.request("POST", "/api/v1/bootstrap", body=complete, headers={"Content-Type": "application/json"})
        body = json.loads(conn.getresponse().read())
        self.assertEqual(body["error"]["code"], "bootstrap_refused")  # served: no token is armed, so it refuses

    def test_an_undeclared_scope_none_write_is_refused(self):
        # no scope means no token: only a route declared anonymous may take a write without one (bootstrap is)
        with self.assertRaises(ValueError):
            api.Route("POST", "/api/v1/things", None, lambda c, p, b: (200, {}))
        api.Route("POST", "/api/v1/bootstrap", None, lambda c, p, b: (200, {}), anonymous=True)

    def test_an_undeclared_scope_none_read_is_refused(self):
        # no scope means no token and no org check: a read of org data must not slip through that way either
        for method in ("GET", "HEAD", "OPTIONS"):
            with self.subTest(method=method), self.assertRaises(ValueError):
                api.Route(method, "/api/v1/orgs/{org}/teams", None, lambda c, p, b: (200, {}))
        self.assertTrue(any(r.pattern == "/api/v1/health" for r in api.route_table([])))

    def test_a_pattern_with_two_org_segments_is_refused(self):
        # the org check reads only the first /orgs/{name}: a second one would be authorized by nothing
        with self.assertRaises(ValueError):
            api.Route("POST", "/api/v1/orgs/{org}/x/orgs/{other}", "orgs:write", lambda c, p, b: (200, {}))


class FactoryEvents(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-events-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)

    def test_emit_returns_increasing_seq_and_stores_the_row(self):
        self.assertEqual(events.emit(self.store, "a", "task.updated", {"id": "T-1"}), 1)
        self.assertEqual(events.emit(self.store, None, "machine.online", {}), 2)
        rows = self.store.query("SELECT seq, org_id, type, data FROM events ORDER BY seq")
        self.assertEqual(rows[0][:3], (1, "a", "task.updated"))
        self.assertEqual(json.loads(rows[0][3]), {"id": "T-1"})
        self.assertIsNone(rows[1][1])

    def test_oversized_event_is_refused(self):
        events.ensure(self.store)
        with self.assertRaises(ValueError):
            events.emit(self.store, "a", "task.updated", {"blob": "x" * (events.MAX_EVENT_BYTES + 1)})
        self.assertEqual(self.store.query("SELECT COUNT(*) FROM events")[0][0], 0)

    def test_one_pull_is_bounded_and_a_backlog_drains_in_order(self):
        # a pull holds at most BATCH rows of up to MAX_EVENT_BYTES: 1 MiB, the memory budget one pull may take
        self.assertLessEqual(events.BATCH * events.MAX_EVENT_BYTES, MIB)
        with mock.patch.object(events, "BATCH", 3):
            for i in range(7):
                events.emit(self.store, "a", "task.updated", {"n": i})
            stream = events.Stream(self.store, ["a"], after=0)
            seqs = []
            while True:
                pulled = stream.next_frames()
                if not pulled:
                    break
                self.assertLessEqual(len(pulled), 3)
                seqs += [int(frame.split(b"\n")[0].split(b": ")[1]) for frame in pulled]
        self.assertEqual(seqs, [1, 2, 3, 4, 5, 6, 7])

    def test_a_widened_org_shows_its_rows_after_the_cursor_live_and_on_reconnect(self):
        stream = events.Stream(self.store, ["a"], after=0)
        events.emit(self.store, "b", "task.updated", {"n": 1})  # seq 1
        stream.set_orgs(["a", "b"])
        events.emit(self.store, "b", "task.updated", {"n": 2})  # seq 2
        live = [frame.split(b"\n")[0] for frame in stream.next_frames()]
        self.assertEqual(live, [b"id: 1", b"id: 2"])
        # a reconnect from the cursor the client held before the grant (seq 0 here) replays the same rows
        reconnect = events.Stream(self.store, ["a", "b"], after=0)
        self.assertEqual([frame.split(b"\n")[0] for frame in reconnect.next_frames()], live)


    def test_a_pull_reads_each_org_through_its_index_with_no_sort_and_merges_in_seq_order(self):
        # T-11346: one WHERE org_id IN (...) ORDER BY seq read sorts every matching row per pull (USE TEMP B-TREE), so
        # a replay from 0 costs rows x pulls. Each org is read alone by (org_id, seq) and the pull merges the runs.
        for i in range(12):
            events.emit(self.store, "abc"[i % 3], "task.updated", {"n": i})
        sent, real = [], self.store.query

        def spy(sql, params=()):
            sent.append((sql, tuple(params)))
            return real(sql, params)

        with mock.patch.object(self.store, "query", spy), mock.patch.object(events, "BATCH", 5):
            stream = events.Stream(self.store, ["a", "c"], after=0)
            seqs = []
            while True:
                pulled = stream.next_frames()
                if not pulled:
                    break
                seqs += [int(frame.split(b"\n")[0].split(b": ")[1]) for frame in pulled]
        self.assertEqual(seqs, [1, 3, 4, 6, 7, 9, 10, 12])  # every a and c row, no b row, in seq order
        reads = [(sql, params) for sql, params in sent if "FROM events" in sql]
        self.assertTrue(reads)
        for sql, params in reads:
            plan = " ".join(str(r[-1]) for r in real("EXPLAIN QUERY PLAN " + sql, params))
            self.assertNotIn("TEMP B-TREE", plan, sql)
            self.assertIn("events_org", plan, sql)

    def test_types_are_dotted_names(self):
        with self.assertRaises(ValueError):
            events.emit(self.store, "a", "NoDots", {})
        with self.assertRaises(ValueError):
            events.emit(self.store, "a", "bad type", {})
        with self.assertRaises(ValueError):
            events.emit(self.store, "a", "task.updated\n", {})  # a trailing newline would split the SSE line


class BootstrapDoesNotHoldTheStore(unittest.TestCase):
    """An authenticated caller's wrong bootstrap guess runs scrypt. That work must not hold the store's lock: other
    reads and writes proceed while it runs (orgs._bootstrap promises this; the write path's outer tx broke it)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-boot-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        self.srv = api.make_server(self.store, authenticate=lambda s, h: TOKENS.get(h), modules=[orgs])
        orgs.new_bootstrap_token(self.store)  # armed after make_server creates the orgs tables
        api.serve_in_background(self.srv)
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def test_a_wrong_bootstrap_guess_does_not_stall_the_store(self):
        entered, release = threading.Event(), threading.Event()
        real = orgs._digest

        def slow_digest(secret, salt_hex):
            entered.set()
            release.wait(10)  # stands in for scrypt's cost
            return real(secret, salt_hex)

        body = json.dumps({"token": "wrong", "org_name": "Acme", "owner_name": "Ada"}).encode()
        result = {}

        def post():
            conn = http.client.HTTPConnection("127.0.0.1", self.srv.server_address[1], timeout=20)
            conn.request("POST", "/api/v1/bootstrap", body=body,
                         headers={"Authorization": "Bearer tok-owner-a", "Content-Type": "application/json"})
            result["status"] = conn.getresponse().status
            conn.close()

        with mock.patch.object(orgs, "_digest", slow_digest):
            poster = threading.Thread(target=post, daemon=True)
            poster.start()
            self.assertTrue(entered.wait(10), "the bootstrap check never ran")
            done = threading.Event()

            def read_store():
                self.store.query("SELECT COUNT(*) FROM orgs")
                done.set()

            threading.Thread(target=read_store, daemon=True).start()
            stalled = not done.wait(2)
            release.set()
            poster.join(10)
        self.assertFalse(stalled, "a wrong bootstrap guess held the store's lock while scrypt ran")
        self.assertEqual(result.get("status"), 403)


class AnonymousRoutesDoNotAuthenticate(unittest.TestCase):
    """B10 of the Factory audit (2026-12-13): a machine's report carries a machine token on a route that takes no actor, and
    api authenticated it first as an API token: each report wrote an authz.denied row (23,488 in 2.7 days). A route that is
    anonymous checks its own token; no actor is read for it unless the route asks (optional_auth)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-api-anon-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        authn.ensure_schema(self.store)

        class Anon:
            ANONYMOUS = {("POST", "/api/v1/ping"), ("POST", "/api/v1/maybe")}
            OPTIONAL_AUTH = {("POST", "/api/v1/maybe")}

            @staticmethod
            def routes():
                return [("POST", "/api/v1/ping", None, lambda ctx, params, body: (200, {"seen": ctx.actor is not None, "bearer": ctx.bearer})),
                        ("POST", "/api/v1/maybe", None, lambda ctx, params, body: (200, {"seen": ctx.actor is not None}))]

        self.srv = api.make_server(self.store, authn.authenticate, modules=[Anon])
        self.port = self.srv.server_address[1]
        api.serve_in_background(self.srv)
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def post(self, path, token):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        self.addCleanup(conn.close)
        conn.request("POST", path, body=b"{}", headers={"Authorization": "Bearer " + token,
                                                        "Content-Type": "application/json"})
        resp = conn.getresponse()
        return resp.status, json.loads(resp.read())

    def denied(self):
        return self.store.query("SELECT COUNT(*) FROM audit WHERE action = 'authz.denied'")[0][0]

    def test_a_report_with_a_machine_token_writes_no_denied_row(self):
        for _ in range(3):
            self.assertEqual(self.post("/api/v1/ping", "machine-token-not-an-api-token"), (200, {"seen": False, "bearer": "Bearer machine-token-not-an-api-token"}))
        self.assertEqual(self.denied(), 0)

    def test_a_route_that_asks_for_the_actor_still_authenticates_and_audits_a_bad_token(self):
        self.assertEqual(self.post("/api/v1/maybe", "not-a-token")[0], 200)
        self.assertEqual(self.denied(), 0, "what is no token at all is no attempt")
        self.assertEqual(self.post("/api/v1/maybe", "zzzzzzzzzzzz.wrong")[0], 200)
        self.assertGreaterEqual(self.denied(), 1, "optional_auth is the route's own request to know the actor")


class AnonymousWritesAreLimitedPerAddress(unittest.TestCase):
    """T-11169: an anonymous write from one client address gets 429 once it passes the per-minute budget, before any route
    runs, so a flood of bad enrollment or report tokens never opens a writer transaction. Another address is unaffected."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="factory-api-anon-limit-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = st.Store(os.path.join(self.tmp, "factory.db"))
        self.addCleanup(self.store.close)
        self.ran = []
        ran = self.ran

        class Anon:
            ANONYMOUS = {("POST", "/api/v1/ping")}

            @staticmethod
            def routes():
                def ping(ctx, params, body):
                    ran.append(1)
                    return 200, {"ok": True}
                return [("POST", "/api/v1/ping", None, ping)]

        with mock.patch.object(api, "ANON_WRITES_PER_MINUTE", 3):
            self.srv = api.make_server(self.store, authn.authenticate, modules=[Anon])
        self.port = self.srv.server_address[1]
        api.serve_in_background(self.srv)
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def post(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        self.addCleanup(conn.close)
        conn.request("POST", "/api/v1/ping", body=b"{}", headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        return resp.status, json.loads(resp.read())

    def test_a_flood_from_one_address_is_refused_before_any_route_runs(self):
        statuses = [self.post()[0] for _ in range(5)]
        self.assertEqual(statuses, [200, 200, 200, 429, 429])
        self.assertEqual(len(self.ran), 3, "a refused write never reaches its handler")
        self.assertEqual(self.post()[1]["error"]["code"], "rate_limited")
        self.assertTrue(self.srv.anonymous_limit.allow("192.0.2.7"), "another client address has its own budget")


if __name__ == "__main__":
    unittest.main()
