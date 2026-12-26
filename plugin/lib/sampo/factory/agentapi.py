"""One open Factory request per asking member. No dispatch or credentials in the queue.

A signed-in writer delegates a single suggestion for one key to a different, named org member.
Only an API token limited to project contributions and config reads may answer. A reply is
immutable. The original requester reviews it in a session and applies or dismisses it.
The normal org setting path handles validation, writes, history and events. The sole view
specification here is an ordered list of existing view names, never URLs, markup or code.
"""
import json

from sampo.factory import authn, authz, config
from sampo.factory import store as st
from sampo.knobs import layers

PATH = "/api/v1/orgs/{org}/requests"
LINKS = "workspace.links"
VIEWS = ("machines", "sessions", "tasks", "lanes", "trains", "costs", "deployments", "providers", "settings")
AGENT = frozenset({"projects:write", "config:read"})
SCHEMA = """
CREATE TABLE IF NOT EXISTS agent_requests (
    id TEXT PRIMARY KEY, org TEXT NOT NULL REFERENCES orgs(id), asker TEXT NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    agent TEXT NOT NULL, phase TEXT NOT NULL, data TEXT NOT NULL, token_id TEXT,
    UNIQUE(org, asker));
CREATE INDEX IF NOT EXISTS agent_assignments ON agent_requests(org, agent, phase);
CREATE TABLE IF NOT EXISTS workspace_links (
    org TEXT PRIMARY KEY REFERENCES orgs(id), revision INTEGER NOT NULL, links TEXT NOT NULL)
"""


def ensure_schema(store):
    store.ensure("agent_requests", 1, SCHEMA)


def _require(ok, status=403):
    if not ok:
        if status == 409:
            raise config.Refused(409, "conflict", "request or target changed; refresh before continuing")
        if status == 400:
            raise config.Refused(400, "bad_request", "invalid request or proposal")
        raise config.Refused(403, "denied", "this actor cannot perform that action")


def _agent(store, org, member, token):
    reason, row = authz._check_actor(store, token, "projects:write", org)
    _require(not reason and row.member_id == member and row.scopes == AGENT
             and AGENT <= config._held(store, org, member) and authn.kind(store, token) == "api"
             and authn._ancestry_live(store, token))


def _snapshot(db, org, key):
    if key == LINKS:
        row = db.execute("SELECT revision, links FROM workspace_links WHERE org=?", (org,)).fetchone()
        return (row[0], {"value": json.loads(row[1])}) if row else (0, {"value": []})
    layers._load_catalogue()
    try:
        knob = layers.REG.get(key)
    except KeyError:
        raise config.Refused(400, "bad_key", "unknown setting") from None
    _require(knob.type in ("int", "float", "choice", "bool"), 400)
    entry = config._entry(db, org, knob)
    _require(not entry["pin"], 409)
    return entry["revision"], ({"value": entry["value"]} if entry["is_set"] else {"unset": True})


def _clean(key, value):
    if key == LINKS:
        _require(isinstance(value, list) and len(value) <= len(VIEWS)
                 and all(v in VIEWS for v in value) and len(set(value)) == len(value), 400)
        return {"value": value}
    return {"value": config._change({"key": key, "value": value})[2]}


def _apply(ctx, db, org, request, data, change):
    key, expected = data["key"], data["revision"]
    _require(_snapshot(db, org, key)[0] == expected, 409)
    if key == LINKS:
        links = _clean(key, change["value"])["value"]
        db.execute("INSERT INTO workspace_links VALUES (?, ?, ?) ON CONFLICT(org) DO UPDATE SET "
                   "revision=excluded.revision, links=excluded.links", (org, expected + 1, json.dumps(links)))
        ctx.emit("workspace.changed", {"request": request}, org_id=org)
    else:
        status, _ = config._put(ctx, {"org": org}, dict(change, key=key, expected=expected))
        _require(status == 200, 409)
    data["revision"] = _snapshot(db, org, key)[0]


def _record(db, org, asker):
    row = db.execute("SELECT id, agent, phase, data, token_id FROM agent_requests WHERE org=? AND asker=?",
                     (org, asker)).fetchone()
    if not row:
        return None, None
    return dict(json.loads(row[3]), id=row[0], agent=row[1], phase=row[2]), row[4]


