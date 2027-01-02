"""T-3845: `sampo scorecard [--json]`: the direction's measures (research/direction.md section 8, the user's standing
direction of 2026-11-08, T-3839), each a number with a bar and a pass or fail mark, read model-free from what Sampo
already records. The eight:

  user asks not landed      the user's own open asks (selfcheck.open_asks): how many and how old the oldest is
  landed not shipped        commits since the last sampo ship (selfcheck.unshipped_read): the oldest one's age
  lanes waiting             finished lanes that only wait on a merge (lanes.awaiting_merge)
  agent CPU share           the sessions' share of the machine, averaged over the kept samples (cpu.series); past its bar only
                            while /proc/pressure/cpu some avg300 is over CPU_WAIT_PCT (T-15258)
  tokens per closed task    the last TOKENS_DAYS days' input-equivalent spend (cost.task_costs) over the tasks closed
  steers per day            the avoidable steers the meter read in the last STEERS_DAYS days (steermeter.rate) a day
  steers rising with age    T-10504: the avoidable-steer rate of the oldest session-age band over the youngest's, in points
                            per 100 messages (steermeter.age_trend, the last AGE_DAYS days); fails at FLAT_PTS or more
  Kalevala towers climbing  the share of opened towers past their first generation (rune.towers)

The bars are the named constants below, set from the direction's table; a measure that cannot be read (no ship ref, no
samples, nothing read, no tower) is "n/a" and never a miss. The hourly tick (night.tick) calls tick(): once GAP_S has
passed since the last counted tick it reads the measures, and a measure past its bar on DRIFT_TICKS counted ticks in a
row becomes one captured task naming it, its value and its bar. A recovery, or an unreadable tick, starts its count
over; no second task while the first is open; a task closed while the measure still fails is asked again only every
REFILE_TICKS ticks. The counts live in the project's state (scorecard.json), written atomically by the tick, which
holds the project's tick lock."""
import json
import os
import time

from sampo import core as c
from sampo import selfcheck
from sampo import steermeter

# The bars. Each is what the direction asks for, not what the machine does today: a bar the numbers sit past is the point.
ASKS_OLDEST_H = 24  # no ask of the user's open longer than a day
SHIP_OLDEST_H = selfcheck.SHIP_H  # landed work reaches GitHub within the self-check's own bar
LANES_WAITING_MAX = selfcheck.WAIT_MIN - 1  # under the count at which the self-check says a pile waits
# agent CPU share: the project's goal (cpu.goal: 10% of the machine unless `sampo cpu goal` set another)
TOKENS_TTL_S = 86400  # the tick reads the spend at most this old
TOKENS_DAYS, TOKENS_PER_TASK_MAX = 7, 6_000_000  # input-equivalent tokens (cost.weighted) per task closed in the window
STEERS_DAYS, STEERS_PER_DAY_MAX = 7, 3.0  # avoidable steers a day: the user should not need to say it
STEER_AGE_RISE_MAX = steermeter.FLAT_PTS  # points per 100: a rise with session age of this much is "up" (a bar of "<": the rise itself fails)
TOWERS_CLIMBING_MIN = 50.0  # percent of the opened towers past their first generation
GAP_S = 1800  # ticks closer together than this are one tick (the Stop hook's sweep runs the tick as well as the timer)
DRIFT_TICKS, REFILE_TICKS = 2, 24  # misses in a row that make a task; a closed one is asked again after this many more
LABELS = {"asks": "user asks not landed", "shipped": "landed not shipped", "lanes": "lanes waiting",
          "cpu": "agent CPU share", "tokens": "tokens per closed task", "steers": "steers per day",
          "steer_age": "steers rising with session age", "towers": "Kalevala towers climbing"}
# T-8442: the command to look at for a backlog measure past its bar, named in the verb's line and in the drift task
# (asks names its own: sampo concerns lists only the steer meter's concerns, so an ask counted from briefs names the brief)
ACTIONS = {"shipped": "`sampo ship`, which needs the publish grant", "steers": "`sampo steers`", "steer_age": "`sampo steers`"}


