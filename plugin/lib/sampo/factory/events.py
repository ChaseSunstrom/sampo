"""The Factory's event log (T-10507): one `events` table in the store, emit() to append, and Stream, the cursor the
server-sent event route reads from. Types are dotted names (machine.online, deploy.finished, task.updated).

A stream polls the table: each pull returns the rows after its cursor for the orgs its actor may see, so a row that
commits while a client is connected is delivered on the next poll, and a reconnect with Last-Event-ID replays from
that seq. A Last-Event-ID past the newest event the actor may see (another store issued it, or the actor left that org)
replays from 0, so a client drops seqs it already has. A cursor at or below it resumes there even on a restored or
copied store, and skips what this store lacks, so a client must reset its cursor when its store is replaced. Events are at most MAX_EVENT_BYTES of JSON. Stdlib only."""
import heapq
import itertools
import json
import re
import sys
import threading

from . import store as st

POLL_SECONDS = 0.25  # a stream polls this often while it has been busy (an emit in this process wakes it sooner: wait)
IDLE_POLL_SECONDS = 1.0  # and this often once it has been quiet a while (api.IDLE_AFTER_SECONDS)
BATCH = 16  # rows per pull: 16 x MAX_EVENT_BYTES (64 KiB) = 1 MiB, the most one pull may take in memory
MAX_EVENT_BYTES = 64 * 1024

# machine: the machine an event is about, so that one's flood is cut and read apart from the others' (store.fair_level)
SQL = """CREATE TABLE IF NOT EXISTS events (
    seq INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, org_id TEXT, type TEXT NOT NULL, data TEXT NOT NULL, machine TEXT);
CREATE INDEX IF NOT EXISTS events_org ON events (org_id, seq);"""

# a commit's diff, apart from its event: the work tree and each redraw of the map read every lane event, and none of them shows a
# diff. It goes when its event goes. sha in lower case, machine "" where the event names none
DIFFS_SQL = """CREATE TABLE IF NOT EXISTS commit_diffs (
    event INTEGER PRIMARY KEY REFERENCES events (seq) ON DELETE CASCADE, org_id TEXT, lane TEXT NOT NULL, sha TEXT NOT NULL,
    machine TEXT NOT NULL, diff TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS commit_diffs_of ON commit_diffs (org_id, lane, sha, machine, event);"""

_TYPE = re.compile(r"[a-z][a-z_]*(\.[a-z][a-z_]*)+")  # fullmatch: no trailing newline can pass


def ensure(store):
    """Create the table once (Store.ensure: a no-op after the first call)."""
    store.ensure("events", 1, SQL)
    # one machine's share of a busy org (web._lane_rows); of its own, since an existing store has the module above already
    store.ensure("events_machine", 1, "CREATE INDEX IF NOT EXISTS events_machine ON events (org_id, machine, seq)")
    store.ensure("commit_diffs", 1, DIFFS_SQL)


def _ready(store):
    """A read-only check, so an emit does not open a write transaction just to learn the tables are there, as this build has them."""
    if not store.query("SELECT 1 FROM pragma_table_info('events') WHERE name = 'machine' "
                       "AND EXISTS (SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'commit_diffs')"):
        ensure(store)


_news = threading.Condition()
_emitted = [0]  # events this process has emitted: what a waiting stream compares


def mark():
    """The place to wait() from: take it before a pull, so an event that comes between the pull and the wait is not missed."""
    return _emitted[0]


def wait(since, timeout):
    """Sleep until an event was emitted in this process after `since` (mark()), at most `timeout` seconds (T-11187). The
    timeout is still the poll: an event another process wrote to the store wakes nobody here."""
    with _news:
        _news.wait_for(lambda: _emitted[0] != since, timeout)


def _machine_of(event_type, data):
    """The machine id an event carries: under `machine`, or as the `id` of a machine.* event (its presence)."""
    got = data.get("machine", data.get("id") if event_type.startswith("machine.") else None) if isinstance(data, dict) else None
    return got if isinstance(got, str) else None


def _stored(text):
    """A text as SQLite takes it: half of a surrogate pair, which JSON can carry and UTF-8 cannot, is a "?"."""
    return text.encode("utf-8", "replace").decode("utf-8")


def commit_diff(store, org_id, lane, sha, machines, whole=True):
    """The newest diff recorded for a commit of a lane by one of `machines`, or None. Not `whole`: its first character, for a list
    that says only whether there is one."""
    rows = store.query("SELECT %s FROM commit_diffs WHERE org_id = ? AND lane = ? AND sha = ? AND machine IN (%s) ORDER BY event DESC LIMIT 1"
                       % ("diff" if whole else "substr(diff, 1, 1)", ", ".join("?" * len(machines))),
                       (org_id, *map(_stored, (lane, sha.lower(), *machines))))
    return rows[0][0] if rows else None


