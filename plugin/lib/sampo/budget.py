"""fm budget (T-0227): bounded use of model work, not avoidance. Everything Sampo spawns — tool-less children (fm ideas,
oracle, research ask, evolve's mutation), headless replays (fm bench) and Claude's Agent subagents — records what it
cost in one global ledger (state/spend.jsonl: USD from claude's JSON result, tokens for subagents), and caps
(state/budget.json) refuse a command whose estimate would pass the per-command or the day's limit. Past 80% of weekly
usage (or 90% of the 5-hour window, the statusline's snapshot) every cap halves, like economy mode. Raising a cap isn't
blocked: it is recorded as a costly decision, which the user reviews (fm decide --review). Subagents have no token cap
(T-0320): they wait only while usage runs ahead of the week's pace or the 5-hour window is nearly spent."""
import bisect
import contextlib
import datetime
import glob
import json
import math
import os
import re
import threading
import time
import uuid

from sampo import core as c

DEFAULTS = {"day": 15.0, "run": 6.0}  # USD per day, USD per command
STOP_PERCENT = 80  # T-8478: the default weekly usage % a project stops at (stop_percent; sampo budget set --stop-percent)
PACE_FLOOR = 75  # weekly usage % below which subagents never wait for the pace (T-0364), when no horizon is set
SAMPLE_EVERY = 600  # T-3902: one weekly-usage sample per 10 min, from the statusline's snapshots
SAMPLE_KEEP = 1008  # the samples ring: a week of them (state/usage-samples.jsonl)
RATE_SPAN = 3 * 3600  # the recent burn rate: the last 3 h of this week's samples
PACE_HOLD = 1.5  # with a horizon, optional work waits while the recent rate is over this many times the allowance
HORIZON_FLOOR = 60  # T-8478: the horizon's pace hold starts at this weekly % at the default stop, moved up by the project's offset
_SAMPLE_LOCK = threading.Lock()


class BudgetError(ValueError):  # a ValueError: callers already turn those into a clean refusal
    pass


def _path(name):
    return os.path.join(c.state_dir(), name)


