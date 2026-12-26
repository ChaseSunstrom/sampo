"""T-10629: every escape gets an automatic why-not-caught and one fix per class of gap. An escape is a train that left a lane
out (lane_train_shape_cull, lane_train_shape_all_red), a post-merge verify that went red (pm_done, outcome exception), a merge
that was reverted (lane_revert_conflict) or a FIX or SECURITY that names a finished task (escape). For each red class the pass
compares what caught it with what the lane's own task ran (the commands on its evidence rows) and names the gap by the rules
of plugin/data/escape-gaps.json: criterion-missed-class (no command ran the red module), gate-narrower-than-train (the module
ran under -k that leaves the class out), affected-missed-text-sweep (only --affected ran, and the red module is a text sweep
it never selects), rule-in-test-message-only and stale-hand-typed-list (named by the class's name alone: a ledger row cannot
show them), unclassified (nothing matches; never dropped). It files ONE FIX per gap class, never per lane: eco.capture_once
with a key per class and ISO week, none while one is open for the class, and a class refiles only on escapes newer than its last
filing. Reads ledger rows and briefs only, no process, no model (models advise, and this is evidence). User steers stay with
steerrecur (T-4191). The steer meter's tick runs it beside that pass (steermeter.cmd_steers); a failure is logged and never
stops the meter."""
import json
import os
import re
import shlex

from sampo import core as c

LOOKBACK_D = None   # T-13312: an escape row of any age in the ledger is read (None: the whole window); a week missed most of the reds
SAMPLE = 5          # escapes named in a task's text
NAMED = 6           # lanes and classes named in a task's text
KEY = "CONTEXT: escape-gap"
KINDS = ("lane_train_shape_cull", "lane_train_shape_all_red", "pm_done", "lane_revert_conflict", "escape", "lane_train_red")
WHY_CAP = 300       # lanes.pm_set cuts a pm_done why here: the last class of a full one may be cut
_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "data", "escape-gaps.json")
_NAME = re.compile(r"(?<![\w.])test_[A-Za-z0-9_]+(?:\.[A-Za-z_][A-Za-z0-9_]*)*")
_LABEL = {"lane_train_shape_cull": "shape cull", "lane_train_shape_all_red": "shape red in every tree",
          "pm_done": "post-merge red", "lane_revert_conflict": "reverted merge", "escape": "FIX of a finished task"}


def _table():
    """{"classes": {gap: {"short", "rule", "check", "patterns"}}, "sweep": {module}} from the data file, in its order; empty
    when it can't be read (no gap is named then, so none is filed)."""
    try:
        with open(os.path.normpath(_DATA), encoding="utf-8") as f:
            d = json.load(f)
        classes = {}
        for k, v in d["classes"].items():
            if isinstance(v, dict) and all(isinstance(v.get(x), str) and v[x] for x in ("short", "rule", "check")):
                pats = []
                for s in (v.get("match") or {}).get("class_patterns") or []:
                    try:
                        pats.append(re.compile(s))
                    except (re.error, TypeError):
                        pass
                classes[k] = {"short": v["short"], "rule": v["rule"], "check": v["check"], "patterns": pats}
        sweep = {m for m in d.get("text_sweep_modules", []) if isinstance(m, str)}
        return {"classes": classes, "sweep": sweep}
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return {"classes": {}, "sweep": set()}


def gap_classes():
    """{gap id: {"short", "rule", "check", "patterns"}} in the data file's order."""
    return _table()["classes"]


def rule_of(red, table=None):
    """T-10636: the id of the gap class whose name pattern matches the red class `red`, else 'unclassified' (T-13312: a red
    no pattern names is kept under its name, not dropped). The name patterns only: no brief or command is read, so a train
    can stamp it on a red event as the event is written."""
    t = table or _table()
    return next((gap for gap, d in t["classes"].items() if any(x.search(red) for x in d["patterns"])), "unclassified")


