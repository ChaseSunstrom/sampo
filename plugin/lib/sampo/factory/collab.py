"""Sampo Factory collaboration (T-10516): threads and a per-machine inbox on the hub, the agent-side pull that sends
each inbox line to its local bus exactly once, and the project's git-ref claims listed through claims.Claims.list.

The hub never takes a claim: it shows them. An agent acts on its own machine only (the parent design's decision).
The wiring is in place: the agent names "collab" in its HOOKS (agent.py) and the hub serves routes() because its MODULES
names "collab" (serve.py). The inbox route takes the machine's own token, which the hub's member authenticator does not
read: inbox() checks it through machines.Machines, and the agent passes its machine_id in the snapshot it hands the hooks.
Delivery to the bus is at least once: a deleted cursor file replays the inbox (recorded in the brief). Stdlib only. Route handlers follow
api.py's contract: handler(ctx, params, body) -> (status, json-able body), with ctx.store, ctx.actor,
ctx.audit(action, target, detail) and ctx.emit(event_type, data)."""
import contextlib
import datetime
import json
import os
import re
import sys
import threading
import time
import urllib.parse

try:
    import fcntl  # POSIX: the lock that makes two sessions on one machine take turns
except ImportError:  # pragma: no cover - no fcntl here: the in-process lock still holds
    fcntl = None

from sampo.factory.store import new_id

VERSION = 1
PAGE = 100  # inbox lines per pull
MAX_TEXT = 2000  # bus.py keeps the first 2000 characters of a message and says nothing more: the hub says so up front
MAX_ID = 128
MIN_SESSION = 6  # bus.py addresses a session by a 6+ character prefix of its id; "all" is a broadcast, never a target
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@-]{0,%d}" % (MAX_ID - 1))
# bus.py strips every character but \w and - from a session id, so only that charset can name a session exactly
_SESSION = re.compile(r"[A-Za-z0-9_-]{%d,80}" % MIN_SESSION)
# controls but tab, bidi marks, and characters that hide text. ZWNJ, ZWJ and VS15/16 stay: scripts and emoji need them
_CONTROL = re.compile(r"[\x00-\x08\x0a-\x1f\x7f-\x9f\u2028\u2029\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069"
                      r"\u00ad\u180e\u200b\u2060-\u2064\ufeff\ufe00-\ufe0d\U000e0000-\U000e007f\U000e0100-\U000e01ef]")
LOCK_WAIT_S = 20  # seconds a tick waits for another session's cursor lock before it gives up for this tick
POSTS_PER_MEMBER_HOUR = 200  # messages one member may post to an org in an hour (post_message refuses the next one, 429)
POSTS_PER_MACHINE_HOUR = 400  # and all members together to one machine: under bus.KEEP (500), so its local mail is not pushed out
CLAIMS_TTL = 5  # seconds a project's claims answer is kept: each read goes to the claims remote, and a page polls (T-13981)
_CLAIMS = {}  # project id -> (monotonic time it expires, the answer's body)

SQL = """
CREATE TABLE threads (
    id TEXT PRIMARY KEY, org_id TEXT NOT NULL, title TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE machine_orgs (
    machine_id TEXT PRIMARY KEY, org_id TEXT NOT NULL);
CREATE TABLE inbox (
    seq INTEGER PRIMARY KEY AUTOINCREMENT, thread_id TEXT NOT NULL REFERENCES threads(id),
    org_id TEXT NOT NULL, machine_id TEXT NOT NULL, to_session TEXT NOT NULL, from_member TEXT NOT NULL,
    text TEXT NOT NULL, at TEXT NOT NULL);
CREATE INDEX inbox_by_machine ON inbox (machine_id, seq);
CREATE TABLE project_repos (
    project_id TEXT PRIMARY KEY, org_id TEXT NOT NULL, root TEXT NOT NULL, remote TEXT NOT NULL,
    slug TEXT NOT NULL);
"""


def install(store):
    """Applies this module's tables once; True when they were applied now."""
    return store.ensure("collab", VERSION, SQL)


def ensure_schema(store):
    """The hub's api.make_server calls this for every route module, so the claims route and the inbox can answer."""
    return install(store)


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _valid_id(value):
    return isinstance(value, str) and _ID.fullmatch(value) is not None


