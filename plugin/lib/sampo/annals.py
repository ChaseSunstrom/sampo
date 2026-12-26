"""T-10730: `sampo annals`: everything Sampo has ever recorded, in one catalogue and one local index, mined area by area into
ranked improvements, again after each change (the user, 2026-12-04: "track ALL data sampo has EVER made, and improve
everything from it"). Local files and SQL only: no model, no network.

  catalogue  every place Sampo records to (state, transcripts, git, ops caches): what it holds, its size, how long it is
             kept, and by name each one that cannot be read. An entry of the state root nobody described is listed too.
  ingest     the records (every .jsonl under the state root) and the commits into state/annals.sqlite, each line once.
             The index holds counts and sums a day by kind, name, outcome and model, and each task's events by kind. A
             value is kept when it is one word of at most 60 characters, and any other only as "(text)": no sentence, no
             command, no prompt (a first try that kept a row a record took 920 MB). A file that was rolled or rewritten is
             read from its start, lines up to the last second counted left out; the part rolled off a log (a ledger month,
             logs/events-DATE.jsonl) goes on as the same source. A sensitive project's folder is not read, nor is a row of a
             shared log that names it or comes from one of its sessions: one its marker places there, or one a row read
             so far, or in the same stretch, names with it. Each file with something new gets an equal share of a run's bytes.
  mine       one query an area over the last WINDOW_D days (cost, speed, failures, review, models, steers, use, security,
             flaky, cpu): its top findings with their evidence, kept a run at a time with the commit they were read at,
             so the next run says which are new, up, down, the same or gone.

refresh() is the scheduled pass: ingest, then mine when the trunk moved or the last run is MINE_EVERY_S old."""
import contextlib
import functools
import hashlib
import json
import os
import re
import time

from sampo import core as c

