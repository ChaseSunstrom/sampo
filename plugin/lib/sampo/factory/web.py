"""The Factory hub's web routes (T-11199): the page (/), its flat static files, the cookie session the page holds
(/api/v1/session), the read routes the page calls (me, the org tree, machines, environments, deployments), the token
routes an owner uses (issue, revoke) and the org-level deploy routes the page's views name.

Route contract: api.py's (routes() -> [(method, pattern, scope, handler)]); ANONYMOUS lists the routes served with no
token, OPTIONAL_AUTH the anonymous ones whose handler reads the actor when a token is sent, SELF_SCOPED the scoped
routes with no org in their path. Tokens, scopes and sealed Actors are T-10506's (authz.py); authn.py holds the cookie
sessions and the member-removal revoke.

The page: index.html with each __NONCE__ replaced by a fresh nonce, under a CSP that allows scripts and styles from
this origin and the nonce only (no inline code, no eval). Static files come from plugin/web/factory, flat names only.

Session: POST /api/v1/session with an API token (its Actor, from `Authorization: Bearer <id>.<secret>`) answers 200 and
sets an HttpOnly, SameSite=Strict cookie holding a session token. A session is refused as the bearer of another
session. GET answers 200 {active} with no 401; DELETE ends the session. A cookie-authenticated write needs the
X-Requested-With header (api.py). Stdlib only."""
import datetime
import hashlib
import ipaddress
import json
import os
import re
import secrets
import threading
import time
import weakref
from collections import namedtuple

from sampo.factory import api, authn, authz, collab, deploy, events, livemap, machines, orgs, usage
from sampo.factory import store as st

WEB_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "web", "factory"))
FLAT = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*")
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".svg": "image/svg+xml", ".woff2": "font/woff2"}
NOCACHE = [("Cache-Control", "no-cache")]
NO_STORE = [("Cache-Control", "no-store")]
DEFAULT_TTL = authn.DEFAULT_TTL
_DEP = "/api/v1/orgs/{org}/projects/{project}/deployments"

ANONYMOUS = {("GET", "/"), ("GET", "/static/{name}"), ("GET", "/design/{name}"), ("GET", "/api/v1/session"), ("POST", "/api/v1/session"),
             ("DELETE", "/api/v1/session"), ("GET", "/open/{code}")} | machines.ANONYMOUS  # the machine enroll and report routes check their own token
OPTIONAL_AUTH = {("GET", "/api/v1/session"), ("POST", "/api/v1/session"), ("DELETE", "/api/v1/session")}
SELF_SCOPED = {("GET", "/api/v1/me")}  # /me has no org in its path: it answers for the token's own member

# the authz reasons a token route answers, and their HTTP status (the reason is the public code)
_DENIAL_STATUS = {"bad_input": 400, "not_a_member": 400, "unknown": 404}


def ensure_schema(store):
    """The tables the hub's routes read: the sign-in and token tables, and the machine table the machines route lists
    (its schema lives in machines.py; Machines() creates it when first built)."""
    authn.ensure_schema(store)
    machines.Machines(store)
    deploy.ensure(store)  # the environments and deployments tables the org-level routes read


def _iso(ts):
    if ts is None:
        return None
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _page_csp(nonce):
    return ("default-src 'self'; script-src 'self' 'nonce-%s'; style-src 'self' 'nonce-%s'; img-src 'self' data:; "
            "font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
            % (nonce, nonce))


def _page(ctx, params, body):
    nonce = secrets.token_urlsafe(16)
    with open(os.path.join(WEB_DIR, "index.html"), "rb") as f:
        html = f.read().decode("utf-8").replace("__NONCE__", nonce).encode("utf-8")
    return 200, api.Raw(200, html, TYPES[".html"], [("Content-Security-Policy", _page_csp(nonce))] + NO_STORE)


def _static(ctx, params, body):
    name = params["name"]
    ext = os.path.splitext(name)[1]
    path = os.path.join(WEB_DIR, name)
    if not FLAT.fullmatch(name) or ext not in TYPES or not os.path.isfile(path):
        return 404, {"error": {"code": "not_found", "message": "no such file"}}
    with open(path, "rb") as f:
        return 200, api.Raw(200, f.read(), TYPES[ext], NOCACHE)


DESIGN_TYPES = dict(TYPES, **{".json": "application/json", ".md": "text/markdown; charset=utf-8", ".png": "image/png"})


