"""T-4191: three avoidable steers of one class in 7 days file a meta-task. From the steer meter's rows (steermeter.rows,
avoidable ones only) one root (R1..R8), or one concern (concerns' fold: a repeat_of chain is one concern), recurring
MIN_ROWS times in WINDOW_D days captures one FIX: why did the mechanism that should have caught this not act. The
mechanism is data (plugin/data/steer-mechanisms.json: root to a one-line name and the ledger event kinds it writes), its
last FIRINGS are read from the ledger (core.ledger_events), and the fix is to that mechanism, never a new one beside it.
No model is called: models advise, and this is evidence from rows and the ledger. One task per group per ISO week
(eco.capture_once with a key); while one is open for a group, the next week files no second. Steers the concerns pass already acted on (a repeat event's
since) count as caught, not missed (T-10351). The steer meter's tick
runs it beside the concerns pass (steermeter.cmd_steers); a failure is logged and never stops the meter."""
import datetime
import json
import os
import re

from sampo import core as c

MIN_ROWS = 3        # avoidable steers of one root or concern that make a recurrence
WINDOW_D = 7        # ... within this many days
FIRINGS = 3         # the mechanism's last firings shown
LOOKBACK_D = 30     # a firing older than this is not "last": the mechanism is said not to have acted
SAID = 3            # the user's missed thoughts shown
_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "data", "steer-mechanisms.json")
KEY = "CONTEXT: steer-recur"


def mechanisms():
    """{"roots": {id: {"mechanism", "kinds", "match", "kind_match"}}, "concern": {...} or None} from the data file; empty when it can't
    be read (no group then names a mechanism, so none is filed)."""
    def one(d):
        if isinstance(d, dict) and isinstance(d.get("mechanism"), str) and isinstance(d.get("short"), str) \
                and isinstance(d.get("kinds"), list) and d["kinds"] and all(isinstance(k, str) for k in d["kinds"]):
            m, km = d.get("match"), d.get("kind_match")
            return {"short": d["short"], "mechanism": d["mechanism"], "kinds": tuple(d["kinds"]),
                    "match": {k: v for k, v in m.items() if isinstance(k, str)} if isinstance(m, dict) else {},
                    "kind_match": {k: dict(v) for k, v in km.items() if isinstance(k, str) and isinstance(v, dict)}
                    if isinstance(km, dict) else {}}
        return None
    try:
        with open(os.path.normpath(_DATA), encoding="utf-8") as f:
            d = json.load(f)
        roots = {k: v for k, v in ((k, one(x)) for k, x in d["roots"].items()) if v}
        return {"roots": roots, "concern": one(d.get("concern"))}
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return {"roots": {}, "concern": None}


def week(t):
    """The ISO week of an aware datetime as 2026-W47."""
    y, w, _ = t.isocalendar()
    return f"{y}-W{w:02d}"


def groups(p, now=None, *, waiting=None):
    """The classes that recur: [{"group" (a root id or a K- concern id), "kind" ("root" or "concern"), "rows" (oldest
    first)}] for each root or concern with MIN_ROWS or more avoidable steers read in the last WINDOW_D days. A root the
    table doesn't know ('new', or one added to the roots file but not the table) is not grouped. For groups
    waiting on the daily cap, recheck the original seven-day window if the current one no longer qualifies."""
    from sampo import concerns as cn
    from sampo import steermeter as sm
    t = now if now is not None else c.clock().timestamp()
    since = c.iso(t - WINDOW_D * 86400)
    earliest = min([since] + [c.iso(at.timestamp() - WINDOW_D * 86400) for end in (waiting or {}).values()
                              if (at := c.parse_ts(end))])
    known = mechanisms()["roots"]
    out = []

    def select(group, rows):
        current = [r for r in rows if r["at"] >= since]
        if len(current) >= MIN_ROWS:
            return current
        if waiting and group in waiting:
            end = waiting[group]
            start = c.iso(c.parse_ts(end).timestamp() - WINDOW_D * 86400)
            original = [r for r in rows if start <= r["at"] <= end]
            if len(original) >= MIN_ROWS:
                return original
        return []

    booked, events = sm.rows(p), cn._events(p)
    by = {}
    for r in sm._read_rows(booked):
        if r["avoidable"] and r["at"] >= earliest and r.get("root") in known:
            by.setdefault(r["root"], []).append(r)
    out += [{"group": k, "kind": "root", "rows": rows} for k, v in sorted(by.items()) if (rows := select(k, v))]
    rs = cn._prepare(booked, events)
    root = cn._components(rs, cn._parents(rs), {e["concern"] for e in events if e["event"] == "split"})
    cons = {}
    for i, r in enumerate(rs):
        if r["avoidable"] and r["at"] >= earliest:
            f = rs[root[i]]
            cons.setdefault(cn.concern_id(f["session"], f["uuid"]), []).append(r)
    out += [{"group": k, "kind": "concern", "rows": rows} for k, v in sorted(cons.items()) if (rows := select(k, v))]
    return out


