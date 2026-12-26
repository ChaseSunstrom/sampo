"""T-5709: outcome targets. plugin/data/targets.json is the table (a number is a data edit); each row names a reader.

A reader makes ONE bounded read of ONE file and returns the actual (or None: unmeasured, never ok):
  usage_run_out   state/burn.json           the burn forecast's hours before the reset (cost.burn_findings)
  cpu             state/cpu.json            the samples of the last WINDOW_S, as % of the machine's cores
  the rest        <project>/targets.json    the values refresh() derived from the ledger, the cost cache and the bench
                                            results (and the notes on them)
  HEAVY (T-5973)  <project>/targets-heavy.json  push_lag, lead_context, compactions, disk_growth, steers and
                                            tokens_per_change (from cost.per_lane): what refresh_heavy() read
refresh() does the scans. It runs from the self-check (at most once per CACHE_S, never inside a reader), so the Stop
hook's readers stay small whatever the ledger holds. One scan per project at a time. A target that fails its reading is
"unmeasured", never ok. state/burn.json and state/cpu.json are the machine's; the rest are the project's.
Every derived value is read with the time it was derived: older than LIGHT_STALE_S it is "unmeasured" and the row's
note names the source that went stale (SOURCES), never a stale ok.
The HEAVY readers walk transcripts, git and the disk: far past the Stop hook's 5 s. refresh() and a hand-run `sampo targets`
start `sampo targets --refresh-heavy` detached (under nice, its exit line in state/logs/targets-heavy-<project>.log; skipped
under FOREMAN_NO_BACKGROUND, where `sampo targets` runs the due ones itself, as `--refresh-heavy` always does), each at its
own pace (its period), one run at a time per project, each reader under its own READER_BUDGET_S deadline. The three that read
transcripts (lead_context, compactions, tokens_per_change) share ONE walk of them (_pass). A value nobody refreshed for
STALE_X periods is "unmeasured" again.
"""
import calendar
import contextlib
import fcntl
import glob
import json
import math
import os
import re
import shutil
import signal
import sys
import threading
import time

from sampo import core as c
from sampo import cost, cpu, setup

CACHE_S = 300  # refresh() redoes the derived values at most this often
WINDOW_S = 14 * 86400  # the derived values look back this far
DAY_S = 86400
BURN_FRESH_S = DAY_S  # one freshness rule for the run-out forecast: the target reads it and the capture files on it
PREFIX = "Outcome target regressed: "
BENCH_FILES = 40  # the newest bench results the ratio reads (a refresh every CACHE_S must stay small)
SCAN_LOCK = "targets.lock"  # the project's: one derive at a time; a refresh that finds it held returns the file as it is
FILED_FILE = "targets-filed.json"  # the project's: when each target last filed a capture (a record, not a brief's title)
FILED_LOCK = "targets-filed.lock"
FILE_GAP_S = DAY_S  # a target files at most once in this long, whatever became of its capture (folded, held, refused)
CPU_PERIOD_S = 3600  # T-5736 review: the CPU reading walks up to 400 run records and 7 days of the ledger: redone this often, reused before
HEAVY_FILE = "targets-heavy.json"  # the project's: what refresh_heavy() read, each value with the time it was read
HEAVY_LOCK = "targets-heavy.lock"  # one heavy run at a time per project; a run that finds it held does nothing
HEAVY_SPAWN = "targets-heavy.spawned"  # when refresh() last started the detached run (a number, the clock it was given)
HEAVY_SPAWN_S = 600  # refresh() starts the detached run at most this often, whether or not it did its work
HEAVY_BUDGET_S = 180  # one run starts no new reader after this long
READER_BUDGET_S = 90  # one heavy reader's own deadline: a reader still going then is cut and its key is unmeasured
STALE_X = 4  # a heavy value older than this many of its periods is "unmeasured", not a stale ok
LIGHT_STALE_S = 6 * 3600  # a derived value (targets.json) older than this is "unmeasured": refresh() redoes them every CACHE_S
SOURCES = {"accept_to_merge": "the ledger scan", "rework_rounds": "the ledger scan", "rework_per_lane": "the ledger scan", "landing_throughput": "the land_train events",
           "tokens_per_change": "the cost cache", "sampo_vs_bare": "the bench results",
           "cpu_per_lane": "the run records and the ledger"}  # what each derived value is read from
PUSH_MAX = 5000  # git commits push_lag reads (the newest of the trunk's, the oldest of cherry's); more is "at least"
STEER_FRESH_S = DAY_S  # the steer meter's newest row must be this recent, else its record has stopped and there is no rate
STEER_MIN_SPAN_S = DAY_S  # a rate over less than a day is no rate: the span is at least this
PUSH_PERIOD_S, SLOW_PERIOD_S, DISK_PERIOD_S = 3600, 6 * 3600, DAY_S
LEAD_WINDOW_S = 3 * DAY_S  # the lead's turns it takes the median over
LEAD_MIN_TURNS = 5  # fewer lead turns than this is no median
COMPACT_WINDOW_S = 7 * DAY_S
STEER_WINDOW_S = 7 * DAY_S
PER_LANE_DAYS = 14  # the same 14 days the light values look back
GIT_S = 20  # one git call's timeout
DISK_BUDGET_S = 30  # the footprint's own clock (tidy.footprint)
DISK_WINDOW_S = 7 * DAY_S  # footprint samples kept, and the span growth is read over
DISK_MIN_SPAN_S = 6 * 3600  # two samples nearer than this are no growth rate
DISK_KEEP = 60
TABLE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "targets.json")
_RUN_OUT = re.compile(r"run out (\d+(?:\.\d+)?) h before")


def target_of(row):
    """A row's target. A row with target_share_of "lead_window" is derived (T-14634): its share of the configured lead
    window (setup.LEAD_WINDOW, 750K since T-10931), so a longer or shorter window moves its target with it; otherwise the
    row's own number."""
    if row.get("target_share_of") == "lead_window":
        share = row.get("target_share")  # _num only tells a number from a bool: the share itself is multiplied
        return setup.LEAD_WINDOW * share if _num(share) else None
    return row.get("target")


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _epoch(ts):
    try:
        return float(calendar.timegm(time.strptime(str(ts)[:19], "%Y-%m-%dT%H:%M:%S")))
    except (TypeError, ValueError):
        return None


def _read(path):
    """One file, read whole: a dict, or None when it is missing or not one."""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def _values(p):
    """The project's derived values (targets.json's values), {} when there are none."""
    v = (_read(os.path.join(p.dir, "targets.json")) or {}).get("values")
    return v if isinstance(v, dict) else {}


def _fresh(d, now):
    return d is not None and _num(d.get("ts")) and 0 <= now - d["ts"] < CACHE_S


