"""T-5503: the flow report `sampo digest` carries (the Flow section and the `flow` key of its --json): where the time from a
request to done goes, what each agent type costs, what the tests cost, what the guard stopped, and how many tasks were
made against closed; each number shown against the last earlier day's snapshot, so a round of improvements measures its
own effect and the next one starts from the biggest number. (flow.py is the browser journey runner: `sampo flow FILE`.)

Read-only readers over the ledger (task_new, focus, builder_mark, accepted, lane_landed, task_done, guard_block,
check_run, ambient_run, ship_test, subagent) and the subagent transcripts the `subagent` events name; no new verb.

  stages      per closed task, the seconds between its marks: wait (task_new to its first focus), build (focus to the
              builder's first return), review (that return to the last accept, review fixes included), land (accept to
              lane_landed), close (landed to task_done). A stage a task has no pair of marks for is left out of that
              stage's n: a task closed by hand, with no lane, has a wait and no build. The median and p90 are over the
              tasks that have the stage; n says how many.
  agents      per agent type: runs, the runs whose transcript was read, and the median turns (an assistant reply, once
              per message id) and input-equivalent tokens (cost.weighted) per read run. A transcript is read only from
              the project's own Claude Code folders, at most MAX_READ of the newest runs, MAX_BYTES a file.
  tests       per origin (train: the land's gate; task: a task's own check; sentinel; ambient; ship): runs and the
              seconds the gates ran (the ledger keeps wall seconds, not CPU: per-run CPU is not recorded).
  guard       guard_block events by category.
  made_closed per day: tasks made (task_new) and closed (task_done), in the window.
  by_type_tier per (type, tier) of the tasks closed in the window: n, median and p90 request-to-done, the tier's wall
              target (S 30 min, M 90 min, L 4 h; XL and up have none) and whether the median is over it. Its clock starts at
              the task_new mark, so a task captured and planned later counts from its planning; the tier is the one it was
              made with (a later `task set --tier` is not read).

The snapshot (flow-baseline.jsonl in the project's state folder, one line a local day per window length, written under
the project lock, the newest KEEP lines kept) holds the whole flow; the delta shown is against the newest snapshot of an
earlier day with the same window."""
import collections
import datetime
import json
import math
import os
import statistics

from sampo import core as c

STAGES = ("wait", "build", "review", "land", "close")
KINDS = ("task_new", "focus", "builder_mark", "accepted", "lane_landed", "task_done", "guard_block", "check_run",
         "ambient_run", "ship_test", "subagent", "lane_refused", "lane_start")  # T-10439: the slot waits' two ends
MARK_KINDS = ("task_new", "focus", "builder_mark", "accepted", "lane_landed", "task_done")
LOOKBACK_DAYS = 90  # how far before the window a closed task's early marks are looked for
MAX_READ = 300  # the newest subagent transcripts read in one report
MAX_BYTES = 50 << 20  # a transcript larger than this is counted as a run and not read
KEEP = 400  # snapshot lines kept
FILE = "flow-baseline.jsonl"
TARGET_S = dict(zip(c.TIERS, (30 * 60, 90 * 60, 4 * 3600)))  # T-5509: the wall target per tier (XL and up have none)


def _t(ts):
    d = c.parse_ts(ts)
    return d.timestamp() if d else None


def _tids(e):
    return [x.strip() for x in str(e.get("task") or "").split(",") if x.strip()]


def _p90(xs):
    xs = sorted(xs)
    return xs[max(0, math.ceil(0.9 * len(xs)) - 1)]