def _num(v):
    return f"{v:,.0f}" if isinstance(v, (int, float)) and abs(v) >= 1000 else f"{v:g}"


def asks(p, briefs, now):
    # T-5473: an archived task is done work: a concern whose tasks are archived is landed, not one with no task
    held, rows = selfcheck.open_asks(p, briefs, max_days=None)
    if held:
        rows = selfcheck.concern_rows(held, max_days=None)
    joined = selfcheck.joined_asks(briefs)
    if not rows and not joined:
        return {"value": 0, "count": 0, "detail": "none open"}
    linked = {tid for _, concern in rows for tid in concern.get("tasks", ())} if held else set()
    if joined and (not rows or joined[0]["age_days"] >= rows[0][0]):
        made, fid, held = joined[0]["age_days"], joined[0]["id"], False
    else:
        made, first = rows[0]
        fid = first["id"] if held else first.id
    count = len(rows) + sum(row["id"] not in linked for row in joined)
    act = f"`sampo concerns answer {fid} \"<text>\"`" if held else f"`sampo task show {fid}`"
    return {"value": round(made * 24, 1), "count": count, "action": act, "joined_asks": joined,
            "detail": f"{count} ask(s), the oldest {selfcheck._age(made * 86400)} ({fid})"}


def shipped(p, briefs, now):
    got = selfcheck.unshipped_read(p, now)
    if got is None:
        return {"value": None, "detail": "no ship yet, or the ship ref is off this history"}
    n, oldest = got
    return {"value": round(oldest / 3600, 1), "count": n,
            "detail": f"{n} commit(s), the oldest {selfcheck._age(oldest)}" if n else "everything landed is shipped"}


def lanes(p, briefs, now):
    from sampo import lanes as slanes
    tdir = os.path.join(p.dir, "tasks")
    waiting = slanes.awaiting_merge(p, [b for b in briefs if os.path.dirname(b.path) == tdir])
    return {"value": len(waiting), "detail": f"{len(waiting)} finished lane(s) wait on a merge"
            + (f": {', '.join(waiting[:3])}{' …' if waiting[3:] else ''}" if waiting else "")}


CPU_WAIT_PCT = 20.0  # T-15258: the agents' share past its bar counts only while some 'some avg300' of the CPU is over this


def cpu_wait():
    """T-15258: /proc/pressure/cpu's 'some avg300' (the share of the last 5 minutes in which a task waited for a CPU), or
    None when the file cannot be read."""
    try:
        with open(c.PSI_CPU_PATH, encoding="ascii") as f:
            return float(f.readline().split("avg300=", 1)[1].split()[0])
    except (OSError, ValueError, IndexError):
        return None


def cpu(p, briefs, now):
    from sampo import cpu as scpu
    g = scpu.goal(p)
    got = scpu.series(g, now=now)
    if not got:
        return {"value": None, "bar": g, "detail": "no CPU samples in the last 30 minutes"}
    avg, wait = got["avg"], cpu_wait()
    waiting = wait is not None and wait > CPU_WAIT_PCT
    who = (f"other programs wait for the CPU (some avg300 {wait:g})" if waiting else
           f"no program waits (some avg300 {wait:g})" if wait is not None else "no /proc/pressure/cpu: never past its bar")
    return {"value": avg, "bar": g, "ok": not (avg > g and waiting),
            "detail": f"{avg:g}% of the machine's {scpu.ncores()} cores on average over the kept samples; {who}"}


def _spent(p, now, fresh):
    """The window's spend: cost.task_costs rescans days of transcripts, so the hourly tick reads a copy up to
    TOKENS_TTL_S old (tokens.json beside scorecard.json); the verb reads fresh and refreshes it."""
    from sampo import cost
    path = os.path.join(p.dir, "tokens.json")
    if not fresh:
        try:
            with open(path, encoding="utf-8") as f:
                st = json.load(f)
            if isinstance(st.get("at"), (int, float)) and isinstance(st.get("spent"), (int, float)) \
                    and 0 <= now - st["at"] < TOKENS_TTL_S:
                return st["spent"]
        except (OSError, ValueError, AttributeError):
            pass
    spent = sum(cost.task_costs(p, TOKENS_DAYS).values())
    try:
        c.write_atomic(path, json.dumps({"at": now, "spent": spent}))
    except OSError:
        pass
    return spent


