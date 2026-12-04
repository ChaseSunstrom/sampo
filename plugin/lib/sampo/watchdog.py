"""T-6859: the throughput watchdog. Each tick reads one outcome and one stage census, both model-free, from what Sampo already
records. tick() runs at most once per GAP_S (30 min); the callers are the hourly tick and the Stop hook's sweep, so the
cadence is theirs, never faster than GAP_S and no slower than the one that calls it.

  outcome   builder-done to on trunk. A lane whose builder returned (its first builder_mark that returned) and landed (its
            last lane_landed) counts its hours from the return to the landing. A returned lane not landed yet counts its
            hours so far (a censored hour: now less the return), so a stall moves the median and p90 too. The return of an
            open lane is its brief's builder_returned stamp, so a lane returned longer ago than the ledger's read still counts.
            The landed lanes' median and p90 hours, the open lanes' median and p90 age, the lanes landed in the window, and
            the returned lanes not landed (returned_open).
  census    where the open work sits now: parked past 2 h (lanes.parked), held (recover.held, open tasks only), waiting on a
            land (lanes.awaiting_merge) and how long the oldest waited, waiting on a ship (selfcheck.unshipped_read) and how
            long the oldest waited, idle runner slots (lanes.builders_cap less the working ones), queued (planned tasks with
            no builder), and the pilot's repeated identical exception (pilot_done events in the window). ids names each
            stage's tasks, the ones a hoist picks from.

A measure past its bar is a crossing: a lane parked past 2 h, a pilot exception repeated PILOT_REPEAT times, a land or a
ship waiting past its hours. Idle slots with tasks queued have no bar of their own. A regressed outcome (the landed median
or p90 past its bar; OPEN_MIN_N lanes or more returned and not landed with their median or p90 age past those bars; or no lane
landed while MIN_N returned) names the item stage (parked, held, land) holding most of the open returned lanes when the
backlog regressed, else the one most items sit in, or idle when tasks are queued and no item stage holds anything, and
names ship beside it. T-8885: the note also names the returned lanes not landed by cause (ownerless()) with their ids. Each crossing names its stage and that stage's fix, once; the stage's task goes to the top of the
queue (priority urgent), or one new task is captured when the stage has none open.
The advice is checked after WAIT_S: an action of the stage's kinds that ran and left its count where it was raises the
stage's alarm and is not repeated as advice; a count that moved clears the advice and any alarm. An open alarm is in every
tick's note until it clears. State: watchdog.json in the project folder, written atomically. The note the lead reads is
state["note"].

While the user is away (away_now: their silence runs up to now), each tick also checks the overnight items, model-free, and
notes each broken one: the disk under DISK_FLOOR_GB, finished lanes waiting to land with no land running, queued tasks with
no runner, lanes the land left for a hand close (T-8621; named while no land runs) (overnight). Two of them the tick starts
itself (T-8460): a land (--batch 16) or the runner, detached and awaited by no one, at most once per GAP_S. The disk, the
hand closes and the rest stay notes: the lead runs the fix the note names."""
import glob
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import time

from sampo import core as c

GAP_S = 1800  # ticks closer together than this are one tick
WINDOW_DAYS = 1  # the outcome's window: the landings counted, and the lanes landed an hour
LOOKBACK_DAYS = 7  # the ledger is read this far back for the landings; open lanes' returns come from their briefs
MEDIAN_BAR_H, P90_BAR_H = 24, 72  # watchdog defaults (not set by the user): builder-done to on trunk, hours
MIN_N = 3  # lanes timed (landed, or returned and not landed) before the outcome is judged
OPEN_MIN_N = 2  # open lanes before their age is a backlog: one lane's median is its own age, a parked or land crossing's to name
WAIT_S = 2 * GAP_S  # after advice, the watchdog waits this long before the ledger decides
PARKED_BAR_S = 2 * 3600  # the user's bar: a lane parked longer than this is a crossing
LAND_BAR_H = SHIP_BAR_H = 24  # watchdog defaults: a finished lane or a landed commit waiting longer than this
PILOT_REPEAT = 3  # the user's bar: the same pilot exception this many times in the window
DISK_FLOOR_GB = 9  # T-8186: under this much free, free lane caches before any train starts
OVERNIGHT_KEYS = ("land", "runner")  # T-8460: the overnight checks the tick starts the fix of, once per GAP_S each
LAND_ARGV = ["lane", "land", "--bg", "--batch", "16"]  # T-8621: the land the tick starts trains 16 lanes at a time (default 8)
HAND_TAIL_BYTES = 256 * 1024  # T-8621: the land.log tail read for the lanes left for a hand close
HAND_RX = re.compile(r"\b(?:left for a hand close|hand close) (T-\d+):")  # the words the land prints (hooks._OUT_SKILLS)
RUNNER_ARGV = ["run", "--parallel", "32", "--max", "60"]  # T-8460: the runner run_keeper.sh keeps (its pgrep matches this form)
RUNNER_GATE = "T-7801"  # T-8460: the runner starts only once this task is on trunk (the user's one-night gate)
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