def _marks(evs):
    """{task id: {mark event: epoch}} from the ledger events: the first task_new, focus and returned builder_mark, the
    last accepted, lane_landed and task_done (a reopened task's later accept, land and close)."""
    marks = collections.defaultdict(dict)
    for e in evs:
        ev, t, d = e.get("event"), _t(e.get("ts")), e.get("data")
        if t is None or ev not in ("task_new", "focus", "builder_mark", "accepted", "lane_landed", "task_done"):
            continue
        if ev == "builder_mark" and not (isinstance(d, dict) and d.get("returned")):
            continue
        for tid in _tids(e):
            m = marks[tid]
            if ev in ("task_new", "focus", "builder_mark"):  # the first
                m.setdefault(ev, t)
            else:  # the last (a reopened task's later accept, land and close)
                m[ev] = t
    return marks


def _stages(evs, since, marks=None):
    marks = _marks(evs) if marks is None else marks
    pairs = {"wait": ("task_new", "focus"), "build": ("focus", "builder_mark"), "review": ("builder_mark", "accepted"),
             "land": ("accepted", "lane_landed"), "close": ("lane_landed", "task_done")}
    vals = {k: [] for k in STAGES}
    closed = [m for m in marks.values() if m.get("task_done", 0) >= since]
    for m in closed:
        for k, (a, b) in pairs.items():
            if a in m and b in m and m[b] >= m[a]:
                vals[k].append(m[b] - m[a])
    return {k: {"n": len(v), "median_s": round(statistics.median(v), 1) if v else None,
                "p90_s": round(_p90(v), 1) if v else None} for k, v in vals.items()}


def _by_type_tier(evs, since):
    """T-5509: per (type, tier) of the tasks closed at or after `since` (epoch): n, median and p90 of request-to-done
    (the first task_new to the last task_done), the tier's wall target and whether the median is over it. The type and
    tier are the ones the task was made with; a tier with no target (XL and up, or unknown) is never flagged."""
    marks = _marks(evs)
    made = {}
    for e in evs:
        if e.get("event") == "task_new" and isinstance(e.get("data"), dict):
            for tid in _tids(e):
                made.setdefault(tid, (str(e["data"].get("type") or "?"), str(e["data"].get("tier") or "?")))
    groups = collections.defaultdict(list)
    for tid, m in marks.items():
        if tid in made and "task_new" in m and "task_done" in m and m["task_done"] >= max(since, m["task_new"]):
            groups[made[tid]].append(m["task_done"] - m["task_new"])
    rows = []
    for (typ, tier), xs in sorted(groups.items()):
        target, med = TARGET_S.get(tier), statistics.median(xs)
        rows.append({"type": typ, "tier": tier, "n": len(xs), "median_s": round(med, 1), "p90_s": round(_p90(xs), 1),
                     "target_s": target, "over": target is not None and med > target})
    return rows


def stage_marks(p, days, oldest=""):
    """T-10234 (`sampo slow`): ({stage: {n, median_s, p90_s}} over the tasks closed in the last `days` days, {task id:
    {mark: epoch}} of every task with a mark from LOOKBACK_DAYS before them, or from `oldest` (an iso time) when that is
    earlier). Reads only the six mark events: no transcript."""
    from sampo import cost
    since = _t(cost._since(days) + "Z")
    back = c.iso(since - LOOKBACK_DAYS * 86400)
    evs = c.ledger_events(p, MARK_KINDS, since=min(back, oldest or back))
    marks = _marks(evs)
    return _stages(evs, since, marks), marks


def _read_transcript(path, roots):
    """Read one subagent transcript only within this project's checkout, worktree or lane folders."""
    from sampo import cost
    replies = cost._replies(path, roots, limit=MAX_BYTES)
    if replies is None:
        return None
    return len(replies), sum(cost.weighted(usage) for usage, _ in replies)