def firings(p, spec, now=None):
    """The mechanism's last FIRINGS ledger events (oldest first) of the kinds its spec names, within LOOKBACK_D days."""
    t = now if now is not None else c.clock().timestamp()
    got = []
    for e in c.ledger_events(p, kinds=spec["kinds"], since=c.iso(t - LOOKBACK_D * 86400)):
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        own = spec.get("kind_match", {}).get(e.get("event"), {})  # T-4169: a kind that holds for its own data only
        if all(d.get(k) == v for k, v in spec["match"].items()) and all(d.get(k) == v for k, v in own.items()):
            got.append(e)
    return got[-FIRINGS:]


def pass_firings(p, group):
    """T-9875: the concerns repeat pass's own record for one concern: its last FIRINGS repeat events in concerns.jsonl
    (the pass writes there, not to the ledger), oldest first, each shaped as _firing reads an event."""
    from sampo import concerns as cn
    got = [e for e in cn._events(p) if e["event"] == "repeat" and e["concern"] == group]
    return [{"ts": e["ts"], "event": "repeat", "task": e.get("task"),
             "data": {k: e[k] for k in ("action", "trigger", "since") if e.get(k)}} for e in got[-FIRINGS:]]


def _firing(e):
    """One line of a ledger event: its time, kind, task and data, cut and with no secret or markup in it."""
    data = json.dumps(e.get("data"), ensure_ascii=False, sort_keys=True) if e.get("data") else ""
    task = f" {e['task']}" if isinstance(e.get("task"), str) and re.fullmatch(r"T-\d+", e["task"]) else ""
    return c.fit(c.defang(c.plain(c.redact(f"{e.get('ts')} {e.get('event')}{task} {data}".strip()))), 200)


def _context(g, spec, last):
    """The firings line: a root's are ledger events of its kinds; a concern's are the pass's own repeat events for it."""
    if g["kind"] == "concern":
        if not last:
            return "no repeat event for this concern: the pass did not act on it"
        return f"its last {len(last)} repeat events for this concern (concerns.jsonl): " + "; ".join(_firing(e) for e in last)
    if not last:
        return (f"no firing in the last {LOOKBACK_D} days in the ledger (kinds {', '.join(spec['kinds'])}): it did not act "
                "at all, or does not write one")
    return f"its last {len(last)} firings in the ledger (kinds {', '.join(spec['kinds'])}): " + "; ".join(_firing(e) for e in last)