def match(pattern, path):
    """{name: value} when the URL path fits a route pattern such as /api/v1/threads/{id}/messages, else None."""
    regex = "".join("(?P<%s>[^/]+)" % part[1:-1] if part.startswith("{") else re.escape(part)
                    for part in re.split(r"(\{\w+\})", pattern))
    found = re.fullmatch(regex, path)
    return found.groupdict() if found else None


def routes():
    """(method, pattern, scope, handler) for api.py. The inbox is read with a machine token (machines:report only)."""
    return [
        ("POST", "/api/v1/orgs/{org}/threads", "threads:write", create_thread),
        ("POST", "/api/v1/threads/{id}/messages", "threads:write", post_message),
        # a POST: the agent's client (agent.Client) makes POSTs only; the body carries the cursor
        ("POST", "/api/v1/machines/{id}/inbox", None, inbox),
        ("GET", "/api/v1/projects/{project}/claims", "orgs:read", claims_view),
        ("GET", "/api/v1/orgs/{org}/claims", "orgs:read", org_claims),
    ]


# these paths name no org, so api.py takes the token's own org for their pre-check; each handler then checks the org of
# the thread, the project's link or the machine (the actor's can() on that org), so no route answers across orgs
SELF_SCOPED = {("POST", "/api/v1/threads/{id}/messages"), ("GET", "/api/v1/projects/{project}/claims")}
# the inbox takes a machine token, which the hub's member authenticator cannot read: inbox() checks it itself (T-14163)
ANONYMOUS = {("POST", "/api/v1/machines/{id}/inbox")}


def create_thread(ctx, params, body):
    org = params.get("org")
    if not _valid_id(org):
        return 400, {"error": "bad org id"}
    if not ctx.actor.can("threads:write", org_id=org):
        return 403, {"error": "forbidden"}
    title = body.get("title") if isinstance(body, dict) else None
    if not isinstance(title, str) or not title.strip() or len(title) > 200 or _CONTROL.search(title):
        return 400, {"error": "title: 1 to 200 characters, no control or direction characters"}
    tid = new_id()
    with ctx.store.tx() as db:
        db.execute("INSERT INTO threads (id, org_id, title, created_at) VALUES (?, ?, ?, ?)",
                   (tid, org, title.strip(), _now()))
    ctx.audit("thread.create", tid, {"org": org})
    return 201, {"id": tid, "org": org, "title": title.strip()}


def _message_fields(body):
    """(to_machine, to_session, text) when the body is well formed, else None. The text is redacted here, as the bus
    redacts on delivery: a pasted secret is not kept in the factory's file either."""
    from sampo import core as c
    if not isinstance(body, dict):
        return None
    to_machine, to_session, text = body.get("to_machine"), body.get("to_session"), body.get("text")
    if not _valid_id(to_machine) or not isinstance(to_session, str) or not _SESSION.fullmatch(to_session) \
            or to_session == "all":
        return None
    if not isinstance(text, str) or not text.strip() or len(text) > MAX_TEXT or _CONTROL.search(text):
        return None  # bus.py shows a message as one line: a newline in it would read as a second, forged line
    redacted = c.redact_command(text)  # the basic-auth and NAME=value forms too, not only tokens
    if len(redacted) > MAX_TEXT:  # a redaction can lengthen a text: the bus limit is checked on what is kept
        return None
    return to_machine, to_session, redacted