def week(t):
    """The ISO week of an aware datetime as 2026-W49."""
    y, w, _ = t.isocalendar()
    return f"{y}-W{w:02d}"


def _mod(k):
    """A red name's module: the part before its class (mod.Class.test, pkg.mod.Class), else its last part (mod)."""
    parts = k.split(".")
    return parts[max(next((n for n, x in enumerate(parts) if x[:1].isupper()), len(parts)) - 1, 0)]


def _rest(k):
    """The class and test of a red name after its module ('' for a module alone)."""
    parts = k.split(".")
    mod = _mod(k)
    return ".".join(parts[parts.index(mod) + 1:]) if mod in parts else ""


def _named(text):
    """The test names a free text holds (a why, a title), once each, in order."""
    return list(dict.fromkeys(x for x in _NAME.findall(text or "") if len(x) <= 200))


def _listed(v):
    """The names of a structured field: a list, or the train's ', '-joined string."""
    items = v if isinstance(v, list) else re.split(r"[,\s]+", v) if isinstance(v, str) else []
    return list(dict.fromkeys(x for x in items if isinstance(x, str) and re.fullmatch(r"[\w.\-]{1,200}", x)))


def _cmds(b):
    """The commands on a brief's evidence rows (what its builder and its accept ran), in order."""
    return [l.split("`")[1] for l in b.evidence() if l.count("`") >= 2]


def _ran(cmd, mod):
    return bool(re.search(r"(?<![\w-])" + re.escape(mod) + r"(?![\w-])", cmd))


def _ks(cmd):
    """The -k expressions of a command."""
    try:
        toks = shlex.split(cmd)
    except ValueError:
        toks = cmd.split()
    out = []
    for i, t in enumerate(toks):
        if t == "-k" and i + 1 < len(toks):
            out.append(toks[i + 1])
        elif t.startswith("-k="):
            out.append(t[3:])
    return out


def _narrow(cmd, rest):
    """The command selects with -k and no -k names the red class or test: the module ran, the class did not."""
    ks = _ks(cmd)
    if not ks:
        return False
    pieces = [x.lower() for x in rest.split(".") if x]
    return not any(x in k.lower() for k in ks for x in pieces)


def classify(red, cmds, table=None):
    """The gap that let the red class `red` through a task that ran `cmds` (None: no task to read): the first of the data
    file's name patterns that matches the class, else what the commands show, else unclassified."""
    t = table or _table()
    for gap, d in t["classes"].items():
        if any(x.search(red) for x in d["patterns"]):
            return gap
    if cmds is None:
        return "unclassified"
    mod, rest = _mod(red), _rest(red)
    ran = [x for x in cmds if _ran(x, mod)]
    if not ran:
        return "affected-missed-text-sweep" if mod in t["sweep"] and any("--affected" in x for x in cmds) \
            else "criterion-missed-class"
    return "gate-narrower-than-train" if all(_narrow(x, rest) for x in ran) else "unclassified"