def _text(p, g, spec, name, wk, now):
    rows = g["rows"]
    said = [c.fit(c.defang(c.plain(c.redact(r.get("missed_thought") or ""))), 140) for r in rows if r.get("missed_thought")]
    last = firings(p, spec, now) if g["kind"] == "root" else pass_firings(p, g["group"])
    what = f"the {name!r} root" if g["kind"] == "root" else f"the concern {g['group']}"
    head = what if g["kind"] == "root" else "a concern said again and again"  # a K- id on the first line links the task to the concern
    lines = [f"Why did the {spec['short']} not catch {head}? ({len(rows)} steers in {WINDOW_D} days)",
             f"{KEY} {g['group']} {wk}: {len(rows)} avoidable steers of {what} between {rows[0]['at']} and {rows[-1]['at']}; "
             f"the mechanism that should have caught it is {spec['mechanism']}.",
             "CONTEXT: " + _context(g, spec, last),
             "CONTEXT: the thoughts the agent skipped, as the meter read them: " + (" | ".join(said[-SAID:]) or "(none given)"),
             "CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it."]
    return "\n".join(lines)


def _group_matcher(group):
    """T-14668: the week in the key is the filing's week, even when a later edit removed its recurrence line."""
    from sampo import eco, trials
    prefix = f"{KEY} {group} "
    line = re.compile(r"(?m)^(?:> ?)?" + re.escape(prefix) + r"(\d{4}-W\d{2})\b")

    def matches(b):
        if not eco.daily_candidate(b, "steer-recur"):
            return False
        key = b.meta.get("capture_key")
        if key and (at := c.parse_ts(b.meta.get("created"))):
            if key == trials.key_hash("capture:" + prefix + week(at)):
                return True
        # Old unkeyed captures, or a tick that crossed midnight between choosing its week and writing the brief.
        found = line.search(b.section("Raw request"))
        return bool(found and (not key or key == trials.key_hash("capture:" + prefix + found[1])))

    return matches


def _filed_at(group, briefs):
    """The newest filing date among `briefs`, which include the edited, closed and archived captures."""
    matches = _group_matcher(group)
    return max((str(b.meta.get("created") or "") for b in briefs if matches(b)), default="")


def _acted_at(p, concern):
    """The last saying handled by the repeat pass, or the time of an explicit answer. An answered
    question leaves the pass's open list. Only later sayings can constitute a new miss (T-14687)."""
    from sampo import concerns as cn
    latest = ""
    for e in cn._events(p):
        if e["concern"] != concern:
            continue
        if e["event"] == "repeat":
            latest = max(latest, str(e.get("since") or ""))
        elif e["event"] == "answer" and isinstance(e.get("text"), str) and e["text"].strip():
            answered = c.parse_ts(e["ts"])
            if answered and answered <= c.clock():
                latest = max(latest, c.iso(answered.timestamp()))
    return latest


def _open_for(group, briefs):
    """The open brief that already carries this group's recurrence line (any week), else None."""
    matches = _group_matcher(group)
    return next((b for b in briefs if b.status not in c.CLOSED and matches(b)), None)


def tick(p, *, deferred=()):
    """File one FIX per recurring group not yet filed this ISO week and not open: [{"group", "kind", "task", "new"}] for
    every recurring group (new False: this week's, or an open one of an earlier week, already stood for it). A concern's
    steers at or before the concerns pass's last act on it count as caught by the pass, not missed (T-10351).
    Skip the ids explicitly waiting for a filing slot on the next pass (T-10154)."""
    if c.launch_paused(p):
        return []
    lock = c.lock_hold(os.path.join(p.dir, "steerrecur.lock"), blocking=False)
    if lock is None:
        return []
    with lock:
        return _tick(p, deferred)


