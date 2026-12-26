"""Sampo Factory machines (T-10510): enrollment, machine tokens that can only report, reports and presence.

An org issues an enrollment token; a machine trades it once for a machine token whose only scope is machines:report.
A report carries the machine's sessions, lanes and task counts. A machine with no report for ONLINE_WINDOW seconds
reads offline; the change to offline, and back online, is recorded once as a machine event. Presence is computed on
read (and on each report), so a silent box needs no timer. Secrets are kept as sha256 hashes: they are random
high-entropy tokens, so a fast hash is enough and the raw token is never stored.

The clock is injected (Machines(store, clock=...)) so tests run the 90 s rule in fake seconds."""
import collections
import hashlib
import hmac
import json
import math
import re
import secrets
import time
import unicodedata

from . import collab, events, security, usage
from . import report as shape
from . import store as st

# The stages a report names for a lane, as the live map's stages (livemap.STAGES): a lane's moves reach the event log as
# lane.new, lane.stage and lane.land, which the work tree folds (T-10619, audit B9). A stage not here (blocked, deferred)
# is not progress and makes no event.
LANE_STAGE = {"captured": "brief", "planning": "plan", "ready": "plan", "executing": "build", "building": "build",
              "verifying": "review", "verify": "review", "review": "review", "documenting": "review", "auditing": "review",
              "closing": "train", "in train": "train"}


def _stored_report(text):
    """A stored report read back, through the same filter as one that comes in (report.rebuild), so a row an older build stored
    can hold nothing a page is not made for. One with NaN, Infinity or an overflowing number (written before the request
    parser refused them) reads as no report (empty), so one old row cannot break the org's list."""
    def refuse(name):
        raise ValueError("%s is not JSON" % name)

    def finite(s):
        v = float(s)
        if not math.isfinite(v):
            raise ValueError("number out of range")
        return v
    try:
        r = json.loads(text or "{}", parse_constant=refuse, parse_float=finite)
    except (ValueError, RecursionError):
        return {}
    return shape.rebuild(r) if isinstance(r, dict) and r else {}


def _stage(value):
    """The phase a lane's stage name maps to; anything that is not a string (a list, a dict) maps to none, so one odd
    lane cannot raise inside the report's transaction and refuse the whole report."""
    return LANE_STAGE.get(value) if isinstance(value, str) else None


LANE_EVENTS_MAX = 200  # the most lane events one report emits, including catch-up after a burst
SESSION_EVENTS_MAX = 200  # the same bound for worker events: the rest of a burst comes with the next reports


def _lanes_by_task(lanes):
    # a task id past MAX_NAME is not a task id: it would put its lane event past the event size cap and refuse the report
    return {l["task"]: l for l in lanes if isinstance(l, dict) and isinstance(l.get("task"), str) and 0 < len(l["task"]) <= MAX_NAME}


def _train_id(lane):
    t = lane.get("train")
    return t["id"] if isinstance(t, dict) and isinstance(t.get("id"), str) and 0 < len(t["id"]) <= MAX_NAME else None


def _head(sha):
    """T-10619: a lane's tip as the report sends it: 40 lowercase hex digits, else None (a lane with no readable tip)."""
    return sha if isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40}", sha) else None


def lane_events(machine, old, new):
    """The (type, data) events a machine's report makes against its last one: a lane seen the first time is lane.new, one
    that moved to another stage (or onto a train) is lane.stage, one that is gone after being in its train is lane.land.
    A lane that vanishes at any earlier stage was dropped: one lane.drop, so the map closes it and frees its owner."""
    before, after, out = _lanes_by_task(old), _lanes_by_task(new), []
    for task, lane in after.items():
        stage, prev = _stage(lane.get("stage")), before.get(task)
        if stage is None:
            continue
        train = _train_id(lane) if stage == "train" else None
        extra = {"train": train} if train else {}
        if prev is None or _stage(prev.get("stage")) is None:
            out.append(("lane.new", {"lane": task, "task": task, "project": str(lane.get("project") or "")[:64],
                                     "machine": machine, "stage": stage}))
            if train:
                out.append(("lane.stage", {"lane": task, "stage": stage, "machine": machine, **extra}))
        elif _stage(prev.get("stage")) != stage or (train and train != _train_id(prev)):
            out.append(("lane.stage", {"lane": task, "stage": stage, "machine": machine, **extra}))
        head, was = _head(lane.get("head")), _head(prev.get("head")) if prev else None  # T-10619: a moved tip is a commit
        if head and was and head != was and _stage(prev.get("stage")) is not None:
            out.append(("lane.commit", {"lane": task, "sha": head, "machine": machine}))
    for task, prev in before.items():
        if task not in after and _stage(prev.get("stage")) is not None:
            # gone from the report: landed when it was in its train, dropped at any earlier stage (the map closes it)
            if _stage(prev.get("stage")) == "train":
                out.append(("lane.land", {"lane": task, "machine": machine}))
            else:
                out.append(("lane.drop", {"lane": task, "machine": machine}))
    return out