def _agents(runs, roots):
    """{agent type: {runs, read, turns, tokens}} from the (type, transcript path) of each subagent run, newest last."""
    out = collections.OrderedDict()
    got = collections.defaultdict(list)
    for i, (kind, path) in enumerate(runs):
        row = out.setdefault(kind, {"runs": 0, "read": 0})
        row["runs"] += 1
        if i >= len(runs) - MAX_READ and path and (r := _read_transcript(path, roots)):
            got[kind].append(r)
    for kind, row in out.items():
        rs = got.get(kind, [])
        row["read"] = len(rs)
        row["turns"] = statistics.median(t for t, _ in rs) if rs else None
        row["tokens"] = round(float(statistics.median(k for _, k in rs)), 1) if rs else None
    return dict(out)


def _origin(e):
    d = e.get("data") if isinstance(e.get("data"), dict) else {}
    if e.get("event") == "check_run":
        return "train" if d.get("train") else "sentinel" if d.get("sentinel") else "task"
    return {"ambient_run": "ambient", "ship_test": "ship"}[e["event"]]


def _seconds(e):
    d = e.get("data") if isinstance(e.get("data"), dict) else {}
    xs = [d.get("s")] if e.get("event") == "ship_test" else [r.get("s") for r in d.get("results") or [] if isinstance(r, dict)]
    return sum(x for x in xs if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x))


def compute(p, days, now=None):
    """The flow over the last `days` days: {days, since, stages, agents, tests, guard, made_closed} (no baseline)."""
    from sampo import cost
    since_iso = cost._since(days)
    since = _t(since_iso + "Z")
    evs = c.ledger_events(p, KINDS, since=c.iso(since - LOOKBACK_DAYS * 86400))
    win = [e for e in evs if str(e.get("ts") or "")[:19] >= since_iso]
    tests = collections.OrderedDict()
    guard, made, closed, runs, seen = collections.Counter(), collections.defaultdict(set), collections.defaultdict(set), [], set()
    for e in win:
        ev, day = e.get("event"), str(e.get("ts") or "")[:10]
        d = e.get("data") if isinstance(e.get("data"), dict) else {}
        if ev == "guard_block":
            guard[str(d.get("category") or "?")] += 1
        elif ev in ("check_run", "ambient_run", "ship_test"):
            row = tests.setdefault(_origin(e), {"runs": 0, "seconds": 0.0})
            row["runs"] += 1
            row["seconds"] = round(row["seconds"] + _seconds(e), 1)
        elif ev == "task_new":
            made[day].update(_tids(e))
        elif ev == "task_done":
            closed[day].update(_tids(e))
        elif ev == "subagent" and d.get("agent_type") and (d.get("agent_id"), d.get("transcript")) not in seen:
            seen.add((d.get("agent_id"), d.get("transcript")))
            runs.append((str(d["agent_type"]), d.get("transcript")))
    # A ledger path is a hint, not permission to read any sibling project in the same account.
    roots = cost.transcript_roots(cost.project_folders(p)) if runs else set()
    waits = c.slot_wait_days([e for e in win if e.get("event") in ("check_run", "lane_refused", "lane_start")])  # T-10439
    return {"days": days, "since": since_iso, "stages": _stages(evs, since), "agents": _agents(runs, roots),
            "tests": dict(tests), "guard": dict(guard.most_common()), "waits": waits,
            "by_type_tier": _by_type_tier(evs, since),
            "made_closed": [{"day": d, "made": len(made[d]), "closed": len(closed[d])} for d in sorted(set(made) | set(closed))]}


def today():
    """The local calendar day, as a snapshot is keyed."""
    return c.clock().astimezone().strftime("%Y-%m-%d")


def _snapshots(p):
    out = []
    for r in c.tail_jsonl(os.path.join(p.dir, FILE), KEEP):
        if isinstance(r, dict) and isinstance(r.get("day"), str) and isinstance(r.get("flow"), dict):
            out.append(r)
    return out


def last_before(p, day, days):
    """The newest snapshot of a day before `day` for this window length, or None."""
    return next((r for r in reversed(_snapshots(p)) if r["day"] < day and r.get("days") == days), None)


