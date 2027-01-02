"""T-7047: circuit breakers. The lane-recover loop that repeats for one task stops itself and files one task; every other
pipeline stage is bounded by its stage deadline (each run is stopped and the caller moves on), not by a repeat counter.

Two breakers:
  - the lane breaker: five lane_recover events for one task within six hours, with no new commit on its lane, trip it.
    check() reads the ledger tail (never more than TAIL lines) and refuses to count usage-limit waits (EXEMPT_CAUSES) or
    other tasks. A new tip resets it, because the events of an older tip no longer match. guard() is the call a recover
    makes before it acts: a tripped breaker files one task (trip()) and refuses with the reason.
  - the stage deadline: every pipeline stage (land, review, replay, verify, ship) gets a deadline of FACTOR times its own
    p90 of stage_timed secs, and at least DEFAULT_S until it has MIN_RUNS finished runs. A stage past its deadline is stopped (Deadline.stop),
    recorded as stage_stopped, and the caller moves on to the next item. Stopped runs don't feed the p90."""
import contextlib
import ipaddress
import math
import os
import socket
import subprocess
import time
import urllib.parse

from sampo import core as c

TRIP_N = 5  # lane_recover events for one task that trip its breaker
WINDOW_S = 6 * 3600  # those events are counted over this many seconds
TAIL = 5000  # a check reads at most this many ledger lines, kind-filtered within them (the same bound fm next reads)
EXEMPT_CAUSES = ("usage_limit",)  # a usage-limit wait is a wait for the window to reset, never a loop
FACTOR = 2  # a stage's deadline is this times its own p90
MIN_RUNS = 5  # T-14758: finished runs before a stage's own p90 may set a deadline shorter than its default
BACKOFF_MAX = 4  # a backed-off deadline (after a stopped run) never exceeds this many times the stage's default
# with no history, seconds: replay is two halves of 600 s each (the chunk limit before the deadlines); ship covers the affected
# run's ceiling (release.AFFECTED_CEIL), so the default never cuts a run its own sizing allows
DEFAULT_S = {"land": 1800, "review": 1200, "replay": 1200, "verify": 900, "ship": 1500}
STAGES = tuple(DEFAULT_S)
# T-12830: a lens reviewer on a local model (claude children routed to a non-Anthropic endpoint) runs several times slower
# than on Claude: a real adversary lens took 1,315 s on qwen4-35b under the run's load (2026-12-11), and the 600 s wall
# cut every one that night. The review stage gets room for one lens group plus its one escalation.
LOCAL_LENS_WALL_S = 2700
LOCAL_FLOOR_S = {"review": 2 * LOCAL_LENS_WALL_S}


def _host_of(url):
    """T-12978: the lowercase host of a URL with a trailing dot dropped (api.anthropic.com. is api.anthropic.com);
    "" when there is none or the URL does not parse."""
    try:
        return (urllib.parse.urlsplit(str(url or "").strip()).hostname or "").lower().rstrip(".")
    except ValueError:
        return ""


def router_host(env=None):
    """T-12934: the host ANTHROPIC_BASE_URL names when it is not Anthropic's (a local router on 127.0.0.1 or a LAN model),
    else "". Its claude children need this host reachable, sandbox or not (the sandbox opens it only when it is local)."""
    host = _host_of((os.environ if env is None else env).get("ANTHROPIC_BASE_URL"))
    return host if host and host != "anthropic.com" and not host.endswith(".anthropic.com") else ""


def routed_local(env=None):
    """T-12830: True when this process's claude children go to a non-Anthropic endpoint (ANTHROPIC_BASE_URL names
    another host: a local or LAN model router), whatever model name they ask for. A paid hosted gateway counts too:
    the budget path asks unmetered_model, which is stricter."""
    return bool(router_host(env))


def child_context(env):
    """Set the route policy on an already copied Claude child environment."""
    if routed_local(env):
        env["CLAUDE_CODE_DISABLE_1M_CONTEXT"] = "1"
    return env


def local_endpoint(env=None):
    """T-12978: True when this process's claude children reach a model on this machine or the LAN: a loopback, private
    or link-local address, a dotless or .local name, or a host configured as a non-Claude model. This is a locality test only. A local router can forward to a paid backend."""
    host = _host_of((os.environ if env is None else env).get("ANTHROPIC_BASE_URL"))
    if not host:
        return False
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        addr = None
    if addr is None:  # the integer, hex and short IPv4 spellings libc reads (134744072 is 8.8.8.8): judged by that address
        try:
            addr = ipaddress.IPv4Address(socket.inet_aton(host))
        except (OSError, ValueError):
            addr = None
    if addr is not None:
        if addr.version == 6 and addr.ipv4_mapped is not None:
            addr = addr.ipv4_mapped
        return addr.is_loopback or addr.is_private or addr.is_link_local
    if "." not in host or host.endswith(".local"):
        return True
    return host in _configured_hosts()