def _session_rows(sessions):
    """{id: {task, model}} for a report's sessions. An entry whose id is not a short non-empty string names no worker and
    is dropped, so it makes no event and takes no room in a page."""
    rows = {}
    for s in sessions if isinstance(sessions, list) else []:
        sid = s.get("id") if isinstance(s, dict) else None
        if isinstance(sid, str) and 0 < len(sid) <= MAX_NAME:
            rows[sid] = {"task": str(s.get("task") or "")[:MAX_NAME], "model": str(s.get("model") or "")[:MAX_NAME]}
    return rows


def session_events(machine, old, new):
    """The worker.start and worker.stop events a machine's report makes against its last one: a session id seen first
    started on its task and model here, one gone from the report stopped. The machine is the server's id, so the map
    keys a worker by machine and id: the same id on another machine is another worker."""
    before, after = _session_rows(old), _session_rows(new)
    # a session that moved to another task or model is started again on it: the map overwrites the worker in place
    out = [("worker.start", {"worker": sid, "lane": row["task"], "machine": machine, "model": row["model"]})
           for sid, row in after.items() if before.get(sid) != row]
    out += [("worker.stop", {"worker": sid, "machine": machine}) for sid in before if sid not in after]
    return out


def _session_snapshot(sessions):
    return json.dumps([{"id": sid, **row} for sid, row in _session_rows(sessions).items()], separators=(",", ":"))


def _session_page(db, machine_id, old, new):
    """The worker events of a report, paged as the lane events are (_lane_page): at most SESSION_EVENTS_MAX per report,
    the rest of a burst on the next reports, the cursor moving in the transaction that emits the page."""
    saved = db.execute("SELECT src, dst, sent FROM machine_session_page WHERE machine_id = ?", (machine_id,)).fetchone()
    page = []
    if saved:
        src, dst, sent = saved
        old = json.loads(dst)
        pending = session_events(machine_id, json.loads(src), old)
        end = sent + SESSION_EVENTS_MAX
        page = pending[sent:end]
        if end < len(pending):
            db.execute("UPDATE machine_session_page SET sent = ? WHERE machine_id = ?", (end, machine_id))
            return page
    changes = session_events(machine_id, old, new)
    room = SESSION_EVENTS_MAX - len(page)
    if len(changes) > room:
        db.execute("INSERT OR REPLACE INTO machine_session_page (machine_id, src, dst, sent) VALUES (?, ?, ?, ?)",
                   (machine_id, _session_snapshot(old), _session_snapshot(new), room))
    elif saved:
        db.execute("DELETE FROM machine_session_page WHERE machine_id = ?", (machine_id,))
    return page + changes[:room]


def _lane_snapshot(lanes):
    """Keep just the fields lane_events reads. An unknown stage still counts as present for lane.land."""
    rows = []
    for task, lane in _lanes_by_task(lanes).items():
        row = {"task": task}
        if _stage(lane.get("stage")):
            row["stage"] = lane["stage"]
            if lane.get("project"):
                row["project"] = str(lane["project"])[:64]
            if train := _train_id(lane):
                row["train"] = {"id": train}
            if head := _head(lane.get("head")):  # T-10619: the tip, so a moved tip is a lane.commit after a page too
                row["head"] = head
        rows.append(row)
    return json.dumps(rows, separators=(",", ":"))


def _lane_page(db, machine_id, old, new):
    """T-14785. Finish one interrupted diff before comparing its destination with the latest report.
    Intermediate reports coalesce while it drains. One pair of bounded lane snapshots per machine
    suffices, even under constant churn. The cursor advances in the transaction that emits the page."""
    saved = db.execute("SELECT src, dst, sent FROM machine_lane_page WHERE machine_id = ?", (machine_id,)).fetchone()
    page = []
    if saved:
        src, dst, sent = saved
        old = json.loads(dst)
        pending = lane_events(machine_id, json.loads(src), old)
        end = sent + LANE_EVENTS_MAX
        page = pending[sent:end]
        if end < len(pending):
            db.execute("UPDATE machine_lane_page SET sent = ? WHERE machine_id = ?", (end, machine_id))
            return page
    changes = lane_events(machine_id, old, new)
    room = LANE_EVENTS_MAX - len(page)
    if len(changes) > room:
        db.execute("INSERT OR REPLACE INTO machine_lane_page (machine_id, src, dst, sent) VALUES (?, ?, ?, ?)",
                   (machine_id, _lane_snapshot(old), _lane_snapshot(new), room))
    elif saved:
        db.execute("DELETE FROM machine_lane_page WHERE machine_id = ?", (machine_id,))
    return page + changes[:room]


def _shape(report):
    """What of a report a viewer would see change: its session ids, its lanes' stages, its task counts and (T-13761) a
    coarse print of its overview feeds: the landings, the focus task's place, the queue's ids, the spend to the dollar and
    the week to the percent (the clocks in it move every report, so they are left out)."""
    def g(name, *keys):
        v = report.get(name)
        return [v.get(k) for k in keys] if isinstance(v, dict) else None

    def whole(name, key):  # a figure to the unit; text or a list where it goes (plain data the feed check keeps) as itself
        v = report.get(name)
        x = v.get(key) if isinstance(v, dict) else None
        return round(x) if isinstance(x, float) and math.isfinite(x) else x
    feeds = [g("landed", "lanes", "trains", "left_out"), g("focus", "id", "stage", "steps_done", "criteria_done"),
             [q.get("id") for q in report.get("queue") if isinstance(q, dict)] if isinstance(report.get("queue"), list) else None,
             whole("spend_day", "usd"), whole("allowance", "used")]
    # T-14063: a train that starts or ends moves the Trains page, even when no lane's stage moved with it
    trains = report.get("trains") if isinstance(report.get("trains"), list) else []
    feeds.append(sorted((str(t.get("id")), str(t.get("state"))) for t in trains if isinstance(t, dict)))
    return json.dumps([sorted(str(s.get("id")) for s in report.get("sessions", []) if isinstance(s, dict)),
                       sorted((t, str(l.get("stage"))) for t, l in _lanes_by_task(report.get("lanes", [])).items()),
                       report.get("tasks", {}), feeds], sort_keys=True, default=str)

