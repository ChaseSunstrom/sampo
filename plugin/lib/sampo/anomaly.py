"""T-3490 part 1: anomaly detection over Sampo's own ledger, model-free. Every kind of ledger event is a signal (event
rates, and with them refusals, guard blocks, failures: each is a kind), and each is scored against its own trailing days,
so a deviation nobody named still shows: no per-signal threshold is written anywhere.

  baseline  the UTC days from the ledger's first day in the window (HISTORY_DAYS back) to yesterday; a day without the
            kind counts 0. A paused day (under a tenth of the busier half's median of ledger events, _usual) is no
            baseline (T-15266). Fewer than MIN_DAYS of them: no baseline, nothing is said.
  spike     today's count (so far) against the median of those days: robust scale = max(1.4826 x MAD, sqrt(median), 1),
            the sqrt being a count's own noise floor, so a flat 10 a day (MAD 0) still has a bar. Flagged when it is
            ZSCORE scales above, at least RISE events and twice the median above. Only a rise is flagged: today is a
            partial day, so a low count says nothing. A kind seen on fewer than MIN_ACTIVE history days has no baseline
            to spike against.
  new       a kind never seen in the baseline that logged NEW_MIN events today.

  payload   (T-13979) the numbers an event carries under a name that says a time, a cost, a size or a count (_FIELD), each
            by its day's median: today's against the medians of at least MIN_DAYS earlier days, the scale never under a
            tenth of their median. Flagged at ZSCORE scales and FIELD_RATIO times the median. Shown, never filed.

The scan reads each ledger line's day, kind and those numbers with patterns (no JSON parse), so it never sees a prompt, a
command or any user text: a kind name and a field name are the only text it keeps, cleaned (plain, redacted, fitted)
before they are shown or filed. A past day's medians are kept (FIELD_STATE), so a pass reads today's lines for them and,
for FIELD_BUDGET_S, past days it has not read yet. tick() runs from night.tick (hourly, GAP_S), files
the top deviation as one capture (source discovered, trigger anomaly), at most DAY_CAP a day, a kind once a day, and
nothing while one for that kind is open; a sensitive project is scanned and shown, never filed."""
import datetime
import json
import os
import re
import statistics
import time

from sampo import core as c

HISTORY_DAYS = 30  # the trailing window the baseline reads
MIN_DAYS = 7  # baseline days a ledger needs before anything is said
MIN_ACTIVE = 3  # history days a kind must appear on before it has a baseline to spike against
ZSCORE = 6.0  # robust scales above the median
RISE = 10  # events above the median, at least: a handful is noise
RATIO = 2  # and at least this many times the median
NEW_MIN = 10  # events today for a kind the baseline never saw
GAP_S = 3600  # the hourly tick; a Stop-hook sweep inside the gap reads nothing
DAY_CAP = 3  # captures a day, one a pass
STATE = "anomaly.json"
TRIGGER = "anomaly"
KIND_CHARS = 60
SHOWN = 10  # rows `sampo anomalies` lists
FIELD_STATE = "anomaly-fields.json"  # {"v": 1, "days": {day: {"kind.field": [median, samples]}}}
FIELD_SAMPLES = 5  # numbers a field needs on a day for that day's median to count
FIELD_KEEP = 2000  # numbers of one field kept a day: the median of the first ones stands for the rest
FIELD_RATIO = 3  # today's median, at least this many times the usual one
LATE_LINES = 200  # lines of a later day after which a day is over: two writers can log a little out of order
FIELD_BUDGET_S = 5.0  # seconds after which a pass starts no further past day

# a quote inside a text value is escaped in the line, so a number a user typed never matches
_FIELD = re.compile(rb'"((?:[a-z][a-z0-9_]{0,40}_)?(?:s|ms|secs?|seconds|mins?|minutes|hours|elapsed|cost|usd|tokens|bytes|'
                    rb'kb|mb|count|queue|files|lines|waiting|left))": ?(\d+(?:\.\d+)?)(?=[,}\]])')
_LINE = re.compile(rb'"ts": ?"(\d{4}-\d\d-\d\d)T[^"]*"[^\n]*?"event": ?"((?:[^"\\]|\\.)*)"')
_HEAD = 600  # bytes of a line searched: ts, session, project, task and event come first, the payload after


