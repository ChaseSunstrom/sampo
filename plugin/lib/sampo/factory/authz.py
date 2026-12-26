"""Sampo Factory authz (T-10506): the scopes, the read-only role table, scoped tokens stored as hashes, expiry,
the acting-actor gates on issue and revoke, the first-owner bootstrap, and the audited denial. Stdlib only.

A token is "<id>.<secret>": the id is a row key (not secret), the secret is 256 random bits, shown once at issue, and only
its SHA-256 is stored, as a machine's token is (machines.py): there is nothing to guess, so a slow hash adds no safety. Rows
of an older build hold a salted scrypt instead (a salt says so); one becomes a SHA-256 at its next good use.
A token carries scopes snapshotted from a role at issue, an org it is bound to (None: no org), and
the token that issued it (parent; None for the bootstrap token). It acts for an org only when bound to that org, and
never past its member's present role: each read of the row cuts its scopes to that role (_scopes_now).

An Actor is a snapshot taken at authenticate, sealed with a module-private HMAC over its fields and its store (under a
per-store secret): only authenticate() makes a trusted one, and a gate trusts only an Actor whose store is the store it
writes to. A hand-built Actor, or a dataclasses.replace() of one (a changed field or store), is refused as "forged" and
audited as anonymous, by can() and by every gate. The `members` lookup is the server's own table, not an Actor's.
Every gate re-reads the actor's token row: a token that is unknown, revoked or expired now is refused, and member,
org and scopes come from the row, never from the snapshot. A token
never outlives its issuer, and revoking a token revokes the tokens it issued (its descendants). The last live
tokens:admin token of an org cannot be revoked. A new token's member must be a member of the org (the Members
lookup, T-10508's table) and must not hold a scope the issuer lacks.

A refusal (bad, unknown, expired, revoked, internal, tokens_admin, scopes_not_held, not_a_member,
scopes_not_held_by_member, member_outranks_actor, outlives_issuer, last_owner, bootstrapped, org, scope, forged,
bad_input) adds one audit row, within an hourly budget for what a caller can repeat at will (store.audit_refusal). A
header that holds no token adds none. A refusal from a token that does not resolve, or from an unsealed actor, is audited
as "anonymous". A bad argument is a refusal too: bad_input, never a crash that leaves no row. The audit detail never
carries a secret, and a token id reaches it only in its 12-character shape. Denied.reason is a public enumeration:
the HTTP layer never echoes it.

bootstrap_owner is the CLI and process entry point only: it is never mounted on an API route."""
import dataclasses
import hashlib
import hmac
import json
import secrets
import threading
import time
import types
import typing
import weakref

from sampo.factory import store as st

SCHEMA_VERSION = 1
SCHEMA = """CREATE TABLE IF NOT EXISTS tokens (
    id TEXT PRIMARY KEY, member_id TEXT NOT NULL, org_id TEXT, scopes TEXT NOT NULL,
    salt TEXT NOT NULL, hash TEXT NOT NULL, issued_at INTEGER NOT NULL, expires_at INTEGER NOT NULL,
    revoked INTEGER NOT NULL DEFAULT 0, parent TEXT REFERENCES tokens (id));
CREATE INDEX IF NOT EXISTS tokens_parent ON tokens (parent)"""
TOKEN_COLUMNS = ("id", "member_id", "org_id", "scopes", "salt", "hash", "issued_at", "expires_at", "revoked", "parent")


def check_tokens_shape(store):
    """Refuse a `tokens` table left by an older build (T-12237). CREATE TABLE IF NOT EXISTS keeps whatever table is there,
    and a schema version already recorded is not applied again, so every token read would fail on a missing column. A
    plain StoreError names the missing columns instead. orgs.ensure_schema runs it before the table is ensured."""
    have = {row[1] for row in store.query("PRAGMA table_info(tokens)")}
    missing = [c for c in TOKEN_COLUMNS if have and c not in have]
    if missing:
        raise st.StoreError("the tokens table is from an older build (no %s): start a new store or migrate it"
                            % ", ".join(missing))

ISSUE_ACTION = "authz.issue"
REVOKE_ACTION = "authz.revoke"
BOOTSTRAP_ACTION = "authz.bootstrap"
RECOVER_ACTION = "authz.recover"
DENIED_ACTION = "authz.denied"
ADMIN_SCOPE = "tokens:admin"
ANONYMOUS = "anonymous"