SCOPE = "machines:report"
ONLINE_WINDOW = 90  # seconds of silence before a machine reads offline
ENROLL_TTL = 86400  # seconds an enrollment token stays valid
MACHINE_TTL = 30 * 86400  # seconds a machine token stays valid; each enrollment mints a new one
MAX_REPORT_BYTES = 1024 * 1024
MAX_NAME = 64
REFUSAL_AUDIT_PER_HOUR = 100  # the most machine.refused audit rows an hour: a bad token is refused every time, audited up to this
ENROLL_PATH = "/api/v1/enroll"
REPORT_PATH = "/api/v1/machines/{id}/report"
# the api serves both with no token scope: enroll takes an enrollment token and report a machine token, and each is
# checked here, by Machines, before anything is written
CHALLENGE_PATH = "/api/v1/machines/{id}/challenge"
# T-13545: the hub proves it holds an unused enrollment token before the agent sends that token. The machine-id slot of
# that proof carries ENROLL_MAC_ID, which no machine id can equal (ids are minted by new_id, not by this text)
ENROLL_CHALLENGE_PATH = "/api/v1/enroll/challenge"
ENROLL_MAC_ID = "enrollment"
ANONYMOUS = {("POST", ENROLL_PATH), ("POST", REPORT_PATH), ("POST", CHALLENGE_PATH), ("POST", ENROLL_CHALLENGE_PATH)}

SQL = """CREATE TABLE IF NOT EXISTS machines (
    id TEXT PRIMARY KEY, org_id TEXT NOT NULL, name TEXT NOT NULL, token_hash TEXT NOT NULL UNIQUE,
    enrolled_at REAL NOT NULL, expires_at REAL NOT NULL, last_seen REAL,
    presence TEXT NOT NULL DEFAULT 'pending', report TEXT NOT NULL DEFAULT '{}');
CREATE TABLE IF NOT EXISTS enrollments (
    token_hash TEXT PRIMARY KEY, org_id TEXT NOT NULL, expires_at REAL NOT NULL, used_at REAL);
CREATE TABLE IF NOT EXISTS machine_events (
    seq INTEGER PRIMARY KEY AUTOINCREMENT, at REAL NOT NULL, org_id TEXT NOT NULL,
    kind TEXT NOT NULL, machine_id TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS machines_org ON machines (org_id);"""

LANE_PAGE_SQL = """CREATE TABLE IF NOT EXISTS machine_lane_page (
    machine_id TEXT PRIMARY KEY REFERENCES machines(id) ON DELETE CASCADE,
    src TEXT NOT NULL, dst TEXT NOT NULL, sent INTEGER NOT NULL);"""
SESSION_PAGE_SQL = """CREATE TABLE IF NOT EXISTS machine_session_page (
    machine_id TEXT PRIMARY KEY REFERENCES machines(id) ON DELETE CASCADE,
    src TEXT NOT NULL, dst TEXT NOT NULL, sent INTEGER NOT NULL);"""

Actor = collections.namedtuple("Actor", "machine_id org_id scopes")


class Denied(Exception):
    """A token that does not authenticate, or one used outside its scope. The refusal is audited."""


class RateLimited(Denied):
    """A machine that reported more often than REPORTS_PER_MINUTE. Refused as 429, not 401: a verified hub's 401 makes
    the agent forget its machine, and a machine that reports too often is still a known machine (T-14049)."""


# T-14049: a machine's reports are capped per minute, counted after its token authenticates (so a stranger cannot use up
# a real machine's allowance). The agent reports every 15 s, four a minute; the eleventh report in a minute is refused.
# Module-level, since Machines is built per request; it counts within one process, like the other in-memory limits.
REPORTS_PER_MINUTE = 10
EVENTS_MAX = 1000  # T-14049: the most presence changes one events() read returns; a flapping box writes about 1,400 a day
_report_limit = security.RateLimiter(REPORTS_PER_MINUTE, 60)


def _hash(secret):
    return hashlib.sha256(secret.encode("utf-8", "backslashreplace")).hexdigest()  # a lone surrogate hashes too


_NONCE_OK = re.compile(r"[0-9A-Za-z_-]{16,128}")
_REF_OK = re.compile(r"[0-9a-f]{32}")


def proof(token, machine_id, nonce):
    """What the hub that issued `token` answers to a challenge (T-12748): HMAC-SHA256, keyed with the token's own hash
    (the one thing the hub stores and a stranger on the port does not hold), over the machine id and the agent's nonce.
    The agent computes the same from its token and sends the token only to a hub whose answer matches."""
    return _mac(_hash(token), machine_id, nonce)


