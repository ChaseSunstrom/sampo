"""T-5105: the 10% goal as data (plugin/data/cpu_budget.json, child of T-4312).

The goal is goal_pct of cores_basis cores at `agents` subagents. Each surface (hooks, verbs, tests, merge, ui) holds
its share of those cores, and every line on a surface shares that surface's budget over the summed calls per
agent-hour of the surface's lines, so two lines together hold the share, never each of them the whole of it:

    allowance_ms(line) = share/100 * goal_pct/100 * cores_basis * 3600 * 1000 / (agents * sum(rate of its surface's lines))

The result is CPU ms per call. A surface with no measured rate yet has no allowance: None, not a division by zero.
"""
import json
import math
import os

from sampo import core as c

DEFAULT = os.path.join(c.PLUGIN_ROOT, "data", "cpu_budget.json")
SURFACES = ("hooks", "verbs", "tests", "merge", "ui")
REQUIRED = ("goal_pct", "agents", "cores_basis", "shares", "rates", "estimates", "hot_verbs")


class BudgetError(ValueError):
    """A malformed budget file; the message names the key that is wrong."""


def _num(x):
    """A finite number: json.load takes NaN and Infinity, and neither is a budget."""
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _need(cond, key, why):
    if not cond:
        raise BudgetError(f"cpu_budget.json: {key} {why}")


def validate(data):
    """The data itself, checked: every key named in a refusal. Returns it unchanged."""
    _need(isinstance(data, dict), "file", "must be a JSON object")
    for k in REQUIRED:
        _need(k in data, k, "is missing")
    _need(_num(data["goal_pct"]) and 0 < data["goal_pct"] <= 100, "goal_pct", "must be a percent above 0 and at most 100")
    _need(isinstance(data["agents"], int) and not isinstance(data["agents"], bool) and data["agents"] > 0, "agents",
          "must be a whole number above 0")
    _need(_num(data["cores_basis"]) and data["cores_basis"] > 0, "cores_basis", "must be a number of cores above 0")
    shares = data["shares"]
    _need(isinstance(shares, dict) and set(shares) == set(SURFACES), "shares",
          f"must hold exactly the surfaces {', '.join(SURFACES)}")
    for s, v in shares.items():
        _need(_num(v) and v >= 0, "shares", f"{s} must be a number at least 0")
    _need(abs(sum(shares.values()) - 100) < 1e-9, "shares", f"must sum to 100, not {sum(shares.values()):g}")
    rates, est = data["rates"], data["estimates"]
    _need(isinstance(rates, dict) and rates, "rates", "must map each line to its surface and per_agent_hour")
    for line, r in rates.items():
        _need(isinstance(r, dict) and r.get("surface") in SURFACES, "rates",
              f"{line} needs a surface of {', '.join(SURFACES)}")
        _need(_num(r.get("per_agent_hour")) and r["per_agent_hour"] >= 0, "rates",
              f"{line} needs a per_agent_hour at least 0")
    _need(isinstance(est, dict) and set(est) == set(rates), "estimates",
          "must give one CPU ms per call for exactly the lines in rates")
    for line, v in est.items():
        _need(_num(v) and v >= 0, "estimates", f"{line} must be CPU ms per call, at least 0")
    hv = data["hot_verbs"]
    _need(isinstance(hv, list), "hot_verbs", "must be a list of argv word lists")
    for verb in hv:
        _need(isinstance(verb, list) and verb and all(isinstance(w, str) and w for w in verb), "hot_verbs",
              f"each entry must be a list of argv words, not {verb!r}")
    return data


def load(path=DEFAULT):
    """The budget at path, validated. A file that is not JSON is refused naming the file."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise BudgetError(f"cpu_budget.json: not JSON ({e.msg} at line {e.lineno})") from None
    return validate(data)


def surface_rate(budget, surface):
    """The summed calls per agent-hour of the surface's lines."""
    return sum(r["per_agent_hour"] for r in budget["rates"].values() if r["surface"] == surface)


def allowance(line, budget=None):
    """CPU ms per call the goal leaves `line`, or None while its surface has no measured rate."""
    b = budget if budget is not None else load()
    _need(line in b["rates"], "rates", f"has no line {line}")
    surface = b["rates"][line]["surface"]
    total = surface_rate(b, surface)
    if total <= 0:
        return None
    goal_cores = b["goal_pct"] / 100 * b["cores_basis"]
    surface_ms_per_hour = b["shares"][surface] / 100 * goal_cores * 3600 * 1000
    return surface_ms_per_hour / (b["agents"] * total)


def check(budget=None):
    """T-3590: the budget's projection at its `agents` subagents: every measured line makes its calls per agent-hour at
    its estimate, so the total CPU is the sum over the lines. {"pct": share of cores_basis cores, "goal_pct", "surfaces":
    {surface: {"used_ms", "allowed_ms"}}, "fits": every surface within its share and the total within goal_pct}. A line
    with no measured rate (rate 0) adds nothing yet, so the projection is only as complete as the measurements."""
    b = budget if budget is not None else load()
    per_hour = {s: 0.0 for s in SURFACES}
    for line, r in b["rates"].items():
        per_hour[r["surface"]] += r["per_agent_hour"] * b["estimates"].get(line, 0) * b["agents"]  # CPU ms per hour
    used = sum(per_hour.values())
    pct = used / (3600 * 1000) / b["cores_basis"] * 100
    goal_ms = b["goal_pct"] / 100 * b["cores_basis"] * 3600 * 1000
    surfaces = {s: {"used_ms": round(v), "allowed_ms": round(b["shares"].get(s, 0) / 100 * goal_ms)}
                for s, v in per_hour.items()}
    fits = pct <= b["goal_pct"] and all(v["used_ms"] <= v["allowed_ms"] for v in surfaces.values())
    return {"pct": round(pct, 3), "goal_pct": b["goal_pct"], "agents": b["agents"], "surfaces": surfaces, "fits": fits}


JOINT = {"speed_ms": -1, "quality": 1, "cost_usd": -1}  # T-4439: the sign each axis improves in (speed, cost: less)


def joint(before, after):
    """T-4439: speed, quality and cost as one joint target. A change counts only when none of the three gets worse and at
    least one gets better; a cut in one bought with a loss in another does not count. {"counts", "moved": {axis: after -
    before}, "worse": [axes], "better": [axes]}. An axis missing from either side is refused by name."""
    for side, d in (("before", before), ("after", after)):
        for axis in JOINT:
            if axis not in d or not _num(d[axis]):
                raise ValueError(f"joint: {side} has no {axis}")
    moved = {a: round(after[a] - before[a], 6) for a in JOINT}
    worse = [a for a, s in JOINT.items() if moved[a] * s < 0]
    better = [a for a, s in JOINT.items() if moved[a] * s > 0]
    return {"counts": not worse and bool(better), "moved": moved, "worse": worse, "better": better}


def progress(before, after):
    """T-3594: a performance change is judged against the goal, never capped by it: the projection before and after,
    the change, and whether it moved toward the goal. It never blocks: a change that cuts CPU is good even while the
    machine is still above goal_pct, and one that adds CPU is reported, not refused."""
    a, b = check(before), check(after)
    delta = round(b["pct"] - a["pct"], 3)
    return {"before_pct": a["pct"], "after_pct": b["pct"], "delta_pct": delta, "goal_pct": b["goal_pct"],
            "toward_goal": delta < 0, "at_goal": b["pct"] <= b["goal_pct"], "blocks": False}
