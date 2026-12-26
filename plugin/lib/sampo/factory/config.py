"""The Factory's organization layer of the settings (T-10572, k11 of T-10493): an org's settings and pins in the store,
the API route to read and write them, and the provider that stands in for the file-backed one.

layers.py (T-10563) reads the organization layer through `org_provider`, whose default is one JSON file per org under
Sampo's state. install(store) replaces it with a StoreOrgProvider: the same read, write, unset and orgs, over the
`org_config` table, so the settings of an org live with the org (its members, roles and audit chain) and not in one
machine's state folder.

  GET /api/v1/orgs/{org}/config   scope config:read   {"org", "config": {key: value}, "pins": {key: {by, why, at}}}
  PUT /api/v1/orgs/{org}/config   scope config:write  one change per call: {"key", "value"} sets, {"key", "unset": true}
                                  removes, {"key", "pin": true, "why"} pins the key (with "value" in the same call, or the
                                  value it has), {"key", "pin": false} lifts the pin

A value is cleaned by its setting's type (layers.validate) before it is stored; a refusal never echoes the value. Every
change is one audit row (config.set, config.unset, config.pin, config.unpin) and one config.changed event under the org
(the event names the key and the action, not the value). A pin is the org's record that a key is fixed from above: it is
stored and shown here; narrower layers are held to it by the pins check of T-10570, which reads provider.pins(org).
Stdlib only."""
import hashlib
import json

from sampo.base.text import plain
from sampo.factory import authn, authz, orgs
from sampo.factory import store as st
from sampo.knobs import layers

MODULE = "org_config"
VERSION = 1
MAX_VALUE = 4096  # characters of a value's JSON
MAX_WHY = 300
SCHEMA = """CREATE TABLE IF NOT EXISTS org_config (
    org_id TEXT NOT NULL REFERENCES orgs(id), key TEXT NOT NULL, value TEXT NOT NULL,
    updated_by TEXT NOT NULL, updated_at TEXT NOT NULL,
    pinned_by TEXT, pin_why TEXT, pinned_at TEXT,
    PRIMARY KEY (org_id, key))"""
Refused = orgs.Refused


def ensure_schema(store):
    """The org tables first (the foreign key), then this one; True when it was applied now."""
    from sampo.factory import agentapi
    orgs.ensure_schema(store)
    agentapi.ensure_schema(store)
    store.ensure("org_config_history", 1, "CREATE INDEX IF NOT EXISTS config_history ON audit(target, seq)")
    return store.ensure(MODULE, VERSION, SCHEMA)


def _dump(value):
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    if len(text) > MAX_VALUE:
        raise Refused(400, "bad_value", "the value is over %d characters" % MAX_VALUE)
    return text


def _view(db, org):
    config, pins = {}, {}
    for key, value, by, why, at in db.execute(
            "SELECT key, value, pinned_by, pin_why, pinned_at FROM org_config WHERE org_id = ? ORDER BY key", (org,)):
        config[key] = json.loads(value)
        if by is not None:
            pins[key] = {"by": by, "why": why, "at": at}
    return {"org": org, "config": config, "pins": pins}


class StoreOrgProvider:
    """layers.org_provider over the store: read(org) -> {key: value}, write(org, key, value), unset(org, key), orgs()."""

    def __init__(self, store):
        self.store = store
        ensure_schema(store)

    def read(self, org):
        rows = self.store.query("SELECT key, value FROM org_config WHERE org_id = ?", (org,))
        return {key: json.loads(value) for key, value in rows}

    def pins(self, org):
        """{key: {by, why, at}} for the org's pinned keys (what the pins check of T-10570 reads)."""
        rows = self.store.query("SELECT key, pinned_by, pin_why, pinned_at FROM org_config "
                                "WHERE org_id = ? AND pinned_by IS NOT NULL", (org,))
        return {key: {"by": by, "why": why, "at": at} for key, by, why, at in rows}

    def write(self, org, key, value, member="system"):
        text = _dump(value)
        with self.store.tx() as db:
            if db.execute("SELECT 1 FROM orgs WHERE id = ?", (org,)).fetchone() is None:
                raise layers.Refused("no such organization")
            _put_value(db, org, key, text, member)

    def unset(self, org, key):
        with self.store.tx() as db:
            db.execute("DELETE FROM org_config WHERE org_id = ? AND key = ?", (org, key))

    def orgs(self):
        return [r[0] for r in self.store.query("SELECT DISTINCT org_id FROM org_config ORDER BY org_id")]