MAX_TTL = 365 * 24 * 3600  # one year: a token past that is refused at issue
MAX_HEADER = 1024  # a longer Authorization header is refused before any lookup
SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1, "dklen": 32}
SCRYPT_SLOTS = 4  # scrypts of older rows that run at once (16 MiB each), however many requests ask for one
SLOT_SECONDS = 3.0  # how long a request waits for one of those before it is Busy
_ID_LEN = 12
_ID_ALPHABET = frozenset("abcdefghijklmnopqrstuvwxyz234567")  # st.new_id: lowercase base32
# `roots` (a SELECT of ids) and every token issued from them
_UNDER = "WITH RECURSIVE sub(id) AS (%s UNION SELECT t.id FROM tokens t JOIN sub ON t.parent = sub.id) SELECT id FROM sub"

SCOPES = frozenset({
    "orgs:read", "orgs:write", "projects:write", "machines:report", "deploy:run", "providers:write", ADMIN_SCOPE,
    "config:read", "config:write",  # T-10572: the org's settings layer; a viewer reads it, an admin and an owner write it
    "threads:write",  # collab: a thread and its messages to a machine; a maintainer and above have it (T-10516, S-04)
})
ROLES = types.MappingProxyType({
    "viewer": frozenset({"orgs:read", "config:read"}),
    "member": frozenset({"orgs:read", "projects:write", "config:read"}),  # S-04: no threads, a member reaches no other machine
    "maintainer": frozenset({"orgs:read", "projects:write", "deploy:run", "config:read", "threads:write"}),
    "admin": SCOPES - {ADMIN_SCOPE, "machines:report"},
    "owner": SCOPES - {"machines:report"},
})


class AuthzError(Exception):
    pass


class Denied(AuthzError):
    """A refused token or a refused call. `reason` is the audited reason; the message stays generic."""

    def __init__(self, reason):
        super().__init__("refused")
        self.reason = reason


class Busy(AuthzError):
    """No scrypt slot came free in SLOT_SECONDS: nothing was decided about the token, and nothing is audited."""


class Members(typing.Protocol):
    """The membership lookup issue() asks (T-10508's members table is the real one): the scopes `member_id` holds in
    `org_id`, or None when `member_id` is not a member of `org_id` (None as the org: the unbound scope)."""

    def held_scopes(self, member_id, org_id):
        ...


class _Row(typing.NamedTuple):
    member_id: str
    org_id: object
    scopes: frozenset
    expires_at: int
    parent: object
    revoked: bool
    salt: str
    digest: str


def _now():
    return int(time.time())


def role_scopes(role):
    if role not in ROLES:
        raise AuthzError("unknown role: %r" % (role,))
    return ROLES[role]


_slots = threading.BoundedSemaphore(SCRYPT_SLOTS)


def _fast(secret):
    return hashlib.sha256(secret.encode("utf-8")).hexdigest()


def _digest(secret, salt):
    """The salted scrypt of an older row. Slow, so never called with the store's lock held; Busy when no slot comes free."""
    scrypt = getattr(hashlib, "scrypt", None)
    if scrypt is None:
        raise AuthzError("hashlib.scrypt is missing: this Python's OpenSSL has no scrypt (needs OpenSSL 1.1 or later)")
    if not _slots.acquire(timeout=SLOT_SECONDS):
        raise Busy("too many token checks are running")
    try:
        return scrypt(secret.encode("utf-8"), salt=salt, **SCRYPT).hex()
    finally:
        _slots.release()


def _is_id(value):
    return isinstance(value, str) and len(value) == _ID_LEN and _ID_ALPHABET.issuperset(value)


def _shape(token_id):
    """The token id as the audit may carry it: its 12-character shape, else None."""
    return token_id if _is_id(token_id) else None


_STORE_KEYS = weakref.WeakKeyDictionary()  # module-private: store -> the secret authenticate() seals its Actors under


def _plain(value):
    """A value as an audit detail may carry it: None and text as they are, any other type as its type's name."""
    return value if value is None or isinstance(value, str) else "<%s>" % type(value).__name__


