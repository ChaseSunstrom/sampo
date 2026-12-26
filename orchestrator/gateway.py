"""The gateway: one front door for the agents' model calls (T-12981 step 5), replacing llm_router.py.

It keeps what llm_router.py did: a conversation sticks to one upstream (key: metadata.user_id, else a hash of the system
prompt and first message) so that server's prompt cache keeps paying; a new conversation goes to the upstream with the
fewest active conversations per slot; an upstream that refuses or answers 5xx before a byte is sent is marked down for
a while and the request moves to another one; one log line per request. It adds:

  admission   each upstream takes at most `cap` requests at once (the knee the bench measured); the rest wait in a queue
              instead of piling onto a server past its knee, where every request gets slower for no gain in tok/s;
  priority    the queue serves lead before builder before shadow (header x-agent-priority), first come first served
              within a priority; a request that moves to a second upstream after a failure keeps its place;
  multi-box   any number of upstreams from a JSON file;
  status      GET /gateway/status answers locally with the upstreams, the queue and the counters.

The client's auth headers pass through to a loopback upstream untouched; an upstream off loopback without `key_env` gets
none of them. An upstream with `key_env` instead gets the key in that environment variable (a LAN box with its own key);
the gateway never reads a secrets file and never logs a key. While any key is held, requests carrying an Origin header
(a browser page) are refused with 403.
"""
import hashlib
import itertools
import json
import math
import os
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from . import _files, _http

PRIORITIES = {"lead": 0, "builder": 1, "shadow": 2}
PRIORITY_HEADER = "x-agent-priority"
DEFAULT_PRIORITY = "builder"
# hop-by-hop and per-connection headers; the client's own authorization and x-api-key are NOT here: they pass through
DROP = {"host", "content-length", "accept-encoding", "connection", PRIORITY_HEADER}
AUTH_HEADERS = {"authorization", "x-api-key"}
MAX_BODY = 256 * 1024 * 1024
UPLOAD_SECONDS = 30
NO_ANSWER = b'{"type":"error","error":{"type":"api_error","message":"no model server answered"}}'
STICKY_TTL = 3 * 3600
ACTIVE_WINDOW = 600


class GatewayError(ValueError):
    """A bad gateway config."""


class Refused(Exception):
    """A request the gateway answers itself: status, message, optional retry-after seconds."""

    def __init__(self, status, message, retry_after=None):
        super().__init__(message)
        self.status, self.message, self.retry_after = status, message, retry_after


def session_key(body):
    """llm_router.py's stickiness key."""
    try:
        d = json.loads(body)
    except ValueError:
        return hashlib.sha1(body[:4000]).hexdigest()
    if not isinstance(d, dict):
        return hashlib.sha1(body[:4000]).hexdigest()
    uid = (d.get("metadata") or {}).get("user_id") if isinstance(d.get("metadata"), dict) else None
    if uid:
        return hashlib.sha1(str(uid).encode()).hexdigest()
    msgs = d.get("messages")
    first = msgs[0] if isinstance(msgs, list) and msgs else {}
    return hashlib.sha1((json.dumps(d.get("system"))[:2000] + json.dumps(first)[:2000]).encode()).hexdigest()


class Upstream:
    def __init__(self, name, url, cap, key=""):
        u = urlsplit(url)
        if u.scheme not in ("http", "https") or not u.hostname:
            raise GatewayError(f"upstream {name}: not an http(s) url: {url!r}")
        if u.username or u.password:
            # the url is printed in /gateway/status, the plan and errors: a key in it would leak there
            raise GatewayError(f"upstream {name}: a url must not carry a user or password; use key_env")
        if key:
            try:
                _http.check_key_transport(url)
            except ValueError as e:
                raise GatewayError(f"upstream {name}: {e}") from e
        if not isinstance(cap, int) or isinstance(cap, bool) or cap < 1:
            raise GatewayError(f"upstream {name}: cap must be a whole number of at least 1, not {cap!r}")
        self.name, self.url, self.cap, self.key = name, url.rstrip("/"), cap, key
        self.loopback = _http.is_loopback(u.hostname)
        self.inflight, self.down_until, self.served, self.failed = 0, 0.0, 0, 0

    def up(self, now):
        return now >= self.down_until