def renewal_proof(token, machine_id, enrollment_token):
    """What a box that held `token` sends to have its machine renewed (T-13982). The hub answers proof() to anyone who
    asks, so this one is over a nonce its challenge route refuses (_NONCE_OK has no colon): nobody can fetch it there."""
    return _mac(_hash(token), machine_id, "renew:" + enrollment_token)


def enroll_ref(token):
    """The reference an agent sends to ask for an enrollment proof (T-13545): the first 32 hex digits of the token's
    hash. The hub matches it to a stored row; the proof is keyed by the full hash, which is never sent."""
    return _hash(token)[:32]


def _mac(token_hash, machine_id, nonce):
    """The one place the challenge's HMAC is written: the hub (Machines.challenge) and the agent (proof) both call it."""
    return hmac.new(token_hash.encode("ascii"), ("sampo-factory-hub-v1:%s:%s" % (machine_id, nonce)).encode(
        "utf-8", "backslashreplace"), hashlib.sha256).hexdigest()


def _target(machine_id):
    """A machine id as an audit target: capped, and with control bytes shown as escapes, not written raw."""
    return str(machine_id).encode("unicode_escape").decode("ascii")[:MAX_NAME]


# Terminal controls, surrogate code points and direction overrides are no slip of a title: a report that holds one is refused.
# What else hides text (a direction mark, a zero width space) is taken out by report.rebuild, and counted.
_UNSAFE_TEXT = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\ud800-\udfff\u202a-\u202e\u2066-\u2069]")


def _check_report_text(clean):
    pending = [clean]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            pending.extend(item.keys())
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)
        elif isinstance(item, str) and _UNSAFE_TEXT.search(item):
            raise ValueError("report contains unsafe control characters")


def _tasks_ok(tasks):
    return isinstance(tasks, dict) and all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in tasks.values())


FEEDS = shape.KINDS  # {feed: list or dict}: what the machines route reads each as


def feeds_of(payload):
    """The report's overview feeds that are their shape (report.FEEDS), as {name: value}; the rest are left out."""
    return {k: v for k, v in shape.rebuild(payload).items() if k in shape.FEEDS}


def same_report(stored, posted):
    """The rows the live views read. Usage is stored and checked separately."""
    def rows(report):
        # T-14680: compare the JSON the views receive. Python equates true and 1
        # even inside rows, and "or []" also accepts a corrupt empty object.
        return json.dumps([report.get("sessions", []), report.get("lanes", []),
                           report.get("trains", []), report.get("tasks")], sort_keys=True)

    return isinstance(stored, dict) and rows(stored) == rows(shape.rebuild(posted))