def _seal_of(store, member_id, org_id, scopes, token_id):
    """The HMAC seal over an Actor's fields and its store, under the store's secret; None when the store has no secret
    (never authenticated against: a forgery's own store) or the fields do not encode (a hand-built wrong type)."""
    try:
        key = _STORE_KEYS[store]
    except (KeyError, TypeError):
        return None
    try:
        text = json.dumps([member_id, org_id, sorted(scopes), token_id], sort_keys=True, ensure_ascii=True)
    except (TypeError, ValueError):
        return None
    return hmac.new(key, text.encode("ascii"), "sha256").hexdigest()  # by name: no hashlib lookup per call


def _trusted(actor, store):
    """True only for an Actor that authenticate() sealed against `store`, whose fields and store are unchanged since,
    and which is the store the gate writes to. A hand-built Actor, or a replace() that changed a field or the store,
    fails it."""
    if not isinstance(actor, Actor) or not isinstance(actor.seal, str) or actor.store is not store:
        return False
    expected = _seal_of(actor.store, actor.member_id, actor.org_id, actor.scopes, actor.token_id)
    return expected is not None and hmac.compare_digest(actor.seal.encode("utf-8", "replace"), expected.encode("ascii"))


def _actor(member_id, org_id, scopes, token_id, store, digest=""):
    """The only constructor of a trusted Actor: authenticate() calls it with the row it has just verified."""
    _STORE_KEYS.setdefault(store, secrets.token_bytes(32))
    return Actor(member_id, org_id, scopes, token_id, store, _seal_of(store, member_id, org_id, scopes, token_id),
                 digest)


def _forged(store, actor, target, org_id=None):
    """Audit a refusal of an actor authenticate() did not seal: as anonymous, with the claimed token's shape only."""
    claimed = actor.token_id if isinstance(actor, Actor) else None
    store.audit_refusal("authz|forged", ANONYMOUS, DENIED_ACTION, _plain(target),
                        {"reason": "forged", "org": _plain(org_id), "token": _shape(claimed)})


def _bad_input(store, actor, action, field):
    """Refuse a bad argument as a clean, audited denial: under the actor's token (anonymous when it does not resolve).
    Called only once the actor is trusted, so its token_id is the one authenticate() read."""
    row = _read_token(store, actor.token_id)
    _refused(store, row, actor.token_id, action, "bad_input", {"field": field, "token": _shape(actor.token_id)})
    raise Denied("bad_input")


def _check_text(value, what):
    if not isinstance(value, str) or not value:
        raise AuthzError("%s must be a non-empty string" % what)
    try:
        value.encode("utf-8")
    except UnicodeError:
        raise AuthzError("%s must be UTF-8 text (no lone surrogate)" % what) from None


def _check_args(member_id, org_id, ttl):
    _check_text(member_id, "member_id")
    if org_id is not None:
        _check_text(org_id, "org_id")
    if isinstance(ttl, bool) or not isinstance(ttl, int) or not 0 < ttl <= MAX_TTL:
        raise AuthzError("ttl must be an integer of 1 to %d seconds: %r" % (MAX_TTL, ttl))


def _scope_list(scopes):
    if isinstance(scopes, str):
        items = [scopes]
    else:
        try:
            items = list(scopes)
        except TypeError:
            raise AuthzError("scopes must be a scope name or an iterable of scope names") from None
    if not all(isinstance(scope, str) for scope in items):
        raise AuthzError("every scope must be a string")
    wanted = sorted(set(items))
    if not wanted:
        raise AuthzError("a token needs at least one scope")
    for scope in wanted:
        if scope not in SCOPES:
            raise AuthzError("unknown scope: %r" % (scope,))
    return wanted


def _scopes_now(store, member_id, org_id, stored):
    """The scopes of a token's row that its member's role grants now. A token keeps the scopes of its issue, so without
    this a member whose role was lowered would act on under the old one. A member who is not in the org holds nothing.
    As stored: a token bound to no org, and a store with no members table (authz used on its own)."""
    if org_id is None or not store.query("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'members'"):
        return stored
    role = store.query("SELECT role FROM members WHERE id = ? AND org_id = ?", (member_id, org_id))
    return stored & ROLES.get(role[0][0], frozenset()) if role else frozenset()


