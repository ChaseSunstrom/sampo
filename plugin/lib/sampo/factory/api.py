"""The Factory's HTTP API (T-10507): one ThreadingHTTPServer, a route table built from the route modules, the error
shape, the X-Sampo-Api header, a 1 MiB body limit and an audit row for every write by an authenticated actor.

Route modules: each module under sampo.factory that serves HTTP defines routes() -> [(method, pattern, scope,
handler)]; pattern is like /api/v1/orgs/{org}/projects. A scoped route must name its org as /orgs/{name} (the org check
reads that parameter), unless its module lists it in SELF_SCOPED because its handler checks the actor itself. scope None
means no token: health, and a route its module lists in ANONYMOUS (bootstrap). Route refuses the rest.
handler(ctx, params, body) -> (status, json-able body). MODULES holds the child route modules in order (a child
appends its module object); the health route and the event stream (events.routes()) are always served.

ctx: store, actor, last_event_id, audit(action, target, detail=None), emit(event_type, data, org_id=None).
actor: member_id, orgs (the org ids it may see), can(scope, org_id=None). authenticate(store, authorization) returns
the actor, or None for a missing or wrong token.

Every write (POST, PUT, PATCH, DELETE) by an authenticated actor adds one audit row, action http.<method>, with its status and
the matched route in its detail (a client that leaves while its body is still being read gets none: its handler never ran). One
that was refused or failed (400 and up) is on an hourly budget for its token, status and route, and what is past it is counted
(store.audit_refusal). For a write that reaches its handler, the handler's writes and that row commit in one transaction: a row that cannot be
written rolls the write back and the answer is a 500, so no write is ever committed without its row. A sign-out that
ended no session wrote nothing, and has no row (Ctx.changed). The one exception
is the anonymous bootstrap route (orgs.ANONYMOUS): its scrypt check must run outside the store lock, so its claim and
its org and owner rows commit first, and its http row is written after the answer. If that row fails, the first owner
exists and a retry is refused 409. A request with no token, or one that is none, writes no row; a wrong token's refusal is on an
hourly budget (authz), so an anonymous flood cannot fill the log. Reads are
not audited. An event stream re-checks its token and orgs while open, and ends at server shutdown. Stdlib only.

Asked twice: a request's headers and body may take REQUEST_SECONDS, and a token can end or a role change in that time. So
_respond asks can() and the token's issuers again once the body is in, and for a write once more inside its transaction. It is the
one place every route passes, so a handler need not think of it.

Limits: a request's headers and body together have REQUEST_SECONDS from the moment its connection is taken, and MAX_CONNECTIONS
are open at once, the last LOOPBACK_KEPT of them for this machine. A client is counted by its own address, which behind the
trusted proxy is the one X-Forwarded-For gives (security.client_key). An event stream is not bounded by the deadline: its
keepalive writes keep it open until the client leaves, its token loses the scope, it is MAX_STREAM_AGE_SECONDS old (the
client reconnects with Last-Event-ID and misses nothing), or the server shuts down. 64 streams may be open per server and
8 per member. Each open stream re-checks its token every 2 s by reading the token row (authn.recheck).

Binding: make_server listens on 127.0.0.1 by default. A container deploy that publishes its port passes host="0.0.0.0"
itself; nothing else changes.
"""
import contextlib
import io
import json
import math
import re
import sys
import threading
import time
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import authz, events, orgs, report, security
from .security import host_of  # noqa: F401  (api.host_of: its old home)

API_VERSION = 1
MAX_BODY = 1024 * 1024
MAX_BODY_DEPTH = 32  # a body nested deeper is refused: what is stored of it comes back inside other objects
REQUEST_SECONDS = 30  # a request's headers and its body together, from the moment its connection is taken
MAX_CONNECTIONS = 512  # open connections, a thread each (half the process's descriptors when that is less)
LOOPBACK_KEPT = 16  # of those, the ones only this machine may take
KEEPALIVE_SECONDS = 15
IDLE_AFTER_SECONDS = 5.0  # a stream quiet this long polls at events.IDLE_POLL_SECONDS instead of POLL_SECONDS
MAX_STREAMS = 64  # open event streams per server; one more is refused with 503
MAX_STREAMS_PER_ACTOR = 8  # and per member (T-11287): one member with many tabs or a stuck client cannot take every slot
MAX_STREAM_AGE_SECONDS = 3600.0  # T-14049: a stream this old ends, so a slot is never held for good; the client reconnects
# T-11169: anonymous writes one client address may send a minute (sign-in, enroll, bootstrap, a report of no known machine), its
# challenges apart from those, and one known machine its reports, whatever address they come from (machines.api_routes)
ANON_WRITES_PER_MINUTE = 240
CHALLENGES_PER_MINUTE = 2400  # of one address: an agent asks 4 a minute, so 600 machines may share one. One costs a lookup and an HMAC
SIGN_INS_PER_MINUTE = 20 # of one member: each leaves rows in the audit for 90 days
WRITES = ("POST", "PUT", "PATCH", "DELETE")
SESSION_COOKIE = "sampo_factory"  # T-11199: the HttpOnly cookie a session's secret travels in (authn.new_session)
CSRF_HEADER = "X-Requested-With"  # a cookie-authenticated write must carry it (the page sends "sampo-factory")
MODULES = [orgs]  # child route modules, in order; the health route and the event stream are always served