def _day(epoch):
    return c.iso(epoch)[:10]


def _kind(raw):
    """The event name as written (an escaped one decoded), or None when it can't be."""
    try:
        got = json.loads(b'"' + raw + b'"')
    except ValueError:
        return None
    return got if isinstance(got, str) and got else None


def daily(p, now, days=HISTORY_DAYS):
    """{kind: {day: n}} over the `days` UTC days up to the day of `now`, from the archives and the live ledger. A line
    that does not match (cut short, damaged) is skipped."""
    since = _day(now - days * 86400)
    out = {}
    for path in c.ledger_files(p):
        name = os.path.basename(path)
        if c.LEDGER_ARCHIVE.fullmatch(name) and name[7:14] < since[:7]:
            continue
        try:
            with open(path, "rb") as f:
                c._seek_since(f, since.encode())
                for raw in f:
                    m = _LINE.search(raw, 0, _HEAD)
                    if not m:
                        continue
                    day = m.group(1).decode()
                    if day < since:
                        continue
                    kind = _kind(m.group(2))
                    if kind is not None:
                        d = out.setdefault(kind, {})
                        d[day] = d.get(day, 0) + 1
        except OSError:
            continue
    return out


def _real(day):
    """Whether the day a damaged line gave is a date at all."""
    try:
        datetime.date.fromisoformat(day)
    except ValueError:
        return False
    return True


def score(history, today):
    """The finding for one signal, or None: `history` is the baseline's daily counts (zeros included), `today` the
    count so far. {today, median, mad, scale, z, new}."""
    if len(history) < MIN_DAYS:
        return None
    active = sum(1 for n in history if n)
    med = statistics.median(history)
    mad = statistics.median(abs(n - med) for n in history)
    scale = max(1.4826 * mad, med ** 0.5, 1.0)
    z = (today - med) / scale
    row = {"today": today, "median": med, "mad": mad, "scale": round(scale, 2), "z": round(z, 1), "new": False}
    if active == 0:
        return dict(row, new=True) if today >= NEW_MIN else None
    if active >= MIN_ACTIVE and z >= ZSCORE and today >= med + RISE and today >= RATIO * med:
        return row
    return None


PAUSED_SHARE = 0.1  # T-15266: a base day under a tenth of a usual day's ledger events is a paused day, not history