def _read_token(store, token_id):
    """The stored row for `token_id` as the store holds it now, its scopes cut to the member's present role, or None (also
    for a value that is not an id). Every gate reads a token through here, so none judges by a role that is gone."""
    if not _is_id(token_id):
        return None
    rows = store.query("SELECT member_id, org_id, scopes, expires_at, parent, revoked, salt, hash "
                       "FROM tokens WHERE id = ?", (token_id,))
    if not rows:
        return None
    member_id, org_id, scopes, expires_at, parent, revoked, salt, digest = rows[0]
    return _Row(member_id, org_id, _scopes_now(store, member_id, org_id, frozenset(json.loads(scopes))), expires_at, parent,
                bool(revoked), salt, digest)


def _not_live(row, now):
    """Why a stored row does not authorize a call now, or None when it does."""
    if row is None:
        return "unknown"
    if row.revoked:
        return "revoked"
    if row.expires_at <= now:
        return "expired"
    return None


def _check_actor(store, token_id, scope, org_id):
    """(reason, row): reason None when the token as it is read now is live, holds `scope` and is bound to `org_id`;
    otherwise why not. Reads only: the caller audits a refusal."""
    row = _read_token(store, token_id)
    why = _not_live(row, _now())
    if why is not None:
        return why, row
    held = isinstance(scope, str) and scope in row.scopes  # an unhashable value is not a scope, not a crash
    if held and org_id == row.org_id:
        return None, row
    return ("org" if held else "scope"), row


def counted_as(store, token_id):
    """The token a refusal is counted under: for a cookie session the API token that started it, since a member can start one
    session after another and would have a new budget each time; else the token itself."""
    if store.query("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'web_sessions'"):
        for (parent,) in store.query("SELECT t.parent FROM tokens t JOIN web_sessions w ON w.token_id = t.id WHERE t.id = ?", (token_id,)):
            return parent or token_id
    return token_id


def _bucket(store, row, token_id, reason):
    """The refusals that share one hourly budget (store.audit_refusal): a known token's by reason, and all unknown ones
    together, so junk never hides what a real token was refused."""
    return "authz|%s|%s" % (reason, counted_as(store, token_id) if row else "unknown")


def _refused(store, row, token_id, action, reason, detail):
    """Audit a refused issue or revoke, on the token's budget for that action and reason."""
    store.audit_refusal("%s|%s" % (_bucket(store, row, token_id, reason), action), row.member_id if row else ANONYMOUS, DENIED_ACTION, action,
                        dict(detail, reason=reason))


def _audit_denial(store, row, token_id, target, reason, org_id):
    store.audit_refusal(_bucket(store, row, token_id, reason), row.member_id if row else ANONYMOUS, DENIED_ACTION, _plain(target),
                        {"reason": reason, "org": _plain(org_id), "token": _shape(token_id)})


@dataclasses.dataclass(frozen=True)
class Actor:
    """A token's identity as authenticate() read it. A snapshot: can() and the gates re-read the row, so a revoked
    or expired actor is refused whatever the snapshot says. Trusted only when sealed by authenticate() (_trusted)."""
    member_id: str
    org_id: object
    scopes: frozenset
    token_id: str
    store: object = dataclasses.field(repr=False, compare=False)
    seal: str = dataclasses.field(default="", repr=False, compare=False)
    digest: str = dataclasses.field(default="", repr=False, compare=False)  # the row's hash (recheck compares it)

    def can(self, scope, org_id=None):
        """True when the token, read now, is live, carries `scope`, and the call names the org it is bound to (an
        unbound token matches only a call that names no org). A denial adds one audit row and returns False; an
        actor that is not sealed (hand-built, or replace()d) is forged: audited, and False."""
        if not _trusted(self, self.store):
            _forged(self.store, self, scope, org_id)
            return False
        reason, row = _check_actor(self.store, self.token_id, scope, org_id)
        if reason is None:
            return True
        _audit_denial(self.store, row, self.token_id, scope, reason, org_id)
        return False


def _secret_record():
    """A new token's id, secret and hash."""
    secret = secrets.token_urlsafe(32)
    return st.new_id(), secret, _fast(secret)