def forwarded_headers(pairs, u):
    """The client's headers for upstream `u` as a dict. A held key replaces the client's auth. A keyless upstream off
    loopback gets no auth at all: the client's key must not cross a LAN in the clear to a box it never named."""
    h = {k: v for k, v in pairs if k.lower() not in DROP}
    if u.key or not u.loopback:
        h = {k: v for k, v in h.items() if k.lower() not in AUTH_HEADERS}
    if u.key:
        h.update(_http.auth_headers(u.key, u.url))
    return h


class _Waiter:
    def __init__(self, key, rank, seq, avoid, t0):
        self.key, self.rank, self.seq, self.avoid, self.t0 = key, rank, seq, set(avoid), t0
        self.event = threading.Event()
        self.granted = None
        self.failed = self.expired = False


class Gateway:
    def __init__(self, upstreams, queue_timeout=120.0, max_queue=256, down_secs=60.0, sticky_wait=10.0, upstream_timeout=900.0,
                 log=None, clock=time.monotonic, max_buffer_bytes=2 * MAX_BODY):
        if not upstreams:
            raise GatewayError("no upstreams")
        if type(max_buffer_bytes) is not int or max_buffer_bytes <= 0:
            raise GatewayError("max_buffer_bytes must be a positive whole number")
        self.max_buffer_bytes, self.buffered_bytes = max_buffer_bytes, 0
        if type(queue_timeout) not in (float, int) or queue_timeout < 0 or not math.isfinite(queue_timeout):
            raise GatewayError("queue_timeout must be a finite nonnegative number")
        names = [u.name for u in upstreams]
        if len(set(names)) != len(names):
            raise GatewayError(f"upstream names repeat: {names}")
        self.upstreams, self.queue_timeout, self.max_queue = list(upstreams), queue_timeout, max_queue
        self.down_secs, self.sticky_wait, self.upstream_timeout = down_secs, sticky_wait, upstream_timeout
        self.log, self.clock = log or (lambda msg: None), clock
        self.cond = threading.Condition()
        self.waiters, self.sticky, self.seq = [], {}, itertools.count()
        self.counts = {"requests": 0, "queued": 0, "refused": 0, "failovers": 0}

    # ---- scheduling (everything below runs under self.cond) --------------------------------------------------------
    def _candidates(self, avoid, now):
        left = [u for u in self.upstreams if u.name not in avoid]
        return [u for u in left if u.up(now)] or left  # a down upstream is the last resort, as in llm_router.py

    def _least_loaded(self, free, now):
        active = {}
        for name, t in self.sticky.values():
            if now - t < ACTIVE_WINDOW:
                active[name] = active.get(name, 0) + 1
        return min(free, key=lambda u: ((active.get(u.name, 0) + u.inflight) / u.cap, self.upstreams.index(u)))

    def _target(self, w, cands, now):
        named = self.sticky.get(w.key, (None,))[0]
        pinned = next((u for u in cands if u.name == named), None)
        free = [u for u in cands if u.inflight < u.cap]
        if pinned is not None:
            if pinned.inflight < pinned.cap:
                return pinned
            # full: wait for it (its prefix cache is the point) unless the wait has gone long and another has room
            return self._least_loaded(free, now) if free and now - w.t0 >= self.sticky_wait else None
        return self._least_loaded(free, now) if free else None

    def _dispatch(self, now, arrival=None):
        # A release or a new arrival can win the lock before the timed-out waiter wakes.
        # Expire old tickets before capacity checks and before granting a slot. A new
        # zero-timeout ticket still gets one chance at an immediately free slot.
        waiting = []
        for w in self.waiters:
            if now >= w.t0 + self.queue_timeout:
                self.counts["refused"] += 1
                w.expired = True
                w.event.set()
            else:
                waiting.append(w)
        self.waiters = waiting
        if arrival is not None:
            if len(waiting) >= self.max_queue:
                self.counts["refused"] += 1
                raise Refused(429, "the gateway queue is full", retry_after=5)
            waiting.append(arrival)
        self._next_poll = now + 0.25
        for k in [k for k, (_, t) in self.sticky.items() if now - t > STICKY_TTL]:
            del self.sticky[k]
        for w in sorted(self.waiters, key=lambda w: (w.rank, w.seq)):
            cands = self._candidates(w.avoid, now)
            if not cands:
                w.failed = True
            else:
                target = self._target(w, cands, now)
                if target is None:
                    continue  # this one waits; a lower priority waiter for another upstream may still go
                target.inflight += 1
                self.sticky[w.key] = (target.name, now)
                w.granted = target
            self.waiters.remove(w)
            w.event.set()

    def acquire(self, key, priority, avoid=(), seq=None):
        """A slot on an upstream: (upstream, seconds queued, ticket). Raises Refused when the queue is full or times out,
        or when no upstream is left to try. The ticket keeps a retried request's place in the queue."""
        with self.cond:
            t0 = self.clock()
            if not self._candidates(avoid, t0):
                raise Refused(502, "no model server answered")
            w = _Waiter(key, PRIORITIES.get(priority, PRIORITIES[DEFAULT_PRIORITY]), next(self.seq) if seq is None else seq, avoid, t0)
            self._dispatch(t0, arrival=w)
            if w.granted is None and not w.failed:
                self.counts["queued"] += 1
        deadline = t0 + self.queue_timeout
        while not w.event.is_set():
            w.event.wait(min(0.25, max(0.0, deadline - self.clock())))
            with self.cond:
                now = self.clock()
                # Only one waiter needs to rescan the same queue during each poll interval.
                if not w.event.is_set() and (now >= deadline or now >= self._next_poll):
                    self._dispatch(now)
        if w.expired:
            raise Refused(429, f"waited {self.queue_timeout:.0f}s for a model server slot", retry_after=5)
        if w.failed:
            raise Refused(502, "no model server answered")
        return w.granted, self.clock() - t0, w.seq

    def release(self, u, failed_key=None, down=False):
        """Give the slot back. A failure before any byte drops the conversation's pin; a server fault marks the upstream down."""
        with self.cond:
            now = self.clock()
            u.inflight = max(0, u.inflight - 1)
            if failed_key is not None:
                # A concurrent request may already have moved this conversation.
                if self.sticky.get(failed_key, (None,))[0] == u.name:
                    self.sticky.pop(failed_key, None)
                u.failed += 1
                self.counts["failovers"] += 1
                if down:
                    u.down_until = now + self.down_secs
            else:
                u.served += 1
            self._dispatch(now)

    def status(self):
        with self.cond:
            now = self.clock()
            queue = {name: sum(1 for w in self.waiters if w.rank == rank) for name, rank in PRIORITIES.items()}
            return {"upstreams": [{"name": u.name, "url": u.url, "cap": u.cap, "inflight": u.inflight, "up": u.up(now),
                                   "down_for": round(max(0.0, u.down_until - now), 1), "served": u.served, "failed": u.failed}
                                  for u in self.upstreams],
                    "buffered_bytes": self.buffered_bytes, "max_buffer_bytes": self.max_buffer_bytes,
                    "queue": queue, "queue_total": len(self.waiters), "conversations": len(self.sticky), **self.counts}