def unmetered_model(env=None):
    """Only an explicitly identified self-hosted inference endpoint can bypass the planning cap.
    Bind the entire URL including port and path, since other routes can proxy paid models."""
    env = os.environ if env is None else env
    url = env.get("ANTHROPIC_BASE_URL")
    # CLI startup moves SAMPO_ values to FOREMAN_. An explicit empty declaration disables the exemption.
    declared = env.get("SAMPO_UNMETERED_MODEL_URL", env.get("FOREMAN_UNMETERED_MODEL_URL"))
    if not url or url != declared or not router_host(env):
        return False
    try:
        parsed = urllib.parse.urlsplit(url)
        if (parsed.scheme not in ("http", "https") or parsed.username is not None or parsed.port == 0
                or parsed.query or parsed.fragment):
            return False
    except ValueError:
        return False
    return local_endpoint(env)


def _configured_hosts():
    """T-12978: the hosts of the local model servers and of each configured model that is not Claude. An unreadable
    models.json leaves only the local servers, so a LAN host there is charged to the Claude caps (fails closed)."""
    from sampo import models
    hosts = {_host_of(url) for _name, url in models.LOCAL}
    try:
        _default, profiles = models.configured()
    except models.ModelError:
        return hosts
    for prof in (profiles or {}).values():
        if isinstance(prof, dict) and not models.is_claude(prof):
            hosts.add(_host_of(prof.get("base_url")))
    return hosts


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
            r = subprocess.run(c.git_argv(main, "log", "-1", "--format=%H", "--invert-grep", "--grep=^WIP:", branch, "--"),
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


def _seconds(value):
    """Accept a positive ledger duration only if it and its backoff fit in a float."""
    if type(value) not in (int, float) or not value > 0:
        return None
    try:
        seconds = float(value)
    except OverflowError:
        return None
    return seconds if math.isfinite(FACTOR * seconds) else None


def runs(p, stage):
    """(secs, stopped, limit) of the stage's runs in ledger order, newest last; limit is the deadline the run ran under
    (None when its row has none). None for no project (a caller's c.find_project(main) found none: lanepilot's land on a
    folder no project holds)."""
    out = []
    if p is None:
        return out
    for e in c.ledger_tail(p, n=TAIL, kinds=("stage_timed",)):
        d = e.get("data") if isinstance(e, dict) else None
        if not isinstance(d, dict):  # a hand-edited row is no run
            continue
        if d.get("stage") != stage:
            continue
        limit = _seconds(d.get("limit"))
        # Older replay timeouts left ran=False because the replay never returned.
        # Only an explicit stop with a valid deadline can supply censored evidence.
        if d.get("ran") is False and not (stage == "replay" and d.get("stopped") is True and limit is not None):
            continue
        if stage == "land" and e.get("task") and not d.get("stopped"):
            # Older task-specific timings mixed quick refusals and successful accepts.
            if type(d.get("exit")) is not int or d["exit"] != 0:
                continue
        secs = _seconds(d.get("secs"))
        if secs is not None:
            out.append((secs, bool(d.get("stopped")), limit))
    return out


def limit_s(p, stage):
    """The deadline of a stage, in seconds: FACTOR times its p90 of finished runs, and no less than DEFAULT_S
    until there are MIN_RUNS of them. A stopped run is excluded from p90. Back off from the larger of elapsed seconds and the recorded limit.
    This covers both a late stop and a cut at half the limit in split replay. Cap the backoff at BACKOFF_MAX
    default windows and retain the normal base if it is higher."""
    if stage not in DEFAULT_S:
        raise ValueError(f"no such stage: {stage}")
    rs = runs(p, stage)
    xs = [s for s, stopped, _ in rs if not stopped]
    base = float(FACTOR * p90(xs)) if xs else 0.0
    # T-14758: a few quick runs (one short review) gave the next one seconds, and load cut it. T-15532: a review the budget
    # refused ends in seconds too, and eight of those gave a guard lane's reviewer 65 s: a review always has its default.
    if len(xs) < MIN_RUNS or stage == "review":
        base = max(base, float(DEFAULT_S[stage]))
    if rs and rs[-1][1]:  # the newest run was stopped: back off until a run finishes, up to BACKOFF_MAX default limits
        secs, _, lim = rs[-1]
        base = max(base, min(FACTOR * max(secs, lim or 0.0), BACKOFF_MAX * DEFAULT_S[stage]))
    if routed_local():  # T-12830: a local model's stage is never cut below the room its slower turns need
        base = max(base, float(LOCAL_FLOOR_S.get(stage, 0)))
    return base


class Deadline:
    """One run of a stage: remaining() is what a subprocess timeout takes; expired() and stop() are what a loop checks."""

    def __init__(self, p, stage, tid=None, ran=True):
        self.p, self.stage, self.tid = p, stage, tid
        self.limit = limit_s(p, stage)
        self.start = _now()
        self.stopped = False
        self.exit_code = None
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
        if self.p is None:  # a detached accept keeps its deadline even without a project ledger
            return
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
            data = {"stage": name, "secs": round(d.elapsed(), 3), "limit": round(d.limit, 1),
                    "stopped": d.stopped, "ran": d.ran}
            if d.exit_code is not None:
                data["exit"] = d.exit_code
            c.log_event(p, "stage_timed", task=tid, data=data)