def _usual(totals):
    """T-15266: a usual day's ledger events: the median of the busier half of the base days. Not the median of all of them:
    when most days were paused that is 0, so no paused day reads as paused and a busy day after the pause read as a spike.
    The busier half also keeps one burst day from setting the bar."""
    s = sorted(totals)[len(totals) // 2:]
    return statistics.median(s) if s else 0


def scan(p, now=None, days=HISTORY_DAYS):
    """The signals past their own history today, strongest first: [{kind, today, median, mad, scale, z, new, days}]
    (a kind name is cleaned: plain, redacted, fitted)."""
    now = time.time() if now is None else now
    counts = daily(p, now, days)
    today = _day(now)
    seen = [d for d in {d for per in counts.values() for d in per} if d <= today and _real(d)]
    if not seen:
        return []
    cur, end = datetime.date.fromisoformat(min(seen)), datetime.date.fromisoformat(today)
    base = []  # the ledger's first day in the window .. yesterday
    while cur < end:
        base.append(cur.isoformat())
        cur += datetime.timedelta(days=1)
    if len(base) < MIN_DAYS:
        return []
    totals = {day: sum(per.get(day, 0) for per in counts.values()) for day in base}
    usual = _usual(list(totals.values()))
    usable = [day for day in base if totals[day] >= PAUSED_SHARE * usual]  # T-15266: a paused day is no history
    out = []
    for kind, per in counts.items():
        first = min((day for day in per if day < today), default=base[0])
        own = [day for day in usable if day >= first]  # the days before a kind was first logged are not days it was quiet
        got = score([per.get(day, 0) for day in own], per.get(today, 0))
        if got:
            out.append(dict(got, kind=c.fit(c.redact(c.plain(kind)), KIND_CHARS), days=len(own)))
    return sorted(out, key=lambda a: (-a["z"], -a["today"], a["kind"]))


def _day_fields(p, day):
    """{"kind.field": [median, samples]} of one UTC day's events; a field with fewer than FIELD_SAMPLES numbers is left out."""
    got = {}
    for path in c.ledger_files(p):
        name = os.path.basename(path)
        if c.LEDGER_ARCHIVE.fullmatch(name) and name[7:14] != day[:7]:
            continue
        try:
            with open(path, "rb") as f:
                c._seek_since(f, day.encode())
                late = 0
                for raw in f:
                    m = _LINE.search(raw, 0, _HEAD)
                    at = m.group(1).decode() if m else ""
                    late += at > day
                    if late > LATE_LINES:
                        break
                    if at != day:
                        continue
                    kind = None
                    for x in _FIELD.finditer(raw, m.end()):
                        kind = kind or _kind(m.group(2))
                        if kind is None:
                            break
                        xs = got.setdefault(f"{kind}.{x.group(1).decode()}", [])
                        if len(xs) < FIELD_KEEP:
                            xs.append(float(x.group(2)))
        except OSError:
            continue
    return {k: [round(statistics.median(xs), 4), len(xs)] for k, xs in got.items() if len(xs) >= FIELD_SAMPLES}


def score_field(history, today):
    """The finding for one payload number, or None: `history` is the earlier days' medians, `today` today's so far."""
    if len(history) < MIN_DAYS:
        return None
    med = statistics.median(history)
    mad = statistics.median(abs(x - med) for x in history)
    scale = max(1.4826 * mad, med / 10)
    if scale <= 0 or today < FIELD_RATIO * med or (today - med) / scale < ZSCORE:
        return None  # scale 0: a field that is always 0 has no size of its own
    return {"today": today, "median": med, "z": round((today - med) / scale, 1), "days": len(history)}


def scan_fields(p, now=None, days=HISTORY_DAYS, budget=FIELD_BUDGET_S):
    """T-13979 (T-11842): the payload numbers whose median today is far above their own days, strongest first: [{kind (as
    "kind.field"), today, median, z, days, samples}]. A past day is read once, the newest first, and kept."""
    now = time.time() if now is None else now
    path = os.path.join(p.dir, FIELD_STATE)
    try:
        with open(path, encoding="utf-8") as f:
            got = json.load(f)
        kept = got["days"] if got["v"] == 1 and isinstance(got["days"], dict) else {}
    except (OSError, ValueError, KeyError, TypeError):
        kept = {}
    window = [_day(now - n * 86400) for n in range(1, days + 1)]
    known = {d: kept[d] for d in window if isinstance(kept.get(d), dict)}
    end = time.monotonic() + budget
    for day in window:
        if day not in known:
            if time.monotonic() >= end:
                break  # the next pass goes on from here
            known[day] = _day_fields(p, day)
    if known != kept:
        c.write_atomic(path, json.dumps({"v": 1, "days": known}))
    out = []
    for name, (med, n) in _day_fields(p, _day(now)).items():
        a = score_field([row[name][0] for row in known.values() if name in row], med)
        if a:
            out.append(dict(a, kind=c.fit(c.redact(c.plain(name)), KIND_CHARS), samples=n))
    return sorted(out, key=lambda a: (-a["z"], a["kind"]))


def field_line(a):
    """One payload deviation in words."""
    return (f"{a['kind']}: {a['today']:g} today (the median of {a['samples']}) against a usual {a['median']:g} "
            f"({a['z']:g} scales above its own {a['days']} days)")


def line(a):
    """One deviation in words."""
    if a["new"]:
        return f"{a['kind']}: {a['today']} today, a kind the last {a['days']} days never logged"
    return (f"{a['kind']}: {a['today']} today against a median of {a['median']:g} a day over {a['days']} days "
            f"({a['z']:g} scales above its own normal)")


def cmd_anomalies(args):
    from sampo import cli
    p = cli.resolve(args)
    found, fields = scan(p), scan_fields(p)
    head = (f"{len(found)} signal{'s' if len(found) != 1 else ''} far outside {'its' if len(found) == 1 else 'their'} own "
            f"history today (each kind of ledger event against its trailing {HISTORY_DAYS} days)" if found
            else f"no signal is outside its own history today (each kind of ledger event against its trailing "
                 f"{HISTORY_DAYS} days; a ledger younger than {MIN_DAYS} days has no baseline)")
    shown = found[:SHOWN]
    lines = [head] + [f"  {line(a)}" for a in shown]
    if len(found) > len(shown):
        lines.append(f"  ... and {len(found) - len(shown)} more (--json lists all)")
    if fields:
        lines.append(f"{len(fields)} number(s) inside the events (times, costs, sizes) far above their own days:")
        lines += [f"  {field_line(a)}" for a in fields[:SHOWN]]
    cli.out(args, {"anomalies": found, "fields": fields}, "\n".join(lines))


# ---------------------------------------------------------------- the tick's pass

def _path(p):
    return os.path.join(p.dir, STATE)


def _load(p):
    try:
        with open(_path(p), encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = None
    st = st if isinstance(st, dict) else {}
    filed = st.get("filed") if isinstance(st.get("filed"), dict) else {}
    top, field = (st.get(k) if isinstance(st.get(k), dict) else None for k in ("top", "field"))
    return {"at": st["at"] if isinstance(st.get("at"), (int, float)) and not isinstance(st.get("at"), bool) else None,
            "filed": {k: v for k, v in filed.items() if isinstance(k, str) and isinstance(v, str)}, "top": top, "field": field}


def _save(p, st):
    c.write_atomic(_path(p), json.dumps(st))


def _text(a, day):
    title = (f"Anomaly: {a['kind']} logged {a['today']} times today, far outside its own history" if not a["new"]
             else f"Anomaly: {a['kind']} logged {a['today']} times today, a kind never logged before")
    return (f"{title}\n\nCONTEXT: anomaly {a['kind']}, {day}: {line(a)}. Found by the hourly anomaly scan (T-3490), which "
            f"scores each kind of ledger event against its own trailing days; nothing named this signal.\n\n"
            f"Find what changed (a new feature, a loop, a refusal storm, a broken step retrying) and fix it, or say it "
            f"is expected and why: sampo anomalies shows the signal.")


def tick(p, now=None):
    """The hourly pass: None inside GAP_S of the last; else {found, captured, top}. The top deviation not yet filed
    today (and with none open for its kind) becomes one capture (RESEARCH, source discovered, trigger anomaly); at most
    DAY_CAP a day. A sensitive project is scanned and never filed. The state (at, filed {kind: day}, top) is written
    before the capture, so a capture that fails waits its gap."""
    now = time.time() if now is None else now
    st = _load(p)
    if st["at"] is not None and 0 <= now - st["at"] < GAP_S:
        return None
    day = _day(now)
    found = scan(p, now)
    filed = {k: d for k, d in st["filed"].items() if d == day}
    st = {"at": now, "filed": filed, "top": dict(found[0], day=day) if found else None}
    _save(p, st)
    try:  # T-13979: the payload numbers are for `sampo status` and `sampo anomalies`, never filed
        fields = scan_fields(p, now)
        if fields:
            st["field"] = dict(fields[0], day=day)
            _save(p, st)
    except (OSError, ValueError, TypeError):
        pass  # the event counts below are still filed
    got = {"found": found, "captured": [], "top": line(found[0]) if found else None}
    if c.read_meta(p).get("sensitive") or len(filed) >= DAY_CAP:
        return got
    from sampo import eco
    for a in found:
        if filed.get(a["kind"]) == day:
            continue
        b, new = eco.small_finding(p, f"CONTEXT: anomaly {a['kind']}, {day}", _text(a, day), TRIGGER)
        filed[a["kind"]] = day
        _save(p, st)
        if new:
            got["captured"].append(b.id)
        break
    return got


def status_line(p):
    """The line `sampo status` shows: today's top deviation as the last tick found it; None when it found none or its
    day is past (no scan here: the status reads the stored pass)."""
    st, today = _load(p), _day(time.time())
    for top, words in ((st["top"], line), (st["field"], field_line)):
        if top and top.get("day") == today:
            try:
                return f"Anomaly today: {words(top)} (sampo anomalies)"
            except (KeyError, TypeError, ValueError):
                continue
    return None