def _design(ctx, params, body):
    """GET /design/{name} (audit I4, T-12280): the design gallery and its notes (plugin/web/factory/design: gallery.html and the
    stylesheets, scripts, data, shots' folder excluded, DESIGN.md) under one flat path, so the gallery's own relative links work.
    Static files of the repo, no data of the hub's: served like /static."""
    name = params["name"]
    ext = os.path.splitext(name)[1]
    path = os.path.join(WEB_DIR, "design", name)
    if not FLAT.fullmatch(name) or ext not in DESIGN_TYPES or not os.path.isfile(path):
        return 404, {"error": {"code": "not_found", "message": "no such file"}}
    with open(path, "rb") as f:
        return 200, api.Raw(200, f.read(), DESIGN_TYPES[ext], NOCACHE)


TREE_EVENTS = 20000  # the most recorded lane events one tree route folds (the newest)
_CUT = re.compile(r"[0-9]{1,9}")


LANE_CACHE_ORGS = 4
LANE_CACHE_BYTES = 8 << 20  # aggregate raw input budget per open store, before decoding
_LaneSnapshot = namedtuple("_LaneSnapshot", "state diffs total at size")
_lane_caches = weakref.WeakKeyDictionary()
_lane_guard = threading.Lock()


class _LaneCache:
    def __init__(self):
        self.lock = threading.Lock()
        self.version = None
        self.by_org = {}


def _build_snapshot(ctx, org):
    stream, size = _lane_stream(ctx, org)
    state, diffs = livemap.change_inputs(stream)
    return _LaneSnapshot(state, diffs, len(stream), stream[-1]["ts"] if stream else None, size)


def _latest(ctx, org):
    """Share one fold between the org's latest tree and change pages. The API checks each request's scope."""
    store = ctx.store
    # A transaction already holds the store lock. Never wait on a builder that may need that lock,
    # and never share rows that can still roll back.
    if store.read_version() is None:
        return _build_snapshot(ctx, org)
    with _lane_guard:
        cache = _lane_caches.get(store)
        if cache is None:
            cache = _lane_caches[store] = _LaneCache()
    with cache.lock:  # serialize builds per store, leaving writers free during decoding and folding
        version = store.read_version()
        if version != cache.version:
            cache.by_org.clear()
            cache.version = version
        if org in cache.by_org:
            return cache.by_org[org]
        snap = _build_snapshot(ctx, org)
        if snap.size <= LANE_CACHE_BYTES and version == store.read_version():
            while (len(cache.by_org) >= LANE_CACHE_ORGS or
                   sum(s.size for s in cache.by_org.values()) + snap.size > LANE_CACHE_BYTES):
                del cache.by_org[next(iter(cache.by_org))]
            cache.by_org[org] = snap
        return snap


def _tree(ctx, params, body):
    """GET /api/v1/orgs/{org}/tree[/{n}] (T-10619): the org's recorded lane and train events (lane.new, lane.stage,
    lane.commit, lane.land, train.gate) folded through the live map into the work tree, after the first n of them when
    n is given (the page's scrubber). `total` is how many such events the org holds and `upto` how many the tree is
    folded from; an org with none answers the request node alone."""
    n = params.get("n")
    if n is not None and not _CUT.fullmatch(n):
        return _error(400, "bad_input", "the cut is a whole number of events: 0 up")
    names = _machine_names(ctx.store, params["org"])
    if n is None:
        snap = _latest(ctx, params["org"])
        return 200, {"tree": _named(livemap.tree(snap.state), names), "total": snap.total, "upto": snap.total,
                     "at": snap.at}
    stream, _ = _lane_stream(ctx, params["org"])
    upto = min(int(n), len(stream))
    state = livemap.at(livemap.strip_diffs(stream), upto)
    return 200, {"tree": _named(livemap.tree(state), names), "total": len(stream), "upto": upto,
                 "at": stream[upto - 1]["ts"] if upto else None}


def _lane_rows(store, org):
    """The newest TREE_EVENTS of the org's lane and train events as (type, at, data), newest first. When it holds more, each
    machine has a fair share of them (store.fair_level): one that moves its lanes all day hides no other's."""
    # the machine's going offline or being revoked closes its workers on the map (livemap._machine_gone): one row per change
    which = ("FROM events WHERE org_id = ? AND (type LIKE 'lane.%' OR type = 'train.gate' "
             "OR type IN ('machine.offline', 'machine.revoked'))")
    rows = store.query("SELECT type, at, data " + which + " ORDER BY seq DESC LIMIT ?", (org, TREE_EVENTS + 1))
    if len(rows) <= TREE_EVENTS:
        return rows
    held = store.query("SELECT machine, COUNT(*) " + which + " GROUP BY machine", (org,))
    level = st.fair_level([n for _, n in held], TREE_EVENTS)
    found = [r for m, _ in held for r in store.query("SELECT seq, type, at, data " + which + " AND machine IS ? ORDER BY seq DESC LIMIT ?",
                                                     (org, m, level))]
    return [r[1:] for r in sorted(found, reverse=True)]