class Machines:
    def __init__(self, store, clock=time.time):
        self.store = store
        self.clock = clock
        store.ensure("machines", 1, SQL)
        store.ensure("machine_lane_page", 1, LANE_PAGE_SQL)
        store.ensure("machine_session_page", 1, SESSION_PAGE_SQL)
        usage.install(store)  # report() writes the usage rows, so the table exists wherever a Machines is built
        collab.install(store)  # enroll records the machine's org in collab's machine_orgs (T-14163)

    def issue_enrollment(self, org_id, ttl=ENROLL_TTL):
        """A new enrollment token for org_id, returned once; only its hash is stored."""
        secret = secrets.token_urlsafe(32)
        now = self.clock()
        with self.store.tx() as db:
            db.execute("INSERT INTO enrollments (token_hash, org_id, expires_at) VALUES (?, ?, ?)",
                       (_hash(secret), org_id, now + ttl))
            self.store.audit("org", "machine.enrollment.issue", org_id, {"ttl": ttl})
        return secret

    def enroll(self, token, name, previous=None):
        """Trade an enrollment token once for a machine: {"machine_id", "token"}, the token shown once. T-13982: a box
        that proves it held a machine of this org (`previous`, see agent._previous) gets that machine back under a new
        token, so its row and history stay one. Any other `previous` is ignored: the box is enrolled as a new machine."""
        if not isinstance(name, str) or not name.strip() or len(name) > MAX_NAME:
            raise ValueError("machine name must be 1 to %d characters" % MAX_NAME)
        if any(unicodedata.category(c)[0] == "C" for c in name):  # controls, format (bidi) marks: no escapes in a list
            raise ValueError("machine name must be printable")
        with self.store.tx() as db:
            now = self.clock()  # read inside the write transaction, so a slow lock wait cannot age a valid token
            row = db.execute("SELECT org_id, expires_at, used_at FROM enrollments WHERE token_hash = ?",
                             (_hash(token),)).fetchone()
            used = None
            if row is not None and row[2] is None and now < row[1]:
                used = db.execute("UPDATE enrollments SET used_at = ? WHERE token_hash = ? AND used_at IS NULL",
                                  (now, _hash(token)))
            # unknown, used, expired, or a concurrent enroll won the race: refused outside the tx, so the row survives
            if used is not None and used.rowcount == 1:
                secret = secrets.token_urlsafe(32)
                machine_id = self._held_before(db, row[0], token, previous)
                renewed = machine_id is not None
                if renewed:
                    db.execute("UPDATE machines SET name = ?, token_hash = ?, enrolled_at = ?, expires_at = ?, "
                               "last_seen = NULL, presence = 'pending' WHERE id = ?",
                               (name.strip(), _hash(secret), now, now + MACHINE_TTL, machine_id))
                else:
                    machine_id = st.new_id()
                    db.execute("INSERT INTO machines (id, org_id, name, token_hash, enrolled_at, expires_at, last_seen, "
                               "presence) VALUES (?, ?, ?, ?, ?, ?, NULL, 'pending')",  # pending until its first report
                               (machine_id, row[0], name.strip(), _hash(secret), now, now + MACHINE_TTL))
                    collab.register_machine(self.store, row[0], machine_id)  # the machine's one org, for the inbox (T-14163)
                self.store.audit("machine:" + machine_id, "machine.enroll", machine_id,
                                 {"name": name.strip(), "renewed": True} if renewed else {"name": name.strip()})
                return {"machine_id": machine_id, "token": secret}
        self._audit_refusal("enrollment token not valid", "enroll", token)
        raise Denied("enrollment token not valid")

    def _held_before(self, db, org_id, token, previous):
        """The id of org_id's machine that `previous` proves this box held, or None. Its token may be expired (that is
        why it enrolls again), never revoked: a machine the org cut off does not come back under its own name."""
        mid, given = (previous.get("machine_id"), previous.get("proof")) if isinstance(previous, dict) else (None, None)
        if not isinstance(mid, str) or not isinstance(given, str):
            return None
        row = db.execute("SELECT token_hash FROM machines WHERE id = ? AND org_id = ? AND presence != 'revoked'",
                         (mid, org_id)).fetchone()
        if row is None or not hmac.compare_digest(given.encode("utf-8", "replace"), _mac(row[0], mid, "renew:" + token).encode("ascii")):
            return None
        return mid

    def authenticate(self, token):
        """The Actor a machine token stands for; Denied for anything else (an enrollment token included)."""
        rows = self.store.query("SELECT id, org_id FROM machines WHERE token_hash = ? AND presence != 'revoked' "
                                "AND expires_at > ?", (_hash(token), self.clock()))
        if not rows:
            raise Denied("token not valid")
        return Actor(rows[0][0], rows[0][1], frozenset([SCOPE]))

    def challenge(self, machine_id, nonce):
        """The hub's proof that it holds this machine's token hash (T-12748), for an agent that will not send its token
        to a stranger. Takes no token and writes nothing: a stranger learns only whether the id is known. Denied for an
        unknown id (the agent reads that as "the hub forgot this machine", like a report's 401); ValueError for a nonce
        that is not 16 to 128 letters, digits, '-' or '_'."""
        if not isinstance(nonce, str) or not _NONCE_OK.fullmatch(nonce):
            raise ValueError("nonce must be 16 to 128 letters, digits, '-' or '_'")
        rows = self.store.query("SELECT token_hash FROM machines WHERE id = ?", (str(machine_id),))
        if not rows:
            raise Denied("this hub does not know that machine")
        return _mac(rows[0][0], machine_id, nonce)

    def enroll_challenge(self, ref, nonce):
        """The hub's proof that it holds an enrollment token's hash, before the agent sends the token (T-13545). Takes
        no token and writes nothing. Only an unused, unexpired enrollment answers: a used or expired token gets Denied,
        as does a ref that matches none (a stranger learns nothing it did not send). ValueError for a bad ref or nonce."""
        if not isinstance(nonce, str) or not _NONCE_OK.fullmatch(nonce):
            raise ValueError("nonce must be 16 to 128 letters, digits, '-' or '_'")
        if not isinstance(ref, str) or not _REF_OK.fullmatch(ref):
            raise ValueError("ref must be 32 lowercase hex digits")
        rows = self.store.query("SELECT token_hash FROM enrollments WHERE substr(token_hash, 1, 32) = ? "
                                "AND used_at IS NULL AND expires_at > ?", (ref, self.clock()))
        if not rows:
            raise Denied("no unused enrollment token matches")
        return _mac(rows[0][0], ENROLL_MAC_ID, nonce)

    def revoke(self, org_id, machine_id):
        """Disable a machine: its token stops authenticating at once. Only a machine of org_id can be revoked."""
        with self.store.tx() as db:
            cur = db.execute("UPDATE machines SET presence = 'revoked' WHERE id = ? AND org_id = ? "
                             "AND presence != 'revoked'", (machine_id, org_id))
            if cur.rowcount == 1:
                db.execute("DELETE FROM machine_lane_page WHERE machine_id = ?", (machine_id,))
                db.execute("DELETE FROM machine_session_page WHERE machine_id = ?", (machine_id,))
                self._event(db, org_id, "machine.revoked", machine_id, self.clock())
                self.store.audit("org", "machine.revoke", machine_id, {})
                self.store.after_commit(lambda: usage.drop_shared(self.store, org_id))  # Costs names the revoked ones
            elif not db.execute("SELECT 1 FROM machines WHERE id = ? AND org_id = ?", (machine_id, org_id)).fetchone():
                raise ValueError("no such machine in this organization")  # already revoked: a no-op

    def rotate(self, org_id, machine_id):
        """A new token for a live machine of org_id, returned once. The old token stops authenticating in the same
        transaction (T-11170): a leaked machine token is cut off by one call, with the machine's id kept."""
        secret = secrets.token_urlsafe(32)
        with self.store.tx() as db:
            cur = db.execute("UPDATE machines SET token_hash = ?, expires_at = ? WHERE id = ? AND org_id = ? "
                             "AND presence != 'revoked'", (_hash(secret), self.clock() + MACHINE_TTL, machine_id, org_id))
            if cur.rowcount != 1:
                raise ValueError("no such live machine in this organization")
            self.store.audit("org", "machine.rotate", machine_id, {})
        return secret

    def _matched_row(self, token):
        """The real row a presented token belongs to, whatever its state: ("machine", id) for a machine token (revoked,
        expired, or another machine's included), ("enrollment", org) for an enrollment token (used or expired), or None
        when no row holds it. A non-string token holds nothing."""
        if not isinstance(token, str):
            return None
        h = _hash(token)
        rows = self.store.query("SELECT id FROM machines WHERE token_hash = ?", (h,))
        if rows:
            return ("machine", rows[0][0])
        rows = self.store.query("SELECT org_id FROM enrollments WHERE token_hash = ?", (h,))
        return ("enrollment", rows[0][0]) if rows else None

    def _audit_refusal(self, reason, target, token, machine_id=None):
        """A refused machine write is audited, within a budget (the security pass's MEDIUM, twice: one row per bad token
        let a guess loop grow the chain; then one global hourly cap let junk tokens hide a real token's refusal). The
        budget is one per bucket (store.audit_refusal), and a bucket is (a) matched or unmatched: a token that belongs to a
        real row is matched and has its own budget, so junk cannot spend it; (b) the reason; (c) the scope: the machine the
        token or the request names when that machine is known, else one shared "unknown" bucket. Every refusal is still
        refused."""
        real = self._matched_row(token)
        if real is not None and real[0] == "machine":
            scope = "machine:" + real[1]
        elif real is not None:
            scope = "enrollment:" + real[1]
        elif machine_id is not None and self.store.query("SELECT 1 FROM machines WHERE id = ?", (str(machine_id),)):
            scope = "machine:" + str(machine_id)
        else:
            scope = "unknown"
        bucket = "%s|%s|%s" % ("matched" if real is not None else "unmatched", reason, scope)
        self.store.audit_refusal(bucket, "token", "machine.refused", target, {"reason": reason, "bucket": bucket},
                                 per_hour=REFUSAL_AUDIT_PER_HOUR)

    def report(self, token, machine_id, payload):
        """Store a machine's latest state. Only its own token, and only the machines:report scope, may write it."""
        try:
            actor = self.authenticate(token)
            if actor.machine_id != machine_id:
                raise Denied("token is for another machine")
            if SCOPE not in actor.scopes:
                raise Denied("scope missing")
            if not _report_limit.allow(actor.machine_id, self.clock()):
                raise RateLimited("rate limited")
        except Denied as e:
            self._audit_refusal(str(e), _target(machine_id), token, machine_id)
            raise
        clean = self._clean(payload)
        usage_rows = clean.pop("usage")
        # Recheck after taking the writer lock. A refused report must leave every
        # machine and event stream untouched, including silent peers in this org.
        with self.store.tx() as db:
            now = self.clock()
            live = db.execute("SELECT 1 FROM machines WHERE id = ? AND org_id = ? AND token_hash = ? "
                              "AND presence != 'revoked' AND expires_at > ?",
                              (machine_id, actor.org_id, _hash(token), now)).fetchone()
            if live:
                self._sweep(db, actor.org_id, now)  # a late report must still record the silent stretch's offline change
                row = db.execute("SELECT presence, name, report FROM machines WHERE id = ?", (machine_id,)).fetchone()
                db.execute("UPDATE machines SET last_seen = ?, presence = 'online', report = ? WHERE id = ?",
                           (now, json.dumps(clean, sort_keys=True, allow_nan=False), machine_id))
                # A bad row rolls back the report along with the usage savepoint.
                usage.record_report(self.store, actor.org_id, machine_id, usage_rows)
                if row[0] != "online":
                    self._event(db, actor.org_id, "machine.online", machine_id, now)
                self._emit_changes(db, actor.org_id, machine_id, row[1], row[2], clean, offline=row[0] == "offline")
        if not live:  # raised outside the transaction, so the refusal's audit row survives
            self._audit_refusal("token not valid", _target(machine_id), token, machine_id)
            raise Denied("token not valid")

        if payload.get("verify_store") is True:
            # T-14680: an install wants proof of storage after commit. Check this machine's rows only,
            # without granting a report-only token read access or returning any of the stored data.
            with self.store.tx() as db:
                key = (actor.org_id, machine_id)
                held = db.execute("SELECT report FROM machines WHERE org_id = ? AND id = ? "
                                  "AND presence != 'revoked'", key).fetchone()
                return (held is not None and same_report(json.loads(held[0]), payload)
                        and all(db.execute("SELECT 1 FROM usage_rows WHERE org = ? AND machine = ? AND id = ?",
                                           (*key, r["id"])).fetchone() for r in usage_rows))

    def report_rows(self, org_id):
        """Read state and reports in the transaction that records any change in presence."""
        return self._swept_read(org_id, "SELECT id, name, presence, last_seen, report FROM machines WHERE org_id = ? "
                                "ORDER BY enrolled_at, id", (org_id,))

    def page_rows(self, org_id, after, most):
        """As report_rows, at most `most` machines that are not revoked, by name, after the machine `after` (from the first
        when that is none of the org's)."""
        return self._swept_read(org_id, "SELECT id, name, presence, last_seen, report FROM machines WHERE org_id = ? AND presence != 'revoked' "
                                "AND (name, id) > (SELECT COALESCE(MAX(name), ''), COALESCE(MAX(id), '') FROM machines WHERE id = ? AND org_id = ?) "
                                "ORDER BY name, id LIMIT ?", (org_id, after, org_id, most))

    def _swept_read(self, org_id, sql, args):
        """The rows of one read of org_id, its presence swept first. T-14049: the write transaction is taken only when
        some machine's presence is due to change, so a page that polls does not queue behind (or hold up) the writers."""
        now = self.clock()
        due = self.store.query("SELECT 1 FROM machines WHERE org_id = ? AND presence IN ('online', 'pending') AND "
                               "(? - COALESCE(last_seen, enrolled_at) >= ? OR ? < COALESCE(last_seen, enrolled_at)) "
                               "LIMIT 1", (org_id, now, ONLINE_WINDOW, now))
        if not due:
            return self.store.query(sql, args)
        with self.store.tx() as db:
            self._sweep(db, org_id, self.clock())
            return db.execute(sql, args).fetchall()

    def list(self, org_id):
        """Every machine of org_id with its presence, last report, sessions, lanes and task counts."""
        out = []
        for mid, name, presence, last_seen, report in self.report_rows(org_id):
            r = _stored_report(report)  # a machine that never reported has no sessions, lanes or tasks yet
            out.append({"id": mid, "name": name, "state": presence, "last_seen": last_seen,
                        "sessions": r.get("sessions", []), "lanes": r.get("lanes", []),
                        "tasks": r.get("tasks", {}),
                        "queue": r.get("queue") if isinstance(r.get("queue"), list) else []})  # T-12452: its next tasks
        return out

    def events(self, org_id, since=0, limit=EVENTS_MAX):
        """The newest `limit` presence changes of org_id at or after `since` (epoch seconds), oldest first:
        (kind, machine_id). Reading sweeps first, as list() does."""
        rows = self._swept_read(org_id, "SELECT kind, machine_id FROM machine_events WHERE org_id = ? AND at >= ? "
                                "ORDER BY seq DESC LIMIT ?", (org_id, since, max(1, min(int(limit), EVENTS_MAX))))
        return [(k, m) for k, m in reversed(rows)]

    def _sweep(self, db, org_id, now):
        """Mark every machine of org_id silent for ONLINE_WINDOW seconds or more offline; one event per change."""
        rows = db.execute("SELECT id, enrolled_at, last_seen FROM machines WHERE org_id = ? "
                          "AND presence IN ('online', 'pending')",
                          (org_id,)).fetchall()
        for mid, enrolled_at, last_seen in rows:
            silent = now - (last_seen if last_seen is not None else enrolled_at)
            # ponytail: wall clock. A backward step reads as unknown silence and fails closed (offline); a forward
            # step reads as silence, so it can emit a spurious offline that the next report corrects. Monotonic
            # time (per boot) if that matters.
            if silent < 0 or silent >= ONLINE_WINDOW:
                db.execute("UPDATE machines SET presence = 'offline' WHERE id = ?", (mid,))
                # stamped when the silence began (not when this sweep ran), and never in the future
                began = (last_seen if last_seen is not None else enrolled_at) + ONLINE_WINDOW
                self._event(db, org_id, "machine.offline", mid, min(now, began))

    def _event(self, db, org_id, kind, machine_id, now):
        db.execute("INSERT INTO machine_events (at, org_id, kind, machine_id) VALUES (?, ?, ?, ?)",
                   (now, org_id, kind, machine_id))
        self.store.grew("machine_events", org_id, 1)
        # The UI listens to the org stream. Only publish transitions, never the report itself.
        events.emit(self.store, org_id, kind, {"org": org_id, "id": machine_id})

    def _emit_changes(self, db, org_id, machine_id, name, old_text, new, offline=False):
        """What a viewer would see change in this report, as events in the org's log (one machine.report when its
        sessions, lane stages or task counts moved, never for a heartbeat that only moved clocks; the lane moves the work
        tree folds). A heartbeat can also finish a prior page of lane events. Inside the report's transaction. A machine
        that was offline starts its sessions afresh: the map marked its workers stopped when it went offline."""
        old = _stored_report(old_text)
        if _shape(old) != _shape(new):
            events.emit(self.store, org_id, "machine.report", {"machine": machine_id, "name": name})
        sessions_before = None if offline else old.get("sessions")
        for kind, data in _session_page(db, machine_id, sessions_before, new.get("sessions")):
            events.emit(self.store, org_id, kind, data)
        for kind, data in _lane_page(db, machine_id, old.get("lanes", []), new.get("lanes", [])):
            events.emit(self.store, org_id, kind, data)

    def _clean(self, payload):
        """The report as it is stored, with its usage rows (report() takes those out; usage.record_report checks them). Refused
        (ValueError): one that is not an object, is nested past DEPTH_MAX or too large, holds a terminal control, or whose
        sessions, lanes, trains, usage or tasks are not lists of objects and a dict of ints. Everything else that is not a
        known field in its range is left out and counted (report.rebuild)."""
        if not isinstance(payload, dict):
            raise ValueError("report must be an object")
        if shape.too_deep(payload):
            raise ValueError("report nested deeper than %d levels" % shape.DEPTH_MAX)
        given = {**{k: payload.get(k, []) for k in ("sessions", "lanes", "trains", "usage")}, "tasks": payload.get("tasks", {})}
        if not all(isinstance(v, list) for k, v in given.items() if k != "tasks") or not _tasks_ok(given["tasks"]):
            raise ValueError("report fields: sessions, lanes, trains and usage are lists, tasks a dict of ints")
        if len(given["usage"]) > usage.REPORT_ROWS_MAX:
            raise ValueError("a report carries at most %d usage rows" % usage.REPORT_ROWS_MAX)
        for key in ("sessions", "lanes", "trains"):
            if any(not isinstance(row, dict) for row in given[key]):
                raise ValueError("report %s entries must be objects" % key)
        json.dumps(given, allow_nan=False)  # NaN and Infinity are no numbers of a report: ValueError
        _check_report_text(given)
        clean = dict(shape.rebuild({k: v for k, v in payload.items() if k != "dropped"}), usage=given["usage"])
        if len(json.dumps({k: v for k, v in clean.items() if k != "dropped"}, allow_nan=False)) > MAX_REPORT_BYTES:
            raise ValueError("report over %d bytes" % MAX_REPORT_BYTES)
        return clean