def _age_h(seconds):
    return int(seconds // 3600)


def _light(d, key, now):
    """(actual or None, note or None) of one derived key from the project's targets.json: its values, only while the file's
    own time is recent (LIGHT_STALE_S, and not ahead of the clock by more than CACHE_S). An old or time-less file reads
    unmeasured, and the note names the source the value came from (SOURCES). No file: (None, None), as before it was derived."""
    if d is None:
        return None, None
    src = SOURCES.get(key, "the derived scan")
    at = d.get("ts")
    if not _finite(at):
        return None, f"{src} (targets.json) has no time on it: not trusted"
    if now - at > LIGHT_STALE_S:
        return None, f"{src} (targets.json) was last read {_age_h(now - at)} h ago: too old to trust"
    if at - now > CACHE_S:
        return None, f"{src} (targets.json) is stamped ahead of the clock: not trusted"
    v = _dict(d.get("values"))
    n = _dict(v.get("notes")).get(key)
    return (float(v[key]) if _finite(v.get(key)) else None), (n if isinstance(n, str) else None)


def load(path=TABLE):
    try:
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)
    except (OSError, ValueError):
        return []
    return [r for r in rows if isinstance(r, dict) and isinstance(r.get("name"), str) and r.get("reader")]


# ----- readers: one file each -----

def run_out_forecast(now):
    """The burn forecast's run-out rows (state/burn.json, cost.burn_findings) as (text, hours): the one with the most hours
    (hours None when its text has none). (None, 0.0) when the forecast has no run-out row; None when it is missing or
    older than BURN_FRESH_S. The target and the capture both read it here."""
    d = _read(os.path.join(c.state_dir(), "burn.json"))
    if d is None or not _num(d.get("ts")) or now - d["ts"] > BURN_FRESH_S:
        return None
    rows = []
    for row in d.get("found") or []:
        if not (isinstance(row, list) and row and isinstance(row[0], str) and "run out" in row[0]):
            continue
        m = _RUN_OUT.search(row[0])
        text = f"{row[0]} → {row[1]}" if len(row) > 1 else row[0]
        rows.append((text, float(m.group(1)) if m else None))
    if not rows:
        return (None, 0.0)
    known = [r for r in rows if r[1] is not None]
    return max(known, key=lambda r: r[1]) if known else rows[0]


def usage_run_out(p, now):
    r = run_out_forecast(now)
    return None if r is None or r[1] is None else r[1]


def cpu_pct(p, now):
    d = _read(os.path.join(c.state_dir(), "cpu.json"))
    samples = d.get("samples") if d and isinstance(d.get("samples"), dict) else {}
    total, seen = 0.0, False
    for rows in samples.values():
        rows = sorted(r for r in rows or [] if isinstance(r, list) and len(r) == 2 and _num(r[0]) and _num(r[1])
                      and r[0] >= now - cpu.WINDOW_S)
        if len(rows) < 2 or rows[-1][0] <= rows[0][0] or rows[-1][1] < rows[0][1]:
            continue
        total += (rows[-1][1] - rows[0][1]) / 1e6 / (rows[-1][0] - rows[0][0])  # the counter is in microseconds
        seen = True
    return total / cpu.ncores() * 100 if seen else None


# ----- the heavy tier: read by refresh_heavy (detached), never by a reader -----

_DAY = re.compile(r'"timestamp":\s*"(\d{4}-\d\d-\d\d)T')
_COMPACTED = re.compile(r'"isCompactSummary":\s*true')


def _finite(v):
    return _num(v) and math.isfinite(v)


def _dict(v):
    return v if isinstance(v, dict) else {}


class _Deadline(BaseException):
    """A heavy reader ran past READER_BUDGET_S. A BaseException: a reader's own `except Exception` must not swallow it."""


class _Run:
    """One refresh_heavy run: what its readers share (`memo`: the transcript walk, a failure of it too, so the next reader
    does not walk again to fail the same way) and the deadline of the reader now running (`until`, a monotonic time)."""

    def __init__(self):
        self.memo, self.until = {}, None

    def check(self):
        """Between two steps of a reader: raises _Deadline when its time is up (the alarm covers a step that blocks)."""
        if self.until is not None and time.monotonic() > self.until:
            raise _Deadline


@contextlib.contextmanager
def _deadline(run, budget):
    """`budget` seconds for what runs inside, as `run.until` and, where there is one to take, a SIGALRM (main thread, no alarm
    or handler of anyone else's set) that interrupts a read or a git call blocked past it; a subprocess.run it lands in kills
    its child. Both end with the block."""
    run.until = time.monotonic() + budget
    armed = False
    try:
        if threading.current_thread() is threading.main_thread() and hasattr(signal, "setitimer") \
                and signal.getsignal(signal.SIGALRM) in (signal.SIG_DFL, None) and signal.getitimer(signal.ITIMER_REAL)[0] == 0:
            def fire(_, frame):
                if c.compiling(frame):
                    return signal.setitimer(signal.ITIMER_REAL, 0.001)
                raise _Deadline
            signal.signal(signal.SIGALRM, fire)
            armed = True
            signal.setitimer(signal.ITIMER_REAL, max(budget, 0.001))
    except (ValueError, OSError):
        pass
    try:
        yield
    finally:
        run.until = None
        if armed:
            try:
                signal.setitimer(signal.ITIMER_REAL, 0)
            finally:  # the alarm landing here must not leave its handler set for the next reader
                signal.signal(signal.SIGALRM, signal.SIG_DFL)


def push_lag(p, now, h, run):
    """Hours since the oldest commit on the main checkout's trunk that origin/main lacks (git cherry, oldest first: a commit
    whose patch is there already, rebased or amended, is not lacking; a merge commit has no patch, so it counts while it is not
    on origin/main). The time is the trunk's own: a lane's commit counts from the merge that put it there, so the first-parent
    log is read. Bounded by PUSH_MAX: of more trunk commits than that, the OLDEST PUSH_MAX are read (cherry lists oldest
    first too; the lag is the oldest lacking one) and the count says "N+"; when none of those lacks, past the cap, it is
    unmeasured, not 0. 0 when the trunk is all pushed; None with no origin/main (no remote, never fetched)."""
    root = c.main_worktree(p.root) or p.root
    ref = "refs/remotes/origin/main"
    if c._git(root, "rev-parse", "--verify", "-q", ref, timeout=GIT_S, proc=True).returncode != 0:
        return None, "no origin/main to compare the trunk with (no origin remote, or it was never fetched)"
    count = c._git(root, "rev-list", "--count", "--first-parent", f"{ref}..HEAD", timeout=GIT_S, proc=True)
    cherry = c._git(root, "cherry", ref, "HEAD", timeout=GIT_S, proc=True)
    if count.returncode != 0 or cherry.returncode != 0 or not count.stdout.strip().isdigit():
        return None, "git could not compare the trunk with origin/main"
    skip = max(0, int(count.stdout) - PUSH_MAX)  # the log is newest first: skip the newest, keep the oldest PUSH_MAX
    log = c._git(root, "log", "--first-parent", f"--skip={skip}", f"--max-count={PUSH_MAX}", "--format=%H%x09%ct%x09%P",
                 f"{ref}..HEAD", timeout=GIT_S, proc=True)
    if log.returncode != 0:
        return None, "git could not compare the trunk with origin/main"
    lacking = set()
    for x in cherry.stdout.splitlines():  # oldest first: the cap keeps the oldest
        if x.startswith("+ "):
            lacking.add(x[2:].strip())
            if len(lacking) >= PUSH_MAX:
                break
    times = []
    for line in log.stdout.splitlines():
        sha, _, rest = line.partition("\t")
        stamp, _, parents = rest.partition("\t")
        if stamp.isdigit() and (len(parents.split()) > 1 or sha in lacking):
            times.append(int(stamp))
    more = "+" if skip else ""
    if not times:
        return (None, f"more than {PUSH_MAX} commits ahead of origin/main, and the oldest {PUSH_MAX} of them are all there by "
                      "patch: not read further") if skip else (0.0, None)
    return (max(0.0, (now - min(times)) / 3600),
            f"{len(times)}{more} commit{'s' * (len(times) != 1)} not on origin/main yet")


