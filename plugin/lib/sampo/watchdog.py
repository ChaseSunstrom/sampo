"""T-6859: the throughput watchdog. Each tick reads one outcome and one stage census, both model-free, from what Sampo already
records. tick() runs at most once per GAP_S (30 min); the callers are the hourly tick and the Stop hook's sweep, so the
cadence is theirs, never faster than GAP_S and no slower than the one that calls it.

  outcome   builder-done to on trunk. A lane whose builder returned (its first builder_mark that returned) and landed (its
            last lane_landed) counts its hours from the return to the landing. A returned lane not landed yet counts its
            hours so far (a censored hour: now less the return), so a stall moves the median and p90 too. The return of an
            open lane is its brief's builder_returned stamp, so a lane returned longer ago than the ledger's read still counts.
            The median and p90 hours, the lanes landed in the window, and the returned lanes not landed (returned_open).
  census    where the open work sits now: parked past 2 h (lanes.parked), held (recover.held, open tasks only), waiting on a
            land (lanes.awaiting_merge) and how long the oldest waited, waiting on a ship (selfcheck.unshipped_read) and how
            long the oldest waited, idle runner slots (lanes.builders_cap less the working ones), queued (planned tasks with
            no builder), and the pilot's repeated identical exception (pilot_done events in the window). ids names each
            stage's tasks, the ones a hoist picks from.

A measure past its bar is a crossing: a lane parked past 2 h, a pilot exception repeated PILOT_REPEAT times, a land or a
ship waiting past its hours. Idle slots with tasks queued have no bar of their own. A regressed outcome (the median or p90 past its bar, or no lane
landed while MIN_N returned) names the item stage most items sit in (parked, held, land), or idle when tasks are queued
and no item stage holds anything, and names ship beside it. T-8885: that note also gives the landed-only median and p90 beside the censored ones, and the
returned lanes not landed by cause (ownerless()) with their ids. Each crossing names its stage and that stage's fix, once; the
stage's task goes to the top of the queue (priority urgent), or one new task is captured when the stage has none open.
The advice is checked after WAIT_S: an action of the stage's kinds that ran and left its count where it was raises the
stage's alarm and is not repeated as advice; a count that moved clears the advice and any alarm. An open alarm is in every
tick's note until it clears. State: watchdog.json in the project folder, written atomically. The note the lead reads is
state["note"]."""
import json
import math
import os
import statistics
import time

from sampo import core as c

GAP_S = 1800  # ticks closer together than this are one tick
WINDOW_DAYS = 1  # the outcome's window: the landings counted, and the lanes landed an hour
LOOKBACK_DAYS = 7  # the ledger is read this far back for the landings; open lanes' returns come from their briefs
MEDIAN_BAR_H, P90_BAR_H = 24, 72  # watchdog defaults (not set by the user): builder-done to on trunk, hours
MIN_N = 3  # lanes timed (landed, or returned and not landed) before the outcome is judged
WAIT_S = 2 * GAP_S  # after advice, the watchdog waits this long before the ledger decides
PARKED_BAR_S = 2 * 3600  # the user's bar: a lane parked longer than this is a crossing
LAND_BAR_H = SHIP_BAR_H = 24  # watchdog defaults: a finished lane or a landed commit waiting longer than this
PILOT_REPEAT = 3  # the user's bar: the same pilot exception this many times in the window
STAGES = ("parked", "held", "land", "ship", "idle", "pilot")
ITEM_STAGES = ("parked", "held", "land")  # the stages whose items are open work; idle, ship and pilot are judged apart
FIXES = {
    "parked": "unpark or drop the parked lanes: sampo lane list gives each one's stop reason",
    "held": "clear the hold: sampo next names the held task and what holds it",
    "land": "land the finished lanes: sampo next names the oldest waiting one to merge",
    "ship": "ship the landed commits: sampo ship moves main's ship ref forward",
    "idle": "start work on the idle builder slots: sampo next names the task to start",
    "pilot": "the pilot raises the same exception: fix its cause in the task's log, then rerun it: sampo lane pilot ID",
}
# the ledger kinds that record the action each stage's advice names: one of them after the advice means it ran
ACTS = {"parked": ("lane_builder", "lane_new"), "held": ("task_set", "lane_builder"), "land": ("lane_merge", "land_train"),
        "ship": ("ship_test",), "idle": ("lane_builder", "lane_new"), "pilot": ("pilot_done",)}
OUTCOME_KINDS = ("builder_mark", "lane_landed")


def _at(ts):
    d = c.parse_ts(ts)
    return d.timestamp() if d else None