def _write_token(store, rec, audit_actor, member_id, wanted, org_id, ttl, action, parent, extra=None, *, issued_at=None):
    """Insert the token and its audit row atomically. Parent-bound lifetimes use the instant checked by the caller."""
    token_id, secret, digest = rec
    now = _now() if issued_at is None else issued_at
    with store.tx() as db:
        db.execute("INSERT INTO tokens (id, member_id, org_id, scopes, salt, hash, issued_at, expires_at, revoked, "
                   "parent) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)",
                   (token_id, member_id, org_id, json.dumps(wanted), "", digest, now, now + ttl, parent))
        store.audit(audit_actor, action, token_id,
                    dict({"member": member_id, "scopes": wanted, "org": org_id, "ttl": ttl, "parent": parent},
                         **(extra or {})))
    return "%s.%s" % (token_id, secret)


def _issue_refusal(store, actor, member_id, wanted, org_id, members):
    """Why an issue is refused under the issuer's token as it is read now: (reason, detail, row); reason None when
    it is allowed. Reads only: the caller audits."""
    reason, row = _check_actor(store, actor.token_id, ADMIN_SCOPE, org_id)
    if reason is not None:
        return reason, {}, row
    missing = sorted(set(wanted) - row.scopes)
    if missing:
        return "scopes_not_held", {"scopes": missing}, row
    held = members.held_scopes(member_id, org_id)
    if held is None:
        return "not_a_member", {}, row
    over = sorted(set(wanted) - frozenset(held))  # a token never carries a scope its member does not hold
    if over:
        return "scopes_not_held_by_member", {"scopes": over}, row
    above = sorted(frozenset(held) - row.scopes)
    if above:
        return "member_outranks_actor", {"scopes": above}, row
    return None, {}, row


def issue(store, actor, member_id, scopes, ttl, org_id=None, *, members):
    """Issue a token for `member_id` with `scopes` valid for `ttl` seconds, on behalf of `actor`. The actor's token,
    read now, needs tokens:admin for `org_id` and must hold every requested scope; `member_id` must be a member of
    `org_id` (per `members`) holding no scope the actor lacks; the token never outlives the actor's token and records
    it as its parent. Returns the token text once; only its hash is stored. A refusal is audited and raises
    Denied: forged (an actor authenticate() did not seal), tokens_admin, then bad_input for a bad argument (after the
    tokens:admin gate, so a viewer is always audited first)."""
    if not _trusted(actor, store):
        _forged(store, actor, ISSUE_ACTION, org_id)
        raise Denied("forged")
    if not actor.can(ADMIN_SCOPE, org_id):
        raise Denied("tokens_admin")
    try:
        wanted = _scope_list(scopes)
    except AuthzError:
        _bad_input(store, actor, ISSUE_ACTION, "scopes")
    try:
        _check_args(member_id, org_id, ttl)
    except AuthzError:
        _bad_input(store, actor, ISSUE_ACTION, "member_id, org_id or ttl")
    rec = _secret_record()
    token, refused = None, None
    with store.tx():
        reason, detail, row = _issue_refusal(store, actor, member_id, wanted, org_id, members)
        # The insert may cross a whole second after this check. Never restart the checked lifetime.
        issued_at = _now()
        if reason is None and issued_at + ttl > row.expires_at:
            reason, detail = "outlives_issuer", {"expires_at": row.expires_at}
        if reason is None:
            token = _write_token(store, rec, row.member_id, member_id, wanted, org_id, ttl, ISSUE_ACTION,
                                 actor.token_id, issued_at=issued_at)
        else:
            _refused(store, row, actor.token_id, ISSUE_ACTION, reason,
                     dict(detail, member=member_id, org=org_id, token=_shape(actor.token_id)))
            refused = reason
    if refused is not None:
        raise Denied(refused)
    return token


def _check_process_args(store, action, member_id, org_id, ttl):
    """The bad-input refusal both process-entry token paths (bootstrap, recover) share: audited as anonymous with the
    claimed member_id in its detail, then Denied("bad_input")."""
    try:
        _check_args(member_id, org_id, ttl)
    except AuthzError:
        store.audit(ANONYMOUS, DENIED_ACTION, action,
                    {"reason": "bad_input", "claimed": member_id if isinstance(member_id, str) else None})
        raise Denied("bad_input") from None