@config._guard
def _get(ctx, params, body):
    org, member = params["org"], ctx.actor.member_id
    with ctx.store.tx() as db:
        config._check(ctx, org, "config:read")
        mine, _ = _record(db, org, member)
        assigned = []
        if "projects:write" in ctx.actor.scopes and "projects:write" in config._held(ctx.store, org, member):
            rows = db.execute("SELECT id, asker, data FROM agent_requests WHERE org=? AND agent=? "
                              "AND phase='waiting' ORDER BY rowid LIMIT 20", (org, member))
            assigned = [dict(json.loads(data), id=i, asker=a) for i, a, data in rows]
        return 200, dict(mine=mine, assigned=assigned, links=_snapshot(db, org, LINKS)[1]["value"], views=VIEWS)


@config._guard
def _propose(ctx, params, body):
    org, actor = params["org"], ctx.actor
    _require(isinstance(body, dict) and set(body) == {"id", "value"} and isinstance(body["id"], str), 400)
    rid = body["id"]
    with ctx.store.tx() as db:
        config._check(ctx, org, "projects:write")
        _agent(ctx.store, org, actor.member_id, actor.token_id)
        row = db.execute("SELECT asker, data FROM agent_requests WHERE id=? AND org=? AND agent=? AND phase='waiting'",
                         (rid, org, actor.member_id)).fetchone()
        _require(row, 409)
        asker, data = row[0], json.loads(row[1])
        _require("config:write" in config._held(ctx.store, org, asker))
        _require(_snapshot(db, org, data["key"])[0] == data["revision"], 409)
        data["review"] = st.new_id()  # an approval cannot be formed from the unanswered request
        data["after"] = _clean(data["key"], body["value"])
        _require(data["before"] != data["after"], 400)
        db.execute("UPDATE agent_requests SET phase='proposed', data=?, token_id=? WHERE id=?",
                   (json.dumps(data), actor.token_id, rid))
        ctx.audit("agent.propose", rid, dict(data, org=org, asker=asker))
        return 200, {"id": rid}


@config._guard
def _decide(ctx, params, body):
    org, actor = params["org"], ctx.actor
    _require(isinstance(body, dict), 400)
    action, asker = body.get("action"), actor.member_id
    with ctx.store.tx() as db:
        config._check(ctx, org, "config:write")
        config._check(ctx, org, "config:read")
        _require(ctx.via_cookie and authn.is_session(ctx.store, actor.token_id))
        current, token = _record(db, org, asker)
        if action == "ask":
            _require(set(body) == {"action", "agent", "key"} and isinstance(body["key"], str)
                     and isinstance(body["agent"], str), 400)
            _require(current is None, 409)
            rid, agent, key = st.new_id(), body["agent"], body["key"]
            _require(agent != asker and AGENT <= config._held(ctx.store, org, agent))
            revision, before = _snapshot(db, org, key)
            data = dict(key=key, before=before, revision=revision)
            db.execute("INSERT INTO agent_requests VALUES (?, ?, ?, ?, 'waiting', ?, NULL)",
                       (rid, org, asker, agent, json.dumps(data)))
        else:
            fields = {"action", "id"} if action == "dismiss" else {"action", "id", "review"}
            _require(set(body) == fields and action in ("approve", "undo", "dismiss"), 400)
            _require(current and body["id"] == current["id"], 409)
            rid, agent, phase = current.pop("id"), current.pop("agent"), current.pop("phase")
            data = current
            if action == "dismiss":
                db.execute("DELETE FROM agent_requests WHERE id=?", (rid,))
            else:
                approve = action == "approve"
                _require(phase == ("proposed" if approve else "applied"), 409)
                _require(body["review"] == data["review"], 409)
                if approve:
                    _agent(ctx.store, org, agent, token)
                _apply(ctx, db, org, rid, data, data["after" if approve else "before"])
                data["review"] = st.new_id()  # undo needs the version that actually applied
                db.execute("UPDATE agent_requests SET phase=?, data=? WHERE id=?",
                           ("applied" if approve else "undone", json.dumps(data), rid))
        ctx.audit("agent." + action, rid, dict(data, org=org, agent=agent))
        return 200, {"id": rid}


def routes():
    return [("GET", PATH, "config:read", _get), ("POST", PATH, "config:write", _decide),
            ("POST", PATH + "/propose", "projects:write", _propose)]
