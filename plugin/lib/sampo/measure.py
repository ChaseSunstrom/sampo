"""sampo measure (T-5005, a slice of T-4307): a named number read straight from the project's raw ledger events, held to a
bound. Each measure is a function (events, since) -> [seconds], one value per accepted lane in the window; the registry
MEASURES maps a name to it, so a new number is one function and one line there. The two here read the land_train and
ship_done events the land writes (train.py) and need no other slice:

  accept-to-live    a land_train's `at` minus the epoch each of its lanes was accepted: the merge's own record
  accept-to-pushed  the end of the first ship_done with exit 0 that started at or after the train's `at`, minus the accept
  pipeline-in-use   (T-5735) a pipeline lane's first-used time minus its filed time, from the pipeline_used events the
                    land and the verify pass write; `sampo status` shows its median and flags one above an hour

The verb prints the median (minutes), the count and a verdict; it exits 1 when the median misses --max or --min.

review-cost (T-5843) is the second kind, named in DAILY: its reader takes the review_cost events (one per `sampo audit run`,
T-5842) and returns per-UTC-day rows (lanes, lenses, tokens, dollars and the estimated saving against the five-lens
default), printed as rows with a total, exit 0, and no --max or --min (a bound on a sum is refused).

scorecard-past-bar (T-5322) is a count, not seconds: its reader takes the scorecard_tick events the hourly tick logs
(scorecard.drift, one per counted tick: each measure's value and the names past their bar) and returns, per tick, how
many measures were past their bar. The verb prints the median count (unit "measures past bar", not minutes); it exits 1
past --max or under --min, and also when no tick is in the window. summary(p, name) gives {name, value, unit, count,
note} for any name, in the name's unit (UNITS; minutes by default).

`cpu-per-lane` (T-5736) is its own report: core-minutes per merged lane per day, split by where the CPU went, read from the
run records, the ledger and the cost cache that already exist (nothing is sampled); see cpu_per_lane.

`process-times` (T-3471) is a table, not one median: per Sampo process the count, median, p90 and total seconds in the window,
slowest first, from the ledger events and hooks.log that already exist; a process with no timing event is listed as unmeasured,
naming what it lacks, and each row carries the brief for its one speed-up agent; see process_times."""
import calendar
import contextlib
import json
import math
import os
import re
import statistics
import time

from sampo import core as c
from sampo import cost, cpu, targets, train

TAIL = 50000  # ledger lines first read; the read grows (x4) until it passes the window's start or the file's start
MAXTAIL = 2000000  # the most lines a read will grow to; a window older than that is reported, not guessed
DAY = 86400.0


def _trains(evs, since):
    """[(at, [accept epochs])] for the land_train events at or after `since`, newest last as the ledger holds them."""
    got = []
    for e in evs:
        d = e.get("data") if isinstance(e, dict) and e.get("event") == "land_train" else None
        x = train.train_accepts(d)
        if x and x[0] >= since:
            got.append(x)
    return got


def accept_to_live(evs, since):
    return [max(0.0, at - a) for at, accepted in _trains(evs, since) for a in accepted]


def accept_to_pushed(evs, since):
    return train.pushed_seconds(evs, _trains(evs, since))


def _num(v):
    """A ledger field as a non-negative finite number; junk (text, a bool, a negative, NaN) is 0."""
    ok = isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0
    return v if ok else 0


def _lens_count(data):
    """How many lenses a review_cost run ran: len of its lens list (T-5842), or a bare count; None when the event has
    neither (written before it carried one), so the day says unknown rather than 0."""
    v = data.get("lenses")
    if isinstance(v, list):
        return len(v)
    return int(v) if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None


def review_cost(evs, since):
    """Per-UTC-day rows from the review_cost events at or after `since`, oldest day first: the lanes reviewed, runs, lenses
    run (None when any run that day lacks a count), tokens (input + output + cache read + cache creation), dollars, and the
    estimated saving against the five-lens default: the lenses not run (each run's shortfall under DEFAULT_LENSES) times
    the day's mean tokens (and dollars) per lens. A day with no lens run has no mean, and so no saving: None, not 0."""
    full = len(c.DEFAULT_LENSES)
    days = {}
    for e in evs:
        d = e.get("data") if isinstance(e, dict) and e.get("event") == "review_cost" else None
        at = _epoch(e.get("ts")) if isinstance(d, dict) else None
        if at is None or at < since:
            continue
        r = days.setdefault(time.strftime("%Y-%m-%d", time.gmtime(at)),
                            {"tasks": set(), "runs": 0, "lenses": 0, "unknown": False, "missed": 0, "tokens": 0, "usd": 0.0})
        n = _lens_count(d)
        r["runs"] += 1
        if e.get("task"):
            r["tasks"].add(e["task"])
        if n is None:
            r["unknown"] = True
        else:
            r["lenses"] += n
            r["missed"] += max(0, full - n)
        r["tokens"] += sum(_num(d.get(k)) for k in ("input", "output", "cache_read", "cache_creation"))
        r["usd"] += _num(d.get("usd"))
    rows = []
    for day in sorted(days):
        r = days[day]
        lenses = None if r["unknown"] else r["lenses"]
        priced = lenses is not None and lenses > 0
        rows.append({"day": day, "lanes": len(r["tasks"]), "tasks": sorted(r["tasks"]), "runs": r["runs"], "lenses": lenses,
                     "tokens": round(r["tokens"]),
                     "usd": round(r["usd"], 4),
                     "saving_tokens": round(r["missed"] * r["tokens"] / lenses) if priced else None,
                     "saving_usd": round(r["missed"] * r["usd"] / lenses, 4) if priced else None})
    return rows


DAILY = {"review-cost"}  # the measures that return per-day rows, not seconds per lane: no median, no bound
KINDS = {"review-cost": ["review_cost"], "scorecard-past-bar": ["scorecard_tick"]}  # the ledger kinds a measure reads; the default is the land's two and the pipeline's


