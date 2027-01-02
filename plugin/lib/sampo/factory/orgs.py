"""Sampo Factory organizations (T-10508, child c4): orgs, teams, members with roles, projects and their repos, and the
one-time first-owner bootstrap token. Owns its tables (ensure_schema through Store.ensure).

Route contract (T-6407, api.py): routes() -> [(method, pattern, scope, handler)]; handler(ctx, params, body) returns
(status, json-able body). ctx has store, actor, audit(action, target, detail) and emit(type, data). A scope of None
needs no actor: that is the bootstrap, the only way in before any owner exists.

Roles: ROLE_NAMES must equal the keys of authz.ROLES (T-10506). A member may grant only roles at or below its own
rank, so an admin cannot mint an owner. Stdlib only."""
import hashlib
import hmac
import re
import secrets
import threading
import time
import urllib.parse

from sampo.base.text import plain
from sampo.factory import authn, authz
from sampo.factory import store as st

ROLE_NAMES = ("viewer", "member", "maintainer", "admin", "owner")
RANK = {role: i + 1 for i, role in enumerate(ROLE_NAMES)}
NAME_MAX = 200
TOKEN_MAX = 200  # secrets.token_urlsafe(32) is 43 characters; a longer guess cannot match, so it skips scrypt
SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1, "dklen": 32}
GUESS_SLOTS = 4  # scrypt checks in flight for anonymous bootstrap guesses (16 MiB each); one more is answered 503
_guess_slots = threading.BoundedSemaphore(GUESS_SLOTS)
BOOTSTRAP_REFUSED = "the bootstrap token does not match"  # the one refusal for an unarmed store and a wrong token (T-14049)
_UNARMED_SALT = "00" * 16  # the salt an unarmed store's guess is hashed with: scrypt runs as it does for an armed one
# T-11297. Failed checks share a process-wide window, counted per client address so that one stranger can't keep the first
# owner out, and all together at a higher cap. Behind the trusted proxy that is the address the proxy gives (api.py, _client).
# Busy slots or invalid input spend no quota. The first owner may have to wait for this window to expire.
GUESS_LIMIT = 10
GUESS_LIMIT_ALL = 200
GUESS_WINDOW_S = 900
_guess_lock = threading.Lock()
_guess_state = {"failures": 0, "since": None, "inflight": 0, "peers": {}}  # peers: address -> [failures, inflight]
_clock = time.monotonic
REVOKED = ""  # the bootstrap digest of a revoked token (T-11175): no scrypt hex string is empty, so no guess matches it
URL_SCHEMES = ("http", "https", "ssh", "git")
_SCP_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*@[A-Za-z0-9][A-Za-z0-9._-]*:(?!-)\S+$")
_BLANK_RE = re.compile(r"[\s\x00-\x1f\x7f]")

SCHEMA = """
CREATE TABLE IF NOT EXISTS orgs (
    id TEXT PRIMARY KEY, name TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS members (
    id TEXT PRIMARY KEY, org_id TEXT NOT NULL REFERENCES orgs(id), name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('viewer', 'member', 'maintainer', 'admin', 'owner')),
    created_at TEXT NOT NULL, UNIQUE (org_id, name));
CREATE TABLE IF NOT EXISTS teams (
    id TEXT PRIMARY KEY, org_id TEXT NOT NULL REFERENCES orgs(id), name TEXT NOT NULL,
    created_at TEXT NOT NULL, UNIQUE (org_id, name));
CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY, org_id TEXT NOT NULL REFERENCES orgs(id), name TEXT NOT NULL,
    created_at TEXT NOT NULL, UNIQUE (org_id, name));
CREATE TABLE IF NOT EXISTS repos (
    id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id), name TEXT NOT NULL,
    url TEXT NOT NULL, created_at TEXT NOT NULL, UNIQUE (project_id, name));
CREATE TABLE IF NOT EXISTS bootstrap (
    id INTEGER PRIMARY KEY CHECK (id = 1), digest TEXT NOT NULL, salt TEXT NOT NULL, used_at TEXT)
"""


# Project roles (T-10617): who may do what on one project. Each role holds everything the one below it does. An org owner
# or admin is an owner of every project; anyone else holds their explicit project role, else the default of their org role.
PROJECT_ROLES = ("viewer", "developer", "reviewer", "maintainer", "owner")
PROJECT_RANK = {role: i + 1 for i, role in enumerate(PROJECT_ROLES)}
PROJECT_ACTIONS = ("file", "approve", "merge", "deploy", "settings")
PROJECT_CAN = {
    "viewer": frozenset(),
    "developer": frozenset({"file"}),
    "reviewer": frozenset({"file", "approve"}),
    "maintainer": frozenset({"file", "approve", "merge", "deploy"}),
    "owner": frozenset(PROJECT_ACTIONS),
}
ORG_DEFAULT_PROJECT_ROLE = {"viewer": "viewer", "member": "developer", "maintainer": "maintainer", "admin": "owner",
                            "owner": "owner"}
PROJECT_ROLES_SCHEMA = """
CREATE TABLE IF NOT EXISTS project_roles (
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    member_id TEXT NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('viewer', 'developer', 'reviewer', 'maintainer', 'owner')),
    granted_by TEXT NOT NULL, created_at TEXT NOT NULL,
    PRIMARY KEY (project_id, member_id))
"""


TEAM_MEMBERS_SCHEMA = """
CREATE TABLE IF NOT EXISTS team_members (
    team_id TEXT NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    member_id TEXT NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    PRIMARY KEY (team_id, member_id))
"""