def post_message(ctx, params, body):
    tid = params.get("id")
    row = ctx.store.query("SELECT org_id FROM threads WHERE id = ?", (tid,)) if _valid_id(tid) else []
    if not row:
        return 404, {"error": "no such thread"}
    org = row[0][0]
    if not ctx.actor.can("threads:write", org_id=org):
        return 403, {"error": "forbidden"}
    fields = _message_fields(body)
    if fields is None:
        return 400, {"error": "need to_machine, a to_session of %d+ characters (not 'all') and text (up to %d "
                              "characters)" % (MIN_SESSION, MAX_TEXT)}
    to_machine, to_session, text = fields
    # fail closed: the target machine must be registered to this thread's org (no row, or another org: 404)
    home = ctx.store.query("SELECT org_id FROM machine_orgs WHERE machine_id = ?", (to_machine,))
    if not home or home[0][0] != org:
        return 404, {"error": "no such machine in this org"}
    hour_ago = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)).strftime(
        "%Y-%m-%dT%H:%M:%S.%fZ")
    with ctx.store.tx() as db:
        # one member's flood is capped on its own: the other members' mail still goes through (T-13981)
        recent = db.execute("SELECT COUNT(*) FROM inbox WHERE org_id = ? AND from_member = ? AND at > ?",
                            (org, ctx.actor.member_id, hour_ago)).fetchone()[0]
        if recent >= POSTS_PER_MEMBER_HOUR:
            return 429, {"error": "this member has posted %d messages in the last hour: wait before posting more"
                                  % recent}
        arriving = db.execute("SELECT COUNT(*) FROM inbox WHERE org_id = ? AND machine_id = ? AND at > ?",
                              (org, to_machine, hour_ago)).fetchone()[0]
        if arriving >= POSTS_PER_MACHINE_HOUR:
            return 429, {"error": "this machine was sent %d messages in the last hour: wait before posting more"
                                  % arriving}
        seq = db.execute("INSERT INTO inbox (thread_id, org_id, machine_id, to_session, from_member, text, at) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?)",
                         (tid, org, to_machine, to_session, ctx.actor.member_id, text, _now())).lastrowid
    # the text stays out of the audit row: it is the conversation's, not the chain's
    ctx.audit("thread.message", tid, {"to_machine": to_machine, "to_session": to_session, "seq": seq})
    ctx.emit("thread.message", {"thread": tid, "machine": to_machine, "seq": seq})
    return 201, {"seq": seq, "thread": tid}


def inbox(ctx, params, body):
    """Lines for one machine after the cursor in the body ({"after": n}), oldest first. Only the machine's own token,
    bound to its org, may read it: a token that names no machine or org, or another machine's, gets 403; no valid
    machine token gets 401. The route is anonymous (ANONYMOUS), so the machine token is checked here, as machines.report
    checks its own: the member authenticator in authn reads only <id>.<secret> tokens and refuses a machine's."""
    from sampo.factory import machines  # lazily: machines imports this module
    mid = params.get("id")
    if not _valid_id(mid):
        return 400, {"error": "bad machine id"}
    actor = ctx.actor if getattr(ctx.actor, "machine_id", None) else None
    if actor is None:
        try:
            actor = machines.Machines(ctx.store).authenticate(machines._secret(ctx.bearer))
        except machines.Denied:
            return 401, {"error": "a machine token is required"}
    org = getattr(actor, "org_id", None)
    if actor.machine_id != mid or "machines:report" not in actor.scopes or not _valid_id(org):
        return 403, {"error": "forbidden"}
    after = body.get("after", 0) if isinstance(body, dict) else None
    # a bool is an int in Python, and a cursor past SQLite's 63-bit integers is not a sequence number
    if type(after) is not int or after < 0 or after > _MAX_SEQ:
        return 400, {"error": "after must be a sequence number"}
    # a cursor past the newest line this machine holds came from another history (the hub was restored or reset and its
    # sequence restarted): the lines after it would be skipped, so the pull replays from zero and says so
    top = max([row[0] or 0 for row in ctx.store.query("SELECT MAX(seq) FROM inbox WHERE machine_id = ? AND org_id = ?",
                                                      (mid, org))] or [0])
    reset = after > top
    if reset:
        after = 0
    rows = ctx.store.query("SELECT seq, thread_id, to_session, from_member, text, at FROM inbox "
                           "WHERE machine_id = ? AND org_id = ? AND seq > ? ORDER BY seq LIMIT ?",
                           (mid, org, after, PAGE))
    messages = [{"seq": seq, "thread": thread, "to_session": to, "from": who, "text": text, "at": at}
                for seq, thread, to, who, text, at in rows]
    return 200, {"messages": messages, "after": messages[-1]["seq"] if messages else after, "reset": reset}


def _inbox_budget(store, params, bearer):
    """An inbox read counts for its machine, as its reports do, not for the proxy's address (api.py, limit_key)."""
    from sampo.factory import machines
    return machines._report_budget(store, params, bearer)


inbox.limit_key = _inbox_budget


def register_machine(store, org_id, machine_id):
    """Enrollment's side (T-10510 calls it when a machine enrolls): the one org a machine belongs to. A machine
    already registered to another org is refused, never moved."""
    if not _valid_id(org_id) or not _valid_id(machine_id):
        raise ValueError("org and machine ids are needed")
    with store.tx() as db:
        row = db.execute("SELECT org_id FROM machine_orgs WHERE machine_id = ?", (machine_id,)).fetchone()
        if row and row[0] != org_id:
            raise ValueError("machine %s belongs to another org" % machine_id)
        db.execute("INSERT OR IGNORE INTO machine_orgs (machine_id, org_id) VALUES (?, ?)", (machine_id, org_id))