def pipeline_in_use(evs, since):
    """T-5735: for each pipeline lane (one whose diff touches the lane pipeline's own modules) first used at or after
    `since`, its first-used time minus its filed time: how long a fix to the pipeline took to be the code running."""
    out = []
    for e in evs:
        d = e.get("data") if isinstance(e, dict) and e.get("event") == "pipeline_used" else None
        if not isinstance(d, dict):
            continue
        filed, used = train.finite_num(d.get("filed")), train.finite_num(d.get("used"))
        if filed is not None and used is not None and used >= since and used >= filed:
            out.append(used - filed)
    return out


def scorecard_past_bar(evs, since):
    """T-5322: one count per scorecard_tick event at or after `since` (one per counted tick, scorecard.drift): how many
    measures were past their bar at that tick. A tick with no `past` list or no `at` is left out, and so is a tick
    whose every value is unread (null): an outage reads as no reading, never as a count of zero."""
    out = []
    for e in evs:
        d = e.get("data") if isinstance(e, dict) and e.get("event") == "scorecard_tick" else None
        at = train.finite_num(d.get("at")) if isinstance(d, dict) else None
        if at is None or at < since or not isinstance(d.get("past"), list):
            continue
        vals = d.get("values")
        if isinstance(vals, dict) and vals and all(v is None for v in vals.values()):
            continue
        out.append(float(len(d["past"])))
    return out


MEASURES = {"accept-to-live": accept_to_live, "accept-to-pushed": accept_to_pushed, "review-cost": review_cost,
            "pipeline-in-use": pipeline_in_use, "scorecard-past-bar": scorecard_past_bar}
# T-5322: a name's unit and what its readers' numbers divide by. The others read seconds and print minutes.
UNITS = {"scorecard-past-bar": ("measures past bar", 1.0)}
COUNTED = {"scorecard-past-bar"}  # a count of ticks: no tick in the window is a miss, whatever bound was given

PIPE_OPEN = "pipeline-open.json"  # lanes merged and not yet used: {task: {"filed": epoch, "merged": epoch}}
IN_USE_BOUND_MIN = 60.0  # a pipeline fix should be the running code within this
PIPE_WINDOW_DAYS = 30


def _open_path(p):
    return os.path.join(p.dir, PIPE_OPEN)


def _open_read(path):
    try:
        with open(path) as f:
            got = json.load(f)
    except (OSError, ValueError):
        return {}
    return got if isinstance(got, dict) else {}


def _open_lock(p):
    """The lock over the open file's read-modify-write: its own folder, so it never waits on the state's other locks."""
    return c.lock(os.path.join(p.dir, "pipeline-open.lock"), timeout=5.0)


def note_pipeline_merged(p, b):
    """T-5735: a pipeline lane (brief `b`) just merged: its filed (brief created) and merged times stay open until the
    first process that starts on the merged code (note_pipeline_used) writes the one ledger row. Locked: two merges
    at once (two lands, a land and a hand merge) never drop each other's record. Never raises: a record that can't be
    written never stops a land."""
    try:
        ts = c.parse_ts(str(b.meta.get("created") or ""))
        if ts is None:
            return
        with _open_lock(p):
            got = _open_read(_open_path(p))
            got[b.id] = {"filed": ts.timestamp(), "merged": round(time.time(), 3)}
            c.write_atomic(_open_path(p), json.dumps(got))
    except Exception:  # noqa: BLE001
        pass


def note_pipeline_used(p):
    """T-5735: a process on the merged code starts (a land, the verify pass): every open pipeline lane is first-used now,
    one pipeline_used event each. The open file is read and removed under the lock, so of two processes starting
    together only one records, and nothing but the one file is ever on disk. Never raises."""
    try:
        path = _open_path(p)
        if not os.path.exists(path):
            return
        with _open_lock(p):
            got = _open_read(path)
            with contextlib.suppress(FileNotFoundError):
                os.unlink(path)
        used = round(time.time(), 3)
        for tid, r in sorted(got.items()):
            if isinstance(r, dict):
                c.log_event(p, "pipeline_used", task=tid, data={"filed": r.get("filed"), "merged": r.get("merged"),
                                                                "used": used})
    except Exception:  # noqa: BLE001
        pass


def pipeline_line(p, window_days=PIPE_WINDOW_DAYS, now=None):
    """T-5735: the line `sampo status` shows: the median filed-to-in-use time of the pipeline lanes first used in the
    window, flagged above an hour; '' when none was. One bounded ledger read."""
    since = (time.time() if now is None else now) - window_days * DAY
    secs = pipeline_in_use(c.ledger_tail(p, TAIL, ["pipeline_used"]), since)
    if not secs:
        return ""
    med = statistics.median(secs) / 60
    flag = (f" — ABOVE {IN_USE_BOUND_MIN:g} min: fixes to the pipeline wait too long to be in use"
            if med > IN_USE_BOUND_MIN else " (within the hour)")
    return (f"Pipeline fixes: median {med:.0f} min from filed to in use over {len(secs)} lane"
            f"{'s' if len(secs) != 1 else ''} in {window_days:g} days{flag}")


def _line_count(p):
    n = 0
    try:
        with open(os.path.join(p.dir, "ledger.jsonl"), "rb") as f:
            while chunk := f.read(1 << 20):
                n += chunk.count(b"\n")
    except OSError:
        pass
    return n


def _epoch(ts):
    try:
        return calendar.timegm(time.strptime(str(ts), "%Y-%m-%dT%H:%M:%SZ"))
    except ValueError:
        return None


def read(p, name, window_days, now=None):
    """(seconds, note): the measure over the last `window_days` days. The ledger is read from its end in growing windows of
    raw lines until the oldest event read is older than the window or the file is exhausted; note is '' or says how far
    back a read stopped at MAXTAIL reached (then the answer is not a verdict)."""
    since = (time.time() if now is None else now) - window_days * DAY
    total = _line_count(p)
    n, note = min(TAIL, MAXTAIL, total) or 1, ""
    while True:
        evs = c.ledger_tail(p, n, KINDS.get(name, ["land_train", "ship_done", "pipeline_used"]))
        if n >= total:
            break
        oldest = min((x for x in (_epoch(e.get("ts")) for e in evs) if x is not None), default=None)
        if oldest is not None and oldest < since:
            break
        if n >= MAXTAIL:
            note = f"ledger read covers only back to {evs[0].get('ts') if evs else 'the last ' + str(n) + ' lines'}"
            break
        n = min(total, MAXTAIL, n * 4)
    return MEASURES[name](evs, since), note