def _secret(bearer):
    """The bare machine token from an Authorization header value ("Bearer <token>"); "" when it has no such form."""
    if not isinstance(bearer, str) or not bearer.startswith("Bearer "):
        return ""
    return bearer[len("Bearer "):]


def _answer(fn):
    """Wrap a handler of the api's shape, (ctx, params, body) -> payload, as (ctx, params, body) -> (status, payload):
    Denied is 401, a report past its rate limit 429, and a bad field (ValueError, UsageError included) is 400."""
    def run(ctx, params, body):
        try:
            return 200, fn(ctx, params, body)
        except RateLimited:
            return 429, {"error": {"code": "rate_limited", "message": "this machine sent more than %d reports in a minute: "
                                                                    "wait before reporting again" % REPORTS_PER_MINUTE}}
        except Denied as e:
            return 401, {"error": {"code": "unauthorized", "message": str(e)}}
        except ValueError as e:
            return 400, {"error": {"code": "invalid", "message": str(e)}}
    return run


# The api counts anonymous writes per client address, and all the machines of one office share theirs. This names the machine a
# report is from, so it is counted alone; None leaves it on the address. One indexed read, no write, before the limit is asked.
def _report_budget(store, params, bearer):
    """A report under a live token of the machine its path names: a stranger who knows the id cannot spend that budget."""
    mid = params.get("id", "")
    return "machine:" + mid if store.query("SELECT 1 FROM machines WHERE token_hash = ? AND id = ? AND presence != 'revoked' "
                                           "AND expires_at > ?", (_hash(_secret(bearer)), mid, time.time())) else None