def _walk(p, now, run):
    """ONE walk of the project's transcripts (its folder and its lane worktrees', no subagent's), each file opened once and
    each line read once: the lead's replies since the per-lane window (cost.lead_reply), the compaction summaries (once each,
    by uuid across files: a resumed session's copy is the same summary) and the session-days of the last COMPACT_WINDOW_S.
    A file that can't be read is skipped. -> {replies: [(ts, usage, model, names)], days: {(file, day)}, found: {uuid or (file, line)}}"""
    base = min(now, time.time())
    reach = (PER_LANE_DAYS + cost.PER_LANE_LOOKBACK_DAYS) * DAY_S
    wide = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(base - reach))
    first_day = time.strftime("%Y-%m-%d", time.gmtime(now - COMPACT_WINDOW_S))
    replies, days, found = {}, set(), set()
    turn_floor = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(now - LEAD_WINDOW_S))
    turns = {}
    for folder in sorted(cost.project_folders(p)):
        for d, dirs, names in os.walk(folder):
            dirs[:] = sorted(x for x in dirs if x != "subagents")
            for n in sorted(names):
                run.check()
                path = os.path.join(d, n)
                if not n.endswith(".jsonl") or cost.mtime(path) < base - reach:
                    continue
                try:
                    with open(path, encoding="utf-8", errors="replace") as f:
                        for k, line in enumerate(f):
                            if k % 2000 == 0:
                                run.check()
                            i = line.rfind('"timestamp"')  # the entry's own stamp is its last
                            m = _DAY.match(line, i) if i >= 0 and not line.startswith(cost.BLOB) else None
                            if not m or m[1] < wide[:10]:
                                continue
                            recent = m[1] >= first_day
                            if recent:
                                days.add((path, m[1]))
                            usage, summary = '"usage"' in line, recent and _COMPACTED.search(line)
                            if not (usage or summary):
                                continue
                            try:
                                e = json.loads(line)
                            except ValueError:
                                continue
                            if not isinstance(e, dict):
                                continue
                            if summary and e.get("isCompactSummary") is True:
                                found.add(e["uuid"] if isinstance(e.get("uuid"), str) else (path, k))
                            if usage and (got := cost.lead_reply(path, e, wide, roots=(folder,))):
                                # T-7353: context follows the final block in the turn window. Billing
                                # keeps the largest observation across the wider attribution window.
                                if got[1][0][:19] >= turn_floor:
                                    cost.keep_reply(turns, got, final_block=True)
                                cost.keep_reply(replies, got)  # T-8669: a reply's blocks share their names
                except OSError:
                    continue
    reads = [u.get("cache_read_input_tokens") for _, u, *_ in turns.values()]
    return {"replies": list(replies.values()), "days": days, "found": found, "turn_reads": reads}


def _pass(p, now, run):
    """The run's one transcript walk (_walk), made by the first reader that asks. A walk that failed fails the same way for
    the readers after it, at once: it is not walked again for each."""
    if "pass" not in run.memo:
        try:
            run.memo["pass"] = _walk(p, now, run)
        except BaseException as e:  # noqa: BLE001 — kept for the next reader, and raised for this one
            run.memo["pass"] = e
            raise
    got = run.memo["pass"]
    if isinstance(got, BaseException):
        raise got
    return got


def lead_context(p, now, h, run):
    """The median cache-read tokens of the lead's turns (the main thread's: a subagent's are left out) over LEAD_WINDOW_S."""
    reads = [value for value in _pass(p, now, run)["turn_reads"] if _finite(value)]
    if len(reads) < LEAD_MIN_TURNS:
        return None, f"{len(reads)} lead turns in 3 days: too few for a median"
    import statistics  # T-11060: lazy, off SessionStart's path
    return float(statistics.median(reads)), f"median of {len(reads)} lead turns in 3 days"


def compactions(p, now, h, run):
    """Compaction summaries (the entries Claude Code marks isCompactSummary, once each, whichever transcript holds them) per
    session-day: a session file's days with an entry in the last COMPACT_WINDOW_S. A subagent's transcript is not a session.
    None when no session had a day."""
    g = _pass(p, now, run)
    days, found = g["days"], g["found"]
    if not days:
        return None, "no session had a message in the last 7 days"
    return len(found) / len(days), f"{len(found)} compaction summaries over {len(days)} session-days in 7 days"


def steers(p, now, h, run):
    """The avoidable steers the steer meter read, per day: the avoidable ones of the last STEER_WINDOW_S over the days its rows
    actually cover (from its oldest row to now, at least STEER_MIN_SPAN_S, at most STEER_WINDOW_S: a meter that started
    yesterday is not read as a week of quiet). Machine text and a compaction summary are left out of its rows. None when it
    read no message, or its newest is older than STEER_FRESH_S (its record has stopped: a rate over a gap is no rate)."""
    from sampo import steermeter
    rs = steermeter.read_rows(steermeter.rows(p))
    stamps = [t for t in (_epoch(r["at"]) for r in rs) if t is not None]
    if not stamps:
        return None, "the steer meter has read no message yet"
    if now - max(stamps) > STEER_FRESH_S:
        return None, f"the steer meter's newest message is {_age_h(now - max(stamps))} h old: its record has stopped"
    since = c.iso(now - STEER_WINDOW_S)
    got = [r for r in rs if r["at"] >= since]
    span = min(STEER_WINDOW_S, max(now - min(stamps), STEER_MIN_SPAN_S))
    n = sum(1 for r in got if r["avoidable"])
    return n * DAY_S / span, f"{n} avoidable steers of {len(got)} messages read in {round(span / DAY_S, 1):g} days"


def foresight_replay(p, now, h, run):
    """T-5568: the false alarms per day of the foresight prompt, re-run over the held-out saved turns (ahead.replay: the local
    model only, cached by the prompt's and the snapshot's digests). The note gives the catch rate. None when no local model
    is up or no turn is held out yet."""
    from sampo import ahead
    got = ahead.replay(p)
    if got["skipped"] or not got["held"]:
        return None, got["skipped"] or "no held-out turns yet"
    catch = f"caught {got['caught']} of {got['paired']} steers" if got["paired"] else "no steer to catch yet"
    return got["false_alarms"] / got["days"], f"{catch}; {got['held']} held-out turns over {got['days']:.1f} days"


