"""Sampo Factory sign-in for the web hub (T-11199), on T-10506's authz. authz owns the tokens, scopes, sealed Actors and
the revoke cascade; this module adds only what the page needs and authz lacks:

  - Members: the membership lookup authz.issue asks (the members table's role, as authz's scopes);
  - sessions: a cookie the page holds, which is an authz token issued by the API token that started it (its parent),
    the same member, org and scopes, expiring no later than the parent. A session is marked in web_sessions so a
    session cannot start another session (only an API token can), and so sign-out can name it;
  - authenticate: authz.authenticate, returning None instead of raising (the api's contract), and refusing a token
    whose ancestor chain has a revoked or expired link, so a parent revoked without a cascade still ends its children;
  - revoke_member: the removal of a member revokes every live token of theirs and every token those issued (run by
    orgs.py inside the removal's transaction); a lowered role revokes those that hold more than the new role;
  - open codes (T-14776): `sampo factory open` stores the hash of a one-time code tied to a live owner token, valid
    OPEN_CODE_SECONDS; redeem_open_code signs the browser in once with it (a cookie session of that token).

Stdlib only. Owns its tables (web_sessions, open_codes) through ensure_schema."""
import hashlib
import json
import re
import secrets
import shlex
import time

from sampo.base.text import plain
from sampo.factory import authz
from sampo.factory import store as st

SESSION_SECONDS = 30 * 86400
SESSIONS_MAX = 50  # live cookie sessions of one member; the oldest ends when one more starts
DEFAULT_TTL = 30 * 86400  # an API token issued by the page's route, unless its body names a ttl
SESSION_ACTION = "authn.session"
SESSION_SCHEMA = """CREATE TABLE IF NOT EXISTS web_sessions (
    token_id TEXT PRIMARY KEY, started_at INTEGER NOT NULL)"""
OPEN_CODE_SECONDS = 60
OPEN_SCHEMA = """CREATE TABLE IF NOT EXISTS open_codes (
    code_hash TEXT PRIMARY KEY, token_id TEXT NOT NULL REFERENCES tokens (id), expires_at INTEGER NOT NULL,
    used INTEGER NOT NULL DEFAULT 0)"""
OPEN_ACTION = "authn.open"
_ANCESTRY_LIMIT = 64  # a chain deeper than this is refused: no legitimate issuer tree is that deep


def ensure_schema(store):
    """The tables the sign-in reads: the org tables (members), authz's token table, web_sessions and open_codes."""
    from sampo.factory import orgs  # a lazy import: orgs imports this module for revoke_member
    orgs.ensure_schema(store)
    store.ensure("authz", authz.SCHEMA_VERSION, authz.SCHEMA)
    store.ensure("open_codes", 1, OPEN_SCHEMA)
    store.ensure("tokens_member", 1, "CREATE INDEX IF NOT EXISTS tokens_member ON tokens (member_id)")
    return store.ensure("web_sessions", 1, SESSION_SCHEMA)


class Members:
    """The membership lookup authz.issue takes: the scopes a member holds in an org, from the members table's role, or
    None when the member is not in that org (and for the unbound scope, None: the page issues only org-bound tokens)."""

    def __init__(self, store):
        self.store = store

    def held_scopes(self, member_id, org_id):
        if org_id is None:
            return None
        rows = self.store.query("SELECT role FROM members WHERE id = ? AND org_id = ?", (member_id, org_id))
        if not rows:
            return None
        return authz.role_scopes(rows[0][0])


def authenticate(store, header):
    """The Actor for an "Authorization: Bearer <id>.<secret>" header, or None (authz audits the refusal). A token whose
    issuer chain has a revoked or expired link is refused here too: a revoke that did not cascade still ends it.
    authz.Busy passes: it decided nothing."""
    try:
        actor = authz.authenticate(store, header)
    except authz.Denied:
        return None
    return actor if _issuers_live(store, actor) else None


def _issuers_live(store, actor):
    """Whether every token above the actor's is live; a refusal is audited, within its budget."""
    if _ancestry_live(store, actor.token_id):
        return True
    store.audit_refusal("authn|parent_revoked|" + authz.counted_as(store, actor.token_id), actor.member_id, "authn.denied", authz._shape(actor.token_id),
                        {"reason": "parent_revoked"})
    return False


def recheck(store, actor):
    """The re-check of an actor authenticate() already proved (T-11347): the token row (authz.recheck) and its issuer chain,
    without the secret. False ends the stream, or the request whose body has come in since; the refusal is audited."""
    return authz.recheck(store, actor) and _issuers_live(store, actor)