def _p90r(xs):
    return round(_p90(xs), 2) if xs else None


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _read(p, kinds, since):
    """The ledger lines of these kinds at or after the epoch second `since`."""
    return c.ledger_events(p, kinds, since=c.iso(since))


def outcome_of(evs, now, days=WINDOW_DAYS, closed=(), returns=None):
    """{n, landed, returned_open, open_ids, landed_median_h, landed_p90_h, open_median_age_h, open_p90_age_h,
    open_max_h, per_hour, window_h} over ledger dicts. A lane landed in the window is timed from its first builder return
    to its landing (when it has a return before the landing); those hours are the landed_* keys. A lane returned but not
    landed is timed to now, unless its task is in `closed`; those hours are the open_* keys (its age so far), open_ids
    its tasks. The verdict judges the landed and open keys apart: no combined hour is kept. `returns`
    ({task: epoch}) is each open lane's current return from its brief: it sets the return of a lane not landed, so a
    return older than the ledger's read still counts. n counts the timed lanes; the hour keys are None with none.
    per_hour is the lanes landed in the window an hour."""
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
    since, landed, landed_h, open_h, open_ids = now - days * 86400, 0, [], [], []
    for tid, m in marks.items():
        if "landed" in m:
            if since <= m["landed"] <= now:
                landed += 1  # counted even when it has no return to time it from
                if "returned" in m and m["landed"] >= m["returned"]:
                    landed_h.append((m["landed"] - m["returned"]) / 3600)
        elif "returned" in m and tid not in closed and m["returned"] <= now:
            open_h.append((now - m["returned"]) / 3600)
            open_ids.append(tid)
    window_h = days * 24
    return {"n": len(landed_h) + len(open_h), "landed": landed, "returned_open": len(open_h), "open_ids": sorted(open_ids),
            "landed_median_h": _med(landed_h), "landed_p90_h": _p90r(landed_h),
            "open_median_age_h": _med(open_h), "open_p90_age_h": _p90r(open_h),
            "open_max_h": round(max(open_h), 2) if open_h else None,
            "per_hour": round(landed / window_h, 3), "window_h": window_h}


def _med(xs):
    return round(statistics.median(xs), 2) if xs else None


def _regressed(out):
    """(stalled, late, backlog): no lane landed while MIN_N returned; the landed median or p90 past its bar; OPEN_MIN_N or
    more lanes returned and not landed whose median or p90 age is past those bars (one old lane alone is a crossing's to name,
    parked or land, not a throughput regression)."""
    stalled = out["landed"] == 0 and out["returned_open"] >= MIN_N
    late = (out["landed_median_h"] or 0) > MEDIAN_BAR_H or (out["landed_p90_h"] or 0) > P90_BAR_H
    backlog = out["returned_open"] >= OPEN_MIN_N and ((out["open_median_age_h"] or 0) > MEDIAN_BAR_H
                                                      or (out["open_p90_age_h"] or 0) > P90_BAR_H)
    return stalled, late, backlog


