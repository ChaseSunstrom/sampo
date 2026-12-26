"""T-5015: sampo steward stall (a slice of the steward, T-4315): names the tasks and sessions whose silence since their
last event is far beyond their usual gap. Pure Python over a bounded tail of the event streams, no model, no daemon.

Per event kind, the gaps that followed an event of that kind (to the same task's or session's next event) give a median
and a MAD (median absolute deviation, robust to one long weekend in the history). A task or session is stalled when its
silence passes median + K scaled MADs, and the floors below, for the kind of its last event. A kind with fewer than
MIN_GAPS gaps on record has no usable history: the default threshold stands in, so a new project works at once.

Tasks come from the project's ledger (its `task` field); sessions from the global events.jsonl (its `session_id`; most
writers stamp no project, so an event without one belongs to the project its session was last seen in, T-15008). Entities whose last event ends the work (a close, a drop, a session stop) are never stalled,
and ones quiet for DORMANT_S or more are dormant, not stalled: a stall is work that went quiet mid-flight."""
import json
import os
import stat
import time

from sampo import core as c

TAIL_BYTES = 32 << 20  # T-14061: bytes read back from the global events.jsonl; the window and this cap bound it, not a line count
READ_CHUNK = 64 << 10  # bytes per read back from the end of a file
TAIL_LEDGER = 5000  # lines read from the project ledger
MIN_GAPS = 5  # a kind needs this many gaps on record to have its own threshold
DEFAULT_S = 1800  # ponytail: one fixed threshold for a kind without history; a per-kind table if the data asks
FLOOR_S = 900  # no history-based threshold is lower than this: a steady 5 s cadence is not a stall at 6 s
RATIO = 3  # nor lower than this many times the kind's median gap
MAD_K = 6  # median + this many scaled MADs
MAD_SCALE = 1.4826  # a MAD times this estimates a standard deviation for normal data
DORMANT_S = 3 * 86400  # quiet this long: dormant, not stalled; gaps this long are breaks, not part of the usual gap
ENDS = frozenset({"task_done", "task_drop", "task_defer", "task_split", "task_block", "task_done_in", "lane_merge",
                  "lane_rm", "subagent_stop", "bg_done", "session_end"})  # events after which the work is not in flight
SESSION_GOES_ON = frozenset({"subagent_stop", "bg_done"})  # T-15008: a session's helper ended, not the session: silence after it is a stall


def median(xs):
    s = sorted(xs)
    n = len(s)
    if not n:
        return 0
    mid = n // 2
    return s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2


def mad(xs):
    """The median of the distances from the median; 0 for no values."""
    m = median(xs)
    return median([abs(x - m) for x in xs])


def _epoch(e):
    t = c.parse_ts(e.get("ts"))
    return t.timestamp() if t else None


def _window(path, since, cap=TAIL_BYTES):
    """T-14061: the records of a JSONL file stamped at or after `since` (epoch seconds), oldest first. Read back from the
    end in chunks: the read stops at the first older record, or after `cap` bytes, so a session quiet behind a busy log
    is still read, and a busy log is cut by its bytes, not by a count of lines."""
    rows, carry, stop = [], b"", False
    try:
        with open(path, "rb") as f:
            pos = f.seek(0, os.SEEK_END)
            budget = min(cap, pos)  # bytes still to read back
            while not stop:
                step = min(READ_CHUNK, budget)
                pos -= step
                budget -= step
                f.seek(pos)
                parts = (f.read(step) + carry).split(b"\n")
                carry = parts[0]  # a line that may continue in the chunk before
                for raw in reversed(parts[1:]):
                    rec = _record(raw)
                    t = _epoch(rec) if rec else None
                    if t is None:
                        continue
                    if t < since:
                        stop = True
                        break
                    rows.append(rec)
                if pos == 0 or budget == 0:  # the start of the file, or the cap: a partial first line is dropped
                    break
            if pos == 0 and not stop and carry:
                rec = _record(carry)
                t = _epoch(rec) if rec else None
                if t is not None and t >= since:
                    rows.append(rec)
    except OSError:
        pass
    return rows[::-1]


def _record(raw):
    """The dict a JSONL line holds, or None (a damaged or foreign line)."""
    try:
        rec = json.loads(raw.decode("utf-8", errors="replace"))
    except ValueError:
        return None
    return rec if isinstance(rec, dict) else None