def caps():
    try:
        with open(_path("budget.json"), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    out = dict(DEFAULTS)
    for k, v in DEFAULTS.items():  # a corrupt or hand-edited file falls back per cap, never crashes or disables
        try:
            x = type(v)(data.get(k, v)) if isinstance(data, dict) else v
            out[k] = x if math.isfinite(x) and x >= 0 else v
        except (TypeError, ValueError, OverflowError):
            pass
    return out


def _raw():
    """budget.json as written (the caps and the horizon); {} when unreadable or not an object."""
    try:
        with open(_path("budget.json"), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def set_caps(**new):
    cur = caps()
    cur.update({k: v for k, v in new.items() if v is not None and k in DEFAULTS})
    os.makedirs(c.state_dir(), exist_ok=True)
    c.write_atomic(_path("budget.json"), json.dumps(dict(_raw(), **cur)))  # the horizon stays
    return cur


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def parse_until(text, now=None):
    """T-3902: `budget set --until`: an epoch or an ISO time (UTC when it says so, else local), 'reset' (the week's reset
    as the newest snapshot has it), or 'off' (None). A time already past is refused."""
    now = now or time.time()
    t = str(text or "").strip()
    if t.lower() in ("off", "none"):
        return None
    if t.lower() == "reset":
        return "reset"
    try:
        if re.fullmatch(r"\d+(\.\d+)?", t):
            at = float(t)
        else:
            at = datetime.datetime.fromisoformat(re.sub(r"\s*(UTC|GMT|Z)$", "+00:00", t, flags=re.I)).timestamp()
    except (ValueError, OverflowError):
        raise BudgetError(f"budget: --until is a time like 2026-11-11 07:00 UTC, an epoch, 'reset' or 'off', not {t!r}")
    if not math.isfinite(at) or at <= now:
        raise BudgetError(f"budget: the horizon {t!r} is not in the future")
    return at


def set_horizon(until):
    """T-3902: the usage horizon in budget.json: an epoch, 'reset', or None to clear it. Not a cap: it changes no limit."""
    data = _raw()
    if until is None:
        data.pop("until", None)
    else:
        data["until"] = until
    os.makedirs(c.state_dir(), exist_ok=True)
    c.write_atomic(_path("budget.json"), json.dumps(data))


def horizon(now=None):
    """T-3902: the usage horizon's epoch, or None: no horizon set, a horizon already past (the 75% floor again), or
    'reset' with no weekly reading to take the reset from."""
    now = now or time.time()
    at = _raw().get("until")
    if at == "reset":
        w = forecast(now).get("seven_day")
        at = w["resets_at"] if w else None
    return float(at) if _num(at) and at > now else None


def _today():
    return datetime.date.today().isoformat()  # the user's local day


def ledger(days=1):
    """The spend rows of the last `days` local days (of the newest 20,000). T-3580: read from a day before since by the
    rows' UTC stamps (a local day starts up to 14 h either side), not parsed whole: fm ui asked on every pane poll."""
    first = datetime.date.today() - datetime.timedelta(days=days - 1)
    since = first.isoformat()
    try:
        with open(_path("spend.jsonl"), "rb") as f:
            c._seek_since(f, (first - datetime.timedelta(days=1)).isoformat().encode())
            lines = f.read().splitlines()[-20000:]
    except OSError:
        return []
    out = []
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and str(e.get("day", "")) >= since:
            out.append(e)
    return out


_LOCK, _FLIGHT = threading.RLock(), {}  # T-2292: sessions running at once under one process, by feature


@contextlib.contextmanager
def reserve(feature, est, smaller=""):
    """One session's spend slot: the check counts `est` for this session and for each one still running (their cost
    isn't in the ledger yet), under a lock so parallel sessions can't all pass the same headroom. Record inside the block."""
    with _LOCK:
        check(feature, est * (_FLIGHT.get(feature, 0) + 1), smaller)
        _FLIGHT[feature] = _FLIGHT.get(feature, 0) + 1
    try:
        yield
    finally:
        with _LOCK:
            _FLIGHT[feature] -= 1


def record(feature, usd=None, runs=1, tokens=None, project=None, detail="", minutes=None):
    with _LOCK:
        return _record(feature, usd, runs, tokens, project, detail, minutes)


RUN = {"usd": 0.0}  # T-2871: what this command has spent so far; one process is one command (no caller is a server)


def _record(feature, usd, runs, tokens, project, detail, minutes=None):
    feature = os.environ.get("FOREMAN_SPEND_AS") or feature  # T-3081: a Kalevala tower's job spends under Kalevala's line
    tower = os.environ.get("FOREMAN_SPEND_TOWER")  # T-3082: and its spend names the tower, so watch can read each tower's own
    if tower:
        detail = f"tower:{tower} {detail}"
    if usd:
        RUN["usd"] += usd
    e = {"ts": c.now(), "day": _today(), "feature": feature, "usd": round(usd, 4) if usd is not None else None,
         "runs": runs, "tokens": tokens, "project": project, "detail": c.fit(str(detail), 120)}
    if minutes:  # T-8996: the wall minutes the run took, for the payback meter (a row without it counts none)
        e["minutes"] = round(minutes, 2)
    os.makedirs(c.state_dir(), exist_ok=True)
    c.append_line(_path("spend.jsonl"), json.dumps(e) + "\n")
    return e


def spent(day_rows=None):
    rows = ledger() if day_rows is None else day_rows
    return (round(sum(e.get("usd") or 0 for e in rows), 4),
            sum(e.get("tokens") or 0 for e in rows if str(e.get("feature", "")).startswith("subagent")))


RECENT_RUNS, LEDGER_SCAN = 20, 200_000  # T-3984: a feature's runs averaged, and the ledger lines read back to find them


def _recent_runs(feature):
    """T-3984: the feature's last RECENT_RUNS recorded runs, read back through the ledger in growing windows as far as
    LEDGER_SCAN lines. The last 5000 lines alone missed a busy ledger's exam records (35k lines, none of them in that
    window), so the reserve fell back to a flat 0.50 per scenario against plain sessions that cost 0.006 to 0.135."""
    path, n = _path("spend.jsonl"), 5000
    while True:
        rows = c.tail_jsonl(path, n, raw=True)  # a torn line counts as read: only a short file ends the search
        found = [e for e in rows if isinstance(e, dict) and e.get("feature") == feature and e.get("usd") and e.get("runs")][-RECENT_RUNS:]
        if len(found) >= RECENT_RUNS or len(rows) < n or n >= LEDGER_SCAN:
            return found
        n = min(n * 4, LEDGER_SCAN)


def estimate(feature, runs, fallback):
    """USD for `runs` more runs of a feature: its recent mean cost per run, else the fallback per run."""
    recent = _recent_runs(feature)
    per = sum(e["usd"] for e in recent) / sum(e["runs"] for e in recent) if recent else fallback
    return round(per * runs, 4)


SNAP_SPAN = 6 * 3600  # T-2752: a snapshot this much older than the newest is another session's past, not the usage now


def _recent_snaps():
    """The newest statusline snapshots, newest first, none more than SNAP_SPAN older than the newest: another session's
    stale reading (a previous subscription's) must never stand in for this session's."""
    snaps = sorted(glob.glob(os.path.join(c.state_dir(), "sessions", "*.json")), key=os.path.getmtime)
    if not snaps:
        return []
    newest = os.path.getmtime(snaps[-1])
    return [s for s in reversed(snaps[-3:]) if newest - os.path.getmtime(s) <= SNAP_SPAN]


READ_STALE_S = 6 * 3600  # T-4669: a statusline reading this old is not the usage now (unknown, never over)


def _ago(s):
    """T-4669: how long before now a reading was taken, as a lean's line words it ('just now', '42 min ago', '3 h ago')."""
    if s < 60:
        return "just now"
    return f"{int(s // 60)} min ago" if s < 3600 else f"{s / 3600:.0f} h ago"


def reading(w, read, now=None):
    """T-4671: THE age rule, the one place it lives: every reader of a statusline figure asks here. One window of a
    snapshot ({used_percentage, resets_at}) that was read at epoch `read` gives (used %, its reset as epoch seconds or
    None), or None when it holds no figure. A window whose reset has passed reads 0 (it emptied since the snapshot); one
    read more than READ_STALE_S ago, whose reset (or whose lack of one) cannot say it still stands, gives used None:
    unknown, never over and never the old figure. A reset in milliseconds is read as the same instant in seconds."""
    now = now or time.time()
    w = w if isinstance(w, dict) else {}
    used, resets = w.get("used_percentage"), c.epoch_seconds(w.get("resets_at"))
    if not isinstance(used, (int, float)) or isinstance(used, bool):
        return None
    if resets is not None and resets <= now:
        return 0, resets
    return (None if now - read > READ_STALE_S else used), resets


def _windows(now=None):
    """T-4671: what the newest usable statusline snapshot says, through `reading`: {used: {window: %, week_gone: share
    of the week gone by}, resets: {window: epoch seconds}, read: when that snapshot was read, stale: {window: when the
    newest snapshot whose figure for it was too old to stand was read}}. `read` is None with no usable figure."""
    now, stale = now or time.time(), {}
    for path in _recent_snaps():
        try:
            with open(path, encoding="utf-8") as f:
                rl = json.load(f).get("rate_limits") or {}
            read = os.path.getmtime(path)
            out, resets = {}, {}
            for k in WINDOWS:
                got = reading(rl.get(k), read, now)
                if got is None:
                    continue
                if got[0] is None:
                    stale.setdefault(k, read)
                    continue
                out[k] = got[0]
                if got[1] is not None:
                    resets[k] = got[1]
                if k == "seven_day" and got[1] is not None and 0 < got[1] - now <= 7 * 86400:  # else pace unknown
                    out["week_gone"] = 1 - (got[1] - now) / (7 * 86400)
        except (OSError, ValueError, AttributeError):
            continue
        if out:
            return {"used": out, "resets": resets, "read": read, "stale": stale}
    return {"used": {}, "resets": {}, "read": None, "stale": stale}


def _limits():
    """T-4669: (rate_limits(), when the snapshot it comes from was read, as epoch seconds or None): see `reading`."""
    w = _windows()
    return w["used"], w["read"]


def unknown_why(window=None, now=None):
    """T-4671: why a usage figure is unknown although a statusline snapshot holds one, 'last read 9 h ago, over the 6 h a
    reading stands'; None when none does or the figure stands. `window` (five_hour, seven_day): that window's figure;
    none: every figure (none stands). What a reader shows beside 'unknown'."""
    now = now or time.time()
    w = _windows(now)
    if window:
        at = None if w["used"].get(window) is not None else w["stale"].get(window)
    else:
        at = None if w["used"] else max(w["stale"].values(), default=None)
    if at is None:
        return None
    return f"last read {_ago(now - at)}, over the {READ_STALE_S // 3600} h a reading stands"


def rate_limits():
    """{"five_hour": %, "seven_day": %, "week_gone": share of the week gone by} from the newest statusline snapshot
    that has any; a window whose reset time has passed reads as 0 (it emptied since the snapshot). T-4669: see _limits."""
    return _limits()[0]


WINDOWS = {"five_hour": 5 * 3600, "seven_day": 7 * 86400}


def forecast(now=None):
    """T-0973: per usage window in the newest statusline snapshot, {used, resets_at, projected (percent at reset at
    the pace so far), full_at (when it fills, if before the reset; else None)}. A straight line from the window's
    start: early in a window the projection swings, which the caller says. T-4671: the readings come through `reading`
    (_windows): one too old to stand, or whose reset has passed, gives no window (see unknown_why)."""
    now = now or time.time()
    w = _windows(now)
    out = {}
    for k, span in WINDOWS.items():
        used, resets = w["used"].get(k), w["resets"].get(k)
        if used is None or resets is None or not 0 < resets - now <= span:
            continue  # no reading that stands, a reset already past, or one too far out: no pace to tell
        gone = span - (resets - now)
        rate = used / gone if gone > 0 else 0  # percent per second so far
        full_at = now + (100 - used) / rate if rate and used < 100 else (now if used >= 100 else None)
        out[k] = {"used": used, "resets_at": resets, "projected": round(used + rate * (resets - now), 1),
                  "full_at": full_at if full_at is not None and full_at < resets else None}
    return out


def samples():
    """T-3902: the weekly usage samples, oldest first: {ts, used, resets} (the newest SAMPLE_KEEP; bad rows skipped)."""
    rows = []
    for e in c.tail_jsonl(_path("usage-samples.jsonl"), SAMPLE_KEEP):
        if isinstance(e, dict) and all(_num(e.get(k)) for k in ("ts", "used", "resets")):
            rows.append(e)
    return rows


def note_snapshot(rate_limits_obj, now=None):
    """T-3902: the statusline's snapshot adds this week's reading to the samples ring under the project's state: one row
    per SAMPLE_EVERY (a reading within that of the last row is not kept), the newest SAMPLE_KEEP kept. A reading of a
    week already reset, or with no reset time, is not a sample."""
    now = now or time.time()
    w = rate_limits_obj.get("seven_day") if isinstance(rate_limits_obj, dict) else None
    if not isinstance(w, dict):
        return
    used, resets = w.get("used_percentage"), c.epoch_seconds(w.get("resets_at"))  # T-4671: seconds or milliseconds
    if not _num(used) or not _num(resets) or not 0 < resets - now <= WINDOWS["seven_day"]:
        return
    path = _path("usage-samples.jsonl")
    with _SAMPLE_LOCK:
        last = c.tail_jsonl(path, 1)
        prev = last[-1].get("ts") if last and isinstance(last[-1], dict) else None
        if _num(prev) and 0 <= now - prev < SAMPLE_EVERY:
            return
        os.makedirs(c.state_dir(), exist_ok=True)
        c.append_line(path, json.dumps({"ts": round(now, 1), "used": used, "resets": int(resets)}) + "\n")
        with open(path, "rb") as f:
            lines = f.read().splitlines()
        if len(lines) > SAMPLE_KEEP:  # the ring: the newest rows only
            c.write_atomic(path, b"\n".join(lines[-SAMPLE_KEEP:]).decode("utf-8") + "\n")


def weekly_rate(now=None):
    """T-3902: this week's burn rate over the last RATE_SPAN, in % per hour: the change between its oldest and newest
    samples in that span. None when there are fewer than two of them, or they are under 15 min apart (a 1% step over a
    shorter span can't tell a rate)."""
    now = now or time.time()
    rows = [e for e in samples() if e["ts"] >= now - RATE_SPAN]  # no upper bound: a row stamped a tick ahead (rounding) still counts
    if not rows:
        return None
    same = [e for e in rows if e["resets"] == rows[-1]["resets"]]
    span = same[-1]["ts"] - same[0]["ts"]
    if len(same) < 2 or span < 900:
        return None
    return max(0.0, (same[-1]["used"] - same[0]["used"]) * 3600 / span)


def hours_to_cap(week, rate):
    """T-6221: the hours until the week reaches 100% at the recent burn rate (% per hour), or None: no weekly reading, an
    unknown rate, or a flat or falling week. An unknown rate never holds, as in pace()."""
    if not _num(week) or not _num(rate) or rate <= 0:
        return None
    return max(0.0, (100 - week) / rate)


def pace(week, now=None):
    """T-3902: the weekly pace against the horizon, or None (no horizon, or no weekly reading). allowance: the % per hour
    left for the hours to the horizon; rate: the recent burn (weekly_rate); projected: the % at the horizon at that rate;
    hold: the rate is over PACE_HOLD times the allowance (an unknown rate never holds), or the week is full."""
    now = now or time.time()
    until = horizon(now)
    if until is None or not _num(week):
        return None
    hours = (until - now) / 3600
    allowance = max(0.0, 100 - week) / hours
    rate = weekly_rate(now)
    return {"used": week, "rate": None if rate is None else round(rate, 3), "allowance": round(allowance, 3),
            "projected": None if rate is None else round(week + rate * hours, 1), "until": until,
            "hold": week >= 100 or (rate is not None and rate > PACE_HOLD * allowance)}


def weekly_lean(p=None):
    """T-3049: whether weekly usage leans the project (p, else the one holding the cwd): False once the user turned its
    pace off (sampo drive on --pace off: "remove the weekly usage 80% lean on this project specifically"); the 5-hour
    window and the spend caps still hold. No project, or an unreadable one, leans as before."""
    try:
        p = p or c.find_project(os.getcwd())
        return not (p and c.read_meta(p).get("pace_drops") is False)
    except Exception:
        return True


def stop_percent(p=None):
    """T-8478: the weekly usage percent past which the project leans (usage_high, subagent_pause) and no headless run
    starts (pilotsig.budget_high): the project's own setting (sampo budget set --stop-percent N), STOP_PERCENT when it
    has none. No project, or an unreadable one, gets the default."""
    try:
        p = p or c.find_project(os.getcwd())
        v = c.read_meta(p).get("usage_stop") if p else None
        if isinstance(v, (int, float)) and not isinstance(v, bool) and 1 <= v <= 100:
            return v
    except Exception:
        pass
    return STOP_PERCENT


def set_stop_percent(pct, p):
    """T-8478: the project's usage stop percent, 1 to 100 (sampo budget set --stop-percent N)."""
    if not (isinstance(pct, (int, float)) and math.isfinite(pct) and 1 <= pct <= 100):
        raise BudgetError(f"budget: --stop-percent is a percent from 1 to 100, not {pct!r}")
    c.update_meta(p, usage_stop=pct)


def usage_high(p=None):
    """'weekly usage 85% (read 3 h ago)' when the newest statusline snapshot is past the project's stop percent (80 by
    default) weekly or 90% of the 5-hour window, else None: the same thresholds as foreman-ui's economy mode (T-0198).
    The weekly rule skips a project that turned it off. T-4669: a reading past its reset or older than READ_STALE_S is
    unknown (None), and the line says when the figure was read."""
    u, read = _limits()
    note = f" (read {_ago(time.time() - read)})" if read is not None else ""
    if u.get("seven_day", 0) >= stop_percent(p) and weekly_lean(p):
        return f"weekly usage {u['seven_day']:g}%{note}"
    if u.get("five_hour", 0) >= 90:
        return f"5-hour usage {u['five_hour']:g}%{note}"
    return None


def subagent_pause(p=None):
    """Why subagents should wait, or None (T-0320): the 5-hour window at 90%+, or weekly usage ahead of the week's
    pace — more than 10 points past the share of the week gone by, never before 75% (the user, T-0364: "the budget
    stuff shouldn't matter until 75% usage") and never past 90%. T-8478: both bounds move with the project's stop
    percent (80 by default: 75 and 90 stay), so a project that stops at 95 waits no earlier than 90.
    Unknown usage never pauses. T-3902: with a horizon
    (budget set --until) the weekly part is the recent rate against the allowance to it instead: it holds while the
    rate is over PACE_HOLD times the allowance, and releases when it falls under, with no 75% floor."""
    u, read = _limits()
    note = f" (read {_ago(time.time() - read)})" if read is not None else ""  # T-4669: when the figure was read
    if u.get("five_hour", 0) >= 90:
        return f"5-hour usage {u['five_hour']:g}%{note}"
    week, gone = u.get("seven_day"), u.get("week_gone")
    if horizon() is not None:
        pc = pace(week)
        if pc and pc["hold"] and weekly_lean(p) and (week or 0) >= HORIZON_FLOOR + stop_percent(p) - STOP_PERCENT:  # T-8478: the project's stop moves the floor
            return (f"weekly usage {week:g}%{note}, {pc['rate'] or 0:g}%/h recent rate over the "
                    f"{pc['allowance']:g}%/h allowance")
        return None
    stop = stop_percent(p)  # T-8478: the default 80 keeps the bounds 75 and 90 (both shift by the project's offset)
    shift = stop - STOP_PERCENT
    if week is not None and week >= max(PACE_FLOOR + shift,
                                         min(90 + shift, 100 * gone + 10 if gone is not None else stop)) \
            and weekly_lean(p):  # the project lookup only once past the bar
        return f"weekly usage {week:g}%{note}" + (f" with {100 * gone:.0f}% of the week gone"
                                                  if gone is not None else "")
    return None


def degrade(p=None, feature=None):
    """T-0449: why optional work (the drive's side tasks, the friction pass, brainstorm deepening) is dropped, or None:
    the pace subagents wait on, or (T-1080, given a project) its spent risk budget. Never a cap: check() still refuses
    what's over one, and required gates still run. T-8996: given `feature` (a FEATURES name), a feature the payback meter
    turned down names that too, after the pace and the risk budget."""
    why = _degrade(p)
    return why or (turned_down(feature, p) if feature else None)


def _degrade(p=None):
    pace = None if p is not None and c.read_meta(p).get("pace_drops") is False else subagent_pause(p)  # T-2327
    if pace or p is None:
        return pace
    from sampo import risk
    return risk.slowed(p)


# T-8996: the payback meter. Each optional feature that spends model money: where its spend lands in spend.jsonl (the
# feature names `record` writes), the ledger events that measure it (kind, the outcome one credits, the data fields that
# credit it) and the cheapest setting it is turned down to. A feature whose events are never logged is "unmetered" and is
# never turned down: nothing then says it loses.
PAYBACK_DAYS = 14  # the window the meter reads
PAYBACK_MIN_RUNS = 5  # fewer recorded runs than this is under-sampled: too little to call a loss
PAYBACK_TTL = 3600  # seconds a reading stands before turned_down re-reads the ledger (given a project)
MINUTE_USD = 0.10  # one minute of a lane's wait, in USD
FIX_ROUND_USD, REVIEW_USD = 0.60, 0.15  # what one fix round / one review costs when the ledger holds no run of it
# what one outcome is worth: (the spend feature of the stage it saved: its mean run is the USD, the default when none
# ran, the minutes it saved)
OUTCOMES = {"fix_rounds_avoided": ("fix", FIX_ROUND_USD, 15.0), "reviews_skipped": ("audit", REVIEW_USD, 3.0),
            "first_passes_gained": ("fix", FIX_ROUND_USD, 15.0)}
FEATURES = {
    "review_lenses": {
        "spend": ("audit",), "cheapest": "the light lenses (intent, adversary) on haiku",
        "credits": (("pilot_lens", "fix_rounds_avoided", {"verdict": "changes needed", "cached": False}),
                    ("pilot_lens", "reviews_skipped", {"cached": True}))},
    "shadow_lanes": {
        "spend": ("shadow",), "cheapest": "no shadow builds",
        "credits": (("local_build_parity", "first_passes_gained", {"tests_pass": True, "claude_pass": True}),)},
    "cards": {
        "spend": ("cards_grow", "cards_author", "cards"), "cheapest": "the shipped cards only (no authoring)",
        "credits": (("card_injected", "first_passes_gained", {}),)},
    "pre_review": {
        "spend": ("pre-review",), "cheapest": "the checklist without its model read",
        "credits": (("pre_review_hit", "fix_rounds_avoided", {}),)},
    "distinguish": {
        "spend": ("distinguish",), "cheapest": "the first candidate, no distinguishing step",
        "credits": (("distinguish_pick", "first_passes_gained", {}),)},
}


def _worth(rows, outcome):
    """(USD, minutes) one `outcome` is worth: the mean cost of a recorded run of the stage it saved, else its default."""
    stage, default, minutes = OUTCOMES[outcome]
    runs = [e for e in rows if e.get("feature") == stage and e.get("usd") and e.get("runs")]
    n = sum(e["runs"] for e in runs)
    return (sum(e["usd"] for e in runs) / n if n else default), minutes


def _fnum(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else 0.0


def payback(rows, events, features=None):
    """T-8996: {feature: reading} from the spend rows and ledger events already cut to the window. A reading: runs,
    spent_usd, spent_minutes (the rows' optional minutes), outcomes {name: count}, saved_usd (outcomes priced in USD, their
    minutes at MINUTE_USD), payback_usd (saved less spent, minutes priced the same) and a state: "under-sampled" (fewer
    than PAYBACK_MIN_RUNS runs), "unmetered" (none of its events logged), "negative" or "positive". Pure: no clock, no file."""
    out = {}
    for name, spec in (FEATURES if features is None else features).items():
        mine = [e for e in rows if e.get("feature") in spec["spend"]]
        runs = int(sum(_fnum(e.get("runs")) for e in mine))
        spent, minutes = sum(_fnum(e.get("usd")) for e in mine), sum(_fnum(e.get("minutes")) for e in mine)
        kinds = {k for k, _, _ in spec["credits"]}
        seen = [e for e in events if e.get("event") in kinds]
        outcomes = {}
        for kind, outcome, want in spec["credits"]:
            for e in seen:
                data = e.get("data") if isinstance(e.get("data"), dict) else {}
                if e.get("event") == kind and all(data.get(k) == v for k, v in want.items()):
                    outcomes[outcome] = outcomes.get(outcome, 0) + 1
        saved = 0.0
        for outcome, n in outcomes.items():
            usd, mins = _worth(rows, outcome)
            saved += n * (usd + mins * MINUTE_USD)
        pay = round(saved - spent - minutes * MINUTE_USD, 4)
        state = ("under-sampled" if runs < PAYBACK_MIN_RUNS else "unmetered" if not seen
                 else "negative" if pay < 0 else "positive")
        out[name] = {"runs": runs, "spent_usd": round(spent, 4), "spent_minutes": minutes, "outcomes": outcomes,
                     "saved_usd": round(saved, 4), "payback_usd": pay, "state": state}
    return out


def _payback_file(p):
    return os.path.join(p.dir, "payback.json")


def _turn_down_reason(name, r):
    return (f"{name} turned down to its cheapest setting ({FEATURES[name]['cheapest']}): payback ${r['payback_usd']:.2f} over "
            f"{PAYBACK_DAYS} days (${r['spent_usd']:.2f} and {r['spent_minutes']:g} min spent for ${r['saved_usd']:.2f} saved)")


def refresh(p):
    """T-8996: read the last PAYBACK_DAYS of this project's spend and ledger, rate each feature, keep the turned-down ones
    in the project's payback.json, and log a feature_turned_down event for each one newly turned down (not again while it
    stays so). A feature that pays again, or has too little data, is lifted. Returns the readings (payback())."""
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=PAYBACK_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = [e for e in ledger(PAYBACK_DAYS) if e.get("project") in (None, "", p.slug)]
    kinds = sorted({k for s in FEATURES.values() for k, _, _ in s["credits"]})
    events = c.ledger_events(p, kinds, since=since)
    got = payback(rows, events)
    try:
        with open(_payback_file(p)) as f:
            before = json.load(f).get("off", {})
    except (OSError, ValueError, AttributeError):
        before = {}
    off = {n: {"reason": _turn_down_reason(n, r), "payback_usd": r["payback_usd"], "since": (before.get(n) or {}).get("since") or c.now()}
           for n, r in got.items() if r["state"] == "negative"}
    try:
        c.write_atomic(_payback_file(p), json.dumps({"at": time.time(), "off": off}), durable=False)
    except OSError:
        return got  # a reading that cannot be kept turns nothing down, and is read again
    for n in off:
        if n not in before:
            c.log_event(p, "feature_turned_down", data={"feature": n, "payback_usd": got[n]["payback_usd"],
                                                        "spent_usd": got[n]["spent_usd"], "saved_usd": got[n]["saved_usd"],
                                                        "cheapest": FEATURES[n]["cheapest"], "days": PAYBACK_DAYS})
    return got


def turned_down(feature, p=None):
    """T-8996: why this feature runs at its cheapest setting (its payback is negative), or None. Reads the project's kept
    reading, and re-reads the ledger when it is older than PAYBACK_TTL. A feature not in FEATURES, no project, or a reading
    that can't be had is None: nothing is turned down on a guess."""
    if feature not in FEATURES or p is None:
        return None
    try:
        with open(_payback_file(p)) as f:
            kept = json.load(f)
        stale = time.time() - float(kept.get("at") or 0) > PAYBACK_TTL
    except (OSError, ValueError, TypeError, AttributeError):
        kept, stale = {}, True
    if stale:
        try:
            refresh(p)
            with open(_payback_file(p)) as f:
                kept = json.load(f)
        except Exception:  # a ledger that cannot be read or a lock held: nothing is turned down on a guess
            return None
    why = ((kept.get("off") or {}).get(feature) or {}).get("reason") if isinstance(kept, dict) else None
    return why if isinstance(why, str) and why else None


def effective(p=None):
    """(caps after economy, why they were halved or None)."""
    cur, high = caps(), usage_high(p)
    if high:
        cur = {k: v / 2 for k, v in cur.items()}
    return cur, high


def check(feature, est, smaller="", run_cap=None):
    """Raise BudgetError when a command estimated at `est` USD would pass the per-command cap or today's. run_cap (T-3903):
    a tower's own per-run cap, which replaces the per-command one for its children (today's cap still applies)."""
    cur, high = effective()
    if run_cap is not None:
        cur = dict(cur, run=run_cap / 2 if high else run_cap)  # halved with the rest when usage runs high
    usd, _ = spent()
    why = f" (halved: {high})" if high else ""
    hint = f"; {smaller}" if smaller else ""
    if est > cur["run"]:
        raise BudgetError(f"budget: {feature} would spend about ${est:.2f}, over the ${cur['run']:.2f} per command "
                          f"cap{why}{hint}; or raise it: fm budget set --run N --because \"<why>\"")
    if RUN["usd"] + est > cur["run"]:  # T-2871: many small calls, each under the cap alone
        raise BudgetError(f"budget: {feature} would spend about ${est:.2f} more, after ${RUN['usd']:.2f} already this "
                          f"command, over the ${cur['run']:.2f} per command cap{why}{hint}; or raise it: fm budget set "
                          f"--run N --because \"<why>\"")
    if usd + est > cur["day"]:
        raise BudgetError(f"budget: {feature} would spend about ${est:.2f}; today ${usd:.2f} of ${cur['day']:.2f} is "
                          f"spent{why}{hint}; or raise it: fm budget set --day N --because \"<why>\"")


def check_subagent():
    why = subagent_pause()
    if why:
        raise BudgetError(f"budget: subagents wait while usage is ahead of pace ({why}); do it in the main thread")


# T-5562: while subagent_pause holds, a launch runs on haiku instead of waiting (throughput continues while the burn falls
# toward the horizon's allowance), at most HELD_AGENTS at once per session
HELD_AGENTS = 3
HELD_MODEL = "haiku"
HELD_SCAN = 2 * 1024 * 1024  # bytes of the newest events.jsonl read for a session's running subagents
HELD_SPAN = 3600  # a start older than this with no stop is a crashed agent (a lost stop event), not a running one
HELD_PENDING_S = 120  # a launch's reserved slot frees after this long with no subagent_start of its own


def _session_subagents(session_id, now=None):
    """(running agent ids, their start times) of this session from the newest HELD_SCAN bytes of events.jsonl, within
    HELD_SPAN s: an id with a subagent_start and no later subagent_stop. A session id that is not text, or an unreadable
    file, has none (the cap is a spend control: it never blocks on what it cannot read)."""
    if not isinstance(session_id, str) or not session_id:
        return set(), []
    now = now or time.time()
    try:
        with open(os.path.join(c.state_dir(), "events.jsonl"), "rb") as f:
            size = f.seek(0, os.SEEK_END)
            f.seek(max(0, size - HELD_SCAN))
            data = f.read(HELD_SCAN)
    except OSError:
        return set(), []
    if size > HELD_SCAN:
        data = data[data.find(b"\n") + 1:]  # the first line of a partial read is cut
    key = json.dumps(session_id, ensure_ascii=False).encode()
    running, starts = set(), []
    for line in data.split(b"\n"):
        if key not in line or not (b"subagent_start" in line or b"subagent_stop" in line):
            continue
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e, dict) or e.get("session_id") != session_id:
            continue
        at = c.parse_ts(e.get("ts"))
        if at is not None and now - at.timestamp() > HELD_SPAN:
            continue
        who = str(e.get("agent_id") or "")
        if e.get("kind") == "subagent_start":
            running.add(who)
            if at is not None:
                starts.append(at.timestamp())
        elif e.get("kind") == "subagent_stop":
            running.discard(who)
    return running, sorted(starts)


def reserve_subagent(session_id, call_id, now=None):
    """T-5562 review: take a slot for one launch before its SubagentStart event exists (that hook is async and writes the
    event after the PreToolUse decision, so parallel launches in one turn all saw none running). Under a lock, count the
    session's running subagents plus the launches reserved and not yet started, and when under HELD_AGENTS write an O_EXCL
    marker named for the call (`call_id` = the tool_use_id, else a fresh token). A marker is spent by the first
    subagent_start of the session at or after it, or after HELD_PENDING_S; the same call asked twice holds one slot.
    (granted, running + pending); an unreadable state (nothing to count or write) grants."""
    now = now or time.time()
    sid = re.sub(r"[^\w.-]", "_", str(session_id))[:80] or "_"
    name = re.sub(r"[^\w.-]", "_", str(call_id or ""))[:100].lstrip(".") or "t" + uuid.uuid4().hex
    folder = os.path.join(c.state_dir(), "subagent-pending", sid)
    held = None
    try:
        os.makedirs(folder, exist_ok=True)
        for _ in range(60):  # c.lock writes its holder into the file, which a run's state tree would show: this one is empty
            held = c.lock_hold(os.path.join(folder, ".lock"), blocking=False)
            if held is not None:
                break
            time.sleep(0.05)
        if held is None:
            return True, 0
        with held:
            running, starts = _session_subagents(session_id, now)
            marks = []
            for n in os.listdir(folder):
                if n.startswith("."):
                    continue
                try:
                    at = os.stat(os.path.join(folder, n)).st_mtime
                except OSError:
                    continue
                if now - at > HELD_PENDING_S:
                    with contextlib.suppress(OSError):
                        os.unlink(os.path.join(folder, n))
                else:
                    marks.append((at, n))
            marks.sort()
            free = list(starts)  # each start spends the oldest marker it is not earlier than
            pending = []
            for at, n in marks:
                hit = next((s for s in free if s >= int(at)), None)
                if hit is None:
                    pending.append(n)
                else:
                    free.remove(hit)
            used = len(running) + len([n for n in pending if n != name])
            if used >= HELD_AGENTS:
                return False, used
            if name not in pending:
                with contextlib.suppress(FileExistsError):
                    os.close(os.open(os.path.join(folder, name), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            return True, used + 1
    except Exception:
        return True, 0


# T-5680: a Workflow script's agent() stage names a sampo:fm-* agentType (each has a maxTurns in its frontmatter: the
# Workflow agent() takes none) or a haiku or sonnet model. A stage with neither inherits the session's Opus, uncapped.
WORKFLOW_MAX = 512 * 1024  # bytes read of one script file: a larger one is refused, not read whole
WORKFLOWS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "workflows"))
FM_AGENT_TYPE = re.compile(r"(?:sampo|foreman):((?:fm-)?[\w-]+)")  # foreman: the plugin's name before T-2879 (review.js falls back to it)
# T-5497: the short spelling (sampo:builder, for the rename) counts only when plugin/agents has that agent, as builder.md
# or fm-builder.md, so a typo like sampo:x is not a type; an fm- name is as before
AGENTS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "agents"))
WORKFLOW_FIX = ("name agentType sampo:fm-scout (a lookup), sampo:fm-recon (research), sampo:fm-reviewer (a review) or "
                "sampo:fm-builder (a build), or model 'haiku' or 'sonnet', in the options of the agent() stage")