def _red_rows(p, since):
    """[{"kind", "task", "class", "at"}] for every red class of every escape row since `since`, oldest first."""
    evs = c.ledger_events(p, kinds=KINDS, since=since)
    blamed = {}  # lane -> [(at, classes)] the shape bisection's own per-lane rows, the cull's per-lane classes
    for e in evs:
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if e.get("event") == "lane_train_red" and d.get("cmd") == "repo-shape" and d.get("blamed") == "shape bisection" \
                and isinstance(e.get("task"), str):
            blamed.setdefault(e["task"], []).append((str(e.get("ts") or ""), _listed(d.get("failing"))))
    out = []
    for e in evs:
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        kind, at, task = e.get("event"), str(e.get("ts") or ""), e.get("task") if isinstance(e.get("task"), str) else None
        row = lambda cls, t=task: {"kind": kind, "task": t, "class": cls, "at": at}  # noqa: E731
        if kind == "lane_train_shape_cull":
            every = _listed(d.get("classes"))
            for lane in _listed(d.get("parked")):
                mine = [x for x in blamed.get(lane, []) if x[0] <= at]
                out += [row(k, lane) for k in (max(mine)[1] if mine and max(mine)[1] else every)]
        elif kind == "lane_train_shape_all_red":
            out += [row(k, None) for k in _listed(d.get("class"))]
        elif kind == "pm_done" and d.get("outcome") == "exception" and str(d.get("why") or "").startswith("the full suite is red"):
            why = str(d.get("why"))
            names = _named(why)
            if len(why) >= WHY_CAP and names:  # the cut why: its last name may be a piece of one
                names = names[:-1]
            out += [row(k) for k in names]
        elif kind == "lane_revert_conflict":
            out += [row(k) for k in _listed(d.get("classes"))]
        elif kind == "escape":
            out += [row(k) for k in _named(str(d.get("title") or ""))]
    return out


def escapes(p, now=None):
    """The red classes of the escapes in the ledger (the last LOOKBACK_D days when it is set; T-13312: the whole window
    otherwise), each named for its gap: [{"kind", "task", "class", "at", "gap"}], one per task and class (the newest), oldest
    first. Ledger rows and briefs only."""
    t = now if now is not None else c.clock().timestamp()
    rows = _red_rows(p, c.iso(t - LOOKBACK_D * 86400) if LOOKBACK_D else "")
    if not rows:
        return []
    want = {r["task"] for r in rows if r["task"]}
    briefs = {b.id: b for b in c.load_briefs(p) if b.id in want}
    if want - set(briefs):  # an escape may surface after the archive
        briefs.update({b.id: b for b in c.load_briefs(p, include_archive=True) if b.id in want})
    cmds = {i: _cmds(b) for i, b in briefs.items()}
    table = _table()
    newest = {}
    for r in rows:
        newest[(r["task"], r["class"])] = r  # rows are oldest first
    return sorted(({**r, "gap": classify(r["class"], cmds.get(r["task"]) if r["task"] else None, table)}
                   for r in newest.values()), key=lambda r: (r["at"], r["class"]))


def groups(p, now=None):
    """{gap: [escape rows]} in the data file's order, then any other."""
    got = {}
    for r in escapes(p, now):
        got.setdefault(r["gap"], []).append(r)
    order = list(gap_classes())
    return {k: got[k] for k in sorted(got, key=lambda k: order.index(k) if k in order else len(order))}


def _filings(p, gaps):
    """One tick's open owners and filing dates. Skip the archive if every gap already has an owner."""
    held, latest = {}, {}
    if not gaps:
        return held, latest
    from sampo import eco, trials
    line = re.compile(r"(?m)^(?:> ?)?" + re.escape(KEY) + r" (\S+) (\d{4}-W\d{2})\b")
    by_week = {}

    def owns(b):
        # Most briefs belong to other triggers. Never load their bodies or mistake a quotation for a filing.
        if not eco.daily_candidate(b, "escape-gap"):
            return
        key = b.meta.get("capture_key")
        if key and (created := c.parse_ts(b.meta.get("created"))):
            wk = week(created)
            if wk not in by_week:
                by_week[wk] = {trials.key_hash(f"capture:{KEY} {g} {wk}"): g for g in gaps}
            if isinstance(key, str) and key in by_week[wk]:
                yield by_week[wk][key]
                return
        # Unkeyed legacy filings, or a tick that chose its key just before a new ISO week.
        for gap, wk in line.findall(b.section("Raw request")):
            if gap in gaps and (not key or key == trials.key_hash(f"capture:{KEY} {gap} {wk}")):
                yield gap

    for b in c.load_briefs(p):
        if b.status not in c.CLOSED:
            for gap in owns(b):
                held.setdefault(gap, b.id)
            if len(held) == len(gaps):
                return held, latest
    for b in c.load_briefs(p, include_archive=True):
        for gap in owns(b):
            if gap not in held:
                latest[gap] = max(latest.get(gap, ""), str(b.meta.get("created") or ""))
    return held, latest