def _clean(value):
    """An event's data without the characters that hide or reorder text (collab._CONTROL), but with its line ends: a diff has them."""
    if isinstance(value, str):
        return "\n".join(collab._CONTROL.sub("", line) for line in value.split("\n"))
    if isinstance(value, dict):
        return {_clean(k): _clean(v) for k, v in value.items()}
    return [_clean(v) for v in value] if isinstance(value, list) else value


def _lane_stream(ctx, org):
    """The org's lane and train events, oldest first, and the byte count of the source rows."""
    rows = _lane_rows(ctx.store, org)
    ids = _machine_names(ctx.store, org)
    by_name = {}
    for mid, name in ids.items():
        by_name.setdefault(name, []).append(mid)
    stream = []
    for kind, at, data in reversed(rows):
        try:
            payload = json.loads(data)
        except (ValueError, RecursionError):
            continue
        if isinstance(payload, dict):
            if "\\u" in data or not data.isascii():  # an older build stored a machine's text as it came
                payload = _clean(payload)
            m = payload.get("machine")
            # lane events once carried the machine's name: a name that is one machine's, and no id, is that machine's id
            # now, so the lanes it recorded are owned by the id that later events carry (the owner check compares ids)
            if isinstance(m, str) and m not in ids and len(by_name.get(m, ())) == 1:
                payload = dict(payload, machine=by_name[m][0])
            stream.append(dict(payload, kind=kind, ts=at))
    size = sum(len(x.encode("utf-8")) if isinstance(x, str) else len(x) for row in rows for x in row)
    return stream, size


def _machine_names(store, org):
    """{machine id: name} for the org's machines; a machine answers under its name, the id being what the map keys by."""
    return {r[0]: r[1] for r in store.query("SELECT id, name FROM machines WHERE org_id = ?", (org,))}


def _named(value, names):
    """An answer with each machine id under a `machine` key shown as its name; a machine not in names keeps its id."""
    if isinstance(value, dict):
        return {k: (names.get(v, v) if k == "machine" and isinstance(v, str) else _named(v, names))
                for k, v in value.items()}
    if isinstance(value, list):
        return [_named(v, names) for v in value]
    return value


class _Diffs:
    """The diffs of one change page, as livemap.change_page asks for them: read from the store one commit at a time, of the machine
    whose commit it is. The page of a task or a train says only which commits have one. An event of an older build held its own."""

    def __init__(self, store, org, snap, names, whole):
        self.store, self.org, self.snap, self.names, self.whole = store, org, snap, names, whole

    def get(self, key, default):
        lane, sha = key
        by = next((c["by"] for c in self.snap.state["lanes"][lane].get("commits", ()) if c["sha"] == sha), "")
        name = self.names.get(by)  # a producer may give the machine's name where it is one machine's (_lane_stream)
        own = [by, name] if name and name not in self.names and list(self.names.values()).count(name) == 1 else [by]
        text = events.commit_diff(self.store, self.org, lane, sha, own, self.whole)
        if text is None:
            return self.snap.diffs.get(key, default)
        if not self.whole:
            return text, False
        return livemap.shown_diff(_clean(text) if "\\u" in json.dumps(text) else text)  # cleaned as an event is (_lane_stream)


def _change(ctx, params, body):
    """GET /api/v1/orgs/{org}/changes/{kind}/{id} (T-10618): the page of one change, a task, lane, commit or train, from the
    recorded lane events: its place in the tree, its lanes, its commits with their unified diff, its gates, and the
    evidence, findings and tests noted on its lanes; a task also has its newest `sampo code` runs (T-2740). 404 when the stream does not know it."""
    if params["kind"] not in livemap.CHANGE_KINDS:
        return _error(400, "bad_input", "a change is one of: %s" % ", ".join(livemap.CHANGE_KINDS))
    snap, names = _latest(ctx, params["org"]), _machine_names(ctx.store, params["org"])
    diffs = _Diffs(ctx.store, params["org"], snap, names, whole=params["kind"] in ("lane", "commit"))
    page = livemap.change_page(snap.state, diffs, params["kind"], params["id"])
    if page is None:
        return _error(404, "not_found", "no such change in the recorded lane events")
    if params["kind"] == "task":
        page["runs"] = _task_runs(ctx, params["org"], page["id"])
    return 200, {"change": _named(page, names)}


def _task_runs(ctx, org, task):
    """T-2740: the `sampo code` runs of a task that the org's machines last reported: steps, refusals and its checks."""
    out = []
    for mid, text in ctx.store.query("SELECT id, report FROM machines WHERE org_id = ? AND presence != 'revoked'", (org,)):
        rows = machines._stored_report(text).get("runs")
        out += [dict(r, machine=mid) for r in (rows if isinstance(rows, list) else ()) if isinstance(r, dict) and r.get("task") == task]
    return sorted(out, key=lambda r: str(r.get("at")))