def remote_carries_credential(remote):
    """True when a git remote's URL holds a secret. Scheme URLs: any user part of an http(s) URL (a bare token is one
    there), and user:password in any other scheme. scp-style [user[:secret]@]host:path: a user part with a colon. A
    plain login user (git@host:path, ssh://git@host/path) is no secret and is allowed."""
    text = str(remote)
    if "://" in text:
        parts = urllib.parse.urlsplit(text)
        userinfo, at, _ = parts.netloc.rpartition("@")
        if not at:
            return False
        return parts.scheme.lower() in ("http", "https") or ":" in userinfo
    userinfo, at, _ = text.partition("@")
    return bool(at) and "/" not in userinfo and ":" in userinfo


def _remote_url(repo):
    """The URL a claims remote stands for: the clone's own for a name such as origin, else what was given."""
    got = repo._git("remote", "get-url", "--", repo.remote)
    return (got.stdout.strip() if got.returncode == 0 else "") or repo.remote


def _shared_with(store, org_id, repo):
    """The project of another org whose link reads the same claims as repo would: the same folder, the same first commit
    (slug) or the same remote. None when there is none."""
    from sampo import claims
    url, root = _remote_url(repo), os.path.realpath(repo.root)
    for pid, other, remote, slug in store.query("SELECT project_id, root, remote, slug FROM project_repos WHERE org_id != ?",
                                                (org_id,)):
        if os.path.realpath(other) == root or (slug == repo.slug and slug != "noroot") \
                or _remote_url(claims.Claims(other, remote=remote, slug=slug)) == url:
            return pid
    return None


def link_project_repo(store, org_id, project_id, root, remote, shared=False):
    """Operator side, not a route: the local clone and the remote a project's claims are read from. The hub never
    takes a path from an API request. The claims namespace (slug) is fixed here, from the clone as it is now, so a
    later change to the clone's HEAD cannot move the project's claims to another namespace. A repository another org's
    project is linked to is refused unless shared says so: that org's readers would see the first one's claims."""
    from sampo import claims
    if not _valid_id(org_id) or not _valid_id(project_id) or not root or not remote:
        raise ValueError("org, project, root and remote are needed")
    if remote_carries_credential(remote):
        raise ValueError("the remote's URL carries a user or token: link it by a remote without credentials")
    repo = claims.Claims(root, remote=remote)
    top = repo._git("rev-parse", "--show-prefix")  # empty at a repo's own root, bare or not
    if top.returncode or top.stdout.strip():  # T-14163: a plain folder, or one inside another repo, whose claims it would show
        raise ValueError("%s is not the root of a git repository" % root)
    slug = repo.slug  # "noroot" before the first commit: claims_view replaces it once there is one
    held = None if shared else _shared_with(store, org_id, repo)
    if held:
        raise ValueError("this repository is linked to project %s of another org, whose claims this org's readers would see: "
                         "--shared links it to both" % held)
    with store.tx() as db:
        owner = db.execute("SELECT org_id FROM project_repos WHERE project_id = ?", (project_id,)).fetchone()
        if owner and owner[0] != org_id:  # a project's claims never move to another org's link
            raise ValueError("project %s is already linked to another org" % project_id)
        db.execute("INSERT OR REPLACE INTO project_repos (project_id, org_id, root, remote, slug) "
                   "VALUES (?, ?, ?, ?, ?)", (project_id, org_id, str(root), str(remote), slug))