def disk_growth(p, now, h, run):
    """MB per day Sampo's own paths grew (tidy --report's total over every project), from the samples this reader keeps
    in `h` (one per run, DISK_WINDOW_S of them): the newest against the oldest. A footprint the clock cut short is a lower
    bound, so it is not a sample; one sample, or two nearer than DISK_MIN_SPAN_S, is no rate."""
    from sampo import tidy
    rep = tidy.footprint([q for q, _ in c.all_projects()], DISK_BUDGET_S)
    if rep.get("unsized") or not _finite(rep.get("total_bytes")):
        return None, "Sampo's footprint was not fully sized in time, so it is not a sample"
    kept = [s for s in h.get("disk") or [] if isinstance(s, list) and len(s) == 2 and _finite(s[0]) and _finite(s[1])
            and 0 <= now - s[0] < DISK_WINDOW_S]
    h["disk"] = (kept + [[now, rep["total_bytes"]]])[-DISK_KEEP:]
    (t0, b0), (t1, b1) = h["disk"][0], h["disk"][-1]
    if t1 - t0 < DISK_MIN_SPAN_S:
        return None, "one footprint sample so far: growth needs two, hours apart"
    return (b1 - b0) / 1e6 / ((t1 - t0) / DAY_S), f"{tidy.human(b1)} now, from {tidy.human(b0)} {int((t1 - t0) // 3600)} h ago"


def tokens_per_change(p, now, h, run):
    """Input-equivalent tokens per landed change, from the per-lane cost reader (cost.per_lane, T-5950): each lane's lead,
    builder, reviewer and fixer shares, averaged over the lanes that have tokens. A landed change with none is left out.
    The lead's replies are the run's one transcript walk's (_pass), not a second read of them."""
    r = cost.per_lane(p, PER_LANE_DAYS, lead_replies=_pass(p, now, run)["replies"])
    landed = r.get("landed") or 0
    totals = [t for t in (sum(cost.equiv(s) for s in roles.values() if isinstance(s, dict))
                          for roles in _dict(r.get("lanes")).values() if isinstance(roles, dict)) if t > 0]
    if not landed:
        return None, f"no change landed in the last {PER_LANE_DAYS} days"
    if not totals:
        return None, f"{landed} changes landed in {PER_LANE_DAYS} days, none with transcript tokens"
    left = landed - len(totals)
    return round(sum(totals) / len(totals)), (f"{left} of {landed} landed changes had no tokens and are left out"
                                              if left > 0 else None)


def turn_waste_causes(p):
    """Group the day's ledger classes by cause before choosing a target or filing a FIX.
    Keep the most frequent label first within each cause and preserve the original order on ties."""
    groups = {}
    for row in cost.turn_waste_classes(p, 1):
        groups.setdefault(row["cause"], []).append(row)
    ranked = [(cause, sum(x["count"] for x in rows), rows) for cause, rows in groups.items()]
    return sorted(ranked, key=lambda x: -x[1])


def turn_waste_title(cause, total, rows):
    """Use the same attribution on the target and the discovered task. A guard row counts a blocked
    call. Several calls can share a turn. A label names a tool, a Sampo verb or a known refusal category."""
    top = c.plain(rows[0]["what"] or "unlabelled")  # T-13969: a label from a script's shape never carries a bidi override
    if cause == "guard_refusal":
        detail = top if len(rows) == 1 else f"{len(rows)} labels ({top} {rows[0]['count']} of {total})"
        return f"{cause} · {total} event{'s' if total != 1 else ''} in a day · {detail}"
    kind = "sampo verbs" if all(re.fullmatch(r"[a-z][a-z-]*", x["what"]) for x in rows) else "labels"
    behind = top if len(rows) == 1 else f"{len(rows)} {kind} ({top} {rows[0]['count']} of {total})"
    return f"Turns lost to {cause} behind {behind}: {total} in a day"


def turn_waste(p, now, h, run):
    """T-5731. The daily total of the most frequent cause, across all its labels."""
    ranked = turn_waste_causes(p)
    if not ranked:
        return None, "no lost-turn events in the last day"
    cause, total, rows = ranked[0]
    return total, turn_waste_title(cause, total, rows)


TURN_WASTE_FIX_AT = 3  # T-5731: a wasted-turn class that costs this many lead turns in a day files one discovered FIX


def allin_ratchet(p, now, h, run):
    """T-9657: the daily ratchet on the all-in bill. Today's all-in USD per landed lane over the trailing 7-day median, as a
    ratio (1.2 is the bar: a 20 percent rise files the FIX). The note names the bucket that grew most, so the FIX does too.
    A transcript walk of 8 days (allin.daily_series); None when today has no figure or the median is too thin."""
    from sampo import allin
    r = allin.ratio(allin.daily_series(p))
    if r is None:
        return None, "no day with a landed lane and a priced reply in the last 8 days (or too few days for a median)"
    return r["ratio"], (f"{r['bucket']} grew most: +${r['grew']:.4f} per landed lane on {r['day']} "
                        f"(${r['today']:.4f} vs a 7-day median of ${r['median']:.4f})" if r["bucket"] else None)


def conflicts_per_lane(p, now, h, run):
    """T-10735 (K-9B44EB): the share of the lanes that landed in the last 7 days that hit a merge conflict on the way: a
    lane_conflict event, or a lane_stop of kind conflict, for the task. Tasks, not events: a lane that conflicted three
    times counts once, and a conflict on a lane that never landed is no landed lane's. 34 percent on 2026-12-04 (65 of
    194); the target is under 5 percent. None when no lane landed in the window."""
    landed, conflicted = set(), set()
    for e in c.ledger_events(p, ["lane_landed", "lane_conflict", "lane_stop"], since=c.iso(now - LAND_WINDOW_S)):
        t = e.get("task")
        if not t:
            continue
        if e.get("event") == "lane_landed":
            landed.add(t)
        elif e.get("event") == "lane_conflict" or (e.get("data") or {}).get("kind") == "conflict":
            conflicted.add(t)
    if not landed:
        return None, "no lane landed in the last 7 days"
    hit = conflicted & landed
    return len(hit) / len(landed), f"{len(hit)} of {len(landed)} landed lanes hit a merge conflict in the last 7 days"


def turn_waste_key(row):
    """T-5731: the cause's name in targets-filed.json (claim_filing): one FIX per cause per day. The row carries the
    cause only (its verb is not part of the key), so three refusals of three verbs file one FIX."""
    return f"turn_waste:{row['cause']}:{row['what']}"


