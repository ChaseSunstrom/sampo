"""T-10637: `sampo eta [--since SHA] [--days N] [--json]`, a measured completion estimate and the next bottleneck, read off
the ledger the way `sampo slow` reads it. No model call, nothing written.
  speed      tasks closed done in the last 24 h, and a day over the window: the number no batch or train size moves.
  queue      the open tasks in a run state (planned, active, verifying).
  landing    per task landed in the window: the seconds from its task_new to its last lane_landed (the wait the lead
             sees). Median, p90 and n. Below MIN_SAMPLES the numbers are a count, not an estimate, and it says so.
  finish     the open queue divided by the landed rate over the window: how long the queue takes to clear at the pace
             it has landed. None below MIN_SAMPLES landed tasks.
  round      the land lock's live holder (its pid and start time): the round's elapsed time against the median of the
             land_train rounds that landed lanes in the window. None when no round holds the lock.
  stages     each stage's share of the total wait over the tasks closed in the window (wait, build, review, land, close):
             the top three. The next bottleneck is the first of them.
  since      with --since SHA: the landed samples before and after that commit's time, each with its median, and the
             change between the two medians.
Read-only: a missing ledger or brief set is an error (exit 1), an empty one reads as zero samples."""
import os
import re
import statistics
import sys

from sampo import core as c
from sampo import flowreport

DAYS = 30
MAX_DAYS = 3650
MIN_SAMPLES = 20  # below this, a median is a count of what landed, not an estimate
TOP = 3  # stages named by the bottleneck line
RUN_STATES = ("planned", "active", "verifying")  # c.RUNNABLE
# the stage a pair of marks spans, in pipeline order (flowreport's stage names, with the same marks)
PAIRS = (("wait", "task_new", "focus"), ("build", "focus", "builder_mark"), ("review", "builder_mark", "accepted"),
         ("land", "accepted", "lane_landed"), ("close", "lane_landed", "task_done"))
KINDS = flowreport.MARK_KINDS + ("land_train",)


def _stats(xs):
    if not xs:
        return {"n": 0, "median_s": None, "p90_s": None}
    return {"n": len(xs), "median_s": round(statistics.median(xs), 1), "p90_s": round(flowreport._p90(xs), 1)}


def _holder(p):
    """Report only a held lock. Inspect the mark on the same open descriptor."""
    import fcntl
    try:
        with open(os.path.join(p.dir, "land", ".lock"), "rb") as f:
            try:
                fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                from sampo import train
                return train._land_holder(f.fileno())
    except OSError:
        pass
    return None


def _commit_time(p, sha):
    """The epoch of commit `sha` in the project's repo; ValueError when git does not know it."""
    if sha.startswith("-") or not re.fullmatch(r"[\w.~^/-]{1,200}", sha):  # an option (--output=…) is never a commit
        raise ValueError(f"not a commit: {c.plain(sha)[:60]!r}")
    out = c._git(p.root, "show", "-s", "--format=%ct", f"{sha}^{{commit}}", timeout=10, fail="").strip()
    if not out.isdigit():
        raise ValueError(f"no commit {c.plain(sha)[:60]!r} in this repo")
    return float(out)