_PARAM = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}")
_ORG_SEG = re.compile(r"/orgs/\{([a-zA-Z_][a-zA-Z0-9_]*)\}")
_DIGITS = re.compile(r"[0-9]+")  # ASCII only: str.isdigit() also takes superscripts that int() rejects
AUTH_RECHECK_SECONDS = 2.0  # an open event stream re-authenticates this often; a revoked token ends it within this
_UNSET = object()


def _no_constant(name):
    """T-12696 review: json reads NaN and Infinity by default, and a stored or re-served NaN is JSON no browser parses.
    A body that names one is a bad body (400), like any other text that is not JSON."""
    raise ValueError("%s is not JSON" % name)


def _finite_float(text):
    """A number literal that overflows (1e999) reads as inf in float(): refused the same way as NaN and Infinity."""
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("number out of range")
    return value


class ApiError(Exception):
    def __init__(self, status, code, message, retry_after=None):
        super().__init__(message)
        self.status, self.code, self.message, self.retry_after = status, code, message, retry_after


def _error(code, message):
    return {"error": {"code": code, "message": message}}


class Raw:
    """A handler's answer that is not JSON (the page, its files, a cookie): status, body bytes, Content-Type and the
    extra headers. The security headers still go out; an extra header of the same name replaces the default."""

    def __init__(self, status, body, ctype, headers=()):
        self.status, self.body, self.ctype, self.headers = status, body, ctype, list(headers)


def _cookie(header, name):
    """The value of cookie `name` in a Cookie header, or None."""
    for part in (header or "").split(";"):
        key, sep, value = part.strip().partition("=")
        if sep and key == name:
            return value
    return None


class Route:
    def __init__(self, method, pattern, scope, handler, self_scoped=False, anonymous=False, optional_auth=False):
        self.method, self.pattern, self.scope, self.handler = method, pattern, scope, handler
        self.anonymous = anonymous
        self.self_scoped = self_scoped
        self.optional_auth = optional_auth  # an anonymous route whose handler wants the actor when a token is sent
        if len(_ORG_SEG.findall(pattern)) > 1:
            # the org check reads only the first /orgs/{name}: a second one would be authorized by nothing
            raise ValueError("route %s %s names more than one org" % (method, pattern))
        org = _ORG_SEG.search(pattern)
        self.org_param = org.group(1) if org else None  # the path param that names the org the scope applies to
        if scope is not None and self.org_param is None and not self_scoped:
            # without /orgs/{name} the org check gets no org, and can(scope, None) would pass for any org.
            # self_scoped: the handler checks its actor's orgs itself (the event stream, org creation).
            raise ValueError("scoped route %s %s has no /orgs/{name} segment" % (method, pattern))
        if scope is None and not anonymous:
            # no scope: no token, no org check and no audit row, so only a route declared anonymous may go without
            raise ValueError("unscoped route %s %s is not declared anonymous" % (method, pattern))
        parts, pos = [], 0
        for m in _PARAM.finditer(pattern):
            parts.append(re.escape(pattern[pos:m.start()]))
            parts.append("(?P<%s>[^/]+)" % m.group(1))
            pos = m.end()
        parts.append(re.escape(pattern[pos:]))
        self.regex = re.compile("^" + "".join(parts) + "$")

    def match(self, path):
        m = self.regex.match(path)
        if not m:
            return None
        return {k: urllib.parse.unquote(v) for k, v in m.groupdict().items()}


# any one of these, even empty: a proxy on this machine connects from 127.0.0.1 for a client that may be anywhere
FORWARDED_HEADERS = ("X-Forwarded-For", "X-Forwarded-Host", "X-Forwarded-Proto", "Forwarded", "X-Real-IP", "Via")