def claims_view(ctx, params, body):
    """A project's git-ref claims as claims.Claims.list reads them: shown, never taken."""
    pid = params.get("project")
    row = ctx.store.query("SELECT org_id, root, remote, slug FROM project_repos WHERE project_id = ?", (pid,)) \
        if _valid_id(pid) else []
    # one answer for "no such link" and "not yours": a caller without orgs:read cannot tell a project exists (review finding)
    if not row or not ctx.actor.can("orgs:read", org_id=row[0][0]):
        return 404, {"error": "no repo linked to this project"}
    org, root, remote, slug = row[0]
    key = (pid, org, root, remote)  # a relink to another clone or remote is another answer, never the old cached one
    hit = _CLAIMS.get(key)  # the caller is checked above; only the remote's answer is kept for CLAIMS_TTL
    if hit is not None and hit[0] > time.monotonic():
        return 200, hit[1]
    from sampo import claims  # imported here: the hub's import stays light
    if slug == "noroot":
        # linked before its first commit: the placeholder is replaced once the folder has one, then kept
        slug = claims.Claims(root, remote=remote).slug
        if slug != "noroot":
            with ctx.store.tx() as db:
                db.execute("UPDATE project_repos SET slug = ? WHERE project_id = ?", (slug, pid))
    repo = claims.Claims(root, remote=remote, slug=slug)
    if repo.slug == "noroot":
        return 409, {"error": "the linked folder is not a git repository with commits"}
    listed = repo.list()
    if listed is None:
        return 503, {"error": "the claims remote can't be reached"}
    keep = ("key", "machine", "name", "session", "at", "until", "expired")
    body = {"project": pid, "claims": [{k: r.get(k) for k in keep} for r in listed]}
    _CLAIMS[key] = (time.monotonic() + CLAIMS_TTL, body)
    return 200, body


def org_claims(ctx, params, body):
    """The Factory page's Claims view (T-11261): each linked project of the org with its claims, or why they can't be read,
    in one answer: a project that can't be read says so and the others still show.
    ponytail: one git read per linked project not read in the last CLAIMS_TTL, in turn."""
    org = params.get("org")
    if not ctx.actor.can("orgs:read", org_id=org):
        return 404, {"error": "no such org"}
    out = []
    for pid, name in ctx.store.query("SELECT r.project_id, COALESCE(p.name, r.project_id) FROM project_repos r LEFT JOIN "
                                     "projects p ON p.id = r.project_id WHERE r.org_id = ? ORDER BY 2", (org,)):
        got = claims_view(ctx, {"project": pid}, None)[1]
        out.append({"id": pid, "name": name, "claims": got.get("claims", []), "error": got.get("error")})
    return 200, {"projects": out}


def _bus_send(to, text, kind="note", sender=None):
    from sampo import bus
    return bus.send(to, text, kind=kind, sender=sender)


def _default_cursor_path(mid):
    from sampo import core as c
    return os.path.join(c.state_dir(), "factory", "collab-cursor-%s.json" % re.sub(r"[^A-Za-z0-9_.-]", "_", mid))


_MEM_CURSOR = {}  # path -> the cursor this process reached, for a save that failed (the next tick must not re-send)
_LOCKS = {}  # path -> a lock: two ticks in one process must not send the same line twice
_LOCKS_GUARD = threading.Lock()
_MAX_SEQ = 2 ** 63 - 1  # SQLite's INTEGER limit: a larger cursor can't name a row


def _cursor_lock(path):
    with _LOCKS_GUARD:
        return _LOCKS.setdefault(path, threading.Lock())


@contextlib.contextmanager
def _held(lock):
    """The in-process lock with the same bound as the file lock: a tick that can't get it in LOCK_WAIT_S gives up."""
    if not lock.acquire(timeout=LOCK_WAIT_S):
        raise TimeoutError("this cursor is busy in another thread; this tick gives up")
    try:
        yield
    finally:
        lock.release()


@contextlib.contextmanager
def _file_lock(path):
    """flock on a sidecar of the cursor file: two processes on one machine (two sessions) take turns on the read-send-save
    cycle, so neither reads the cursor the other is about to save and sends its lines again. Each open() is its own lock,
    so threads in one process exclude each other too. The wait is bounded: a hub that stalls inside another session's
    POST holds the lock, and this session's tick gives up (TimeoutError, which agent_tick reports) instead of hanging."""
    if fcntl is None:
        yield
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)  # abspath: a relative path has a folder too
    from sampo import core
    with open(path + ".lock", "a", opener=core.lock_opener) as handle:
        deadline = time.monotonic() + LOCK_WAIT_S
        while True:
            try:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise TimeoutError("the cursor is held by another session; this tick gives up") from None
                time.sleep(0.05)
        try:
            yield
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


FALLBACK_SUFFIX = ".fallback"  # the cursor beside the cursor file, written when the file itself cannot be (T-14163)


def _read_cursor(path):
    """The sequence a cursor file holds: 0 for a missing file. A file that exists but can't be read or parsed raises:
    starting from 0 would re-send the machine's whole inbox history to its bus."""
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        return 0
    try:
        saved = json.loads(text)["after"]
        if type(saved) is not int or not 0 <= saved <= _MAX_SEQ:
            raise ValueError("not a sequence number")
    except (ValueError, KeyError, TypeError, OverflowError) as exc:
        raise ValueError("saved cursor %s is unreadable, not re-sending from zero: %s" % (path, exc)) from exc
    return saved