_WF_CALL = re.compile(r"\bagent\s*\(")
_WF_NAME = re.compile(r"[\w-]{1,64}")
_WF_MODEL = re.compile(r"(?i)haiku|sonnet")  # a model name holding either: claude-sonnet-4-5, Haiku
_WF_FM_LITERAL = re.compile(r"""(['"`])((?:sampo|foreman):(?:fm-)?[\w-]+)\1""")  # a quoted fm type in a dynamic agentType
WORKFLOW_OPUS_FIX = ("Opus is for art and UI only: drop the model so the stage runs on the model its type is set to "
                     "(Haiku, the default for every Sampo agent)")  # T-5497: a note, never a refusal
_WF_OPERATORS = frozenset("(,=:[!&|?{};+-*%<>~^")  # a / after one of these opens a regex literal, after a value it divides
_WF_KEYWORDS = frozenset(("return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw",
                          "yield", "await", "instanceof"))
WORKFLOW_LEX_FIX = ("close the string, template, comment or regex literal that the script leaves open, so that its "
                    "agent() stages can be read")
WORKFLOW_ESCAPE_FIX = "write the identifiers in the script without \\u escapes, so that each agent() call can be read by name"
WORKFLOW_BIG_FIX = f"the script is over {WORKFLOW_MAX // 1024} KB, too large to check: split it"
WORKFLOW_UNREADABLE_FIX = "give a script file that exists and can be read, or pass the script text inline"