def install(store):
    """Make the store's layer the organization layer of layers.py; returns the provider."""
    layers.org_provider = StoreOrgProvider(store)
    return layers.org_provider


def _put_value(db, org, key, text, member):
    # an upsert that leaves the pin columns alone: a write through the layers does not lift a pin
    db.execute("INSERT INTO org_config (org_id, key, value, updated_by, updated_at) VALUES (?, ?, ?, ?, ?) "
               "ON CONFLICT (org_id, key) DO UPDATE SET value = excluded.value, updated_by = excluded.updated_by, "
               "updated_at = excluded.updated_at", (org, key, text, member, st.now()))


# --- the route ---

def _guard(fn):
    def run(ctx, params, body):
        try:
            return fn(ctx, params, body)
        except Refused as e:
            return e.status, {"error": {"code": e.code, "message": str(e)}}
    return run


def _org_exists(db, org):
    if db.execute("SELECT 1 FROM orgs WHERE id = ?", (org,)).fetchone() is None:
        raise Refused(404, "not_found", "no such org")


def _change(body):
    """(key, has_value, value, unset, pin, why) from a PUT body, or Refused."""
    if not isinstance(body, dict):
        raise Refused(400, "bad_request", "the body must be a JSON object")
    key = body.get("key")
    if not isinstance(key, str) or not key:
        raise Refused(400, "bad_request", "key must be the name of a setting")
    unset, pin, why = body.get("unset", False), body.get("pin"), body.get("why")
    has_value = "value" in body
    if unset is not False and unset is not True:
        raise Refused(400, "bad_request", "unset must be true or false")
    if pin is not None and not isinstance(pin, bool):
        raise Refused(400, "bad_request", "pin must be true or false")
    if why is not None and (not isinstance(why, str) or len(why) > MAX_WHY or plain(why) != why):
        raise Refused(400, "bad_request", "why must be text of at most %d characters" % MAX_WHY)
    if unset and (has_value or pin is not None):
        raise Refused(400, "bad_request", "unset takes no value and no pin")
    if not (has_value or unset or pin is not None):
        raise Refused(400, "bad_request", "say what to change: value, unset or pin")
    value = None
    if has_value:
        try:
            value = layers.validate(key, body["value"])
        except layers.Refused as e:
            raise Refused(400, "bad_key" if str(e).startswith("no setting named") else "bad_value", str(e)) from None
    else:
        try:
            layers.validate(key, None)  # only to learn whether the name is a setting; its type refuses None
        except layers.Refused as e:
            if str(e).startswith("no setting named"):
                raise Refused(400, "bad_key", str(e)) from None
    return key, has_value, value, unset, pin, why


def _held(store, org, member):
    return authn.Members(store).held_scopes(member, org) or frozenset()


def _check(ctx, org, scope):
    # The HTTP scope gate precedes the body read. At commit time a token can have been
    # revoked or its member demoted, even though the scopes on the token did not change.
    actor = ctx.actor
    if not (actor.can(scope, org) and authn._ancestry_live(ctx.store, actor.token_id)
            and scope in _held(ctx.store, org, actor.member_id)):
        raise Refused(403, "denied", "this actor cannot perform that action")


def _is_owner(ctx, org):
    """Whether the token and its member's present role both hold what an owner alone has (T-11205: Knob.owner)."""
    return authz.ADMIN_SCOPE in (ctx.actor.scopes & _held(ctx.store, org, ctx.actor.member_id))