def save(p, flow, day):
    """Append today's snapshot unless this window length already has one for `day`; True when written. Under the project
    lock; the file is cut back to the newest KEEP lines."""
    with c.lock(p.dir, timeout=1):
        rows = _snapshots(p)
        if any(r["day"] == day and r.get("days") == flow["days"] for r in rows):
            return False
        rows.append({"day": day, "at": c.now(), "days": flow["days"], "flow": flow})
        path = os.path.join(p.dir, FILE)
        tmp = f"{path}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8", opener=c.nofollow) as f:
            f.write("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows[-KEEP:]))
        os.replace(tmp, path)
        return True


def flat(flow):
    """Every number of a flow by a dotted name, for the delta against a snapshot."""
    out = {}
    for k, v in (flow.get("stages") or {}).items():
        out[f"stage.{k}"] = v.get("median_s")
    for k, v in (flow.get("agents") or {}).items():
        out.update({f"agent.{k}.{f}": v.get(f) for f in ("runs", "turns", "tokens")})
    for k, v in (flow.get("tests") or {}).items():
        out.update({f"tests.{k}.{f}": v.get(f) for f in ("runs", "seconds")})
    out.update({f"guard.{k}": v for k, v in (flow.get("guard") or {}).items()})
    mc = flow.get("made_closed") or []
    out["made"], out["closed"] = sum(r["made"] for r in mc), sum(r["closed"] for r in mc)
    return out


def _dur(s):
    return f"{s:.0f}s" if s < 120 else f"{s / 60:.0f}m" if s < 7200 else f"{s / 3600:.1f}h"


def _num(v):
    return f"{v / 1e6:.1f}M" if v >= 1e6 else f"{v / 1e3:.0f}k" if v >= 1e3 else f"{v:g}"


def _chg(cur, was, fmt):
    """' (+1)' the change from the snapshot's number, ' (new)' when it had none, '' when there is no snapshot."""
    if was is _NO:
        return ""
    if was is None:
        return " (new)"
    d = cur - was
    return " (=)" if d == 0 else f" ({'+' if d > 0 else '-'}{fmt(abs(d))})"


_NO = object()


def _waits_lines(waits):
    """T-10439: the slot waits of the window: per day the gate seconds spent waiting for a slot, then the same by gate and
    by refusal reason over the whole window (a reason's n counts refusal episodes; each is counted once)."""
    if not waits:
        return []

    def share(w, r):
        return f"{w:.0f} s of {r:.0f} s ({100 * w / r:.0f}%)" if r else f"{w:.0f} s"

    def split(v):  # the day's own gates (top 3, waiting ones) and refusal reasons, so the report shows the day's split
        parts = [f"{g[:40]} {share(x['wait_s'], x['run_s'])}" for g, x in
                 sorted(v["gate"].items(), key=lambda kv: -kv[1]["wait_s"])[:3] if x["wait_s"]]
        parts += [f"{r} {x['n']} episode(s), {_dur(x['wait_s'])}" for r, x in
                  sorted(v["reason"].items(), key=lambda kv: -kv[1]["wait_s"])]
        return f" ({'; '.join(parts)})" if parts else ""

    out = ["- Slot waits (gate seconds spent waiting for a CPU slot, of the gate's own seconds): " + " · ".join(
        f"{d[5:]} {share(v['wait_s'], v['run_s'])}{split(v)}" for d, v in waits.items())]
    gates, reasons = {}, {}
    for v in waits.values():
        for g, x in v["gate"].items():
            t = gates.setdefault(g, {"wait_s": 0.0, "run_s": 0.0})
            t["wait_s"], t["run_s"] = t["wait_s"] + x["wait_s"], t["run_s"] + x["run_s"]
        for r, x in v["reason"].items():
            t = reasons.setdefault(r, {"wait_s": 0.0, "n": 0})
            t["wait_s"], t["n"] = t["wait_s"] + x["wait_s"], t["n"] + x["n"]
    if gates:
        top = sorted(gates.items(), key=lambda kv: -kv[1]["wait_s"])[:5]
        out.append("- By gate: " + " · ".join(f"{g[:60]} {share(x['wait_s'], x['run_s'])}" for g, x in top))
    if reasons:
        out.append("- Lane refusals by reason (time until a lane took the slot): " + " · ".join(
            f"{r} {x['n']} episode(s), {_dur(x['wait_s'])}" for r, x in sorted(reasons.items(), key=lambda kv: -kv[1]["wait_s"])))
    return out


def lines(flow, base):
    """The Flow section: a header naming the snapshot compared against, then one line a group, biggest number first."""
    f0 = flat(base["flow"]) if base else None

    def was(key):
        return _NO if f0 is None else f0.get(key)

    head = (f"Flow, last {flow['days']:g} day(s), against {base['day']}'s snapshot:" if base
            else f"Flow, last {flow['days']:g} day(s) (first snapshot: nothing to compare against yet):")
    out = [head]
    st = flow["stages"]
    have = sorted((k for k in STAGES if st[k]["median_s"] is not None), key=lambda k: -st[k]["median_s"])
    gone = [k for k in STAGES if st[k]["median_s"] is None]
    if have or gone:
        out.append("- Request to done, median by stage: " + " · ".join(
            f"{k} {_dur(st[k]['median_s'])}{_chg(st[k]['median_s'], was('stage.' + k), _dur)} (p90 {_dur(st[k]['p90_s'])}, n {st[k]['n']})"
            for k in have) + (f"{' · ' if have else ''}unread: {', '.join(gone)} (no marks in the ledger)" if gone else ""))
    ag = sorted(flow["agents"].items(), key=lambda kv: -(kv[1]["tokens"] or 0) * kv[1]["runs"])
    if ag:
        out.append("- Per agent run (median, input-equivalent tokens and turns): " + " · ".join(
            (f"{k} {_num(v['tokens'])}{_chg(v['tokens'], was(f'agent.{k}.tokens'), _num)} tokens, "
             f"{v['turns']:g} turns{_chg(v['turns'], was(f'agent.{k}.turns'), _num)}, " if v["read"] else f"{k} unread, ")
            + f"{v['runs']} run(s){_chg(v['runs'], was(f'agent.{k}.runs'), _num)}" for k, v in ag))
    ts = sorted(flow["tests"].items(), key=lambda kv: -kv[1]["seconds"])
    if ts:
        out.append("- Test runs by origin (gate seconds, wall): " + " · ".join(
            f"{k} {v['runs']} run(s){_chg(v['runs'], was(f'tests.{k}.runs'), _num)}, {_dur(v['seconds'])}"
            f"{_chg(v['seconds'], was(f'tests.{k}.seconds'), _dur)}" for k, v in ts))
    if flow["guard"]:
        out.append("- Guard blocks by category: " + " · ".join(
            f"{k} {n}{_chg(n, was('guard.' + k), _num)}" for k, n in flow["guard"].items()))
    out.extend(_waits_lines(flow.get("waits") or {}))  # T-10439
    tt = flow.get("by_type_tier") or []
    if tt:  # T-5509: each (type, tier) against its wall target; an over-target median is flagged
        out.append("- Request to done by type and tier (median, p90, n): " + " · ".join(
            f"{r['type']} {r['tier']} {_dur(r['median_s'])} (p90 {_dur(r['p90_s'])}, n {r['n']})"
            + (f", target {_dur(r['target_s'])}{' OVER' if r['over'] else ''}" if r["target_s"] else "") for r in tt))
    now = flat(flow)
    out.append(f"- Made {now['made']}{_chg(now['made'], was('made'), _num)}, closed {now['closed']}"
               f"{_chg(now['closed'], was('closed'), _num)}"
               + (" (per day " + ", ".join(f"{r['day'][5:]} {r['made']}/{r['closed']}" for r in flow["made_closed"][-7:]) + ")"
                  if flow["made_closed"] else ""))
    return out


def report(p, days, write=True):
    """(flow with its `baseline`, the Flow lines). Never raises: a report that cannot be read is None and []. Writes
    today's snapshot once per window length a local day (`write`)."""
    try:
        flow = compute(p, days)
        base = last_before(p, today(), days)
        shown = lines(flow, base)
        if write:
            try:
                save(p, flow, today())
            except (OSError, c.LockTimeout):  # the snapshot is bookkeeping: the report stands without it
                pass
        return {**flow, "baseline": None if base is None else {**base["flow"], "day": base["day"]}}, shown
    except Exception as e:  # a digest never fails on a derived report
        return {"error": f"{type(e).__name__}: {e}"[:200]}, []


# T-12812. The phase timings above describe closed tasks. This view also includes failed and unfinished attempts.
SCORE_STAGES = ("plan", "build", "review", "accept", "land", "close")
SCORE_KINDS = ("plan_refused", "plan_gate_refused", "gate_passed", "run_lane", "run_serial", "run_session",
               "run_stalled", "run_return", "builder_mark", "pilot_review", "review_cost", "reviewed", "pilot_changes",
               "pilot_exception", "accepted", "gate_refused", "lane_train_red", "lane_landed", "fast_merge", "task_done")


def _plan_reason(data):
    """Only fixed reason names leave the reader. A refusal can include raw task text."""
    kinds = data.get("kinds")
    if isinstance(kinds, list) and kinds:
        return next((k for k in kinds if k in c.GAP_KINDS), "other")
    text = str(data.get("refused") or "").lower()
    for phrase, key in (("no entry", "missing-id"), ("no usable", "invalid-fields"),
                        ("no tracked file", "invalid-scope"), ("still has a gap", "incomplete-plan"),
                        ("no plan file", "missing-file"), ("timeout", "timeout")):
        if phrase in text:
            return key
    return "other"


def stage_scorecard(events):
    """Each task's first attempt within this window stays first across model switches. An unmatched start stays open.
    For gates with no start event, count observed decisions and disclose how many starts they imply."""
    import re
    attempts, active, seen, finish = [], {}, set(), {}

    def begin(stage, tid, model=None, inferred=False):
        key = stage, tid
        row = dict(stage=stage, tid=tid, model=model, inferred=inferred, retry=key in seen, passed=None, reasons=[])
        active[key] = row
        seen.add(key)
        attempts.append(row)
        return row

    def end(stage, tid, reason="", model=None, require_start=False):
        key = stage, tid
        if require_start and key not in active:
            return
        if key not in active:
            begin(stage, tid, model, inferred=True)
        row = active.pop(key)
        row["passed"] = not reason
        if reason:
            row["reasons"].append(reason)
        return row

    for e in events:
        name, d = e.get("event"), e.get("data") or {}
        if not isinstance(d, dict):
            continue
        ids = _tids(e)
        if name == "lane_landed" and isinstance(d.get("tasks"), list) and d["tasks"]:
            ids = d["tasks"]
        if name == "fast_merge":
            ids = list(d["refused"]) if isinstance(d.get("refused"), dict) else []
        model = d.get("model")
        if not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9_.:/-]{1,80}", model) or c.redact(model) != model:
            model = None
        for tid in dict.fromkeys(t for t in ids if isinstance(t, str) and t):
            if name in ("plan_refused", "plan_gate_refused"):
                end("plan", tid, _plan_reason(d), model)
            elif name == "gate_passed" and isinstance(d.get("gates"), list) and "plan" in d["gates"]:
                end("plan", tid, model=model)
            elif name in ("run_lane", "run_serial"):
                begin("build", tid, model)
            elif name == "run_stalled":
                end("build", tid, "stalled", require_start=True)
            elif name == "run_session":
                if d.get("stop") == "timeout":
                    end("build", tid, "timeout", require_start=True)
                elif d.get("exit") and not d.get("stop"):
                    end("build", tid, "exit", require_start=True)
            elif name == "run_return" or (name == "builder_mark" and d.get("returned") is True):
                end("build", tid, require_start=True)
            elif name == "pilot_review":
                begin("review", tid, model)
            elif name == "review_cost" and model and (row := active.get(("review", tid))):
                row["model"] = model if row["model"] in (None, model) else "mixed"
            elif name in ("pilot_changes", "pilot_exception", "reviewed"):
                end("review", tid, "" if name == "reviewed" else name, require_start=True)
            elif name == "accepted":
                end("accept", tid, model=model)
            elif name in ("lane_train_red", "fast_merge", "lane_landed"):
                end("land", tid, "" if name == "lane_landed" else name, model)
            elif name == "task_done":
                end("close", tid, model=model)
                finish.pop(tid, None)
            elif name == "gate_refused":
                gate = str(d.get("gate") or "")
                stage = gate.partition(":")[0]
                if stage not in ("accept", "close", "land"):
                    continue
                if not re.fullmatch("[a-z-]+:[a-z-]{1,40}", gate):
                    gate = stage + ":other"
                # A single finish emits one event per distinct missing requirement.
                stamp = e.get("ts") if d.get("where") == "finish" and stage == "close" else None
                last, row = finish.get(tid, (None, None))
                if stamp and last == stamp and gate not in row["reasons"]:
                    row["reasons"].append(gate)
                else:
                    finish[tid] = stamp, end(stage, tid, gate, model)

    def totals(rows):
        tasks = len({r["tid"] for r in rows})
        retries = sum(r["retry"] for r in rows)
        reasons = collections.Counter(k for r in rows for k in r["reasons"])
        return dict(starts=len(rows), inferred=sum(r["inferred"] for r in rows), tasks=tasks, retries=retries,
                    retries_per_task=round(retries / tasks, 3) if tasks else None,
                    first_passes=sum(bool(r["passed"]) and not r["retry"] for r in rows),
                    unresolved=sum(r["passed"] is None for r in rows), reasons=dict(reasons.most_common(5)))

    out = {}
    for stage in SCORE_STAGES:
        rows = [r for r in attempts if r["stage"] == stage]
        groups = collections.defaultdict(list)
        for row in rows:
            groups[row["model"] or "unknown"].append(row)
        out[stage] = dict(**totals(rows), models={m: totals(v) for m, v in sorted(groups.items())})
    return out