class Ctx:
    def __init__(self, store, actor, last_event_id=None, bearer=None, via_cookie=False, root=None, peer=None, if_none_match=None,
                 forwarded=False, secure=False, client=None):
        self.client = client or peer  # the address the request is counted under (security.client_key), never what it may do
        self.secure = secure  # the browser's side of the connection is https (a proxy's TLS): its cookie says Secure
        self.forwarded = forwarded  # True when a header says a proxy passed the request on: its loopback peer is the proxy
        self.if_none_match = if_none_match  # T-13893: the request's If-None-Match, for a route that can answer 304
        self.store = store
        self.actor = actor
        self.root = root  # the state folder the hub runs on (providers keep their volume folder under it)
        self.last_event_id = last_event_id
        self.bearer = bearer  # the Authorization value the actor came from (a cookie's session as a bearer), or None
        self.via_cookie = via_cookie  # True when the actor came from the session cookie, not a bearer token
        self.peer = peer  # the TCP peer's address (the connection's, never a forwarded header), for loopback-only routes
        self.changed = True  # an anonymous route's handler says False when it changed nothing: that request leaves no audit row

    def audit(self, action, target, detail=None):
        return self.store.audit(self.actor.member_id if self.actor else "anonymous", action, target, detail)

    def emit(self, event_type, data=None, org_id=None):
        return events.emit(self.store, org_id, event_type, data)


def _health(ctx, params, body):
    return 200, {"ok": True, "api": API_VERSION}


def _poll_pause(quiet):
    """How long a stream sleeps before its next pull: the busy rate until it has been quiet IDLE_AFTER_SECONDS."""
    return events.POLL_SECONDS if quiet < IDLE_AFTER_SECONDS else events.IDLE_POLL_SECONDS


def route_table(modules=None):
    table = [Route("GET", "/api/v1/health", None, _health, anonymous=True)]
    for method, pattern, scope, handler in events.routes():
        table.append(Route(method, pattern, scope, handler, self_scoped=True))
    for mod in (MODULES if modules is None else modules):
        self_scoped = set(getattr(mod, "SELF_SCOPED", ()))  # (method, pattern) pairs whose handler checks the actor
        anonymous = set(getattr(mod, "ANONYMOUS", ()))  # (method, pattern) pairs served with no token
        optional = set(getattr(mod, "OPTIONAL_AUTH", ()))  # anonymous pairs that still get the actor when one is sent
        for method, pattern, scope, handler in mod.routes():
            table.append(Route(method, pattern, scope, handler, self_scoped=(method, pattern) in self_scoped,
                               anonymous=(method, pattern) in anonymous, optional_auth=(method, pattern) in optional))
    return table


LOOPBACK_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})


def host_names(values):
    """The set of names `values` (the allowed_hosts setting) holds. ValueError for an entry that is no host name: dropped, it
    would leave the hub unchecked while its owner believes in the list."""
    names = {v: host_of(v) for v in values}
    if bad := [v for v, n in names.items() if n is None]:
        raise ValueError("%r in allowed_hosts is no host name" % (bad[0],))
    return set(names.values())