# key -> (reader(p, now, state, run) -> (actual or None, note or None), its period in seconds)
HEAVY = {"push_lag": (push_lag, PUSH_PERIOD_S), "steers": (steers, SLOW_PERIOD_S),
         "compactions": (compactions, SLOW_PERIOD_S), "lead_context": (lead_context, SLOW_PERIOD_S),
         "disk_growth": (disk_growth, DISK_PERIOD_S), "tokens_per_change": (tokens_per_change, SLOW_PERIOD_S),
         "turn_waste": (turn_waste, SLOW_PERIOD_S),
         "allin_per_lane": (allin_ratchet, DAY_S),  # T-9657: the daily ratchet on the all-in bill
         "conflicts_per_lane": (conflicts_per_lane, DAY_S),  # T-10735: the K-9B44EB conflict share, daily
         "foresight_replay": (foresight_replay, SLOW_PERIOD_S)}  # T-5568: the held-out replay's false alarms a day


def _heavy_state(h, key, now):
    """(actual or None, note or None) of a heavy key as refresh_heavy left it. A value never read, or not
    refreshed for STALE_X periods, is None with that said."""
    at = _dict(h.get("at")).get(key)
    note = _dict(h.get("notes")).get(key)
    note = note if isinstance(note, str) else None
    if not _finite(at):
        return None, "not read yet"
    period = HEAVY[key][1] if key in HEAVY else SLOW_PERIOD_S
    if now - at > STALE_X * period:
        return None, f"not refreshed for {int((now - at) // 3600)} h"
    v = _dict(h.get("values")).get(key)
    return (float(v) if _finite(v) else None), note


def _cached_reading(p, key, now, snapshots):
    """Read a value and its evidence together. Each refresh replaces a whole file, even during evaluate()."""
    def read(name):
        if name not in snapshots:
            snapshots[name] = _read(os.path.join(p.dir, name))
        return snapshots[name]

    note = None
    if key in HEAVY:
        actual, note = _heavy_state(read(HEAVY_FILE) or {}, key, now)
        if key != "tokens_per_change" or actual is not None:
            return actual, note
    # A missing per-lane token reading falls back to the cost cache and its coverage note.
    actual, source = _light(read("targets.json"), key, now)
    return actual, source or note


def _derived(key):
    return lambda p, now: _cached_reading(p, key, now, {})[0]


READERS = {"usage_run_out": usage_run_out, "cpu": cpu_pct,
           **{k: _derived(k) for k in (*SOURCES, *HEAVY)}}


def largest_cpu_share(p):
    """T-5736: (bucket, % of the recorded plus unattributed CPU per merged lane) from the last refresh, or None: where the
    pipeline's CPU goes, so a ranking of pipeline fixes can put the biggest share first. One small file, no scan."""
    return _largest_cpu_share(_values(p))


def _largest_cpu_share(values):
    v = values.get("cpu_largest")
    return (v[0], float(v[1])) if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and _num(v[1]) else None


# ----- refresh: the scans, once per CACHE_S -----

LAND_WINDOW_S = 7 * DAY_S  # T-10604: the landing throughput reads the trains of the last 7 days


def _landing_epoch(stamp):
    """Use the entire timestamp for the reporting cutoff and the order of landings and full passes."""
    import datetime
    if not isinstance(stamp, str) or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?"
            r"(?:Z|[+-](?:[01][0-9]|2[0-3]):?[0-5][0-9])", stamp):
        return None
    try:
        return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
    except (OverflowError, ValueError):
        return None


def _trunk_share(p, tips, now):
    """Historical coverage of distinct landed tips. A receipt says nothing about the current HEAD or eligibility."""
    if not tips:
        return "trunk verification unmeasured"
    from sampo import lanes, ledger
    candidates, custom = {}, None
    for r in lanes.pm_full_passes(p)[-lanes.FULL_KEEP:]:
        sha = c.full_sha(r.get("sha"))
        if (sha not in tips or r.get("complete") is not True or not lanes._whole_pass(r)
                or r.get("covered_by") or r.get("reused_from") or not c.full_sha(r.get("tree"))
                or not all(isinstance(r.get(k), str) and r[k].strip() for k in ("cmd", "env"))):
            continue
        # A selected or cache-enabled run.py command contradicts the whole-suite claim.
        # For other runners we can only identify the project's configured full command.
        cmd = lanes.pm_suite_key(r["cmd"])
        if c._RUN_PY.search(cmd):
            if not ledger._full_suite(cmd):
                continue
        else:
            if custom is None:
                custom = lanes.pm_cmd(p.root, uncached=True, p=p)
            if cmd != custom:
                continue
        # Legacy receipts omit checks. When present, pm_full_pass records the suite first.
        if "checks" in r:
            checks = r["checks"]
            if (not isinstance(checks, list) or checks[:1] != [r["cmd"]]
                    or not all(isinstance(cmd, str) and cmd.strip() for cmd in checks)):
                continue
        at = _landing_epoch(r.get("at"))
        if at is not None and tips[sha] <= at <= now:
            candidates.setdefault(sha, set()).add(r["tree"])
    trees = c.commit_trees(p.root, candidates)
    confirmed = {sha for sha, tree in trees.items() if tree in candidates[sha]}
    if not confirmed:
        return f"trunk verification unmeasured for all {len(tips)} landed tips (7 d, no matching uncached full-suite receipt)"
    return (f"historical trunk green confirmed for {len(confirmed)} of {len(tips)} landed tips "
            f"(7 d, exact uncached full-suite receipts), {len(tips) - len(confirmed)} unmeasured")


def landing_throughput(trains, now, *, verification="trunk verification unmeasured"):
    """T-10604: the lanes landed per train-hour over seven days, including the time spent landing nothing.
    A train that tried no lane is outside the landed share. No land_train row proves trunk verification."""
    from sampo import measure
    since = now - LAND_WINDOW_S
    lanes = n = landed = tried = 0
    secs = 0.0
    for d, count, s in measure.train_volumes(trains, since, now):
        n += 1
        lanes += count
        secs += s
        if count:
            landed += 1
            tried += 1
        elif d.get("left_out"):
            tried += 1
    hours = secs / 3600
    if not hours:
        # Single-lane landings can have exact verification even when no train ran.
        return None, f"no train time measured in the last {LAND_WINDOW_S // DAY_S} days, {verification}"
    duration = f"{hours:.2f} train-hours" if hours >= 1 else f"{secs:g} seconds"
    share = f"landed one in {landed} of {tried} trains that tried a lane" if tried else "no train tried a lane"
    return lanes / hours, (f"{lanes} lane{'s' if lanes != 1 else ''} in {duration} over {n} "
                           f"train{'s' if n != 1 else ''}, {share}, {verification}")