class Refused(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code


def ensure_schema(store):
    """The org tables, and authz's token table: a member's removal revokes their tokens in the same transaction."""
    authz.check_tokens_shape(store)
    store.ensure("authz", authz.SCHEMA_VERSION, authz.SCHEMA)
    applied = store.ensure("orgs", 1, SCHEMA)
    store.ensure("project_roles", 1, PROJECT_ROLES_SCHEMA)
    store.ensure("team_members", 1, TEAM_MEMBERS_SCHEMA)
    return applied


def _digest(secret, salt_hex):
    # surrogatepass: a JSON body may carry a lone surrogate; it must hash to a mismatch, not raise
    return hashlib.scrypt(secret.encode("utf-8", "surrogatepass"), salt=bytes.fromhex(salt_hex), **SCRYPT).hex()


def new_bootstrap_token(store):
    """Arm the one first-owner token: returned once, stored only as a scrypt digest, and the arming is audited. Refused
    once any token was armed, so there is one first owner per store, ever. The caller is the operator surface only
    (`sampo factory bootstrap arm`, T-11175): it prints the returned secret once. A lost token is replaced by
    rotate_bootstrap_token while it is unused, or ended by revoke_bootstrap_token; neither re-arms (T-11179, T-11175)."""
    secret = secrets.token_urlsafe(32)
    salt = secrets.token_bytes(16).hex()
    with store.tx() as db:
        if db.execute("SELECT 1 FROM bootstrap WHERE id = 1").fetchone():
            raise st.StoreError("a bootstrap token was already armed")
        db.execute("INSERT INTO bootstrap (id, digest, salt) VALUES (1, ?, ?)", (_digest(secret, salt), salt))
        store.audit("system", "bootstrap.arm", "bootstrap/1", {})
    return secret


def rotate_bootstrap_token(store):
    """Replace an armed, unused bootstrap token (T-13552, T-11175): the old secret is refused from the commit on, and
    the new one is returned once. A spent token (the first owner exists) cannot be rotated: that owner's sign-in is the
    way back in, and recovery is authn.recover_token."""
    secret = secrets.token_urlsafe(32)
    salt = secrets.token_bytes(16).hex()
    with store.tx() as db:
        row = db.execute("SELECT digest, used_at FROM bootstrap WHERE id = 1").fetchone()
        if row is None:
            raise st.StoreError("no bootstrap token is armed: arm one with new_bootstrap_token")
        if row[1]:
            raise st.StoreError("the bootstrap token is spent: the first owner exists")
        if row[0] == REVOKED:
            raise st.StoreError("the bootstrap token is revoked: it cannot be rotated or armed again")
        db.execute("UPDATE bootstrap SET digest = ?, salt = ? WHERE id = 1 AND used_at IS NULL",
                   (_digest(secret, salt), salt))
        store.audit("system", "bootstrap.rotate", "bootstrap/1", {})
    return secret


def revoke_bootstrap_token(store):
    """End an armed, unused bootstrap token (T-11175): it is refused from the commit on, and the row stays so the store
    can never be armed again (one first owner per store, ever). The digest becomes REVOKED, which no guess matches, so an
    unarmed and a revoked store answer the same refusal. A spent token cannot be revoked: the first owner exists."""
    with store.tx() as db:
        row = db.execute("SELECT digest, used_at FROM bootstrap WHERE id = 1").fetchone()
        if row is None:
            raise st.StoreError("no bootstrap token is armed: nothing to revoke")
        if row[1]:
            raise st.StoreError("the bootstrap token is spent: the first owner exists")
        if row[0] == REVOKED:
            raise st.StoreError("the bootstrap token is already revoked")
        db.execute("UPDATE bootstrap SET digest = ?, salt = ? WHERE id = 1 AND used_at IS NULL",
                   (REVOKED, _UNARMED_SALT))
        store.audit("system", "bootstrap.revoke", "bootstrap/1", {})


def _text(body, key, limit=NAME_MAX):
    value = body.get(key) if isinstance(body, dict) else None
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise Refused(400, "bad_input", "%s must be a non-empty string of at most %d characters" % (key, limit))
    if plain(value) != value:  # C0 and C1 controls, direction marks, hidden characters: a name is printed in terminals too
        raise Refused(400, "bad_input", "%s must not contain control, direction or hidden characters" % key)
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise Refused(400, "bad_input", "%s is not valid UTF-8 text" % key)
    return value.strip()


def _url_ok(url):
    """An http(s), ssh or git URL with no password and no dash-led host, or scp-style user@host:path. A leading dash
    is an option to git or ssh, so no host, user or path may start with one; ext:: and file: are not accepted. This
    change runs no git or ssh on the URL; a caller that does must pass it after "--"."""
    # "%" is refused because git may decode it before the host check; "::" is refused because git reads it as a
    # remote-helper prefix
    if _BLANK_RE.search(url) or "%" in url or "::" in url:
        return False
    if _SCP_RE.match(url):
        return True
    try:
        parts = urllib.parse.urlsplit(url)
        host = parts.hostname
        parts.port  # urlsplit raises on a port that does not cast to an int and on one out of range
    except ValueError:
        return False
    # T-14015 / T-11310: a port that is not all digits ("-p", "-0", "+1") would reach ssh as an option. Checked as text,
    # so the answer does not depend on how urlsplit parses a port on a given Python.
    hostport = parts.netloc.rpartition("@")[2]
    port_text = "" if hostport.endswith("]") or ":" not in hostport else hostport.rpartition(":")[2]
    if port_text and not port_text.isdigit():
        return False
    # every authority part and the path are checked: ssh reads "user@host" as one option when the user starts with "-"
    userinfo = parts.netloc.rpartition("@")[0]
    user = userinfo.partition(":")[0]
    if userinfo and parts.scheme in ("http", "https"):
        return False  # a token or password in an http(s) URL would be stored and shown to every viewer
    if ":" in userinfo or "@" in userinfo or user.startswith("-") or parts.path.lstrip("/").startswith("-"):
        return False
    return parts.scheme in URL_SCHEMES and bool(host) and not host.startswith("-")


def _url(body):
    url = _text(body, "url", limit=2000)
    if not _url_ok(url):
        raise Refused(400, "bad_url", "url must be an https, ssh or git URL with no password, or user@host:path")
    return url


class _Deferred:
    """The ctx a handler sees. Its events are held until the handler returns, so a write whose tx fails to commit
    emits nothing. Audit rows still land inside the handler's tx and roll back with the write."""

    def __init__(self, ctx):
        self._ctx = ctx
        self.store = ctx.store
        self.actor = ctx.actor
        self.client = getattr(ctx, "client", None)  # the client's address: what the bootstrap's guesses are counted by
        self.events = []

    def audit(self, action, target, detail=None):
        return self._ctx.audit(action, target, detail)

    def emit(self, event_type, data):
        self.events.append((event_type, data))


def _guard(fn):
    def run(ctx, params, body):
        held = _Deferred(ctx)
        try:
            status, out = fn(held, params, body)
        except Refused as e:
            return e.status, {"error": {"code": e.code, "message": str(e)}}
        for event_type, data in held.events:
            # every org event names its org in data: it is stored under that org, or no stream would ever show it
            ctx.emit(event_type, data, org_id=data["org"])
        return status, out
    return run


def _org_exists(db, org):
    if db.execute("SELECT 1 FROM orgs WHERE id = ?", (org,)).fetchone() is None:
        raise Refused(404, "not_found", "no such org")


def _role_of(db, actor, org):
    row = None
    if actor is not None:
        row = db.execute("SELECT role FROM members WHERE id = ? AND org_id = ?", (actor.member_id, org)).fetchone()
    if row is None:
        raise Refused(403, "not_a_member", "the caller is not a member of this org")
    return row[0]


def _writer_role(db, actor, org):
    """The caller's role for a write. A viewer reads and never writes, whatever scopes its token carries."""
    mine = _role_of(db, actor, org)
    if RANK[mine] < RANK["member"]:
        raise Refused(403, "read_only", "a viewer cannot write to this org")
    return mine


def project_role(db, org, project, member):
    """A member's effective role on a project (T-10617): owner for an org owner or admin; else the explicit project role;
    else the default of their org role. None when the member is not in the org."""
    row = db.execute("SELECT role FROM members WHERE id = ? AND org_id = ?", (member, org)).fetchone()
    if row is None:
        return None
    if row[0] in ("owner", "admin"):
        return "owner"
    explicit = db.execute("SELECT role FROM project_roles WHERE project_id = ? AND member_id = ?",
                          (project, member)).fetchone()
    return explicit[0] if explicit else ORG_DEFAULT_PROJECT_ROLE[row[0]]


def project_permissions(role):
    """{action: bool} for a project role, in PROJECT_ACTIONS order."""
    return {action: action in PROJECT_CAN[role] for action in PROJECT_ACTIONS}


def _need_project(db, actor, org, project, action):
    """The caller's project role, or Refused when it cannot do `action` (file, approve, merge, deploy, settings)."""
    if actor is None or (role := project_role(db, org, project, actor.member_id)) is None:
        raise Refused(403, "not_a_member", "the caller is not a member of this org")
    if action not in PROJECT_CAN[role]:
        raise Refused(403, "project_role", "a %s of this project cannot %s: %s" % (
            role, action, "ask a project owner for a role that can" if action != "settings" else "only a project owner may"))
    return role


def project_access(store, actor, org, project, action, by_name=False):
    """For another module's write route: ((id, name), None) of the one project of the org that `project` names, by its id or
    by its name, once the actor's role on it can `action`; else (None, (status, error body)). The route writes to that name,
    so the project judged and the project changed are one. Text that is one project's id and another's name is refused
    (409). (None, None): no such project is registered, so it has no roles and its scope alone decides. by_name: `project`
    was stored as a name (a deployment's row), so no id is meant by it."""
    with store.tx() as db:
        rows = db.execute("SELECT id, name FROM projects WHERE org_id = ? AND " + ("name = ?" if by_name else "(id = ? OR name = ?)"),
                          (org, project) if by_name else (org, project, project)).fetchall()
        try:
            if len(rows) > 1:
                raise Refused(409, "ambiguous_project", "%s is one project's id and another one's name: rename the second" % project)
            if not rows:
                return None, None
            _need_project(db, actor, org, rows[0][0], action)
        except Refused as e:
            return None, (e.status, {"error": {"code": e.code, "message": str(e)}})
    return (rows[0][0], rows[0][1]), None


def check_project_action(store, actor, org, project, action):
    """None when the actor's role on the project (named by id or by name) can `action`, or it is not registered; else
    (status, error body). A route that then writes to the project uses project_access, which also says which one it judged."""
    return project_access(store, actor, org, project, action)[1]


def _not_an_id(db, org, name, project=None):
    """A project's name is never another project's id in its org: a route takes either, and they would name two projects."""
    _taken(db, "SELECT 1 FROM projects WHERE org_id = ? AND id = ? AND id != ?", (org, name, project or ""),
           "%s is another project's id: pick another name" % name)


def _taken(db, sql, params, message):
    if db.execute(sql, params).fetchone():
        raise Refused(409, "exists", message)


def _guess_window():
    now = _clock()
    if _guess_state["since"] is not None and now - _guess_state["since"] >= GUESS_WINDOW_S:
        _guess_state.update(failures=0, since=None, peers={p: [0, n] for p, (_, n) in _guess_state["peers"].items() if n})
    return now


def _check_guess_limit(peer, reserve=False):
    with _guess_lock:
        _guess_window()
        mine = _guess_state["peers"].get(peer, [0, 0])
        if sum(mine) >= GUESS_LIMIT or _guess_state["failures"] + _guess_state["inflight"] >= GUESS_LIMIT_ALL:
            raise Refused(429, "rate_limited", "too many bootstrap guesses, retry later")
        if reserve:
            _guess_state["inflight"] += 1
            _guess_state["peers"][peer] = [mine[0], mine[1] + 1]


def _finish_guess(peer, failed):
    with _guess_lock:
        now = _guess_window()
        mine = _guess_state["peers"][peer]
        _guess_state["inflight"] -= 1
        mine[1] -= 1
        if failed:
            if _guess_state["since"] is None:
                _guess_state["since"] = now
            _guess_state["failures"] += 1
            mine[0] += 1
        if not any(mine):
            del _guess_state["peers"][peer]


@_guard
def _bootstrap(ctx, params, body):
    peer = str(ctx.client or "")
    _check_guess_limit(peer)  # identical refusal before reading any state
    org_name = _text(body, "org_name")
    owner_name = _text(body, "owner_name")
    token = body.get("token") if isinstance(body, dict) else None
    row = ctx.store.query("SELECT digest, salt, used_at FROM bootstrap WHERE id = 1")
    # an unarmed store and a wrong token get the same refusal, and the unarmed one runs the same scrypt (against a fixed
    # salt), so neither the reply nor its time says whether a token is armed (T-14049)
    armed = bool(row)
    digest, salt, used_at = row[0] if armed else (None, _UNARMED_SALT, None)
    # the token is checked before the used state is reported, so an unauthenticated caller learns nothing about the org.
    # scrypt runs outside the store's lock, so a wrong guess does not stall reads and writes; an over-long guess is
    # refused before scrypt, since no armed token is that long
    if not isinstance(token, str) or len(token) > TOKEN_MAX:
        raise Refused(403, "bootstrap_refused", BOOTSTRAP_REFUSED)
    # anonymous guesses are capped: each holds 16 MiB in scrypt, and the server thread per request is not bounded
    if not _guess_slots.acquire(blocking=False):
        raise Refused(503, "busy", "too many bootstrap checks are running: retry")
    try:
        # A concurrent failure can consume the last available attempt after the first check.
        _check_guess_limit(peer, reserve=True)
        matched = None
        try:
            guess = _digest(token, salt)
            matched = armed and hmac.compare_digest(guess, digest)
        finally:
            _finish_guess(peer, matched is False)
    finally:
        _guess_slots.release()
    if not matched:
        raise Refused(403, "bootstrap_refused", BOOTSTRAP_REFUSED)
    if used_at:
        raise Refused(409, "bootstrap_used", "the first owner was already created")
    now = st.now()
    oid, mid = st.new_id(), st.new_id()
    with ctx.store.tx() as db:
        # the claim is conditional: of two valid racing requests, only one flips used_at
        if db.execute("UPDATE bootstrap SET used_at = ? WHERE id = 1 AND used_at IS NULL", (now,)).rowcount != 1:
            raise Refused(409, "bootstrap_used", "the first owner was already created")
        _taken(db, "SELECT 1 FROM orgs WHERE name = ?", (org_name,), "an org named %s exists" % org_name)
        _insert_org_with_owner(ctx, db, oid, mid, org_name, owner_name, now)
    return 201, {"org": oid, "owner": mid}


def _insert_org_with_owner(ctx, db, oid, mid, org_name, owner_name, now):
    db.execute("INSERT INTO orgs (id, name, created_at) VALUES (?, ?, ?)", (oid, org_name, now))
    db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES (?, ?, ?, 'owner', ?)",
               (mid, oid, owner_name, now))
    ctx.audit("org.create", "org/" + oid, {"name": org_name})
    ctx.audit("member.add", "member/" + mid, {"org": oid, "role": "owner"})
    ctx.emit("org.created", {"org": oid, "name": org_name})
    ctx.emit("member.added", {"org": oid, "member": mid, "role": "owner"})