# ---- the HTTP front ------------------------------------------------------------------------------------------------
_CTRL = re.compile(r"[\x00-\x1f\x7f]")


def file_logger(path):
    """One line per call, stamped like llm_router.log, control characters stripped so a request cannot forge a line."""
    f, lock = _files.open_append(path), threading.Lock()

    def log(msg):
        with lock:
            f.write(time.strftime("%Y-%m-%dT%H:%M:%S ") + _CTRL.sub(" ", msg) + "\n")
    log.close = f.close
    return log


def make_handler(gw):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.0"

        def log_message(self, *a):
            pass

        def _answer(self, status, body, extra=None, ctype="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("content-type", ctype)
            self.send_header("content-length", str(len(data)))
            for k, v in (extra or {}).items():
                self.send_header(k, str(v))
            self.end_headers()
            self.wfile.write(data)

        def _refuse(self, e):
            msg = {"type": "error", "error": {"type": "overloaded_error" if e.status == 429 else "api_error", "message": e.message}}
            self._answer(e.status, msg, {"retry-after": e.retry_after} if e.retry_after else None)

        def _forward(self, method):
            if method == "GET" and self.path.split("?", 1)[0].rstrip("/") == "/gateway/status":
                return self._answer(200, gw.status())
            # a browser sends Origin on every cross-origin request (even a no-cors text/plain POST): a page the user visits
            # must not spend a key the gateway holds on loopback
            if self.headers.get("origin") and any(u.key for u in gw.upstreams):
                return self._answer(403, {"error": "browser requests are refused while an upstream key is held"})
            try:
                n = int(self.headers.get("content-length") or 0)
            except ValueError:
                return self._answer(400, {"error": "bad content-length"})
            if n < 0 or n > min(MAX_BODY, gw.max_buffer_bytes):
                return self._answer(413, {"error": "request body too large"})
            if "chunked" in (self.headers.get("transfer-encoding") or "").lower():
                return self._answer(411, {"error": "send a content-length, not a chunked body"})
            if method != "POST" or not n:
                return self._relay(method, b"")
            # Keep the reservation through admission, waiting, streaming and every retry.
            with gw.cond:
                full = gw.buffered_bytes + n > gw.max_buffer_bytes
                if full:
                    gw.counts["requests"] += 1
                    gw.counts["refused"] += 1
                else:
                    gw.buffered_bytes += n
            if full:
                return self._refuse(Refused(429, "gateway request buffers full", retry_after=5))
            try:
                old_timeout = self.connection.gettimeout()
                deadline = time.monotonic() + UPLOAD_SECONDS
                body = bytearray(n)
                view = memoryview(body)
                try:
                    while view:
                        remaining = deadline - time.monotonic()
                        if remaining <= 0:
                            raise TimeoutError
                        self.connection.settimeout(remaining)
                        size = self.rfile.readinto1(view)
                        if not size:
                            return self._answer(400, {"error": "incomplete request body"})
                        view = view[size:]
                except TimeoutError:
                    return self._answer(408, {"error": "request body timeout"})
                finally:
                    self.connection.settimeout(old_timeout)
                return self._relay(method, body)
            finally:
                with gw.cond:
                    gw.buffered_bytes -= n

        def _relay(self, method, body):
            key = session_key(body) if body else "get"
            prio = (self.headers.get(PRIORITY_HEADER) or DEFAULT_PRIORITY).strip().lower()
            prio = prio if prio in PRIORITIES else DEFAULT_PRIORITY
            with gw.cond:
                gw.counts["requests"] += 1
            t0, tried, seq = time.time(), set(), None
            for attempt in range(1, min(len(gw.upstreams), 3) + 1):
                try:
                    u, queued, seq = gw.acquire(key, prio, tried, seq)
                except Refused as e:
                    return self._refuse(e)
                sent, fail, down, c = False, None, False, None
                try:
                    h = forwarded_headers(self.headers.items(), u)
                    h["content-length"] = str(len(body))
                    c, prefix = _http.connect(u.url, gw.upstream_timeout)
                    c.request(method, prefix + self.path, body=body or None, headers=h)
                    r = c.getresponse()
                    # a 5xx is the server's fault (mark it down); a 400/404/413 is this request on this server (the LAN box's
                    # shorter context, an endpoint it lacks): move the conversation, keep the server up
                    if attempt < min(len(gw.upstreams), 3) and len(gw.upstreams) > 1 and (r.status >= 500 or r.status in (400, 404, 413)):
                        # No connection reuse on failover. An error body can be unbounded,
                        # slow or contain echoed request data. Neither buffer it nor log it.
                        fail, down = f"upstream {r.status}", r.status >= 500
                        r.close()
                    else:
                        self.send_response(r.status)
                        for k, v in r.getheaders():
                            if k.lower() not in ("transfer-encoding", "connection", "content-length"):
                                self.send_header(k, v)
                        self.end_headers()
                        sent = True
                        while True:
                            chunk = r.read1(65536)
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            self.wfile.flush()
                        gw.log(f"to={u.name} sess={key[:8]} {method} {self.path} status={r.status} secs={time.time() - t0:.1f} prio={prio} queued={queued:.1f}")
                        return
                except Exception as e:  # noqa: BLE001 - any failure before bytes are sent moves the request to another upstream
                    fail, down = f"{type(e).__name__}: {e}", not sent
                finally:
                    if c is not None:
                        c.close()
                    # after the first byte the upstream did its part (a client that hung up is not its fault)
                    gw.release(u, failed_key=key if fail is not None and not sent else None, down=down and not sent)
                if fail is not None:
                    gw.log(f"to={u.name} sess={key[:8]} {method} {self.path} failed={fail[:320]} sent={sent}")
                    if sent:
                        return
                    tried.add(u.name)
            self._answer(502, NO_ANSWER)

        def do_POST(self):
            self._forward("POST")

        def do_GET(self):
            self._forward("GET")

    return Handler


is_loopback = _http.is_loopback


def check_bind(gw, host):
    """Refuse a listen address beyond loopback while any upstream holds a key: the key replaces the client's auth on
    every forwarded request, so anyone who could reach the port would be spending it."""
    if not is_loopback(host) and any(u.key for u in gw.upstreams):
        names = ", ".join(u.name for u in gw.upstreams if u.key)
        raise GatewayError(f"upstream key held for {names}, so the gateway listens on loopback only, not {host!r}: "
                           "it swaps that key into every request and checks no client of its own; "
                           "keep --host 127.0.0.1 (front it with an authenticating proxy), or drop key_env and let clients send their own auth")


def make_server(gw, host="127.0.0.1", port=8792):
    check_bind(gw, host)
    srv =ThreadingHTTPServer((host, port), make_handler(gw))
    srv.daemon_threads = True
    return srv


# ---- config --------------------------------------------------------------------------------------------------------
def load_config(path, env=None):
    """A Gateway from a JSON file:
    {"upstreams": [{"name", "url", "cap" | "cap_from": "bench.json", "key_env": "NAME"}], "queue_timeout", "max_queue",
     "down_secs", "sticky_wait", "log"}. `cap_from` reads the knee a bench run saved; `key_env` names an environment
    variable holding that upstream's key (a missing variable is an error: no silent keyless fallback)."""
    env = os.environ if env is None else env
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if not isinstance(d, dict) or not isinstance(d.get("upstreams"), list) or not d["upstreams"]:
        raise GatewayError(f"{path}: needs an object with a non-empty 'upstreams' list")
    ups = []
    for row in d["upstreams"]:
        if not isinstance(row, dict) or not row.get("name") or not row.get("url"):
            raise GatewayError(f"{path}: every upstream needs a name and a url")
        cap = row.get("cap")
        if cap is None and row.get("cap_from"):
            with open(row["cap_from"], encoding="utf-8") as f:
                cap = (json.load(f) or {}).get("knee")
            if cap is None:
                raise GatewayError(f"{row['cap_from']}: no knee in it (the bench found none: set 'cap' by hand)")
        key = ""
        if row.get("key_env"):
            key = env.get(row["key_env"], "")
            if not key:
                raise GatewayError(f"upstream {row['name']}: environment variable {row['key_env']} is not set")
        ups.append(Upstream(str(row["name"]), str(row["url"]), cap, key))
    opts = {k: d[k] for k in ("queue_timeout", "max_queue", "down_secs", "sticky_wait", "upstream_timeout", "max_buffer_bytes") if k in d}
    gw = Gateway(ups, **opts)
    gw.log_path = d.get("log")
    return gw
