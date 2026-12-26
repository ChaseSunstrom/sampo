"""The Factory machine agent (T-10513): the same package on every machine. It enrolls once with an enrollment token,
keeps the machine token in a 0600 state file, and every tick posts a live.report() snapshot to the hub (its usage rows
only once posted: _unposted) and then runs each hook in HOOKS. Stdlib only (urllib); every network call has a timeout.

A tick never raises: a hub outage, a refused enrollment, a snapshot error or a broken hook is logged and the loop goes
on to the next tick. A hook module that does not exist yet (collab, deploy) is skipped quietly."""
import contextlib
import fcntl
import hmac
import http.client
import importlib
import json
import logging
import os
import secrets
import socket
import stat
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

HOOKS = ("collab", "deploy", "orders", "commits")
INTERVAL_S = 15
ENROLL_WAIT_S = 30  # T-14049: how long a tick waits for another agent's enrollment on the same state file
REPORT_S = 60  # T-13981: how long a built live report is posted again before the next build
TIMEOUT_S = 10
NOTE_EVERY_S = 3600  # a state that repeats every tick (no token, a hub that forgot this machine) is logged this often
STATE_NAME = "factory-agent.json"
PREVIOUS = ".previous"  # beside the state file: the enrollment the hub no longer takes (T-13982)
_clock = time.monotonic

log = logging.getLogger("sampo.factory.agent")


class HubError(OSError):
    """The hub is unreachable, answered with an error status, or sent something that is not JSON. status is the HTTP
    code when the hub answered with one (401: it no longer knows this machine), and the 2xx when it answered a reply
    it could not read (not JSON, or larger than MAX_REPLY): the request reached the hub, so the caller may treat it as
    sent. An OSError, so a hook's network handler catches it with the other transport errors. refused is True when
    nothing accepted the connection (the port is closed, or the name does not resolve): no process, friendly or not,
    received the request (T-13551 review)."""

    def __init__(self, msg, status=None, refused=False):
        super().__init__(msg)
        self.status = status
        self.refused = refused


def default_state_path():
    from sampo import core
    return os.path.join(core.state_dir(), STATE_NAME)


def _live_report():
    """The snapshot each tick posts: live.report(), which is live.machine() (sessions, projects, every live session)
    plus the lanes, trains, task counts and usage rows the Factory's views read (T-12236). It is the machine's live
    report: the richer shape, not a second, separately maintained one."""
    from sampo import live
    return live.report()


def _snapshot(a):
    """The snapshot this tick posts. T-13981: the live report is kept REPORT_S seconds, so the 15 s tick stays the
    machine's heartbeat and one tick in four pays for a build (before: one build a tick, and the agent used 2,700 CPU
    seconds in 8.4 hours, 9% of a core). A project added, removed, marked sensitive or grown unreadable ends the kept
    report at once: what must be hidden never waits. A caller's own snapshot_fn is called every tick."""
    if not a.report_s:
        return a.snapshot_fn()
    from sampo import live
    key = live.report_key()
    if a.kept is None or a.kept[0] != key or _clock() - a.kept[1] >= a.report_s:
        a.kept = (key, _clock(), a.snapshot_fn())
    return a.kept[2]


MAX_REPLY = 1 << 20
LOOPBACK = ("127.0.0.1", "localhost", "::1")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect is an error, not a hop: the bearer token must never follow a Location to another host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


# ponytail: no proxy at all (an empty ProxyHandler, so an http_proxy in the environment never sees the token or a
# loopback hub); the hub is reached directly. A proxy for the hub needs a per-host bypass, added when one is needed.
_PROXY = urllib.request.ProxyHandler({})  # kept by name: CPython 3.14 no longer lists a handler that adds no route
_OPENER = urllib.request.build_opener(_PROXY, _NoRedirect)


def _redact_values(v, redact):
    """Each string value of a JSON body through redact; keys and numbers are kept as they are."""
    if isinstance(v, str):
        return redact(v)
    if isinstance(v, dict):
        return {k: _redact_values(x, redact) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_redact_values(x, redact) for x in v]
    return v


