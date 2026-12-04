"""The Factory's one SQLite file (T-10505): WAL, foreign keys, one writer lock, a schema registry that applies each
module's tables once, and a hash-chained audit table. Stdlib only.

Audit chain: each row's hash covers the previous row's hash and the row's own fields, so editing or deleting a row
in the middle is named by verify_chain(). Cutting rows off the tail is not detectable from the file alone; a later
child that needs that anchors the last hash elsewhere."""
import base64
import contextlib
import datetime
import hashlib
import json
import secrets
import sqlite3
import threading

GENESIS = "0" * 64
BUSY_MS = 30000

_REGISTRY = """CREATE TABLE IF NOT EXISTS schema_registry (
    module TEXT PRIMARY KEY, version INTEGER NOT NULL, applied_at TEXT NOT NULL)"""
_AUDIT = """CREATE TABLE IF NOT EXISTS audit (
    seq INTEGER PRIMARY KEY, at TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL,
    target TEXT NOT NULL, detail TEXT NOT NULL, prev_hash TEXT NOT NULL, hash TEXT NOT NULL)"""


class StoreError(Exception):
    pass


def new_id():
    """12 lowercase base32 characters (60 bits) from the OS random source."""
    return base64.b32encode(secrets.token_bytes(8)).decode("ascii").lower()[:12]


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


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


class Store:
    def __init__(self, path):
        self.path = str(path)
        self._lock = threading.RLock()
        self._depth = 0
        # isolation_level=None: autocommit, so tx() owns BEGIN/COMMIT and no statement opens one behind its back
        self._db = sqlite3.connect(self.path, timeout=BUSY_MS / 1000, isolation_level=None, check_same_thread=False)
        self._db.execute("PRAGMA busy_timeout = %d" % BUSY_MS)
        self._db.execute("PRAGMA journal_mode = WAL")
        self._db.execute("PRAGMA synchronous = NORMAL")
        self._db.execute("PRAGMA foreign_keys = ON")
        with self.tx() as db:
            db.execute(_REGISTRY)
            db.execute(_AUDIT)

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
                self._depth += 1
                try:
                    yield self._db
                finally:
                    self._depth -= 1
                return
            self._db.execute("BEGIN IMMEDIATE")
            self._depth = 1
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

    def query(self, sql, params=()):
        """Read rows under the lock (the one connection is shared by the API's threads)."""
        with self._lock:
            if self._db is None:
                raise StoreError("store is closed")
            return self._db.execute(sql, params).fetchall()

    def ensure(self, module, version, sql):
        """Apply `sql` for `module` at `version` once and record it. True when applied, False when this version is
        already recorded; a lower version than the recorded one raises StoreError. All-or-nothing: a failing
        statement leaves neither tables nor a registry row. For a bump, `sql` is the step from the old version."""
        if not isinstance(version, int) or isinstance(version, bool) or version < 1:
            raise StoreError("version must be an integer >= 1: %r" % (version,))
        with self.tx() as db:
            row = db.execute("SELECT version FROM schema_registry WHERE module = ?", (module,)).fetchone()
            if row and row[0] == version:
                return False
            if row and row[0] > version:
                raise StoreError("%s is at schema version %d, older version %d refused" % (module, row[0], version))
            for stmt in _statements(sql):
                db.execute(stmt)
            db.execute("INSERT OR REPLACE INTO schema_registry (module, version, applied_at) VALUES (?, ?, ?)",
                       (module, version, _now()))
            return True

    def audit(self, actor, action, target, detail=None):
        """Append a row chained to the last one; returns its seq. `detail` is any JSON-serializable value."""
        text = json.dumps({} if detail is None else detail, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        with self.tx() as db:
            last = db.execute("SELECT seq, hash FROM audit ORDER BY seq DESC LIMIT 1").fetchone()
            seq, prev = (last[0] + 1, last[1]) if last else (1, GENESIS)
            at = _now()
            db.execute("INSERT INTO audit (seq, at, actor, action, target, detail, prev_hash, hash) "
                       "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                       (seq, at, actor, action, target, text, prev,
                        row_hash(prev, seq, at, actor, action, target, text)))
            return seq

    def verify_chain(self):
        """Recompute the chain: (True, None) when intact, else (False, seq) of the first row that does not match
        (an edited row, a broken link, or the row after a deleted one)."""
        prev, expect = GENESIS, 1
        with self._lock:
            if self._db is None:
                raise StoreError("store is closed")
            cur = self._db.execute("SELECT seq, at, actor, action, target, detail, prev_hash, hash "
                                   "FROM audit ORDER BY seq")
            for seq, at, actor, action, target, detail, prev_hash, h in cur:
                if seq != expect or prev_hash != prev or h != row_hash(prev, seq, at, actor, action, target, detail):
                    return False, seq
                prev, expect = h, seq + 1
        return True, None
