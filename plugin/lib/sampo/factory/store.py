"""The Factory's one SQLite file (T-10505): WAL, foreign keys, one writer lock, a schema registry that applies each
module's tables once, and a hash-chained audit table. Stdlib only.

Audit chain: each row's hash covers the previous row's hash and the row's own fields, so editing or deleting a row
in the middle is named by verify_chain(). Cutting rows off the tail is not detectable from the file alone; a later
child that needs that anchors the last hash elsewhere. There are two chains in the one table (column chain): the record of
what changed (CHANGES), kept by age alone, and what anyone can make happen often (ROUTINE: refusals, a machine's usage), which
also has a cap. So no number of refusals takes a grant, a token, a role or a deploy out of the record."""
import base64
import contextlib
import datetime
import functools
import hashlib
import json
import os
import re
import secrets
import sqlite3
import stat
import threading
import time

GENESIS = "0" * 64
TIME_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"
BUSY_MS = 30000

_REGISTRY = """CREATE TABLE IF NOT EXISTS schema_registry (
    module TEXT PRIMARY KEY, version INTEGER NOT NULL, applied_at TEXT NOT NULL)"""
_AUDIT = """CREATE TABLE IF NOT EXISTS audit (
    seq INTEGER PRIMARY KEY, at TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL,
    target TEXT NOT NULL, detail TEXT NOT NULL, prev_hash TEXT NOT NULL, hash TEXT NOT NULL, chain TEXT NOT NULL DEFAULT '')"""
CHANGES, ROUTINE = "", "routine"  # rows of an older build name no chain: they are all in the first
_AUDIT_INDEX = "CREATE INDEX IF NOT EXISTS audit_chain ON audit (chain, seq)"
# the last row cut from a chain's head: verify_chain starts after it (one row, id 1)
_ANCHOR = """CREATE TABLE IF NOT EXISTS %s (
    id INTEGER PRIMARY KEY CHECK (id = 1), seq INTEGER NOT NULL, hash TEXT NOT NULL, pruned INTEGER NOT NULL,
    at TEXT NOT NULL)"""
_ANCHORS = {CHANGES: "audit_anchor", ROUTINE: "audit_routine_anchor"}
ROUTINE_CAP = 200_000  # the newest rows the routine chain keeps, applied every ROUTINE_TRIM_EVERY rows and once a day
ROUTINE_TRIM_EVERY = 10_000  # each time the whole record is walked first (_cut_chain), about 1 s in which writes wait
_ROUTINE = frozenset({"authz.denied", "authn.denied", "machine.refused", "usage.recorded"})
REFUSALS_PER_HOUR = 100  # the most rows an hour of one kind of refusal (audit_refusal's bucket): the rest are counted
_BUDGET = """CREATE TABLE IF NOT EXISTS refusal_budget (
    bucket TEXT PRIMARY KEY, window TEXT NOT NULL, rows INTEGER NOT NULL, dropped INTEGER NOT NULL)"""
AUDIT_KEEP_DAYS = 90  # the retention policy: audit rows older than this are cut from the chain's head
AUDIT_KEEP_MIN = 1000  # ... but the newest this many rows always stay, however old
EVENT_KEEP_DAYS = 30  # the event log keeps this many days of events (prune_events); the newest EVENT_KEEP_MIN always stay
EVENT_KEEP_MIN = 5000
# the tables a machine or a member can grow without end: {table: (its org column, the newest rows an org keeps, the column
# that names the machine a row is from)}. The cap holds however fast they come (grew); prune_rows applies it again with the
# ages below, once a day. Past the cap the machines with the most rows lose their oldest (fair_level)
ROW_CAPS = {"usage_rows": ("org", 500_000, "machine"), "events": ("org_id", 200_000, "machine"),
            "machine_events": ("org_id", 50_000, "machine_id"), "inbox": ("org_id", 50_000, None), "threads": ("org_id", 10_000, None)}