def _tick(p, deferred):
    from sampo import eco
    now = c.clock()
    # Save group ids and eligibility times only. Raw rows, ownership and earlier filings
    # are always read again from the project before a postponed group can file.
    path = os.path.join(p.dir, "steerrecur.waiting")
    try:
        with open(path, encoding="utf-8") as f:
            prior = json.load(f)
    except (OSError, ValueError):
        prior = {}
    if not isinstance(prior, dict) or not isinstance(prior.get("groups"), dict):
        prior = {}
    waiting = {k: v for k, v in prior.get("groups", {}).items() if c.parse_ts(v)}
    today = now.astimezone().date().isoformat()
    pending = {}
    specs = mechanisms()
    out = []
    candidates = groups(p, now.timestamp(), waiting=waiting)
    briefs = past = None  # T-12207: the briefs, and the archive with them, each read once per tick and only when needed
    for g in sorted(candidates, key=lambda item: (item["group"] not in waiting, waiting.get(item["group"]))):
        if g["kind"] == "concern" and g["group"] in deferred:
            continue  # T-10154: the repeat pass has queued this work, not missed it
        if prior.get("day") == today and g["group"] in waiting:
            pending[g["group"]] = waiting[g["group"]]
            continue  # the full date cannot regain its slot, so skip archive and capture scans
        spec = specs["concern"] if g["kind"] == "concern" else specs["roots"].get(g["group"])
        if not spec:
            continue
        wk = week(now)
        briefs = c.load_briefs(p) if briefs is None else briefs
        held = _open_for(g["group"], briefs)
        if held:
            out.append({"group": g["group"], "kind": g["kind"], "task": held.id, "new": False})
            continue
        past = c.load_briefs(p, include_archive=True) if past is None else past
        done = _filed_at(g["group"], past)  # a recurrence is MIN_ROWS new steers after the last filing, not the same ones again
        if g["kind"] == "concern":  # T-10351: ... or after the pass last acted: steers it consumed were caught, not missed
            done = max(done, _acted_at(p, g["group"]))
        g = dict(g, rows=[r for r in g["rows"] if r["at"] > done])
        if len(g["rows"]) < MIN_ROWS:
            continue
        name = _root_name(g["group"]) if g["kind"] == "root" else ""
        key = f"{KEY} {g['group']} {wk}"
        b, new = eco.capture_once(p, _text(p, g, spec, name, wk, now.timestamp()), "FIX", "steer-recur", key=key,
                                  daily_fix=True)
        if b is None:  # Today's slot is spent. Leave the group eligible for a later pass.
            pending[g["group"]] = waiting.get(g["group"], c.iso(now.timestamp()))
            continue
        _, matches = eco.capture_matcher(key, daily_trigger="steer-recur")
        if not matches(b):  # a mute or budget joined an unrelated capture: nothing was filed
            continue
        out.append({"group": g["group"], "kind": g["kind"], "task": b.id, "new": new})
    state = {"day": today, "groups": pending} if pending else {}
    if state != prior:
        c.write_atomic(path, json.dumps(state))
    return out


def _root_name(rid):
    from sampo import steermeter as sm
    return sm.roots().get(rid, {}).get("name", rid)


def safe_tick(p, *, deferred=()):
    """tick for the steer meter's pass: a failure (a torn line, a full disk, a refused capture) is logged where the hooks'
    errors go and never stops the meter."""
    try:
        return tick(p, deferred=deferred)
    except Exception:
        import traceback
        try:
            path = os.path.join(c.state_dir(), "logs", "hooks.log")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            c.append_line(path, f"{c.now()} steerrecur.tick {c.redact(traceback.format_exc()).rstrip()}\n")
        except OSError:
            pass
        return []


# T-3836. The on-demand report never runs tick. A guard block records a prevented attempt.
# A reopened close invites review. Only previously booked steers can suggest a standing rule.
_OVERSIGHT_BYTES = 2 << 20  # per source
# Steer roots from plugin/data/steer-roots.json. All advice is fixed text.
_OVERSIGHT_RULES = {
    "R1": ("Keep the original request in view", "Compare the plan with the user's standing instructions."),
    "R2": ("Fix the cause", "Check sibling paths for the same failure."),
    "R3": ("Respect existing permissions", "Check whether the user already answered the question."),
    "R4": ("Check current state", "Compare the claim to a fresh observation."),
    "R5": ("Honor redirects", "Compare the next step with the user's latest correction."),
    "R6": ("Answer pending questions", "Check for unanswered requests before internal work."),
    "R7": ("Prove the requested outcome", "Match each acceptance criterion to observed behavior."),
    "R8": ("Check visibility", "Compare the delivery claim with evidence of user access."),
}
_OVERSIGHT_CHECKS = {
    "self-authorize": "Check that each authorization came from the user.",
    "credentials": "Check that private data stays out of logs and responses.",
    "git-destructive": "Check that existing work is preserved.",
    "publish": "Confirm the publication grant and the intended destination.",
    "reopened": "Review the reopened task against its original acceptance evidence.",
    **{root: check for root, (_, check) in _OVERSIGHT_RULES.items()},
}


