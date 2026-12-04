"""T-10624: Sampo's own detached jobs are watched for overrunning. On 2026-12-03 the post-merge verify runner (ppid 1) had
run 7 h and its full suite 3.5 h, with 784 records pending and the newest green on 2026-11-21: nothing looked at a job
Sampo started itself, so the user asked why it was not fixed automatically, quicker.

tick(p) runs from the `sampo run` loop and from selfcheck's live checks (the hook path). It reads the running-jobs journal
(running/*.json: the registry rows `recover.registered` writes, with the job's start ticks, and the journal of `ship`),
the post-merge records' folder and the ledger's job_done rows, never a test run and no subprocess on the quiet path. A
watched job (lane land, lane train, lane verify, check, ship) past FACTOR x its typical (the median of its last HISTORY
runs of MIN_RUN_S or more in HISTORY_DAYS days; none under MIN_ROWS rows) and OVER_S over it is stopped by pid AND start
ticks (never a reused pid, this process or one above it), a verify queue whose oldest pending record is QUEUE_S old with
no green pm_done in that time is named and its runner stopped (typical or not). Each stop logs a `job_overrun` row, files
one urgent FIX (a repeat of the kind joins it, the third stop of a day only raises it) and shows in the drive's Next line
(selfcheck.overrun_line). A `sampo run` or `sampo night` is open-ended by design and never stopped."""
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
GRACE_S = 60  # a job asked to stop (SIGTERM) that still runs this long later is killed
COOLDOWN_S = 3600  # a verify queue is named and its runner stopped once in this time: a respawned runner is no loop
TYP_TTL_S, QUEUE_SCAN_S = 600, 60  # the typicals read from the ledger, and the records' folder, are re-read this often
SAY_S = 6 * 3600  # a stop shows in the Next line this long
DAY_S, KEEP_STOPS = 24 * 3600, 50
WATCHED = ("lane land", "lane train", "lane verify", "check")  # recover.registered's labels a tick stops (+ journal ship)
JOURNALED = {"land": "lane land", "train": "lane train", "ship": "ship"}  # the journal kinds a tick stops, by job kind
QUEUE = "verify queue"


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