TRIM_EVERY = 10_000  # rows an org may add to one of them, in this process, before its cap is applied
ROW_KEEP_DAYS = 30  # messages, empty threads, presence changes, and enrollment tokens and one-time codes past their end
USAGE_KEEP_DAYS = 400  # usage rows: a year of costs and the month beside it
CORRECT_AT_ONCE = 10_000  # usage rows whose time one transaction puts right (_correct_times)


class StoreError(Exception):
    pass


def new_id():
    """12 lowercase base32 characters (60 bits) from the OS random source."""
    return base64.b32encode(secrets.token_bytes(8)).decode("ascii").lower()[:12]


def now():
    """The factory's one clock: UTC, ISO 8601 with microseconds and a Z (sorts as text)."""
    return datetime.datetime.now(datetime.timezone.utc).strftime(TIME_FORMAT)


def _days_before(stamp, days):
    """A now()-shaped stamp `days` days before another."""
    then = datetime.datetime.strptime(stamp, TIME_FORMAT) - datetime.timedelta(days=days)
    return then.strftime(TIME_FORMAT)


def usage_time(text):
    """A usage row's ISO 8601 time as UTC in the one form that is stored, 2026-03-01T08:00:00Z: times are compared as text. One
    with no zone is UTC. One more than a day ahead is a wrong clock's, would never age and always be of the map's last day: it
    is now. ValueError for what is no time."""
    here, utc = datetime.datetime.now(datetime.timezone.utc), datetime.timezone.utc
    when = datetime.datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    try:
        when = when.astimezone(utc) if when.tzinfo else when.replace(tzinfo=utc)
    except OverflowError:  # its zone puts it before the year 1 or past 9999
        when = datetime.datetime.min.replace(tzinfo=utc) if when.year < 5000 else here
    if when > here + datetime.timedelta(days=1):
        when = here
    return when.replace(microsecond=0, tzinfo=None).isoformat() + "Z"


_now = now  # the old private name: tests and out-of-tree callers may still use it


def fair_level(counts, cap):
    """How many rows each writer may keep so that all of them together keep at most `cap`: a writer under its share keeps
    everything, and what it leaves goes to the others. So a writer that floods loses its own rows, and only its own."""
    left, share = cap, cap
    for i, n in enumerate(sorted(counts)):
        share = left // (len(counts) - i)
        if n > share:
            return share
        left -= n
    return share


def drop_dead_sessions(db, at, member=None):
    """Delete the token rows of cookie sessions (one member's, or all) that are revoked or past their end at `at`: a member signs in
    as often as it likes, and each time adds one. A session that issued a token stays, since that token names it. Returns the
    number deleted; what each did stays in the audit."""
    gone = db.execute("DELETE FROM tokens WHERE id IN (SELECT token_id FROM web_sessions) AND (revoked = 1 OR expires_at <= ?) "
                      "AND NOT EXISTS (SELECT 1 FROM tokens c WHERE c.parent = tokens.id)" + (" AND member_id = ?" if member else ""),
                      (at, member) if member else (at,)).rowcount
    if gone:
        db.execute("DELETE FROM web_sessions WHERE NOT EXISTS (SELECT 1 FROM tokens t WHERE t.id = web_sessions.token_id)")
    return gone


def _chain_of(action, detail):
    """ROUTINE for a refusal, a write that was refused, and a machine's usage; CHANGES for everything else."""
    status = detail.get("status") if action.startswith("http.") and isinstance(detail, dict) else None
    refused = isinstance(status, int) and status >= 400
    return ROUTINE if refused or action in _ROUTINE or action.endswith(".suppressed") else CHANGES