def _rework_note(landed, review):
    """T-6286: the rework rounds the landed lanes took, and what those rounds were, in the shape a capture titles. Each
    lane's total is outcomes.review_rounds' own count (a distinct prepped tree, plus each ask on a tree no prep covers or
    names none); only the prep set is recomputed, so the preps-vs-delta split cannot diverge from the target's count.
    (value, note): the value is the mean over the lanes that were reviewed — an unreviewed lane is left out of the
    divisor, not read as zero rounds (T-5972) — and None when none was. The note is 'N of M landed lanes were reviewed:
    P prep(s) + Q delta ask(s); worst <task> with R' (the worst: most rounds, ties by task id; the counts pluralized),
    or, when landed lanes exist but none was reviewed, 'none of the M landed lanes had a review row'."""
    from sampo import outcomes  # lazy, as everywhere else in this module
    taken, preps = {}, 0
    for t in landed:
        rows = review.get(t, ())
        n = outcomes.review_rounds(rows)
        if n:
            taken[t] = n
            preps += len({outcomes.row_tree(e) for e in rows if e.get("event") == "audit_prepped"} - {""})
    if not taken:
        return None, f"none of the {len(landed)} landed lanes had a review row" if landed else None
    worst = max(taken, key=lambda t: (taken[t], t))
    total = sum(taken.values())
    asks = total - preps
    return (round(total / len(taken), 2),
            f"{len(taken)} of {len(landed)} landed lanes were reviewed: {preps} prep{'' if preps == 1 else 's'} + "
            f"{asks} delta ask{'' if asks == 1 else 's'}; worst {worst} with {taken[worst]}")


REWORK_EVENTS = ("lane_recover", "changes_asked", "pilot_changes", "lane_train_red")


def rework_per_lane(events):
    """T-7043: the four recorded event types per distinct landed task in the window.
    Include zero-rework landings. Ignore activity after the last landing and unlanded work."""
    pending, counts = {}, {}
    for e in events:
        kind = e.get("event")
        if kind not in REWORK_EVENTS and kind != "lane_landed":
            continue
        data = e.get("data") if isinstance(e.get("data"), dict) else {}
        tasks = data.get("tasks") if kind == "lane_landed" else None
        if not isinstance(tasks, list) or not tasks:
            tasks = str(e.get("task") or "").split(",")
        for task in tasks:
            if isinstance(task, str) and (tid := task.strip()):
                if kind == "lane_landed":
                    counts[tid] = pending.get(tid, 0)
                else:
                    pending[tid] = pending.get(tid, 0) + 1
    return round(sum(counts.values()) / len(counts), 2) if counts else None


def _derive(p, now):
    """The values from the ledger (landings, changes asked, each landed task's first accept), the cost cache and the bench
    results. No brief is read: a scan costs the ledger's window, not the archive."""
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - WINDOW_S))
    landed, first = {}, {}  # task -> newest landing (epoch); task -> first accept (epoch)
    review = {}  # T-5972: task -> its audit_prepped and changes_asked rows, counted by outcomes.review_rounds
    tips = {}  # Distinct trunk tips in the same seven days, including single-lane landings outside trains.
    trains = []  # T-10604: the land_train rows of the window, read by landing_throughput
    bounced = set()  # T-10163. Each task once in this window, including those still waiting for a first review.
    kinds = ["lane_landed", *REWORK_EVENTS, "accepted", "audit_prepped", "land_train", "precheck_bounced"]
    events = c.ledger_events(p, kinds, since=since)
    for e in events:
        if e.get("event") == "land_train":
            trains.append(e)
            continue
        t = _epoch(e.get("ts"))
        if t is None:
            continue
        kind = e.get("event")
        data = e.get("data") if isinstance(e.get("data"), dict) else {}
        if kind == "lane_landed":
            at = _landing_epoch(e.get("ts"))
            if at is not None and now - LAND_WINDOW_S <= at <= now and (tip := c.full_sha(data.get("tip"))):
                tips[tip] = max(at, tips.get(tip, at))
            for tid in data.get("tasks") or [e.get("task")]:
                if isinstance(tid, str) and tid:
                    landed[tid] = max(t, landed.get(tid, 0.0))
        elif kind == "precheck_bounced" and now - WINDOW_S <= t <= now and isinstance(e.get("task"), str) and e["task"]:
            bounced.add(e["task"])
        elif kind in ("changes_asked", "audit_prepped") and isinstance(e.get("task"), str) and e.get("task"):
            review.setdefault(e["task"], []).append(e)
        elif kind == "accepted" and isinstance(e.get("task"), str) and e.get("task"):
            at = float(data["at"]) if _num(data.get("at")) else t  # the first stamp: a re-accept never moves it
            first[e["task"]] = min(at, first.get(e["task"], at))
    values, notes = {}, {}
    if (rework := rework_per_lane(events)) is not None:
        values["rework_per_lane"] = rework
    if landed:
        mins = [(landed[t] - first[t]) / 60 for t in landed if t in first and landed[t] >= first[t]]
        if mins:
            import statistics  # T-11060: lazy, off SessionStart's path
            values["accept_to_merge"] = round(statistics.median(mins), 2)
        # T-6286: the rounds each landed lane took and what they were (preps vs delta asks, the worst lane), so a
        # regressed capture titles the breakdown, not the bare number; the rounds are outcomes.review_rounds' own count
        # (the reader a reviewer's stop also uses) and an unreviewed lane stays out of the divisor, not read as zero
        rr, rr_note = _rework_note(landed, review)
        if rr is not None:
            values["rework_rounds"] = rr
        if rr_note:
            notes["rework_rounds"] = rr_note
        costs, made = cost.cache_as_is(p)
        if made is None:
            notes["tokens_per_change"] = "no cost cache yet, so no tokens are counted"
        else:
            priced = [t for t in landed if costs.get(t, 0) > 0]  # a change with no cost is left out, not counted as zero
            if priced:
                values["tokens_per_change"] = round(sum(costs[t] for t in priced) / len(priced))
            if len(priced) < len(landed):
                notes["tokens_per_change"] = (f"{len(landed) - len(priced)} of {len(landed)} landed changes had no cost "
                                              "and are left out")
    if bounced:
        n = len(bounced)
        note = f"{n} lane{'s' if n != 1 else ''} bounced before review"
        notes["rework_rounds"] = ". ".join(filter(None, (notes.get("rework_rounds"), note)))
    lt, lt_note = landing_throughput(trains, now, verification=_trunk_share(p, tips, now))
    if lt is not None:
        values["landing_throughput"] = lt  # Compare the measured rate to the bar before rounding for display.
    notes["landing_throughput"] = lt_note
    try:  # T-5736: core-min per landed lane over 7 days, and the biggest part of it (the run records and the ledger, no transcript scan)
        from sampo import measure
        prev = _values(p)
        if _finite(prev.get("cpu_at")) and 0 <= now - prev["cpu_at"] < CPU_PERIOD_S:  # walked an hour ago: reuse it, not every CACHE_S
            values.update({k: prev[k] for k in ("cpu_per_lane", "cpu_line", "cpu_largest", "cpu_at") if k in prev})
            if isinstance(prev.get("notes"), dict) and isinstance(prev["notes"].get("cpu_per_lane"), str):
                notes["cpu_per_lane"] = prev["notes"]["cpu_per_lane"]
        else:
            rep = measure.cpu_per_lane(p, 7, now, turns=False)
            values["cpu_at"] = now
            if line := measure.status_text(rep):
                values["cpu_line"] = line
            if rep["lanes"]:
                values["cpu_per_lane"] = rep["core_min_per_lane"]
                if rep["largest"]:
                    values["cpu_largest"] = [rep["largest"]["name"], rep["largest"]["share_pct"]]
                    notes["cpu_per_lane"] = (f"largest share: {rep['largest']['name']} {rep['largest']['share_pct']:g}%"
                                             + (f" (machine total: {rep['total_source']})" if rep["total_source"] else
                                                " (no machine total, so recorded CPU only)"))
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError, AttributeError):
        pass  # the reading stays unmeasured
    if notes:
        values["notes"] = notes
    ratio = _bench_ratio(p)
    if ratio is not None:
        values["sampo_vs_bare"] = round(ratio, 3)
    return values