def tokens(p, briefs, now, fresh=False):
    since = c.iso(now - TOKENS_DAYS * 86400)[:19]  # the digest's own count of done tasks, archived ones too (cost._week)
    closed = sum(1 for b in briefs
                 if b.status == "done" and str(b.meta.get("updated", ""))[:19] >= since)
    if not closed:
        return {"value": None, "detail": f"no task closed in the last {TOKENS_DAYS} days"}
    spent = _spent(p, now, fresh)
    return {"value": round(spent / closed), "count": closed,
            "detail": f"{_num(spent)} tokens over {closed} task(s) closed in {TOKENS_DAYS} days"}


def steers(p, briefs, now):
    from sampo import steermeter
    since = c.iso(now - STEERS_DAYS * 86400)
    avoidable, read = steermeter.rate(p, since)
    if not read:
        return {"value": None, "detail": f"no message read in the last {STEERS_DAYS} days"}
    return {"value": round(avoidable / STEERS_DAYS, 1),
            "detail": f"{avoidable} avoidable of {read} read in {STEERS_DAYS} days"}


def steer_age(p, briefs, now):
    """T-10504: how far the avoidable-steer rate of the oldest session-age band sits above the youngest's (points per
    100 messages, the steer meter's own bands over the last AGE_DAYS days). n/a until two bands have MIN_TREND read."""
    sm = steermeter
    t = sm.age_trend(sm.by_age(sm.rows(p), c.iso(now - sm.AGE_DAYS * 86400)))
    if t is None:
        return {"value": None, "detail": f"fewer than two session-age bands with {sm.MIN_TREND} messages read in {sm.AGE_DAYS} days"}
    return {"value": t["diff"], "detail": f"avoidable steers per 100 messages: {t['oldest']} sessions {t['diff']:+g} points on {t['youngest']} sessions"}


def towers(p, briefs, now):
    from sampo import rune
    rows = [t for t in rune.towers(p) if t["name"] != "root"]
    if not rows:
        return {"value": None, "detail": "no tower opened yet"}
    up = sum(1 for t in rows if (t.get("generation") or 0) >= 1)
    return {"value": round(100.0 * up / len(rows), 1), "count": up,
            "detail": f"{up} of {len(rows)} towers past their first generation"}


# name, read, bar, op, unit: a bar of None is the read's own (the project's CPU goal)
MEASURES = (("asks", asks, ASKS_OLDEST_H, "<=", "h"), ("shipped", shipped, SHIP_OLDEST_H, "<=", "h"),
            ("lanes", lanes, LANES_WAITING_MAX, "<=", ""), ("cpu", cpu, None, "<=", "%"),
            ("tokens", tokens, TOKENS_PER_TASK_MAX, "<=", "tokens"), ("steers", steers, STEERS_PER_DAY_MAX, "<=", "/day"),
            ("steer_age", steer_age, STEER_AGE_RISE_MAX, "<", "pts"),
            ("towers", towers, TOWERS_CLIMBING_MIN, ">=", "%"))


def compute(p, now=None, fresh=False):
    """[{name, label, value, bar, op, unit, ok, detail[, count]}], one per measure in the direction's order. ok is True or
    False against the bar, None when the measure cannot be read (value None): a read that raises is n/a, with its error."""
    now = time.time() if now is None else now
    # One snapshot for asks and tokens, including completed work. Lanes filters it to the current tasks directory.
    briefs = c.load_briefs(p, include_archive=True)
    out = []
    for name, read, bar, op, unit in MEASURES:
        try:
            got = read(p, briefs, now, fresh=True) if fresh and name == "tokens" else read(p, briefs, now)
        except Exception as e:  # noqa: BLE001: one unreadable measure never costs the others
            got = {"value": None, "detail": f"not read: {c.fit(c.plain(str(e)), 120)}"}
        bar = got.pop("bar", bar)
        act = got.pop("action", ACTIONS.get(name))
        judged = got.pop("ok", None)  # T-15258: a read that judges its own bar (cpu: past only while others wait)
        v = got.get("value")
        ok = None if v is None else judged if judged is not None else (
            v <= bar if op == "<=" else v < bar if op == "<" else v >= bar)
        row = {"name": name, "label": LABELS[name], "value": v, "bar": bar, "op": op, "unit": unit, "ok": ok, **got}
        if ok is False and act:  # T-8442: only a measure past its bar names the command to look at
            row["action"] = act
        out.append(row)
    return out