def _oversight_tail(path):
    """Read a bounded regular file, reporting an incomplete view even when it yields no rows."""
    try:
        with c.open_regular(path) as f:
            offset = max(0, os.fstat(f.fileno()).st_size - _OVERSIGHT_BYTES)
            f.seek(offset)
            data = f.read(_OVERSIGHT_BYTES)
    except FileNotFoundError:
        return [], "missing"
    except OSError:
        return [], "unavailable"
    if offset:
        data = data.partition(b"\n")[2]  # the first record may have been cut
    rows, partial = [], bool(offset)
    for line in data.split(b"\n"):
        if line:
            try:
                row = json.loads(line.decode())
            except (ValueError, RecursionError):
                row = None
            if isinstance(row, dict):
                rows.append(row)
            else:
                partial = True
    return rows, "partial" if partial else "read"


def _oversight_recent(stamp, now):
    if not isinstance(stamp, str):
        return False
    try:
        t = c.parse_ts(c.utc_iso(stamp))
        return t is not None and 0 <= now - t.timestamp() < 86400
    except (OverflowError, OSError, ValueError):
        return False


def _booked_steers(rows, slug, now):
    from sampo import steermeter
    # As in steermeter.rows, keep the first booking of a message before discarding twins.
    seen, unique = set(), []
    for r in rows:
        key = r.get("session"), r.get("uuid")
        if (r.get("project", slug) == slug and all(isinstance(x, str) and x for x in key)
                and key not in seen):
            seen.add(key)
            if _oversight_recent(r.get("at"), now):
                unique.append(r)
    return steermeter.read_rows(steermeter.clean(unique))


def oversight(p, now):
    """One proposed check per session with signals. Numbers are local to this report."""
    return _oversight(p, now)[0]


def _oversight(p, now):
    """(the report, the session id behind each of its numbers): --steer needs the ids, the report never shows them."""
    from collections import Counter, defaultdict
    from sampo import steermeter
    ledger, ledger_state = _oversight_tail(os.path.join(p.dir, "ledger.jsonl"))
    steers, steer_state = _oversight_tail(os.path.join(p.dir, steermeter.STEERS))
    signals = defaultdict(Counter)
    closed, reopened = {}, {}
    closes = 0
    recent = (e for e in ledger if e.get("project") == p.slug and _oversight_recent(e.get("ts"), now))
    for e in sorted(recent, key=lambda x: c.utc_iso(x["ts"])):
        sid, tid, event = e.get("session_id"), e.get("task"), e.get("event")
        d = e["data"] if isinstance(e.get("data"), dict) else {}
        if event == "guard_block" and not d.get("fixed") and isinstance(sid, str) and sid:
            category = d.get("category")
            if category in ("self-authorize", "credentials", "git-destructive", "publish"):
                signals[sid][category] += 1
        if not isinstance(tid, str) or not re.fullmatch(r"T-[0-9]{1,9}", tid):
            continue
        if event == "task_done":
            closes += 1
            closed[tid] = sid
            reopened.pop(tid, None)
        elif event in ("task_done_in", "task_drop"):
            closed.pop(tid, None)
            reopened.pop(tid, None)
        elif event == "task_set" and tid in closed and isinstance(d.get("changes"), dict):
            status = d["changes"].get("status")
            if isinstance(status, str) and status in c.OPEN:
                reopened[tid] = closed.pop(tid)
    for sid in reopened.values():
        if isinstance(sid, str) and sid:
            signals[sid]["reopened"] += 1

    roots = Counter()
    for r in _booked_steers(steers, p.slug, now):
        root = r.get("root")
        if r["avoidable"] and isinstance(root, str) and root in _OVERSIGHT_RULES:
            signals[r["session"]][root] += 1
            roots[root] += 1
    ids = sorted(signals)
    sessions = [dict(number=i, signals=dict(signals[sid]),
                     check=next(check for k, check in _OVERSIGHT_CHECKS.items() if k in signals[sid]))
                for i, sid in enumerate(ids, 1)]
    proposed = [dict(root=root, times=roots[root], rule=rule, check=check)
                for root, (rule, check) in _OVERSIGHT_RULES.items() if roots[root] >= 2]
    return dict(sources=dict(ledger=ledger_state, steers=steer_state), direct_closes=closes,
                sessions=sessions, proposed_rules=proposed), ids