def _per_pass(cases):
    """The cost of a case set per passing case: every case's cost counts (a failed attempt is paid for). None: no pass."""
    total = sum(x["cost_usd"] for x in cases if isinstance(x, dict) and _num(x.get("cost_usd")))
    passed = sum(1 for x in cases if isinstance(x, dict) and x.get("pass") is True)
    return total / passed if passed else None


def _bench_ratio(p):
    """Sampo's cost per landed case over plain Claude Code's (bare), from the newest duel pair in bench/results (the real
    shape: label duel-<set>-foreman-<stamp> is Sampo's arm; duel-<set>-bare-<stamp> with top-level "bare": true is the
    bare arm). Other results (evolve, court, a "bare": "snippet" arm) are not a pair. None until a pair has a pass in both."""
    pairs = {}
    for path in sorted(glob.glob(os.path.join(p.dir, "bench", "results", "*.json")), key=cost.mtime)[-BENCH_FILES:]:
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
            mt = os.path.getmtime(path)
        except (OSError, ValueError):
            continue
        if not isinstance(d, dict) or not isinstance(d.get("cases"), list):
            continue
        label = str(d.get("label") or "")
        if not label.startswith("duel-"):
            continue
        if d.get("bare") is True and "-bare-" in label:
            arm, key = "bare", label.replace("-bare-", "-", 1)
        elif not d.get("bare") and "-foreman-" in label:
            arm, key = "sampo", label.replace("-foreman-", "-", 1)
        else:
            continue
        pair = pairs.setdefault(key, {})
        if arm not in pair or mt > pair[arm][0]:
            pair[arm] = (mt, d["cases"])
    scored = []
    for pair in pairs.values():
        if len(pair) != 2:
            continue
        sampo, bare = _per_pass(pair["sampo"][1]), _per_pass(pair["bare"][1])
        if sampo is not None and bare:
            scored.append((max(mt for mt, _ in pair.values()), sampo / bare))
    return max(scored)[1] if scored else None


def _take_lock(p, name):
    """The project's lock file `name`, held (close it when done), or None when another holds it. Never waits."""
    try:
        f = open(os.path.join(p.dir, name), "a")
    except OSError:
        return None
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def _take_scan_lock(p):
    return _take_lock(p, SCAN_LOCK)


def heavy_due(p, now):
    """The heavy keys whose last reading is older than their period, or that were never read."""
    at = _dict((_read(os.path.join(p.dir, HEAVY_FILE)) or {}).get("at"))
    return [k for k, (_fn, period) in HEAVY.items() if not (_finite(at.get(k)) and 0 <= now - at[k] < period)]


def refresh_heavy(p, now=None, keys=None, force=False):
    """Reads the heavy keys that are due (`keys`: only those; force: due or not) into the project's targets-heavy.json,
    each stamped with its own time. One run at a time per project: one that finds another running does nothing and returns
    None. A reader that raises leaves its key unmeasured (the exception's type, never its words, in the note) and the next
    still runs; a reader still going after READER_BUDGET_S of its own is cut (_deadline) and its key is unmeasured with
    that said; no new reader starts after HEAVY_BUDGET_S. The readers of one run share what they read (_Run). The file is
    written after each reader."""
    now = time.time() if now is None else now
    lock = _take_lock(p, HEAVY_LOCK)
    if lock is None:
        return None
    try:
        path = os.path.join(p.dir, HEAVY_FILE)
        h = _read(path) or {}
        for k in ("values", "at", "notes"):
            h[k] = dict(_dict(h.get(k)))
        due = set(heavy_due(p, now))
        t0 = time.monotonic()
        run = _Run()
        for key in [k for k in HEAVY if (keys is None or k in keys) and (force or k in due)]:
            if time.monotonic() - t0 > HEAVY_BUDGET_S:
                break
            try:
                with _deadline(run, READER_BUDGET_S):
                    value, note = HEAVY[key][0](p, now, h, run)
            except _Deadline:
                value, note = None, f"did not finish in {READER_BUDGET_S} s"
            except Exception as e:  # noqa: BLE001 — one reader's trouble costs the others nothing; its words may hold a path
                value, note = None, f"could not be read ({type(e).__name__})"
            h["values"][key], h["at"][key] = (float(value) if _finite(value) else None), now
            if isinstance(note, str) and note:
                h["notes"][key] = note
            else:
                h["notes"].pop(key, None)
            try:
                c.write_atomic(path, json.dumps(h))
            except OSError:
                pass
        return h
    finally:
        lock.close()


def _spawn_heavy(p, now):
    """Starts `sampo targets --refresh-heavy` detached when a heavy key is due, at most every HEAVY_SPAWN_S (the stamp holds
    the clock it was started by; no stamp written, no child). Never under FOREMAN_NO_BACKGROUND (tests call refresh_heavy)."""
    if os.environ.get("FOREMAN_NO_BACKGROUND") or not heavy_due(p, now):
        return
    stamp = os.path.join(p.dir, HEAVY_SPAWN)
    try:
        with open(stamp, encoding="utf-8") as f:
            last = float(f.read().strip())
        if 0 <= now - last < HEAVY_SPAWN_S:
            return
    except (OSError, ValueError):
        pass
    try:
        c.write_atomic(stamp, repr(float(now)))
    except OSError:
        return
    import subprocess
    nice = shutil.which("nice")  # the child is a background read of the transcripts: it yields the CPU to the user's work
    argv = ([nice, "-n", "10"] if nice else []) + [os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "targets", "--refresh-heavy"]
    log = None
    try:  # its exit line (cmd_targets) lands here, in the project's log, not in a terminal nobody reads
        logs = os.path.join(c.state_dir(), "logs")
        os.makedirs(logs, exist_ok=True)
        log = open(os.path.join(logs, f"targets-heavy-{os.path.basename(p.dir)}.log"), "w", encoding="utf-8")
    except OSError:
        log = None
    try:
        subprocess.Popen(argv, cwd=p.root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=log if log is not None else subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass
    finally:
        if log is not None:
            log.close()


def refresh(p, now=None, force=False):
    """The project's targets.json: the derived values, stamped with the time the scan began and kept CACHE_S (force redoes
    them). One scan at a time per project: a caller that finds one running gets the file as it is, at once, and never
    scans twice."""
    now = time.time() if now is None else now
    path = os.path.join(p.dir, "targets.json")
    old = _read(path)
    if not force and _fresh(old, now):
        return old
    lock = _take_scan_lock(p)
    if lock is None:
        return old if old is not None else {"ts": now, "values": {}}
    try:
        old = _read(path)  # another scan may have finished between the first read and the lock
        if not force and _fresh(old, now):
            return old
        out = {"ts": now, "values": _derive(p, now)}
        try:
            c.write_atomic(path, json.dumps(out), durable=False)
        except OSError:
            pass
        _spawn_heavy(p, now)
        return out
    finally:
        lock.close()


# ----- the verdict -----

def evaluate(p, now=None):
    """Every target's row: name, label, actual (None when unmeasured), target, unit, status (ok|regressed|unmeasured),
    provisional (a starting value: it tells, it neither files nor leads) and note (what the derivation left out)."""
    now = time.time() if now is None else now
    out, snapshots = [], {}
    for r in load():
        key = r["reader"]
        fn = READERS.get(key)
        note = None
        try:
            if key in SOURCES or key in HEAVY:
                actual, note = _cached_reading(p, key, now, snapshots)
            else:
                actual = fn(p, now) if fn else None
        except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError, AttributeError, OverflowError):
            actual = None
        target = target_of(r)
        worse = _num(target) and actual is not None and (
            actual > target if r.get("higher_is_worse", True) else actual < target)
        status = "unmeasured" if actual is None else ("regressed" if worse else "ok")
        # T-5736: the CPU target's largest share is the ranking's input (its title names it)
        largest = None
        if key == "cpu_per_lane":
            largest = _largest_cpu_share(_dict((snapshots.get("targets.json") or {}).get("values")))
        shown = None if actual is None else round(actual, 2)
        if key == "landing_throughput" and worse and shown == target:
            shown = actual
        out.append({"name": r["name"], "label": r.get("label", r["name"]),
                    "actual": shown, "target": target,
                    "unit": r.get("unit", ""), "status": status, "why": r.get("why", ""),
                    "provisional": bool(r.get("provisional")), "note": note, "largest": largest})
    return out


