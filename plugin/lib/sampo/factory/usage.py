"""Usage rows from machine reports, rolled up per org, project, provider, account and model (T-10514).

A machine's report carries `usage`: a list of rows {id, project, provider, model, tokens_in, tokens_out, cost_usd, at,
account?}. The row id is unique per machine, so the key is (org, machine, id): a report sent twice by the same machine
(a retry after a dropped reply) counts once, and two machines that both number a row 1 both count. `account` is the
T-6403 account field: which login of a provider paid for the row; surrounding spaces are dropped and an empty account
is None (the bucket for "not said"). Stdlib only; the schema is applied through Store.ensure."""
import datetime
import math
import threading
import time
import weakref

from sampo.factory.report import NAME_MAX, shown_text
from sampo.factory.store import usage_time

MODULE = "usage"
VERSION = 1
DIMS = ("org", "project", "provider", "account", "model")
SCHEMA = """CREATE TABLE IF NOT EXISTS usage_rows (
    org TEXT NOT NULL,
    machine TEXT NOT NULL,
    id TEXT NOT NULL,
    project TEXT NOT NULL,
    provider TEXT NOT NULL,
    account TEXT,
    model TEXT NOT NULL,
    tokens_in INTEGER NOT NULL,
    tokens_out INTEGER NOT NULL,
    cost_usd REAL NOT NULL,
    at TEXT NOT NULL,
    PRIMARY KEY (org, machine, id));
CREATE INDEX IF NOT EXISTS usage_rows_by_project ON usage_rows (org, project, provider);"""


class UsageError(ValueError):
    pass


def install(store):
    """Apply this module's schema once; safe to call on every start."""
    store.ensure(MODULE, VERSION, SCHEMA)


REPORT_ROWS_MAX = 1000  # rows one report may carry (machines._clean): an agent sends at most 200
TEXT_MAX = 256  # characters of one text of a row as it is sent; a project, a provider and an account are kept to NAME_MAX
GROUPS_MAX = 1000  # the groups one answer tells apart, the dearest; the rest are one, called "other"
SHARED_SECONDS = 30  # how long one answer over many rows serves everyone who asks
SHARED_FROM = 0.05  # ... when it took this many seconds of work or more, some 20,000 rows. Others are always made anew


def _of(row):
    """The row as an error names it, cut: the id is the sender's text."""
    return repr(row.get("id"))[:80]


def _text(row, key):
    """A required, non-blank string of at most TEXT_MAX characters; surrounding spaces are dropped."""
    v = _opt_text(row, key)
    if v is None:
        raise UsageError("usage row %s: %s must be a non-empty string" % (_of(row), key))
    return v


def _opt_text(row, key):
    """An optional string: None or missing or blank is None, otherwise the trimmed text, without what hides or reorders it."""
    v = row.get(key)
    if v is None:
        return None
    if not isinstance(v, str) or len(v) > TEXT_MAX:
        raise UsageError("usage row %s: %s must be a string of at most %d characters" % (_of(row), key, TEXT_MAX))
    return shown_text(v).strip() or None


ROW_TOKENS_MAX = 10 ** 12  # one row's tokens (a per-row bound only: a group's total is summed as a float, see rollup)
ROW_COST_MAX = 1e6  # one row's usd: a SUM over the rows cannot overflow to inf (two rows at 1e308 did, and the route 500'd)


def _count(row, key):
    v = row.get(key)
    if isinstance(v, bool) or not isinstance(v, int) or v < 0 or v > ROW_TOKENS_MAX:
        raise UsageError("usage row %s: %s must be a whole number from 0 to %d" % (_of(row), key, ROW_TOKENS_MAX))
    return v


def _cost(row):
    v = row.get("cost_usd")
    # the range test first: a 400-digit int is past it without math.isfinite's float conversion (an OverflowError)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 or v > ROW_COST_MAX or not math.isfinite(v):
        raise UsageError("usage row %s: cost_usd must be a finite number from 0 to %g" % (_of(row), ROW_COST_MAX))
    return float(v)


def _checked(org, machine, row):
    if not isinstance(row, dict):
        raise UsageError("usage rows must be objects")
    at = row.get("at")
    if at is None:
        at = usage_time(datetime.datetime.now(datetime.timezone.utc).isoformat())
    else:
        try:
            if len(at) > TEXT_MAX:  # spaces around it, or a long fraction
                raise ValueError("too long")
            at = usage_time(at)
        except (AttributeError, TypeError, ValueError):
            raise UsageError("usage row %s: at must be an ISO 8601 timestamp or absent" % _of(row)) from None
    model = _opt_text(row, "model") or ""
    return (org, machine, _text(row, "id"), _text(row, "project")[:NAME_MAX], _text(row, "provider")[:NAME_MAX],
            (_opt_text(row, "account") or "")[:NAME_MAX] or None, model, _count(row, "tokens_in"), _count(row, "tokens_out"),
            _cost(row), at)