def _org_creator(db, actor):
    """Creating an org needs a caller who is a member (rank member or above) of some org: a viewer holding the scope
    still cannot write. A member row has one org (members.id is the primary key), so this reads the caller's own row."""
    row = db.execute("SELECT role FROM members WHERE id = ?", (actor.member_id,)).fetchone() if actor else None
    if row is None or RANK[row[0]] < RANK["member"]:
        raise Refused(403, "read_only", "only a member (not a viewer) can create an org")


@_guard
def _create_org(ctx, params, body):
    """Creating an org is an orgs:write act. The new org's first owner is named in the body: a member belongs to
    one org, so the creator does not become a member of the new one."""
    name, owner_name = _text(body, "name"), _text(body, "owner_name")
    with ctx.store.tx() as db:
        _org_creator(db, ctx.actor)
        if db.execute("SELECT 1 FROM orgs WHERE name = ?", (name,)).fetchone():  # another org's name is not told
            raise Refused(409, "name_refused", "this name can't be used for a new org: pick another")
        oid, mid = st.new_id(), st.new_id()
        _insert_org_with_owner(ctx, db, oid, mid, name, owner_name, st.now())
    return 201, {"id": oid, "name": name, "owner": mid}


@_guard
def _create_team(ctx, params, body):
    org, name = params["org"], _text(body, "name")
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _taken(db, "SELECT 1 FROM teams WHERE org_id = ? AND name = ?", (org, name), "a team named %s exists" % name)
        tid = st.new_id()
        db.execute("INSERT INTO teams (id, org_id, name, created_at) VALUES (?, ?, ?, ?)", (tid, org, name, st.now()))
        ctx.audit("team.create", "team/" + tid, {"org": org, "name": name})
        ctx.emit("team.created", {"org": org, "team": tid, "name": name})
    return 201, {"id": tid, "name": name}


