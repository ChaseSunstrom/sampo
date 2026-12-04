"""T-7047: circuit breakers. The lane-recover loop that repeats for one task stops itself and files one task; every other
pipeline stage is bounded by its stage deadline (each run is stopped and the caller moves on), not by a repeat counter.

Two breakers:
  - the lane breaker: five lane_recover events for one task within six hours, with no new commit on its lane, trip it.
    check() reads the ledger tail (never more than TAIL lines) and refuses to count usage-limit waits (EXEMPT_CAUSES) or
    other tasks. A new tip resets it, because the events of an older tip no longer match. guard() is the call a recover
    makes before it acts: a tripped breaker files one task (trip()) and refuses with the reason.
  - the stage deadline: every pipeline stage (land, review, replay, verify, ship) gets a deadline of FACTOR times its own
    p90 of stage_timed secs, or DEFAULT_S when it has no history. A stage past its deadline is stopped (Deadline.stop),
    recorded as stage_stopped, and the caller moves on to the next item. Stopped runs don't feed the p90."""
import contextlib
import math
import subprocess
import time

from sampo import core as c

TRIP_N = 5  # lane_recover events for one task that trip its breaker
WINDOW_S = 6 * 3600  # those events are counted over this many seconds
TAIL = 5000  # a check reads at most this many ledger lines, kind-filtered within them (the same bound fm next reads)
EXEMPT_CAUSES = ("usage_limit",)  # a usage-limit wait is a wait for the window to reset, never a loop
FACTOR = 2  # a stage's deadline is this times its own p90
BACKOFF_MAX = 4  # a backed-off deadline (after a stopped run) never exceeds this many times the stage's default
# with no history, seconds: replay is two halves of 600 s each (the chunk limit before the deadlines); ship covers the affected
# run's ceiling (release.AFFECTED_CEIL), so the default never cuts a run its own sizing allows
DEFAULT_S = {"land": 1800, "review": 1200, "replay": 1200, "verify": 900, "ship": 1500}
STAGES = tuple(DEFAULT_S)


def _epoch(ts):
    at = c.parse_ts(ts) if ts else None
    return at.timestamp() if at else None


def _now():
    return time.monotonic()  # a deadline is a span: a wall-clock step (NTP, DST) must not stop or extend it