def _returned(b):
    """The epoch of a brief's current builder return (its builder_returned stamp), or None."""
    return _at(b.meta.get("builder_returned")) if isinstance(b.meta.get("builder_returned"), str) else None


def _ids(e):
    return [x.strip() for x in str(e.get("task") or "").split(",") if x.strip()]


def _p90(xs):
    xs = sorted(xs)
    return xs[max(0, math.ceil(0.9 * len(xs)) - 1)]


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _read(p, kinds, since):
    """The ledger lines of these kinds at or after the epoch second `since`."""
    return c.ledger_events(p, kinds, since=c.iso(since))


def outcome_of(evs, now, days=WINDOW_DAYS, closed=(), returns=None):
    """{n, landed, returned_open, median_h, p90_h, per_hour, window_h} over ledger dicts. A lane landed in the window is
    timed from its first builder return to its landing (when it has a return before the landing). A lane returned but not
    landed is timed to now, unless its task is in `closed`. `returns` ({task: epoch}) is each open lane's current return from
    its brief: it sets the return of a lane not landed, so a return older than the ledger's read still counts. n counts the
    timed lanes; median_h and p90_h are None with none. per_hour is the lanes landed in the window an hour.
    T-8885: landed_median_h and landed_p90_h time only the lanes landed in the window (landed_n of them), beside the
    censored median and p90 that include the open lanes; stuck_ids names the returned lanes not landed."""
    marks = {}
    for e in evs:
        ev, t = e.get("event"), _at(e.get("ts"))
        if t is None or ev not in OUTCOME_KINDS:
            continue
        for tid in _ids(e):
            m = marks.setdefault(tid, {})
            if ev == "builder_mark" and isinstance(e.get("data"), dict) and e["data"].get("returned"):
                m.setdefault("returned", t)
            elif ev == "lane_landed":
                m["landed"] = t
    for tid, t in (returns or {}).items():
        if tid not in closed:
            m = marks.setdefault(tid, {})
            if "landed" in m:  # a landed lane is timed from its first return: the ledger's, else the brief's
                m.setdefault("returned", t)
            else:
                m["returned"] = t
    since, hours, done, landed, stuck, stuck_ids = now - days * 86400, [], [], 0, 0, []
    for tid, m in marks.items():
        if "landed" in m:
            if since <= m["landed"] <= now:
                landed += 1
                if "returned" in m and m["landed"] >= m["returned"]:
                    done.append((m["landed"] - m["returned"]) / 3600)
        elif "returned" in m and tid not in closed and m["returned"] <= now:
            stuck += 1
            stuck_ids.append(tid)
            hours.append((now - m["returned"]) / 3600)
    hours += done
    window_h = days * 24
    return {"n": len(hours), "landed": landed, "returned_open": stuck, "stuck_ids": sorted(stuck_ids),
            "median_h": round(statistics.median(hours), 2) if hours else None,
            "p90_h": round(_p90(hours), 2) if hours else None, "per_hour": round(landed / window_h, 3),
            "window_h": window_h, "landed_n": len(done),
            "landed_median_h": round(statistics.median(done), 2) if done else None,
            "landed_p90_h": round(_p90(done), 2) if done else None}


def pilot_repeats(evs):
    """(n, task, why) of the most repeated identical pilot exception in these pilot_done events: n is its count, task the
    last task it hit. (0, None, "") when no exception repeats PILOT_REPEAT times."""
    seen = {}
    for e in evs:
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if d.get("outcome") != "exception":
            continue
        why = str(d.get("why") or "")
        n, _ = seen.get(why, (0, None))
        seen[why] = (n + 1, e.get("task"))
    if not seen:
        return (0, None, "")
    why, (n, tid) = max(seen.items(), key=lambda kv: kv[1][0])
    return (n, tid, why) if n >= PILOT_REPEAT else (0, None, "")


def verdict(out, census):
    """None while the outcome is within its bars or too few lanes are timed; else {stage, count, fix, ship}. A regression is
    the median or p90 past its bar, or no lane landed while MIN_N lanes returned. The stage is the item stage most items sit
    in (ITEM_STAGES order breaks a tie); idle is named only when tasks are queued and no item stage holds anything. ship is
    its own finding beside the stage, never the stage. Nothing to name: stage None and the fix says so."""
    if out["n"] < MIN_N:
        return None
    stalled = out["landed"] == 0 and out["returned_open"] >= MIN_N
    late = out["median_h"] > MEDIAN_BAR_H or out["p90_h"] > P90_BAR_H
    if not (stalled or late):
        return None
    ship = census.get("ship", 0)
    top = max(ITEM_STAGES, key=lambda s: census.get(s, 0))
    if census.get(top):
        stage, count = top, census[top]
    elif census.get("idle") and census.get("queued"):
        stage, count = "idle", census["idle"]
    else:
        stage, count = None, 0
    fix = FIXES[stage] if stage else (None if ship else "no stage holds items: the hours are spent in the builders' own work")
    return {"stage": stage, "count": count, "fix": fix, "ship": ship}