def _wf_blank(s):
    return "".join("\n" if c == "\n" else " " for c in s)


def _wf_code(src):
    """(code, ok): src with comments blanked, and the text of strings, templates and regex literals blanked to spaces,
    quote marks and each ${ } expression kept as code. The same length, so an index is the same place in both: a call
    in a comment is no call. ok is False when a string, template, comment or regex is still open at its line's end or
    at the script's end: the script cannot be read reliably, so the caller refuses it. A / opens a regex literal after
    an operator, an opening bracket or a keyword such as return, and divides after a value."""
    out, i, n, ok = [], 0, len(src), True
    stack = []  # "T" in a template's text, else an int: the open braces of a ${ } expression
    last = ""  # the last code token: "" at the start, a punctuation character, a word, or "V" for the end of a value
    while i < n:
        top = stack[-1] if stack else None
        ch = src[i]
        if top == "T":
            if ch == "\\":
                out.append(_wf_blank(src[i:i + 2]))
                i += 2
                continue
            if ch == "`":
                stack.pop()
                out.append("`")
                last = "V"
            elif src.startswith("${", i):
                stack.append(0)
                out.append("${")
                last = "{"
                i += 2
                continue
            else:
                out.append(_wf_blank(ch))
            i += 1
            continue
        if ch.isspace():
            out.append(ch)
            i += 1
        elif src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(_wf_blank(src[i:j]))
            i = j
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            if j < 0:
                ok = False
                j = n
            else:
                j += 2
            out.append(_wf_blank(src[i:j]))
            i = j
        elif ch == "/" and (last == "" or last in _WF_OPERATORS or last in _WF_KEYWORDS):
            j, in_class = i + 1, False  # a regex body ends at a / outside a [ ] class, and never at a line's end
            while j < n and src[j] != "\n" and not (src[j] == "/" and not in_class):
                if src[j] == "\\":
                    j += 1
                elif src[j] == "[":
                    in_class = True
                elif src[j] == "]":
                    in_class = False
                j += 1
            if j >= n or src[j] != "/":
                ok = False
                j = min(j, n)
                out.append("/" + _wf_blank(src[i + 1:j]))
                i = j
            else:
                k = j + 1
                while k < n and (src[k].isalnum() or src[k] == "_"):  # the flags
                    k += 1
                out.append("/" + _wf_blank(src[i + 1:j]) + "/" + src[j + 1:k])
                last = "V"
                i = k
        elif ch in "'\"":
            j = i + 1
            while j < n and src[j] != ch and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            end = min(j, n)
            closed = end < n and src[end] == ch  # a string ends at its line: one left open is refused
            if not closed:
                ok = False
            out.append(ch + _wf_blank(src[i + 1:end]) + (ch if closed else ""))
            i = end + 1 if closed else end
            last = "V"
        elif ch == "`":
            stack.append("T")
            out.append(ch)
            i += 1
        elif ch.isalnum() or ch in "_$":
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] in "_$"):
                j += 1
            out.append(src[i:j])
            last = src[i:j]
            i = j
        else:
            if top is not None and ch == "{":
                stack[-1] += 1
            elif top is not None and ch == "}":
                if top == 0:
                    stack.pop()
                else:
                    stack[-1] -= 1
            out.append(ch)
            last = ch
            i += 1
    return "".join(out), ok and not stack