def record_report(store, org, machine, rows):
    """Store one machine's usage rows for one org. Every row is checked before any is written. Returns how many were
    new; a row whose (org, machine, id) is already stored is skipped."""
    for name, v in (("org", org), ("machine", machine)):
        if not isinstance(v, str) or not v.strip():
            raise UsageError("%s must be a non-empty string" % name)
    checked = [_checked(org.strip(), machine.strip(), r) for r in rows]
    if not checked:
        return 0
    with store.tx() as db:
        before = db.total_changes
        db.executemany("INSERT OR IGNORE INTO usage_rows (org, machine, id, project, provider, account, model, "
                       "tokens_in, tokens_out, cost_usd, at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", checked)
        new = db.total_changes - before
        if new:
            store.audit("usage", "usage.recorded", org, {"rows": new})
            store.grew("usage_rows", org.strip(), new)
    return new


def shown_name(v):
    """A stored name as an answer gives it: a row that an older build stored was not cleaned or cut when it came in."""
    return v if v is None else shown_text(v).strip()[:NAME_MAX] or "?"


def rollup(store, by=("org", "project", "provider", "account"), org=None, most=None):
    """Sums per group of the dimensions in `by` (a subset of DIMS), optionally for one org. Each result is a dict with
    the dimension values plus tokens_in, tokens_out, cost_usd and rows; ordered by the dimensions. With `most`, the dearest
    `most` groups and, when there are more, one row that sums the rest under the name "other" ("groups": how many): a machine
    may name any number of projects, so SQLite folds them and no answer holds them all."""
    by = tuple(by)
    if not by or any(d not in DIMS for d in by):
        raise UsageError("rollup dimensions must be a non-empty subset of %s" % ", ".join(DIMS))
    cols = ", ".join(by)  # from the DIMS whitelist above, never from input
    where, params = "", ()
    if org is not None:
        where, params = " WHERE org = ?", (org.strip(),)
    # TOTAL() sums as floats: SUM() over 64-bit integers raises "integer overflow" past 2**63 tokens in one group
    sql = ("SELECT %s, TOTAL(tokens_in) tin, TOTAL(tokens_out) tout, SUM(cost_usd) cost, COUNT(*) n FROM usage_rows%s "
           "GROUP BY %s") % (cols, where, cols)
    if most is None:
        sql = "SELECT %s, tin, tout, ROUND(cost, 6), n, 0 FROM (%s) ORDER BY %s" % (cols, sql, cols)
    else:
        named = ", ".join("CASE WHEN place <= ? THEN %s ELSE 'other' END" % c for c in by)
        sql = ("SELECT %s, TOTAL(tin), TOTAL(tout), ROUND(TOTAL(cost), 6), SUM(n), SUM(place > ?) FROM (SELECT *, ROW_NUMBER() OVER "
               "(ORDER BY cost DESC, tin + tout DESC, %s) place FROM (%s)) GROUP BY MIN(place, ?)") % (named, cols, sql)
        params = (most,) * (len(by) + 1) + params + (most + 1,)
    out = []
    for row in (store.query if most is None else store.query_apart)(sql, params):
        d = dict(zip(by, map(shown_name, row[:len(by)])))
        if "model" in by and not row[by.index("model")]:
            d["model"] = None  # the empty label means the machine did not name a model
        d.update(tokens_in=int(row[len(by)]), tokens_out=int(row[len(by) + 1]), cost_usd=row[len(by) + 2],
                 rows=row[len(by) + 3])
        if row[len(by) + 4]:
            d["groups"] = row[len(by) + 4]
        out.append(d)
    return out if most is None else sorted(out, key=lambda d: [(d[k] is not None, d[k] or "") for k in by])


def spent_since(store, org, since):
    """What each machine spent on each project since `since` (a UTC stamp): the dearest GROUPS_MAX pairs; a machine's others are its
    project "other". [(machine, project, usd)]."""
    rows = store.query_apart(
        "SELECT machine, CASE WHEN place <= ? THEN project ELSE 'other' END, TOTAL(usd) FROM (SELECT *, ROW_NUMBER() OVER "
        "(ORDER BY usd DESC, machine, project) place FROM (SELECT machine, project, TOTAL(cost_usd) usd FROM usage_rows "
        "WHERE org = ? AND at >= ? GROUP BY machine, project HAVING TOTAL(cost_usd) > 0)) GROUP BY 1, 2", (GROUPS_MAX, org, since))
    return [(machine, shown_name(project), usd) for machine, project, usd in rows]