def ownerless(ids, causes, waiting, blocked, alive, unknown=(), andon=()):
    """T-8885: {cause: {n, ids}} over the returned lanes not landed (ids) that no live builder holds. A cause the lane has
    on record (lanes.stop_causes and unbuilt_causes: its label, e.g. stalled, changes_asked, merge_conflict) wins; else
    andon (its lane holds an ANDON.md), blocked (its status), waiting_land (finished, waiting on a merge), other_host (its
    builder was recorded on another host or PID namespace, so it cannot be read), else dormant: its process ended or was
    never on record. A lane whose builder is alive with no cause on record is owned, so it is not counted."""
    out = {}
    for tid in ids:
        if tid in causes:
            cause = causes[tid][0]
        elif tid in andon:
            cause = "andon"
        elif tid in blocked:
            cause = "blocked"
        elif tid in waiting:
            cause = "waiting_land"
        elif tid in unknown:
            cause = "other_host"
        elif tid in alive:
            continue
        else:
            cause = "dormant"
        row = out.setdefault(cause, {"n": 0, "ids": []})
        row["n"] += 1
        row["ids"].append(tid)
    return out


def _owner_less(p, briefs, out, cen):
    """ownerless() read from the project: the causes lanes.stop_causes gives, the builders' process records, the blocked
    statuses and the lanes the census counts as waiting on a land."""
    from sampo import bus, lanes
    ids = out["stuck_ids"]
    if not ids:
        return {}
    causes = {**lanes.unbuilt_causes(p, briefs), **lanes.stop_causes(p, briefs)}
    procs = {b.id: bus.proc_state(b.meta.get("builder_proc")) for b in briefs if b.id in ids}
    alive = {i for i, s in procs.items() if s == "alive"}
    unknown = {i for i, s in procs.items() if s == "unknown"}
    andon = {i for i, _ in c.andons([b for b in briefs if b.id in ids])}
    blocked = {b.id for b in briefs if b.status == "blocked"}
    return ownerless(ids, causes, set(cen["ids"]["land"]), blocked, alive, unknown=unknown, andon=andon)


def crossings(cen):
    """The measures past their bars in a census: [(stage, count, why)]. The user's bars: a lane parked past 2 h, a pilot
    exception repeated PILOT_REPEAT times. The watchdog's defaults: a finished lane or a landed commit waiting past
    LAND_BAR_H or SHIP_BAR_H hours. Idle slots have no bar of their own: verdict() names them when the outcome regressed."""
    out = []
    if cen.get("parked"):
        out.append(("parked", cen["parked"], "lanes parked past 2 h"))
    if cen.get("land") and cen.get("land_wait_h", 0) > LAND_BAR_H:
        out.append(("land", cen["land"], f"the oldest waited {cen['land_wait_h']} h"))
    if cen.get("ship") and cen.get("ship_wait_h", 0) > SHIP_BAR_H:
        out.append(("ship", cen["ship"], f"the oldest waited {cen['ship_wait_h']} h"))
    if cen.get("pilot"):
        out.append(("pilot", cen["pilot"], f"the same pilot exception repeated {cen['pilot']} times"))
    return out


def effect(adv, count, acted, now):
    """'moved' when the count fell below the advice's count; else 'waiting' inside WAIT_S; after it, 'alarm' when the
    action ran and the count did not move, and 'not_run' when no action of the stage's kinds ran."""
    if count < adv["count"]:
        return "moved"
    if now - adv["at"] < WAIT_S:
        return "waiting"
    return "alarm" if acted else "not_run"


def check_advice(st, census, acted, now):
    """Judge each advice and alarm in state st, changing it in place. 'moved' clears the advice; 'alarm' moves it to the
    stage's alarm; 'waiting' and 'not_run' keep it, so the fix is given once and advise() never gives it again. An alarm
    clears when its stage's count falls below the count it was raised at."""
    for stage, adv in list(st["advice"].items()):
        how = effect(adv, census.get(stage, 0), bool(acted.get(stage)), now)
        if how == "moved":
            del st["advice"][stage]
        elif how == "alarm":
            del st["advice"][stage]
            st["alarm"][stage] = {"count": census.get(stage, 0), "at": now}
    for stage, al in list(st["alarm"].items()):
        if census.get(stage, 0) < al["count"]:
            del st["alarm"][stage]


