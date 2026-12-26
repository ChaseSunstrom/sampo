"""T-1059: a self-change (fm rule add, fm evolve) is a pre-registered trial: the metric it should move and by when.
The digest grades a due trial on ledger event rates in equal windows before and after; one that didn't move the
metric is proposed for revert (never reverted unattended). T-2351: a task a trigger filed is a trial on that trigger's own
key (register_fix at fm task done), graded held, didn't hold (one FIX) or unmeasured on the key's sightings. A part that
shipped with a bar of its own (data/shipped-trials.json) is a trial too: enough good rows of its ledger event, or it goes."""
import datetime
import hashlib
import json
import math
import os

from sampo import core as c
from sampo import shape


def _path(p):
    return os.path.join(p.dir, "trials.json")


def load(p, strict=False):
    """strict: a writer's read. A missing file is empty; an unreadable or corrupt one raises, so a rewrite never drops
    the rows it could not read (T-10440)."""
    try:
        with open(_path(p), encoding="utf-8") as f:
            rows = json.load(f)
    except FileNotFoundError:
        return []
    except (OSError, ValueError):
        if strict:
            raise
        return []
    if not isinstance(rows, list):  # T-10440: valid JSON that is no list ({}, null) is as unreadable as torn JSON
        if strict:
            raise ValueError("trials file is not a list")
        return []
    return rows


def add(p, what, moves, by):
    """Record the trial; the metric is a ledger event kind in the plural (corrections -> correction)."""
    if int(by) < 1:
        from sampo import cli
        raise cli.UsageError("--by must be at least 1 day")
    rec = {"what": c.fit(what, 80), "moves": moves, "by": int(by), "at": c.now()}
    with c.lock(p.dir, timeout=2):
        c.write_atomic(_path(p), json.dumps(load(p, strict=True) + [rec]))
    return rec


MINED_BY = 30  # days a mined trial is graded over
MINED_METRIC = "card_requests"  # the ledger kind cardmine logs for each card request it files (card_request)


def add_mined(p, req):
    """T-10440: a card request cardmine filed is a pre-registered trial, tagged mined (unverified): the request's key
    names it, so a key already in trials.json files nothing (a rerun, a second pass). None when it was already filed."""
    key = req["key"]
    with c.lock(p.dir, timeout=2):
        rows = load(p, strict=True)  # T-10440: an unreadable trials file raises; it is never rewritten without its rows
        if any(isinstance(t, dict) and t.get("kind") == "mined" and t.get("key") == key for t in rows):
            return None
        title = shape.plain(req["title"])  # a request title is printed in the digest: no control characters
        rec = {"what": c.fit(f"mined (unverified): {title}", 80), "moves": MINED_METRIC, "by": MINED_BY,
               "at": c.now(), "kind": "mined", "key": key, "source": req["source"]}
        c.write_atomic(_path(p), json.dumps(rows + [rec]))
    return rec


# T-2351: triggers no failure signal fired for: a person or this session wrote them (user, discovered, self), Foreman's
# own trial verdict (trial: else a FIX would trial itself), or a listing that repeats each poll whether or not anything
# recurred (github issues still open, specs, sibling projects' sweeps)
NO_TRIAL = {"user", "discovered", "self", "trial", "cross-project", "github", "spec", "concern", "ci-red"}  # T-14578: a concern's FIX repeats its own key each time the concern is said again (no self-fix trial). T-5573: the sweep knows only job names, so a later red in the same jobs is not the same failure: its trial read as didn't hold
FIX_DUE = 14  # days after the fix lands that its key must stay gone
LIVE = 30  # days before the fix's first focus whose sightings show the key was live


def key_hash(key):
    """A trigger key's stable id: its sightings and its trial share it; the key's text (a URL, a signature) isn't kept."""
    return hashlib.sha1(key.encode("utf-8", "surrogateescape")).hexdigest()[:16]