def _entry(db, org, knob):
    """Org overrides only. Do not confuse an absent override with the resolved project value."""
    key = knob.key
    info = {name: getattr(knob, name) for name in ("key", "type", "area", "doc", "lo", "hi", "choices", "owner")}
    if knob.type == "secret_ref":
        return dict(info, restricted=True)
    row = db.execute("SELECT value, updated_by, updated_at, pinned_by, pin_why, pinned_at FROM org_config "
                     "WHERE org_id = ? AND key = ?", (org, key)).fetchone()
    value = json.loads(row[0]) if row else None
    pin = {"by": row[3], "why": row[4], "at": row[5]} if row and row[3] is not None else None
    history, undo, latest = [], None, 0
    for seq, at, actor, action, raw in db.execute(
            "SELECT seq, at, actor, action, detail FROM audit WHERE target = ? AND action IN "
            "('config.set', 'config.unset', 'config.pin', 'config.unpin') ORDER BY seq DESC LIMIT 10",
            (f"{org}/{key}",)):
        detail = json.loads(raw)
        if not history:
            latest = seq
            # Older audit rows lack a prior value. Out-of-band provider writes need a fresh review too.
            if not pin and ((action == "config.set" and row and detail["value"] == value and actor == row[1])
                            or (action == "config.unset" and not row)):
                undo = detail.get("before")
        item = dict(at=at, actor=actor, action=action)
        if action == "config.set":
            item["value"] = detail["value"]
        history.append(item)
    revision = hashlib.sha256(json.dumps([org, key, row, latest]).encode()).hexdigest()
    return dict(info, default=knob.default, is_set=bool(row), value=value, pin=pin, history=history,
                revision=revision, undo=undo)


@_guard
def _schema(ctx, params, body):
    org = params["org"]
    layers._load_catalogue()
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _check(ctx, org, "config:read")
        writable = "config:write" in (ctx.actor.scopes & _held(ctx.store, org, ctx.actor.member_id))
        return 200, {"org": org, "writable": writable, "owner": writable and _is_owner(ctx, org),
                     "entries": [_entry(db, org, knob) for knob in layers.REG.all()]}


@_guard
def _get(ctx, params, body):
    org = params["org"]
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _check(ctx, org, "config:read")
        return 200, _view(db, org)


@_guard
def _put(ctx, params, body):
    org = params["org"]
    key, has_value, value, unset, pin, why = _change(body)
    member = ctx.actor.member_id
    done = []  # (action, audit detail)
    with ctx.store.tx() as db:
        _org_exists(db, org)
        _check(ctx, org, "config:write")
        knob = layers.REG.get(key)
        if knob.owner and not _is_owner(ctx, org):
            raise Refused(403, "owner_only", "only an owner of the org changes %s: it says how much runs unasked, or past which gate" % key)
        if "expected" in body:
            current = _entry(db, org, knob)
            if current.get("restricted") or current["pin"] or body["expected"] != current["revision"]:
                raise Refused(409, "conflict", "setting changed or locked; refresh before editing")
        row = db.execute("SELECT pinned_by, value FROM org_config WHERE org_id = ? AND key = ?", (org, key)).fetchone()
        before = {"value": json.loads(row[1])} if row else {"unset": True}
        target = "%s/%s" % (org, key)
        if unset:
            if row is not None:
                db.execute("DELETE FROM org_config WHERE org_id = ? AND key = ?", (org, key))
                done.append(("unset", {"org": org, "key": key}))
        else:
            if has_value:
                _put_value(db, org, key, _dump(value), member)
                row = (row[0] if row else None,)
                done.append(("set", {"org": org, "key": key, "value": value}))
            if pin is True:
                if row is None:
                    raise Refused(409, "not_set", "the key is not set in this org: set a value to pin it")
                db.execute("UPDATE org_config SET pinned_by = ?, pin_why = ?, pinned_at = ? "
                           "WHERE org_id = ? AND key = ?", (member, why or "", st.now(), org, key))
                done.append(("pin", {"org": org, "key": key, "why": why or ""}))
            elif pin is False and row is not None and row[0] is not None:
                db.execute("UPDATE org_config SET pinned_by = NULL, pin_why = NULL, pinned_at = NULL "
                           "WHERE org_id = ? AND key = ?", (org, key))
                done.append(("unpin", {"org": org, "key": key}))
        for action, detail in done:
            if action in ("set", "unset") and knob.type != "secret_ref":
                detail["before"] = before
            ctx.audit("config." + action, target, detail)
        out = _view(db, org)
    for action, _ in done:  # after the write's tx has its rows: an event is named only for a change that stands
        ctx.emit("config.changed", {"org": org, "key": key, "action": action}, org_id=org)
    return 200, out


def routes():
    from sampo.factory import agentapi
    return agentapi.routes() + [
        ("GET", "/api/v1/orgs/{org}/config", "config:read", _get),
        ("GET", "/api/v1/orgs/{org}/config/schema", "config:read", _schema),
        ("PUT", "/api/v1/orgs/{org}/config", "config:write", _put),
    ]