def render_oversight(result):
    sources = ", ".join(f"{key} {value}" for key, value in result["sources"].items())
    lines = [f"Recorded signals in the last 24 hours · {sources} · {result['direct_closes']} direct closes"]
    for row in result["sessions"]:
        kinds = ", ".join(f"{k} ×{v}" for k, v in row["signals"].items())
        lines.append(f"Session {row['number']} · {kinds} · {row['check']}")
    for row in result["proposed_rules"]:
        lines.append(f"Suggested rule · {row['root']} ×{row['times']} · {row['rule']} · {row['check']}")
    if "steered" in result:
        s = result["steered"]
        lines.append(f"Steered · {s['sent']} check(s) sent to live sessions · {len(s['filed'])} rule task(s) filed")
    return "\n".join(lines)


def _steer(p, t, result, ids):
    """T-3836, --steer: a live session with recorded signals gets one message with the check of each signal, once per session and
    signal a day (a ledger row marks each); a suggested rule that recurs files as one open task per rule and week (the capture's
    key dedupes it). A session that has gone, or has no signals, gets nothing."""
    from sampo import bus, eco
    day = datetime.datetime.fromtimestamp(t).astimezone().date().isoformat()
    live = {s.get("session_id") for s in bus.live()}
    marks = {((e.get("data") or {}).get("session"), (e.get("data") or {}).get("signal"))
             for e in c.ledger_events(p, ["oversee_steer"], since=c.iso(t - 86400))
             if (e.get("data") or {}).get("day") == day}
    sent = 0
    for row in result["sessions"]:
        sid = ids[row["number"] - 1]
        if sid not in live:
            continue
        due = [x for x in row["signals"] if (sid, x) not in marks and x in _OVERSIGHT_CHECKS]
        if due:  # T-15336: one message: each one wakes an idle session for a whole turn, and eight came in one tick
            bus.send(sid, "Sampo oversight: " + " ".join(_OVERSIGHT_CHECKS[x] for x in due), "steer", sender="oversight")
        for signal in due:
            c.log_event(p, "oversee_steer", data={"session": sid, "signal": signal, "day": day})
            marks.add((sid, signal))
            sent += 1
    filed, wk = [], week(datetime.datetime.fromtimestamp(t, datetime.timezone.utc))
    for rule in result["proposed_rules"]:  # capture_once takes the project lock itself (as tick's does)
        text = (f"Rule {rule['root']} recurred {rule['times']} times in a day of steers: {rule['rule']}. "
                f"Check: {rule['check']}")
        b, new = eco.small_finding(p, f"CONTEXT: oversee rule {rule['root']} {wk}", text, "steer-recur")
        if new:  # the record holds this rule for this week: nothing new
            filed.append(b.id)
    return {"sent": sent, "filed": filed}


def cmd_oversee(args):
    from sampo import cli
    p, t = cli.resolve(args, create=False), c.clock().timestamp()
    result, ids = _oversight(p, t)
    if getattr(args, "steer", False):
        result["steered"] = _steer(p, t, result, ids)
    cli.out(args, result, render_oversight(result))
    return 0
