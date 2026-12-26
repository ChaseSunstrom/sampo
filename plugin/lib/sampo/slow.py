"""T-10234: `sampo slow [ID] [--json]`, the per-task answer to "why is it taking so long" (K-AE5BEC, said 3 times).

The digest's Flow report and the throughput watchdog give pipeline-wide medians. This reads the same ledger marks for one
task (flowreport._marks: task_new, focus, the builder's return, accepted, lane_landed, task_done) and answers in one call:
  stage      where it is: wait (made, not focused), build, review (builder returned, not accepted), land (accepted, not
             on trunk), close (landed, not done); the stage the latest mark starts. No mark at all: unknown, never a guess.
  age        seconds since that mark, against the stage's median and p90 over the tasks closed in the last --days (30);
             verdict normal, past median, past p90, or "no typical" when no closed task in the window has the stage.
  blocker    from the brief alone (no git): the last land attempt's stop (lane_stop), a park for another task
             (parked_for), changes the review asked for (changes_asked, pilot_reason), a blocked or deferred status.
  ETA        what is left of the stage's median plus the medians of the stages after it (a stage past its median has
             nothing left of it to count: it is an "at least"); None when the stage has no median, `unread` naming the
             later stages with none (their time is not in the sum).
With no id: the open tasks past their stage median, worst (most medians over) first. A task still waiting for its first
focus is a backlog entry, not running work: the list leaves it out (`sampo slow T-N` still answers it). Read-only: it
writes nothing; a missing brief or ledger is not an error, an unreadable one is said and exits 1."""
import sys

from sampo import core as c
from sampo import flowreport

DAYS = 30
MAX_DAYS = 3650
# the stage a mark starts, in pipeline order; flowreport.STAGES are the intervals between these marks
STARTS = (("wait", "task_new"), ("build", "focus"), ("review", "builder_mark"), ("land", "accepted"), ("close", "lane_landed"))
LISTED = c.RUNNABLE | {"blocked"}  # statuses of the tasks the no-id list looks at
MAX_LINES = 20  # tasks printed by the no-id list (--json carries all)
KEYS = ("id", "title", "status", "stage", "since", "age_s", "median_s", "p90_s", "n", "x_median", "verdict", "blocker",
        "eta_s", "eta_at", "unread")


def stage_of(marks):
    """(stage, epoch it began) for a task's {mark: epoch}: the stage the latest mark starts (a tie goes to the later
    stage); (None, epoch of task_done) once closed; (None, None) without a mark."""
    best = (None, None)
    for stage, mark in STARTS:
        t = marks.get(mark)
        if t is not None and (best[1] is None or t >= best[1]):
            best = (stage, t)
    done = marks.get("task_done")
    return (None, done) if done is not None and (best[1] is None or done >= best[1]) else best


def typical(stats, stage):
    """(median seconds, p90 seconds, n) of a stage from flowreport's stage stats; (None, None, 0) without a closed task."""
    row = (stats or {}).get(stage) or {}
    return row.get("median_s"), row.get("p90_s"), row.get("n") or 0


def verdict(age, med, p90):
    if med is None:
        return "no typical"
    return "past p90" if p90 is not None and age > p90 else "past median" if age > med else "normal"


def eta(stage, age, stats):
    """(seconds, [later stages with no median]): what is left of the stage's median (0 once past it) plus the medians of
    the stages after it; (None, []) when the stage itself has no median."""
    med = typical(stats, stage)[0]
    if med is None:
        return None, []
    names = [s for s, _ in STARTS]
    later = names[names.index(stage) + 1:]
    got = {s: typical(stats, s)[0] for s in later}
    return max(0.0, med - age) + sum(v for v in got.values() if v is not None), [s for s, v in got.items() if v is None]


def blocker(b):
    """What holds a task, from its brief, as one line; None when the brief says nothing (or is missing)."""
    if b is None:
        return None
    m = b.meta
    try:
        from sampo import lanes
        kind, at, arg = lanes._stop(b)
        if kind == "refused" and arg == "leased":  # T-14807: a lease park is no red
            return c.plain(lanes.NEXT_LAND)
        if kind in lanes._STOP_KINDS:
            return c.plain(f"the last land attempt stopped: {lanes._STOP_KINDS[kind]}" + (f" ({arg[:200]})" if arg else "")
                           + f"; recover: {lanes.recovery_text(lanes._STOP_KINDS[kind], b.id)}")
    except Exception:  # an optional line: the rest of the answer stands
        pass
    if m.get("parked_for"):
        return c.plain(f"parked for {str(m['parked_for'])[:40]} (the lane stopped for good; a person unblocks it)")
    if m.get("changes_asked"):
        why = str(m.get("pilot_reason") or "").strip()
        return c.plain(f"the review asked for changes ({str(m['changes_asked'])[:40]})" + (f": {why[:300]}" if why else ""))
    if m.get("blocked_on"):
        return c.plain(f"blocked on {str(m['blocked_on'])[:200]}")
    if b.status in ("blocked", "deferred"):
        return b.status
    return None