@_guard
def _create_member(ctx, params, body):
    org, name = params["org"], _text(body, "name")
    role = body.get("role") if isinstance(body, dict) else None
    if not isinstance(role, str) or role not in RANK:
        raise Refused(400, "bad_role", "role must be one of " + ", ".join(ROLE_NAMES))
    with ctx.store.tx() as db:
        _org_exists(db, org)
        mine = _writer_role(db, ctx.actor, org)
        if RANK[role] > RANK[mine]:
            raise Refused(403, "role_limit", "a %s cannot grant the role %s" % (mine, role))
        _taken(db, "SELECT 1 FROM members WHERE org_id = ? AND name = ?", (org, name),
               "a member named %s exists" % name)
        mid = st.new_id()
        db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES (?, ?, ?, ?, ?)",
                   (mid, org, name, role, st.now()))
        ctx.audit("member.add", "member/" + mid, {"org": org, "role": role})
        ctx.emit("member.added", {"org": org, "member": mid, "role": role})
    return 201, {"id": mid, "name": name, "role": role}


@_guard
def _list_members(ctx, params, body):
    org = params["org"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _role_of(db, ctx.actor, org)
        rows = db.execute("SELECT id, name, role FROM members WHERE org_id = ? ORDER BY name", (org,)).fetchall()
    return 200, {"members": [{"id": i, "name": n, "role": r} for i, n, r in rows]}


@_guard
def _list_teams(ctx, params, body):
    org = params["org"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _role_of(db, ctx.actor, org)
        rows = db.execute("SELECT id, name FROM teams WHERE org_id = ? ORDER BY name", (org,)).fetchall()
    return 200, {"teams": [{"id": i, "name": n} for i, n in rows]}


@_guard
def _create_project(ctx, params, body):
    org, name = params["org"], _text(body, "name")
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _taken(db, "SELECT 1 FROM projects WHERE org_id = ? AND name = ?", (org, name),
               "a project named %s exists" % name)
        _not_an_id(db, org, name)
        pid = st.new_id()
        while db.execute("SELECT 1 FROM projects WHERE org_id = ? AND name = ?", (org, pid)).fetchone():
            pid = st.new_id()  # nor is a new id a name in use
        db.execute("INSERT INTO projects (id, org_id, name, created_at) VALUES (?, ?, ?, ?)", (pid, org, name, st.now()))
        ctx.audit("project.create", "project/" + pid, {"org": org, "name": name})
        ctx.emit("project.created", {"org": org, "project": pid, "name": name})
    return 201, {"id": pid, "name": name}


@_guard
def _create_repo(ctx, params, body):
    org, project = params["org"], params["project"]
    name, url = _text(body, "name"), _url(body)
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        if db.execute("SELECT 1 FROM projects WHERE id = ? AND org_id = ?", (project, org)).fetchone() is None:
            raise Refused(404, "not_found", "no such project in this org")
        _need_project(db, ctx.actor, org, project, "settings")  # a repo is part of the project's settings (T-10617)
        _taken(db, "SELECT 1 FROM repos WHERE project_id = ? AND name = ?", (project, name),
               "a repo named %s exists" % name)
        rid = st.new_id()
        db.execute("INSERT INTO repos (id, project_id, name, url, created_at) VALUES (?, ?, ?, ?, ?)",
                   (rid, project, name, url, st.now()))
        ctx.audit("repo.add", "repo/" + rid, {"org": org, "project": project, "name": name})
        ctx.emit("repo.added", {"org": org, "project": project, "repo": rid, "name": name})
    return 201, {"id": rid, "name": name, "url": url}


def _project_of(db, org, project):
    if db.execute("SELECT 1 FROM projects WHERE id = ? AND org_id = ?", (project, org)).fetchone() is None:
        raise Refused(404, "not_found", "no such project in this org")


@_guard
def _list_project_roles(ctx, params, body):
    """Every member of the org with the role they hold on this project, whether it was given to them on the project
    ('explicit') or comes from their org role, what each role may do, and what the caller may."""
    org, project = params["org"], params["project"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        mine = _role_of(db, ctx.actor, org)
        _project_of(db, org, project)
        explicit = dict(db.execute("SELECT member_id, role FROM project_roles WHERE project_id = ?", (project,)))
        members = db.execute("SELECT id, name, role FROM members WHERE org_id = ? ORDER BY name", (org,)).fetchall()
        you = project_role(db, org, project, ctx.actor.member_id)
    return 200, {
        "project": project,
        "roles": [{"member": mid, "name": name, "org_role": role,
                   "role": "owner" if role in ("owner", "admin") else explicit.get(mid, ORG_DEFAULT_PROJECT_ROLE[role]),
                   "explicit": mid in explicit} for mid, name, role in members],
        "permissions": {role: project_permissions(role) for role in PROJECT_ROLES},
        "you": {"org_role": mine, "role": you, "can": project_permissions(you)},
    }


@_guard
def _set_project_role(ctx, params, body):
    """Give a member a role on this project. Only a project owner (or an org owner or admin) may: it is a settings change."""
    org, project, member = params["org"], params["project"], params["member"]
    role = body.get("role") if isinstance(body, dict) else None
    if not isinstance(role, str) or role not in PROJECT_RANK:
        raise Refused(400, "bad_role", "role must be one of " + ", ".join(PROJECT_ROLES))
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _project_of(db, org, project)
        _need_project(db, ctx.actor, org, project, "settings")
        theirs = _member_of(db, org, member)
        if theirs in ("owner", "admin"):
            raise Refused(409, "org_owner", "an org owner or admin is an owner of every project; there is nothing to set")
        db.execute("INSERT INTO project_roles (project_id, member_id, role, granted_by, created_at) VALUES (?, ?, ?, ?, ?) "
                   "ON CONFLICT (project_id, member_id) DO UPDATE SET role = excluded.role, "
                   "granted_by = excluded.granted_by, created_at = excluded.created_at",
                   (project, member, role, ctx.actor.member_id, st.now()))
        ctx.audit("project.role_set", "project/" + project, {"org": org, "member": member, "role": role})
        ctx.emit("project.role_set", {"org": org, "project": project, "member": member, "role": role})
    return 200, {"project": project, "member": member, "role": role}


@_guard
def _remove_project_role(ctx, params, body):
    """Take a member's explicit role off the project: they hold the default of their org role again."""
    org, project, member = params["org"], params["project"], params["member"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _project_of(db, org, project)
        _need_project(db, ctx.actor, org, project, "settings")
        if db.execute("DELETE FROM project_roles WHERE project_id = ? AND member_id = ?", (project, member)).rowcount != 1:
            raise Refused(404, "not_found", "this member has no role set on this project")
        ctx.audit("project.role_removed", "project/" + project, {"org": org, "member": member})
        ctx.emit("project.role_removed", {"org": org, "project": project, "member": member})
    return 200, {"project": project, "member": member, "removed": True}


def _member_of(db, org, member):
    row = db.execute("SELECT role FROM members WHERE id = ? AND org_id = ?", (member, org)).fetchone()
    if row is None:
        raise Refused(404, "not_found", "no such member in this org")
    return row[0]


def _owners_besides(db, org, member):
    return db.execute("SELECT COUNT(*) FROM members WHERE org_id = ? AND role = 'owner' AND id != ?",
                      (org, member)).fetchone()[0]


@_guard
def _update_member(ctx, params, body):
    """Change a member's role. As in _create_member, a caller may only touch roles at or below its own rank, so an
    admin cannot promote anyone to owner or demote an owner. The member's tokens and sessions that hold more than the new
    role are revoked in the same transaction, with every token they issued: the caller's own too, when it was one of
    those (sampo factory token recover, on the hub, is the way back)."""
    org, member = params["org"], params["member"]
    role = body.get("role") if isinstance(body, dict) else None
    if not isinstance(role, str) or role not in RANK:
        raise Refused(400, "bad_role", "role must be one of " + ", ".join(ROLE_NAMES))
    with ctx.store.tx() as db:
        _org_exists(db, org)
        mine = _writer_role(db, ctx.actor, org)
        theirs = _member_of(db, org, member)
        if RANK[role] > RANK[mine] or RANK[theirs] > RANK[mine]:
            raise Refused(403, "role_limit", "a %s cannot change a member to the role %s" % (mine, role))
        if theirs == "owner" and role != "owner" and _owners_besides(db, org, member) == 0:
            raise Refused(409, "last_owner", "an org keeps at least one owner")
        db.execute("UPDATE members SET role = ? WHERE id = ? AND org_id = ?", (role, member, org))
        # authz cuts a token to the present role at each read; revoking it as well keeps a later promotion from reviving it
        revoked = authn.revoke_member(db, member, keep=authz.role_scopes(role))
        ctx.audit("member.update", "member/" + member, {"org": org, "role": role, "tokens_revoked": revoked})
        ctx.emit("member.updated", {"org": org, "member": member, "role": role})
    return 200, {"id": member, "role": role}


@_guard
def _delete_member(ctx, params, body):
    org, member = params["org"], params["member"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        mine = _writer_role(db, ctx.actor, org)
        theirs = _member_of(db, org, member)
        if RANK[theirs] > RANK[mine]:
            raise Refused(403, "role_limit", "a %s cannot remove a %s" % (mine, theirs))
        if theirs == "owner" and _owners_besides(db, org, member) == 0:
            raise Refused(409, "last_owner", "an org keeps at least one owner")
        db.execute("DELETE FROM members WHERE id = ? AND org_id = ?", (member, org))
        # the member's tokens and the tokens they issued (and their sessions) die with the membership (T-11199)
        revoked = authn.revoke_member(db, member)
        ctx.audit("member.remove", "member/" + member, {"org": org, "tokens_revoked": revoked})
        ctx.emit("member.removed", {"org": org, "member": member})
    return 200, {"id": member, "removed": True}


@_guard
def _delete_team(ctx, params, body):
    org, team = params["org"], params["team"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        if db.execute("DELETE FROM teams WHERE id = ? AND org_id = ?", (team, org)).rowcount != 1:
            raise Refused(404, "not_found", "no such team in this org")
        ctx.audit("team.delete", "team/" + team, {"org": org})
        ctx.emit("team.deleted", {"org": org, "team": team})
    return 200, {"id": team, "deleted": True}


def _team_of(db, org, team):
    if db.execute("SELECT 1 FROM teams WHERE id = ? AND org_id = ?", (team, org)).fetchone() is None:
        raise Refused(404, "not_found", "no such team in this org")


@_guard
def _list_team_members(ctx, params, body):
    org, team = params["org"], params["team"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _role_of(db, ctx.actor, org)
        _team_of(db, org, team)
        rows = db.execute("SELECT m.id, m.name FROM team_members tm JOIN members m ON m.id = tm.member_id "
                          "WHERE tm.team_id = ? ORDER BY m.name", (team,)).fetchall()
    return 200, {"members": [{"id": i, "name": n} for i, n in rows]}


@_guard
def _add_team_member(ctx, params, body):
    org, team = params["org"], params["team"]
    member = body.get("member") if isinstance(body, dict) else None
    if not isinstance(member, str) or not member:
        raise Refused(400, "bad_input", "member must be the id of a member of this org")
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _team_of(db, org, team)
        _member_of(db, org, member)
        _taken(db, "SELECT 1 FROM team_members WHERE team_id = ? AND member_id = ?", (team, member),
               "that member is already on this team")
        db.execute("INSERT INTO team_members (team_id, member_id, created_at) VALUES (?, ?, ?)", (team, member, st.now()))
        ctx.audit("team.member_add", "team/" + team, {"org": org, "member": member})
        ctx.emit("team.member_added", {"org": org, "team": team, "member": member})
    return 201, {"team": team, "member": member}


@_guard
def _remove_team_member(ctx, params, body):
    org, team, member = params["org"], params["team"], params["member"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _team_of(db, org, team)
        if db.execute("DELETE FROM team_members WHERE team_id = ? AND member_id = ?", (team, member)).rowcount != 1:
            raise Refused(404, "not_found", "this member is not on this team")
        ctx.audit("team.member_remove", "team/" + team, {"org": org, "member": member})
        ctx.emit("team.member_removed", {"org": org, "team": team, "member": member})
    return 200, {"team": team, "member": member, "removed": True}


@_guard
def _get_project(ctx, params, body):
    org, project = params["org"], params["project"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _role_of(db, ctx.actor, org)
        _project_of(db, org, project)
        name = db.execute("SELECT name FROM projects WHERE id = ?", (project,)).fetchone()[0]
    return 200, {"id": project, "name": name}


@_guard
def _update_project(ctx, params, body):
    org, project = params["org"], params["project"]
    name = _text(body, "name")
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _project_of(db, org, project)
        _need_project(db, ctx.actor, org, project, "settings")
        _taken(db, "SELECT 1 FROM projects WHERE org_id = ? AND name = ? AND id != ?", (org, name, project),
               "a project named %s exists" % name)
        _not_an_id(db, org, name, project)
        old = db.execute("SELECT name FROM projects WHERE id = ? AND org_id = ?", (project, org)).fetchone()[0]
        if old != name and _has_table(db, "environments"):
            # deploy rows name the project by its text, so they follow the rename in this transaction: the environments
            # first (the deployments' foreign key names them), then the deployments, then the old environment rows
            _taken(db, "SELECT 1 FROM environments WHERE org = ? AND project = ?", (org, name),
                   "environments already name a project %s: remove them first" % name)
            db.execute("INSERT INTO environments (org, project, name, target_kind, target_ref) "
                       "SELECT org, ?, name, target_kind, target_ref FROM environments WHERE org = ? AND project = ?",
                       (name, org, old))
            db.execute("UPDATE deployments SET project = ? WHERE org = ? AND project = ?", (name, org, old))
            if _has_table(db, "environment_machines"):  # T-12211: the machine each environment belongs to
                db.execute("UPDATE environment_machines SET project = ? WHERE org = ? AND project = ?", (name, org, old))
            db.execute("DELETE FROM environments WHERE org = ? AND project = ?", (org, old))
        db.execute("UPDATE projects SET name = ? WHERE id = ?", (name, project))
        ctx.audit("project.update", "project/" + project, {"org": org, "name": name})
        ctx.emit("project.updated", {"org": org, "project": project, "name": name})
    return 200, {"id": project, "name": name}


def _has_table(db, name):
    """True when the table exists in this store: the deploy and collab tables are made by their own modules' schemas."""
    return db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (name,)).fetchone() is not None


@_guard
def _delete_project(ctx, params, body):
    """Delete a project with its repos, in one transaction. Its roles go with it (cascade)."""
    org, project = params["org"], params["project"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _project_of(db, org, project)
        _need_project(db, ctx.actor, org, project, "settings")
        name = db.execute("SELECT name FROM projects WHERE id = ? AND org_id = ?", (project, org)).fetchone()[0]
        if _has_table(db, "environments"):
            # deploy rows name the project by its text, not its id: while any name it, deleting would leave them to
            # match the next project with the same name, so the delete waits for them to be removed
            named = db.execute("SELECT (SELECT COUNT(*) FROM environments WHERE org = ? AND project IN (?, ?)) + "
                               "(SELECT COUNT(*) FROM deployments WHERE org = ? AND project IN (?, ?))",
                               (org, project, name, org, project, name)).fetchone()[0]
            if named:
                raise Refused(409, "in_use", "this project has environments or deployments: remove them first")
        repos = db.execute("DELETE FROM repos WHERE project_id = ?", (project,)).rowcount
        if _has_table(db, "project_repos"):  # collab's link: a deleted project's claims must not be served
            db.execute("DELETE FROM project_repos WHERE project_id = ?", (project,))
        db.execute("DELETE FROM projects WHERE id = ? AND org_id = ?", (project, org))
        ctx.audit("project.delete", "project/" + project, {"org": org, "repos": repos})
        ctx.emit("project.deleted", {"org": org, "project": project})
    return 200, {"id": project, "deleted": True}


def _repo_of(db, org, project, repo):
    _project_of(db, org, project)
    row = db.execute("SELECT id, name, url FROM repos WHERE id = ? AND project_id = ?", (repo, project)).fetchone()
    if row is None:
        raise Refused(404, "not_found", "no such repo in this project")
    return row


@_guard
def _get_repo(ctx, params, body):
    org, project, repo = params["org"], params["project"], params["repo"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _role_of(db, ctx.actor, org)
        rid, name, url = _repo_of(db, org, project, repo)
    return 200, {"id": rid, "name": name, "url": url}


@_guard
def _update_repo(ctx, params, body):
    org, project, repo = params["org"], params["project"], params["repo"]
    if not isinstance(body, dict) or not ({"name", "url"} & set(body)):
        raise Refused(400, "bad_input", "give a name or a url to change")
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _project_of(db, org, project)
        _need_project(db, ctx.actor, org, project, "settings")
        _, old_name, old_url = _repo_of(db, org, project, repo)
        name = _text(body, "name") if "name" in body else old_name
        url = _url(body) if "url" in body else old_url
        if name != old_name:
            _taken(db, "SELECT 1 FROM repos WHERE project_id = ? AND name = ? AND id != ?", (project, name, repo),
                   "a repo named %s exists" % name)
        db.execute("UPDATE repos SET name = ?, url = ? WHERE id = ?", (name, url, repo))
        ctx.audit("repo.update", "repo/" + repo, {"org": org, "project": project, "name": name})
        ctx.emit("repo.updated", {"org": org, "project": project, "repo": repo, "name": name})
    return 200, {"id": repo, "name": name, "url": url}


@_guard
def _delete_repo(ctx, params, body):
    org, project, repo = params["org"], params["project"], params["repo"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _writer_role(db, ctx.actor, org)
        _project_of(db, org, project)
        _need_project(db, ctx.actor, org, project, "settings")
        if db.execute("DELETE FROM repos WHERE id = ? AND project_id = ?", (repo, project)).rowcount != 1:
            raise Refused(404, "not_found", "no such repo in this project")
        ctx.audit("repo.delete", "repo/" + repo, {"org": org, "project": project})
        ctx.emit("repo.deleted", {"org": org, "project": project, "repo": repo})
    return 200, {"id": repo, "deleted": True}


@_guard
def _list_projects(ctx, params, body):
    org = params["org"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _role_of(db, ctx.actor, org)
        rows = db.execute("SELECT id, name FROM projects WHERE org_id = ? ORDER BY name", (org,)).fetchall()
    return 200, {"projects": [{"id": i, "name": n} for i, n in rows]}


@_guard
def _list_repos(ctx, params, body):
    org, project = params["org"], params["project"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _role_of(db, ctx.actor, org)
        if db.execute("SELECT 1 FROM projects WHERE id = ? AND org_id = ?", (project, org)).fetchone() is None:
            raise Refused(404, "not_found", "no such project in this org")
        rows = db.execute("SELECT id, name, url FROM repos WHERE project_id = ? ORDER BY name", (project,)).fetchall()
    return 200, {"repos": [{"id": i, "name": n, "url": u} for i, n, u in rows]}


# _create_org checks the actor's membership itself (no org in the path yet; dispatch checks the scope); bootstrap takes
# its own token
SELF_SCOPED = {("POST", "/api/v1/orgs")}
ANONYMOUS = {("POST", "/api/v1/bootstrap")}


def routes():
    return [
        ("POST", "/api/v1/bootstrap", None, _bootstrap),
        ("POST", "/api/v1/orgs", "orgs:write", _create_org),
        ("POST", "/api/v1/orgs/{org}/teams", "orgs:write", _create_team),
        ("GET", "/api/v1/orgs/{org}/teams", "orgs:read", _list_teams),
        ("DELETE", "/api/v1/orgs/{org}/teams/{team}", "orgs:write", _delete_team),
        ("GET", "/api/v1/orgs/{org}/teams/{team}/members", "orgs:read", _list_team_members),
        ("POST", "/api/v1/orgs/{org}/teams/{team}/members", "orgs:write", _add_team_member),
        ("DELETE", "/api/v1/orgs/{org}/teams/{team}/members/{member}", "orgs:write", _remove_team_member),
        ("POST", "/api/v1/orgs/{org}/members", "orgs:write", _create_member),
        ("GET", "/api/v1/orgs/{org}/members", "orgs:read", _list_members),
        ("PATCH", "/api/v1/orgs/{org}/members/{member}", "orgs:write", _update_member),
        ("DELETE", "/api/v1/orgs/{org}/members/{member}", "orgs:write", _delete_member),
        ("POST", "/api/v1/orgs/{org}/projects", "projects:write", _create_project),
        ("GET", "/api/v1/orgs/{org}/projects", "orgs:read", _list_projects),
        ("POST", "/api/v1/orgs/{org}/projects/{project}/repos", "projects:write", _create_repo),
        ("GET", "/api/v1/orgs/{org}/projects/{project}", "orgs:read", _get_project),
        ("PATCH", "/api/v1/orgs/{org}/projects/{project}", "projects:write", _update_project),
        ("DELETE", "/api/v1/orgs/{org}/projects/{project}", "projects:write", _delete_project),
        ("GET", "/api/v1/orgs/{org}/projects/{project}/repos", "orgs:read", _list_repos),
        ("GET", "/api/v1/orgs/{org}/projects/{project}/repos/{repo}", "orgs:read", _get_repo),
        ("PATCH", "/api/v1/orgs/{org}/projects/{project}/repos/{repo}", "projects:write", _update_repo),
        ("DELETE", "/api/v1/orgs/{org}/projects/{project}/repos/{repo}", "projects:write", _delete_repo),
        ("GET", "/api/v1/orgs/{org}/projects/{project}/roles", "orgs:read", _list_project_roles),
        ("PUT", "/api/v1/orgs/{org}/projects/{project}/roles/{member}", "projects:write", _set_project_role),
        ("DELETE", "/api/v1/orgs/{org}/projects/{project}/roles/{member}", "projects:write", _remove_project_role),
    ]