def _wf_pairs(code):
    """{open index: close index} for the brackets of code (one pass)."""
    pairs, stack = {}, []
    for i, ch in enumerate(code):
        if ch in "([{":
            stack.append(i)
        elif ch in ")]}" and stack:
            pairs[stack.pop()] = i
    return pairs


def _wf_parts(code, lo, hi):
    """(start, end) of each comma-separated part of code[lo:hi] at bracket depth 0, empty parts left out."""
    spans, depth, start = [], 0, lo
    for i in range(lo, hi):
        ch = code[i]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "," and depth == 0:
            spans.append((start, i))
            start = i + 1
    spans.append((start, hi))
    return [(a, b) for a, b in spans if code[a:b].strip()]


def _wf_props(src, code, pairs, lo, hi):
    """{key: (is_literal, value)} of the object literal code[lo:hi] (lo is its '{'), last key winning as in JS. A
    literal's value is its text; any other value (an expression, a shorthand name) is is_literal False. A spread of an
    object literal is read through. Any other spread, and a key that is not a plain name or a string, is stored under
    None: its keys are not known here, so the stage is not typed (see _wf_typed)."""
    props = {}
    for a, b in _wf_parts(code, lo + 1, hi):
        s = a + len(code[a:b]) - len(code[a:b].lstrip())
        if code[s:s + 3] == "...":
            r = s + 3 + len(code[s + 3:b]) - len(code[s + 3:b].lstrip())
            close = pairs.get(r) if code[r:r + 1] == "{" else None
            if close is not None and close < b and not code[close + 1:b].strip():
                props.update(_wf_props(src, code, pairs, r, close))
            else:
                props[None] = (False, src[s:b])
            continue
        if code[s] in "'\"":
            e = code.find(code[s], s + 1, b)
            if e < 0:
                props[None] = (False, src[s:b])
                continue
            key, k = src[s + 1:e], e + 1
        else:
            m = re.match(r"[\w$]+", code[s:b])
            if not m:  # a computed key or a method: the name it sets is not known
                props[None] = (False, src[s:b])
                continue
            key, k = m.group(), s + len(m.group())
        colon = code.find(":", k, b)
        if colon < 0 or code[k:colon].strip():  # shorthand `agentType`: a variable's value, not known
            props[key] = (False, key)
            continue
        v = colon + 1 + len(code[colon + 1:b]) - len(code[colon + 1:b].lstrip())
        vend = v + len(code[v:b].rstrip())
        if vend - v >= 2 and code[v] in "'\"`" and code.find(code[v], v + 1, vend) == vend - 1 \
                and (code[v] != "`" or "$" not in code[v:vend]):
            props[key] = (True, src[v + 1:vend - 1])
        else:
            props[key] = (False, src[v:vend])
    return props