def register_fix(p, b):
    """T-2351: the trial of a task a trigger filed (its brief carries trigger and trigger_key), once per task, due
    FIX_DUE days from now (its close: the work is on the main tree); None for a user-filed or already registered one."""
    k, trig = b.meta.get("trigger_key"), b.meta.get("trigger")
    if not k or not trig or trig in NO_TRIAL:
        return None
    focus = next((e.get("ts") for e in c.ledger_events(p, ("focus",), since=str(b.meta.get("created") or ""))
                  if e.get("task") == b.id), None)
    rec = {"what": f"Self-fix {b.id} ({c.fit(str(trig), 30)})", "kind": "self-fix", "task": b.id, "trigger": trig,
           "key": k, "at": c.now(), "by": FIX_DUE, "focus": focus or b.meta.get("created") or c.now()}
    with c.lock(p.dir, timeout=2):
        rows = load(p)
        if any(t.get("task") == b.id for t in rows if isinstance(t, dict)):
            return None
        c.write_atomic(_path(p), json.dumps(rows + [rec]))
    return rec


def _seen(p, key, since, until):
    return sum((e.get("data") or {}).get("key") == key and str(e.get("ts") or "") < until
               for e in c.ledger_events(p, ("trigger_seen",), since=since))


def _grade_fix(p, t, now, act=False):
    """held (the key was live before and gone since), didn't hold (seen again: one FIX, filed once), or unmeasured
    (seen only when it was filed: its absence proves nothing, so never held)."""
    # T-14657: an older trial can still be pending when its trigger becomes exempt.
    # A new saying of a concern is neither proof of failure nor a reason to file a FIX.
    if t.get("trigger") in NO_TRIAL:
        return "unmeasured", "unmeasured: this trigger is exempt from self-fix trials"
    fmt = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
    at, focus = _t(t["at"]), _t(t["focus"])
    due = at + datetime.timedelta(days=int(t["by"]))
    if now < due:
        return "pending", f"pending, {math.ceil((due - now).total_seconds() / 86400)} days left"
    before = _seen(p, t["key"], fmt(focus - datetime.timedelta(days=LIVE)), fmt(focus))
    after = _seen(p, t["key"], fmt(at), fmt(due))
    if after and act:  # the digest files it; fm trial and fm triggers only read
        from sampo import eco
        tid = t["task"]
        # T-14179: one open FIX per trigger key, not one per fix that failed on it (T-4607, T-4687 and T-4778 shared one)
        held = f"didn't hold: {t['key']}"
        b, new = eco.capture_once(p, f"Self-fix {tid} didn't hold: its trigger {t['trigger']} fired again\n"
                                  f"(the key was seen {before} times in the {LIVE} days before the fix and {after} times in "
                                  f"the {t['by']} days after it landed; to revert locally: git log --grep {tid} names its "
                                  f"commit, git revert it; or fix the cause again)", "FIX", "trial",
                                  key=held, open_only=True)
        if b is not None and not new and b.meta.get("capture_key") == key_hash("capture:" + held):  # not an unrelated join
            with c.lock(p.dir):
                b = c.find_brief(p, b.id)
                b.append_log(f"Self-fix {tid} didn't hold either: the same key, seen {after} times after it landed")
                c.save_brief(p, b)
    if after:
        return "didn't hold", f"didn't hold: its key was seen {before} times before the fix, {after} since"
    if before <= 1:
        return "unmeasured", "unmeasured: its key was seen only when it was filed, so its absence proves nothing"
    return "held", f"held: its key was seen {before} times before the fix, none in the {t['by']} days since"


def held_fixes(p):
    """{trigger: held self-fixes}, from the verdicts the digest stored (no regrading here), counted only once fm outcomes
    also shows the task survived (no revert, re-fix or user correction within its window): a signal Sampo didn't author."""
    held = [t for t in load(p) if isinstance(t, dict) and t.get("kind") == "self-fix"
            and t.get("verdict") == "held" and isinstance(t.get("trigger"), str) and t["trigger"] not in NO_TRIAL]
    if not held:
        return {}
    from sampo import outcomes
    outs, n = outcomes.outcomes(p), {}
    for t in held:
        o = outs.get(t.get("task")) or {}
        if o.get("survival") == "survived" and o.get("fate") == "held":
            n[t["trigger"]] = n.get(t["trigger"], 0) + 1
    return n