class _Answer:
    """One shared answer: `lock` is held while it is made, so those who ask meanwhile get it too and nobody makes a second. The
    rest is read and written under _answers_lock; `drops` counts how often what it was made from was removed."""

    def __init__(self):
        self.lock, self.value, self.until, self.drops = threading.Lock(), None, 0.0, 0


_answers = weakref.WeakKeyDictionary()  # store -> {(org, what): _Answer}
_answers_lock = threading.Lock()


def shared(store, org, what, make):
    """make()'s answer to `what` for an org, kept for SHARED_SECONDS when it took this thread SHARED_FROM or more
    (its own work: on a busy machine a small answer waits long too). One begun before a removal is not kept."""
    with _answers_lock:
        held = _answers.setdefault(store, {}).setdefault((org, what), _Answer())
    with held.lock:
        with _answers_lock:
            if held.until > time.monotonic():
                return held.value
            drops = held.drops
        began = time.thread_time()
        value = make()
        big = time.thread_time() - began >= SHARED_FROM
        with _answers_lock:
            held.value, held.until = (value, time.monotonic() + SHARED_SECONDS) if big and held.drops == drops else (None, 0.0)
        return value


def drop_shared(store, org):
    """End the org's kept answers, and keep none that is being made: for after the commit of what changed them."""
    with _answers_lock:
        for (of, _), held in _answers.get(store, {}).items():
            if of == org:
                held.value, held.until, held.drops = None, 0.0, held.drops + 1


def forget(store, org, machine):
    """Delete the usage rows of a machine that was revoked. LookupError for one the org does not have, ValueError for one
    that still reports. Returns the number deleted."""
    with store.tx() as db:
        row = db.execute("SELECT presence FROM machines WHERE org_id = ? AND id = ?", (org, machine)).fetchone()
        if row is None:
            raise LookupError("no such machine in this org")
        if row[0] != "revoked":
            raise ValueError("this machine still reports: revoke it first")
        gone = db.execute("DELETE FROM usage_rows WHERE org = ? AND machine = ?", (org, machine)).rowcount
        store.audit("usage", "usage.forgotten", machine, {"org": org, "rows": gone})
        store.after_commit(lambda: drop_shared(store, org))  # before it, a read still finds the rows
    return gone


def _get_usage(ctx, params, body):
    """GET /api/v1/orgs/{org}/usage: the rollup by project, provider and account, and under `revoked` the machines that were cut
    off and whose rows still count in it, with how many (_delete_usage removes them). Costs requests models=1
    to split the same totals by the reported model label. Keep one bounded query and separate cache entries."""
    org = params["org"]
    models = params.get("query", {}).get("models") == "1"
    by = ("project", "provider", "account") + (("model",) if models else ())
    found = shared(ctx.store, org, "usage_models" if models else "usage",
                   lambda: rollup(ctx.store, by=by, org=org, most=GROUPS_MAX))
    gone = shared(ctx.store, org, "revoked", lambda: ctx.store.query_apart(
        "SELECT m.id, m.name, COUNT(*) FROM machines m JOIN usage_rows u ON u.org = m.org_id AND u.machine = m.id "
        "WHERE m.org_id = ? AND m.presence = 'revoked' GROUP BY m.id ORDER BY m.name, m.id", (org,)))
    return 200, {"org": org, "usage": found, "revoked": [{"id": i, "name": n, "rows": c} for i, n, c in gone]}


def _delete_usage(ctx, params, body):
    """DELETE /api/v1/orgs/{org}/machines/{id}/usage: the usage rows of a revoked machine (tokens:admin, as the revoke is)."""
    try:
        return 200, {"machine": params["id"], "rows": forget(ctx.store, params["org"], params["id"])}
    except LookupError as e:
        return 404, {"error": {"code": "not_found", "message": e.args[0]}}
    except ValueError as e:
        return 409, {"error": {"code": "not_revoked", "message": str(e)}}


def routes():
    """Route table entries: (method, pattern, scope, handler(ctx, params, body) -> (status, body))."""
    return [("GET", "/api/v1/orgs/{org}/usage", "orgs:read", _get_usage),
            ("DELETE", "/api/v1/orgs/{org}/machines/{id}/usage", "tokens:admin", _delete_usage)]