def bootstrap_owner(store, member_id, ttl, org_id=None):
    """The very first owner token, the one way in before any token exists. Named in the audit as authz.bootstrap;
    refused (and audited) once any token row exists, revoked ones included. Check and insert share one transaction.

    CLI and process entry only: this function is never mounted on an API route. A refusal is audited as "anonymous"
    with the claimed member_id in its detail, so a caller cannot name itself in the audit."""
    _check_process_args(store, BOOTSTRAP_ACTION, member_id, org_id, ttl)
    rec = _secret_record()
    token = None
    with store.tx() as db:
        if not db.execute("SELECT COUNT(*) FROM tokens").fetchone()[0]:
            token = _write_token(store, rec, member_id, member_id, sorted(ROLES["owner"]), org_id, ttl,
                                 BOOTSTRAP_ACTION, None)
        else:
            store.audit(ANONYMOUS, DENIED_ACTION, BOOTSTRAP_ACTION, {"reason": "bootstrapped", "claimed": member_id})
    if token is None:
        raise Denied("bootstrapped")
    return token


def recover_owner(store, member_id, ttl, org_id=None):
    """A new owner token for a member whose own token is lost, when tokens already exist (B1, T-13537 audit: bootstrap
    stays closed after the first token, so a lost owner token had no way back in). Whoever holds the state folder may
    run it: the CLI's `sampo factory token recover`, the same word as `token new` and `token enroll`; never mounted on
    an API route. The caller names an owner member of the org (authn.recover_token checks it); the old tokens are left
    as they are (a lost token is not a leaked one; revoke through the API if it may be). Audited as authz.recover with
    the number of live tokens the store held. A bad argument is audited as anonymous and refused, like bootstrap."""
    _check_process_args(store, RECOVER_ACTION, member_id, org_id, ttl)
    rec = _secret_record()
    with store.tx() as db:
        live = db.execute("SELECT COUNT(*) FROM tokens WHERE revoked = 0 AND expires_at > ?", (_now(),)).fetchone()[0]
        return _write_token(store, rec, member_id, member_id, sorted(ROLES["owner"]), org_id, ttl, RECOVER_ACTION,
                            None, {"live_tokens": live})


def _org_of(store, token_id):
    row = _read_token(store, token_id)
    return row.org_id if row else None


def _live_admin_ids(store, org_id):
    """The ids of the live tokens of `org_id` that carry tokens:admin (the owner-scoped ones), by their member's role now."""
    rows = store.query("SELECT id, scopes FROM tokens WHERE org_id IS ? AND revoked = 0 AND expires_at > ?", (org_id, _now()))
    return {tid for tid, scopes in rows if ADMIN_SCOPE in json.loads(scopes) and ADMIN_SCOPE in _read_token(store, tid).scopes}


def revoke_under(db, roots, args):
    """Revoke the tokens that `roots` names (a SELECT of ids, with its `args`) and every token issued from them, in the caller's
    transaction. One statement: a list of ids would meet SQLite's limit of variables, and a member with more tokens than that
    could not be removed. Returns how many were not revoked before."""
    return db.execute("UPDATE tokens SET revoked = 1 WHERE revoked = 0 AND id IN (%s)" % (_UNDER % roots), args).rowcount


def revoke(store, actor, token_id):
    """Refuse a token from now on, and every token it issued, on behalf of `actor`. The actor's token, read now, needs
    tokens:admin for the token's org and must hold every scope of the target; the last live tokens:admin token of an
    org cannot be revoked (refused, audited: nobody is locked out by a revoke). True when a live token was revoked;
    a refusal is audited and raises Denied."""
    if not _trusted(actor, store):
        _forged(store, actor, REVOKE_ACTION)
        raise Denied("forged")
    target_org = _org_of(store, token_id)
    if not actor.can(ADMIN_SCOPE, target_org):
        raise Denied("tokens_admin")
    if not _is_id(token_id):
        _bad_input(store, actor, REVOKE_ACTION, "token_id")
    refused, done, cascaded = None, False, 0
    with store.tx() as db:
        reason, row = _check_actor(store, actor.token_id, ADMIN_SCOPE, target_org)
        target = _read_token(store, token_id)
        ids, extra = [], {}
        if reason is None and target is not None and _not_live(target, _now()) is None:
            above = sorted(target.scopes - row.scopes)
            if above:
                reason, extra = "scopes_not_held", {"scopes": above}
            else:
                ids = [r[0] for r in store.query(_UNDER % "SELECT ?", (token_id,))]
                admins = _live_admin_ids(store, target_org)
                if admins & set(ids) and not admins - set(ids):
                    reason = "last_owner"
        if reason is not None:
            _refused(store, row, actor.token_id, REVOKE_ACTION, reason, dict(extra, org=target_org, token=_shape(token_id)))
            refused = reason
        else:
            if ids:
                cascaded = revoke_under(db, "SELECT ?", (token_id,))
                done = True
            store.audit(row.member_id if row else ANONYMOUS, REVOKE_ACTION, token_id,
                        {"revoked": done, "org": target_org, "descendants": max(cascaded - 1, 0)})
    if refused is not None:
        raise Denied(refused)
    return done