class Client:
    """One POST per call, with a timeout; the bearer token is sent once the agent has one. Plain http is allowed
    only to loopback: the token never crosses the network in clear."""

    def __init__(self, base_url, token=None, timeout=TIMEOUT_S):
        parts = urllib.parse.urlsplit(base_url)
        if parts.scheme == "http" and parts.hostname not in LOOPBACK:
            raise ValueError("factory agent: the hub URL must be https (plain http is for loopback only)")
        if parts.scheme not in ("http", "https"):
            raise ValueError("factory agent: the hub URL must be http or https")
        self.base = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout

    def post(self, path, body, auth=True):
        from sampo import core
        headers = {"Content-Type": "application/json"}
        if self.token and auth:
            headers["Authorization"] = f"Bearer {self.token}"
        # T-5288: the hub is not this machine, so the body's text (andon replies, paths, addresses) goes out through
        # redact_local. It runs on each string value before json.dumps, so a term holding a quote, backslash or newline
        # matches its raw text. The dump keeps the default ASCII escapes: the wire format is unchanged, and a lone
        # surrogate (a non-UTF-8 name) is escaped rather than failing the encode. The bearer token travels in a header.
        terms = core.private_terms()
        data = json.dumps(_redact_values(body, lambda s: core.redact_local(s, terms))).encode()
        req = urllib.request.Request(self.base + path, data=data, method="POST", headers=headers)
        try:
            with _OPENER.open(req, timeout=self.timeout) as r:
                status = r.status
                raw = r.read(MAX_REPLY + 1)
        except urllib.error.HTTPError as e:  # before URLError: HTTPError is a subclass of it
            with contextlib.suppress(OSError, http.client.HTTPException):
                e.close()
            raise HubError(f"{path}: HTTP {e.code}", status=e.code) from e
        except (urllib.error.URLError, http.client.HTTPException, OSError) as e:
            why = getattr(e, "reason", e)
            raise HubError(f"{path}: {e}", refused=isinstance(why, (ConnectionRefusedError, socket.gaierror))) from e
        # status is the 2xx the hub sent with a reply it could not use: the request was delivered (T-14195)
        if len(raw) > MAX_REPLY:
            raise HubError(f"{path}: reply larger than {MAX_REPLY} bytes", status=status)
        try:
            return json.loads(raw or b"{}")
        except ValueError as e:
            raise HubError(f"{path}: reply is not JSON", status=status) from e


def load_state(path):
    try:
        with open(path) as f:
            st = json.load(f)
    except (OSError, ValueError):
        return None
    if isinstance(st, dict) and all(isinstance(st.get(k), str) and st[k] for k in ("machine_id", "token")):
        return st  # both text: a number or a list in the file would fail the proof on every tick (T-13551 review)
    return None