authenticate.could_be_token = authz.looks_like_token  # api.py reads it for a write to a path no route has (T-13551)
authenticate.counted_as = authz.counted_as  # and this for the budget of a refused write (_write_audit_row)
authenticate.recheck = recheck  # api.py's event streams re-check through it, not through authenticate (T-11347)


def _ancestry_live(store, token_id):
    """True when every token above token_id (its parent, the parent's parent, ...) is live now."""
    now = int(time.time())
    current = token_id
    for _ in range(_ANCESTRY_LIMIT):
        rows = store.query("SELECT parent FROM tokens WHERE id = ?", (current,))
        if not rows:
            return False
        parent = rows[0][0]
        if parent is None:
            return True
        live = store.query("SELECT revoked, expires_at FROM tokens WHERE id = ?", (parent,))
        if not live or live[0][0] or live[0][1] <= now:
            return False
        current = parent
    return False


def slug(name):
    """A URL-safe name for an org, shown beside it; the id is what the API takes."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "org"


def is_session(store, token_id):
    return bool(store.query("SELECT 1 FROM web_sessions WHERE token_id = ?", (token_id,)))


def kind(store, token_id):
    """'session' for a cookie session, 'api' for any other token (the only kind that may start a session)."""
    return "session" if is_session(store, token_id) else "api"


def start_session(store, actor):
    """A cookie session for `actor` (an API token's Actor, freshly authenticated): an authz token with the actor's member,
    org and scopes, parent = the actor's token, and a life no longer than the parent's. Returns the token text. A member has
    SESSIONS_MAX live ones: past that the oldest that issued no live token ends (other people may work with what one issued), or
    the oldest of all when each has, with its tokens. The member's dead rows go."""
    rec = authz._secret_record()
    with store.tx() as db:
        # the parent is read in the transaction that creates the session
        row = db.execute("SELECT expires_at, revoked FROM tokens WHERE id = ?", (actor.token_id,)).fetchone()
        now = authz._now()
        if not row or row[0] <= now:
            raise authz.Denied("expired")
        if row[1]:
            raise authz.Denied("revoked")
        ttl = min(SESSION_SECONDS, row[0] - now)
        token = authz._write_token(store, rec, actor.member_id, actor.member_id, sorted(actor.scopes), actor.org_id,
                                   ttl, SESSION_ACTION, actor.token_id, issued_at=now)
        db.execute("INSERT INTO web_sessions (token_id, started_at) VALUES (?, ?)", (rec[0], now))
        # by the order they came in, since the clock may have been set back
        ended = authz.revoke_under(db, "SELECT id FROM (SELECT t.id FROM tokens t JOIN web_sessions w ON w.token_id = t.id WHERE t.member_id = ? "
                                       "AND t.revoked = 0 AND t.expires_at > ? ORDER BY t.id = ? DESC, EXISTS (SELECT 1 FROM tokens c WHERE "
                                       "c.parent = t.id AND c.revoked = 0 AND c.expires_at > ?) DESC, w.rowid DESC LIMIT -1 OFFSET ?)",
                                   (actor.member_id, now, rec[0], now, SESSIONS_MAX))
        if ended:
            store.audit("session", "authn.session.end", authz._shape(rec[0]), {"tokens": ended, "why": "more than %d sessions" % SESSIONS_MAX})
        st.drop_dead_sessions(db, now, actor.member_id)
    return token


def open_target(store, org=None, member=None):
    """(org name, member name, token id) that `sampo factory open` signs in: the one owner with a live API token whose
    issuers are all live, by the newest such token (a session cannot be the parent of another session). org and member
    narrow it. ValueError, with the choices, when no owner or more than one is left."""
    rows = store.query("SELECT o.name, m.name, t.id FROM tokens t JOIN members m ON m.id = t.member_id JOIN orgs o "
                       "ON o.id = m.org_id WHERE (? IS NULL OR o.name = ?) AND (? IS NULL OR m.name = ?) AND m.role = 'owner' "
                       "AND t.revoked = 0 AND t.expires_at > ? AND t.id NOT IN (SELECT token_id FROM web_sessions) "
                       "ORDER BY t.issued_at DESC", (org, org, member, member, authz._now()))
    live = {}
    for o, m, token_id in rows:
        if (o, m) not in live and _ancestry_live(store, token_id):
            live[(o, m)] = token_id
    if len(live) == 1:
        (o, m), token_id = next(iter(live.items()))
        return o, m, token_id
    if live:
        raise ValueError("more than one owner can sign in here, name one: "
                         + "; ".join("--org %s --member %s" % (shlex.quote(plain(o)), shlex.quote(plain(m))) for o, m in sorted(live)))
    raise ValueError("no live owner token%s%s: sampo factory token recover makes one"
                     % (" for %s" % member if member else "", " in %s" % org if org else ""))


def machine_owner(store):
    """(org id, member id) of the member this hub was set up for, while still an owner of that org, else None. The store's
    first token names it: only `sampo factory token new`, run by whoever holds the state folder, makes one, once
    (authz.bootstrap_owner), and only a dead session's row is ever deleted, which has a parent. Another org's owner, or a later one of the same org, is a
    member of the hub and not the person whose machine it runs on."""
    rows = store.query("SELECT t.org_id, t.member_id FROM (SELECT org_id, member_id, parent FROM tokens ORDER BY rowid LIMIT 1) t "
                       "JOIN members m ON m.id = t.member_id AND m.org_id = t.org_id WHERE m.role = 'owner' AND t.parent IS NULL")
    return tuple(rows[0]) if rows else None


def _code_hash(code):
    """A one-time code is 256 random bits, so its SHA-256 needs no salt: the store keeps only this."""
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def issue_open_code(store, token_id):
    """A one-time code for a live API token, valid OPEN_CODE_SECONDS: its hash is stored and the code is returned once.
    Refused (ValueError) for a token that is revoked, expired, a session, or has a dead issuer."""
    code = secrets.token_urlsafe(32)
    now = authz._now()
    with store.tx() as db:
        row = db.execute("SELECT expires_at, revoked FROM tokens WHERE id = ?", (token_id,)).fetchone()
        if not row or row[1] or row[0] <= now or is_session(store, token_id) or not _ancestry_live(store, token_id):
            raise ValueError("the token is not a live API token, so no open code can be made for it")
        db.execute("INSERT INTO open_codes (code_hash, token_id, expires_at) VALUES (?, ?, ?)",
                   (_code_hash(code), token_id, now + OPEN_CODE_SECONDS))
    return code


def open_code_over(store, code):
    """Whether a one-time code is of no more use: redeemed, past its time, or not in the store."""
    row = store.query("SELECT used, expires_at FROM open_codes WHERE code_hash = ?", (_code_hash(code),))
    return not row or bool(row[0][0]) or row[0][1] <= authz._now()


def redeem_open_code(store, code):
    """Sign the browser in with a one-time code: (session secret, None), or (None, reason) for an unknown, used, expired
    or revoked code. The check and the mark as used share one transaction, so a code signs in once, and every attempt is
    audited. The session starts after that transaction, and start_session checks the token again."""
    digest = _code_hash(code) if isinstance(code, str) and 0 < len(code) <= 128 else None
    with store.tx() as db:
        row = db.execute("SELECT token_id, expires_at, used FROM open_codes WHERE code_hash = ?",
                         (digest,)).fetchone() if digest else None
        now = authz._now()
        tok = authz._read_token(store, row[0]) if row else None
        if row is None:
            reason = "unknown"
        elif row[2]:
            reason = "used"
        elif row[1] <= now:
            reason = "expired"
        elif tok is None or tok.revoked or tok.expires_at <= now or not _ancestry_live(store, row[0]):
            reason = "revoked"
        else:
            reason = None
            db.execute("UPDATE open_codes SET used = 1 WHERE code_hash = ?", (digest,))
        who, what = tok.member_id if tok else authz.ANONYMOUS, authz._shape(row[0]) if row else "open_codes"
        if reason is None:
            store.audit(who, OPEN_ACTION, what, {"result": "signed_in"})
        else:
            store.audit_refusal("authn|open|" + reason, who, OPEN_ACTION, what, {"result": reason})
    if reason is not None:
        return None, reason
    try:
        return start_session(store, authz._actor(tok.member_id, tok.org_id, tok.scopes, row[0], store)), None
    except authz.Denied as e:
        return None, e.reason


def end_session(store, token_id):
    """Revoke a cookie session and whatever it issued. A no-op for a token that is not a session."""
    with store.tx() as db:
        if not db.execute("SELECT 1 FROM web_sessions WHERE token_id = ?", (token_id,)).fetchone():
            return False
        ended = authz.revoke_under(db, "SELECT ?", (token_id,))
        store.audit("session", "authn.session.end", authz._shape(token_id), {"tokens": ended})
    return True


def revoke_member(db, member_id, keep=None):
    """Revoke every live token of `member_id` and every token issued from those, in the caller's transaction (orgs.py
    runs it inside the member's removal). With `keep`, the scopes of the member's new role, only the tokens that hold more
    than those and what they issued (inside a role change): a former owner may have issued tokens in another member's
    name, so what an old token issued goes with it. Returns how many tokens were revoked."""
    roots, args = "SELECT id FROM tokens WHERE member_id = ? AND revoked = 0", [member_id]
    if keep is not None:
        roots += " AND EXISTS (SELECT 1 FROM json_each(tokens.scopes) s WHERE s.value NOT IN (SELECT value FROM json_each(?)))"
        args.append(json.dumps(sorted(keep)))
    return authz.revoke_under(db, roots, args)


def new_token(store, org_name, member_name, ttl=DEFAULT_TTL):
    """`sampo factory token new`: the first owner's token, printed once. Refused once any token exists (authz's
    bootstrap, one first owner per store). With no org yet it creates the org and the owner; with the org present, the
    named member must be its owner. Returns the token text."""
    if not org_name or not member_name:
        raise ValueError("--org and --member are required")
    if plain(org_name) != org_name or plain(member_name) != member_name:  # as the API's names (orgs._text)
        raise ValueError("--org and --member must not contain control, direction or hidden characters")
    with store.tx() as db:
        if db.execute("SELECT 1 FROM tokens LIMIT 1").fetchone():
            raise ValueError("this store already has a token: an owner issues one through POST "
                             "/api/v1/orgs/{org}/tokens; a lost owner token: sampo factory token recover")
        found = db.execute("SELECT id FROM orgs WHERE name = ?", (org_name,)).fetchone()
        if found is None:
            if db.execute("SELECT 1 FROM orgs LIMIT 1").fetchone() is not None:
                raise ValueError("org %s does not exist, and only the first org is created here: an owner adds "
                                 "members through the API" % org_name)
            oid, mid, now = st.new_id(), st.new_id(), st.now()
            db.execute("INSERT INTO orgs (id, name, created_at) VALUES (?, ?, ?)", (oid, org_name, now))
            db.execute("INSERT INTO members (id, org_id, name, role, created_at) VALUES (?, ?, ?, 'owner', ?)",
                       (mid, oid, member_name, now))
        else:
            oid = found[0]
            row = db.execute("SELECT id, role FROM members WHERE org_id = ? AND name = ?", (oid, member_name)).fetchone()
            if row is None:
                raise ValueError("no member %s in org %s" % (member_name, org_name))
            if row[1] != "owner":
                raise ValueError("the first token belongs to an owner, and %s is a %s" % (member_name, row[1]))
            mid = row[0]
        try:
            return authz.bootstrap_owner(store, mid, ttl, org_id=oid)
        except authz.Denied as e:
            raise ValueError("this store already has a token: an owner issues one through POST "
                             "/api/v1/orgs/{org}/tokens; a lost owner token: sampo factory token recover (%s)" % e.reason) from None


def recover_token(store, org_name, member_name, ttl=DEFAULT_TTL):
    """`sampo factory token recover` (B1): a new owner token for an existing owner when the old ones are lost, which
    new_token refuses once any token exists. The org and the member must exist and the member must be its owner; the
    old tokens stay valid. Returns the token text once."""
    if not org_name or not member_name:
        raise ValueError("--org and --member are required")
    denied = None
    with store.tx() as db:  # the role is read and the token issued in this one transaction (recover_owner joins it)
        found = db.execute("SELECT id FROM orgs WHERE name = ?", (org_name,)).fetchone()
        if found is None:
            raise ValueError("no org named %s (sampo factory org list names them)" % org_name)
        row = db.execute("SELECT id, role FROM members WHERE org_id = ? AND name = ?", (found[0], member_name)).fetchone()
        if row is None:
            raise ValueError("no member %s in org %s" % (member_name, org_name))
        if row[1] != "owner":
            raise ValueError("a recovered token belongs to an owner, and %s is a %s" % (member_name, row[1]))
        try:
            return authz.recover_owner(store, row[0], ttl, org_id=found[0])
        except authz.Denied as e:  # held until the transaction ends: raising here would roll back the refusal's audit row
            denied = e
    raise ValueError("the token could not be issued (%s)" % denied.reason) from None