def _load_cursor(path):
    """The saved cursor: the newest of the cursor file, its fallback and what this process reached (a failed save)."""
    saved = max(_read_cursor(path), _read_cursor(path + FALLBACK_SUFFIX))
    return max(saved, _MEM_CURSOR.get(path, 0))


def _save_cursor(path, after):
    """Save the cursor. When the file cannot be written, the fallback beside it is (the next session reads it); a save
    that lands clears the fallback, so an older one never outruns a reset to zero."""
    from sampo import core as c
    text = json.dumps({"after": after})
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        c.write_atomic(path, text)
    except OSError:
        c.write_atomic(path + FALLBACK_SUFFIX, text)  # raises when this fails too: the caller keeps it in memory
        raise
    with contextlib.suppress(FileNotFoundError):
        os.remove(path + FALLBACK_SUFFIX)


def _lines(page):
    """The page's messages, each checked: a malformed answer raises ValueError, which agent_tick reports."""
    if not isinstance(page, dict) or not isinstance(page.get("messages", []), list):
        raise ValueError("inbox answer is not a page")
    lines = page.get("messages", [])
    for line in lines:
        if not isinstance(line, dict) or not isinstance(line.get("seq"), int) \
                or not isinstance(line.get("to_session"), str) or not isinstance(line.get("text"), str):
            raise ValueError("inbox line is malformed")
        # the hub checks this on the way in; the agent checks it again, so a line can never reach the bus as a broadcast
        if line["to_session"] == "all" or not _SESSION.fullmatch(line["to_session"]):
            raise ValueError("inbox line names no single session")
    return lines


def agent_tick(client, snapshot, sender=None, cursor_path=None):
    """The agent's pull, once per tick: fetch this machine's inbox after its saved cursor and send each line to its
    bus. The cursor is saved after each send returns, so a restarted agent resumes where it stopped; a failed send is
    retried next tick and never skipped. Returns the number of lines sent. Never raises into the agent loop: a failure
    goes to stderr and the next tick retries from the saved cursor."""
    mid = (snapshot or {}).get("machine_id")
    if not mid:
        return 0
    from sampo.bus import RELAY_PREFIX  # T-11294: the one prefix bus.render frames as untrusted text
    send = sender or _bus_send
    path = cursor_path or _default_cursor_path(mid)
    sent = 0
    try:  # the locks are inside the try: a lock not had in time or a path that can't be opened is a failed tick
        with _held(_cursor_lock(path)), _file_lock(path):  # one cycle at a time per cursor: in a thread, and across
            cursor = _load_cursor(path)                    # processes, where two sessions on one machine take turns
            # a POST with the cursor in the body: agent.Client has no other verb
            page = client.post("/api/v1/machines/%s/inbox" % urllib.parse.quote(mid, safe=""), {"after": cursor})
            if isinstance(page, dict) and page.get("reset") is True:  # the hub's history was reset: replay from zero
                cursor = 0
                _MEM_CURSOR.pop(path, None)
                try:
                    _save_cursor(path, 0)
                except OSError as exc:
                    sys.stderr.write("factory collab: cursor reset not saved: %s\n" % str(exc)[:200])
            for line in _lines(page):
                # the poster travels as RELAY_PREFIX plus 6 characters of its member id: bus.py shows 8, and the prefix
                # keeps it from reading as a local session id (and marks the line untrusted there)
                send(line["to_session"], line["text"], kind="note",
                     sender=RELAY_PREFIX + (str(line.get("from", "")) or "unknown")[:6])
                cursor = line["seq"]
                _MEM_CURSOR[path] = max(_MEM_CURSOR.get(path, 0), cursor)
                try:
                    _save_cursor(path, cursor)
                except OSError as exc:
                    # the line was sent: keep the cursor in memory so the next tick never sends it again
                    sys.stderr.write("factory collab: cursor not saved, kept in memory: %s\n" % str(exc)[:200])
                sent += 1
    except Exception as exc:  # the agent loop must survive any failure here; the cursor keeps the retry safe
        sys.stderr.write("factory collab: pull failed, retrying next tick: %s\n" % str(exc)[:200])
    return sent
