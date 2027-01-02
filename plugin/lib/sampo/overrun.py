"""T-10624: Sampo's own detached jobs are watched for overrunning. On 2026-12-03 the post-merge verify runner (ppid 1) had
run 7 h and its full suite 3.5 h, with 784 records pending and the newest green on 2026-11-21: nothing looked at a job
Sampo started itself, so the user asked why it was not fixed automatically, quicker.

tick(p) runs from the `sampo run` loop and from selfcheck's live checks (the hook path). It reads the running-jobs journal
(running/*.json: the registry rows `recover.registered` writes, with the job's start ticks, and the journal of `ship`),
the post-merge records' folder and the ledger's job_done rows, never a test run and no subprocess on the quiet path. A
watched job (lane land, lane train, lane verify, check, ship) past FACTOR x its typical (the median of its last HISTORY
runs of MIN_RUN_S or more in HISTORY_DAYS days; none under MIN_ROWS rows) and OVER_S over it is stopped by pid AND start
ticks (never a reused pid, this process or one above it) once it stands still, a verify queue whose oldest pending record
is QUEUE_S old with no green pm_done in that time is named and, once its runner has not moved for STALL_S (a record judged, a new one taken,
CPU its process tree used (T-16041), or a ship's yield sum growing: a wait of up to ship_life is progress), its runner stopped (typical or not). A runner that
moves is progress and is left alone, killable or not; unwatched time (a tick gap past GAP_S: a suspend, a clock jump) adds
no stall (T-10744). Each stop logs a `job_overrun` row, files
one urgent FIX (a repeat of the kind joins it, the third stop of a day only raises it) and shows in the drive's Next line
(selfcheck.overrun_line).
T-15144: on 2026-12-22 this watch ended another project's release gate at 70 min (typical 23) that had waited 18 min for a
lock and was still working, and a grandchild lived on with the lock. So a job past its limit is stopped only after
PROGRESS_S without progress (its output file changed, or its process tree used CPU: _look). Waits it was seen in (_waiting)
don't count toward the limit, and a machine busier than its typical run's raises it (_slower). A job that keeps moving is
named, with the command that stops it, and the second time (SAY_S on) it is on the kind's FIX; one that stands still for
STALL_S is stopped. A wait (a file lock, a queue slot) is no hang: it is stopped only past WAIT_S of waiting, and its line
says what it waited for. A stop ends the whole tree (_end) but for the ship and the detached helpers of a
land (_apart). A host without /proc shows none of this: there a job past its limit is stopped at once.
A `sampo run` or `sampo night` is open-ended by design and never stopped."""
import contextlib
import json
import os
import signal
import time

from sampo import core as c
from sampo import killsafe

FACTOR, OVER_S = 3, 600  # past FACTOR x typical, and this many seconds over it (slow_jobs' 1.5x and 60 s are for a nudge)
HISTORY, HISTORY_DAYS, MIN_ROWS, MIN_RUN_S = 20, 7, 3, 60  # a run under MIN_RUN_S is a no-op pass, not what a job takes
QUEUE_S = 24 * 3600  # the oldest pending record's wait, and the green a verify queue must show within
STALL_S = 4 * 3600  # T-10744: a verify runner whose record and settled count hold this long is stalled; a unit ran 3.5 h
WAIT_S = 2 * STALL_S  # T-15144: a wait (a file lock, a queue slot) is no hang; it ends its job only past this much waiting
PROGRESS_S = 600  # T-15144: a job past its limit is stopped once this long passed without a sign of progress
MOVE_SHARE, MOVE_S = 0.02, 1.0  # CPU its tree must use to have moved: this share of the time since the last sign, 1 s at least
GAP_S = 3600  # A longer gap breaks continuous observation.
GRACE_S = 60  # a job asked to stop (SIGTERM) that still runs this long later is killed
COOLDOWN_S = 3600  # a verify queue is named and its runner stopped once in this time: a respawned runner is no loop
TYP_TTL_S, QUEUE_SCAN_S = 600, 60  # the typicals read from the ledger, and the records' folder, are re-read this often
SAY_S = 6 * 3600  # a stop shows in the Next line this long
DAY_S, KEEP_STOPS = 24 * 3600, 50
WATCHED = ("lane land", "lane train", "lane verify", "check")  # recover.registered's labels a tick stops (+ journal ship)
JOURNALED = {"land": "lane land", "train": "lane train", "ship": "ship"}  # the journal kinds a tick stops, by job kind
QUEUE = "verify queue"
CARRIED = ("said", "named", "line", "waited")  # what a watch keeps of a job when it starts to count anew


def _path(p):
    return os.path.join(p.dir, "overrun.json")


def _load(p):
    try:
        with open(_path(p), encoding="utf-8") as f:
            raw = f.read()
        st = json.loads(raw)
        return (st if isinstance(st, dict) else {}), raw
    except (OSError, ValueError):
        return {}, ""


def _save(p, st, raw):
    text = json.dumps(st, sort_keys=True)
    if text != raw:
        with contextlib.suppress(OSError):
            c.write_atomic(_path(p), text, durable=False)