def throughput_note(out, v):
    """The alarm's text for a regressed outcome: which half regressed (the open backlog, the landed hours, or both), the
    open backlog first with the stage holding its lanes, then the landed lanes' own hours, so a slow land is never blamed
    for a backlog of returns that never landed."""
    stalled, late, backlog = _regressed(out)
    halves = [h for h, on in (("open backlog", stalled or backlog), ("landed hours", late)) if on]
    parts = []
    if stalled or backlog:  # T-8697 review: the backlog is named only when it is the cause
        if v and v.get("stage") and v.get("of") == "backlog":
            stage = f", most of them in stage {v['stage']} ({v['count']})"
        elif v and v.get("stage"):
            stage = f", none in an item stage; the census stage most items sit in: {v['stage']} ({v['count']})"
        else:
            stage = ", no census stage holds items"
        parts.append(f"open backlog: {out['returned_open']} lanes returned and not landed, open median age "
                     f"{out['open_median_age_h']} h, open p90 age {out['open_p90_age_h']} h "
                     f"(oldest {out['open_max_h']} h){stage}")
    landed = f"landed in {out['window_h']} h: {out['landed']}"
    if out["landed_median_h"] is not None:
        landed += f", landed median {out['landed_median_h']} h, landed p90 {out['landed_p90_h']} h"
    parts.append(landed)
    return (f"throughput regressed ({' and '.join(halves)}): {'; '.join(parts)} (watchdog bars {MEDIAN_BAR_H} h median "
            f"and {P90_BAR_H} h p90, on landed hours and on the open age of {OPEN_MIN_N} or more lanes; defaults, not set by you)")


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
    """None while the outcome is within its bars or too few lanes are timed; else {stage, count, of, fix, ship}. A
    regression is _regressed's. When the open backlog regressed, the stage is the item stage holding most of its lanes
    (census ids against open_ids; of "backlog"); else, or when none of them sits in one, the item stage most items sit in
    (of "census"; ITEM_STAGES order breaks a tie); idle is named only when tasks are queued and no item stage holds
    anything. ship is its own finding beside the stage, never the stage. Nothing to name: stage None and the fix says so."""
    if out["n"] < MIN_N:
        return None
    stalled, late, backlog = _regressed(out)
    if not (stalled or late or backlog):
        return None
    ship = census.get("ship", 0)
    ids, mine = census.get("ids") or {}, set(out.get("open_ids") or ())
    held = {s: len(mine & set(ids.get(s) or ())) for s in ITEM_STAGES} if (stalled or backlog) else {}
    top = max(ITEM_STAGES, key=lambda s: held.get(s, 0))
    of = "backlog"
    if not held.get(top):
        top, of = max(ITEM_STAGES, key=lambda s: census.get(s, 0)), "census"
    if of == "backlog":
        stage, count = top, held[top]
    elif census.get(top):
        stage, count = top, census[top]
    elif census.get("idle") and census.get("queued"):
        stage, count = "idle", census["idle"]
    else:
        stage, count = None, 0
    fix = FIXES[stage] if stage else (None if ship else "no stage holds items: the hours are spent in the builders' own work")
    return {"stage": stage, "count": count, "of": of, "fix": fix, "ship": ship}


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
    ids = out["open_ids"]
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


def _is_run(argv):
    """T-8460: argv is a `sampo run` or `fm run`: the CLI is the program, or the script an interpreter runs, and `run` is its
    command. A grep or a shell that merely names the words is not a runner."""
    if not argv:
        return False
    prog = os.path.basename(argv[0])
    i = 1 if prog.startswith(("python", "bash", "sh", "zsh", "node")) else 0
    while i < len(argv) and argv[i].startswith("-"):  # an interpreter's options (python3 -I, -u): the script follows them
        i += 1
    return i + 1 < len(argv) and os.path.basename(argv[i]) in ("sampo", "fm") and argv[i + 1] == "run"


def runner_alive():
    """T-8230: True while a `sampo run` (or `fm run`) process runs. Read from /proc: the check starts no subprocess."""
    for path in glob.glob("/proc/[0-9]*/cmdline"):
        try:
            with open(path, "rb") as f:
                argv = [a.decode("utf-8", "replace") for a in f.read().split(b"\0")]
        except OSError:
            continue
        if _is_run(argv):
            return True
    return False


LAUNCH_LOG = "watchdog-starts.log"  # T-8460: the started commands' output, in the project folder, appended


def launch(p, argv):
    """T-8460: start `fm ARGV` detached, in the project, and return at once: nothing is awaited, and the output goes to
    LAUNCH_LOG. The pilots' FOREMAN_PILOT_* settings are not passed on (a standing rule). False when the CLI cannot start."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("FOREMAN_PILOT_")}
    try:
        with open(os.path.join(p.dir, LAUNCH_LOG), "ab") as log:
            subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), *argv], cwd=p.root, env=env, stdin=subprocess.DEVNULL,
                             stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        return True
    except OSError:
        return False


def away_now(p, now):
    """T-8186: True when the user's silence runs up to now (their last prompt is at least 2 h back)."""
    from sampo import away
    got = away.since(p, now)
    return bool(got) and abs(c.parse_ts(got[0]).timestamp() + got[1] - now) < 1


def _start(p, key, argv, why, launched, now, ok):
    """T-8460: start the fix of a broken overnight check, at most once per GAP_S per check (a land that exits at once is not
    started again in a loop; a clock that steps back does not reopen the gate). launched maps the check to the time it was last
    started; ok is False while the disk is under the floor, so the free-up comes first. The note says what happened."""
    cmd = "fm " + " ".join(argv)
    last = launched.get(key)
    if not ok:
        return f"{why}: not started while the disk is under the floor; free the disk, then the check starts it"
    # A stamp up to GAP_S ahead (the clock stepped back a little) still holds the gate; a stamp further ahead is a bad clock,
    # so it is taken as stale: at most one extra start per step-back, never a runner idle for days.
    if last is not None and -GAP_S <= now - last < GAP_S:
        return f"{why}: `{cmd}` was started {max(0, int((now - last) // 60))} min ago; read its log before a second start"
    if not launch(p, argv):
        return f"{why}: could not start `{cmd}`; run it by hand"
    launched[key] = now
    return f"{why}: started `{cmd}` (detached; output in {LAUNCH_LOG})"