def streams(p, ledger=None):
    """{(entity kind, id): [(epoch, event kind), ...] by time}: tasks from the ledger tail, sessions from the global
    event tail (_session_events). Lines that aren't records, or have no readable stamp or kind, are skipped."""
    by = {}

    def add(key, e, kind):
        t = _epoch(e)
        if t is not None and isinstance(kind, str) and kind:
            by.setdefault(key, []).append((t, kind))

    if ledger is None:
        ledger = c.tail_jsonl(os.path.join(p.dir, "ledger.jsonl"), TAIL_LEDGER)
    for e in ledger:
        if isinstance(e, dict) and isinstance(e.get("task"), str) and e["task"]:
            add(("task", e["task"]), e, e.get("event"))
    for sid, e in _session_events(p, _window(os.path.join(c.state_dir(), "events.jsonl"), c.clock().timestamp() - DORMANT_S)):
        add(("session", sid), e, e.get("kind"))
    for evs in by.values():
        evs.sort(key=lambda x: x[0])
    return by


def _session_events(p, events):
    """T-15008: (session id, event) for each event of a session of this project, oldest first. Only some hook writers
    stamp a project (no job, helper or wait event does), so an event without one takes the project of the session's
    last event that has one, else of its next one, else the one its marker names; a session none of them places is left out."""
    seen, first, rows = {}, {}, []
    for e in events:
        sid, slug = e.get("session_id"), e.get("project")
        if not isinstance(sid, str) or not sid:
            continue
        if isinstance(slug, str) and slug:
            seen[sid] = slug
            first.setdefault(sid, slug)
        rows.append((sid, seen.get(sid), e))
    for sid, slug, e in rows:
        if slug is None:
            if sid not in first:
                first[sid] = _marker(sid)[1]
            slug = first[sid]
        if slug == p.slug:
            yield sid, e


def gap_stats(by):
    """{event kind: (median gap, MAD, count)} over the gaps after events of that kind. Gaps of DORMANT_S or more are
    breaks and a kind that ends work has no gap after it (the entity may start again): both are left out."""
    gaps = {}
    for (kind_of, _), evs in by.items():
        for (t0, k0), (t1, _) in zip(evs, evs[1:]):
            if not _ends(kind_of, k0) and 0 <= t1 - t0 < DORMANT_S:
                gaps.setdefault(k0, []).append(t1 - t0)
    return {k: (median(g), mad(g), len(g)) for k, g in gaps.items()}


def _ends(kind_of, kind):
    return kind in ENDS and not (kind_of == "session" and kind in SESSION_GOES_ON)


def threshold(stat):
    """(seconds of silence past which the kind's work is stalled, 'history' or 'default') for a kind's gap stats."""
    if not stat or stat[2] < MIN_GAPS:
        return DEFAULT_S, "default"
    med, dev, _ = stat
    return round(max(FLOOR_S, RATIO * med, med + MAD_K * MAD_SCALE * dev)), "history"


def _marker(sid):
    """(marker stat, project slug, pid text) of state/sessions/<id>.seen ('<pid> <slug>'); (None, "", "") when it cannot be read."""
    path = os.path.join(c.state_dir(), "sessions", os.path.basename(sid) + ".seen")
    try:
        st = os.stat(path)
        if not stat.S_ISREG(st.st_mode):  # a FIFO or device planted under the name would hang the open
            return None, "", ""
        with open(path, encoding="utf-8", errors="replace") as f:
            pid, _, slug = f.read(300).partition(" ")
        return st, slug.strip(), pid
    except (OSError, ValueError):  # ValueError: a session id with a NUL byte names no file
        return None, "", ""


def live_session(sid):
    """True when the session's marker state/sessions/<id>.seen (the file core.other_live_session reads) stands for a
    running session. The event stream has no session-end event, and a marker is pruned only when another session looks,
    so a marker alone proves little: it must be under a day old (what the pruning allows) and the claude pid it names
    ('<pid> <slug>', when readable) must still run. An unreadable or unknown pid leaves the age to decide."""
    if not sid:
        return False
    st, _, head = _marker(sid)
    if st is None:
        return False
    age = time.time() - st.st_mtime  # the file clock, as the pruning reads it
    if not -60 <= age < 86400:  # past the day, or stamped well ahead of now (a clock set back): stale
        return False
    if not head.isascii() or not head.isdigit() or not 1 < int(head) <= 2**31 - 1:
        return True  # legacy or unknown pid, only the age is known
    pid = int(head)
    if not c.same_process(pid):
        return False
    # Existing markers contain no start ticks. A process born after its marker cannot own it.
    from sampo import live
    started = live._started(pid)
    return started is None or started <= st.st_mtime + 1  # boot time has whole-second resolution