def values(p, name, window_days, now=None):
    """The measure's seconds over the last `window_days` days of the project's ledger."""
    return read(p, name, window_days, now)[0]


def _unit(name):
    """(label, divisor): what a name's readers' numbers are in, and the divisor that prints them. Minutes by default."""
    return UNITS.get(name, ("min", 60.0))


def _median_key(name):
    """The JSON key of the median: median_min for the minute measures (as before T-5322), median for the others."""
    return "median_min" if _unit(name)[0] == "min" else "median"


def summary(p, name, window_days=1.0, now=None):
    """T-5322: the measure's one number over the window as {name, value, unit, count, note}: the median in its own unit
    (minutes, or a count for scorecard-past-bar), None when nothing was read in the window. note says how far back the
    read reached when the ledger ran out first, else ''."""
    label, div = _unit(name)
    secs, note = read(p, name, window_days, now)
    value = round(statistics.median(secs) / div, 2) if secs else None
    return {"name": name, "value": value, "unit": label, "count": len(secs), "note": note}


def verdict(median_min, maximum, minimum):
    """'ok' or what the median missed; None bounds are not held."""
    if maximum is not None and median_min > maximum:
        return f"misses --max {maximum:g}"
    if minimum is not None and median_min < minimum:
        return f"misses --min {minimum:g}"
    return "ok"


def _saving(r):
    if r["saving_tokens"] is None:
        return "no saving (no lens ran to price one by)" if r["lenses"] == 0 else "no saving (lens count unknown)"
    return f"saving ~{r['saving_tokens']:,} tokens (${r['saving_usd']:.2f})"


def _cmd_daily(args, p):
    """The per-day measures' output: one row per UTC day that had a review in the window, and a total over them."""
    from sampo import cli
    rows, note = read(p, args.name, args.window)
    tasks = {t for r in rows for t in r["tasks"]}
    ok = [r for r in rows if r["saving_tokens"] is not None]
    total = {"days": len(rows), "lanes": len(tasks), "runs": sum(r["runs"] for r in rows),
             "tokens": sum(r["tokens"] for r in rows), "usd": round(sum(r["usd"] for r in rows), 4),
             "saving_tokens": sum(r["saving_tokens"] for r in ok) if ok else None,
             "saving_usd": round(sum(r["saving_usd"] for r in ok), 4) if ok else None}
    data = {"name": args.name, "window_days": args.window, "days": rows, "total": total, "note": note or None}
    if not rows:
        cli.out(args, data, note or "no reviews in window")
        return 0
    lines = [f"{args.name}: {len(rows)} day(s) with reviews in {args.window:g} day(s)"]
    for r in rows:
        n = "lenses unknown" if r["lenses"] is None else f"{r['lenses']} lens(es)"
        lines.append(f"{r['day']}  {r['lanes']} lane(s)  {n}  {r['tokens']:,} tokens  ${r['usd']:.2f}  {_saving(r)}")
    lines.append(f"total  {total['lanes']} lane(s)  {total['tokens']:,} tokens  ${total['usd']:.2f}"
                 + (f"  saving ~{total['saving_tokens']:,} tokens (${total['saving_usd']:.2f})" if ok else "  no saving"))
    if note:
        lines.append(note)
    cli.out(args, data, "\n".join(lines))
    return 0


# ----- cpu-per-lane (T-5736): core-minutes per merged lane for each UTC day, from records that already exist -----
#
# Nothing here samples: every number is read from a record another part of Sampo already keeps.
#   tests / closes / gates / behind   the run records the test runner writes (tests/run.py record_run, one JSON per run under
#                                     the run cache): held_s is the slot-seconds the run took, about core-seconds. The record's
#                                     kind says who held the slots: priority = a merge train's gate, low = the post-merge
#                                     (behind) suite, normal = a builder's or the main thread's run. A normal run that ended
#                                     inside a close (a close_steps event's [ts - s, ts]) is a close's rerun.
#   lanes                             lane_landed ledger events (the tasks each landed)
#   tokens per lane                   the cost cache's per-task input-equivalent tokens (cost.cache_as_is) over the landed tasks
#   turns per lane                    the main session's assistant messages that day in the transcripts (cost.scan), / lanes
#   unattributed                      the machine's CPU of the day minus the recorded part. The machine's CPU has no per-day
#                                     record: it is the /proc/stat busy clock over the boot's uptime, scaled to a day (an
#                                     average, flagged "uptime average"). Builds and hooks have no record: process accounting
#                                     (acct) is not kept on this machine and nothing reads it, so they show as n/a and sit
#                                     inside unattributed.
BUCKETS = ("tests", "closes", "gates", "behind", "builds", "hooks", "unattributed")
RECORDED = ("tests", "closes", "gates", "behind")
RUN_FILES = 400  # the most run records read (the runner keeps 200 plus one whole run per worktree)
RUNNER_KEEP = 200  # run.py KEEP_RUNS: the runner prunes past its newest 200, so a day older than those is partly gone
MAX_T = 253402300799.0  # 9999-12-31T23:59:59Z: time.gmtime cannot render a later t, so a record past it is junk (T-5736 review)
GAIN_DAYS = 7  # the days before a task was made that its "before" number averages
HELD_MAX_S = 16 * DAY  # ponytail: the machine's 16 cores for a day, the most one run can hold; a larger held_s is junk, not CPU
NAMES = sorted([*MEASURES, "cpu-per-lane", "process-times"])


def _isnum(v):
    """A finite number. A JSON integer too big for a float is not one (math.isfinite raises OverflowError on it)."""
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return False
    try:
        return math.isfinite(v)
    except OverflowError:
        return False


def _day(at):
    return time.strftime("%Y-%m-%d", time.gmtime(at))