def compute(p, days=DAYS, since=None, now=None):
    """The estimate over the last `days` days (see the module doc). `since`: a commit SHA whose time splits the landed
    samples into before and after; `now`: the clock (an epoch), for tests. Raises ValueError for an unknown SHA."""
    now = c.clock().timestamp() if now is None else now
    start = now - days * 86400
    cut = _commit_time(p, since) if since else None
    briefs = c.load_briefs(p)
    queue = sum(1 for b in briefs if b.status in RUN_STATES)
    evs = c.ledger_events(p, KINDS, since=c.iso(start - flowreport.LOOKBACK_DAYS * 86400))
    marks = flowreport._marks(evs)
    landed = []  # (epoch of its landing, seconds from its task_new to that landing)
    for m in marks.values():
        t = m.get("lane_landed")
        if t is not None and t >= start and "task_new" in m:
            landed.append((t, t - m["task_new"]))
    secs = [s for _, s in landed]
    landing = _stats(secs)
    rate = len(secs) / (days * 86400) if secs else 0.0  # landed tasks per second over the window
    finish = None
    if len(secs) >= MIN_SAMPLES and queue:
        finish = round(queue / rate, 1)
    # T-14452: the one speed number. Tasks closed done, each member of a batch by its own close: neither a bigger batch nor a
    # bigger train moves it, only finished work does: a task reopened since is not done. The last day is a whole day whatever
    # the window, and a project younger than the window is averaged over its own days
    again = {b.id for b in briefs if b.status not in c.CLOSED}
    closes = [m["task_done"] for tid, m in marks.items() if "task_done" in m and tid not in again]
    first = min([t for m in marks.values() for t in m.values()]
                + [t.timestamp() for b in briefs if (t := c.parse_ts(b.meta.get("created") or ""))], default=start)
    span = min(days, max((now - first) / 86400, min(days, 1.0)))
    speed = {"last_day": sum(t >= now - 86400 for t in closes), "per_day": round(sum(t >= start for t in closes) / span, 1),
             "days": round(span, 1)}
    total = {k: 0.0 for k, _, _ in PAIRS}
    for m in marks.values():
        if m.get("task_done", 0) < start:
            continue
        for k, a, b in PAIRS:
            if a in m and b in m and m[b] >= m[a]:
                total[k] += m[b] - m[a]
    grand = sum(total.values())
    stages = [{"stage": k, "share": round(v / grand, 3)} for k, v in sorted(total.items(), key=lambda kv: -kv[1])[:TOP]
              if v > 0] if grand else []
    rounds = []  # the land_train rounds in the window that landed lanes: their wall seconds
    for e in evs:
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        t = flowreport._t(e.get("ts"))
        if e.get("event") == "land_train" and t is not None and t >= start and d.get("lanes") \
                and isinstance(d.get("seconds"), (int, float)):
            rounds.append(float(d["seconds"]))
    held = _holder(p)
    rnd = {"running": held is not None, "elapsed_s": round(now - held[1], 1) if held else None,
           "median_s": _stats(rounds)["median_s"], "n": len(rounds)}
    out = {"days": days, "queue": queue, "speed": speed, "landing": landing, "min_samples": MIN_SAMPLES,
           "enough": landing["n"] >= MIN_SAMPLES, "finish_s": finish, "round": rnd, "stages": stages,
           "bottleneck": stages[0]["stage"] if stages else None, "since": since}
    if cut is not None:
        before = [s for t, s in landed if t < cut]
        after = [s for t, s in landed if t >= cut]
        b, a = _stats(before), _stats(after)
        delta = None
        if b["median_s"] and a["median_s"] is not None:
            delta = round((a["median_s"] - b["median_s"]) / b["median_s"] * 100, 1)
        out["delta"] = {"before": b, "after": a, "pct": delta, "at": c.iso(cut)}
    return out


def _dur(s):
    return "?" if s is None else f"{s:.0f}s" if s < 120 else f"{s / 60:.0f}m" if s < 7200 else f"{s / 3600:.1f}h"


def lines(r):
    ld = r["landing"]
    few = "" if r["enough"] else f" (below {r['min_samples']} samples: a count, not an estimate)"
    out = [f"Speed: {r['speed']['last_day']} task(s) done in the last 24 h, against {r['speed']['per_day']:g} a day over "
           f"{r['speed']['days']:g} d",
           f"Queue: {r['queue']} open task(s) in {'/'.join(RUN_STATES)}"]
    if ld["n"]:
        out.append(f"Time to land ({r['days']} d window, task made to lane landed): n={ld['n']}, median "
                   f"{_dur(ld['median_s'])}, p90 {_dur(ld['p90_s'])}{few}")
    else:
        out.append(f"Time to land ({r['days']} d window): no task landed in the window")
    if r["finish_s"] is not None:
        out.append(f"Finish: the open queue clears in about {_dur(r['finish_s'])} at the landed pace")
    else:
        out.append(f"Finish: no estimate (needs {r['min_samples']} landed tasks and an open queue; {ld['n']} landed)")
    rd = r["round"]
    if rd["running"]:
        med = f"median {_dur(rd['median_s'])} over {rd['n']} round(s)" if rd["n"] else "no median yet"
        out.append(f"Train round: running {_dur(rd['elapsed_s'])}, {med}")
    else:
        med = f"median {_dur(rd['median_s'])} over {rd['n']} round(s)" if rd["n"] else "no rounds in the window"
        out.append(f"Train round: none running ({med})")
    if r["stages"]:
        top = ", ".join(f"{s['stage']} {s['share'] * 100:.0f}%" for s in r["stages"])
        out.append(f"Bottleneck (share of total wait, closed tasks): {top}")
    else:
        out.append("Bottleneck: no closed task in the window")
    if "delta" in r:
        d = r["delta"]
        pct = "no change to show" if d["pct"] is None else f"{d['pct']:+.1f}%"
        out.append(f"Since {r['since'][:12]} ({d['at'][:16]}Z): before n={d['before']['n']} median "
                   f"{_dur(d['before']['median_s'])}; after n={d['after']['n']} median {_dur(d['after']['median_s'])}; "
                   f"{pct}")
    return out


def cmd_eta(args):
    from sampo import cli
    p = cli.resolve(args)
    days = args.days if args.days and 0 < args.days <= MAX_DAYS else DAYS  # inf, nan and overflowing windows too
    since = (args.since or "").strip() or None
    try:
        r = compute(p, days, since)
    except ValueError as e:
        print(f"sampo: eta: {c.plain(str(e))[:200]}", file=sys.stderr)
        return 1
    except Exception as e:  # whatever broke the read, say it: never an empty answer
        print(f"sampo: eta: the ledger or briefs could not be read: {c.plain(f'{type(e).__name__}: {e}')[:200]}", file=sys.stderr)
        return 1
    r["days"] = days
    cli.out(args, r, "\n".join(lines(r)))
    return 0