def _t(s):
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def grade(p, t, now=None, act=False):
    """(verdict, detail): pending, moved, or no movement. Lower is better; moved means at most half the before rate."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    if t.get("kind") == "self-fix":
        return _grade_fix(p, t, now, act)
    at, n = _t(t["at"]), t["by"]
    due = at + datetime.timedelta(days=n)
    if now < due:
        return "pending", f"pending, {math.ceil((due - now).total_seconds() / 86400)} days left"
    fmt = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")
    if t["moves"] == "brier":  # T-2337: a calibration bar moved; the metric is the Brier of bets stated before vs after
        from sampo import outcomes
        rows = outcomes.bar_rows(outcomes.scored(p))  # the survival-scored rows, the only ones that moved the bar
        b = outcomes.brier([r for r in rows if str(r["ts"]) < fmt(at)])
        a = outcomes.brier([r for r in rows if fmt(at) <= str(r["ts"]) < fmt(due)])
        if a is None and now < due + datetime.timedelta(days=outcomes.SURVIVE_DAYS):  # T-2610: reads wait for windows
            return "pending", (f"pending: the bets placed since the move score as their {outcomes.SURVIVE_DAYS}-day "
                               "windows end")
        if b is not None and a is not None and a < b:
            return "moved", f"moved (Brier {b:.2f} -> {a:.2f})"
        return "revert", "no movement: propose revert (Brier " + (f"{b:.2f} -> {a:.2f})" if None not in (a, b)
                                                                   else "no scored bets after the move)")
    kind = t["moves"][:-1] if t["moves"].endswith("s") else t["moves"]
    ts = [str(e.get("ts") or "") for e in c.ledger_events(p, (kind,), since=fmt(at - datetime.timedelta(days=n)))]
    before = sum(x < fmt(at) for x in ts) / n
    after = sum(fmt(at) <= x < fmt(due) for x in ts) / n
    rates = f"{t['moves']}/day {before:.1f} -> {after:.1f}"
    if before and after <= before / 2:
        return "moved", f"moved ({rates})"
    return "revert", f"no movement: propose revert ({rates})"


SHIPPED = os.path.join(c.PLUGIN_ROOT, "data", "shipped-trials.json")


def shipped(p):
    """The parts of Sampo that shipped with a bar written beforehand: [{id, what, by, event, good, need, of, undo}]. The first
    `of` rows of ledger event `event` since its start (_starts) count, and at least `need` of them must hold a true `good`; a row
    without that field was written by older code and counts as nothing. Optional: `only` {field: value} picks the event's rows,
    `everywhere` reads each project's ledger, and good "task done" asks the event's task once it is closed. Only in Sampo's own
    project; a missing or damaged table gives none."""
    if not os.path.isfile(os.path.join(p.root, "plugin", "lib", "sampo", "trials.py")):
        return []
    try:
        with open(SHIPPED, encoding="utf-8") as f:
            rows = json.load(f)
        return [r for r in rows if isinstance(r, dict)]
    except (OSError, ValueError, TypeError):
        return []


def _lane_copy():
    """Whether this code runs from a linked worktree, so it is not the merged version."""
    return bool(c.main_worktree(os.path.dirname(c.PLUGIN_ROOT)))


def _starts(p, act=False):
    """{id: when its rows start to count}. The first digest (act) of a merged version writes it, so what older code did never counts."""
    path = os.path.join(p.dir, "shipped-trials.start.json")

    def read():
        try:
            with open(path, encoding="utf-8") as f:
                got = json.load(f)
        except (OSError, ValueError):
            return {}
        return {k: v for k, v in got.items() if isinstance(v, str)} if isinstance(got, dict) else {}
    got = read()
    if act and any(t["id"] not in got for t in shipped(p)) and not _lane_copy():
        with c.lock(p.dir, timeout=2):
            got = {**{t["id"]: c.now() for t in shipped(p)}, **read()}
            c.write_atomic(path, json.dumps(got))
    return got


def _shipped_rows(p, t, start):
    """[whether good] for the rows that count, oldest first."""
    out, only = [], t.get("only") or {}
    for q in [x for x, _ in c.all_projects()] if t.get("everywhere") else [p]:
        for e in c.ledger_events(q, (t["event"],), since=start):
            data = e.get("data") or {}
            if any(data.get(k) != v for k, v in only.items()):
                continue
            good = data.get(t["good"])
            if t["good"] == "task done":
                b = c.find_brief(q, e.get("task"))
                if not b or b.status not in c.CLOSED:
                    continue
                good = b.status == "done"
            elif t["good"] not in data:
                continue
            out.append((str(e.get("ts") or ""), bool(good)))
    return [good for _, good in sorted(out, key=lambda x: x[0])][:t["of"]]


def grade_shipped(p, t, now=None, act=False):
    """(verdict, detail): pending, kept, take out (act: one FIX that says how) or unmeasured (its days are over, too few rows)."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    start = _starts(p, act).get(t["id"])
    if not start:
        return "pending", "pending: it counts from the first digest of the merged version"
    left = math.ceil((_t(start) + datetime.timedelta(days=t["by"]) - now).total_seconds() / 86400)
    rows = _shipped_rows(p, t, start)
    good = sum(rows)
    seen = f"{good} of {len(rows)} good, bar {t['need']} of {t['of']}"
    if len(rows) < t["of"]:
        return ("pending", f"pending, {left} days left ({seen})") if left > 0 else \
            ("unmeasured", f"unmeasured: only {len(rows)} of {t['of']} rows in {t['by']} days ({seen})")
    if good >= t["need"]:
        return "kept", f"kept ({seen})"
    if act:
        from sampo import eco
        eco.capture_once(p, f"Take out: {t['what']}\n(it missed the bar set before it shipped: {seen}; {t['undo']})", "FIX", "trial",
                         key=f"shipped trial: {t['what']}")
    return "take out", f"take out ({seen}): {t['undo']}"


