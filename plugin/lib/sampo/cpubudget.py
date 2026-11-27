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