def monitor(events, now):
    """T-4109: pipeline symptoms in one bounded ledger window. No process or model calls.
    Two idle stops with a queue are a warning about dispatch, not proof of spare capacity.
    """
    import re
    window = []
    for e in events:
        if not isinstance(e, dict) or not isinstance(e.get("event"), str) or not isinstance(e.get("ts"), str):
            continue
        t = _epoch(e)
        if t is not None and 0 <= now - t < DORMANT_S:
            window.append((t, e))
    waiting, parked, closed, held = {}, {}, {}, set()
    idle, landed = [], []
    for t, e in sorted(window, key=lambda pair: pair[0]):
        kind, tid = e["event"], e.get("task")
        d = e["data"] if isinstance(e.get("data"), dict) else {}
        if kind == "idle_stop":
            count = d.get("queue")
            if type(count) is int and count > 0:
                if idle and t - idle[-1][0] > 2 * DEFAULT_S:
                    idle.clear()
                idle.append((t, count))
            else:
                idle.clear()
        if kind in ("lane_builder", "run_resume", "run_lane") or (kind == "stage" and d.get("to") == "executing"):
            idle.clear()
        if kind == "land_train":
            # Use status's per-lane publication times. Both endpoints must fall in this replay.
            from sampo import train
            for at, accepts in train.train_samples(d):
                landed.extend(at - a for a in accepts if now - DORMANT_S < a < at <= now)
        if kind == "lane_landed" and isinstance(d.get("tasks"), list):
            for member in d["tasks"]:
                if isinstance(member, str):
                    waiting.pop(member, None)
                    parked.pop(member, None)
        if not isinstance(tid, str) or not re.fullmatch(r"T-\d+", tid):
            continue
        if kind in ENDS or kind in ("lane_parked", "lane_landed", "lane_stop", "lane_new", "lane_builder",
                                    "pilot_unstamp", "pilot_changes", "run_resume", "run_lane", "accepted_tip"):
            waiting.pop(tid, None)
            parked.pop(tid, None)
            held.discard(tid)
        if kind in ("task_done", "task_drop", "task_done_in"):
            closed[tid] = t
        elif kind in ("task_reopen", "task_unblock", "run_resume", "run_lane", "lane_new"):
            closed.pop(tid, None)
        elif kind == "task_set" and isinstance(d.get("changes"), dict):
            # The normal reopen is a status edit. Other edits leave the close in force.
            status = d["changes"].get("status")
            if isinstance(status, str) and status in c.OPEN:
                closed.pop(tid, None)
        elif kind == "accepted_tip" and d.get("no_land"):
            held.add(tid)
        elif kind == "accepted" and tid not in held and tid not in closed:
            parked.pop(tid, None)
            waiting.setdefault(tid, t)
        elif kind == "lane_parked" and isinstance(d.get("for"), str) and re.fullmatch(r"T-\d+", d["for"]):
            parked[tid] = (d["for"], t)
        elif kind == "lane_released" and tid in parked and parked[tid][0] == d.get("for"):
            parked.pop(tid)
    # T-4109: the landing delay has its own baseline, distinct from silence between arbitrary events.
    learned = len(landed) >= MIN_GAPS
    limit = 1.5 * median(landed) if learned else DEFAULT_S
    out = [dict(kind="stalled land", task=tid, seconds=int(now - t), threshold_s=limit, samples=len(landed))
           for tid, t in waiting.items() if (now - t > limit if learned else now - t >= limit)]
    for tid, (blocker, start) in parked.items():
        if blocker in closed and now - max(start, closed[blocker]) >= FLOOR_S:
            out.append(dict(kind="possible false park", task=tid, blocker=blocker,
                            seconds=int(now - max(start, closed[blocker]))))
    if idle and idle[-1][0] - idle[0][0] >= FLOOR_S and now - idle[-1][0] <= DEFAULT_S:
        out.append(dict(kind="idle builders", queue=idle[-1][1], stops=len(idle), seconds=int(now - idle[0][0])))
    return sorted(out, key=lambda r: -r["seconds"])