def line(r):
    mark = {True: "✓", False: "✗", None: "·"}[r["ok"]]
    bar = f"bar {r['op']} {_num(r['bar'])}{(' ' + r['unit']) if r['unit'] else ''}"
    act = f" → {r['action']}" if r.get("action") else ""
    return f"{mark} {r['label']}: {r['detail']} ({bar}" + (")" if r["ok"] is not None else "; n/a)") + act


def fix_round(p, now=None):
    """T-5514: distinct tasks with an audit or pilot review this week, including open lanes. Count a task
    once per blocking lens even when the same finding is read again. This report never files drift tasks."""
    now = time.time() if now is None else now
    start, end = c.iso(now - 7 * 86400), c.iso(now)
    from sampo import lanepilot
    reviewed, asked, by_lens, by_class = set(), set(), {}, {}

    def remember(tid, label):
        if isinstance(label, str) and lanepilot._CLASS_NAME.fullmatch(label):
            by_class.setdefault(label, set()).add(tid)

    def top(groups):
        counts = [(key, len(tasks & reviewed)) for key, tasks in groups.items()]
        counts.sort(key=lambda row: (-row[1], row[0]))
        return {key: n for key, n in counts[:3] if n}

    kinds = ("audit", "pilot_review", "finding", "changes_asked", "pilot_fix", "pilot_changes")
    for e in c.ledger_events(p, kinds, since=start):
        tid, kind = e.get("task"), e.get("event")
        if not isinstance(tid, str) or not tid or not start <= c.utc_iso(str(e.get("ts"))) <= end:
            continue
        if kind in ("audit", "pilot_review"):
            reviewed.add(tid)
        elif kind == "finding":
            d = e.get("data")
            if not isinstance(d, dict) or d.get("verdict") not in ("confirmed", "reported"):
                continue
            sev = str(d.get("severity") or "").upper() or c.finding_severity(d.get("text"))
            if c.SEVERITY_ALIAS.get(sev, sev) not in c.BLOCKING_SEVERITIES:
                continue
            asked.add(tid)
            remember(tid, d.get("class"))
            lens = d.get("lens")
            by_lens.setdefault(lens if lens in c.AUDIT_LENSES else "other", set()).add(tid)
        elif kind in ("changes_asked", "pilot_changes", "pilot_fix"):
            asked.add(tid)
            d = e.get("data")
            if kind == "pilot_fix" and isinstance(d, dict) and isinstance(d.get("classes"), list):
                for label in d["classes"]:
                    remember(tid, label)
    count = len(reviewed & asked)
    return {"reviewed": len(reviewed), "asked": count,
            "pct": round(100 * count / len(reviewed), 1) if reviewed else None,
            "top_lenses": top(by_lens), "top_classes": top(by_class)}


def cmd_scorecard(args):
    from sampo import cli
    p = cli.resolve(args)
    rows = compute(p, fresh=True)
    failing = [r["name"] for r in rows if r["ok"] is False]
    head = (f"scorecard: {len(failing)} of {len(rows)} measures past their bar" if failing
            else "scorecard: every measure that can be read is within its bar")
    try:
        fixes = fix_round(p)
    except (OSError, ValueError):
        fixes = None
    note = "Review fix rounds unavailable."
    if fixes is not None:
        note = "No reviewed tasks in the past 7 days."
        if fixes["reviewed"]:
            note = f"{fixes['asked']} of {fixes['reviewed']} reviewed tasks needed changes in the past 7 days ({fixes['pct']}%)."
            for key, label in (("top_classes", "finding classes"), ("top_lenses", "lenses")):
                if fixes[key]:
                    note += f" Leading {label} include " + ", ".join(f"{k} ({v})" for k, v in fixes[key].items()) + "."
    cli.out(args, {"measures": rows, "failing": failing, "fix_round": fixes},
            "\n".join([head] + [line(r) for r in rows] + [note]))