def row_hash(prev_hash, seq, at, actor, action, target, detail):
    """sha256 over the previous hash and the row's canonical fields (a JSON array: no field can run into the next)."""
    body = json.dumps([seq, at, actor, action, target, detail], separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256((prev_hash + "\n" + body).encode("ascii")).hexdigest()


def _statements(sql):
    """Split a script into whole statements (a trigger body keeps its inner semicolons)."""
    out, cur = [], ""
    for piece in sql.split(";"):
        cur += piece + ";"
        if sqlite3.complete_statement(cur):
            out.append(cur.strip())
            cur = ""
    rest = cur[:-1].strip()  # the last piece got a ";" it never had
    if rest:
        out.append(rest)
    return [s for s in out if s.strip(";").strip()]


_CREATE_TABLE = re.compile(r"CREATE\s+TABLE\s+IF\s+NOT\s+EXISTS\s+(\w+)", re.IGNORECASE)


@functools.lru_cache(maxsize=64)
def _declared(sql, table):
    """The columns the CREATE TABLE of `table` in `sql` declares, and its foreign keys (column -> (table, column)), read
    once from a scratch in-memory database: a column's type, default and reference are the ones the CREATE states."""
    scratch = sqlite3.connect(":memory:")
    try:
        for stmt in _statements(sql):
            m = _CREATE_TABLE.match(stmt)
            if m and m.group(1) == table:
                scratch.execute(stmt)
        declared = tuple(scratch.execute("PRAGMA table_info(%s)" % table).fetchall())
        refs = {row[3]: (row[2], row[4]) for row in scratch.execute("PRAGMA foreign_key_list(%s)" % table)}
    finally:
        scratch.close()
    return declared, refs


def _reconcile(db, sql, path):
    """Add each column the declared CREATE TABLE in `sql` names and an existing table lacks (T-12237). Without this a
    store made before a column was declared keeps the old table, and a later index on that column fails. A key, or a
    NOT NULL column with no default, cannot be added to an existing table: StoreError names the file and the column."""
    for table in dict.fromkeys(_CREATE_TABLE.findall(sql)):
        have = {row[1] for row in db.execute("PRAGMA table_info(%s)" % table)}
        if not have:
            continue  # the table is not there yet: its CREATE makes it whole
        declared, refs = _declared(sql, table)
        for _cid, name, ctype, notnull, default, pk in declared:
            if name in have:
                continue
            if pk or (notnull and default is None):
                raise StoreError("%s: table %s has no column %s, and an existing table cannot take it (a key, or NOT NULL "
                                 "with no default): a migration is needed" % (path, table, name))
            ddl = "%s %s" % (name, ctype)
            if notnull:  # with a default (refused above otherwise), as declared
                ddl += " NOT NULL"
            if default is not None:
                ddl += " DEFAULT %s" % default
            if name in refs:
                ref_table, ref_col = refs[name]
                ddl += " REFERENCES %s%s" % (ref_table, "(%s)" % ref_col if ref_col else "")
            db.execute("ALTER TABLE %s ADD COLUMN %s" % (table, ddl))


def _private(path):
    """The store's files are this user's alone: they hold messages and token hashes. A new one is made 0600 before SQLite
    opens it (SQLite gives its -wal and -shm the file's own mode), an existing one is tightened. By name, never by opening an
    existing file here: closing it would drop the locks of another connection of this process. A path SQLite can't use is
    left for SQLite to say."""
    with contextlib.suppress(OSError):
        with contextlib.suppress(FileExistsError):
            os.close(os.open(path, os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600))
        for name in (path, path + "-wal", path + "-shm"):
            with contextlib.suppress(FileNotFoundError):
                info = os.stat(name)
                if stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid() and info.st_mode & 0o077:
                    os.chmod(name, stat.S_IMODE(info.st_mode) & 0o700)


class Store:
    def __init__(self, path):
        self.path = str(path)
        if self.path != ":memory:":
            _private(self.path)
        self._lock = threading.RLock()
        self._depth = 0
        self._after = []  # what the open transaction runs once it is committed (after_commit)
        self._grown = {}  # (table, org) -> rows added since its cap was last applied (grew)
        # isolation_level=None: autocommit, so tx() owns BEGIN/COMMIT and no statement opens one behind its back
        self._db = sqlite3.connect(self.path, timeout=BUSY_MS / 1000, isolation_level=None, check_same_thread=False)
        try:
            self._db.execute("PRAGMA busy_timeout = %d" % BUSY_MS)
            self._db.execute("PRAGMA journal_mode = WAL")
            self._db.execute("PRAGMA synchronous = NORMAL")
            self._db.execute("PRAGMA foreign_keys = ON")
            with self.tx() as db:
                db.execute(_REGISTRY)
                _reconcile(db, _AUDIT, self.path)
                for sql in (_AUDIT, _AUDIT_INDEX, _BUDGET, *(_ANCHOR % t for t in _ANCHORS.values())):
                    db.execute(sql)
        except BaseException:
            # Construction failed before the caller could own and close this connection.
            with contextlib.suppress(sqlite3.Error):
                self.close()
            raise

    def close(self):
        with self._lock:
            if self._db is not None:
                self._db.close()
                self._db = None

    @contextlib.contextmanager
    def tx(self):
        """One writer at a time (this process's lock, and BEGIN IMMEDIATE across processes). A tx opened inside
        another joins it: the outer one commits or rolls back for both."""
        with self._lock:
            if self._db is None:
                raise StoreError("store is closed")
            if self._depth:
                # a nested tx is a savepoint: if it raises (a Refused that a caller catches, say), its own partial
                # writes are rolled back while the outer tx keeps the rest and may still commit
                name, waiting = "sp_%d" % self._depth, len(self._after)
                self._depth += 1
                self._db.execute("SAVEPOINT " + name)
                try:
                    yield self._db
                except BaseException:
                    # SQLite may have ended the whole transaction already, savepoint and all: then there is nothing
                    # left to roll back, and the caller's own error is the one to raise
                    with contextlib.suppress(sqlite3.Error):
                        self._db.execute("ROLLBACK TO " + name)
                        self._db.execute("RELEASE " + name)
                    del self._after[waiting:]
                    raise
                finally:
                    self._depth -= 1
                self._db.execute("RELEASE " + name)
                return
            self._db.execute("BEGIN IMMEDIATE")
            self._depth, self._after = 1, []
            try:
                yield self._db
            except BaseException:
                self._depth = 0
                self._db.execute("ROLLBACK")
                raise
            self._depth = 0
            try:
                self._db.execute("COMMIT")
            except BaseException:
                with contextlib.suppress(sqlite3.Error):
                    self._db.execute("ROLLBACK")
                raise
            for run in self._after:
                run()

    def after_commit(self, run):
        """Call run() once the open transaction is committed, never when it is rolled back; at once when none is open."""
        with self._lock:
            if self._depth:
                self._after.append(run)
            else:
                run()

    def read_version(self):
        """An equality stamp for this connection's committed reads. Local writes move total_changes
        and commits on another connection move data_version. A transaction can still roll back."""
        with self._lock:
            if self._db is None:
                raise StoreError("store is closed")
            if self._depth or self._db.in_transaction:
                return None
            return self._db.total_changes, self._db.execute("PRAGMA data_version").fetchone()[0]

    def query(self, sql, params=()):
        """Read rows under the lock (the one connection is shared by the API's threads)."""
        with self._lock:
            if self._db is None:
                raise StoreError("store is closed")
            return self._db.execute(sql, params).fetchall()

    def query_apart(self, sql, params=()):
        """Read rows on a connection of its own, without the lock: for a read that takes long, so that nobody waits for it. It sees
        what is committed, never the caller's own open transaction, and writes nothing."""
        db = sqlite3.connect(self.path, timeout=BUSY_MS / 1000, isolation_level=None)
        try:
            db.execute("PRAGMA query_only = ON")
            return db.execute(sql, params).fetchall()
        finally:
            db.close()

    def ensure(self, module, version, sql):
        """Apply `sql` for `module` at `version` once and record it. True when applied, False when this version is
        already recorded; a lower version than the recorded one raises StoreError. All-or-nothing: a failing
        statement leaves neither tables nor a registry row. For a bump, `sql` is the step from the old version."""
        if not isinstance(version, int) or isinstance(version, bool) or version < 1:
            raise StoreError("version must be an integer >= 1: %r" % (version,))
        with self.tx() as db:
            _reconcile(db, sql, self.path)  # before the version check: a store at this version may still lack a column
            row = db.execute("SELECT version FROM schema_registry WHERE module = ?", (module,)).fetchone()
            if row and row[0] == version:
                return False
            if row and row[0] > version:
                raise StoreError("%s is at schema version %d, older version %d refused" % (module, row[0], version))
            for stmt in _statements(sql):
                db.execute(stmt)
            db.execute("INSERT OR REPLACE INTO schema_registry (module, version, applied_at) VALUES (?, ?, ?)",
                       (module, version, now()))
            return True

    def audit(self, actor, action, target, detail=None, chain=None):
        """Append a row to its chain (_chain_of, unless given), linked to that chain's last one; returns its seq. `detail` is
        any JSON-serializable value."""
        text = json.dumps({} if detail is None else detail, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        chain = _chain_of(action, detail) if chain is None else chain
        with self.tx() as db:
            last = (db.execute("SELECT hash FROM audit WHERE chain = ? ORDER BY seq DESC LIMIT 1", (chain,)).fetchone()
                    or db.execute("SELECT hash FROM %s" % _ANCHORS[chain]).fetchone())  # an all-pruned chain: its anchor
            top = max(db.execute("SELECT COALESCE(MAX(seq), 0) FROM %s" % t).fetchone()[0] for t in ("audit", *_ANCHORS.values()))
            seq, prev, at = top + 1, last[0] if last else GENESIS, now()
            db.execute("INSERT INTO audit (seq, at, actor, action, target, detail, prev_hash, hash, chain) "
                       "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                       (seq, at, actor, action, target, text, prev,
                        row_hash(prev, seq, at, actor, action, target, text), chain))
            if chain == ROUTINE:
                grown = self._grown.get(("audit", chain), 0) + 1
                self._grown[("audit", chain)] = grown % ROUTINE_TRIM_EVERY
                if grown >= ROUTINE_TRIM_EVERY:
                    self._cap_routine(db)
            return seq

    def audit_refusal(self, bucket, actor, action, target, detail=None, per_hour=None):
        """Audit a refusal within its bucket's budget: a caller can be refused as often as it asks, so a bucket (what was
        refused, and whose) writes at most `per_hour` rows in a UTC hour and counts the rest. The first refusal of a later
        hour writes one ACTION.suppressed row with that count; prune_rows does for a bucket that fell silent."""
        per_hour, window = REFUSALS_PER_HOUR if per_hour is None else per_hour, now()[:13]
        with self.tx() as db:
            row = db.execute("SELECT window, rows, dropped FROM refusal_budget WHERE bucket = ?", (bucket,)).fetchone()
            if row is None or row[0] != window:
                if row is not None and row[2]:
                    self.audit(actor, action + ".suppressed", bucket, {"window": row[0], "dropped": row[2], "cap": per_hour})
                rows, dropped = 0, 0
            else:
                rows, dropped = row[1], row[2]
            if rows < per_hour:
                self.audit(actor, action, target, detail, chain=ROUTINE)
                rows += 1
            else:
                dropped += 1
            db.execute("INSERT OR REPLACE INTO refusal_budget (bucket, window, rows, dropped) VALUES (?, ?, ?, ?)",
                       (bucket, window, rows, dropped))

    def prune_events(self, keep_days=EVENT_KEEP_DAYS, keep_min=EVENT_KEEP_MIN):
        """The event log's retention (the operator pass's MEDIUM: lane events grew without bound): cut the events older than
        keep_days, never the newest keep_min, which always stay however old. Returns the number cut. The log's seq is
        monotonic, so a stream that asks for a cut seq gets the rows after it: a client older than the window misses the
        cut rows, which is the price of a bounded log (the tree folds only the newest rows anyway)."""
        for what, value in (("keep_days", keep_days), ("keep_min", keep_min)):
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                raise StoreError("%s must be an integer >= 1: %r" % (what, value))
        cutoff = _days_before(now(), keep_days)
        with self.tx() as db:
            floor = db.execute("SELECT seq FROM events ORDER BY seq DESC LIMIT 1 OFFSET ?", (keep_min - 1,)).fetchone()
            if floor is None:  # fewer rows than keep_min: all of them stay
                return 0
            return db.execute("DELETE FROM events WHERE at < ? AND seq < ?", (cutoff, floor[0])).rowcount

    def grew(self, table, org, rows):
        """A writer's word that it added `rows` rows of `org` to a ROW_CAPS table, inside its own transaction: every
        TRIM_EVERY of them the org's oldest rows past the cap go, so a flood can't outrun the daily round."""
        with self._lock:
            added = self._grown.get((table, org), 0) + rows
            if added >= TRIM_EVERY:
                self._trim(table, org)
                added = 0
            self._grown[(table, org)] = added

    def _trim(self, table, org):
        """Cut an org's rows of a ROW_CAPS table to its cap: the oldest (by rowid, the order they came in) of the machines
        that hold more than a fair share, so one machine's flood takes no other's rows. Returns the number cut. A thread that
        still holds messages stays."""
        column, cap, who = ROW_CAPS[table]
        who = who or "NULL"
        held = " AND id NOT IN (SELECT thread_id FROM inbox)" if table == "threads" else ""
        with self.tx() as db:
            rows = db.execute(f"SELECT {who}, COUNT(*) FROM {table} WHERE {column} IS ? GROUP BY {who}", (org,)).fetchall()
            if sum(n for _, n in rows) <= cap:
                return 0
            level = fair_level([n for _, n in rows], cap)
            return sum(db.execute(f"DELETE FROM {table} WHERE rowid IN (SELECT rowid FROM {table} WHERE {column} IS ? AND {who} IS ? "
                                  f"ORDER BY rowid DESC LIMIT -1 OFFSET ?){held}", (org, name, level)).rowcount
                       for name, n in rows if n > level)

    def prune_rows(self, keep_days=ROW_KEEP_DAYS):
        """The daily round for the tables prune_audit and prune_events leave alone: rows past their age, then each org's rows
        past the cap, and the dead cookie sessions. A usage row has an age of its own (USAGE_KEEP_DAYS). One transaction a
        table, so nothing waits long. Returns {table: rows cut}, the tables that lost any."""
        cutoff = _days_before(now(), keep_days)
        epoch = datetime.datetime.strptime(cutoff, TIME_FORMAT).replace(tzinfo=datetime.timezone.utc).timestamp()
        have = {r[0] for r in self.query("SELECT name FROM sqlite_master WHERE type = 'table'")}
        cut = {}
        if "usage_rows" in have:  # first: the ages below are compared as text
            self._correct_times()
        for table, where, then in (("inbox", "at < ?", cutoff),
                                   ("threads", "created_at < ? AND id NOT IN (SELECT thread_id FROM inbox)", cutoff),
                                   ("machine_events", "at < ?", epoch), ("machine_orders", "at < ?", epoch),
                                   ("enrollments", "expires_at < ?", epoch),
                                   ("open_codes", "expires_at < ?", epoch),
                                   ("usage_rows", "at < ?", _days_before(now(), USAGE_KEEP_DAYS))):
            if table in have:
                with self.tx() as db:
                    cut[table] = db.execute(f"DELETE FROM {table} WHERE {where}", (then,)).rowcount
        if {"tokens", "web_sessions"} <= have:
            with self.tx() as db:
                cut["web_sessions"] = drop_dead_sessions(db, int(time.time()))
        for table, (column, _cap, _who) in ROW_CAPS.items():
            if table in have:
                for (org,) in self.query(f"SELECT DISTINCT {column} FROM {table}"):
                    cut[table] = cut.get(table, 0) + self._trim(table, org)
        with self.tx() as db:  # a bucket whose hour is over: what it dropped is said, and its row goes
            over = db.execute("SELECT bucket, window, dropped FROM refusal_budget WHERE window < ?", (now()[:13],)).fetchall()
            for bucket, window, dropped in over:
                if dropped:
                    self.audit("system", "refusals.suppressed", bucket, {"window": window, "dropped": dropped})
            db.executemany("DELETE FROM refusal_budget WHERE bucket = ?", [(b,) for b, _, _ in over])
        return {t: n for t, n in cut.items() if n}

    def _correct_times(self):
        """Store the usage rows' times that an older build took in another form, or from the future, as usage_time does. What is
        no time is now. The rows are found without the lock, and changed CORRECT_AT_ONCE to a transaction."""
        form, after = "-".join(("[0-9]" * 4, "[0-9]" * 2, "[0-9]" * 2)) + "T" + ":".join(["[0-9]" * 2] * 3) + "Z", 0
        while True:
            rows = self.query_apart("SELECT rowid, at FROM usage_rows WHERE rowid > ? AND (at NOT GLOB ? OR at > ?) ORDER BY rowid LIMIT ?",
                                    (after, form, _days_before(now(), -1), CORRECT_AT_ONCE))
            if not rows:
                return
            right = []
            for rowid, at in rows:
                try:
                    right.append((usage_time(at), rowid, at))
                except ValueError:
                    right.append((usage_time(now()), rowid, at))
            with self.tx() as db:
                db.executemany("UPDATE usage_rows SET at = ? WHERE rowid = ? AND at = ?", right)
            after = rows[-1][0]

    def prune_audit(self, keep_days=AUDIT_KEEP_DAYS, keep_min=AUDIT_KEEP_MIN):
        """The audit retention policy (T-11171), for each chain: cut the rows older than keep_days days from its head, but
        never its newest keep_min rows, and never past a row that is still young (the cut is a prefix, so the chain stays
        one chain). The routine chain is also cut to ROUTINE_CAP. The last row cut is kept as the anchor verify_chain starts
        after, and one `audit.prune` row records the cut in that chain, with the seq and hash the other chain ended at and where
        the chains were broken before the cut (None: nowhere), since what the cut takes away can no longer show it. Returns the
        number of rows cut (0: nothing changed, no row written). The anchor, like the chain's tail, is not protected against an
        editor of the file; a later child that needs that anchors the last hash elsewhere."""
        for what, value in (("keep_days", keep_days), ("keep_min", keep_min)):
            if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                raise StoreError("%s must be an integer >= 1: %r" % (what, value))
        cutoff, removed = _days_before(now(), keep_days), 0
        with self.tx() as db:
            for chain in _ANCHORS:
                old = db.execute("SELECT seq FROM audit WHERE chain = ? ORDER BY seq DESC LIMIT 1 OFFSET ?", (chain, keep_min)).fetchone()
                if old is None:  # no more than keep_min rows: all of them stay
                    continue
                young = db.execute("SELECT MIN(seq) FROM audit WHERE chain = ? AND at >= ?", (chain, cutoff)).fetchone()[0]
                removed += self._cut_chain(db, chain, old[0] if young is None else min(old[0], young - 1), {"keep_days": keep_days})
            return removed + self._cap_routine(db)

    def _cap_routine(self, db):
        past = db.execute("SELECT seq FROM audit WHERE chain = ? ORDER BY seq DESC LIMIT 1 OFFSET ?", (ROUTINE, ROUTINE_CAP)).fetchone()
        return self._cut_chain(db, ROUTINE, past[0], {"keep": ROUTINE_CAP}) if past else 0

    def _cut_chain(self, db, chain, through, why):
        """Cut a chain's rows up to seq `through`, move its anchor there and record it. Returns the number cut."""
        last = db.execute("SELECT seq, hash FROM audit WHERE chain = ? AND seq <= ? ORDER BY seq DESC LIMIT 1", (chain, through)).fetchone()
        if last is None:
            return 0
        anchor, broken_at = _ANCHORS[chain], self._walk(db)[1]  # in this transaction: nothing can be cut between the check and the prune
        removed = db.execute("DELETE FROM audit WHERE chain = ? AND seq <= ?", (chain, last[0])).rowcount
        before = db.execute("SELECT pruned FROM %s" % anchor).fetchone()
        db.execute("INSERT OR REPLACE INTO %s (id, seq, hash, pruned, at) VALUES (1, ?, ?, ?, ?)" % anchor,
                   (last[0], last[1], (before[0] if before else 0) + removed, now()))
        other, = (c for c in _ANCHORS if c != chain)
        self.audit("system", "audit.prune", "audit", dict(why, removed=removed, through_seq=last[0], other=self._end_of(db, other),
                                                          broken_at=broken_at), chain=chain)
        return removed

    @staticmethod
    def _end_of(db, chain):
        """[seq, hash] of a chain's last row: that of its anchor when all were cut, [0, GENESIS] when it never had one."""
        return list(db.execute("SELECT seq, hash FROM audit WHERE chain = ? ORDER BY seq DESC LIMIT 1", (chain,)).fetchone()
                    or db.execute("SELECT seq, hash FROM %s" % _ANCHORS[chain]).fetchone() or (0, GENESIS))

    def verify_chain(self):
        """Recompute both chains: (True, None) when intact, else (False, seq) of the first row that does not match
        (an edited row, a broken link, the row after a deleted one, also where the end of one chain was cut from under the other's
        later rows, or a row of no known chain). After a cut a chain starts at its anchor: the first row kept must follow the
        last row cut. A hole that lies before the last row cut is one that a prune may have left, so there the prune row says
        where the other chain ended, and that row does not match when the chains were broken before its cut."""
        with self._lock:
            if self._db is None:
                raise StoreError("store is closed")
        # The walk runs on its own connection in one read transaction (one WAL snapshot), not under the store lock, so
        # audit() and query() on the shared connection keep going while a long audit walks the chain.
        db = sqlite3.connect(self.path, timeout=BUSY_MS / 1000, isolation_level=None)
        try:
            db.execute("BEGIN")
            return self._walk(db)
        finally:
            db.close()

    @staticmethod
    def _walk(db):
        """verify_chain's answer, read over `db` as it stands: about 1 s for 200,000 rows."""
        prev, start, last = {}, {}, 0
        for chain, table in _ANCHORS.items():
            anchor = db.execute("SELECT hash, seq FROM %s" % table).fetchone()
            prev[chain] = anchor[0] if anchor else GENESIS
            start[chain] = anchor[1] if anchor else 0
        cut = max(start.values())
        for *row, prev_hash, h, chain in db.execute(
                "SELECT seq, at, actor, action, target, detail, prev_hash, hash, chain FROM audit ORDER BY seq"):
            # both chains count by one number: one that is missing past the last row a prune cut was the end of a chain
            if row[0] - 1 > max(last, cut) or chain not in prev or prev_hash != prev[chain] or h != row_hash(prev_hash, *row):
                return False, row[0]
            prev[chain], last = h, row[0]
            if row[3] == "audit.prune":  # one of an older build has neither note
                note, other = json.loads(row[5]), next(c for c in _ANCHORS if c != chain)
                end = note.get("other")
                if note.get("broken_at") is not None or (
                        end and start[other] <= end[0] and prev[other] != end[1]):  # a later prune may have cut past that row
                    return False, row[0]
        return True, None