def _common_dir(root):
    """The shared git dir of root's checkout, read from its .git files (a dir; or a file naming a worktree's git dir, whose
    commondir names the shared one). No process: refresh() spawns none. None outside git."""
    top = c.git_root(root)
    if not top:
        return None
    gd = os.path.join(top, ".git")
    try:
        if os.path.isfile(gd):
            with open(gd, encoding="utf-8") as f:
                gd = os.path.join(top, f.read().partition("gitdir:")[2].strip())
            if os.path.isfile(os.path.join(gd, "commondir")):
                with open(os.path.join(gd, "commondir"), encoding="utf-8") as f:
                    gd = os.path.normpath(os.path.join(gd, f.read().strip()))
    except OSError:
        return None
    return os.path.realpath(gd)


def runs_folder(root):
    """The test runner's run-record folder for root's repo (the same name tests/run.py::runs_dir makes), or None outside git."""
    import hashlib
    common = _common_dir(root)
    if not common:
        return None
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(base, "sampo", "run-cache", hashlib.sha1(os.fsencode(common)).hexdigest()[:16] + ".runs")


def rollup(folder):
    """T-7075: {UTC day start (epoch): {kind: held seconds}} from the rollup the test runner writes as it prunes its records
    (tests/run.py::_fold_rollup); {} when there is none, or it can't be read. A rollup's kind is run.py's: priority, low or
    normal; a normal run's close time is not in it, so its CPU is read as tests."""
    try:
        with open(os.path.join(folder, "rollup.json"), encoding="utf-8") as f:
            raw = json.load(f)
    except (TypeError, OSError, ValueError, RecursionError):
        return {}
    out = {}
    for k, kinds in (raw.items() if isinstance(raw, dict) else ()):
        try:
            day = int(k)
        except (TypeError, ValueError):
            continue
        if isinstance(kinds, dict):
            out[day] = {kk: float(v) for kk, v in kinds.items() if isinstance(kk, str) and _isnum(v) and v >= 0}
    return out


def _runs(root, since):
    """([(t, held_s, kind)], cover) from the newest RUN_FILES run records written at or after `since` (epoch). A record that is
    not a JSON object, or has no finite t and held_s, is skipped. cover is the time of the runner's newest RUNNER_KEEP-th record
    once the folder holds that many (the runner prunes past them): a day that starts before it is partly gone, not zero. Under
    that many, cover is the start of the oldest record's day: a day before it has no records, so its CPU is unknown, not zero.
    inf when the folder can't be read or holds no record (no root, missing, unreadable, fresh or wiped): no day's CPU is known."""
    folder = runs_folder(root)
    if not folder:
        return [], math.inf
    try:
        every = sorted((n for n in os.listdir(folder) if re.fullmatch(r"\d{20}-\d+(?:-w[0-9a-f]{8})?\.json", n)),
                       reverse=True)
    except OSError:
        return [], math.inf
    folded = rollup(folder)
    if folded:  # T-7075: the runner folds what it prunes into a rollup: every day after its first is whole
        cover = min(folded) + DAY
    elif len(every) >= RUNNER_KEEP:
        cover = int(every[RUNNER_KEEP - 1][:20]) / 1e9
    elif every:  # T-5736 review: fewer kept than the runner keeps: a day before the oldest record is unknown, not zero
        oldest = int(every[-1][:20]) / 1e9
        cover = oldest - oldest % DAY
    else:  # nothing kept (a fresh or wiped cache): no day's CPU is known
        cover = math.inf
    out = []
    for n in every[:RUN_FILES]:
        if int(n[:20]) / 1e9 < since:  # written before the window: its run ended before it too
            break
        try:
            with open(os.path.join(folder, n), encoding="utf-8") as f:
                r = json.load(f)
        except (OSError, ValueError, RecursionError):
            continue
        if isinstance(r, dict) and _isnum(r.get("t")) and 0 <= r["t"] <= MAX_T and _isnum(r.get("held_s")) \
                and 0 <= r["held_s"] <= HELD_MAX_S:
            out.append((float(r["t"]), float(r["held_s"]), r.get("kind") if isinstance(r.get("kind"), str) else "normal"))
    return out, cover


def machine_core_s_per_day(proc="/proc"):
    """The machine's busy core-seconds in a day, as the boot's average (the /proc/stat busy clock over /proc/uptime), or None
    when either is unreadable. There is no per-day record of the machine's CPU: this is an estimate, and the report says so."""
    from sampo import board
    busy = board._busy(proc)
    try:
        up = float((cpu._read(os.path.join(proc, "uptime")) or "").split()[0])
    except (IndexError, ValueError):
        return None
    return busy / cpu.TICK / up * DAY if busy is not None and up > 0 else None


def turns_by_day(p, days, now=None):
    """{UTC day: the main session's assistant messages} from the project's transcripts over `days` days (a subagent's replies
    are left out), or {} when they can't be read. A scan of the transcripts: the verb runs it, the status line never."""
    try:
        msgs = cost.scan(cost.transcripts_dir(p.root), cost._since(days), sidechains=False)[0]
    except (OSError, ValueError, AttributeError, TypeError):
        return {}
    out = {}
    for m in msgs:
        d = str(m[0])[:10]
        out[d] = out.get(d, 0) + 1
    return out