def _connection_cap():
    with contextlib.suppress(ImportError, OSError, ValueError):
        import resource
        soft = resource.getrlimit(resource.RLIMIT_NOFILE)[0]
        if soft > 0:
            return max(LOOPBACK_KEPT * 2, min(MAX_CONNECTIONS, soft // 2))
    return MAX_CONNECTIONS


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, handler, store, authenticate, routes, trusted_proxy=None, root=None,
                 allowed_hosts=None):
        self.store = store
        # B14: the Host names served, or None for no check. A loopback hub answers its own names (and any the operator
        # lists); a hub behind a proxy has the proxy's name, which only the operator knows: unchecked until listed.
        listed = host_names(allowed_hosts or ())
        loopback = security.binds_loopback(address)
        self.allowed_hosts = (LOOPBACK_HOSTS | listed) if loopback else (listed or None)
        self.root = root
        self.authenticate = authenticate
        self.routes = routes
        self.trusted_proxy = trusted_proxy  # the config's setting: the only non-loopback peers served (T-10519)
        self.closing = threading.Event()  # set by shutdown(): open event streams end
        self.stream_slots = threading.BoundedSemaphore(MAX_STREAMS)
        # T-11169: counted per client address, or known machine, before an anonymous route runs: a flood writes nothing
        self.anonymous_limit = security.RateLimiter(ANON_WRITES_PER_MINUTE, 60)
        self.sign_in_limit = security.RateLimiter(SIGN_INS_PER_MINUTE, 60)
        self.challenge_limit = security.RateLimiter(CHALLENGES_PER_MINUTE, 60)
        self.max_connections, self.connections = _connection_cap(), 0  # changed under _streams_lock
        self.streams_by_actor = {}  # member id -> open event streams (T-11287), changed under _streams_lock
        self._streams_lock = threading.Lock()
        self._serve_state = threading.Lock()
        self._serving = self._stopped_before_serve = False
        super().__init__(address, handler)

    def verify_request(self, request, client_address):
        """socketserver's hook before any request is read: a peer that is neither loopback nor the trusted proxy has its
        connection closed, so a client that reaches the port directly never gets a plain-HTTP answer (T-10519)."""
        return security.peer_allowed(client_address[0], self.trusted_proxy) and super().verify_request(request,
                                                                                                    client_address)

    def process_request(self, request, client_address):
        """A thread for the connection, or its end when too many are open: a client that holds many of them must not use up
        the threads and descriptors. The last ones are kept for this machine, whose owner can then still look."""
        room = self.max_connections - (0 if security.peer_allowed(client_address[0], None) else LOOPBACK_KEPT)
        with self._streams_lock:
            if self.connections >= room:
                self.shutdown_request(request)
                return
            self.connections += 1
        try:
            super().process_request(request, client_address)
        except BaseException:  # no thread was started, so none gives the place back
            self._leave()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._leave()

    def _leave(self):
        with self._streams_lock:
            self.connections -= 1

    def serve_forever(self, poll_interval=0.5):
        with self._serve_state:
            if self._stopped_before_serve:  # shutdown() ran first: there is no loop to stop, so this one returns
                return
            self._serving = True
        super().serve_forever(poll_interval)

    def shutdown(self):
        self.closing.set()
        with self._serve_state:
            if not self._serving:
                # socketserver's shutdown() waits for a serve loop to finish, and one that never ran never will
                self._stopped_before_serve = True
                return
        super().shutdown()


class _Timed(io.RawIOBase):
    """A connection's bytes as they come, until `end`: a timeout of the socket is per read, so a client that sends a byte now
    and then would never meet it."""

    def __init__(self, sock, each, end):
        self.sock, self.each, self.end = sock, each, end

    def readable(self):
        return True

    def readinto(self, into):
        left = min(self.each, self.end - time.monotonic())
        if left <= 0:
            raise TimeoutError("the request took too long")
        self.sock.settimeout(left)
        try:
            return self.sock.recv_into(into)
        finally:
            self.sock.settimeout(self.each)


class Handler(BaseHTTPRequestHandler):
    server_version = "SampoFactory/1"
    sys_version = ""
    timeout = 30  # an idle or stalled client is dropped, so it cannot hold a thread forever

    def setup(self):
        super().setup()
        self.rfile.close()
        self.rfile = io.BufferedReader(_Timed(self.connection, self.timeout, time.monotonic() + REQUEST_SECONDS))

    def log_message(self, fmt, *args):
        pass  # the audit rows are the record; stderr stays quiet

    def do_HEAD(self):
        self._dispatch("HEAD")

    def do_OPTIONS(self):
        self._dispatch("OPTIONS")

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def do_PUT(self):
        self._dispatch("PUT")

    def do_PATCH(self):
        self._dispatch("PATCH")

    def do_DELETE(self):
        self._dispatch("DELETE")

    def send_error(self, code, message=None, explain=None):
        """The errors the stdlib raises itself (an unknown method such as BREW, a bad request line) answer in the API's
        JSON error shape, with the security headers, not as the stdlib's HTML page (T-13982)."""
        text = message or self.responses.get(code, ("error",))[0]
        kind = "unsupported" if code == 501 else "bad_request" if code < 500 else "internal"
        data = json.dumps(_error(kind, text), sort_keys=True).encode("utf-8")
        self._headers(code, "application/json; charset=utf-8", [("Content-Length", str(len(data))), ("Connection", "close")])
        self.end_headers()
        if self.command != "HEAD" and code >= 200 and code not in (204, 304):
            self.wfile.write(data)
        self.close_connection = True

    def _check_host(self):
        """421 for a Host header that names no host this server answers (B14): a DNS name an attacker points at a
        loopback hub must not read it. No Host header is HTTP/1.0 and passes; two of them never do."""
        allowed = self.server.allowed_hosts
        if allowed is None:
            return
        values = self.headers.get_all("Host") or []
        if len(values) > 1 or (values and host_of(values[0]) not in allowed):
            self.close_connection = True  # a body may follow, unread
            raise ApiError(421, "misdirected", "this server does not answer to that Host name")

    def _find(self, method, path):
        """(route, params) of the request: params None when only another method has this path (405), both None for no route.
        A HEAD is the GET without its body (_flush); the stream route is never a HEAD: it would hold the socket open."""
        want, other = "GET" if method == "HEAD" else method, None
        for route in self.server.routes:
            p = route.match(path)
            if p is None:
                continue
            if route.method != want or (method == "HEAD" and route.handler is events.stream_route):
                other = other or route
                continue
            # T-11208: a handler reads its query string as params["query"] (a dict of the last value per name)
            return route, dict(p, query=dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(self.path).query)))
        return other, None

    def _client(self):
        return security.client_key(self.client_address[0], self.headers.get_all("X-Forwarded-For") or (), self.server.trusted_proxy)

    def _before_write(self, route, params):
        """What a write owes before it is answered: an anonymous one is counted, before its token is looked at; and its actor
        is resolved before any refusal, so every refused write of an authenticated actor is audited. An anonymous route that
        takes no actor (enroll, report) checks its own token: authz never sees a machine's (B10). Nor is a token resolved for
        a path no route has when it cannot be one of ours (the authenticator's could_be_token): the agent's collab hook posts
        a machine token to an inbox route this hub may not mount, every tick (T-13551)."""
        limit = self.server.anonymous_limit
        counted = None
        if params is not None and route.anonymous:
            # a handler with a limit_key names who a request is from (a known machine): else its client address is counted
            named = getattr(route.handler, "limit_key", None)
            who = named(self.server.store, params, self._credentials()) if named else None
            counted = who or self._client()
            limit = getattr(self.server, getattr(route.handler, "limit_name", "anonymous_limit"))
            if not limit.allow(counted):
                raise ApiError(429, "rate_limited", "too many anonymous writes from this %s: wait a minute and try again"
                               % ("machine" if who else "address"), retry_after=60)
            if not route.optional_auth:
                self._credentials()  # the handler reads the bearer itself
                return
        shaped = getattr(self.server.authenticate, "could_be_token", None)  # the authenticator knows its token shape
        if route is not None or shaped is None or shaped(self._credentials()):
            if self._actor_now() is not None and counted:
                limit.give_back(counted)  # a good sign-in is nobody's guess: others behind the address must not lack it
                if getattr(route.handler, "signs_in", False) and not self.server.sign_in_limit.allow(str(self._actor.member_id)):
                    raise ApiError(429, "rate_limited", "too many sign-ins of this member: wait a minute and try again", retry_after=60)

    def _dispatch(self, method):
        path = self.path
        # per request: the actor (resolved once, _UNSET until asked), the matched route, the status sent, the answer
        # queued in _deferred as (status, bytes), whether the write's row is already in its transaction, whether the
        # client went away before any answer, and whether a body may still be unread in the socket
        self._actor, self._route, self._status, self._deferred = _UNSET, None, 500, None
        self._audited, self._gone = False, False
        self._unread = self.headers.get("Content-Length") is not None or self.headers.get("Transfer-Encoding") is not None
        self._auth_header, self._via_cookie = None, False
        try:
            self._check_host()
            try:
                path = urllib.parse.urlsplit(self.path).path
            except ValueError:  # an unclosed bracket in an absolute-form target
                if method in WRITES:
                    self._actor_now()
                raise ApiError(400, "bad_request", "the request target is not a URL")
            self._route, params = self._find(method, path)
            if method in WRITES:
                self._before_write(self._route, params)
            self._respond(method, path, self._route, params)
        except ApiError as err:
            self._send_json(err.status, _error(err.code, err.message),
                            [("Retry-After", str(err.retry_after))] if err.retry_after else ())
        except authz.Busy:  # an older token's check found no slot: it was not judged, so this is no 401
            self._send_json(503, _error("busy", "too many token checks are running: try again"), [("Retry-After", "2")])
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            self._gone = True  # nothing was answered, so nothing is recorded for this request
        except Exception:  # a handler bug, or an OSError from one, answers 500 and is printed, never swallowed
            traceback.print_exc(file=sys.stderr)
            self._send_json(500, _error("internal", "internal error"))
        if self._unread:
            self.close_connection = True  # the refused body is still in the socket: this connection is done
        actor = self._actor
        if method in WRITES and actor is not _UNSET and actor is not None and not self._audited and not self._gone:
            try:
                self._write_audit_row(method, path, actor)
            except Exception:  # the row is the record: a write whose row cannot be written is not confirmed
                traceback.print_exc(file=sys.stderr)
                self._send_json(500, _error("internal", "the request could not be audited"))
        self._flush()

    def _write_audit_row(self, method, path, actor):
        pattern, store = self._route.pattern if self._route else None, self.server.store
        row = (actor.member_id, "http." + method.lower(), urllib.parse.quote(path[:200]), {"status": self._status, "route": pattern})
        if self._status < 400:
            store.audit(*row)
            return
        # a refused write changes nothing and can be sent again at will: on the budget of its token, its status and its route
        counted_as, token = getattr(self.server.authenticate, "counted_as", None), getattr(actor, "token_id", None)
        who = counted_as(store, token) if counted_as and token else actor.member_id
        store.audit_refusal("http|%s|%d|%s %s" % (who, self._status, method, pattern), *row)

    def _credentials(self):
        """The request's bearer text (None when it has none), read once: the Authorization header, else the session
        cookie as "Bearer <secret>" (_via_cookie says so). Nothing is authenticated here."""
        if self._auth_header is None:
            header = self.headers.get("Authorization")
            if header is None:
                secret = _cookie(self.headers.get("Cookie"), SESSION_COOKIE)
                if secret:
                    header, self._via_cookie = "Bearer " + secret, True
            self._auth_header = header
        return self._auth_header

    def _actor_now(self):
        """The request's actor, authenticated once: None for a missing or wrong token."""
        if self._actor is _UNSET:
            self._actor = self.server.authenticate(self.server.store, self._credentials())
        return self._actor

    def _live(self, actor):
        """Whether the actor's token and all that issued it still stand, as its authenticator's `recheck` reads them now."""
        recheck = getattr(self.server.authenticate, "recheck", None)
        return recheck is None or recheck(self.server.store, actor)

    def _content_length(self):
        values = self.headers.get_all("Content-Length") or []
        if len(values) > 1:  # two lengths disagree about where the body ends: refuse rather than pick one
            raise ApiError(400, "bad_request", "Content-Length appears more than once")
        if not values:
            return 0
        raw = values[0]
        digits = raw.lstrip("0") or "0"  # leading zeros are legal, and int() refuses a string of thousands of them
        if not _DIGITS.fullmatch(raw) or len(digits) > 18:  # "+2", "-5", "1_0" are not lengths (RFC 9110)
            raise ApiError(400, "bad_request", "Content-Length must be a decimal number")
        return int(digits)

    def _respond(self, method, path, matched, params):
        """Answer one request. The body is read only once the route and the token have passed, so an anonymous client
        cannot make the server buffer it; what let it pass is then asked again."""
        srv = self.server
        length = self._content_length()
        if length > MAX_BODY:
            raise ApiError(413, "too_large", "request body is over 1 MiB")
        if self.headers.get_all("Transfer-Encoding"):  # any one at all: get() sees only the first, maybe empty
            raise ApiError(400, "bad_request", "Transfer-Encoding is not supported: send Content-Length")
        if params is None:
            if matched is not None:
                raise ApiError(405, "method_not_allowed", "%s is not allowed on %s" % (method, path))
            raise ApiError(404, "not_found", "no route for %s %s" % (method, path))
        if method in WRITES and self._via_cookie and not self.headers.get(CSRF_HEADER):
            # CSRF: a browser sends the session cookie on a cross-site form post, but a page can only add a custom
            # header with a script it loaded from this origin, which the CSP allows and a forged form cannot
            raise ApiError(403, "csrf", "a write with the session cookie needs the %s header" % CSRF_HEADER)
        actor, lacks = None, None
        if matched.scope is not None:
            actor = self._actor_now()
            if actor is None:
                raise ApiError(401, "unauthorized", "a valid token is required (Authorization: Bearer ...)")
            # a self-scoped route with no org in its path is checked against the token's own org (authz tokens are bound)
            org_id = params.get(matched.org_param) if matched.org_param else (
                getattr(actor, "org_id", None) if matched.self_scoped else None)
            lacks = ApiError(403, "scope_missing", "this token lacks %s for this org" % matched.scope)
            if not actor.can(matched.scope, org_id=org_id):
                raise lacks
        elif matched.optional_auth:
            actor = self._actor_now()  # the handler decides what a missing or wrong token means
        raw = self.rfile.read(length) if length else b""
        self._unread = False
        if lacks is None:
            actor = actor if actor is not None and self._live(actor) else None
        elif not (actor.can(matched.scope, org_id=org_id) and self._live(actor)):
            raise lacks
        body = None
        if raw.strip():
            try:
                body = json.loads(raw.decode("utf-8"), parse_constant=_no_constant, parse_float=_finite_float)
            except (ValueError, RecursionError):  # deep nesting is a bad body, not a 500
                raise ApiError(400, "bad_request", "body is not JSON")
            if report.too_deep(body, MAX_BODY_DEPTH):
                raise ApiError(400, "bad_request", "body is nested deeper than %d levels" % MAX_BODY_DEPTH)
        if body is None and not getattr(matched.handler, "preserve_null", False):
            body = {}
        # Last-Event-ID is a stream's cursor: only the stream route reads it, so a bad header elsewhere is ignored
        last_event_id = self._last_event_id() if matched.handler is events.stream_route else None
        forwarded = any(self.headers.get(h) is not None for h in FORWARDED_HEADERS)
        ctx = Ctx(srv.store, actor, last_event_id, bearer=self._auth_header, via_cookie=self._via_cookie, root=srv.root,
                  peer=self.client_address[0], if_none_match=self.headers.get("If-None-Match"), forwarded=forwarded,
                  secure=self._over_tls(forwarded), client=self._client())
        if method in WRITES and self._actor is not None and not matched.anonymous:  # _dispatch resolved it for every write
            # one transaction: the handler's writes and the http row commit together, or neither does; this holds on
            # every route, scoped or not. An anonymous route (bootstrap) is exempt: its check runs scrypt, which must
            # not hold the store's lock, and its own tx covers its writes; the row is then written after the answer.
            # the transaction holds the store's one lock, so every org waits for it: a handler with slow work (a name
            # lookup, a probe) gives it as outside_lock, which does that part first and returns the rest to run here.
            # The token is asked once more in here, where no demotion or revoke can come between; the refusal is an answer
            # and not an exception, so that its audit rows are committed
            first = getattr(matched.handler, "outside_lock", None)
            rest = first(ctx, params, body) if first else lambda: matched.handler(ctx, params, body)
            with srv.store.tx():
                if lacks is None or (actor.can(matched.scope, org_id=org_id) and self._live(actor)):
                    status, payload = rest()
                else:
                    status, payload = lacks.status, _error(lacks.code, lacks.message)
                self._answer(status, payload)
                self._write_audit_row(method, path, self._actor)
            self._audited = True  # only once committed: a failed commit still gets its row, with the 500
            return
        status, payload = matched.handler(ctx, params, body)
        self._audited = not ctx.changed and status < 400  # nothing to record; a refusal keeps its row and its budget
        if isinstance(payload, events.Stream):
            self._stream(payload, matched, self._auth_header)
        else:
            self._answer(status, payload)

    def _over_tls(self, forwarded):
        """Whether the client reached this hub over https. The hub speaks plain HTTP, so only a proxy's TLS makes it so: what
        X-Forwarded-Proto says, else yes for a request a proxy passed on. A request made on this machine is plain. A client
        that lies here changes the Secure mark of its own cookie and nothing else."""
        said = (self.headers.get("X-Forwarded-Proto") or "").partition(",")[0].strip().lower()
        return said != "http" and (forwarded or not security.peer_allowed(self.client_address[0], None))

    def _last_event_id(self):
        """The Last-Event-ID header as a seq: None when absent, 400 unless it is an ASCII int from 0 to 2**63-1 (the
        store's integer range; a larger one would fail inside SQLite after the stream headers had gone out)."""
        raw = (self.headers.get("Last-Event-ID") or "").strip()
        if not raw:
            return None
        digits = raw.lstrip("0") or "0"
        if not _DIGITS.fullmatch(raw) or len(digits) > 19 or int(digits) > 2 ** 63 - 1:
            raise ApiError(400, "bad_request", "Last-Event-ID must be an integer seq from 0 to 2**63-1")
        return int(digits)

    def _headers(self, status, content_type, extra=()):
        self._status = status  # the audit row records what was sent, even if the client drops after
        self.send_response(status)
        self.send_header("X-Sampo-Api", str(API_VERSION))
        self.send_header("Content-Type", content_type)
        extra = list(extra)
        named = {k.lower() for k, _ in extra} | {"content-type"}
        for k, v in security.headers().items():  # every answer, the page and the JSON alike (T-10509)
            if k.lower() not in named:
                self.send_header(k, v)
        for k, v in extra:
            self.send_header(k, v)

    def _send_json(self, status, payload, headers=()):
        """Queue a JSON answer. _dispatch writes it after the audit row, so the row never depends on the client."""
        self._status = status
        self._deferred = (status, json.dumps(payload, sort_keys=True, allow_nan=False).encode("utf-8"), "application/json; charset=utf-8", headers)

    def _answer(self, status, payload):
        """Queue a handler's answer: a Raw is sent as it is, anything else as JSON."""
        if isinstance(payload, Raw):
            self._status = payload.status
            self._deferred = (payload.status, payload.body, payload.ctype, payload.headers)
        else:
            self._send_json(status, payload)

    def _flush(self):
        if self._deferred is None:
            return
        status, data, ctype, extra = self._deferred
        with contextlib.suppress(OSError):  # the client may have gone; the audit row already has the status
            self._headers(status, ctype, [("Content-Length", str(len(data)))] + list(extra))
            self.end_headers()
            if self.command != "HEAD":  # a HEAD answer is its headers alone
                self.wfile.write(data)

    def _stream(self, stream, route, authorization):
        srv = self.server
        slots = srv.stream_slots
        who = getattr(self._actor, "member_id", None) or ""
        with srv._streams_lock:
            if srv.streams_by_actor.get(who, 0) >= MAX_STREAMS_PER_ACTOR:
                raise ApiError(503, "busy", "too many open event streams for this member; close one and try again")
            if not slots.acquire(blocking=False):
                raise ApiError(503, "busy", "too many open event streams; try again later")
            srv.streams_by_actor[who] = srv.streams_by_actor.get(who, 0) + 1
        try:
            self._headers(200, "text/event-stream; charset=utf-8",
                          [("Cache-Control", "no-cache"), ("Connection", "close")])
            self.end_headers()
            self._stream_frames(stream, route, authorization)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass  # the client went away; it reconnects with Last-Event-ID
        except Exception:
            # the 200 is out, so nothing else can be written: the stream ends and the client reconnects
            traceback.print_exc(file=sys.stderr)
        finally:
            with srv._streams_lock:
                srv.streams_by_actor[who] = srv.streams_by_actor.get(who, 1) - 1
                if srv.streams_by_actor[who] <= 0:
                    del srv.streams_by_actor[who]
            slots.release()

    def _recheck_actor(self, authorization):
        """The actor an open stream still holds, or None to end it. An authenticator with a `recheck` (authn's) reads the
        token row again and hashes nothing: the secret was proven when the stream opened (T-11347). Any other one is
        asked afresh."""
        if getattr(self.server.authenticate, "recheck", None) is None or self._actor is None:
            return self.server.authenticate(self.server.store, authorization)
        return self._actor if self._live(self._actor) else None

    def _stream_frames(self, stream, route, authorization):
        quiet = keepalive = 0.0  # seconds since the last frame, and since the last keepalive comment
        opened = checked = time.monotonic()
        while not self.server.closing.is_set() and time.monotonic() - opened < MAX_STREAM_AGE_SECONDS:
            if route.scope is not None and time.monotonic() - checked >= AUTH_RECHECK_SECONDS:
                # the token and its orgs are read again: a revoked token ends the stream, a left org narrows it
                checked = time.monotonic()
                actor = self._recheck_actor(authorization)
                if actor is None or not actor.can(route.scope, getattr(actor, "org_id", None)):
                    return
                stream.set_orgs(events.actor_orgs(actor))
            mark = events.mark()
            frames = stream.next_frames()
            if frames:  # a backlog drains without pausing; sleep only when there is nothing new
                self.wfile.write(b"".join(frames))
                self.wfile.flush()
                quiet = keepalive = 0.0
                continue
            if stream.pulled:  # a pull that only skipped bad rows: more rows may follow, so no pause (T-11380)
                continue
            asleep = time.monotonic()
            events.wait(mark, _poll_pause(quiet))
            pause = time.monotonic() - asleep
            quiet += pause
            keepalive += pause
            if keepalive >= KEEPALIVE_SECONDS:
                self.wfile.write(b": keepalive\n\n")
                self.wfile.flush()
                keepalive = 0.0


def make_server(store, authenticate, modules=None, host="127.0.0.1", port=0, trusted_proxy=None, root=None,
                allowed_hosts=None):
    """A server bound to host:port (port 0 picks a free one; read it from server_address). authenticate(store,
    header) returns the actor or None (T-10506's authz.authenticate, or a stand-in in tests). trusted_proxy is the
    config's setting: the only non-loopback clients served. allowed_hosts (the config's list of Host names) adds to
    the loopback names a loopback hub answers; a request with any other Host is refused 421 (B14).
    Not started: call serve_in_background() or serve_forever()
    in a thread, and shutdown() then server_close()."""
    modules = MODULES if modules is None else modules
    routes = route_table(modules)
    events.ensure(store)
    for mod in modules:
        ensure = getattr(mod, "ensure_schema", None)  # a child module's tables exist before its routes can answer
        if ensure is not None:
            ensure(store)
    return Server((host, port), Handler, store, authenticate, routes, trusted_proxy=trusted_proxy, root=root,
                  allowed_hosts=allowed_hosts)


def serve_in_background(server):
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return t