def _row(tid, b, marks, stats, now):
    stage, since = stage_of(marks)
    age = max(0.0, now - since) if stage and since is not None else None
    closed = (b is not None and b.status in c.CLOSED) or (b is None and stage is None and "task_done" in marks)
    med, p90, n = typical(stats, stage) if stage else (None, None, 0)
    est, unread = eta(stage, age, stats) if stage and age is not None else (None, [])
    return {"id": tid, "title": b.title if b is not None else None, "status": b.status if b is not None else None,
            "stage": stage, "since": c.iso(since) if stage else None, "age_s": None if age is None else round(age, 1),
            "median_s": med, "p90_s": p90, "n": n,
            "x_median": round(age / med, 1) if age is not None and med else None,
            "verdict": "closed" if closed else verdict(age, med, p90) if stage else "unknown",
            "blocker": None if closed else blocker(b), "eta_s": None if closed or est is None else round(est, 1),
            "eta_at": None if closed or est is None else c.iso(now + est), "unread": [] if closed else unread}


def read(p, days=DAYS):
    """(stage stats, {task: marks}, {id: brief}). The marks reach back to the oldest open task's creation. A ledger that
    cannot be read raises: "no marks" would read as "nothing is slow"."""
    briefs = {b.id: b for b in c.load_briefs(p)}
    made = [str(b.meta["created"]) for b in briefs.values() if b.status in LISTED and b.meta.get("created")]
    return (*flowreport.stage_marks(p, days, min(made, default="")), briefs)


def report(p, ids=None, days=DAYS, got=None):
    """Rows (KEYS) for the named tasks that have a brief or a ledger mark, or, with no ids, for every listed open task
    that has left the wait stage. `got`: read()'s answer, when the caller has it; without it, raises as read() does."""
    stats, marks, briefs = read(p, days) if got is None else got
    now = c.clock().timestamp()
    if ids:
        want = [i.upper() for i in ids]
        for tid in want:  # an archived or lone brief the listing missed
            if tid not in briefs:
                try:
                    briefs[tid] = c.find_brief(p, tid)
                except Exception:
                    briefs[tid] = None
        return [_row(t, briefs.get(t), marks.get(t, {}), stats, now) for t in want if briefs.get(t) or marks.get(t)]
    rows = [_row(t, b, marks.get(t, {}), stats, now) for t, b in briefs.items() if b.status in LISTED]
    return [r for r in rows if r["stage"] not in (None, "wait") and r["verdict"] in ("past median", "past p90")]


def _dur(s):
    return "?" if s is None else f"{s:.0f}s" if s < 120 else f"{s / 60:.0f}m" if s < 7200 else f"{s / 3600:.1f}h"


def lines(r):
    """One task's answer as text."""
    head = f"{r['id']}" + (f" [{r['status']}] {c.fit(c.plain(r['title'] or ''), 80)}" if r["status"] else "")
    if r["verdict"] == "closed":
        return [head, "  closed: nothing is running"]
    if r["stage"] is None:
        return [head, "  stage: unknown (no ledger mark places it in a stage: nothing is guessed)"]
    out = [head, f"  stage: {r['stage']}, {_dur(r['age_s'])} in it (since {r['since']})"]
    if r["median_s"] is None:
        out.append("  typical: none (no task closed in the window went through this stage)")
    else:
        x = f"{r['x_median']:.1f}x median, " if r["x_median"] is not None else ""
        out.append(f"  typical: median {_dur(r['median_s'])}, p90 {_dur(r['p90_s'])} over {r['n']} task(s): {x}{r['verdict']}")
    out.append(f"  blocker: {r['blocker'] or 'none recorded in its brief'}")
    if r["eta_s"] is None:
        out.append("  ETA: unknown (no typical for its stage)")
    else:
        late = " at least" if r["verdict"] in ("past median", "past p90") else ""
        gap = f"; no median for {', '.join(r['unread'])}, their time is not counted" if r["unread"] else ""
        out.append(f"  ETA:{late} {_dur(r['eta_s'])} ({r['eta_at']}), the remaining stages' medians{gap}")
    return out


def _flame(tid):
    """T-13815: the task's stages as sampo flame sampled them (prof.stage_lines: wall, top functions, waits), [] when no
    sample names it or the samples can't be read."""
    try:
        from sampo import prof
        return prof.stage_lines(tid)
    except Exception:  # noqa: BLE001: the samples are an extra; slow answers without them
        return []


def cmd_slow(args):
    from sampo import cli
    p = cli.resolve(args)
    days = args.days if args.days and 0 < args.days <= MAX_DAYS else DAYS  # inf, nan and overflowing windows too
    try:
        got = read(p, days)
    except Exception as e:  # whatever broke the read, say it: never an empty answer
        print(f"sampo: slow: the ledger or briefs could not be read: {c.plain(f'{type(e).__name__}: {e}')[:200]}", file=sys.stderr)
        return 1
    rows = report(p, [args.id] if args.id else None, days, got)
    if args.id:
        if not rows:
            print(f"sampo: {c.plain(str(args.id))[:60]}: no brief and no ledger mark for it", file=sys.stderr)
            return 1
        row = dict(rows[0], flame=_flame(rows[0]["id"]))
        cli.out(args, row, "\n".join(lines(rows[0]) + (["Where its processes spent the time (sampled by sampo flame):"]
                                                        + [f"  {x}" for x in row["flame"]] if row["flame"] else [])))
        return 0
    rows.sort(key=lambda r: (-(r["x_median"] or 0), r["id"]))
    text = "\n".join(l for r in rows[:MAX_LINES] for l in lines(r)) if rows else "No open task is past its stage's median."
    if len(rows) > MAX_LINES:
        text += f"\n... and {len(rows) - MAX_LINES} more (--json lists all)"
    # Match the detail schema without rescanning the profile store per open task.
    # null means "not sampled here", while [] in a detail means "no samples found".
    for row in rows:
        row["flame"] = None
    cli.out(args, {"days": days, "stages": got[0], "tasks": rows}, text)
    return 0