def _report(p, first, last, now, turns):
    """The per-day rows for the UTC days whose starts are first, first + DAY, ... last (epochs)."""
    evs =c.ledger_events(p, ["lane_landed", "close_steps"], since=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(first)))
    landed, closes = {}, []
    for e in evs:
        t = _epoch(e.get("ts"))
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if t is None:
            continue
        if e.get("event") == "lane_landed":
            tasks = d.get("tasks") if isinstance(d.get("tasks"), list) else [e.get("task")]
            landed.setdefault(_day(t), set()).update(x for x in tasks if isinstance(x, str) and x)
        elif _isnum(d.get("s")) and 0 < d["s"] <= DAY:
            closes.append((t - d["s"], t))
    spent = {}  # day -> bucket -> core-seconds
    runs, cover = _runs(p.root, first - DAY)
    for t, held, kind in runs:
        b = "gates" if kind == "priority" else "behind" if kind == "low" else \
            "closes" if any(a <= t <= z for a, z in closes) else "tests"
        row = spent.setdefault(_day(t), dict.fromkeys(RECORDED, 0.0))
        row[b] += held
    for day, kinds in rollup(runs_folder(p.root)).items():  # T-7075: the pruned records' CPU, per day, not n/a
        row = spent.setdefault(_day(day), dict.fromkeys(RECORDED, 0.0))
        row["gates"] += kinds.get("priority", 0.0)
        row["behind"] += kinds.get("low", 0.0)
        row["tests"] += kinds.get("normal", 0.0)
    costs, made = cost.cache_as_is(p)
    total = machine_core_s_per_day()
    tmap = turns_by_day(p, max(1, int((now - first) // DAY) + 2), now) if turns else {}
    days, at = [], first
    while at <= last:
        d = _day(at)
        tasks, row = sorted(landed.get(d, ())), spent.get(d, dict.fromkeys(RECORDED, 0.0))
        lanes, attributed = len(tasks), sum(row.values())
        if cover is not None and at < cover:  # the runner pruned this day's records: its CPU is unknown, not zero
            days.append({"day": d, "covered": False, "lanes": lanes, "core_min_per_lane": None,
                         "core_min": dict.fromkeys(BUCKETS), "seconds": dict.fromkeys(BUCKETS),
                         "share_pct": dict.fromkeys(BUCKETS), "turns_per_lane": None, "tokens_per_lane": None})
            at += DAY
            continue
        cm = {k: round(v / 60, 1) for k, v in row.items()}
        # a day still running has had only its hours so far: the machine's day is scaled to those (else today is inflated)
        tot = None if total is None else total * min(1.0, max(0.0, (now - at) / DAY))
        un = max(0.0, tot - attributed) if tot is not None and (attributed > 0 or lanes) else None
        cm.update({"builds": None, "hooks": None, "unattributed": None if un is None else round(un / 60, 1)})
        secs = {**row, "unattributed": un}
        whole = attributed + (un or 0.0)
        share = {k: round(100 * v / whole, 1) if v is not None and whole > 0 else None
                 for k, v in ((k, secs.get(k)) for k in BUCKETS)}  # builds and hooks: no record, so no share
        priced = [costs[t] for t in tasks if made is not None and costs.get(t, 0) > 0]
        per = round(attributed / 60 / lanes, 1) if lanes else None
        days.append({"day": d, "covered": True, "lanes": lanes, "core_min_per_lane": per,
                     "core_min": cm, "seconds": secs, "share_pct": share,
                     "turns_per_lane": round(tmap[d] / lanes, 1) if lanes and d in tmap else None,
                     "tokens_per_lane": round(sum(priced) / len(priced)) if priced else None})
        at += DAY
    return {"days": days, "total_source": "uptime average" if total is not None else None}


def _sum(days):
    """(lanes, recorded core-min per lane or None, {bucket: core-seconds}) over the day rows."""
    days = [d for d in days if d["covered"]]  # a day whose records were pruned has lanes but no CPU to divide: left out
    lanes = sum(d["lanes"] for d in days)
    sec = {k: sum((d["seconds"].get(k) or 0.0) for d in days) for k in RECORDED + ("unattributed",)}
    return lanes, (round(sum(sec[k] for k in RECORDED) / 60 / lanes, 1) if lanes else None), sec


def _trend(days):
    """{"direction": up|down|flat, "pct"} from the older half of the days that landed a lane against the newer half (each
    half lane-weighted), or None with fewer than two such days."""
    live = [d for d in days if d["lanes"] and d["core_min_per_lane"] is not None]
    if len(live) < 2:
        return None
    half = len(live) // 2
    old, new = _sum(live[:half])[1], _sum(live[half:])[1]
    if not old:
        return None
    pct = round(100 * (new - old) / old)
    return {"direction": "flat" if abs(pct) < 5 else "up" if pct > 0 else "down", "pct": abs(pct)}


def cpu_per_lane(p, days=7, now=None, turns=True):
    """The report: {"days": [{day, lanes, core_min_per_lane, core_min {bucket}, share_pct {bucket}, turns_per_lane,
    tokens_per_lane}], "lanes", "core_min_per_lane", "largest": {name, share_pct}, "trend", "total_source", "window_days"}.
    The last `days` UTC days up to `now`, oldest first; core_min_per_lane is the recorded CPU (tests, closes, gates, behind)
    over the lanes that landed on days whose records are all kept, and the shares are of the recorded plus unattributed.
    largest is the biggest recorded part (never unattributed: that is what the recorded parts do not say)."""
    now = time.time() if now is None else now
    today = now - now % DAY
    n = max(1, int(math.ceil(days)))
    rep = _report(p, today - (n - 1) * DAY, today, now, turns)
    lanes, per, sec = _sum(rep["days"])
    whole = sum(sec.values())
    top = max(RECORDED, key=sec.get) if sum(sec[k] for k in RECORDED) > 0 else None
    return {**rep, "window_days": days, "lanes": lanes, "core_min_per_lane": per, "trend": _trend(rep["days"]),
            "unrecorded": ["builds", "hooks"],  # no record of their CPU: they sit inside unattributed, and the JSON says so
            "largest": {"name": top, "share_pct": round(100 * sec[top] / whole, 1)} if top else None}


def status_text(rep):
    """The one line `sampo status` shows: the trend and the largest share; None when no lane landed in the window."""
    if not rep or not rep.get("lanes"):
        return None
    t, big = rep.get("trend"), rep.get("largest")
    trend = "trend n/a" if not t else f"{t['direction']} {t['pct']}%" if t["direction"] != "flat" else "flat"
    n = int(math.ceil(rep.get("window_days") or 0))
    per = rep.get("core_min_per_lane")  # None when every landed day's records were pruned
    return (f"cpu per lane: {'n/a' if per is None else f'{per:g}'} core-min/lane over {n}d ({trend})"
            + (f"; largest {big['name']} {big['share_pct']:g}%" if big else ""))


def status_line(p):
    """The line from the cached targets values, or None: a read of one small file, no scan (the self-check refreshes it)."""
    v = targets._values(p).get("cpu_line")
    return v if isinstance(v, str) and v else None


def _landed_day(p, tid, made):
    """The UTC day (epoch) of the lane_landed row that names task tid at or after `made`, or None when it has not landed."""
    for e in c.ledger_events(p, ["lane_landed"], since=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(made))):
        t = _epoch(e.get("ts"))
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        tasks = d.get("tasks") if isinstance(d.get("tasks"), list) else [e.get("task")]
        if t is not None and tid in tasks:
            return t - t % DAY
    return None


def gain(p, b, now=None):
    """The before/after of a pipeline task: {"before", "after", "files"} or None when the task touches no PIPELINE file. before
    is the GAIN_DAYS UTC days ahead of the day the task was made; after is that day to today. Each is {lanes, core_min_per_lane,
    first, last}: the recorded core-minutes per landed lane."""
    from sampo import infra, train  # train.PIPELINE_PATHS: the one list of pipeline paths (T-5735), not a copy here
    files = [f for f in infra.touched(p, b) if train.touches_pipeline([f])]
    made = _epoch(b.meta.get("created"))
    if not files or made is None:
        return None
    now = time.time() if now is None else now
    start = made - made % DAY
    # the landing day (its lane_landed row) is mixed: its hours before the landing are pre-fix, after it post-fix, so it is in
    # neither side; before ends the day before it, after starts the day after it (a same-day after would count pre-fix hours).
    # A task not landed yet has no after side: at close it is pre-fix
    landed = _landed_day(p, b.id, made)
    split = start if landed is None else max(start, landed)
    out = {"files": files}
    for name, (a, z) in (("before", (start - GAIN_DAYS * DAY, split - DAY)), ("after", (split + DAY, now - now % DAY))):
        if name == "after" and landed is None:
            out[name] = {"lanes": 0, "core_min_per_lane": None, "first": None, "last": None}
            continue
        days = _report(p, a, z, now, False)["days"] if z >= a else []
        lanes, per, _ = _sum(days)
        out[name] = {"lanes": lanes, "core_min_per_lane": per, "first": _day(a), "last": _day(z)}
    return out


REGAIN_LOCK_S = 2.0  # the project lock's wait per try when the landing re-measures a gain
REGAIN_TRIES = 3  # T-5736 review: a busy lock is tried again; past these (about 6 s) the caller records gain_failed


def regain(p, tid, now=None):
    """T-5736: a pipeline task whose close wrote a Measured gain is measured again when its fix lands (lanes.log_landed):
    its after side starts on the landing day, which the close could not know. A task with no such section, or no gain,
    is left alone. Its brief is rewritten under the project lock: each try waits REGAIN_LOCK_S for it, REGAIN_TRIES tries.
    A lock still busy after those raises there, the caller (lanes.log_landed) records a gain_failed event and the landing
    goes on, and the close's "not measurable yet" line stays until a later re-measure."""
    from sampo import core
    b = core.find_brief(p, tid)
    if b is None or not b.section("Measured gain"):
        return False
    g = gain(p, b, now)
    if not g:
        return False
    line = gain_line(g)
    for n in range(REGAIN_TRIES):
        try:
            with core.lock(p.dir, timeout=REGAIN_LOCK_S):
                b = core.find_brief(p, tid)
                b.set_section("Measured gain", line)
                core.save_brief(p, b)
            return True
        except core.LockTimeout:
            if n == REGAIN_TRIES - 1:
                raise
    return False


def gain_line(g):
    """The "Measured gain" text for a task's file: the core-min per lane before and after with the lane counts, or that it
    can't be measured yet (a side with no landed lane)."""
    b, a = g.get("before") or {}, g.get("after") or {}
    sides = f"before {b.get('lanes', 0)} lane(s), after {a.get('lanes', 0)} lane(s)"
    if not b.get("core_min_per_lane") or a.get("core_min_per_lane") is None:
        return f"Measured gain: not measurable yet ({sides}); `sampo measure cpu-per-lane` reads it once lanes land after this one."
    old, new = b["core_min_per_lane"], a["core_min_per_lane"]
    pct = round(100 * (new - old) / old)
    return (f"Measured gain: core-min per lane {old:.1f} -> {new:.1f} ({pct:+d}%); {sides}; recorded CPU only "
            f"(run records), days {b.get('first', '?')}..{b.get('last', '?')} against {a.get('first', '?')}..{a.get('last', '?')}.")


def _cells(d):
    f = lambda v, u="": "n/a" if v is None else f"{v:g}{u}"  # noqa: E731
    return [d["day"], str(d["lanes"]), f(d["core_min_per_lane"])] + [f(d["share_pct"].get(k), "%") for k in BUCKETS] + \
        [f(d["turns_per_lane"]), f(d["tokens_per_lane"])]


def _cpu_text(rep):
    head = ["day (UTC)", "lanes", "core-min/lane"] + [f"{k} %" for k in BUCKETS] + ["turns/lane", "tokens/lane"]
    rows = [head] + [_cells(d) for d in rep["days"]]
    w = [max(len(r[i]) for r in rows) for i in range(len(head))]
    lines = [f"core-min per lane, last {rep['window_days']:g} day(s) (UTC); machine total: "
             f"{rep['total_source'] or 'unknown, so unattributed is n/a'}; builds and hooks are not recorded (inside unattributed)"]
    if any(not d["covered"] for d in rep["days"]):
        lines.append("run records are gone, unreadable, or older than the runner's newest kept ones: their days are n/a, not zero")
    lines += ["  ".join(x.rjust(w[i]) if i else x.ljust(w[i]) for i, x in enumerate(r)) for r in rows]
    line = status_text(rep)
    return "\n".join(lines + ([line] if line else ["no lane landed in the window"]))


def cmd_cpu_per_lane(args, p, window):
    from sampo import cli
    rep = cpu_per_lane(p, window)
    cli.out(args, {"name": "cpu-per-lane", **rep}, _cpu_text(rep))
    return 0


# ----- process-times (T-3471): the per-process timing baseline, from events and logs Sampo already writes -----
#
# One row per Sampo process the speed-up request names: count, median, p90 and total seconds in the window, slowest median
# first. A process with no timing event (or none in the window) is listed as unmeasured and names what is missing, so a gap is
# a visible follow-up, never a dropped row. Each row's `pass` brief starts that process's one agent from its measured median
# ("measure before proposing") and ends with SKEPTIC. Nothing is sampled and nothing new is written to a hot path.
SKEPTIC = ("Then run the skeptic pass: try to refute each finding (a measurement that does not hold, a gain that is not "
           "there, a cost that only moves elsewhere); keep only the survivors as ranked tasks with their measured gain.")
LIFECYCLE_BACK = 30 * DAY  # a task's lane_new is read this far before the window: a lane older than that is not counted
HOOKS_READ = 4_000_000  # the most bytes read from the end of each hooks.log half (the log rotates at 1 MB, so this is all of it)
MAX_WINDOW_DAYS = 365  # time.gmtime cannot render a since far enough back, and no window needs more than a year
_SLOW_HOOK = re.compile(r"^(\S+) \S+ slow hook \(ms\): (.*)$")
_TOTAL_MS = re.compile(r"(?:^| )total (\d+(?:\.\d+)?)(?: |$)")


def _secs(v):
    """A ledger field as a non-negative finite number of seconds, else None (junk is skipped, never counted as 0)."""
    return float(v) if _isnum(v) and v >= 0 else None


def _in_window(e, since):
    at = _epoch(e.get("ts"))
    return at is not None and at >= since


def _data(e):
    d = e.get("data")
    return d if isinstance(d, dict) else {}


def _landing_s(p, evs, since):
    return [s for e in evs if e.get("event") == "land_train" and _in_window(e, since)
            if (s := _secs(_data(e).get("seconds"))) is not None]


def _ship_s(p, evs, since):
    out = []
    for e in evs:
        if e.get("event") != "ship_done" or not _in_window(e, since):
            continue
        d = _data(e)
        a, b = _secs(d.get("start")), _secs(d.get("end"))
        s = b - a if a is not None and b is not None and b >= a else _secs(d.get("seconds"))
        if s is not None:
            out.append(s)
    return out


def _pilot_s(p, evs, since):
    return [s for e in evs if e.get("event") == "pilot_done" and _in_window(e, since)
            if (s := _secs(_data(e).get("seconds"))) is not None]


def _lifecycle_s(p, evs, since):
    """Per task closed in the window: its task_done minus its newest lane_new at or before that close (a lane remade after a
    drop counts from the remake); a task closed with no lane in the lookback is left out."""
    born = {}
    for e in evs:
        at = _epoch(e.get("ts"))
        if e.get("event") == "lane_new" and e.get("task") and at is not None:
            born.setdefault(e["task"], []).append(at)
    out, seen = [], set()
    for e in evs:
        at, tid = _epoch(e.get("ts")), e.get("task")
        if e.get("event") != "task_done" or at is None or at < since or not tid or tid in seen:
            continue
        starts = [b for b in born.get(tid, ()) if b <= at]
        if starts:
            seen.add(tid)
            out.append(at - max(starts))
    return out


def _tail_text(path, cap=HOOKS_READ):
    """The last `cap` bytes of a file as text, from a whole line; '' when it can't be read."""
    try:
        with open(path, "rb") as f:
            size = os.fstat(f.fileno()).st_size
            f.seek(max(0, size - cap))
            raw = f.read(cap)
    except OSError:
        return ""
    if size > cap:
        raw = raw.partition(b"\n")[2]
    return raw.decode("utf-8", "replace")


def _hooks_s(p, evs, since):
    """Seconds of each hook call that took SLOW_HOOK_MS or more: hooks.log (and its rotated half) keeps one stage-clock line
    per such call and none for a fast one, so this is the slow tail of the per-tool-call hooks, not every call."""
    base = os.path.join(c.state_dir(), "logs", "hooks.log")
    out = []
    for text in (_tail_text(base + ".1"), _tail_text(base)):
        for ln in text.splitlines():
            m = _SLOW_HOOK.match(ln)
            at = _epoch(m.group(1)) if m else None
            t = _TOTAL_MS.search(m.group(2).split(";")[0]) if at is not None and at >= since else None
            if t:
                out.append(float(t.group(1)) / 1000)
    return out


# (name, ledger kinds it reads, reader(p, events, since), what it reads, or the timing event it lacks). A reader of None is a
# process with no timing record yet: its row says what to add. The first five are measured today; the rest are the request's
# other processes, listed so the gap shows (each becomes its own follow-up task once the table shows which are slow).
PROCESSES = [
    ("landing", ["land_train"], _landing_s, "land_train seconds", "land_train"),
    ("ship", ["ship_done"], _ship_s, "ship_done end minus start", "ship_done"),
    ("pilot review", ["pilot_done"], _pilot_s, "pilot_done seconds", "pilot_done"),
    ("builder lifecycle", ["lane_new", "task_done"], _lifecycle_s, "lane_new to task_done per task", "lane_new and task_done"),
    ("per-tool-call hooks", [], _hooks_s, "hooks.log slow-hook lines (calls over 1000 ms only)", "hooks.log slow-hook lines"),
    ("test suite", [], None, "", "a test_run event with seconds (the runner keeps run records, no ledger event)"),
    ("drive and Stop hook", [], None, "", "a drive_tick event with seconds (a slow Stop call shows only in the hooks row)"),
    ("criteria and precheck", [], None, "", "a precheck_done event with seconds per lane (land_train.stages holds it per train)"),
    ("post-merge verify", [], None, "", "seconds on pm_done (it records the outcome only)"),
    ("Kalevala and tower rounds", [], None, "", "a round_done event with seconds"),
    ("moons and cards", [], None, "", "a moon_done event with seconds and the GPU use of a local-model call"),
    ("Ward", [], None, "", "a ward_check event with seconds"),
    ("state I/O", [], None, "", "a state_io event with the seconds spent reading and writing the state folder"),
    ("session-start context", [], None, "", "a session_start event with seconds and context tokens"),
    ("reviews and audits", [], None, "", "seconds on review_cost (it records tokens and dollars only)"),
    ("model routing", [], None, "", "a route_done event with seconds"),
]
HOOKS_NOTE = ("counts only calls over 1000 ms (hooks.log keeps no line for a fast call, and one identical line within a minute "
              "is kept once), so it is the slow tail, not every call")


def _p90(xs):
    xs = sorted(xs)
    return xs[max(0, math.ceil(0.9 * len(xs)) - 1)]


def _s(v):
    """Seconds to one decimal at most, never in exponent form (a month of builder time is tens of millions)."""
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _pass_brief(name, row, days):
    """The one agent's brief for a process: its baseline (or that it has none), 'measure before proposing', then SKEPTIC."""
    if row["measured"]:
        base = (f"Baseline: median {_s(row['median_s'])} s, p90 {_s(row['p90_s'])} s over {row['count']} run(s), "
                f"{_s(row['total_s'])} s in total in the last {days:g} day(s) ({row['source']}).")
    else:
        base = f"Baseline: none, no baseline yet ({row['missing']})."
    return (f"Process: {name}. {base} Measure before proposing: time the process on this machine first, name where its "
            f"seconds go, and propose only what that measurement shows, each with the gain you expect against the baseline. "
            f"{SKEPTIC}")


def process_times(p, days=7.0, now=None):
    """{window_days, processes: [row]}: a row per PROCESSES entry (name, measured, count, median_s, p90_s, total_s, source,
    missing, note, pass), the measured ones slowest median first, then the unmeasured in the request's order. One indexed
    ledger read for every kind the readers need."""
    now = time.time() if now is None else now
    since = now - days * DAY
    kinds = sorted({k for _, ks, *_ in PROCESSES for k in ks})
    evs = c.ledger_events(p, kinds, since=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(max(0.0, since - LIFECYCLE_BACK))))
    rows = []
    for name, ks, reader, source, missing in PROCESSES:
        secs = reader(p, evs, since) if reader else []
        row = {"name": name, "measured": bool(secs), "count": len(secs), "median_s": None, "p90_s": None, "total_s": None,
               "source": source or None, "missing": None, "note": HOOKS_NOTE if reader is _hooks_s else ""}
        if secs:
            row.update(median_s=round(statistics.median(secs), 2), p90_s=round(_p90(secs), 2), total_s=round(sum(secs), 2))
        else:
            row["missing"] = (f"no {missing} event in the last {days:g} day(s)" if reader else f"no timing event: {missing}")
        row["pass"] = _pass_brief(name, row, days)
        rows.append(row)
    measured = sorted((r for r in rows if r["measured"]), key=lambda r: (-r["median_s"], r["name"]))
    return {"window_days": days, "processes": measured + [r for r in rows if not r["measured"]]}


def _process_text(rep):
    rows = rep["processes"]
    done = [r for r in rows if r["measured"]]
    head = ["process", "count", "median s", "p90 s", "total s"]
    cells = [head] + [[r["name"], str(r["count"]), _s(r["median_s"]), _s(r["p90_s"]), _s(r["total_s"])] for r in done]
    w = [max(len(x[i]) for x in cells) for i in range(len(head))]
    lines = [f"process times, last {rep['window_days']:g} day(s), slowest median first (seconds)"]
    lines += ["  ".join(x.ljust(w[i]) if not i else x.rjust(w[i]) for i, x in enumerate(r)) for r in cells]
    lines += [f"{r['name']}: unmeasured: {r['missing']}" for r in rows if not r["measured"]]
    lines += [f"{r['name']}: {r['note']}" for r in done if r["note"]]
    return "\n".join(lines)


def cmd_process_times(args, p, window):
    from sampo import cli
    rep = process_times(p, window)
    cli.out(args, {"name": "process-times", **rep}, _process_text(rep))
    return 0


def cmd_measure(args):
    from sampo import cli
    if args.name not in NAMES:
        raise cli.UsageError(f"measure: {'unknown name ' + repr(args.name) if args.name else 'name one'}; "
                             f"registered: {', '.join(NAMES)}")
    label, div = _unit(args.name)
    noun = "minutes" if label == "min" else label
    for flag, v in (("--max", args.max), ("--min", args.min)):
        if v is not None and (not math.isfinite(v) or v < 0):
            raise cli.UsageError(f"measure: {flag} is a number of {noun}, 0 or more")
    window = args.window if args.window is not None else (7.0 if args.name in ("cpu-per-lane", "process-times") else 1.0)
    top = {"cpu-per-lane": 90, "process-times": MAX_WINDOW_DAYS}.get(args.name)  # days: a report reads its window whole
    if not math.isfinite(window) or window <= 0 or (top and window > top):
        raise cli.UsageError("measure: --window is a number of days above 0" + (f" ({top} at most)" if top and window > top else ""))
    args.window = window
    if args.name in DAILY or args.name in ("cpu-per-lane", "process-times"):  # reports of rows: no bound to read
        if args.max is not None or args.min is not None:
            what = "a table of processes, not one median" if args.name == "process-times" else "a per-day sum, not a median"
            raise cli.UsageError(f"measure: {args.name} is {what}: it takes no --max or --min")
        if args.name == "cpu-per-lane":
            return cmd_cpu_per_lane(args, cli.resolve(args), window)
        if args.name == "process-times":
            return cmd_process_times(args, cli.resolve(args), window)
        return _cmd_daily(args, cli.resolve(args))
    p = cli.resolve(args)
    secs, note = read(p, args.name, args.window)
    bound = args.max is not None or args.min is not None
    key = _median_key(args.name)
    base = {"name": args.name, "window_days": args.window, "max": args.max, "min": args.min, "count": len(secs),
            "unit": label}
    # a count of ticks with none in the window is a miss, bound or not (T-5322): the scorecard's tick did not run
    missing = "no tick in window" if args.name in COUNTED else "no landings in window"
    if note:  # the read stopped short of the window: whatever it found is not a verdict
        med = statistics.median(secs) / div if secs else None
        cli.out(args, {**base, key: None if med is None else round(med, 2), "verdict": note, "note": note}, note)
        return 1 if bound or (args.name in COUNTED and not secs) else 0
    if not secs:
        cli.out(args, {**base, key: None, "verdict": missing}, missing)
        return 1 if bound or args.name in COUNTED else 0
    med = statistics.median(secs) / div
    ver = verdict(med, args.max, args.min)
    shown = f"{med:.1f}" if label == "min" else f"{med:g}"
    cli.out(args, {**base, key: round(med, 2), "verdict": ver},
            f"{args.name}: median {shown} {label} over {len(secs)} "
            f"{'lane(s)' if label == 'min' else 'tick(s)'} in {args.window:g} day(s): {ver}")
    return 0 if ver == "ok" else 1