def stage_windows(p, days=(1, 7)):
    """One indexed ledger read for both rolling windows. Ignore future-dated rows."""
    now = c.clock().timestamp()
    end = c.iso(now)
    events = c.ledger_events(p, SCORE_KINDS, since=c.iso(now - max(days) * 86400))
    result = {}
    for n in days:
        start = c.iso(now - n * 86400)
        result[str(n)] = stage_scorecard(e for e in events if start <= str(e.get("ts", "")) <= end)
    return result


def score_lines(windows):
    lines = ["First observed attempt per task in each window. Inferred starts use gate outcomes. "
             "Build passes mean handoff. Close passes count recorded closes, regardless of verification grade."]
    for days, stages in windows.items():
        lines.append(f"Last {days}d   starts   first passes   retries/task   inferred   unresolved   top reasons")
        for stage, summary in stages.items():
            for label, r in [(stage, summary), *[("  " + model, data) for model, data in summary["models"].items()]]:
                rate = r["retries_per_task"]
                top = ", ".join(f"{k} ×{v}" for k, v in r["reasons"].items())
                lines.append(f"{label:<14} {r['starts']:>5} {r['first_passes']:>10} {rate if rate is not None else '-':>12}"
                             f" {r['inferred']:>10} {r['unresolved']:>10}   {top}".rstrip())
    return lines