def regressed(p, now=None):
    return [r for r in evaluate(p, now) if r["status"] == "regressed"]


def title(row):
    """The discovered task's title: the target, its numbers, what it should be (and that it is provisional, if it is)."""
    prov = " (provisional)" if row.get("provisional") else ""
    cause = f" ({row['note']})" if row.get("name") in ("turn_waste", "allin_per_lane", "rework_rounds") and row.get("note") else ""  # T-5731, T-9657, T-6286: what to fix
    big = row.get("largest")  # T-5736: the largest share (name, %), from largest_cpu_share: which share to cut
    where = f"; largest share: {big[0]} {big[1]:g}%" if row["name"] == "cpu_per_lane" and isinstance(big, (list, tuple)) \
        and len(big) == 2 else ""
    return f"{PREFIX}{row['name']} {_fmt(row['actual'])} {row['unit']} vs target {_fmt(row['target'])}{prov}{cause}{where}"


def filed_recently(p, name, now):
    """Whether a capture for this target was filed in the last FILE_GAP_S: the project's record, not the briefs."""
    at = (_read(os.path.join(p.dir, FILED_FILE)) or {}).get(name)
    return _num(at) and 0 <= now - at < FILE_GAP_S


def open_capture(briefs, name):
    """T-9063: the oldest open task that is this target's capture (its title starts with the target's prefix), or None.
    A regression while one is open escalates it instead of filing another: the open task is the record of the target."""
    pre = f"{PREFIX}{name} "
    found = [b for b in briefs or [] if b.status in c.OPEN and str(b.title).startswith(pre)]
    if found:
        return min(found, key=lambda b: c.id_num(b.id))
    # T-6366, T-6375: a capture closed into another task (same_as, or batched_in) is the target's record through that task
    by_id = {b.id: b for b in briefs or []}
    heirs = [by_id[h] for b in briefs or [] if b.status in c.CLOSED and str(b.title).startswith(pre)
             for h in [b.meta.get("same_as") or b.meta.get("batched_in")] if h in by_id and by_id[h].status in c.OPEN]
    return min(heirs, key=lambda b: c.id_num(b.id)) if heirs else None


def claim_filing(p, name, now):
    """Records this target's filing now, unless it filed in the last FILE_GAP_S: the check and the record in one locked
    step, so two runs (the Stop hook, the hourly sweep) can't both file. True when it may file. Waits only for that step."""
    try:
        with open(os.path.join(p.dir, FILED_LOCK), "a", opener=c.lock_opener) as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            if filed_recently(p, name, now):
                return False
            path = os.path.join(p.dir, FILED_FILE)
            d = {k: v for k, v in (_read(path) or {}).items() if _num(v) and 0 <= now - v < FILE_GAP_S}
            d[name] = now
            c.write_atomic(path, json.dumps(d))
            return True
    except OSError:
        return False  # no record, no filing: the day's one capture is the rule


# ----- the verb -----

def _fmt(v):
    if v is None:
        return "-"
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:g}"


def cmd_targets(args):
    """`sampo targets`: each outcome target's actual, its target and ok | regressed | unmeasured (--json: the rows). The scan
    is refreshed first; when that fails, the table is the project's last values."""
    from sampo import cli
    p = cli.resolve(args, create=False)
    if getattr(args, "refresh_heavy", False):  # the detached child's whole job: the heavy readers that are due, here
        t0, ok = time.monotonic(), True
        try:
            h = refresh_heavy(p, time.time())
        except Exception as e:  # noqa: BLE001 — the exit line says the type only: its words may hold a path
            h, ok = None, False
            line = f"targets --refresh-heavy failed ({type(e).__name__})"
        if ok:
            if h is None:
                line = "targets --refresh-heavy: another run holds the lock"
            else:
                bare = sorted(k for k in HEAVY if not _finite(h["values"].get(k)))
                line = (f"targets --refresh-heavy: {len(HEAVY) - len(bare)} of {len(HEAVY)} read in "
                        f"{time.monotonic() - t0:.1f} s" + (f"; unmeasured: {', '.join(bare)}" if bare else ""))
        print(line, file=sys.stderr)
        return 0 if ok else 1
    try:  # by hand: the last values at once. The due heavy readers run in the background (_spawn_heavy: it is a no-op while
        if os.environ.get("FOREMAN_NO_BACKGROUND"):  # none is due or one started lately), never here for a person waiting; only
            refresh_heavy(p)  # where no child may start (the tests') do they run inline
        else:
            _spawn_heavy(p, time.time())
    except Exception:  # noqa: BLE001 — the table prints from the last values
        pass
    try:
        refresh(p)
    except Exception:  # noqa: BLE001 — the table still prints, from the last values
        pass
    rows = evaluate(p)
    text = "\n".join(f"{r['label']:<34} {_fmt(r['actual']):>10} {r['unit']}  (target {_fmt(r['target'])})  {r['status']}"
                     + (" (provisional)" if r["provisional"] else "") + (f"  [{r['note']}]" if r["note"] else "")
                     for r in rows)
    cli.out(args, rows, text or "no outcome targets (plugin/data/targets.json)")