def emit(store, org_id, event_type, data=None):
    """Append one event and return its seq. `data` is any JSON-serializable value. org_id None marks a machine-wide
    event: it is stored, but no actor's stream shows it (a stream shows only its actor's orgs). The `diff` of a lane.commit is
    stored apart (commit_diff), so nothing that reads events reads it. Raises ValueError for
    a type that is not a dotted name, or data over MAX_EVENT_BYTES, its diff included."""
    if not isinstance(event_type, str) or not _TYPE.fullmatch(event_type):
        raise ValueError("event type must be a dotted name like task.updated: %r" % (event_type,))

    def packed(value):
        return json.dumps({} if value is None else value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    text, diff = packed(data), None
    if len(text) > MAX_EVENT_BYTES:  # ensure_ascii: characters are bytes
        raise ValueError("event data is over %d bytes" % MAX_EVENT_BYTES)
    if event_type == "lane.commit" and isinstance(data, dict) and "diff" in data:
        diff, data = data["diff"], {k: v for k, v in data.items() if k != "diff"}
        text = packed(data)
    _ready(store)
    with store.tx() as db:
        machine = _machine_of(event_type, data)
        cur = db.execute("INSERT INTO events (at, org_id, type, data, machine) VALUES (?, ?, ?, ?, ?)",
                         (st.now(), org_id, event_type, text, machine))
        seq = cur.lastrowid
        if diff and all(isinstance(x, str) for x in (diff, data.get("lane"), data.get("sha"))):
            db.execute("INSERT INTO commit_diffs (event, org_id, lane, sha, machine, diff) VALUES (?, ?, ?, ?, ?, ?)",
                       (seq, org_id, *map(_stored, (data["lane"], data["sha"].lower(), machine or "", diff))))
        store.grew("events", org_id, 1)
    with _news:  # inside a caller's own transaction the woken stream waits for the store's lock, so it reads the commit
        _emitted[0] += 1
        _news.notify_all()
    return seq


class Stream:
    """One client's cursor over the events of the orgs its actor may see. next_frames() returns the server-sent
    frames (bytes) that are new since the last call, and moves the cursor past them."""

    def __init__(self, store, orgs, after=0):
        self.store = store
        self.orgs = sorted(orgs)
        self.after = int(after)
        self.pulled = 0  # rows the last next_frames() read, sent or skipped: nonzero means the next pull needs no pause

    def set_orgs(self, orgs):
        """Narrow or widen the orgs this stream shows (api.py calls it after re-authenticating the actor). A widened org
        shows its events after this stream's cursor, which is what a reconnect at that cursor replays. (A cursor past the
        newest visible row is the one case a reconnect resets to 0; a live stream does not, see stream_route.) No
        per-stream floor: a grant is not recorded in the store, so a stream could not keep pre-grant rows back across a
        reconnect (a client may always ask for them with Last-Event-ID 0)."""
        self.orgs = sorted(orgs)

    def next_frames(self):
        self.pulled = 0
        if not self.orgs:
            return []
        # One read per org by (org_id, seq): the index hands each run back in seq order, so nothing sorts. A single
        # WHERE org_id IN (...) ORDER BY seq read put every matching row through a temp B-tree on each pull, so a replay
        # from 0 cost rows x pulls (T-11346). The runs are merged here and cut at BATCH.
        runs = [self.store.query(
            "SELECT seq, at, org_id, type, data FROM events WHERE org_id = ? AND seq > ? ORDER BY seq LIMIT %d"
            % BATCH, (org, self.after)) for org in self.orgs]
        rows = list(itertools.islice(heapq.merge(*runs), BATCH))
        self.pulled = len(rows)  # T-11380: a pull that only skipped bad rows still counts as a pull
        frames = []
        for seq, at, org_id, event_type, data in rows:
            try:
                value = json.loads(data)
                body = {"seq": seq, "at": at, "org_id": org_id, "type": event_type, "data": value}
                frame = ("id: %d\nevent: %s\ndata: %s\n\n" % (
                    seq, event_type, json.dumps(body, sort_keys=True, separators=(",", ":")))).encode("utf-8")
            except (ValueError, RecursionError):  # a row edited outside emit(): skipped, or every reconnect would stop at it
                print("factory: event %d cannot be sent as JSON; its streams skip it" % seq, file=sys.stderr)
                self.after = seq
                continue
            frames.append(frame)
            self.after = seq
        return frames


def stream_route(ctx, params, body):
    """GET /api/v1/events: the actor's orgs, replayed after Last-Event-ID, then live (api.py writes the frames).
    With no Last-Event-ID the client has missed nothing, so it gets only what comes next; 0 asks for all of it.
    An id past the newest event the actor may see was issued by another store (fresh or restored) or for an org the
    actor has left: replay all it may see. Other orgs' events never decide this (their count still shows as gaps in
    the store-wide seq)."""
    after = ctx.last_event_id
    if after is None:
        after = ctx.store.query("SELECT COALESCE(MAX(seq), 0) FROM events")[0][0]
    else:
        orgs = sorted(actor_orgs(ctx.actor))
        marks = ",".join("?" * len(orgs))
        top = ctx.store.query("SELECT COALESCE(MAX(seq), 0) FROM events WHERE org_id IN (%s)" % marks, tuple(orgs))
        if after > top[0][0]:
            after = 0
    return 200, Stream(ctx.store, actor_orgs(ctx.actor), after)


def actor_orgs(actor):
    """The org ids an actor may see: its `orgs` (a stand-in actor's set) or, for an authz Actor (T-10506), its one bound
    org (none for an unbound token)."""
    orgs = getattr(actor, "orgs", None)
    if orgs is not None:
        return frozenset(orgs)
    org = getattr(actor, "org_id", None)
    return frozenset([org]) if org else frozenset()


def routes():
    return [("GET", "/api/v1/events", "orgs:read", stream_route)]