MAP_DIR = os.path.join(WEB_DIR, "map")
MAP_SPEND_H = 24


def _map_state(ctx, org):
    """What the map draws: the recorded lane events, with each machine's newest report (its load, sessions, queue, running
    test classes, trains and gates) and the last day's spend on top. The events alone hold only the lanes. A machine that
    is offline keeps its name and nothing else, so an old report never reads as now."""
    reports, oldest = [], time.time() - machines.ONLINE_WINDOW  # read here: presence itself is moved by the machines route
    for mid, name, seen, text in ctx.store.query(
            "SELECT id, name, last_seen, report FROM machines WHERE org_id = ? AND presence != 'revoked' ORDER BY name", (org,)):
        reports.append(dict(machines._stored_report(text) if (seen or 0) > oldest else {}, machine=mid, name=name))
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=MAP_SPEND_H)).strftime("%Y-%m-%dT%H:%M:%SZ")
    costs = [{"machine": m, "project": p, "usd": usd} for m, p, usd in usage.shared(
        ctx.store, org, "map", lambda: usage.spent_since(ctx.store, org, since))]
    return livemap.now(_latest(ctx, org).state, reports, costs, f"spent in the last {MAP_SPEND_H} hours")


def _map_page(ctx, params, body):
    """GET /api/v1/orgs/{org}/map (T-11208): the live map as a page, at the zoom its query names. Its poller asks map.svg
    beside it for the sheet every few seconds; map.css and map.js sit beside it too (the page's links are relative)."""
    status, ctype, text = livemap.route(_map_state(ctx, params["org"]), params.get("query") or {}, live="map.svg")
    return status, api.Raw(status, text.encode("utf-8"), ctype, NO_STORE)