INDEX = "annals.sqlite"
VERSION = "1"  # another version's index is built again
BUDGET = 256 << 20  # bytes of records one ingest reads; the rest is the next one's
WINDOW_D = 14
MINE_EVERY_S = 20 * 3600
PER_AREA = 3
RUNS_KEPT = 60
UNREAD_MIN = 1 << 20  # bytes of one file not read yet before a ranking says so: a live log always has a little
MOVED = 0.1  # a finding whose daily amount changed by less than this share is the same
GIT_S = 60
SIZE_S = 15.0  # seconds the catalogue counts files (a transcript folder can hold tens of thousands)
KEPT = "kept until its writer rolls or removes it"
WHAT = {
    "projects": "a repo's tasks, ledger, research, audits, exams and run records", "events.jsonl": "every hook, tool call and guard block",
    "calls.jsonl": "calls to local and other models", "spend.jsonl": "tokens and cost by feature", "cpu.jsonl": "CPU by hook and verb",
    "costs.jsonl": "CPU and processes by session", "outputs": "full command output behind a summary", "sessions": "session markers",
    "logs": "hook and daemon logs", "bus": "messages between sessions", "lib-sources": "fetched sources of the stack cards",
    "cards": "stack cards", "snapshots": "copies taken before risky steps", "research-cache": "cached lookups",
    "bench": "bench runs", "bench-swe": "SWE bench runs", "models": "the local model registry", "lanes": "lane records",
    "archive": "archived records", "usage-samples.jsonl": "usage samples for pacing", INDEX: "this index",
    "atlas.sqlite": "an earlier try at this index: nothing reads it"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS files (src TEXT PRIMARY KEY, offset INTEGER NOT NULL, last TEXT NOT NULL, upto TEXT NOT NULL,
    ino TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS days (src TEXT, day TEXT, kind TEXT, name TEXT, outcome TEXT, model TEXT, n INTEGER, cost REAL,
    tokens INTEGER, ms REAL, cpu_s REAL, PRIMARY KEY (src, day, kind, name, outcome, model)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS tasks (src TEXT, task TEXT, kind TEXT, n INTEGER, first TEXT, last TEXT, cost REAL, tokens INTEGER,
    PRIMARY KEY (src, task, kind)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS commits (sha TEXT PRIMARY KEY, repo TEXT, at TEXT, task TEXT) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS hushed (session TEXT PRIMARY KEY) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS runs (run INTEGER PRIMARY KEY, at TEXT, head TEXT);
CREATE TABLE IF NOT EXISTS findings (run INTEGER, area TEXT, title TEXT, evidence TEXT, share REAL, amount REAL,
    PRIMARY KEY (run, area, title)) WITHOUT ROWID;
"""


# ---------------------------------------------------------------- the catalogue

def _size(path, end=float("inf")):
    """(files, bytes, [what could not be read], whole) under a path; links are not followed and a denied folder stops
    nothing. whole is False when the clock passed `end` first: what was counted is a lower bound."""
    files, size, denied, stack = 0, 0, [], [path]
    while stack:
        if time.monotonic() > end:
            return files, size, denied, False
        cur = stack.pop()
        try:
            if not os.path.isdir(cur):
                files, size = files + 1, size + os.lstat(cur).st_size
                continue
            with os.scandir(cur) as entries:
                for e in entries:
                    if e.is_dir(follow_symlinks=False):
                        stack.append(e.path)
                    elif not e.is_symlink():
                        files, size = files + 1, size + e.stat(follow_symlinks=False).st_size
        except OSError as e:
            denied.append(f"{cur}: {e.strerror or e}")
    return files, size, denied, True


def _transcript_days(claude):
    try:
        with open(os.path.join(claude, "settings.json"), encoding="utf-8") as f:
            days = json.load(f).get("cleanupPeriodDays")
    except (OSError, ValueError, AttributeError):
        days = None
    return days if type(days) is int and days > 0 else 30  # Claude Code's own default


def _git(repo, *args):
    """git's output, or None when it cannot say."""
    r = c.hardened_git(repo, args, timeout=GIT_S)
    return r.stdout if r.returncode == 0 else None


def catalogue(state, repo=None, claude=None, cache=None, budget=SIZE_S):
    """[{id, path, what, kept, files, bytes, whole, denied, commits (git only)}], every source, the largest first. After
    `budget` seconds of counting files the rest is a lower bound (whole: False), never left out."""
    from sampo import claude as cc
    claude = claude or cc.config_dir()
    cache = cache or os.path.join(os.path.expanduser("~"), ".cache", "claude-ops")
    try:
        names = sorted(os.listdir(state))
        lost = []
    except OSError as e:
        names, lost = [], [f"{state}: {e.strerror or e}"]
    rows = [(f"state/{n}", os.path.join(state, n), WHAT.get(n, "not described yet"), KEPT) for n in names]
    rows += [("transcripts", os.path.join(claude, "projects"), "what was said and done in each session (sampo cost and sampo "
              "steers read it; not in the index)", f"{_transcript_days(claude)} days (Claude Code's cleanupPeriodDays)"),
             ("ops-cache", cache, "smoke runs, page builds and scratch of the operations", "kept: nothing sweeps it")]
    out, end = [], time.monotonic() + budget
    if repo:
        common, count = _git(repo, "rev-parse", "--git-common-dir"), _git(repo, "rev-list", "--count", "HEAD")
        rows.append(("git", os.path.join(repo, (common or ".git").strip()), "commits, branches and their trees", "for ever"))
    for sid, path, what, kept in rows:
        if not os.path.lexists(path) and sid != "git":
            continue
        files, size, denied, whole = _size(path, end)
        row = {"id": sid, "path": path, "what": what, "kept": kept, "files": files, "bytes": size, "whole": whole, "denied": denied}
        if sid == "git":
            row["commits"] = int(count) if count and count.strip().isdigit() else None
            if row["commits"] is None:
                row["denied"] = [f"{repo}: git could not count its commits"]
        out.append(row)
    if lost:
        out.append({"id": "state", "path": state, "what": "the state root", "kept": KEPT, "files": 0, "bytes": 0, "whole": False,
                    "denied": lost})
    return sorted(out, key=lambda r: (-r["bytes"], r["id"]))


# ---------------------------------------------------------------- the index

def _open(path):
    """The index, made when absent. One another version wrote, or a damaged one, is dropped: the records are the truth."""
    import sqlite3
    for last in (False, True):
        con = sqlite3.connect(path, timeout=30)
        try:
            con.executescript(SCHEMA)
            row = con.execute("SELECT value FROM meta WHERE key='version'").fetchone()
            if row is None:
                con.execute("INSERT INTO meta VALUES('version', ?)", (VERSION,))
            if row is None or row[0] == VERSION:
                return con
        except sqlite3.OperationalError:  # locked, or a full disk: no reason to drop it
            con.close()
            raise
        except sqlite3.DatabaseError:
            if last:
                con.close()
                raise
        con.close()
        for tail in c.DB_TAILS:
            if os.path.exists(path + tail):
                os.remove(path + tail)
    raise OSError(f"{path} cannot be made")


_WORD = re.compile(r"[\w.:@/+-]{1,60}")


@functools.lru_cache(maxsize=8192)
def _clean(v):
    return c.redact(v) if _WORD.fullmatch(v) else "(text)"


def _word(v):
    """A value as the index keeps it: one short word, else only that there was a text. '' for none."""
    if isinstance(v, bool):
        return "ok" if v else "fail"
    return _clean(v) if isinstance(v, str) and v else ""


def _num(d, *keys):
    for k in keys:
        v = d.get(k)
        if type(v) in (int, float) and v >= 0:
            return v
    return 0


NAMES = ("verb", "skill", "card", "category", "feature", "test", "tool", "purpose", "use", "trigger")


def _facts(rec, base):
    """(stamp, kind, name, outcome, model, task, cost, tokens, ms, cpu seconds) of one record; None with no stamp."""
    inner = rec.get("data") if isinstance(rec.get("data"), dict) else {}
    d = {**rec, **inner}
    at = next((rec[k] for k in ("ts", "at", "t") if rec.get(k)), None)
    if type(at) in (int, float):
        at = c.iso(at)
    if not isinstance(at, str) or not re.match(r"\d{4}-\d\d-\d\dT", at):
        return None
    ledger = "data" in rec
    kind = _word(rec.get("event") if ledger else rec.get("kind") or rec.get("event")) or base
    name = next((w for k in NAMES if (w := _word(d.get(k)))), "")
    if not name and not ledger and rec.get("kind"):
        name = _word(rec.get("event"))  # a hook's event: its kind says hook_ms
    outcome = next((w for k in ("outcome", "result", "status", "verdict", "ok") if (w := _word(d.get(k)))), "")
    if isinstance(rec.get("avoidable"), bool):  # the steer meter's rows: its root is the name (a local model read the words)
        kind, name, outcome = "steer", _word(rec.get("root")), "avoidable" if rec["avoidable"] else "fine"
    tokens = d.get("tokens")
    if type(tokens) is not int:
        tokens = _num(d, "input_tokens", "input") + _num(d, "output_tokens", "output")
    ms = _num(d, "ms", "elapsed_ms") or 1000 * _num(d, "secs", "seconds")
    cpu = _num(d, "cpu_s") or _num(d, "cpu") / 1000  # a hook's cpu is in ms
    task = d.get("task")
    model = d.get("model") or (rec.get("to") if base == "calls" else None)  # a bus message's "to" is a session
    return (at[:19], kind, name, outcome, _word(model),
            task if isinstance(task, str) and re.fullmatch(r"T-\d+", task) else None,
            _num(d, "usd", "cost", "cost_usd"), max(tokens, 0), ms, cpu)


def _private(folder):
    """Whether a project's records are off limits: a sensitive one, or one whose meta cannot be read."""
    path = os.path.join(folder, "meta.json")
    try:
        with open(path, encoding="utf-8") as f:
            return bool(json.load(f).get("sensitive"))
    except FileNotFoundError:
        return False
    except (OSError, ValueError, AttributeError):
        return True


def record_files(state):
    """[path] of every live record file: .jsonl, no link, no sensitive project. A rolled copy (.jsonl.1) was read while it
    was live."""
    out = []
    for root, dirs, files in os.walk(state):
        keep = []
        for d in sorted(dirs):
            path = os.path.join(root, d)
            if not os.path.islink(path) and not (os.path.basename(root) == "projects" and _private(path)):
                keep.append(d)
        dirs[:] = keep
        out += [path for n in sorted(files) if n.endswith(".jsonl") and n != "vectors.jsonl"  # numbers of a model, no record
                and not os.path.islink(path := os.path.join(root, n))]
    return out


def _live_of(src):
    """The live log that the file `src` was rolled off (a ledger month, a rotated event log), else None."""
    folder, name = os.path.split(src)
    if c.LEDGER_ARCHIVE.fullmatch(name):
        return os.path.join(os.path.dirname(folder), "ledger.jsonl")
    return "events.jsonl" if folder == "logs" and re.fullmatch(r"events-[\d-]+\.jsonl", name) else None


class _Hushed:
    """The private projects and their sessions. The index keeps a digest of each session, so a later pass knows it too."""

    def __init__(self, con, state, private):
        self.con, self.state, self.private, self.seen = con, state, private, {}
        self.names = [json.dumps(n).encode() for n in private]
        self.known = {s for s, in con.execute("SELECT session FROM hushed")} if private else set()

    def has(self, rec):
        """Whether a record is off limits; its session is, from then on."""
        sid = rec.get("session_id") or rec.get("session")
        sid = sid if isinstance(sid, str) else ""
        if rec.get("project") in self.private:
            if sid and not self.seen.get(sid):
                self._add(sid)
            return True
        if sid and sid not in self.seen:
            self.seen[sid] = self._key(sid) in self.known
            if not self.seen[sid] and self._marked(sid) in self.private:
                self._add(sid)
        return bool(sid) and self.seen[sid]

    def scan(self, f, end):
        """Learn the sessions that the lines from here to `end` name with a private project; f is put back."""
        start = f.tell()
        while f.tell() < end and (raw := f.readline()):
            if any(n in raw for n in self.names):
                try:
                    rec = json.loads(raw)
                    if isinstance(rec, dict):
                        self.has(rec)
                except (ValueError, RecursionError, TypeError):
                    continue
        f.seek(start)

    def _key(self, sid):
        return hashlib.sha256(sid.encode("utf-8", "replace")).hexdigest()[:32]

    def _add(self, sid):
        self.seen[sid] = True
        self.known.add(self._key(sid))
        self.con.execute("INSERT OR IGNORE INTO hushed VALUES(?)", (self._key(sid),))

    def _marked(self, sid):
        """The project that state/sessions/<id>.seen ("<pid> <slug>") names; "" with none."""
        try:
            with c.open_regular(os.path.join(self.state, "sessions", os.path.basename(sid) + ".seen")) as f:
                return f.read(300).decode("utf-8", "replace").partition(" ")[2].strip()
        except (OSError, ValueError):  # ValueError: a NUL byte names no file
            return ""


def _read(con, state, path, share, hushed):
    """Count the whole new lines of one file, `share` bytes of them at least while there are more, but none that is
    hushed (_Hushed). (records, bytes, more)."""
    src, base = os.path.relpath(path, state), os.path.basename(path)[:-6]
    live = _live_of(src)
    if live:
        base = os.path.basename(live)[:-6]

    def mark(name):
        return con.execute("SELECT offset, last, upto, ino FROM files WHERE src=?", (name,)).fetchone()
    n, days, tasks = 0, {}, {}
    with c.open_regular(path) as f:
        st = os.fstat(f.fileno())
        size, ino = st.st_size, f"{st.st_dev}:{st.st_ino}"
        row, was = mark(src), mark(live) if live else None
        if row is None and was and was[3] == ino:
            row = was  # the live file itself under its new name: go on where its reading stopped
        offset, last, upto, seen = row or (0, "", "", ino)  # last: the newest stamp counted; upto: counted before, skip up to it
        if size < offset or ino != seen:
            offset, upto = 0, last
        if was and row is not was and (row is None or base == "ledger"):  # a month grows by lines, a rotated log is whole at once
            upto = max(upto, was[1])  # these lines were counted while they were live
        start = offset
        f.seek(offset)
        if hushed.private:
            hushed.scan(f, offset + share)
        while offset - start < share:
            raw = f.readline()
            if not raw.endswith(b"\n"):
                break  # the end, or a line still being written
            offset += len(raw)
            try:
                rec = json.loads(raw)
                if hushed.private and isinstance(rec, dict) and hushed.has(rec):
                    continue
                got = _facts(rec, base) if isinstance(rec, dict) else None
            except (ValueError, OverflowError, RecursionError, TypeError):
                continue
            if got is None or (upto and got[0] <= upto):
                continue
            at, kind, name, outcome, model, task, cost, tokens, ms, cpu = got
            n, last = n + 1, max(last, at)
            row = days.setdefault((live or src, at[:10], kind, name, outcome, model), [0, 0, 0, 0, 0])
            for i, x in enumerate((1, cost, tokens, ms, cpu)):
                row[i] += x
            if task:
                row = tasks.setdefault((live or src, task, kind), [0, 0, 0, at, at])
                for i, x in enumerate((1, cost, tokens)):
                    row[i] += x
                row[3], row[4] = min(row[3], at), max(row[4], at)
    con.executemany("INSERT INTO days VALUES(?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT DO UPDATE SET n=n+excluded.n, cost=cost+excluded.cost, "
                    "tokens=tokens+excluded.tokens, ms=ms+excluded.ms, cpu_s=cpu_s+excluded.cpu_s", [(*k, *v) for k, v in days.items()])
    con.executemany("INSERT INTO tasks(src, task, kind, n, cost, tokens, first, last) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT DO UPDATE SET "
                    "n=n+excluded.n, cost=cost+excluded.cost, tokens=tokens+excluded.tokens, first=min(first, excluded.first), "
                    "last=max(last, excluded.last)", [(*k, *v) for k, v in tasks.items()])
    con.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?,?)", (src, offset, last, upto, ino))
    return n, offset - start, offset - start >= share and offset < size


def _commits(con, repo):
    """The commits of HEAD not in the index yet, each with the task its subject names."""
    key = f"head:{repo}"
    row = con.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
    head = (_git(repo, "rev-parse", "HEAD") or "").strip()
    if not head or (row and row[0] == head):
        return 0
    log = ["log", "--format=%H%x1f%ct%x1f%s", head]
    out = _git(repo, *log, f"^{row[0]}") if row else None
    if out is None:  # the first time, or a history rewritten since: read whole, known commits stay
        out = _git(repo, *log)
    if out is None:
        return 0
    was = con.total_changes
    for line in out.splitlines():
        sha, at, subject = (line.split("\x1f", 2) + ["", ""])[:3]
        if at.isdigit():
            m = re.search(r"\bT-\d+\b", subject)
            con.execute("INSERT OR IGNORE INTO commits VALUES(?,?,?,?)", (sha, repo, c.iso(int(at)), m and m.group(0)))
    n = con.total_changes - was
    con.execute("INSERT OR REPLACE INTO meta VALUES(?,?)", (key, head))
    return n


def _waiting(con, state):
    """[(0 for a rolled log else 1, bytes not read yet, path)], the rolled ones first, then the smallest."""
    at, out = dict(con.execute("SELECT src, offset FROM files")), []
    for path in record_files(state):
        src = os.path.relpath(path, state)
        try:
            size, seen = os.path.getsize(path), at.get(src, 0)
        except OSError:
            continue
        if size != seen:
            out.append((_live_of(src) is None, size - seen if size > seen else size, path))
    return sorted(out)


def _private_projects(state):
    root = os.path.join(state, "projects")
    try:
        return {n for n in os.listdir(root) if _private(os.path.join(root, n))}
    except OSError:
        return set()


def ingest(state, repo=None, budget=BUDGET):
    """Read what is new into the index: {records, commits, bytes, left (files with more to read), index_bytes}."""
    path = os.path.join(state, INDEX)
    con = _open(path)
    try:
        known = {src for src, in con.execute("SELECT src FROM files")}
        waiting, hushed = _waiting(con, state), _Hushed(con, state, _private_projects(state))
        owed = set()  # live logs whose rolled parts are not read yet
        out = {"records": 0, "commits": 0, "bytes": 0, "left": 0}
        # what a small file leaves of its share goes to the big ones behind it
        for i, (_, _, f) in enumerate(waiting):
            src = os.path.relpath(f, state)
            live = _live_of(src)
            if src in owed and src not in known:  # its rolled parts first: later they hold lines counted here already
                out["left"] += 1
                continue
            share = (budget - out["bytes"]) // (len(waiting) - i)
            if share <= 0:
                out["left"] += len(waiting) - i
                break
            try:
                n, size, more = _read(con, state, f, share, hushed)
            except OSError:
                continue
            if live and more:
                owed.add(live)
            con.commit()  # a run cut short keeps the files it finished
            out["records"], out["bytes"], out["left"] = out["records"] + n, out["bytes"] + size, out["left"] + bool(more)
        if repo:
            out["commits"] = _commits(con, repo)
        con.commit()
        return dict(out, index_bytes=os.path.getsize(path))
    finally:
        con.close()


# ---------------------------------------------------------------- the miners

_BAD = ("'fail','failed','error','red','refused','missed','blocked','timeout','denied','escaped','rejected','crash',"
        "'crashed','exception','usage','unread'")
_GOOD = "'ok','pass','passed','green','held','ran','accept','accepted'"
_WHO = "kind || CASE name WHEN '' THEN '' ELSE ' ' || name END"


def _top(con, sql, since, say, **args):
    """Findings from a query of (title, amount, more...) rows, largest first: each with its share of the area's whole."""
    rows = [r for r in con.execute(sql, dict(args, since=since)) if r[1]]
    whole = sum(r[1] for r in rows)
    return [{"title": str(r[0]), "amount": float(r[1]), "share": round(r[1] / whole, 4), "evidence": say(*r)} for r in rows[:PER_AREA]]


def _h(ms):
    return f"{ms / 3.6e6:,.1f} h" if ms >= 3.6e6 else f"{ms / 1000:,.0f} s"


def _areas(con, since):
    """{area: [finding]}. Each query names what to look at first in its area; the numbers are in the evidence, never in
    the title, so the same finding is known again in the next run."""
    top = functools.partial(_top, con)
    return {
        "cost": top(f"SELECT {_WHO} || CASE model WHEN '' THEN '' ELSE ' on ' || model END, sum(cost), sum(n), sum(tokens) FROM days "
                    "WHERE day>=:since GROUP BY 1 ORDER BY 2 DESC", since,
                    lambda t, usd, n, tok: f"${usd:,.2f} in {n:,} records, {tok:,} tokens"),
        "speed": top(f"SELECT {_WHO}, sum(ms), sum(n) FROM days WHERE day>=:since GROUP BY 1 ORDER BY 2 DESC", since,
                     lambda t, ms, n: f"{_h(ms)} in all, {n:,} times {_h(ms / n)}"),
        "failures": top(f"SELECT {_WHO}, sum(CASE WHEN lower(outcome) IN ({_BAD}) THEN n ELSE 0 END) AS bad, sum(n), "
                        f"sum(CASE WHEN lower(outcome) IN ('missed','escaped') THEN n ELSE 0 END) FROM days WHERE day>=:since AND kind NOT "
                        "IN ('steer', 'guard_block') AND model='' GROUP BY 1 ORDER BY bad DESC", since,
                        lambda t, bad, n, esc: f"{bad:,} of {n:,} went wrong" + (f", {esc:,} of them escaped" if esc else "")),
        "review": top("SELECT replace(replace(src, 'projects/', ''), '/ledger.jsonl', '') || ' ' || task, sum(n) FROM tasks WHERE kind='pilot_changes' AND last>=:since GROUP BY src, task HAVING sum(n)>=3 "
                      "ORDER BY 2 DESC", since, lambda t, n: f"its builder was asked for changes {n:,} times"),
        "models": top(f"SELECT model || ' for ' || {_WHO}, sum(CASE WHEN lower(outcome) IN ({_BAD}) THEN n ELSE 0 END) AS bad, sum(n) "
                      "FROM days WHERE day>=:since AND model!='' AND outcome!='' GROUP BY 1 HAVING sum(n)>=20 ORDER BY bad DESC", since,
                      lambda t, bad, n: f"{bad:,} of {n:,} answers were no use ({100 * bad / n:.0f}%)"),
        "steers": top("SELECT name, sum(CASE outcome WHEN 'avoidable' THEN n ELSE 0 END) AS a, (SELECT sum(n) FROM days WHERE kind='steer' "
                      "AND day>=:since) FROM days WHERE kind='steer' AND day>=:since GROUP BY name ORDER BY a DESC", since,
                      lambda t, a, n: f"{a:,} of {n:,} messages the user could have been spared"),
        "use": top(f"SELECT {_WHO}, sum(n) FROM days WHERE day>=:since AND kind IN ('unknown_word','verb_typo','help_call','misses','miss') "
                   "GROUP BY 1 ORDER BY 2 DESC", since, lambda t, n: f"{n:,} times somebody had to look for it or did not find it"),
        "security": top("SELECT name, sum(n) FROM days WHERE day>=:since AND kind IN ('guard_block','guard_false_refusal') GROUP BY 1 "
                        "ORDER BY 2 DESC", since, lambda t, n: f"{n:,} commands refused by this rule"),
        "flaky": top(f"SELECT {_WHO}, min(sum(CASE WHEN lower(outcome) IN ({_BAD}) THEN n ELSE 0 END), "
                     f"sum(CASE WHEN lower(outcome) IN ({_GOOD}) THEN n ELSE 0 END)) AS both, sum(n) FROM days WHERE day>=:since "
                     "AND (kind LIKE '%test%' OR kind LIKE '%check%' OR kind LIKE '%verif%') GROUP BY 1 ORDER BY both DESC", since,
                     lambda t, both, n: f"went both ways: {both:,} of the rarer result in {n:,} runs"),
        "cpu": top(f"SELECT {_WHO}, sum(cpu_s), sum(n) FROM days WHERE day>=:since GROUP BY 1 ORDER BY 2 DESC", since,
                   lambda t, s, n: f"{s / 3600:,.1f} CPU hours in {n:,} records"),
    }


AREAS = ("cost", "speed", "failures", "review", "models", "steers", "use", "security", "flaky", "cpu")


def mine(state, repo=None, now=None):
    """Mine every area and keep the run: {run, head, unread: {files, bytes} (what a full index would still take in), found: [{area, title, evidence, share, amount, moved, was}], gone: [{area,
    title}]}, each area's first finding before any second one. moved: new, up, down or same against the run before."""
    now = time.time() if now is None else now
    head = ((_git(repo, "rev-parse", "HEAD") or "").strip() if repo else "")[:12]
    con = _open(os.path.join(state, INDEX))
    try:
        rest = [n for _, n, _ in _waiting(con, state) if n >= UNREAD_MIN]
        areas = _areas(con, c.iso(now - WINDOW_D * 86400)[:10])
        last = con.execute("SELECT max(run) FROM runs").fetchone()[0] or 0
        old = {(a, t): x for a, t, x in con.execute("SELECT area, title, amount FROM findings WHERE run=?", (last,))}
        found = [dict(f, area=a, rank=i) for a in AREAS for i, f in enumerate(areas[a])]
        found.sort(key=lambda f: (f["rank"], -f["share"], f["area"]))
        for f in found:
            f.pop("rank")
            f["was"] = was = old.pop((f["area"], f["title"]), None)
            f["moved"] = ("new" if was is None else "same" if abs(f["amount"] - was) <= MOVED * max(was, f["amount"])
                          else "up" if f["amount"] > was else "down")
        run = last + 1
        con.execute("INSERT INTO runs VALUES(?,?,?)", (run, c.iso(now), head))
        con.executemany("INSERT INTO findings VALUES(?,?,?,?,?,?)",
                        [(run, f["area"], f["title"], f["evidence"], f["share"], f["amount"]) for f in found])
        for table in ("runs", "findings"):
            con.execute(f"DELETE FROM {table} WHERE run<=?", (run - RUNS_KEPT,))
        con.commit()
        return {"run": run, "head": head, "unread": {"files": len(rest), "bytes": sum(rest)}, "found": found, "gone": [{"area": a, "title": t} for a, t in old]}
    finally:
        con.close()


def refresh(p, now=None, budget=BUDGET):
    """The scheduled pass (night.tick): read what is new, and mine once the trunk moved or MINE_EVERY_S passed. None while
    another pass runs; else ingest's counts, with "mined" when it mined."""
    now = time.time() if now is None else now
    state, main = c.state_dir(), c.main_worktree(p.root) or p.root
    hold = c.lock_hold(os.path.join(state, INDEX + ".lock"), blocking=False)
    if not hold:
        return None
    with hold:
        out = ingest(state, main, budget)
        if out["left"]:
            return out  # a half-read history would rank half the facts
        con = _open(os.path.join(state, INDEX))
        try:
            row = con.execute("SELECT at, head FROM runs ORDER BY run DESC LIMIT 1").fetchone()
        finally:
            con.close()
        at = c.parse_ts(row[0]) if row else None
        head = (_git(main, "rev-parse", "HEAD") or "").strip()[:12]
        if at is None or (row[1] != head and now - at.timestamp() >= 3600) or now - at.timestamp() >= MINE_EVERY_S:
            out["mined"] = mine(state, main, now)
        return out


# ---------------------------------------------------------------- the verb

def _bytes(n):
    for unit in c.BYTE_UNITS:
        if n < 1000 or unit == "GB":
            return f"{n:.0f} {unit}" if n >= 100 or unit == "B" else f"{n:.1f} {unit}"
        n /= 1000


def render_catalogue(rows, top=25):
    part = sum(not r["whole"] for r in rows)
    lines = [f"{'At least ' if part else ''}{_bytes(sum(r['bytes'] for r in rows))} in {len(rows)} sources:"]
    for r in rows[:top]:
        more = f", {r['commits']:,} commits" if r.get("commits") is not None else ""
        lines.append(f"  {r['id']} · {'' if r['whole'] else 'at least '}{_bytes(r['bytes'])}, {r['files']:,} files{more} · {r['what']} · {r['kept']}")
    if len(rows) > top:
        lines.append(f"  and {len(rows) - top} smaller ones (--json lists all)")
    denied = [x for r in rows for x in r["denied"]]
    if denied:
        lines.append(f"{len(denied)} cannot be read:")
        lines += [f"  {c.plain(x)}" for x in denied[:20]]
    return "\n".join(lines)


def render_mined(got):
    if not got["found"]:
        return "Nothing to rank: the index holds no records of the last two weeks (sampo annals --ingest reads them)."
    rest = got["unread"]
    lines = [f"Not the whole picture: {rest['files']} file(s) hold {_bytes(rest['bytes'])} not read yet, the newest records "
             "among them (sampo annals --ingest reads on)."] if rest["files"] else []
    lines += [f"What {WINDOW_D} days of records say to improve first (run {got['run']}, at {got['head'] or 'no commit'}):"]
    for f in got["found"]:
        lines.append(f"  {f['area']} · {f['title']} · {f['evidence']}, {100 * f['share']:.0f}% of its area · {f['moved']}")
    if got["gone"]:
        lines.append("Gone since the last run: " + c.joinmore([f"{x['area']} {x['title']}" for x in got["gone"]], 10, "; "))
    return "\n".join(lines)


def cmd_annals(args):
    """`sampo annals`: the catalogue; --ingest reads what is new into the index; --mine ranks what to improve."""
    from sampo import cli
    p = cli.resolve(args)
    state, main = c.state_dir(), c.main_worktree(p.root) or p.root
    data, text = {}, []
    with c.lock_hold(os.path.join(state, INDEX + ".lock")) or contextlib.nullcontext():  # the timer's pass counts the same lines
        if getattr(args, "ingest", False):
            data["ingest"] = got = ingest(state, main)
            text.append(f"Read {got['records']:,} new records and {got['commits']:,} commits ({_bytes(got['bytes'])}); the index is "
                        f"{_bytes(got['index_bytes'])}" + (f"; {got['left']} file(s) have more: run it again" if got["left"] else ""))
        if getattr(args, "mine", False):
            data["mined"] = got = mine(state, main)
            text.append(render_mined(got))
    if not data:
        data["sources"] = catalogue(state, main)
        text.append(render_catalogue(data["sources"]))
    cli.out(args, data, "\n".join(text))
    return 0