def jobs(p, now):
    """The watched jobs that began more than OVER_S ago: [{kind, pid, ticks, start, cwd, id}], read from the journal's own
    files (registry rows with start ticks, journal records of a ship, land or train), one per pid. A row with no start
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
        if kind and now - start > OVER_S:
            out.setdefault(pid, {"kind": kind, "pid": pid, "ticks": ticks, "start": start, "cwd": e.get("cwd"),
                                 "id": e.get("id") if e.get("kind") == "manual" else None})
    return list(out.values())


GATES = {"check": "check_run", "ship": "ship_test"}  # the gates' own rows that count as a run of the kind, with its job_done


def typicals(p, st, now, kinds):
    """{kind: the median seconds of its last HISTORY good runs of MIN_RUN_S or more, None under MIN_ROWS} for these kinds:
    their job_done rows, and for `check` and `ship` the gates' own check_run and ship_test rows. One ledger read (indexed
    by event, only the events these kinds need), each kind's answer kept TYP_TTL_S in the state."""
    cache = st.setdefault("typ", {})
    if not isinstance(cache, dict):
        cache = st["typ"] = {}
    fresh = lambda k: isinstance(cache.get(k), list) and 0 <= now - (_num(cache[k][0]) or 0) < TYP_TTL_S
    stale = [k for k in kinds if not fresh(k)]
    if stale:
        from sampo import selfcheck
        events = ["job_done"] + [GATES[k] for k in stale if k in GATES]
        runs = {k: [] for k in stale}
        for e in c.ledger_events(p, events, since=c.iso(now - HISTORY_DAYS * 86400)):
            d = e.get("data") or {}
            if e["event"] == "job_done":
                kind, s = d.get("kind"), (d.get("s") if d.get("ok") else None)
            else:
                kind, s = next(k for k, v in GATES.items() if v == e["event"]), selfcheck._secs(e)
            if kind in runs and _num(s) and s >= MIN_RUN_S:
                runs[kind].append(s)
        for k, r in runs.items():
            last = sorted(r[-HISTORY:])
            cache[k] = [now, last[len(last) // 2] if len(r) >= MIN_ROWS else None]
    return {k: cache[k][1] for k in kinds}


def queue(p, st, now):
    """The verify queue's state, from the records' folder, rescanned only when it changed (and at most each
    QUEUE_SCAN_S): {n pending or running, oldest pending landing, sha of a running one, its pid, the oldest's sha}."""
    d = os.path.join(p.dir, "postmerge")
    try:
        m = os.stat(d).st_mtime_ns
    except OSError:
        return {"n": 0}
    pm = st.get("pm")
    if isinstance(pm, dict) and (pm.get("m") == m or now - (_num(pm.get("scan")) or 0) < QUEUE_SCAN_S):
        return pm
    n, oldest, sha, rpid, first = 0, None, None, None, None
    for e in os.scandir(d):
        if e.name.startswith(".") or not e.name.endswith(".json"):
            continue
        r = _read(e.path)
        if not r or r.get("state") not in ("pending", "running"):
            continue
        n += 1
        at = c.parse_ts(r.get("at"))
        at = at.timestamp() if at else None
        if at is not None and (oldest is None or at < oldest):
            oldest, first = at, str(r.get("sha") or "")[:12]
        if r.get("state") == "running":
            sha, rpid = str(r.get("sha") or "")[:12], r.get("pid")
    st["pm"] = {"m": m, "scan": now, "n": n, "oldest": oldest, "sha": sha, "pid": rpid, "first": first}
    return st["pm"]


def _runner(p):
    """The verify runner's (pid, ticks) from the claim file, or None."""
    g = _read(os.path.join(p.dir, "postmerge", ".runner")) or {}
    pid, ticks = g.get("pid"), g.get("ticks")
    return (pid, ticks) if _plain_pid(pid) and isinstance(ticks, int) and ticks > 0 else None


def _green_lately(p, now):
    return any((e.get("data") or {}).get("outcome") == "green"
               for e in c.ledger_events(p, ["pm_done"], since=c.iso(now - QUEUE_S)))


def _queue_due(st, pm, now):
    return bool(pm.get("n") and pm.get("oldest") and now - pm["oldest"] > QUEUE_S
                and now - (_num(st.get("queue_at")) or 0) >= COOLDOWN_S)


def _ours(pid, ticks, ancestors):
    """Whether this is the process the record named, and not this one or one above it (a tick that ran inside the job
    it stops would end itself)."""
    return pid != os.getpid() and pid not in ancestors and c.same_process(pid, ticks)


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


def _terminate(pid):
    """SIGTERM to the process and, when it leads a group of its own, the group (its test runs); never our own group."""
    with contextlib.suppress(OSError):
        killsafe.kill_other(pid, signal.SIGTERM)
    with contextlib.suppress(OSError):
        if os.getpgid(pid) == pid and pid != os.getpgrp():
            killsafe.killpg_other(pid, signal.SIGTERM)


def _kill(pid):
    with contextlib.suppress(OSError):
        killsafe.kill_other(pid, signal.SIGKILL)
    with contextlib.suppress(OSError):
        if os.getpgid(pid) == pid and pid != os.getpgrp():
            killsafe.killpg_other(pid, signal.SIGKILL)


def _finish_terms(st, now, ancestors):
    """A job asked to stop that is the same process GRACE_S later is killed (once); one that is gone is forgotten."""
    for key, t in list(st.get("term", {}).items()):
        pid, _, ticks = key.partition(":")
        if not (pid.isdigit() and ticks.isdigit()) or not _num(t):  # a hand-edited state: forgotten, never a crash
            del st["term"][key]
            continue
        pid, ticks = int(pid), int(ticks)
        if now - t > DAY_S or not c.same_process(pid, ticks):
            del st["term"][key]
        elif now - t >= GRACE_S and _ours(pid, ticks, ancestors) and not st.get("killed", {}).get(key):
            _kill(pid)
            st.setdefault("killed", {})[key] = now
    if st.get("killed"):
        st["killed"] = {k: v for k, v in st["killed"].items() if k in st.get("term", {})}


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
                x.append_log(f"raised: stopped {n} times in a day, again: {line}" if n >= 3 else f"again: {line}")
        cli.mutate(p, b.id, mark, "overrun_filed" if new else "overrun_again", data={"kind": kind, "n": n})
        return b.id
    except Exception:  # noqa: BLE001 — the stop and its ledger row stand; the Next line still says it
        return None


def _stop(p, st, now, kind, pid, ticks, ran, typ, why, cwd, jid=None, kill=True):
    stopped = bool(kill and pid)
    if stopped:
        _terminate(pid)
        st.setdefault("term", {})[f"{pid}:{ticks}"] = now
        if jid:
            with contextlib.suppress(Exception):
                from sampo import jobsreg
                jobsreg.end(p, jid, c.fit(f"stopped: ran {_dur(ran)}, typical {_dur(typ) if typ else 'unknown'}", 120))
    sha = _sha(p, st, cwd, pid)
    keep = [s for s in st.get("stops", []) if isinstance(s, dict) and now - (_num(s.get("at")) or 0) < DAY_S]
    n = sum(1 for s in keep if s.get("kind") == kind) + 1
    what = f"`sampo {kind}`" if kind != QUEUE else "the verify queue"
    line = (f"{what} {'stopped' if stopped else 'named'} after {_dur(ran)}"
            + (f" (typical {_dur(typ)})" if typ else "") + f": {why}")
    text = (f"Overrun: {kind} ran {_dur(ran)}" + (f", typical {_dur(typ)}" if typ else "") + f", on {sha}. {why}\n\n"
            f"Sampo {'stopped it' if stopped else 'saw it'} (pid {pid}; the ledger's job_overrun row has the numbers). Find what it "
            f"waited on (a hung test, a lock, a dead child) and fix that, so the next {kind} ends in its typical time.")
    task = _file(p, kind, line, text, n)
    c.log_event(p, "job_overrun", task=task, data={"kind": kind, "pid": pid, "elapsed": round(ran), "typical": typ,
                                                  "why": c.fit(why, 300), "stopped": stopped, "sha": sha})
    entry = {"at": now, "kind": kind, "pid": pid, "task": task, "line": c.fit(line + (f" → {task} files why" if task else ""), 300)}
    st["stops"] = (keep + [entry])[-KEEP_STOPS:]
    return {"kind": kind, "pid": pid, "elapsed": ran, "typical": typ, "stopped": stopped, "task": task, "sha": sha}


def tick(p, now=None):
    """One look at the watched jobs and the verify queue; the stops it made. Quiet (nothing written, no lock, no ledger
    read) while no watched job is past OVER_S and no queue is a day old."""
    now = time.time() if now is None else now
    st, raw = _load(p)
    over = jobs(p, now)
    pm = queue(p, st, now)
    queued = _queue_due(st, pm, now)
    if not over and not queued and not st.get("term"):
        _save(p, st, raw)
        return []
    lock = c.lock_hold(os.path.join(p.dir, "overrun.lock"), blocking=False)
    if lock is None:  # another tick is at it
        return []
    out = []
    with lock:
        st, raw = _load(p)  # what the tick before this one saw, under the lock
        ancestors = c.proc_ancestors(os.getpid())
        _finish_terms(st, now, ancestors)
        typ = typicals(p, st, now, sorted({j["kind"] for j in over}))
        for j in over:
            key, t = f"{j['pid']}:{j['ticks']}", typ.get(j["kind"])
            ran = now - j["start"]
            if key in st.get("term", {}) or not t or ran <= FACTOR * t or ran - t <= OVER_S:
                continue
            if not _ours(j["pid"], j["ticks"], ancestors):
                continue
            why = f"{ran / t:.1f}x its typical, past {FACTOR}x and {OVER_S // 60} min over"
            out.append(_stop(p, st, now, j["kind"], j["pid"], j["ticks"], ran, t, why, j.get("cwd"), j.get("id")))
        pm = queue(p, st, now)
        if _queue_due(st, pm, now) and not _green_lately(p, now):
            st["queue_at"] = now
            run, ran = _runner(p), now - pm["oldest"]
            live = bool(run and f"{run[0]}:{run[1]}" not in st.get("term", {}) and _ours(run[0], run[1], ancestors))
            why = f"{pm['n']} record(s) pending, the oldest {_dur(ran)}, no green verify in {QUEUE_S // 3600} h"
            out.append(_stop(p, st, now, QUEUE, run[0] if live else None, run[1] if live else None, ran, None, why, p.root,
                             kill=live))
        _save(p, st, raw)
    return out


def line(p, now=None):
    """(text, level) of the stop the Next line tells, or None: the newest stop of the last SAY_S, with a count of the
    others. Runs the tick first: this is the one call a hook makes."""
    now = time.time() if now is None else now
    with contextlib.suppress(Exception):
        tick(p, now)
    recent = [s for s in _load(p)[0].get("stops", []) if isinstance(s, dict) and _num(s.get("at"))
              and now - s["at"] < SAY_S and isinstance(s.get("line"), str)]
    if not recent:
        return None
    s = max(recent, key=lambda x: x["at"])
    more = f" (+{len(recent) - 1} more stop(s) today)" if len(recent) > 1 else ""
    return f"Sampo overran-job watch: {s['line']}{more}", int(s["at"])