def _clean(s, n):
    return c.fit(c.defang(c.plain(c.redact(str(s)))), n)


def _text(gap, spec, rows, wk):
    lanes = sorted({r["task"] for r in rows if r["task"]})
    classes = list(dict.fromkeys(r["class"] for r in rows))
    seen = "; ".join(_clean(f"{r['task'] or 'no lane'} {r['class']} ({_LABEL.get(r['kind'], r['kind'])} {r['at']})", 160)
                     for r in rows[-SAMPLE:])
    return "\n".join([
        f"Escape gap: {spec['short']} ({len(lanes)} lanes, {len(classes)} classes)",
        f"{KEY} {gap} {wk}: {len(rows)} escapes of this gap between {rows[0]['at']} and {rows[-1]['at']}: {seen}.",
        f"CONTEXT: the rule: {spec['rule']}",
        f"CONTEXT: the check that enforces it (build it, or confirm it exists and fails on these classes): {spec['check']}",
        "CONTEXT: lanes: " + (", ".join(lanes[:NAMED]) + (f" and {len(lanes) - NAMED} more" if len(lanes) > NAMED else "")
                              if lanes else "none named") + "; red classes: "
        + ", ".join(_clean(k, 100) for k in classes[:NAMED]) + (f" and {len(classes) - NAMED} more" if len(classes) > NAMED else ""),
        "CONTEXT: one fix per gap class, not per lane: fix the class so the next lane that meets it is caught before the "
        "train, and add the red test that proves it; the ledger rows above are all the evidence this pass read.",
    ])


def tick(p):
    """File one FIX per gap class with escapes not yet filed for: [{"gap", "task", "new", "lanes", "classes", "rows"}] for
    every gap class that has escapes (new False: this week's, or an open one of an earlier week, already stood for it)."""
    from sampo import eco
    if c.launch_paused(p):
        return []
    now = c.clock()
    specs = gap_classes()
    out = []
    pending = {g: rows for g, rows in groups(p, now.timestamp()).items() if g in specs}
    held, latest = _filings(p, pending)
    for gap, rows in pending.items():
        spec = specs[gap]
        lanes, classes = sorted({r["task"] for r in rows if r["task"]}), sorted({r["class"] for r in rows})
        if gap in held:
            out.append({"gap": gap, "task": held[gap], "new": False, "lanes": lanes, "classes": classes, "rows": len(rows)})
            continue
        done = latest.get(gap, "")  # a recurrence is an escape after the last filing, not the same ones again
        rows = [r for r in rows if r["at"] > done]
        if not rows:
            continue
        lanes, classes = sorted({r["task"] for r in rows if r["task"]}), sorted({r["class"] for r in rows})
        key = f"{KEY} {gap} {week(now)}"
        b, new = eco.capture_once(p, _text(gap, spec, rows, week(now)), "FIX", "escape-gap", key=key)
        _, matches = eco.capture_matcher(key, daily_trigger="escape-gap")
        if not matches(b):  # a mute or budget joined an unrelated capture
            continue
        out.append({"gap": gap, "task": b.id, "new": new, "lanes": lanes, "classes": classes, "rows": len(rows)})
    return out


def safe_tick(p):
    """tick for the steer meter's pass: a failure (a torn line, a full disk, a refused capture) is logged where the hooks'
    errors go and never stops the meter."""
    try:
        return tick(p)
    except Exception:
        import traceback
        try:
            path = os.path.join(c.state_dir(), "logs", "hooks.log")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            c.append_line(path, f"{c.now()} escapegap.tick {c.redact(traceback.format_exc()).rstrip()}\n")
        except OSError:
            pass
        return []
