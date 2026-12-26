"""Estimate whole-machine CPU at a given agent count from measured calls per agent-hour."""
from collections import defaultdict
import math
import os
import re
import stat
import time

from sampo import core as c, cpubudget, proccpu

EVENT = re.compile(br'"kind"\s*:\s*"(?:tool|tool_fail|subagent_start|subagent_stop|hook_ms)"')
MS_PER_HOUR = 3_600_000


def _number(value):
    return type(value) in (int, float) and 0 <= value < 1e18


def _ts(row):
    t = row.get("ts", row.get("t"))
    if _number(t):
        return t
    parsed = c.parse_ts(t)
    return parsed.timestamp() if parsed else None


def rows(state=None, hours=24, now=None):
    """The bounded event tail defines the usable window. Keep only accounting fields."""
    state = state or c.state_dir()
    now = time.time() if now is None else now
    if not math.isfinite(hours) or hours <= 0:
        raise ValueError("hours must be positive and finite")
    path = os.path.join(state, "events.jsonl")
    events = []
    try:
        if stat.S_ISREG(os.lstat(path).st_mode):
            events = c._tail_matches(path, 100000, EVENT, cap=32 << 20)
    except (OSError, RecursionError):
        pass
    since, end = now - hours * 3600, now
    records = []
    for r in events:
        if not isinstance(r, dict) or (t := _ts(r)) is None or t > now:
            continue
        records.append(dict(at=t, kind=r.get("kind"), sid=r.get("session_id"), aid=r.get("agent_id"),
                            event=r.get("event"), fast=bool(r.get("fast")), cpu=r.get("cpu")))
    records.sort(key=lambda r: r["at"])
    if records:
        since = max(since, records[0]["at"])
        end = max(since, records[-1]["at"])
    else:
        since = end
    data = [r for r in records if r["at"] >= since or r["kind"] != "hook_ms"]
    for r in proccpu.rows(state):
        if (t := _ts(r)) is not None and since <= t <= end:
            data.append(r)
    for r in proccpu.read(os.path.join(state, "costs.jsonl")):
        if (t := _ts(r)) is not None and since <= t <= end and _number(r.get("cpu_s")):
            data.append(dict(kind="test_run", cpu=r["cpu_s"] * 1000, under=r.get("verb")))
    return dict(data=data, start=since, end=end, clipped=end-since < hours * 3600 - 1)


def agent_hours(rows):
    """Count each worker once. Subagents share a session id, but not the lead's activity."""
    active = {}
    seconds = 0
    left, right = rows["start"], rows["end"]

    def span(a, b):
        return max(0, min(right, b) - max(left, a))

    for r in rows["data"]:
        if "at" not in r or "kind" not in r:
            continue
        kind, t, sid, aid = r["kind"], r["at"], r.get("sid"), r.get("aid")
        if not isinstance(sid, str) or not sid:
            continue
        if aid and not isinstance(aid, str):
            continue
        key = (sid, aid or None)
        if kind in ("tool", "tool_fail"):
            first, _ = active.get(key, (t, t))
            active[key] = (first, t)
        elif aid and kind == "subagent_start":
            active.setdefault(key, (t, t))
        elif aid and kind == "subagent_stop":
            first, _ = active.pop(key, (t, t))
            seconds += span(first, t)
    # A missing stop is not evidence of work until now. Keep just the observed interval.
    seconds += sum(span(a, b) for a, b in active.values())
    return seconds / 3600


def _ms(row, key):
    v = row.get(key)
    return v if _number(v) else 0