def _wf_sampo_type(text):
    """True for a Sampo agent type: an fm- name, or a short name that plugin/agents has as NAME.md or fm-NAME.md."""
    m = FM_AGENT_TYPE.fullmatch(text)
    if m is None:
        return False
    name = m.group(1)
    return name.startswith("fm-") or any(os.path.isfile(os.path.join(AGENTS, p + ".md")) for p in (name, "fm-" + name))


def _wf_typed(props):
    """True when the stage names a model with haiku or sonnet in it, or an agentType that is an fm type: a literal one,
    or a dynamic expression with a quoted fm type in it (a variable's value is not known, so it is refused without one).
    A stage with a spread of unknown options, or a key not known here, is not typed."""
    if None in props:
        return False
    agent, model = props.get("agentType"), props.get("model")
    if model is not None and model[0] and _WF_MODEL.search(model[1]):
        return True
    if agent is None:
        return False
    if agent[0]:
        return _wf_sampo_type(agent[1])
    return any(_wf_sampo_type(m.group(2)) for m in _WF_FM_LITERAL.finditer(agent[1]))


def _wf_opus(props):
    """T-5497: True when the stage names a Sampo type and a literal model that holds opus (a note, not a refusal)."""
    agent, model = props.get("agentType"), props.get("model")
    return bool(None not in props and agent and model and model[0] and "opus" in model[1].lower()
                and (_wf_sampo_type(agent[1]) if agent[0]
                     else any(_wf_sampo_type(m.group(2)) for m in _WF_FM_LITERAL.finditer(agent[1]))))


