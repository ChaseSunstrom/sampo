"""Kalevala trials (T-5334, slice of T-4339 Depth): a candidate setup is graded by trial spans of real rounds. A span is
the time a setup was live at a level (kalevala_setups.history: each adoption or undo starts one, the defaults are live
before the first); the exam lines of every tower (rune.exam_lines, train split) grade the setup that was live when their
run finished. results() gives each setup the scenarios its own spans closed, as "tower/scenario" ids (the train split; a
scenario counts when every graded line of its run closed it, rune.train_scenarios), and marks a setup with no graded run
in its spans pending. The runner wraps a run function in levelcache.run, so a setup and scenario pair is graded once
across rounds and processes, and next() names the first candidate with a pair still to grade. Reads only what the towers
and setups already wrote; the one thing written here is the shared result cache."""
import os

from sampo import kalevala
from sampo import kalevala_setups as ks
from sampo import levelcache as lc
from sampo import rune


class Pending(Exception):
    """The setup has no graded run in its spans yet: there is nothing to grade it by."""


def cache_dir(p):
    """The one cache of graded pairs every level shares (levelcache: keyed by setup and scenario)."""
    return os.path.join(kalevala.home(p), "levelcache")


def pair(rung, scenario_id):
    """A scenario as the cache keys it: the rung it was graded on (screen or full) and the scenario id."""
    return {"rung": str(rung), "id": str(scenario_id)}


def towers(p):
    return [n for n in sorted(kalevala.load(p)["towers"]) if rune._valid(n)]


def _runs(p):
    """Every graded run of every tower, oldest first: {tower, run, at, closed}. at is the newest line's time; a run whose
    lines carry no time can't be placed in a span and is left out; the holdout split never counts."""
    out = []
    for name in towers(p):
        rune.set_tower(name)
        try:
            lines = [x for x in rune.exam_lines(p, kalevala.AGENT) if x.get("split") != "holdout"]
        finally:
            rune.set_tower(None)
        groups = {}
        for x in lines:
            groups.setdefault(x.get("run"), []).append(x)
        for run, ls in groups.items():
            ats = [x["at"] for x in ls if isinstance(x.get("at"), str) and x["at"]]
            if ats:
                out.append({"tower": name, "run": run, "at": max(ats),
                            "closed": {f"{name}/{i}" for i in rune.train_scenarios(ls)}})
    return sorted(out, key=lambda r: r["at"])


def scenarios(p):
    """Every scenario any tower's graded run closed, as "tower/scenario", once each."""
    return sorted(set().union(*[r["closed"] for r in _runs(p)]))


def spans(p, level):
    """The live spans of a level, as (setup, start, end): end is None for the one still live; the defaults are live from
    the beginning to the first adoption (all time when none)."""
    rows = ks.history(p, level)
    base = ks.make({})
    if not rows:
        return [(base, "", None)]
    out = [(base, "", rows[0]["at"])]
    for i, r in enumerate(rows):
        out.append((r["setup"], r["at"], rows[i + 1]["at"] if i + 1 < len(rows) else None))
    return out


def results(p, level, candidates=()):
    """{setup id: {setup, pending, runs, closed}} for every setup live at the level and every candidate. closed lists the
    "tower/scenario" ids closed by runs graded inside the setup's own spans; runs counts those runs; a setup with none is
    pending (a candidate never live is pending with nothing closed)."""
    runs = _runs(p)
    out = {}
    for s, start, end in spans(p, level):
        got = out.setdefault(s["id"], {"setup": s, "pending": True, "runs": 0, "closed": set(), "seen": set()})
        for r in runs:
            if r["at"] >= start and (end is None or r["at"] < end) and (r["tower"], r["run"]) not in got["seen"]:
                got["seen"].add((r["tower"], r["run"]))
                got["runs"] += 1
                got["closed"] |= r["closed"]
    for s in candidates:
        out.setdefault(s["id"], {"setup": s, "pending": True, "runs": 0, "closed": set(), "seen": set()})
    for g in out.values():
        g["pending"] = g["runs"] == 0
        g["closed"] = sorted(g["closed"])
        del g["seen"]
    return out


def runs_since(p, start):
    """How many graded runs finished since `start`."""
    return sum(r["at"] >= start for r in _runs(p))


def neighbours(p, start, mid):
    """T-4339: two spans side by side, [start, mid) and [mid, now), as {runs, scores} each. Only towers graded in both count, a
    scenario is one any run of those towers ever closed, and its score is the share of the span's runs of its tower that
    closed it. Read from the runs each time: a score stored earlier belongs to other rounds."""
    runs = _runs(p)
    spans = [r for r in runs if start <= r["at"] < mid], [r for r in runs if r["at"] >= mid]
    both = {r["tower"] for r in spans[0]} & {r["tower"] for r in spans[1]}
    known = sorted({(r["tower"], sid) for r in runs if r["tower"] in both for sid in r["closed"]})
    out = []
    for span in spans:
        mine = {t: [r["closed"] for r in span if r["tower"] == t] for t in both}
        out.append({"runs": sum(map(len, mine.values())),
                    "scores": {sid: sum(sid in x for x in mine[t]) / len(mine[t]) for t, sid in known}})
    return out


def runner(p, run):
    """A grader of one pair: g(setup, scenario) is the stored result when the pair was graded (in any round or process),
    else run(setup, scenario) stored through levelcache.run. A run that raises stores nothing."""
    d = cache_dir(p)

    def grade(setup, scenario):
        return lc.run(d, setup["id"], scenario, lambda: run(setup, scenario))
    return grade


def spans_run(p, level):
    """The run function of real rounds: a pair's result is read off the setup's own spans (score 1 when the scenario was
    closed there, 0 when the setup was graded and did not close it); a setup with no graded run raises Pending."""
    got = results(p, level)

    def run(setup, scenario):
        g = got.get(setup["id"])
        if g is None or g["pending"]:
            raise Pending(f"setup {setup['id']} has no graded run in its spans")
        return {"score": 1.0 if scenario["id"] in g["closed"] else 0.0, "claude": 0.0, "local": 0.0, "wall": 0.0}
    return run


def next(p, candidates, scenarios):  # noqa: A001 — the name the task gives it
    """The first candidate with a pair still to grade, or None once every candidate is graded for every scenario."""
    d = cache_dir(p)
    for s in candidates:
        if any(not lc.has(d, s["id"], q) for q in scenarios):
            return s
    return None