def _dur(s):
    return f"{s / 3600:.1f} h" if s >= 5400 else f"{max(1, round(s / 60))} min"


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            e = json.load(f)
    except (OSError, ValueError):
        return None
    return e if isinstance(e, dict) else None


def _num(x):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _plain_pid(x):
    return isinstance(x, int) and not isinstance(x, bool) and x > 1


# ---------------------------------------------------------------- what runs

def jobs(p, now, over=OVER_S):
    """The watched jobs that began more than `over` s ago: [{kind, pid, ticks, start, cwd, id, log}], read from the journal's
    own files (registry rows with start ticks, journal records of a ship, land or train), one per pid. A row with no start
    ticks (a hand-registered job, an older Sampo's) is none: it would be signalled by its pid alone."""
    from sampo import recover
    d, boot, out = recover._dir(p), recover.boot(), {}
    try:
        names = sorted(os.listdir(d))
    except OSError:
        return []
    for n in names:
        if not n.endswith(".json"):
            continue
        e = _read(os.path.join(d, n))
        if not e or (boot and e.get("boot") and e["boot"] != boot) or e.get("end"):
            continue
        pid, ticks, start = e.get("pid"), e.get("ticks"), _num(e.get("start"))
        if not _plain_pid(pid) or not isinstance(ticks, int) or isinstance(ticks, bool) or ticks <= 0 or start is None:
            continue
        if e.get("kind") == "manual":
            label = str(e.get("name") or "")[6:] if str(e.get("name") or "").startswith("sampo ") else None
            kind = label if label in WATCHED else None
        else:
            kind = JOURNALED.get(e.get("kind"))
        if kind and now - start > over:
            row = out.setdefault(pid, {"kind": kind, "pid": pid, "ticks": ticks, "start": start, "cwd": e.get("cwd"),
                                       "id": None, "log": None})
            row["log"] = row["log"] or e.get("log")
            if e.get("kind") == "manual":  # a land has a journal record too: only its registry row holds an id
                row["id"] = e.get("id")
    return list(out.values())


GATES = {"check": "check_run", "ship": "ship_test"}  # the gates' own rows that count as a run of the kind, with its job_done