def cmd_trial(args):
    from sampo import cli
    p = cli.resolve(args)
    cli.out(args, load(p) + shipped(p), "\n".join(lines(p)) or "No trials: fm rule add X --moves corrections --by 30")


def lines(p, act=False):
    """The digest's trial rows: the last 8, plus every self-fix not yet settled. act (the digest): file a didn't-hold FIX
    and store a self-fix's final verdict, so it is graded once and fm triggers reads it without regrading."""
    trials = load(p)
    shown = [t for i, t in enumerate(trials) if i >= len(trials) - 8 or (isinstance(t, dict) and t.get("kind") ==
                                                                          "self-fix" and not t.get("verdict"))]
    rows, settled = [], {}
    for t in shown:
        try:
            if t.get("verdict"):
                rows.append(f"- {t['what']}: {t.get('detail') or t['verdict']}")
                continue
            v, detail = grade(p, t, act=act)
            rows.append(f"- {t['what']}: {detail}")
            if act and t.get("kind") == "self-fix" and v in ("held", "didn't hold", "unmeasured"):
                settled[t["task"]] = (v, detail)
        except Exception:  # a malformed record, a lock or a ledger error must never crash the digest
            pass
    for t in shipped(p):
        try:
            rows.append(f"- {t['what']}: {grade_shipped(p, t, act=act)[1]}")
        except Exception:  # as above
            pass
    if settled:
        try:
            with c.lock(p.dir, timeout=2):
                cur = load(p)
                for t in cur:
                    if isinstance(t, dict) and t.get("task") in settled:
                        t["verdict"], t["detail"] = settled[t["task"]]
                c.write_atomic(_path(p), json.dumps(cur))
        except Exception:
            pass  # graded again next digest
    return ["Trials (self-changes):"] + rows if rows else []