# ---------------------------------------------------------------- the tick's drift pass

def _path(p):
    return os.path.join(p.dir, "scorecard.json")


def _load(p):
    try:
        with open(_path(p), encoding="utf-8") as f:
            st = json.load(f)
        if isinstance(st, dict) and isinstance(st.get("misses"), dict):
            return {"at": st.get("at") if isinstance(st.get("at"), (int, float)) else None,
                    "misses": {k: v for k, v in st["misses"].items() if isinstance(k, str) and isinstance(v, int)}}
    except (OSError, ValueError):
        pass
    return {"at": None, "misses": {}}


def _inside_gap(st, now):
    return st["at"] is not None and 0 <= now - st["at"] < GAP_S


def due(p, now=None):
    """Whether a tick at `now` counts: GAP_S since the last one counted (a clock that went back counts again)."""
    now = time.time() if now is None else now
    return not _inside_gap(_load(p), now)


def _text(r, n):
    bar = f"{r['op']} {_num(r['bar'])}{(' ' + r['unit']) if r['unit'] else ''}"
    val = f"{_num(r['value'])}{(' ' + r['unit']) if r['unit'] else ''}"
    return (f"Scorecard: {r['label']} is past its bar\n\n"
            f"{r['label']} reads {val} against its bar of {bar}, on {n} ticks in a row (research/direction.md section 8, "
            f"the direction's measures). {r.get('detail') or ''}\n\n"
            f"Find what holds it there and move it: "
            + (f"{r['action']}." if r.get("action") else "`sampo scorecard` prints every measure, its bar and its mark."))


def drift(p, rows, now=None):
    """One tick's rows into the counts: [(task id, measure)] for each task newly captured. A measure past its bar adds
    one to its count (ok False); within the bar, unread or absent clears it. At DRIFT_TICKS it is captured once, by title
    (eco.capture_once: nothing while an open task has it), and again only every REFILE_TICKS ticks after. A counted tick
    also logs one scorecard_tick ledger event (T-5322): each measure's value and the names past their bar, which
    `sampo measure scorecard-past-bar` reads."""
    from sampo import eco
    now = time.time() if now is None else now
    st = _load(p)
    if _inside_gap(st, now):
        return []
    try:
        c.log_event(p, "scorecard_tick", data={"at": now, "values": {r["name"]: r.get("value") for r in rows},
                                               "past": sorted(r["name"] for r in rows if r.get("ok") is False)})
    except OSError:
        pass  # a ledger that cannot be written never costs the count or the task
    by = {r["name"]: r for r in rows}
    misses, made = {}, []
    for name, r in by.items():
        if r.get("ok") is not False:
            continue
        n = misses[name] = st["misses"].get(name, 0) + 1
        if n < DRIFT_TICKS or (n - DRIFT_TICKS) % REFILE_TICKS:
            continue
        # A downstream repo can land its lanes and ship its commits. Changes to
        # Sampo's efficiency and coaching belong in Sampo. Keep measuring both.
        if name not in ("shipped", "lanes") and not c.sampo_shape_checkout(p.root):
            continue
        b, new = eco.capture_once(p, _text(r, n), "FIX", "self", trigger="scorecard")
        if new:
            made.append((b.id, name))
    try:
        c.write_atomic(_path(p), json.dumps({"at": now, "misses": misses}))
    except OSError:
        pass
    return made


def tick(p, now=None):
    """The hourly tick's pass: [] when this tick is inside the gap of the last one; else compute, then drift."""
    now = time.time() if now is None else now
    if not due(p, now):
        return []
    return drift(p, compute(p, now), now)