def _deny(store, row, reason, token_id):
    store.audit_refusal(_bucket(store, row, token_id, reason), row.member_id if row else ANONYMOUS, DENIED_ACTION, "authenticate",
                        {"reason": reason, "token": _shape(token_id)})
    raise Denied(reason)


def _parsed(authorization_header):
    """(id, secret) of a well-formed "Bearer <id>.<secret>" header, else None."""
    if not isinstance(authorization_header, str) or len(authorization_header) > MAX_HEADER:
        return None
    try:
        authorization_header.encode("utf-8")
    except UnicodeError:
        return None
    scheme, _, rest = authorization_header.strip().partition(" ")
    token_id, dot, secret = rest.strip().partition(".")
    return (token_id, secret) if scheme.lower() == "bearer" and dot and secret and _is_id(token_id) else None


def looks_like_token(authorization_header):
    """True when the header is shaped like one of this module's tokens ("Bearer <12-character id>.<secret>"): the
    shape test authenticate() applies first, without its audit. The server asks it before authenticating a write to a
    path no route has, so a machine's token (another shape) writes no denial row there."""
    return _parsed(authorization_header) is not None


def authenticate(store, authorization_header):
    """Resolve an "Authorization: Bearer <id>.<secret>" header to an Actor, or raise Denied.
    A header that is not text, has a lone surrogate or any other UnicodeError, or has no 12-character id is malformed, and
    a missing one is no attempt: neither is audited, or any stranger could write rows. Busy: the token is of an older build
    and no scrypt slot came free, so nothing was decided and nothing is audited."""
    token_id, secret = _parsed(authorization_header) or (None, None)
    if token_id is None:
        raise Denied("malformed")
    row = _read_token(store, token_id)
    if row is None:
        _deny(store, None, "unknown", token_id)
    fast = _fast(secret)
    if row.salt:
        if (why := _not_live(row, _now())) is not None:  # a dead row's token takes no slot from a live one's
            _deny(store, row, why, token_id)
        try:
            right = hmac.compare_digest(_digest(secret, bytes.fromhex(row.salt)), row.digest)
        except Busy:
            raise
        except AuthzError:
            _deny(store, row, "internal", token_id)
    else:
        right = hmac.compare_digest(fast, row.digest)
    if not right:
        _deny(store, row, "bad_secret", token_id)
    if row.salt:
        with store.tx() as db:
            db.execute("UPDATE tokens SET salt = '', hash = ? WHERE id = ? AND hash = ?", (fast, token_id, row.digest))
            row = _read_token(store, token_id)  # the wait for a slot may have been long: judge the token as it is now
    why = _not_live(row, _now())
    if why is not None:
        _deny(store, row, why, token_id)
    return _actor(row.member_id, row.org_id, row.scopes, token_id, store, fast)


def recheck(store, actor):
    """True while the token an actor was authenticated with is still live, holds the scopes and keeps the digest it had
    (T-11347). The secret was proven once, when the stream opened, so this reads the row and hashes nothing: an open
    event stream re-checks every 2 s, and api.py every request after its body. A refusal is audited (as can() audits its own)."""
    if not _trusted(actor, store):
        return False
    row = _read_token(store, actor.token_id)
    why = _not_live(row, _now())
    if why is None and (row.scopes != actor.scopes or row.digest != actor.digest):
        why = "changed"
    if why is None:
        return True
    _audit_denial(store, row, actor.token_id, "stream", why, actor.org_id)
    return False