def save_state(path, st):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".agent-", suffix=".tmp")  # mkstemp makes it 0600
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(st, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


class Agent:
    def __init__(self, base_url, state_path=None, enrollment_token=None, name=None, snapshot_fn=None,
                 timeout=TIMEOUT_S):
        self.client = Client(base_url, timeout=timeout)
        self.state_path = state_path or default_state_path()
        self.enrollment_token = enrollment_token
        self.name = name or socket.gethostname()
        self.snapshot_fn = snapshot_fn or _live_report
        self.report_s = 0 if snapshot_fn else REPORT_S
        self.kept = None  # (live.report_key(), when it was built, the report)
        self.state = load_state(self.state_path)
        if self.state:
            self.client.token = self.state["token"]
        self.posted = None  # (machine_id, the usage ids of the last window this agent posted to the hub)
        self.verified = False  # this process has seen the hub confirm this machine (enrolled it, or acked its report)
        self._noted = {}  # log key -> the last time its line was written (see _note)


def _note(a, key, msg, *args):
    """A warning, at most once an hour for this key: a state that repeats on every tick is one line, not one a tick."""
    now = _clock()
    last = a._noted.get(key)
    if last is None or now - last >= NOTE_EVERY_S:
        a._noted[key] = now
        log.warning(msg, *args)


def _prove_enrollment(a):
    """T-13545: before the single-use enrollment token is sent, the hub answers a nonce with an HMAC keyed by the hash of
    that token (machines.proof, in the enrollment slot). Only the hub holding the unused row can answer, so a stranger on
    the port never receives the token. The request carries the first 32 digits of the hash, not the hash, so a stranger
    cannot sign with it. Raises HubIdentityError for a wrong or missing proof, HubTooOldError for a hub with no such
    route, HubError otherwise (a 401: the hub has no unused, unexpired row for this token)."""
    from sampo.factory import machines
    nonce = secrets.token_hex(16)
    try:
        reply = a.client.post(machines.ENROLL_CHALLENGE_PATH,
                              {"nonce": nonce, "ref": machines.enroll_ref(a.enrollment_token)}, auth=False)
    except HubError as e:
        if e.status == 404:  # the route is missing: a hub built before this agent
            raise HubTooOldError("the hub answered 404 to the enrollment challenge route (%s)"
                                 % machines.ENROLL_CHALLENGE_PATH, status=404) from e
        raise
    given = reply.get("proof") if isinstance(reply, dict) else None
    want = machines.proof(a.enrollment_token, machines.ENROLL_MAC_ID, nonce)
    if not isinstance(given, str) or not hmac.compare_digest(given.encode("utf-8", "replace"), want.encode("ascii")):
        raise HubIdentityError("the server at %s did not prove it holds this enrollment token" % a.client.base)


def _ensure_enrolled(a):
    if a.state:
        return True
    if not a.enrollment_token:
        return _enroll(a)
    # T-14049: two agents on one state file take turns, and the second reads the machine the first enrolled: without the
    # lock each enrolled its own and the file kept only the last. The sidecar is never unlinked, so both lock one inode.
    try:
        os.makedirs(os.path.dirname(os.path.abspath(a.state_path)), exist_ok=True)
        lock = os.open(a.state_path + ".lock", os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    except OSError:  # no folder to lock in: no second agent can share a state file there, and save_state says what is wrong
        return _enroll(a)
    try:
        _take(lock)
        a.state = load_state(a.state_path)
        if a.state:
            a.client.token = a.state["token"]
            return True
        return _enroll(a)
    finally:
        os.close(lock)  # closing releases it


def _take(lock):
    """The enrollment lock, waited for at most ENROLL_WAIT_S: a stuck holder makes this tick fail, never hang."""
    end = time.monotonic() + ENROLL_WAIT_S
    while True:
        try:
            return fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            if time.monotonic() >= end:
                raise HubError("another factory agent is enrolling on this state file; trying again next tick") from None
            time.sleep(0.05)


def _enroll(a):
    if not a.enrollment_token:
        # the agent unit holds no token (it is never written into a unit): name the command that enrolls again
        _note(a, "no-token", "factory agent: not enrolled and no enrollment token: run `SAMPO_FACTORY_HUB_URL=%s "
              "SAMPO_FACTORY_ENROLLMENT_TOKEN=<token> sampo factory agent` to enroll this machine", a.client.base)
        return False
    _prove_enrollment(a)  # the token leaves this process only once the hub has answered for it (T-13545)
    reply = a.client.post("/api/v1/enroll", dict({"enrollment_token": a.enrollment_token, "name": a.name}, **_previous(a)))
    if not isinstance(reply, dict) or not reply.get("machine_id") or not reply.get("token"):
        raise HubError("/api/v1/enroll: the reply has no machine_id or token")  # a short reply is a failed enroll, not a crash
    st = {"machine_id": reply["machine_id"], "token": reply["token"]}
    a.state = st  # kept in memory first: a failed save must not make the next tick enroll again
    a.client.token = st["token"]
    a.verified = True  # the hub answered our enrollment token: it is the hub this agent was configured for
    save_state(a.state_path, st)  # an unsaved state is not an enrollment a restart keeps: the OSError propagates
    with contextlib.suppress(OSError):
        os.unlink(a.state_path + PREVIOUS)
    log.info("factory agent: enrolled as %s", st["machine_id"])
    return True


def _previous(a):
    """T-13982: what proves to the hub that this box was enrolled before, so it renews that machine's row instead of
    adding a second one: the old id, and an HMAC keyed by the old token's hash over this one-time enrollment token. The
    old token itself is not sent. {} for a box that was never enrolled."""
    from sampo.factory import machines
    held = load_state(a.state_path + PREVIOUS)
    if held is None:
        return {}
    return {"previous": {"machine_id": held["machine_id"],
                         "proof": machines.renewal_proof(held["token"], held["machine_id"], a.enrollment_token)}}


def _run_hooks(a, snap, client=None):
    client = a.client if client is None else client
    for name in HOOKS:
        try:
            mod = importlib.import_module(f"sampo.factory.{name}")
        except Exception as e:
            if not (isinstance(e, ModuleNotFoundError) and e.name == f"sampo.factory.{name}"):  # else: not built yet
                log.exception("factory agent: hook %s failed to import", name)
            continue
        fn = getattr(mod, "agent_tick", None)
        if fn is None:
            continue
        try:
            fn(client, snap)
        except Exception:
            log.exception("factory agent: hook %s raised", name)


def _unposted(a, snap):
    """The snapshot to post, with its usage window cut to the rows this agent has not posted to this machine yet. The
    spend window is the newest rows, so each tick would send the same rows again (T-12236 review: about 39 KB every 15 s
    for nothing, each row a no-op INSERT at the hub). Returns (body, window ids): the ids are kept only once the post is
    confirmed, so a failed post is sent again. snap itself is not changed (the hooks read it)."""
    window = [r for r in snap.get("usage") or [] if isinstance(r, dict)]
    seen = a.posted[1] if a.posted and a.posted[0] == a.state["machine_id"] else frozenset()
    fresh = [r for r in window if r.get("id") not in seen]
    return dict(snap, usage=fresh), frozenset(r.get("id") for r in window)


class HubIdentityError(HubError):
    """The server on the hub's address could not prove it holds this machine's token hash."""


class HubTooOldError(HubError):
    """The hub has no challenge route: it was built before this agent (404). The report is not sent either way."""


def _prove_hub(a):
    """T-12748: before the machine token leaves this process, the hub answers a challenge that carries no token: an
    HMAC of a fresh nonce keyed by the hash of this machine's token (machines.proof), which only the hub that enrolled
    the machine holds. A process that binds the hub's port while the hub is down cannot answer, so it never receives the
    token. Raises HubIdentityError for a wrong or missing proof, HubError (the hub's own 401 included) otherwise."""
    from sampo.factory import machines
    nonce = secrets.token_hex(16)
    try:
        reply = a.client.post(f"/api/v1/machines/{a.state['machine_id']}/challenge", {"nonce": nonce}, auth=False)
    except HubError as e:
        if e.status == 404:  # the route is missing: a hub built before this agent (not a 401: that hub knows the route)
            raise HubTooOldError("the hub answered 404 to the challenge route (/api/v1/machines/{id}/challenge)",
                                 status=404) from e
        raise
    given = reply.get("proof") if isinstance(reply, dict) else None
    want = machines.proof(a.state["token"], a.state["machine_id"], nonce)
    if not isinstance(given, str) or not hmac.compare_digest(given.encode("utf-8", "replace"), want.encode("ascii")):
        raise HubIdentityError("the server at %s did not prove it is the hub that enrolled this machine" % a.client.base)
    a.verified = True  # the hub holds this machine's token hash: its 401 can be believed


def tick(a):
    """One pass: snapshot, enroll if needed, prove the hub, post the snapshot, run the hooks. Returns True when the
    snapshot was posted. Never raises. A hub that does not prove itself (T-12748) gets neither the token nor the hooks'
    posts: with this machine enrolled, nothing carrying its token leaves a tick whose challenge failed. A refused
    challenge (nothing listens) is not proof either: the hooks run, with a client that sends no token."""
    snap = None
    posted = False
    proved = True
    refused = False
    try:
        snap = _snapshot(a)
    except Exception:
        log.exception("factory agent: snapshot failed")
    try:
        if a.state is None and a.enrollment_token:
            proved = False  # no hook runs before this hub has answered for the enrollment token (T-13545)
        if _ensure_enrolled(a):
            proved = False
            try:
                _prove_hub(a)
            except HubError as e:
                refused = e.refused  # nothing listens (a hub that is down): the hooks run, but may not carry the token
                raise
            proved = True
            if snap is not None:
                body, window = _unposted(a, snap)
                from sampo.factory import orders
                if taken := orders.reported():  # T-12761: what the hub's page may offer for this machine
                    body = dict(body, orders=taken, **({"held": kept} if (kept := orders.held()) else {}))
                from sampo.factory import deploy_jobs
                if places := deploy_jobs.reported():  # T-12211: where the hub may deploy to on this machine
                    body = dict(body, targets=places)
                reply = a.client.post(f"/api/v1/machines/{a.state['machine_id']}/report", body)
                if isinstance(reply, dict) and reply.get("ok") is True and reply.get("machine_id") == a.state["machine_id"]:
                    a.verified = True  # the hub's ack names this machine: this hub is the one that enrolled it
                a.posted = (a.state["machine_id"], window)
                posted = True
    except HubIdentityError as e:
        _note(a, "identity", "factory agent: %s; no token was sent (a stranger may hold the port)", e)
    except HubTooOldError as e:
        _note(a, "no-challenge", "factory agent: %s; the machine token was not sent: upgrade the hub at %s first (this "
              "agent proves the hub before it reports, T-12748)", e, a.client.base)
    except HubError as e:
        if e.status == 401 and a.state is not None:  # the hub no longer knows this machine
            if _forget(a):  # a hub that confirmed this machine forgot it: enroll again (when a token is set)
                log.warning("factory agent: the hub no longer knows this machine (HTTP 401): its saved enrollment is dropped")
            else:  # an answer this agent cannot tie to the hub (a stranger on the port, or a restart): the token stays
                _note(a, "401", "factory agent: the hub answered 401 but has not confirmed this machine in this run, so "
                      "the saved enrollment %s is kept; if the hub forgot the machine, add .previous to that file's name and run "
                      "`SAMPO_FACTORY_HUB_URL=%s SAMPO_FACTORY_ENROLLMENT_TOKEN=<token> sampo factory agent`",
                      a.state_path, a.client.base)
        elif e.status == 401:  # not enrolled, and the hub refused the enrollment token: spent, expired or unknown here
            _note(a, "spent-token", "factory agent: the hub refused this enrollment token (spent, expired or unknown): "
                  "enroll with a new one: `SAMPO_FACTORY_HUB_URL=%s SAMPO_FACTORY_ENROLLMENT_TOKEN=<token> sampo "
                  "factory agent`", a.client.base)
        else:
            log.warning("factory agent: hub unreachable: %s", e)
    except Exception:
        log.exception("factory agent: report failed")
    if proved or refused:
        # the hooks name their machine by the snapshot's machine_id (collab.agent_tick): the report never carried it. Only a
        # proved hub is told which machine it is (S-04): an unproved one gets the snapshot as it was, and collab returns 0
        hook_snap = dict(snap, machine_id=a.state["machine_id"]) if snap is not None and a.state and proved else snap
        # refused is not proof: a stranger may bind the port before a hook posts, so it gets the hooks' posts with no token
        _run_hooks(a, hook_snap, a.client if proved else _tokenless(a.client))
    return posted


def _tokenless(client):
    """The same hub client with no bearer token (T-12748): the hooks' client when the hub has not proved itself."""
    return Client(client.base, timeout=client.timeout)


def _forget(a, hub_verified=False):
    """The hub answered 401: it no longer knows this machine. Only a verified hub can make the agent forget: one this
    process has seen confirm the machine, or the caller's (install's hub probe). Otherwise nothing changes and it
    returns False, so an impostor's 401 cannot delete the machine token (T-12236 review). A verified 401 drops the
    enrollment, and its file is removed only when it is a regular file that still holds that enrollment: a state path
    that names some other file removes nothing (T-12236 review)."""
    if not (hub_verified or a.verified):
        return False
    held, a.state = a.state, None
    a.client.token = None
    a.verified = False
    with contextlib.suppress(OSError):
        if held and stat.S_ISREG(os.lstat(a.state_path).st_mode) and load_state(a.state_path) == held:
            os.replace(a.state_path, a.state_path + PREVIOUS)  # kept beside it, 0600: the next enrollment renews its row
    return True


def run(a, interval=INTERVAL_S, stop=None):
    """The loop: tick, then wait `interval` seconds. `stop` is a threading.Event (T-12236: SIGTERM and SIGINT set it, and
    the wait ends at once, so the verb returns without a full interval) or a callable checked after each tick. Returns
    once it is set; with no stop it runs until the process ends. The wait is never under 1 second, so a zero or negative
    interval cannot spin the loop against the hub."""
    interval = max(1, float(interval))   # a string interval is read as seconds, not a TypeError (T-12349)
    while True:
        tick(a)
        if isinstance(stop, threading.Event):
            if stop.wait(interval):
                return
            continue
        if stop is not None and stop():
            return
        time.sleep(interval)


def main(env=None, state_path=None, snapshot_fn=None, stop=None):
    """The machine agent's entry point (python -m sampo.factory.agent): the hub URL and the enrollment token come from
    SAMPO_FACTORY_HUB_URL and SAMPO_FACTORY_ENROLLMENT_TOKEN. Returns the exit status."""
    env = os.environ if env is None else env
    # T-12766: core.mirror_env moves SAMPO_X to FOREMAN_X when sampo starts, so both names are read
    base_url = env.get("SAMPO_FACTORY_HUB_URL") or env.get("FOREMAN_FACTORY_HUB_URL")
    if not base_url:
        log.error("factory agent: set SAMPO_FACTORY_HUB_URL (and SAMPO_FACTORY_ENROLLMENT_TOKEN on first run)")
        return 2
    a = Agent(base_url, state_path=state_path, enrollment_token=env.get("SAMPO_FACTORY_ENROLLMENT_TOKEN")
              or env.get("FOREMAN_FACTORY_ENROLLMENT_TOKEN") or None,
              snapshot_fn=snapshot_fn)
    run(a, stop=stop)
    return 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    sys.exit(main())