def _wf_label(text):
    """A label as a denial echoes it: printable ASCII, blanks collapsed, at most 60 characters."""
    text = "".join(c if " " <= c <= "~" else " " for c in text)
    return " ".join(text.split())[:60]


def _wf_stages(src):
    """[(label or 'line N', fix)] for the agent() stages of one script that name neither (see _wf_typed). A script whose
    strings, templates, comments or regex literals do not close is one problem: its stages cannot be read."""
    code, ok = _wf_code(src)
    if not ok:
        return [("script", WORKFLOW_LEX_FIX)]
    if "\\" in code:  # strings, comments and regex literals are blanked, so this is an identifier escape: agent
        return [("script", WORKFLOW_ESCAPE_FIX)]
    pairs = _wf_pairs(code)
    newlines = [k for k, c in enumerate(src) if c == "\n"]  # a stage's line: bisect, not a rescan per stage
    found = []
    for m in _WF_CALL.finditer(code):
        open_at = m.end() - 1
        parts = _wf_parts(code, open_at + 1, pairs.get(open_at, len(code)))
        props = None
        if len(parts) >= 2:
            a, b = parts[1]
            s = a + len(code[a:b]) - len(code[a:b].lstrip())
            if code[s:s + 1] == "{":
                props = _wf_props(src, code, pairs, s, pairs.get(s, b))
        typed = props is not None and _wf_typed(props)
        if typed and not _wf_opus(props):
            continue
        label = props.get("label") if props else None
        name = _wf_label(label[1]) if label and label[0] else ""
        if not name:
            name = f"line {bisect.bisect_left(newlines, m.start()) + 1}"
        found.append((name, WORKFLOW_OPUS_FIX if typed else WORKFLOW_FIX))  # T-5497: the opus note is not a refusal
    return found


def _wf_file(path):
    """The problems of the script file at path, an absolute path. A path that is not a readable regular file, or a file
    over WORKFLOW_MAX, is a problem, not a pass: its stages cannot be checked."""
    if not os.path.isfile(path):  # a FIFO, a device or a directory is not a script
        return [("script", WORKFLOW_UNREADABLE_FIX)]
    try:
        with open(path, "rb") as f:
            data = f.read(WORKFLOW_MAX + 1)
    except OSError:
        return [("script", WORKFLOW_UNREADABLE_FIX)]
    if len(data) > WORKFLOW_MAX:
        return [("script", WORKFLOW_BIG_FIX)]
    return _wf_stages(data.decode("utf-8", "replace"))


def _wf_read(path, cwd):
    """The problems of the script file named by scriptPath: ~ is the home directory, and a relative path is taken from the
    payload's cwd (a relative path with no cwd is a problem)."""
    p = os.path.expanduser(path)
    if not os.path.isabs(p):
        if not cwd:
            return [("script", WORKFLOW_UNREADABLE_FIX)]
        p = os.path.join(cwd, p)
    return _wf_file(p)


def _wf_named(name, cwd):
    """The problems of every workflow called name: the shipped ones, then the project's and the home's saved ones
    (.claude/workflows). A name with no such file is a problem: nothing is read outside those folders."""
    if not _WF_NAME.fullmatch(name):
        return [("script", f"the workflow name {name[:60]!r} is not a plain name: pass the script inline")]
    dirs = [WORKFLOWS, os.path.join(os.path.expanduser("~"), ".claude", "workflows")]
    if cwd:
        dirs.insert(1, os.path.join(cwd, ".claude", "workflows"))
    present = [p for p in (os.path.join(d, name + ".js") for d in dirs) if os.path.isfile(p)]
    if not present:
        return [("script", f"no workflow named {name} is saved in plugin/workflows, the project's .claude/workflows or "
                           "~/.claude/workflows: pass the script inline")]
    found = []
    for p in present:
        found += _wf_file(p)
    return found


def workflow_problems(ti, cwd=None):
    """[(label, fix)] for each agent() stage of a Workflow call's script that names no sampo:fm-* agentType and no haiku
    or sonnet model (T-5680). The script is tool_input's script text, its scriptPath file, or its name (a shipped or
    saved workflow). cwd is the payload's working directory, for a relative scriptPath and the project's workflows.
    Best effort, with known holes: an alias (const a = agent; a(...)), a dynamic property (this[name]), a regex after a
    ")" read as division, and a ternary whose other branch is a builtin type."""
    if not isinstance(ti, dict):
        return []
    cwd = cwd if isinstance(cwd, str) and os.path.isabs(cwd) else None
    found = []
    script = ti.get("script")
    if isinstance(script, str) and script.strip():
        if len(script.encode("utf-8", "replace")) > WORKFLOW_MAX:
            found.append(("script", WORKFLOW_BIG_FIX))
        else:
            found += _wf_stages(script)
    path = ti.get("scriptPath")
    if isinstance(path, str) and path.strip():
        found += _wf_read(path, cwd)
    name = ti.get("name")
    if isinstance(name, str) and name.strip():
        found += _wf_named(name, cwd)
    return found