def _on_trunk(p, tid):
    """T-8460: True when a commit of task tid is on trunk (the project checkout's HEAD). The runner's gate: the one night's
    runner starts only once the task the user named is merged."""
    return bool(c._git(p.root, "log", "-1", "--format=%h", "-E", f"--grep={tid}([^0-9]|$)").strip())


def hand_closes(p):
    """T-8621: the ids the land log's last HAND_TAIL_BYTES name as left for a hand close and whose tasks are still open, in the
    order the log first names them. Model-free: a read of the log and of the briefs. [] when the log is missing or unreadable."""
    try:
        with open(os.path.join(p.dir, "land.log"), "rb") as f:
            size = f.seek(0, os.SEEK_END)
            f.seek(max(0, size - HAND_TAIL_BYTES))
            raw = f.read()
    except OSError:
        return []
    text = raw.decode("utf-8", "replace")
    if size > HAND_TAIL_BYTES:  # the cut falls inside a line: that first part line is not read
        text = text.partition("\n")[2]
    named = list(dict.fromkeys(HAND_RX.findall(text)))
    if not named:
        return []
    open_ = {b.id for b in c.load_briefs(p) if b.status not in c.CLOSED}
    return [t for t in named if t in open_]


def overnight(p, cen, now=None, launched=None):
    """T-8186, T-8230 and T-8460: the overnight checks, model-free, one note line per broken check (none when all is sane): the
    disk under DISK_FLOOR_GB (a note: freeing caches deletes data, so the lead picks what goes); finished lanes waiting to land
    with no land running (started, with --batch 16); queued tasks with no runner (started, once RUNNER_GATE is on trunk); and,
    with no land running, the lanes the land log says it left for a hand close whose tasks are still open (T-8621: a note
    naming them and sampo:hand-close, never a start: the lead closes them). The parked and stalled lanes and the idle slots
    are the census's own measures, not repeated here. Not done by the tick (T-8460 gap, open): trunk health (a red trunk
    fixed in a lane or its merge reverted), stuck-lane fixers and the builder and CPU checks."""
    from sampo import train
    now = time.time() if now is None else now
    launched = {} if launched is None else launched
    gb = shutil.disk_usage(os.path.expanduser("~")).free / 1e9
    out = []
    ok = gb >= DISK_FLOOR_GB
    if not ok:
        out.append(f"disk {gb:.1f} GB free, under the {DISK_FLOOR_GB} GB floor: free lane caches before any train starts")
    if cen.get("land") and not train.landing(p):
        out.append(_start(p, "land", LAND_ARGV,
                          f"{cen['land']} finished lane(s) wait to land and no land runs", launched, now, ok))
    if not train.landing(p) and (hand := hand_closes(p)):
        out.append(f"{len(hand)} lane(s) the land left for a hand close are still open ({', '.join(hand[:12])}{f' and {len(hand) - 12} more' if len(hand) > 12 else ''}) and no land runs: "
                   f"load sampo:hand-close and close them")
    if cen.get("queued") and _on_trunk(p, RUNNER_GATE) and not runner_alive():
        out.append(_start(p, "runner", RUNNER_ARGV, f"{cen['queued']} task(s) queued and no runner runs", launched, now, ok))
    return out


def _overnight_notes(p, cen, now, launched):
    """The overnight checks while the user is away; [] otherwise. A failing check never costs the tick's note."""
    try:
        return overnight(p, cen, now, launched) if away_now(p, now) else []
    except Exception as e:
        return [f"overnight checks: {c.fit(c.plain(str(e)), 120)}"]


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
    launched = st.get("launched")
    launched = {k: float(v) for k, v in launched.items() if k in OVERNIGHT_KEYS and _num(v)} \
        if isinstance(launched, dict) else {}
    return {"at": float(at) if _num(at) else None, "advice": _entries(st.get("advice")), "alarm": _entries(st.get("alarm")),
            "hoisted": hoisted, "launched": launched}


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
        notes.append(throughput_note(out, v))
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
    notes += _overnight_notes(p, cen, now, st["launched"])
    notes += [_alarm_note(s, al, cen.get(s, 0), now) for s, al in st["alarm"].items()]
    st.update({"at": now, "outcome": out, "census": cen, "ownerless": own, "note": notes})
    c.write_atomic(_path(p), json.dumps(st, indent=1, sort_keys=True))
    return st