def typicals(p, st, now, kinds):
    """{kind: the median seconds of its last HISTORY good runs of MIN_RUN_S or more, None under MIN_ROWS} for these kinds:
    their job_done rows, and for `check` and `ship` the gates' own check_run and ship_test rows. One ledger read (indexed
    by event, only the events these kinds need), each kind's answer kept TYP_TTL_S in the state, with the median load per
    CPU its gates' rows recorded (for _slower)."""
    cache = st.setdefault("typ", {})
    if not isinstance(cache, dict):
        cache = st["typ"] = {}
    fresh = lambda k: isinstance(cache.get(k), list) and 0 <= now - (_num(cache[k][0]) or 0) < TYP_TTL_S
    stale = [k for k in kinds if not fresh(k)]
    if stale:
        from sampo import selfcheck
        events = ["job_done"] + [GATES[k] for k in stale if k in GATES]
        runs, loads = {k: [] for k in stale}, {k: [] for k in stale}
        for e in c.ledger_events(p, events, since=c.iso(now - HISTORY_DAYS * 86400)):
            d = e.get("data") or {}
            if e["event"] == "job_done":
                kind, s = d.get("kind"), (d.get("s") if d.get("ok") else None)
            else:
                kind, s = next(k for k, v in GATES.items() if v == e["event"]), selfcheck._secs(e)
            if kind in runs and _num(s) and s >= MIN_RUN_S:
                runs[kind].append(s)
                if _num(d.get("load")) is not None:
                    loads[kind].append(d["load"])
        for k, r in runs.items():
            last, busy = sorted(r[-HISTORY:]), sorted(loads[k][-HISTORY:])
            cache[k] = [now, last[len(last) // 2] if len(r) >= MIN_ROWS else None, busy[len(busy) // 2] if busy else None]
    return {k: cache[k][1] for k in kinds}


def _slower(st, kind):
    """T-15144: how much longer than its typical a run may take now: the machine's load per CPU over the median load its
    typical runs recorded, each at least 1; from 1 to FACTOR. 1 for a kind whose rows carry no load."""
    row, host = (st.get("typ") or {}).get(kind) or [], c.host_load()
    base = _num(row[2]) if len(row) > 2 else None
    if base is None or not host or not host[1]:
        return 1.0
    return min(FACTOR, max(1.0, max(1.0, host[0] / host[1]) / max(1.0, base)))


def queue(p, st, now, *, confirm=False):
    """Rescan a changed records folder at most every QUEUE_SCAN_S. Always read it before a stop.
    Returns {n pending or running, oldest pending landing, sha of a running one, its pid, the oldest's sha,
    settled: the records already judged (any other state), yielded: the seconds the waiting units have yielded to ships
    (ship_yield's sum on their records, T-4718/T-7665)}."""
    d = os.path.join(p.dir, "postmerge")
    try:
        m = os.stat(d).st_mtime_ns
    except OSError:
        return {"n": 0}
    pm = st.get("pm")
    if not confirm and isinstance(pm, dict):
        # Directory timestamps can repeat across two atomic replacements. Neither a matching
        # timestamp nor the scan throttle can stand in for evidence of a stall before signalling.
        if pm.get("m") == m or 0 <= now - (_num(pm.get("scan")) or 0) < QUEUE_SCAN_S:
            return pm
    n, oldest, sha, rpid, first, settled, yielded = 0, None, None, None, None, 0, 0.0
    for e in os.scandir(d):
        if e.name.startswith(".") or not e.name.endswith(".json"):
            continue
        r = _read(e.path)
        if not r:
            continue
        if r.get("state") not in ("pending", "running"):
            settled += 1
            continue
        yv = _num(r.get("yielded"))
        if yv:
            yielded += yv
        n += 1
        at = c.parse_ts(r.get("at"))
        at = at.timestamp() if at else None
        if at is not None and (oldest is None or at < oldest):
            oldest, first = at, str(r.get("sha") or "")[:12]
        if r.get("state") == "running":
            sha, rpid = str(r.get("sha") or "")[:12], r.get("pid")
    st["pm"] = {"m": m, "scan": now, "n": n, "oldest": oldest, "sha": sha, "pid": rpid, "first": first,
                "settled": settled, "yielded": round(yielded, 3)}
    return st["pm"]


def _stalled(st, pm, now, run):
    """T-10744: True when the verify runner has not moved for STALL_S: its running record, its process, the count of
    settled records and the ships' yield sum are as they were when first seen. A runner that settles or moves on is
    making progress, however old the queue is (the 2026-12-10 case: 1228 pending, a new runner verifying a different
    record each cycle, killed every hour anyway); one waiting out a ship (its yield sum growing, a wait of up to
    ship_life) is waiting, not hung (T-6169). T-16041: and one whose process tree used CPU since the last look works, as any
    other job's does (_look): a full suite on trunk's HEAD runs for hours with no record of its own, and two were thrown
    away for it on 2027-01-01. Keeps `queue_seen`: the key, the time of the last look under it, the stall watched so far, and
    the time and the tree's CPU its use is counted from: the last sign of work, or PROGRESS_S ago at most, so that an idle
    stretch raises no bar for what comes after it. It looks once in QUEUE_SCAN_S. Missing observations, an entry with no CPU in
    it and a replacement claim reset the window. Pending records
    have no pid and even a running record can still describe the previous worker."""
    key = [*run, pm.get("sha"), pm.get("pid"), pm.get("settled"), pm.get("yielded")]
    seen = st.get("queue_seen")
    if isinstance(seen, dict) and seen.get("key") == key and None not in (_num(seen.get("last")), _num(seen.get("cpu")), _num(seen.get("stall"))) \
            and 0 <= now - seen["last"] < QUEUE_SCAN_S:
        return STALL_S <= seen["stall"]
    table = _procs()
    cpu = sum(table[x][5] for x in _tree(table, {run[0]: run[1]})) / os.sysconf("SC_CLK_TCK")
    new = {"key": key, "last": now, "moved": now, "cpu": cpu, "stall": 0}
    if isinstance(seen, dict) and seen.get("key") == key:
        last, moved, base, stall = (_num(seen.get(k)) for k in ("last", "moved", "cpu", "stall"))
        if None not in (last, moved, base, stall) and 0 <= stall <= STALL_S and 0 <= now - last <= GAP_S \
                and cpu - base < max(MOVE_S, MOVE_SHARE * (now - moved)):
            new["stall"] = min(STALL_S, stall + now - last)
            if now - moved < PROGRESS_S:  # a process that left the tree took its CPU along: counted from what is left
                new.update(moved=moved, cpu=min(base, cpu))
    st["queue_seen"] = new
    return new["stall"] >= STALL_S


def _runner(p):
    """The verify runner's (pid, ticks) from the claim file, or None."""
    g = _read(os.path.join(p.dir, "postmerge", ".runner")) or {}
    pid, ticks = g.get("pid"), g.get("ticks")
    return (pid, ticks) if _plain_pid(pid) and type(ticks) is int and ticks > 0 else None


def _green_lately(p, now):
    return any((e.get("data") or {}).get("outcome") == "green"
               for e in c.ledger_events(p, ["pm_done"], since=c.iso(now - QUEUE_S)))


def _queue_due(st, pm, now):
    return bool(pm.get("n") and pm.get("oldest") and now - pm["oldest"] > QUEUE_S
                and now - (_num(st.get("queue_at")) or 0) >= COOLDOWN_S
                and now - (_num(st.get("queue_look")) or 0) >= QUEUE_SCAN_S)  # T-10744: a moving runner is looked at once a minute


def _suspended(pid, ticks):
    """A stopped process is not spending its runtime budget. Match its start before trusting procfs."""
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            fields = f.read().rsplit(b")", 1)[1].split()
        return fields[0] in (b"T", b"t") and int(fields[19]) == ticks
    except (OSError, ValueError, IndexError):
        return False


def _resumes(p, now):
    """Start one fresh watchdog interval after an explicit maintenance resume on this boot."""
    from sampo import recover
    record = _read(os.path.join(p.dir, "watch-resume.json")) or {}
    jobs, at = record.get("jobs"), _num(record.get("at"))
    if (not isinstance(jobs, list) or not at or not 0 < at <= now
            or not record.get("boot") or record["boot"] != recover.boot()):
        return {}
    earlier = record.get("earlier", {})
    if not isinstance(earlier, dict):
        return {}
    windows = {}
    for job in jobs:
        if isinstance(job, list) and len(job) == 2 and _plain_pid(job[0]) and type(job[1]) is int and job[1] > 0:
            started = _num(earlier.get(f"{job[0]}:{job[1]}", at))
            if started is not None and 0 < started <= at:
                windows[tuple(job)] = started
    return windows


def _ours(pid, ticks, ancestors):
    """Whether this is the process the record named, and not this one or one above it (a tick that ran inside the job
    it stops would end itself)."""
    return pid != os.getpid() and pid not in ancestors and c.same_process(pid, ticks) and not _suspended(pid, ticks)


# ---------------------------------------------------------------- whether a job moves (T-15144)

def _procs():
    """{pid: (parent, group, session, start ticks, state, CPU ticks of it and the children it reaped)} of every process,
    from one pass over /proc; {} where there is none."""
    out = {}
    with contextlib.suppress(OSError):
        for d in os.listdir("/proc"):
            if d.isdigit():
                with contextlib.suppress(OSError, IndexError, ValueError):  # it ended between the listing and the read
                    with open(f"/proc/{d}/stat", "rb") as f:
                        r = f.read().rsplit(b")", 1)[1].split()
                    out[int(d)] = (int(r[1]), int(r[2]), int(r[3]), int(r[19]), r[0], sum(map(int, r[11:15])))
    return out


def _tree(table, roots, leave=()):
    """The pids of {pid: start ticks} and of all below them, parents first: children, and what is left in a group or a
    session one of them leads or led (an orphan's parent is init). A reused pid leads nowhere; `leave` is not entered."""
    below = {}
    for pid, r in table.items():
        for lead in {r[0], r[1], r[2]} - {pid}:
            below.setdefault(lead, []).append(pid)
    out, seen = [], set(leave)
    todo = [x for x, ticks in roots.items() if x not in seen and (x not in table or table[x][3] == ticks)]
    seen.update(todo)
    for x in todo:  # it grows while it is read
        if x in table:
            out.append(x)
        new = [k for k in below.get(x, ()) if k not in seen]
        seen.update(new)
        todo += new
    return out


def _waiting():
    """The pids that wait now: blocked on a file lock (/proc/locks marks a waiter "->"), in the queue for a test slot or
    the suite lock, whose markers name the run.py that waits (tests/run.py, _mark), or in one of Sampo's own polled waits
    (core.proc_note: another ship, land or check, a lane check's turn, a lock, the machine's load)."""
    out = c.proc_notes("waits")
    with contextlib.suppress(OSError, ValueError, IndexError):
        with open("/proc/locks", encoding="utf-8") as f:
            for parts in map(str.split, f):
                if "->" in parts:
                    out.add(int(parts[parts.index("->") + 4]))  # "1: -> FLOCK ADVISORY WRITE <pid> <dev:dev:inode> 0 EOF"
    uid = os.getuid()
    for base in {os.environ.get("XDG_RUNTIME_DIR"), f"/run/user/{uid}", c.gettempdir()} - {None, ""}:
        with contextlib.suppress(OSError):
            for n in os.listdir(os.path.join(base, f"sampo-slots-{uid}")):
                kind, _, rest = n.partition("-")
                if kind in ("wait", "prio", "suite") and rest.partition("-")[0].isdigit():
                    out.add(int(rest.partition("-")[0]))
    return out


def _output(path):
    """The size and time of the job's output file, or None."""
    try:
        s = os.stat(path)
        return [s.st_size, s.st_mtime_ns]
    except (OSError, TypeError, ValueError):
        return None


def _watched(w, now):
    """Whether _look can go on from this watch entry (a hand-edited one, or a clock set back, starts over)."""
    return (isinstance(w, dict) and all(_num(w.get(k)) is not None for k in ("at", "since", "cpu", "idle", "still", "waited"))
            and w["since"] <= w["at"] <= now)


def _look(w, j, now, table, waiters):
    """One look at a job's progress: its watch entry brought up to `now`, or None when the table does not hold the job.
    It moved when its output file changed or its tree used MOVE_SHARE of a CPU since the last sign (a loop that only polls
    uses less). still: how long it did not move; idle: the part of that it was not waiting; waited: how long it was seen
    to wait, in all. One look adds half of PROGRESS_S at most to idle and still, so after a suspend a job gets time to run.
    After a gap over GAP_S, or a tick that found the job suspended (held), the look starts over: what the job did is not
    measured against the hold. Only what was waited and said stays."""
    if j["pid"] not in table or table[j["pid"]][3] != j["ticks"]:
        return None
    tree = _tree(table, {j["pid"]: j["ticks"]})
    cpu, out = sum(table[x][5] for x in tree) / os.sysconf("SC_CLK_TCK"), _output(j.get("log"))
    blocked = not waiters.isdisjoint(tree)
    new = {"at": now, "since": now, "cpu": cpu, "out": out, "blocked": blocked, "idle": 0, "still": 0, "waited": 0,
           "moved": None}
    if not _watched(w, now):
        return new
    if w.get("held") or now - w["at"] > GAP_S:
        return {**new, **{k: w[k] for k in CARRIED if k in w}}
    dt, used = now - w["at"], cpu - w["cpu"]
    if out != w.get("out") or used < 0 or used >= max(MOVE_S, MOVE_SHARE * (now - w["since"])):  # under 0: a part of it ended
        w.update(since=now, cpu=cpu, out=out, idle=0, still=0, moved=now)
    else:
        step = min(dt, PROGRESS_S / 2)
        if blocked and w.get("blocked"):  # T-15144: a wait is no hang: it counts toward WAIT_S, not STALL_S
            w["waited"] += dt
        else:
            w["still"] += step
            w["idle"] += step
        if now - w["since"] >= PROGRESS_S / 2:  # a job that starts to work again is measured from about then
            w.update(since=now, cpu=cpu)
    w.update(at=now, blocked=blocked)
    return w


# ---------------------------------------------------------------- what a stop does

def _sha(p, st, cwd, pid):
    """The commit the job was on: the running post-merge record's, else the HEAD of its working folder (a stop is rare:
    this is the one subprocess, never on the quiet path)."""
    pm = st.get("pm") or {}
    if pid and pm.get("pid") == pid and pm.get("sha"):
        return pm["sha"]
    import subprocess
    here = cwd if isinstance(cwd, str) and os.path.isdir(cwd) else p.root
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=here, capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        out = ""
    return out[:12] or "unknown"


def _running(pid):
    """T-14564: the command the job was in when it was stopped: the leaf of pid's newest-child chain, read from /proc
    before the signal lands, so the next overrun row says what it waited on. "" when nothing can be read."""
    kids = {}
    for child, r in _procs().items():
        kids.setdefault(r[0], []).append(child)
    cur, seen = pid, {pid}
    while kids.get(cur) and max(kids[cur]) not in seen:
        cur = max(kids[cur])
        seen.add(cur)
    try:  # a job that exec'd its command has no child: its own command line is the phase
        with open(f"/proc/{cur}/cmdline", "rb") as f:
            return f.read().replace(b"\0", b" ").decode("utf-8", "replace").strip()
    except OSError:
        return ""


def _signal(pid, sig):
    """The signal to the process and, when it leads a group of its own, the group (its test runs); never our own group.
    All that a host without /proc can do."""
    with contextlib.suppress(OSError):
        killsafe.kill_other(pid, sig)
    with contextlib.suppress(OSError):
        if os.getpgid(pid) == pid and pid != os.getpgrp():
            killsafe.killpg_other(pid, sig)


def _apart(p):
    """{pid: whether what runs it is spared too} of the processes that a stop of a job above them leaves alone. False: a
    detached helper, whose starter never waits on it (core.reap_later notes each one as it starts: a land's ship, verify
    runner, pilot sweep, failure scan). True: the land ship's marker, and the running jobs with a watch or an owner of
    their own (a ship, a verify runner, a run, a job registered by hand): the wrapper between such a job and the one that
    is stopped would end it on SIGTERM, and setpriv does when the wrapper dies."""
    from sampo import recover, train
    out, d = dict.fromkeys(c.proc_notes("detached"), False), recover._dir(p)
    with contextlib.suppress(Exception):
        out[train._ship_alive(p)["pid"]] = True
    with contextlib.suppress(OSError):
        for n in os.listdir(d):
            e = _read(os.path.join(d, n)) if n.endswith(".json") else None
            if not e or e.get("end") or not _plain_pid(e.get("pid")) or not c.same_process(e["pid"], e.get("ticks") or 0):
                continue
            name = str(e.get("name") or "")
            if (name == "sampo lane verify" or not name.startswith("sampo ") if e.get("kind") == "manual"
                    else e.get("kind") not in ("land", "train")):
                out[e["pid"]] = True
    return out


def _end(roots, sig, leave=()):
    """T-15144: the signal to these processes ([[pid, start ticks]]) and to all below them, whatever session each is in,
    parents first: SIGTERM ends a `sampo check` at once, and its gates run in sessions of their own. A group gets one
    signal when all of it is in the tree, which also reaches a child forked meanwhile; the next pass finds the others by
    their session. Never this process, one above it, or `leave` (_apart) and what those started. Returns the
    [pid, start ticks] it went through."""
    done, first = {}, dict(roots)
    for _ in range(3):
        table = _procs()
        out, cur = set(leave) - set(first), os.getpid()
        while cur in table:
            out.add(cur)
            cur = table[cur][0]
        for spared in [x for x in out if x in leave and leave[x]]:
            chain, cur = [], spared
            while cur in table and cur not in first and cur not in chain:
                chain.append(cur)
                cur = table[cur][0]
            out.update(chain if cur in first else ())
        tree = [x for x in _tree(table, {**first, **done}, out) if x not in done]
        if not tree:
            break
        inside, members = {*tree, *done}, {}
        for pid, r in table.items():
            members.setdefault(r[1], []).append(pid)
        whole = {x for x in tree if table[x][1] == x and table[x][4] != b"Z" and inside.issuperset(members[x])}
        for x in tree:
            done[x] = ticks = table[x][3]
            if c.proc_ticks(x) != ticks:  # it ended meanwhile (or is a zombie): what was in its group is signalled singly
                whole.discard(x)
            elif x in whole or table[x][1] not in whole:
                with contextlib.suppress(OSError):
                    (killsafe.killpg_other if x in whole else killsafe.kill_other)(x, sig)
    if not done and not table:  # no /proc
        for pid, ticks in roots:
            _signal(pid, sig)
            done[pid] = ticks
    return [[pid, ticks] for pid, ticks in done.items()]


def _finish_terms(st, now, ancestors, leave=()):
    """What still runs GRACE_S later of a job asked to stop, its leader or any of its tree, is killed (once); a job of
    which nothing runs is forgotten."""
    trees = st.get("tree") if isinstance(st.get("tree"), dict) else {}
    for key, t in list(st.get("term", {}).items()):
        pid, _, ticks = key.partition(":")
        if not (pid.isdigit() and ticks.isdigit()) or not _num(t):  # a hand-edited state: forgotten, never a crash
            del st["term"][key]
            continue
        rows = trees.get(key) if isinstance(trees.get(key), list) else []
        rows = [r for r in rows if isinstance(r, list) and len(r) == 2 and _plain_pid(r[0]) and type(r[1]) is int and r[1] > 0]
        left = [r for r in rows or [[int(pid), int(ticks)]] if c.same_process(*r)]
        if now - t > DAY_S or not left:
            del st["term"][key]
        elif now - t >= GRACE_S and not st.get("killed", {}).get(key):
            left = [r for r in left if _ours(*r, ancestors)]
            if left:
                _end(left, signal.SIGKILL, leave)
                st.setdefault("killed", {})[key] = now
    for kept in ("killed", "tree"):
        if st.get(kept):
            st[kept] = {k: v for k, v in dict(st[kept]).items() if k in st.get("term", {})}


def _file(p, kind, line, text, n):
    """The task this stop is on: one urgent FIX per kind (keyed by its first line), a repeat joins it, the third stop of
    a day only raises it. Its id, or None (a filing that fails never un-stops the job)."""
    from sampo import cli, eco
    key = f"Overrun: {kind}"
    try:
        b, new = eco.capture_once(p, text, "FIX", "self", key=key, trigger="overrun", open_only=True)

        def mark(x):
            x.meta.update(priority="urgent")
            if not new:
                x.append_log(f"raised: reported {n} times in a day, again: {line}" if n >= 3 else f"again: {line}")
        cli.mutate(p, b.id, mark, "overrun_filed" if new else "overrun_again", data={"kind": kind, "n": n})
        return b.id
    except Exception:  # noqa: BLE001 — the stop and its ledger row stand; the Next line still says it
        return None


def _ask(p, st, now, pid, ticks):
    """SIGTERM to the job's tree, noted in the state: a tick GRACE_S later kills what is left of it (_finish_terms)."""
    key = f"{pid}:{ticks}"
    st.setdefault("tree", {})[key] = _end([[pid, ticks]], signal.SIGTERM, _apart(p))
    st.setdefault("term", {})[key] = now


def _stop(p, st, now, kind, pid, ticks, ran, typ, why, cwd, jid=None, *, queue_age=None, observed_stall=None):
    stopped = bool(pid)
    running = _running(pid) if stopped else ""  # T-14564: read before the signal, so the row names the phase it sat in
    if stopped:
        _ask(p, st, now, pid, ticks)
        if jid:
            with contextlib.suppress(Exception):
                from sampo import jobsreg
                jobsreg.end(p, jid, c.fit(f"stopped: ran {_dur(ran)}, typical {_dur(typ) if typ else 'unknown'}", 120))
    sha = _sha(p, st, cwd, pid)
    keep = [s for s in st.get("stops", []) if isinstance(s, dict) and now - (_num(s.get("at")) or 0) < DAY_S]
    n = sum(1 for s in keep if s.get("kind") == kind) + 1
    times = {}
    if ran is not None:
        times["elapsed"] = ran
    if observed_stall is not None:
        times["observed_stall_s"] = observed_stall
        why += f", no progress observed for at least {_dur(observed_stall)}"
    if queue_age is not None:
        times["queue_age_s"] = queue_age
        action = f"stopped verifier {pid}" if stopped else "no worker stopped"
        line = f"verify queue, {action}: {why}"
        text = (f"Overrun: {kind} on {sha}. {why}. {action}.\n\n"
                "Check runner ownership and pending records. Find what is holding up verification.")
    else:
        line = f"`sampo {kind}` stopped after {_dur(ran)} (typical {_dur(typ)}): {why}"
        text = (f"Overrun: {kind} ran {_dur(ran)}, typical {_dur(typ)}, on {sha}. {why}\n\n"
                f"Sampo stopped it (pid {pid}, see job_overrun). Find what it waited on and fix that.")
    task = _file(p, kind, line, text, n)
    c.log_event(p, "job_overrun", task=task, data={"kind": kind, "pid": pid, "typical": typ,
                                                  "why": c.fit(why, 300), "stopped": stopped, "sha": sha,
                                                  **({"running": c.fit(running, 200)} if running else {}),
                                                  **{k: round(v) for k, v in times.items()}})
    entry = {"at": now, "kind": kind, "pid": pid, "task": task, "line": c.fit(line + (f" → {task} files why" if task else ""), 300)}
    st["stops"] = (keep + [entry])[-KEEP_STOPS:]
    return {"kind": kind, "pid": pid, **times, "typical": typ, "stopped": stopped, "task": task, "sha": sha}


def _name(p, w, j, now, ran, typ, why):
    """T-15144: a job past its limit that still moves is told to the person with the command that stops it, again after
    SAY_S while it runs, and gets a ledger row. Slow is not broken, so the first time files no task; from the second on it
    is on the kind's FIX, for it may spin or only print, with nobody there to read the line."""
    line = f"`sampo {j['kind']}` has run {_dur(ran)} (typical {_dur(typ)}) and still makes progress, so it was left alone"
    task = None
    halt = f"To stop it: `sampo jobs stop {j.get('id') or j['pid']}`"
    w["named"] = (_num(w.get("named")) or 0) + 1
    if w["named"] > 1:
        task = _file(p, j["kind"], line, f"Overrun: {j['kind']} runs {_dur(ran)}, typical {_dur(typ)} (pid {j['pid']}). {why}\n\n"
                     f"It uses CPU or writes output, so Sampo did not stop it. Find whether it works or spins. {halt}", 1)
    w.update(said=now, line=f"{line}. {halt}" + (f" → {task} files why" if task else ""))
    c.log_event(p, "job_overrun", task=task, data={"kind": j["kind"], "pid": j["pid"], "typical": typ, "stopped": False,
                                                   "why": f"{why}, still in progress", "elapsed": round(ran)})
    return {"kind": j["kind"], "pid": j["pid"], "elapsed": ran, "typical": typ, "stopped": False, "task": task}


def stop(p, ident, now=None):
    """`sampo jobs stop ID|PID`: ask a watched job of this project and its tree to end, as the watch does. Its row;
    KeyError when no running one has that id or pid, or it is this process or one above it."""
    now = time.time() if now is None else now
    with c.lock_hold(os.path.join(p.dir, "overrun.lock")):
        st, raw = _load(p)
        j = next((j for j in jobs(p, now, 0) if str(ident) in (j["id"], str(j["pid"]))), None)
        if not j or not _ours(j["pid"], j["ticks"], c.proc_ancestors(os.getpid())):
            raise KeyError(f"no running check, land, train, verify or ship {ident!r} to stop (sampo jobs lists them)")
        _ask(p, st, now, j["pid"], j["ticks"])
        _save(p, st, raw)
    if j["id"]:
        from sampo import jobsreg
        jobsreg.end(p, j["id"], "stopped by hand")
    return j


def tick(p, now=None):
    """One look at the watched jobs and the verify queue; the stops it made, and the jobs it named (stopped False). Quiet
    (nothing written, no lock, no ledger read) while no watched job is past OVER_S and no queue is a day old."""
    now = time.time() if now is None else now
    st, raw = _load(p)
    over = jobs(p, now)
    pm = queue(p, st, now)
    queued = _queue_due(st, pm, now)
    if not over and not queued and not st.get("term"):
        st.pop("watch", None)  # the named job ended: its line goes with it
        _save(p, st, raw)
        return []
    lock = c.lock_hold(os.path.join(p.dir, "overrun.lock"), blocking=False)
    if lock is None:  # another tick is at it
        return []
    out = []
    with lock:
        st, raw = _load(p)  # what the tick before this one saw, under the lock
        ancestors = c.proc_ancestors(os.getpid())
        _finish_terms(st, now, ancestors, _apart(p) if st.get("term") else ())
        typ = typicals(p, st, now, sorted({j["kind"] for j in over}))
        pm = queue(p, st, now)
        # T-14694: a verifier that settled its last record is still the runner: its total runtime says nothing about a hang
        run = _runner(p) if pm.get("n") or any(j["kind"] == "lane verify" for j in over) else None
        resumed = _resumes(p, now)
        waiting = run and _suspended(*run)
        seen = st.get("queue_seen")
        if waiting or (run in resumed and isinstance(seen, dict) and (_num(seen.get("last")) or 0) < resumed[run]):
            st.pop("queue_seen", None)
        registered, facts = None, None
        # an entry lasts until its job ended, was stopped or was resumed: a tick that can't look at the job (it runs inside
        # it, the job is suspended, its typical is missing) leaves the entry as it is
        watch = st.get("watch") if isinstance(st.get("watch"), dict) else {}
        running = {f"{j['pid']}:{j['ticks']}" for j in over if c.same_process(j["pid"], j["ticks"])}
        st["watch"] = watch = {k: w for k, w in watch.items() if k in running and k not in st.get("term", {})}
        past = lambda s, t: s > FACTOR * t and s - t > OVER_S
        why = lambda s, t: f"{s / t:.1f}x its typical, past {FACTOR}x and {OVER_S // 60} min over"
        for j in over:
            key, t = f"{j['pid']}:{j['ticks']}", typ.get(j["kind"])
            since = max(j["start"], resumed.get((j["pid"], j["ticks"]), 0))
            ran = now - since
            if isinstance(watch.get(key), dict) and _suspended(j["pid"], j["ticks"]):
                watch[key]["held"] = True
            if key in st.get("term", {}) or not t or not _ours(j["pid"], j["ticks"], ancestors):
                continue
            if j["kind"] == "lane verify" and run == (j["pid"], j["ticks"]):
                # One process can own both the job journal entry and the queue. Its progress counts for both.
                if past(ran, t):
                    registered = (j, ran, t, why(ran, t))
                continue
            limit, w = t * _slower(st, j["kind"]), watch.get(key)
            if not _watched(w, now) or w["at"] < since:
                ahead = (_num(w.get("at")) or 0) - now if isinstance(w, dict) else 0
                if 0 < ahead <= QUEUE_SCAN_S:  # a hook that began a moment later looked first: its entry stands
                    continue
                w = None
            for confirm in (False, True):  # T-15144: a job is looked at once a minute, and always right before a stop
                if w is None or now - w["at"] >= QUEUE_SCAN_S or confirm and w["at"] < now:
                    facts = facts or (_procs(), _waiting())
                    fresh = _look(w, j, now, *facts)
                    if fresh is None and facts[0]:  # it ended meanwhile, or this one read failed: that is no hang
                        break
                    w = fresh  # None: no /proc, so the old rule
                net = ran - (w["waited"] if w else 0)
                hung = bool(w and w["still"] >= STALL_S and past(ran, limit))  # no output and no CPU for STALL_S: a hang
                waited_out = bool(w and w["waited"] >= WAIT_S and past(ran, limit))  # T-15144: a wait past its own bound
                if not hung and not waited_out and not (past(net, limit) and (not w or w["idle"] >= PROGRESS_S)):
                    break
            else:
                counted = f", {_dur(w['waited'])} of waiting not counted" if w and w["waited"] >= 60 and not hung else ""
                said = why(ran if hung else net, t) + counted
                if waited_out and not hung:  # T-15144: the line says what it waited for, and its bound
                    said = why(net, t) + f"; waited {_dur(w['waited'])} for a file lock or a queue slot, past its bound of {_dur(WAIT_S)}"
                out.append(_stop(p, st, now, j["kind"], j["pid"], j["ticks"], ran, t, said,
                                 j.get("cwd"), j.get("id"), observed_stall=(w["still"] if hung else w["idle"]) if w else None))
                watch.pop(key, None)
                continue
            if not w or w["at"] != now:  # not looked at in this tick
                continue
            watch[key] = w
            if (past(net, limit) and _num(w.get("moved")) and now - w["moved"] < PROGRESS_S
                    and now - (_num(w.get("said")) or 0) >= SAY_S):
                out.append(_name(p, w, j, now, ran, t, why(net, t)))
        due = _queue_due(st, pm, now)
        if waiting and due:
            st["queue_look"] = now
        if not waiting and (due or registered):
            stalled = not run or _stalled(st, pm, now, run)
            if stalled and run:
                had = pm.get("n")
                pm = queue(p, st, now, confirm=True)
                due = _queue_due(st, pm, now)
                if had and not pm.get("n"):
                    st.pop("queue_seen", None)
                stalled = bool(pm.get("n") or not had) and _stalled(st, pm, now, run)
            if due:
                st["queue_look"] = now
            if due and stalled and not _green_lately(p, now):
                age = now - pm["oldest"]
                live = bool(run and f"{run[0]}:{run[1]}" not in st.get("term", {}) and _ours(run[0], run[1], ancestors)
                            and _runner(p) == run)
                st["queue_at"] = now
                st.pop("queue_seen", None)  # a respawned runner starts its own window
                why = f"{pm['n']} record(s) pending, the oldest {_dur(age)}, no green verify in {QUEUE_S // 3600} h"
                j, runtime, typical, _ = registered if registered and live else ({}, None, None, None)
                out.append(_stop(p, st, now, QUEUE, run[0] if live else None, run[1] if live else None,
                                 runtime, typical, why, p.root, jid=j.get("id"), queue_age=age,
                                 observed_stall=STALL_S if live else None))
            elif registered and stalled and _runner(p) == run and _ours(*run, ancestors):
                j, ran, t, why = registered  # a slow registered worker can stall before the queue is a day old
                st.pop("queue_seen", None)
                out.append(_stop(p, st, now, j["kind"], *run, ran, t, why, j.get("cwd"), j.get("id"),
                                 observed_stall=STALL_S))
        _save(p, st, raw)
    return out


def line(p, now=None):
    """(text, level) for the Next line, or None: the newest of the last SAY_S's stops and of the running jobs it named,
    with a count of the others. Runs the tick first: this is the one call a hook makes."""
    now = time.time() if now is None else now
    with contextlib.suppress(Exception):
        tick(p, now)
    st = _load(p)[0]
    named = [{"at": w["said"], "line": w.get("line")} for w in dict(st.get("watch") or {}).values()
             if isinstance(w, dict) and w.get("said")]
    recent = [s for s in st.get("stops", []) + named if isinstance(s, dict) and _num(s.get("at"))
              and now - s["at"] < SAY_S and isinstance(s.get("line"), str)]
    if not recent:
        return None
    s = max(recent, key=lambda x: x["at"])
    more = f" (+{len(recent) - 1} more today)" if len(recent) > 1 else ""
    return f"Sampo overran-job watch: {s['line']}{more}", int(s["at"])