NO_STRUCTURED = "(no structured_output: the child was held to a schema and did not answer under it)"


def result(stdout, schema=False):
    """(text, usd) from `claude -p --output-format json`; plain text (an older claude, a stub) gives (text, None).
    schema (T-6084): the child was given --json-schema, so only its structured_output is its answer: an envelope with
    none gives NO_STRUCTURED, never the result prose (which can quote an object a file under review planted)."""
    for line in reversed((stdout or "").strip().splitlines()):
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict) and "result" in data:
            if isinstance(data.get("structured_output"), dict):  # T-6043: --json-schema's answer, never the prose beside it
                text = json.dumps(data["structured_output"])  # (a result string can quote a verdict of its own)
            elif schema:
                text = NO_STRUCTURED
            else:
                text = str(data.get("result") or "")
            return text, data.get("total_cost_usd")
    return stdout or "", None


def transcript_tokens(path):
    """Input-equivalent tokens in a subagent transcript, each message counted once."""
    seen = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                m = e.get("message") if isinstance(e, dict) else None
                if isinstance(m, dict) and isinstance(m.get("usage"), dict):
                    seen[m.get("id") or len(seen)] = m["usage"]
    except OSError:
        return 0
    from sampo import cost
    return int(sum(cost.weighted(u) for u in seen.values()))


def cmd_budget(args):
    from sampo import cli
    p = cli.resolve(args)
    if args.action == "set":
        if getattr(args, "stop_percent", None) is not None:  # T-8478: this project's weekly stop
            prev = stop_percent(p)
            up_stop = args.stop_percent > prev  # raising it lets headless runs spend further: as costly as a cap
            if up_stop and not args.because:
                raise cli.UsageError("raising the usage stop needs --because \"<why>\" (it is recorded as a costly decision)")
            set_stop_percent(args.stop_percent, p)
            if up_stop:
                import argparse
                cli.cmd_decide(argparse.Namespace(
                    project=getattr(args, "project", None), json=False, list=False, review=False, n=30, task=None,
                    decision=f"budget raised: usage stop {prev:g}% → {args.stop_percent:g}%", why=args.because,
                    rejected="", kind="costly", reverses=None))
            if args.day is None and args.run is None and getattr(args, "until", None) is None:
                return cli.out(args, {"stop_percent": stop_percent(p)}, f"usage stop: {stop_percent(p):g}% weekly")
        if getattr(args, "until", None) is not None:  # T-3902: the horizon (not a cap: no decision to record)
            set_horizon(parse_until(args.until))
            if args.day is None and args.run is None:
                return cli.out(args, {"until": horizon()}, "horizon: " + _horizon_text())
        cur = caps()
        new = {"day": args.day, "run": args.run}
        bad = [k for k, v in new.items() if v is not None and not (math.isfinite(v) and v >= 0)]
        if bad:
            raise cli.UsageError(f"caps are finite numbers ≥ 0: {', '.join(bad)}")
        up = [k for k, v in new.items() if v is not None and v > cur[k]]
        if up and not args.because:
            raise cli.UsageError("raising a cap needs --because \"<why>\" (it is recorded as a costly decision)")
        res = set_caps(**new)
        if up:  # not blocked: recorded for the user's review of costly decisions
            import argparse
            cli.cmd_decide(argparse.Namespace(
                project=getattr(args, "project", None), json=False, list=False, review=False, n=30, task=None,
                decision=f"budget raised: {', '.join(f'{k} {cur[k]:g} → {res[k]:g}' for k in up)}", why=args.because,
                rejected="", kind="costly", reverses=None))
        return cli.out(args, res, "caps: " + ", ".join(f"{k} {v:g}" for k, v in res.items()))
    rows = ledger(args.days)
    today = [e for e in rows if e.get("day") == _today()]
    usd, tokens = spent(today)
    cur, high = effective(p)
    by = {}
    for e in rows:
        f = by.setdefault(e.get("feature"), {"usd": 0.0, "runs": 0, "tokens": 0})
        f["usd"] += e.get("usd") or 0
        f["runs"] += e.get("runs") or 0
        f["tokens"] += e.get("tokens") or 0
    pause = subagent_pause(p)
    week = rate_limits().get("seven_day")
    pc = pace(week)  # T-3902: the weekly pace against the horizon, when one is set
    lines = [f"today: ${usd:.2f} of ${cur['day']:.2f} · per command ≤ ${cur['run']:.2f}" + (f" (halved: {high})" if high else ""),
             f"subagents: {tokens:,} tokens today · " + (f"waiting: {pause}" if pause else "running (usage on pace)"),
             f"weekly: {_pace_text(week, pc)}",
             f"horizon: {_horizon_text()}",
             f"usage stop: {stop_percent(p):g}% weekly"]
    lines += [f"  {k}: ${v['usd']:.2f} over {v['runs']} run(s)" + (f", {v['tokens']:,} tokens" if v["tokens"] else "")
              for k, v in sorted(by.items(), key=lambda kv: -kv[1]["usd"] - kv[1]["tokens"] / 1e6)]
    try:  # T-8996: the payback meter: what each optional feature cost against what it saved, and what it was turned down for
        pay = refresh(p)
        off = {n: turned_down(n, p) for n in pay if pay[n]["state"] == "negative"}
    except Exception:  # a meter that cannot read never breaks the budget report
        pay, off = {}, {}
    lines += [f"payback ({PAYBACK_DAYS} days): " + (", ".join(
        f"{n} {r['payback_usd']:+.2f} USD ({r['state']})" for n, r in pay.items() if r["runs"]) or "no optional feature has run")]
    lines += [f"  turned down: {why}" for why in off.values() if why]
    cli.out(args, {"today_usd": usd, "today_subagent_tokens": tokens, "caps": cur, "halved": high,
                     "subagents_paused": pause, "by_feature": by, "week": week, "pace": pc,
                     "horizon": horizon(), "samples": len(samples()), "payback": pay,
                     "turned_down": {n: w for n, w in off.items() if w}},
              "\n".join(lines))


def _when(at):
    return datetime.datetime.fromtimestamp(at, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _horizon_text():
    """The horizon as the user set it (T-3902): the time, 'the weekly reset' (its time as the snapshot has it), or none."""
    if _raw().get("until") == "reset":
        at = horizon()
        return f"the weekly reset ({_when(at)})" if at else "the weekly reset (no reading yet)"
    at = horizon()
    return _when(at) if at else ("none" if _raw().get("until") is None else "past, the 75% floor applies")


def _pace_text(week, pc):
    """T-3902: used %, the last 3 h's rate, the allowance to the horizon and the projection there, and the state."""
    if week is None:
        why = unknown_why("seven_day")  # T-4671: a reading too old to stand is unknown, said with its age
        return f"unknown ({why})" if why else "no reading yet (a statusline snapshot supplies it)"
    if pc is None:
        return f"{week:g}% used · no horizon, so the 75% floor applies (sampo budget set --until TIME)"
    rate = "unknown (under two samples 15 min apart)" if pc["rate"] is None else f"{pc['rate']:g}%/h"
    proj = "" if pc["projected"] is None else f" · projected {pc['projected']:g}% at {_when(pc['until'])}"
    return (f"{week:g}% used · last 3 h {rate} · allowance {pc['allowance']:g}%/h to {_when(pc['until'])}{proj} · "
            + ("hold: optional work waits" if pc["hold"] else "release: optional work runs"))