def run(p, args):
    """The verb's entry point: print the stalled rows (or {"rows": [...]} with --json); exit code 0."""
    from sampo import cli
    excluded = {}
    ledger = list(c.tail_jsonl(os.path.join(p.dir, "ledger.jsonl"), TAIL_LEDGER))
    rows = stalled(p, args, excluded, ledger)
    top = getattr(args, "top", None)
    pipeline = monitor(ledger, c.clock().timestamp())[:20 if top is None else max(int(top), 0)]
    text = render(rows)
    if pipeline:
        text += "\nPipeline warnings"
    for alert in pipeline:
        subject = alert.get("task") or f"{alert['stops']} stops with work queued, last queue {alert['queue']}"
        if alert["kind"] == "stalled land" and alert["samples"] >= MIN_GAPS:
            subject += f" over 1.5× median of {alert['samples']} landed lanes"
        if alert.get("blocker"):
            subject += f" waiting on closed {alert['blocker']}"
        text += f"\n  {alert['kind']} · {subject} · {_span(alert['seconds'])}"
    if excluded:
        text += "\nOther quiet work excluded from the list — " + ", ".join(
            f"{key} {count}" for key, count in sorted(excluded.items()))
    cli.out(args, {"rows": rows, "excluded": excluded, "pipeline": pipeline}, text)
    return 0


def cmd_steward(args):
    """`sampo steward stall`: the dispatch target sampo.steward reaches for the action (T-5015)."""
    from sampo import cli
    return run(cli.resolve(args), args)


def _quiet_state(paths, ident, kind):
    """Resolve only quiet candidates, using one task-directory index even if many IDs were archived."""
    if kind == "resume_park":
        return "parked"
    path = paths.get(ident)
    if not path:
        return "captured" if kind == "capture" else None
    try:
        if not stat.S_ISREG(os.lstat(path).st_mode):
            return None
        brief = c._read_brief(path)
        if brief.id == ident and brief.status in c.STATUSES:
            return brief.status
    except (OSError, ValueError, c.CorruptState):
        pass
    return None


def stalled(p, args, excluded=None, ledger=None):
    """The stalled tasks and sessions, longest silence relative to threshold first, at most args.top (default 20): rows
    {kind_of, id, last_event, last_ts, silent_s, threshold_s, usual_s, basis, n_gaps}."""
    top = getattr(args, "top", None)
    top = 20 if top is None else max(int(top), 0)
    now = c.clock().timestamp()
    by = streams(p, ledger)
    stats = gap_stats(by)
    rows = []
    paths = None
    # A sweep already read the briefs. Keep all events for the gap statistics but avoid a second scan
    # of the task directory and re-reading each quiet task just to find which ones are still active.
    states = getattr(args, "task_states", None)
    for (kind_of, ident), evs in by.items():
        last, kind = evs[-1]
        silent = now - last
        if _ends(kind_of, kind) or silent >= DORMANT_S:
            continue
        stat = stats.get(kind)
        limit, basis = threshold(stat)
        if silent <= limit:
            continue
        if kind_of == "session":
            if not live_session(ident):
                continue
            state = "live"
        elif states is not None:
            state = states.get(ident)
            if kind == "resume_park" or state not in c.ACTIVE_STATUS:
                continue
        else:
            if paths is None:
                paths = c._task_paths(p)
            state = _quiet_state(paths, ident, kind)
            if state and state not in c.ACTIVE_STATUS:
                if excluded is not None:
                    excluded[state] = excluded.get(state, 0) + 1
                continue
        rows.append({"kind_of": kind_of, "id": ident, "last_event": kind, "last_ts": c.iso(last), "silent_s": round(silent),
                     "threshold_s": limit, "usual_s": round(stat[0]) if stat else None, "basis": basis,
                     "state": state or "unknown", "n_gaps": stat[2] if stat else 0})
    rows.sort(key=lambda r: (-r["silent_s"] / r["threshold_s"], r["kind_of"], r["id"]))
    return rows[:top]


def _span(s):
    return f"{s // 3600}h{s % 3600 // 60:02d}m" if s >= 3600 else f"{s // 60}m"


def render(rows):
    if not rows:
        return "no stalled tasks or sessions"
    lines = [f"{len(rows)} stalled or quiet:"]
    for r in rows:
        usual = f"usual {_span(r['usual_s'])}, " if r["usual_s"] is not None and r["basis"] == "history" else ""
        label = " (status unknown)" if r.get("state") == "unknown" else ""
        lines.append(f"  {r['kind_of']} {c.fit(c.plain(r['id']), 40)}{label} quiet {_span(r['silent_s'])} since {c.plain(r['last_event'])} "
                     f"({usual}threshold {_span(r['threshold_s'])}, {r['basis']})")
    return "\n".join(lines)