def tip(main, branch):
    """The newest commit on a lane branch that is not a WIP commit: the builder's own work. resume commits a dirty
    lane's work as WIP before it records the tip, so the WIP commit must not reset the breaker. None when there is no
    such branch (or it holds nothing but WIP)."""
    if not branch:
        return None
    for attempt in (1, 2):  # T-7047 review: one slow git is asked again, since an event recorded with no tip never counts
        try:
            r = subprocess.run(["git", "-C", main, "log", "-1", "--format=%H", "--invert-grep", "--grep=^WIP:", branch, "--"],
                               capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
            break
        except subprocess.TimeoutExpired:
            if attempt == 2:
                return None
        except OSError:  # the recover and resume that ask never fail for git: no tip is known
            return None
    return r.stdout.strip() or None if r.returncode == 0 else None


def _recoveries(p, tid, at, tip_now):
    """(epoch, data) of the counted lane_recover events for tid: not older than WINDOW_S before at, not an exempt cause, and
    on the tip the lane is at now (when it is known). Reads the ledger tail only."""
    rows = []
    for e in c.ledger_tail(p, n=TAIL, kinds=("lane_recover",)):
        if not isinstance(e, dict) or e.get("task") != tid:
            continue
        data = e.get("data")
        if not isinstance(data, dict) or data.get("cause") in EXEMPT_CAUSES:  # a hand-edited row is no recover
            continue
        t = _epoch(e.get("ts"))
        if t is None or t < at - WINDOW_S:  # a stamp after the check's clock (a clock step back) still counts
            continue
        if tip_now is not None and data.get("tip") != tip_now:  # a new tip resets: an older tip's events don't count
            continue
        rows.append((t, data))
    return rows


def check(p, tid, tip=None, now=None):
    """The reason the lane breaker is open for tid, or None. now defaults to the project clock. T-7047 review: with no tip
    (the lane's git timed out or its branch is gone) every recover in the window counts, whatever its tip: a loop must
    not go unbounded just because git is slow. The tip filter applies only when the tip is known."""
    at = now if now is not None else c.clock().timestamp()
    rows = _recoveries(p, tid, at, tip)
    if len(rows) < TRIP_N:
        return None
    return (f"circuit breaker open on {tid}: {len(rows)} lane recoveries in {WINDOW_S // 3600} h with no new commit "
            f"(trips at {TRIP_N}); a person reads the lane, then fixes the loop")


def trip(p, tid, reason, now=None, tip=None):
    """File the one task for an open breaker (a capture; a repeat of the same trip files nothing new). Returns its brief.
    tip: the tip check() counted, so the key's 'since' is that tip's first recover (a trip on a new tip is a new key)."""
    from sampo import eco
    at = now if now is not None else c.clock().timestamp()
    rows = _recoveries(p, tid, at, tip)
    first = min((t for t, _ in rows), default=at)
    key = f"Circuit breaker tripped on {tid} (since {c.iso(first)})"
    text = f"{key}: {reason}. Find what loops and fix it, test-first."
    b, _ = eco.capture_once(p, text, "FIX", "discovered", key=key, trigger="breaker", budget=False,
                             new=True)  # never joins another's: no open-rule join, no budget hold
    c.log_event(p, "breaker_trip", task=tid, data={"reason": reason, "filed": b.id})
    return b


def filed(p, tid):
    """The captured tasks a breaker filed for tid."""
    prefix = f"Circuit breaker tripped on {tid} "
    return [b for b in c.load_briefs(p) if prefix in b.section("Raw request")]


def guard(p, tid, tip=None, now=None):
    """What a recover calls before it acts: a tripped breaker files its task and raises the reason."""
    reason = check(p, tid, tip=tip, now=now)
    if reason is None:
        return
    trip(p, tid, reason, now=now, tip=tip)
    raise c.PolicyError(reason)


def p90(xs):
    """The nearest-rank 90th percentile of a non-empty list."""
    s = sorted(xs)
    return s[max(0, math.ceil(0.9 * len(s)) - 1)]


def runs(p, stage):
    """(secs, stopped) of the stage's runs in ledger order, newest last; none for no project (a caller's
    c.find_project(main) found none: lanepilot's land on a folder no project holds)."""
    out = []
    if p is None:
        return out
    for e in c.ledger_tail(p, n=TAIL, kinds=("stage_timed",)):
        d = e.get("data") if isinstance(e, dict) else None
        if not isinstance(d, dict):  # a hand-edited row is no run
            continue
        secs = d.get("secs")
        if d.get("stage") == stage and d.get("ran") is not False and isinstance(secs, (int, float)) and secs > 0:
            out.append((float(secs), bool(d.get("stopped"))))
    return out


def history(p, stage):
    """The seconds of the stage's runs that finished (a stopped run is censored, so it doesn't count)."""
    return [s for s, stopped in runs(p, stage) if not stopped]


def limit_s(p, stage):
    """The deadline of a stage, in seconds: FACTOR times its p90 of finished runs when there are any, else DEFAULT_S. A
    run stopped at its limit is no sample (its time is only a lower bound), but the run after it gets FACTOR times the
    stopped run's time, so a stage that always runs past its limit backs off until one run finishes."""
    if stage not in DEFAULT_S:
        raise ValueError(f"no such stage: {stage}")
    rs = runs(p, stage)
    xs = [s for s, stopped in rs if not stopped]
    base = FACTOR * p90(xs) if xs else float(DEFAULT_S[stage])
    if rs and rs[-1][1]:  # the newest run was stopped: back off until a run finishes, up to BACKOFF_MAX default limits
        base = max(base, min(FACTOR * rs[-1][0], BACKOFF_MAX * DEFAULT_S[stage]))
    return base


class Deadline:
    """One run of a stage: remaining() is what a subprocess timeout takes; expired() and stop() are what a loop checks."""

    def __init__(self, p, stage, tid=None, ran=True):
        self.p, self.stage, self.tid = p, stage, tid
        self.limit = limit_s(p, stage)
        self.start = _now()
        self.stopped = False
        self.ran = ran  # T-7047 review: False until the stage does paid work; a run that did none is no p90 sample

    def elapsed(self):
        return _now() - self.start

    def remaining(self):
        return max(1.0, self.limit - self.elapsed())

    def expired(self):
        return self.elapsed() >= self.limit

    def stop(self, why=""):
        """The stage is stopped at its deadline: recorded, once, and the caller goes on to the next item."""
        if self.stopped:
            return
        self.stopped = True
        c.log_event(self.p, "stage_stopped", task=self.tid, data={
            "stage": self.stage, "limit": round(self.limit, 1), "secs": round(self.elapsed(), 1), "why": why})


def cut(d, sweep_end=None):
    """A monotonic end time for a check that takes one: the stage's remaining time, or the sooner of that and a sweep's end."""
    end = time.monotonic() + d.remaining()
    return end if sweep_end is None else min(end, sweep_end)


@contextlib.contextmanager
def stage(p, name, tid=None, ran=True):
    """One run of a stage, logged at its end. ran=False opens a stage that may do no paid work (a review answered from the
    verdict cache): the caller sets d.ran when it does, and a run left unset is logged as no sample (runs() skips it)."""
    d = Deadline(p, name, tid, ran)
    try:
        yield d
    finally:
        if p is not None:  # no project, no ledger: the run keeps its default deadline and leaves no sample
            c.log_event(p, "stage_timed", task=tid, data={"stage": name, "secs": round(d.elapsed(), 3),
                                                         "limit": round(d.limit, 1), "stopped": d.stopped, "ran": d.ran})