def api_routes():
    """The machine routes in the api's table shape: (method, path, scope, handler). Both are ANONYMOUS: enroll takes an
    enrollment token and report a machine token, and Machines checks each before anything is written."""
    def enroll(ctx, params, body):
        if not isinstance(body, dict):
            raise ValueError("body must be a JSON object")
        return Machines(ctx.store).enroll(str(body.get("enrollment_token", "")), body.get("name", ""),
                                           body.get("previous"))

    def report(ctx, params, body):
        mid = params.get("id", "")
        verified = Machines(ctx.store).report(_secret(ctx.bearer), mid, body)
        reply = {"ok": True, "machine_id": mid}
        if verified is not None:
            reply["verified"] = verified
        return reply

    def challenge(ctx, params, body):
        nonce = body.get("nonce") if isinstance(body, dict) else None
        return {"proof": Machines(ctx.store).challenge(params.get("id", ""), nonce)}

    def enroll_challenge(ctx, params, body):
        if not isinstance(body, dict):
            raise ValueError("body must be a JSON object")
        return {"proof": Machines(ctx.store).enroll_challenge(body.get("ref"), body.get("nonce"))}

    report_handler, challenge_handler = _answer(report), _answer(challenge)
    # A missing or null body cannot replace a machine's last snapshot with empty defaults.
    report_handler.preserve_null = True
    report_handler.limit_key = _report_budget
    # a challenge carries no token, so it can't say whose it is: counted by address, or a stranger who knows a machine's id
    # would spend what that machine needs to report at all. Apart from sign-in and enrollment, which it must not spend
    challenge_handler.limit_name = "challenge_limit"
    return [("POST", ENROLL_PATH, None, _answer(enroll)), ("POST", REPORT_PATH, None, report_handler),
            ("POST", CHALLENGE_PATH, None, challenge_handler),
            ("POST", ENROLL_CHALLENGE_PATH, None, _answer(enroll_challenge))]