def _map_sheet(ctx, params, body):
    """GET /api/v1/orgs/{org}/map.svg (T-11208): the sheet of the zoom its query names, which the page swaps in on each poll.
    T-13893: its ETag is the store version, the org and the query, read before the fold: a poll that matches it gets a 304
    with no render. A version that moves during the read only makes the tag older than the sheet, so the next poll re-reads."""
    query = dict(params.get("query") or {})
    # T-11208: a machine that falls silent writes nothing, so the tag also turns once per ONLINE_WINDOW
    tag = '"%s"' % hashlib.sha1(json.dumps([ctx.store.read_version(), int(time.time() // machines.ONLINE_WINDOW), params["org"],
                                            sorted(query.items())],
                                           sort_keys=True, default=str).encode("utf-8")).hexdigest()[:20]
    if ctx.if_none_match == tag:
        return 304, api.Raw(304, b"", "text/plain; charset=utf-8", NO_STORE + [("ETag", tag)])
    status, ctype, text = livemap.route(_map_state(ctx, params["org"]), dict(query, format="svg"))
    return status, api.Raw(status, text.encode("utf-8"), ctype, NO_STORE + [("ETag", tag)])


def _map_asset(name):
    """GET /api/v1/orgs/{org}/map.css and map.js (T-11208): the map page's two files, read from plugin/web/factory/map."""
    def run(ctx, params, body):
        with open(os.path.join(MAP_DIR, name), "rb") as f:
            return 200, api.Raw(200, f.read(), TYPES[os.path.splitext(name)[1]], NOCACHE)
    return run


PANELS_MAX = 64  # the panels one answer draws


def _panels(ctx, params, body):
    """GET /api/v1/orgs/{org}/panels (T-3740): the custom panels `sampo board panel add` saved on this machine (the user's
    own, then each project's), each read at most once a cadence and drawn dark and light. They show this machine's files
    and the user's own commands, so only the member this hub was set up for gets them, with an owner's scopes, on this
    machine; any other reader is told `hidden`. A panel that can't be read or drawn comes with its error, never an empty box."""
    who = (ctx.actor.org_id, ctx.actor.member_id)
    if not _local_request(ctx) or params["org"] != ctx.actor.org_id or who != authn.machine_owner(ctx.store) \
            or "tokens:admin" not in ctx.actor.scopes:  # the token's own scopes: can() would log a denial
        return 200, {"panels": [], "notes": [], "hidden": True}
    from concurrent.futures import ThreadPoolExecutor
    from sampo import core, custompanels
    found, notes, users = [], [], set()
    for root, label in [(p.root, os.path.basename(p.root)) for p, _meta in core.all_projects()] or [(custompanels.config_dir(), "")]:
        got = custompanels.load_defs(root)
        notes += [x for x in [r["why"] for r in got["refused"]] + got["problems"] if x not in notes]
        for d in got["panels"]:
            if d["scope"] == "user":
                if d["name"] in users:  # every project's list holds the user's own
                    continue
                users.add(d["name"])
            found.append((root, "" if d["scope"] == "user" else label, d))
    found.sort(key=lambda x: (x[1], x[2]["name"]))
    if len(found) > PANELS_MAX:
        notes.append("%d panels are defined; the first %d are drawn" % (len(found), PANELS_MAX))
        found = found[:PANELS_MAX]

    def one(item):
        root, label, d = item
        res = custompanels.draw(root, d)
        return {"name": d["name"], "title": d.get("title") or d["name"], "project": label, "every": d["cadence"],
                "errors": res["errors"], "svg": res["svg"]}
    if not found:
        return 200, {"panels": [], "notes": notes[:20], "hidden": False}
    with ThreadPoolExecutor(8) as pool:  # a source may take its whole timeout: the others don't wait behind it
        return 200, {"panels": list(pool.map(one, found)), "notes": notes[:20], "hidden": False}


def _cookie_header(ctx, secret, max_age):
    """Secure when the browser came over a proxy's TLS (ctx.secure). On this machine the hub is plain HTTP, where some browsers
    drop a Secure cookie, so there it goes without."""
    return ("Set-Cookie", "%s=%s; Path=/; HttpOnly; SameSite=Strict; Max-Age=%d%s" % (
        api.SESSION_COOKIE, secret, max_age, "; Secure" if ctx.secure else ""))


def _json(status, payload, headers=()):
    return api.Raw(status, json.dumps(payload, sort_keys=True, allow_nan=False).encode("utf-8"), "application/json; charset=utf-8",
                   list(headers))


def _error(status, code, message):
    return status, {"error": {"code": code, "message": message}}


def _session_get(ctx, params, body):
    return 200, {"active": ctx.actor is not None}


def _session_post(ctx, params, body):
    if ctx.actor is None or ctx.via_cookie:
        return _error(401, "token_invalid", "an API token is required to start a session")
    if authn.kind(ctx.store, ctx.actor.token_id) != "api":
        return _error(403, "not_an_api_token", "a session cannot start another session: sign in with an API token")
    try:
        secret = authn.start_session(ctx.store, ctx.actor)
    except authz.Denied as e:
        return _error(401, "token_invalid", "the token is not usable: %s" % e.reason)
    return 200, _json(200, {"active": True}, [_cookie_header(ctx, secret, authn.SESSION_SECONDS)] + NO_STORE)


_session_post.signs_in = True  # api.py counts these by member (SIGN_INS_PER_MINUTE); signing out is never counted


def _open(ctx, params, body):
    """GET /open/{code} (T-14776): a one-time code from `sampo factory open` signs this browser in, then redirects to /.
    Only a loopback peer may use it (the TCP peer, not a proxy's address), and the code works once, for 60 s, while its
    owner token is live; the token's own checks run again in authn.redeem_open_code."""
    if not _local_request(ctx):
        return _error(403, "not_loopback", "the open link works from this machine only")
    secret, reason = authn.redeem_open_code(ctx.store, params["code"])
    if secret is None:
        return _error(401, "token_invalid", "the open link is %s: run sampo factory open again" % reason)
    return 302, api.Raw(302, b"", "text/plain; charset=utf-8", [("Location", "/"), _cookie_header(ctx, secret, authn.SESSION_SECONDS)] + NO_STORE)


def _local_request(ctx):
    """Whether the request was made on this machine: a loopback peer, and no header of a proxy that passed it on. The one
    test of every route that answers this machine only (the open link, the custom panels)."""
    return _loopback_peer(ctx.peer) and not ctx.forwarded


def _loopback_peer(peer):
    try:
        addr = ipaddress.ip_address(str(peer).split("%", 1)[0])
    except ValueError:
        return False
    if addr.version == 6 and addr.ipv4_mapped is not None:
        addr = addr.ipv4_mapped
    return addr.is_loopback


def _session_delete(ctx, params, body):
    if ctx.actor is None and ctx.bearer and not ctx.via_cookie:
        return _error(401, "token_invalid", "the token is missing, wrong or expired")
    if ctx.actor is not None:
        ctx.changed = authn.end_session(ctx.store, ctx.actor.token_id)  # a no-op for an API token: only a session ends here
    return 200, _json(200, {"active": False}, [_cookie_header(ctx, "", 0)] + NO_STORE)


def _me(ctx, params, body):
    a = ctx.actor
    row = ctx.store.query("SELECT m.name, m.role, o.name FROM members m JOIN orgs o ON o.id = m.org_id "
                          "WHERE m.id = ? AND m.org_id = ?", (a.member_id, a.org_id))
    name, role, org_name = row[0] if row else (a.member_id, "member", a.org_id)
    return 200, {"member": {"id": a.member_id, "name": name},
                 "orgs": [{"id": a.org_id, "slug": authn.slug(org_name), "name": org_name, "role": role}],
                 "scopes": sorted(a.scopes)}


def _org(ctx, params, body):
    org = params["org"]
    row = ctx.store.query("SELECT id, name FROM orgs WHERE id = ?", (org,))
    if not row:
        return _error(404, "not_found", "no such org")
    members = ctx.store.query("SELECT id, name, role FROM members WHERE org_id = ? ORDER BY name", (org,))
    teams = ctx.store.query("SELECT id, name FROM teams WHERE org_id = ? ORDER BY name", (org,))
    projects = ctx.store.query("SELECT id, name FROM projects WHERE org_id = ? ORDER BY name", (org,))
    repos = ctx.store.query("SELECT r.id, r.project_id, r.name, r.url FROM repos r JOIN projects p ON p.id = r.project_id "
                            "WHERE p.org_id = ? ORDER BY r.name", (org,))
    by_project = {}
    for rid, pid, name, url in repos:
        by_project.setdefault(pid, []).append({"id": rid, "name": name, "url": url})
    # T-10617: per project, the roles given on it and the caller's own (an org owner or admin owns every project)
    given = {}
    for pid, mid, name, role in ctx.store.query(
            "SELECT pr.project_id, pr.member_id, m.name, pr.role FROM project_roles pr JOIN members m ON m.id = pr.member_id "
            "JOIN projects p ON p.id = pr.project_id WHERE p.org_id = ? ORDER BY m.name", (org,)):
        given.setdefault(pid, []).append({"member": mid, "name": name, "role": role})
    org_role = {mid: role for mid, _, role in members}.get(ctx.actor.member_id)

    def your_role(pid):
        if org_role is None:
            return None
        if org_role in ("owner", "admin"):
            return "owner"
        mine = [r["role"] for r in given.get(pid, []) if r["member"] == ctx.actor.member_id]
        return mine[0] if mine else orgs.ORG_DEFAULT_PROJECT_ROLE[org_role]
    in_team = {}
    for tid, mid, name, role in ctx.store.query(
            "SELECT tm.team_id, m.id, m.name, m.role FROM team_members tm JOIN members m ON m.id = tm.member_id "
            "WHERE m.org_id = ? ORDER BY m.name", (org,)):
        in_team.setdefault(tid, []).append({"id": mid, "name": name, "role": role})
    return 200, {"org": {"id": row[0][0], "name": row[0][1], "slug": authn.slug(row[0][1])},
                 "members": [{"id": mid, "name": name, "role": role} for mid, name, role in members],
                 "teams": [{"id": tid, "name": name, "members": in_team.get(tid, [])} for tid, name in teams],
                 "projects": [{"id": pid, "name": name, "repos": by_project.get(pid, []), "roles": given.get(pid, []),
                               "role": your_role(pid)} for pid, name in projects]}


MACHINES_PAGE = 100  # machines in one answer: a full report is about 1 MB


def _machines(ctx, params, body):
    """GET /api/v1/orgs/{org}/machines: the org's machines by name, each with the fields of its last report beside its own.
    `next` is null, or the id to ask for the rest with (?after=)."""
    hub = machines.Machines(ctx.store, clock=time.time)
    rows = hub.page_rows(params["org"], (params.get("query") or {}).get("after"), MACHINES_PAGE + 1)
    out = []
    for mid, name, state, last_seen, report in rows[:MACHINES_PAGE]:
        rep = machines._stored_report(report)  # a stored NaN reads as no report (the same rule as the hub's list)
        online = state == "online"
        row = {"id": mid, "name": name, "online": online, "state": state, "last_report_at": _iso(last_seen),
               "os": rep.get("os"), "version": rep.get("version"),
               "sessions": rep.get("sessions") if isinstance(rep.get("sessions"), list) else [],
               "lanes": rep.get("lanes") if isinstance(rep.get("lanes"), list) else [],
               "trains": rep.get("trains") if isinstance(rep.get("trains"), list) else [],
               "tasks": rep.get("tasks") if isinstance(rep.get("tasks"), dict) else {},
               "orders": rep.get("orders") or [], "held": rep.get("held") or [],  # the orders it takes from here, and what they hold (orders.py)
               "targets": rep.get("targets") or [],  # where it deploys for this hub (deploy_jobs.py)
               "dropped": rep.get("dropped")}  # what of its report this hub did not take (report.rebuild), or null
        # T-13761: the overview feeds (machines.FEEDS), each null when this machine's report did not carry it
        row.update({k: rep.get(k) if isinstance(rep.get(k), kind) else None for k, kind in machines.FEEDS.items()})
        out.append(row)
    return 200, {"machines": out, "next": out[-1]["id"] if len(rows) > MACHINES_PAGE else None}


def _denial(e):
    """An authz refusal as the HTTP answer: its reason is the code; the status is 400 for a bad request, 403 otherwise."""
    return _error(_DENIAL_STATUS.get(e.reason, 403), e.reason, "refused: %s" % e.reason)


def _issue_token(ctx, params, body):
    """POST /api/v1/orgs/{org}/tokens (tokens:admin): a token for a member of the org, with the scopes given or the
    member's role's. The token text is in this answer once; only its hash is stored."""
    org = params["org"]
    if not isinstance(body, dict) or not isinstance(body.get("member"), str):
        return _error(400, "bad_input", "body needs member: the member's id")
    member = body["member"]
    ttl = body.get("ttl", DEFAULT_TTL)
    if not isinstance(ttl, int) or isinstance(ttl, bool):
        return _error(400, "bad_input", "ttl must be a whole number of seconds")
    store = ctx.store
    members = authn.Members(store)
    scopes = body.get("scopes")
    if scopes is None:
        held = members.held_scopes(member, org)
        if held is None:
            return _error(400, "not_a_member", "refused: not_a_member")
        scopes = sorted(held)
    try:
        token = authz.issue(store, ctx.actor, member, scopes, ttl, org_id=org, members=members)
    except authz.Denied as e:
        return _denial(e)
    return 201, {"token": token, "member": member, "scopes": sorted(scopes), "ttl": ttl}


def _revoke_machine(ctx, params, body):
    """POST /api/v1/orgs/{org}/machines/{id}/revoke (tokens:admin): the machine's token stops authenticating at once (T-11170)."""
    try:
        machines.Machines(ctx.store, clock=time.time).revoke(params["org"], params["id"])
    except ValueError as e:
        return 404, {"error": {"code": "not_found", "message": str(e)}}
    return 200, {"revoked": params["id"]}


def _rotate_machine(ctx, params, body):
    """POST /api/v1/orgs/{org}/machines/{id}/rotate (tokens:admin): a new token for the same machine, shown once; the old
    one stops authenticating in the same transaction (T-11170)."""
    try:
        token = machines.Machines(ctx.store, clock=time.time).rotate(params["org"], params["id"])
    except ValueError as e:
        return 404, {"error": {"code": "not_found", "message": str(e)}}
    return 200, {"machine_id": params["id"], "token": token}


def _revoke_token(ctx, params, body):
    """DELETE /api/v1/orgs/{org}/tokens/{token} (tokens:admin): revoke a token and the tokens it issued."""
    try:
        done = authz.revoke(ctx.store, ctx.actor, params["token"])
    except authz.Denied as e:
        return _denial(e)
    return 200, {"revoked": done}


def _environments(ctx, params, body):
    rows = ctx.store.query("SELECT project, name, target_kind, target_ref FROM environments WHERE org = ? "
                           "ORDER BY project, name", (params["org"],))
    from sampo.factory import deploy_jobs
    at = deploy_jobs.places(ctx.store, params["org"])
    return 200, {"environments": [{"project": p, "name": n, "target_kind": k, "target_ref": t, "machine": at.get((p, n), (None, None))[0],
                                   "machine_name": at.get((p, n), (None, None))[1]} for p, n, k, t in rows]}


def _deployments_of(handlers, ctx, org, project):
    """One project's deployments as deploy.py lists them, tagged with the project."""
    _, body = handlers[("GET", _DEP)](ctx, {"org": org, "project": project}, {})
    return [dict(d, project=project) for d in body.get("deployments", [])]


def _deployments(handlers):
    def run(ctx, params, body):
        org = params["org"]
        projects = [r[0] for r in ctx.store.query("SELECT DISTINCT project FROM deployments WHERE org = ? "
                                                  "ORDER BY project", (org,))]
        out = []
        for project in projects:
            out.extend(_deployments_of(handlers, ctx, org, project))
        return 200, {"deployments": out}
    return run


def _deploy_project(ctx, org, project, by_name=False):
    """(the name of the project a deploy or rollback acts on, None), or (None, the refusal), from orgs.project_access, so the
    role is checked on the project the handler then writes to. 404 when environments name this text and no projects row
    does: the role gate has no project to check, so the deploy would pass on the scope alone. A project that is not
    registered and has no environments still passes."""
    row, refused = orgs.project_access(ctx.store, ctx.actor, org, project, "deploy", by_name=by_name)  # T-10617
    if row is None and refused is None:
        if ctx.store.query("SELECT 1 FROM environments WHERE org = ? AND project = ?", (org, project)):
            refused = _error(404, "not_found", "no project named %s in this org" % project)
        return (None if refused else project), refused
    return (row[1] if row else None), refused


def _deploy(handlers):
    def run(ctx, params, body):
        body = body if isinstance(body, dict) else {}
        project = body.get("project")
        if not isinstance(project, str) or not project:
            return _error(400, "bad_input", "body needs project: a project's name")
        project, refused = _deploy_project(ctx, params["org"], project)
        if refused is not None:
            return refused
        return handlers[("POST", _DEP)](ctx, {"org": params["org"], "project": project}, body)
    return run


def _add_environment(handlers):
    """POST /api/v1/orgs/{org}/environments {project, name, target_kind, target_ref} (T-13537, audit B16): deploy.py's own
    route under the org, for a registered project and a role that may change its settings."""
    def run(ctx, params, body):
        body = body if isinstance(body, dict) else {}
        org, project = params["org"], body.get("project")
        if not isinstance(project, str) or not project:
            return _error(400, "bad_input", "body needs project: a project's name")
        row, refused = orgs.project_access(ctx.store, ctx.actor, org, project, "settings")
        if refused is not None:
            return refused
        if row is None:
            return _error(404, "not_found", "no project named %s in this org" % project)
        return handlers[("POST", deploy._ENV)](ctx, {"org": org, "project": row[1]}, body)
    return run


def _rollback(handlers):
    def run(ctx, params, body):
        row = ctx.store.query("SELECT project, env FROM deployments WHERE org = ? AND id = ?",
                              (params["org"], params["id"]))
        if not row:
            return _error(404, "not_found", "no such deployment")
        project, env = row[0]
        project, refused = _deploy_project(ctx, params["org"], project, by_name=True)
        if refused is not None:
            return refused
        # the page asked its reader about the deployment it showed: one that went live since is not what was meant
        return handlers[("POST", _DEP + "/rollback")](ctx, {"org": params["org"], "project": project},
                                                      {"env": env, "deployment": params["id"]})
    return run


def routes():
    # deploy.py's handlers (runner-less here: its writes answer 503 until a runner is wired, its reads work)
    handlers = {(m, p): h for m, p, _scope, h in deploy.routes()}
    return machines.api_routes() + [
        ("GET", "/", None, _page),
        ("GET", "/static/{name}", None, _static),
        ("GET", "/design/{name}", None, _design),
        ("GET", "/api/v1/session", None, _session_get),
        ("POST", "/api/v1/session", None, _session_post),
        ("DELETE", "/api/v1/session", None, _session_delete),
        ("GET", "/open/{code}", None, _open),
        ("GET", "/api/v1/me", "orgs:read", _me),
        ("GET", "/api/v1/orgs/{org}", "orgs:read", _org),
        ("GET", "/api/v1/orgs/{org}/machines", "orgs:read", _machines),
        ("GET", "/api/v1/orgs/{org}/tree", "orgs:read", _tree),
        ("GET", "/api/v1/orgs/{org}/tree/{n}", "orgs:read", _tree),
        ("GET", "/api/v1/orgs/{org}/changes/{kind}/{id}", "orgs:read", _change),
        ("GET", "/api/v1/orgs/{org}/map", "orgs:read", _map_page),
        ("GET", "/api/v1/orgs/{org}/map.svg", "orgs:read", _map_sheet),
        ("GET", "/api/v1/orgs/{org}/map.css", "orgs:read", _map_asset("map.css")),
        ("GET", "/api/v1/orgs/{org}/map.js", "orgs:read", _map_asset("map.js")),
        ("GET", "/api/v1/orgs/{org}/panels", "orgs:read", _panels),
        ("POST", "/api/v1/orgs/{org}/tokens", "tokens:admin", _issue_token),
        ("DELETE", "/api/v1/orgs/{org}/tokens/{token}", "tokens:admin", _revoke_token),
        ("POST", "/api/v1/orgs/{org}/machines/{id}/revoke", "tokens:admin", _revoke_machine),
        ("POST", "/api/v1/orgs/{org}/machines/{id}/rotate", "tokens:admin", _rotate_machine),
        ("GET", "/api/v1/orgs/{org}/environments", "orgs:read", _environments),
        ("POST", "/api/v1/orgs/{org}/environments", "projects:write", _add_environment(handlers)),
        ("GET", "/api/v1/orgs/{org}/deployments", "orgs:read", _deployments(handlers)),
        ("POST", "/api/v1/orgs/{org}/deployments", "deploy:run", _deploy(handlers)),
        ("POST", "/api/v1/orgs/{org}/deployments/{id}/rollback", "deploy:run", _rollback(handlers)),
    ]