def forecast(rows, budget, agents):
    """Subtract direct child verbs including their descendants, then charge each child separately."""
    if not _number(agents) or agents <= 0:
        raise ValueError("agents must be positive")
    hours = agent_hours(rows)
    out = dict(agents=agents, agent_hours=hours, cores_basis=budget["cores_basis"], clipped=rows["clipped"],
               hours=(rows["end"] - rows["start"]) / 3600, lines=[], surfaces=[], pct=None)
    if not hours:
        return out
    children = defaultdict(float)
    for r in rows["data"]:
        if r.get("kind") in ("verb_cpu", "test_run") and isinstance(r.get("under"), str) and r["under"]:
            children[r["under"]] += _ms(r, "cpu") + _ms(r, "kids")
    counts, totals, estimates = defaultdict(int), defaultdict(float), set()
    for r in rows["data"]:
        kind, n, kids = r.get("kind"), 1, 0
        if kind in ("hook_cpu", "hook_ms"):
            if r.get("event") == "PreToolUse":
                line = "pre_tool_use_native" if r.get("fast") else "pre_tool_use"
            elif r.get("event") in ("PostToolUse", "PostToolUseFailure", "PostToolUseValidate"):
                line = "post_tool_use"
            else:
                line = "other_hooks"
        elif kind == "line_cpu":
            line = "statusline"
            n = r.get("n", 1)
            if type(n) is not int or not 1 <= n <= 1000:
                continue
        elif kind == "verb_cpu":
            line = "lane_verb" if str(r.get("verb", "")).split()[:1] == ["lane"] else "verb"
            kids = max(0, _ms(r, "kids") - children.get(str(r.get("id") or ""), 0))
        elif kind == "test_run":
            line = "test_run"
        else:
            continue
        cpu = r.get("cpu")
        if not _number(cpu):
            cpu = budget["estimates"]["post_tool_use" if line == "other_hooks" else line]
            estimates.add(line)
        counts[line] += n
        totals[line] += (cpu + kids) * n
    contributions = defaultdict(float)
    for line, ms in totals.items():
        cores = ms * agents / hours / MS_PER_HOUR
        pct = cores * 100 / budget["cores_basis"]
        basis = "post_tool_use" if line == "other_hooks" else line
        surface = budget["rates"][basis]["surface"]
        contributions[surface] += pct
        out["lines"].append(dict(line=line, surface=surface, calls=counts[line], per_agent_hour=counts[line]/hours,
                                 cpu_ms=ms/counts[line], cores=cores, pct=pct, estimated=line in estimates,
                                 allowance_ms=cpubudget.allowance(basis, dict(budget, agents=agents))))
    # Keep the configured reference stable while showing how much CPU each call
    # can actually spend at this window's rate, including sampled displays and other hooks.
    observed = dict(budget, agents=agents, rates={line["line"]: line for line in out["lines"]})
    for line in out["lines"]:
        line["observed_allowance_ms"] = cpubudget.allowance(line["line"], observed)
    for surface, pct in contributions.items():
        out["surfaces"].append(dict(surface=surface, pct=pct, allowance_pct=budget["goal_pct"] * budget["shares"][surface] / 100))
    for name in ("lines", "surfaces"):
        out[name].sort(key=lambda r: -r["pct"])
    if totals:
        out["pct"] = sum(contributions.values())
    return out


def report(args):
    from sampo import cli
    if not 0 < args.agents < 1e18:
        raise cli.UsageError("--agents must be a positive count")
    if not math.isfinite(args.hours) or args.hours <= 0:
        raise cli.UsageError("--hours must be positive and finite")
    if args.max is not None and (not math.isfinite(args.max) or args.max < 0):
        raise cli.UsageError("--max must be a finite nonnegative percentage")
    got = forecast(rows(hours=args.hours), cpubudget.load(), args.agents)
    clip = " (clipped to recorded activity)" if got["clipped"] else ""
    lines = [f'{args.agents} agents on {got["cores_basis"]} cores over {got["hours"]:.2f} h{clip}',
             f'{got["agent_hours"]:.2f} agent-hours observed']
    if got["pct"] is None:
        lines.append("No comparable CPU samples and agent activity in this window.")
    else:
        lines.append("Per-call allowance uses this window's rates. Reference uses the configured rates.")
        lines.append("line                       calls/agent-hour     CPU ms   allowance ms   reference ms    machine")
        for r in got["lines"]:
            allowance = r["allowance_ms"]
            label = "n/a" if allowance is None else f"{allowance:.2f}"
            note = " estimate" if r["estimated"] else ""
            lines.append(f'{r["line"]:<26} {r["per_agent_hour"]:>16.2f} {r["cpu_ms"]:>10.2f}'
                         f' {r["observed_allowance_ms"]:>14.2f} {label:>14} {r["pct"]:>9.3f}%{note}')
        lines.extend(f'{r["surface"]} {r["pct"]:.3f}% (allowance {r["allowance_pct"]:.3f}%)' for r in got["surfaces"])
        lines.append(f'total {got["pct"]:.3f}% of machine')
    cli.out(args, got, "\n".join(lines))
    return int(got["pct"] is None or (args.max is not None and got["pct"] > args.max))