def advise(st, stage, count, now):
    """The stage's fix, once: None while advice for the stage waits or its alarm is open (the alarm is what the lead reads)."""
    if stage is None or stage in st["alarm"] or stage in st["advice"]:
        return None
    st["advice"][stage] = {"count": count, "at": now}
    return FIXES[stage]


def _path(p):
    return os.path.join(p.dir, "watchdog.json")


def _entries(d):
    """The advice or alarm entries of a state dict as {stage: {count, at}}: a corrupt entry is dropped, so the state heals."""
    if not isinstance(d, dict):
        return {}
    return {s: {"count": int(v["count"]), "at": float(v["at"])} for s, v in d.items()
            if s in STAGES and isinstance(v, dict) and _num(v.get("count")) and _num(v.get("at"))}


def _load(p):
    try:
        with open(_path(p), encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = {}
    if not isinstance(st, dict):
        st = {}
    at = st.get("at")
    hoisted = st.get("hoisted")
    hoisted = {s: v for s, v in hoisted.items() if s in STAGES and isinstance(v, str)} if isinstance(hoisted, dict) else {}
    return {"at": float(at) if _num(at) else None, "advice": _entries(st.get("advice")), "alarm": _entries(st.get("alarm")),
            "hoisted": hoisted}


def note(p, now):
    """The last tick's notes, joined, while that tick is fresh (inside 2 GAP_S); '' otherwise. The self-check leads with it."""
    try:
        with open(_path(p), encoding="utf-8") as f:
            st = json.load(f)
        at, notes = st.get("at"), st.get("note")
        if isinstance(at, (int, float)) and 0 <= now - at < 2 * GAP_S and isinstance(notes, list):
            return "; ".join(str(x) for x in notes if isinstance(x, str))
    except (OSError, ValueError, AttributeError):
        pass
    return ""


def census(p, now, briefs=None, pilot=None):
    """{parked, held, land, land_wait_h, ship, ship_wait_h, idle, queued, pilot, ids}: the counts of the open work and the
    hours its oldest wait, each read once. pilot is (n, task, why) from pilot_repeats, read from the ledger when None.
    ids names each stage's tasks: the ones a hoist picks from."""
    from sampo import lanes, recover, selfcheck
    briefs = c.load_briefs(p) if briefs is None else briefs
    open_ = [b for b in briefs if b.status not in c.CLOSED]
    open_ids = {b.id for b in open_}
    parked = [b.id for b in open_ if b.meta.get("lane") and lanes.parked(b) and now - lanes._stop(b)[1] > PARKED_BAR_S]
    held = [t for t in (recover.held(p) or {}) if t in open_ids]
    awaiting_list = lanes.awaiting_merge(p, briefs)
    awaiting = set(awaiting_list)
    waits = [now - t for t in (_returned(b) for b in briefs if b.id in awaiting) if t is not None]
    got = selfcheck.unshipped_read(p, now)
    working = lanes._slots(p, briefs)[0]  # (working, done, stalled)
    queued = [b.id for b in open_ if b.status == "planned" and not b.meta.get("builder")]
    pn, ptask, _ = pilot if pilot is not None else pilot_repeats(_read(p, ("pilot_done",), now - WINDOW_DAYS * 86400))
    return {"parked": len(parked), "held": len(held), "land": len(awaiting_list),
            "land_wait_h": round(max(waits) / 3600, 2) if waits else 0,
            "ship": got[0] if got else 0, "ship_wait_h": round(got[1] / 3600, 2) if got else 0,
            "idle": max(0, lanes.builders_cap(p) - len(working)), "queued": len(queued), "pilot": pn,
            "ids": {"parked": parked, "held": held, "land": [b.id for b in briefs if b.id in awaiting],
                    "idle": queued, "pilot": [ptask] if pn else []}}


def hoist(p, stage, ids, st, briefs, now):
    """T-6859: the stage's task to the top of the queue (priority urgent, which the queue ranks first): the one hoisted for
    the stage before while it is open, else the first open one of ids, else one new task (kept by a key naming the stage and
    the day, so a stage asks once a day). Returns the task's id."""
    from sampo import cli, eco
    open_ = {b.id: b for b in briefs if b.status not in c.CLOSED}
    tid = st["hoisted"].get(stage)
    if tid not in open_:
        tid = next((i for i in ids if i in open_), None)
    if tid is None:
        day = time.strftime("%Y-%m-%d", time.gmtime(now))
        b, _ = eco.capture_once(p, f"Throughput: {stage} is past its bar. {FIXES[stage]}", "FIX", "discovered",
                                key=f"throughput watchdog {stage} {day}")
        if b.status in c.CLOSED:  # capture_once returns the day's keyed brief even when closed: nothing to hoist
            st["hoisted"].pop(stage, None)
            return None
        tid = b.id
    cur = open_.get(tid)
    if cur is None or cur.priority != "urgent":
        cli.mutate(p, tid, lambda x: x.meta.update(priority="urgent"), "watchdog_hoist", data={"stage": stage})
    st["hoisted"][stage] = tid
    return tid


def _acted(p, since):
    """{stage: True} for each stage in since (stage: the time its advice was given) whose action kinds ran at or after it."""
    kinds = tuple({k for s in since for k in ACTS.get(s, ())})
    if not kinds:
        return {}
    evs = _read(p, kinds, min(since.values()))
    return {s: any(e.get("event") in ACTS.get(s, ()) and (_at(e.get("ts")) or 0) >= at for e in evs)
            for s, at in since.items()}


def _alarm_note(stage, al, n, now):
    return (f"the {stage} alarm is open ({int((now - al['at']) / 3600)} h): the {stage} advice ran and {n} item(s) still sit "
            f"at {stage}; the advice is not repeated")


def tick(p, now=None):
    """The tick's pass: None inside GAP_S of the last one; else the state written (outcome, census, advice, alarm, hoisted,
    note). Each crossing and the outcome's regressed stage get their advice once and their task hoisted to the top."""
    now = time.time() if now is None else now
    st = _load(p)
    if st["at"] is not None and 0 <= now - st["at"] < GAP_S:
        return None
    briefs = c.load_briefs(p)
    closed = {b.id for b in briefs if b.status in c.CLOSED}
    returns = {b.id: t for b in briefs if b.id not in closed and (t := _returned(b)) is not None}
    out = outcome_of(_read(p, OUTCOME_KINDS, now - LOOKBACK_DAYS * 86400), now, closed=closed, returns=returns)
    cen = census(p, now, briefs)
    check_advice(st, cen, _acted(p, {s: a["at"] for s, a in st["advice"].items()}), now)
    notes, v, own = [], verdict(out, cen), {}
    found = {}  # stage: (count, why), in order
    for stage, count, why in crossings(cen):
        found.setdefault(stage, (count, why))
    if v:
        notes.append(f"throughput regressed: builder-done to on trunk median {out['median_h']} h, p90 {out['p90_h']} h "
                     f"(open lanes counted at now; watchdog defaults {MEDIAN_BAR_H} h and {P90_BAR_H} h, not set by you); "
                     f"landed only: median {out['landed_median_h']} h, p90 {out['landed_p90_h']} h over "
                     f"{out['landed_n']} timed; {out['landed']} landed in {out['window_h']} h, "
                     f"{out['returned_open']} returned and not landed")
        try:
            own = _owner_less(p, briefs, out, cen)
        except Exception as e:  # the causes that cannot be read never cost the alarm's numbers
            notes.append(f"owner-less lanes not read ({c.fit(c.plain(str(e)), 120)})")
        if own:
            notes.append("owner-less returned lanes: " + "; ".join(
                f"{cause} {r['n']} ({', '.join(r['ids'])})"
                for cause, r in sorted(own.items(), key=lambda kv: (-kv[1]["n"], kv[0]))))
        if v["stage"]:
            found.setdefault(v["stage"], (v["count"], "the builder-done hours regressed"))
        if v["ship"]:
            found.setdefault("ship", (v["ship"], "named beside the regression"))
    for stage, (count, why) in found.items():
        fix = advise(st, stage, count, now)
        if fix is None:
            fix = "its alarm is open, below" if stage in st["alarm"] else "advice is out; watching whether its count moves"
        try:
            tid = hoist(p, stage, cen["ids"].get(stage, []), st, briefs, now)
            moved = f"{tid} is at the top of the queue" if tid else "no open task to hoist (today's keyed task is closed)"
        except Exception as e:  # a hoist that fails never costs the tick's note
            moved = f"not hoisted ({c.fit(c.plain(str(e)), 120)})"
        notes.append(f"{count} item(s) at {stage} ({why}): {fix}; {moved}")
    notes += [_alarm_note(s, al, cen.get(s, 0), now) for s, al in st["alarm"].items()]
    st.update({"at": now, "outcome": out, "census": cen, "ownerless": own, "note": notes})
    c.write_atomic(_path(p), json.dumps(st, indent=1, sort_keys=True))
    return st
