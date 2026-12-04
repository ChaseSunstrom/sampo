"""Kalevala screening (T-5333, slice of T-4339 Depth): cheap first, the full run only for the promising few. Pure: no
clock, no files, no model, no spend.

halving: a candidate is graded on a cheap rung first (a scenario subset on a local stage model), then the best share of
them (keep) go on to the next, dearer rung, the full set; ties keep the order the candidates came in. top() is one
rung's cut, halving() folds it over the rungs' scores.
rates: what a graded pair really cost per rung, from journal and cache rows, each row one rung's measure
({rung, pairs (default 1), claude, local, wall}); a rung with no usable row carries DEFAULTS and says default.
project: per level, from the level budgets (levelcache.split: a fixed share of the level below, so the Claude spend falls
level over level and every depth totals under twice level 1's), the Claude spend, local GPU hours and wall time that
level's tick is expected to take; a level's wall time stops at its cap (kalevala_levels.cap)."""
import math

from sampo import kalevala_levels as kl
from sampo import levelcache as lc

RUNGS = ("screen", "full")  # cheapest first: the screen runs a scenario subset on a local stage model, the full the whole set
KEEP = 0.25  # the share of candidates that survive the screen to a full run
MIN_CLAUDE = 0.01  # dollars: a rate under this is read as this, so a level's pair count stays bounded
# seconds and dollars per graded pair until a measure replaces them: the screen is local (no Claude), the full run is a session
DEFAULTS = {"screen": {"claude": 0.0, "local": 20.0, "wall": 20.0}, "full": {"claude": 0.6, "local": 0.0, "wall": 900.0}}


def _number(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        return None
    return float(x)


def _keep(keep):
    k = _number(keep)
    if k is None or not 0 < k <= 1:
        raise ValueError("keep must be over 0 and at most 1")
    return k


def top(scores, keep):
    """The names of the best share of scores {name: number}, best first, at least one when any is scored. A name without
    a finite number never survives; equal scores keep the order the names came in."""
    k = _keep(keep)
    scored = [(n, s) for n, v in scores.items() if (s := _number(v)) is not None]
    scored.sort(key=lambda t: -t[1])  # sort is stable: ties keep their given order
    return [n for n, _ in scored[:max(1, math.ceil(k * len(scored)))]] if scored else []


def halving(rungs, keep):
    """The survivors after each rung. rungs is a list of {name: score}, cheapest first; a rung is graded only for the
    names the one before kept, so a name it never saw is ignored. Returns one list per rung."""
    if not isinstance(rungs, (list, tuple)) or not rungs or not all(isinstance(r, dict) for r in rungs):
        raise ValueError("rungs must be a non-empty list of {name: score}")
    out, alive = [], None
    for r in rungs:
        # the survivors keep the order the cheaper rung ranked them, so a tie here is settled by that rank
        cur = dict(r) if alive is None else {n: r[n] for n in alive if n in r}
        alive = top(cur, keep)
        out.append(alive)
    return out


def rates(rows):
    """{rung: {claude, local, wall, pairs, default}} per graded pair. A row that isn't a measure (not a dict, a rung not in
    RUNGS, pairs under 1, a figure negative or not finite) is skipped; a rung left with no row is its DEFAULTS, default True."""
    tot = {r: {"pairs": 0, "claude": 0.0, "local": 0.0, "wall": 0.0} for r in RUNGS}
    for x in rows if isinstance(rows, (list, tuple)) else ():
        if not isinstance(x, dict) or x.get("rung") not in tot:
            continue
        n = x.get("pairs", 1)
        figs = [_number(x.get(f, 0)) for f in ("claude", "local", "wall")]
        if isinstance(n, bool) or not isinstance(n, int) or n < 1 or any(f is None or f < 0 for f in figs):
            continue
        t = tot[x["rung"]]
        t["pairs"] += n
        for f, v in zip(("claude", "local", "wall"), figs):
            t[f] += v
    out = {}
    for r, t in tot.items():
        if t["pairs"]:
            out[r] = {f: t[f] / t["pairs"] for f in ("claude", "local", "wall")}
            out[r].update(pairs=t["pairs"], default=False)
        else:
            out[r] = dict(DEFAULTS[r], pairs=0, default=True)
    return out


def project(depth, base, frac, rates):
    """One row per level 1..depth: budget (level k's share, base * frac**(k-1)), pairs {screen, full} the share affords,
    claude (full pairs at their Claude rate: never past the budget), local_hours, wall seconds (stopped at the level's cap)
    and default (True when a rate used is a default). Level 1 is Rune's one genesis and takes the base; the same rule
    serves every level, so the Claude spend falls with the budget and the total stays under twice level 1's."""
    budgets = lc.split(kl._depth(depth), base, frac)
    if not isinstance(rates, dict) or not all(r in rates for r in RUNGS):
        raise ValueError("rates must come from rates()")
    scr, full = rates["screen"], rates["full"]
    out = []
    for k, b in enumerate(budgets, 1):
        f = math.floor(b / max(full["claude"], MIN_CLAUDE))
        s = math.ceil(f / KEEP)
        wall = s * scr["wall"] + f * full["wall"]
        out.append({"level": k, "budget": b, "pairs": {"screen": s, "full": f}, "claude": f * full["claude"],
                    "local_hours": (s * scr["local"] + f * full["local"]) / 3600, "wall": min(wall, kl.cap(k)),
                    "capped": wall > kl.cap(k), "default": bool(scr["default"] or full["default"])})
    return out
