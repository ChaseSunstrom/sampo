"""Kalevala stack (T-5336, slice of T-4339 Depth): the level stack ticks the due levels and changes the process below.
`sampo kalevala start --depth N` stacks N levels; level 1 is Rune's one genesis, and level k >= 2 tunes the setup live at
level k-1 (kalevala_setups). tick(p, rnd) runs each level that is due on round rnd of level 1 (levelcache.due: level 2 every
3 rounds, level 3 every 9, ...): its units are the live setup and its one-knob variants; every unit is screened on a
subset of the scenarios (kalevala_screen.halving keeps the best share), the survivors and the live setup are graded on all of
them (kalevala_trials: each pair once through the shared cache), and kalevala_levels.select picks among them behind the
floor. A chosen setup other than the live one is adopted as an act with an undo; below the floor or on a tie the live setup
stays and the row says "not enough signal".

A tick stops at its budget share (levelcache.budget of the level), its level's wall-clock cap (kalevala_levels.cap) or the
caller's deadline, and its row in kalevala/stack.jsonl records the spend, wall seconds, local seconds, cache hits and the
measured cost per rung (kalevala_screen.rates reads them back). A row on record is never ticked again, and a pair already
graded is a cache hit, so a new process between rounds repeats neither. A runner that raises ends the tick with an error
row. dry_run returns the per-level projection (kalevala_screen.project) and writes nothing. levels_block is the page's view."""
import json
import math
import os
import time

from sampo import core as c
from sampo import kalevala
from sampo import kalevala_levels as kl
from sampo import kalevala_screen as kscreen
from sampo import kalevala_setups as ks
from sampo import kalevala_trials as kt
from sampo import levelcache as lc

FLOOR = 3          # the fewest graded scenarios a setup needs to count (rune's exam floor: 3 graded per capability)
MAX_SCREEN = 32    # scenarios on the screen rung, at most
MAX_FULL = 64      # scenarios on the full rung, at most
ERROR_CHARS = 200  # the error text a row keeps
SHOWN = 80         # characters of a journal field the page block keeps


class _Stop(Exception):
    """The tick's budget, cap, deadline or a runner's failure ends it here."""

    def __init__(self, why, error=None):
        super().__init__(why)
        self.why, self.error = why, error


def _path(p):
    return os.path.join(kalevala.home(p), "stack.jsonl")


def _read(p):
    try:
        with open(_path(p), encoding="utf-8", errors="replace") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def journal(p):
    """Every tick row, oldest first. A line that is not a JSON mapping (a torn last line, a hand edit) is skipped."""
    out = []
    for x in _read(p).splitlines():
        try:
            r = json.loads(x)
        except ValueError:
            continue
        if isinstance(r, dict):
            out.append(r)
    return out


def _append(p, row):
    """One row, atomically, under the project lock; a torn tail (a crash mid-append) is dropped first. False when a row for
    the same level and round is already there (another process ticked it first)."""
    with c.lock(p.dir):
        text = _read(p)
        if text and not text.endswith("\n"):
            text = text[: text.rfind("\n") + 1]
        for r in journal(p):
            if r.get("level") == row["level"] and r.get("round") == row["round"]:
                return False
        os.makedirs(kalevala.home(p), exist_ok=True)
        c.write_atomic(_path(p), text + json.dumps(c.redact_obj(row), sort_keys=True) + "\n")
    return True


def rate_rows(p):
    """The measured cost of a graded pair per rung, from the journal's rows: what kalevala_screen.rates reads."""
    out = []
    for r in journal(p):
        for x in r.get("rungs") if isinstance(r.get("rungs"), list) else ():
            if isinstance(x, dict):
                out.append(x)
    return out


def _number(x):
    return None if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) else float(x)


def _depth(p, depth, dry_run):
    if depth is not None:
        if not dry_run:
            raise ValueError("depth is the recorded depth: only a dry run may ask for another")
        return kl._depth(depth)
    d = kalevala.load(p).get("depth", 2)
    return kl._depth(d)


def _base(base):
    """The level-1 budget: the caller's, else Kalevala's share of the day cap, else nothing (no Claude pair runs)."""
    if base is not None:
        return lc._num(base, "base")
    try:
        return max(float(kalevala.share()), 0.0)
    except (OSError, ValueError, KeyError, TypeError):
        return 0.0


def _mean(xs):
    return sum(xs) / len(xs)


def _level_tick(p, k, rnd, runner, deadline, base, frac, clock, floor, scn):
    level = k - 1  # the setups this tick varies are the ones live at the level below
    live = ks.live(p, level)
    cands = [live] + ks.variants(live, ks.known(p, level))
    budget, cap = lc.budget(k - 1, base, frac), kl.cap(k)
    d = kt.cache_dir(p)
    run = kt.runner(p, runner if runner is not None else kt.spans_run(p, level))
    t0 = clock()
    st = {"spend": 0.0, "local": 0.0, "hits": 0, "pairs": {"screen": 0, "full": 0}, "pending": [], "stopped": None,
          "error": None, "seen": {"screen": 0.0, "full": 0.0}}
    rungs = {r: {"rung": r, "pairs": 0, "claude": 0.0, "local": 0.0, "wall": 0.0} for r in kscreen.RUNGS}

    def go(setup, rung, sid):
        """The pair's score, or None for a setup with nothing to grade it by. A hit is free and never stops the tick."""
        q = kt.pair(rung, sid)
        hit = lc.has(d, setup["id"], q)
        if not hit:
            if deadline is not None and clock() >= deadline:
                raise _Stop("deadline")
            if clock() - t0 >= cap:
                raise _Stop("cap")
            est = max(st["seen"][rung], kscreen.DEFAULTS[rung]["claude"])
            if st["spend"] + est > budget + 1e-9:
                raise _Stop("budget")
        before = clock()
        try:
            res = run(setup, q)
        except kt.Pending:
            if setup["id"] not in st["pending"]:
                st["pending"].append(setup["id"])
            return None
        except Exception as e:  # a session that failed: the tick ends here with what it has
            raise _Stop("error", error=c.redact(f"{type(e).__name__}: {e}")[:ERROR_CHARS])
        res = res if isinstance(res, dict) else {}
        score = _number(res.get("score"))
        if hit:
            st["hits"] += 1
        else:
            claude, local = _number(res.get("claude")) or 0.0, _number(res.get("local")) or 0.0
            wall = _number(res.get("wall"))
            wall = max(clock() - before, 0.0) if wall is None else wall
            claude, local, wall = max(claude, 0.0), max(local, 0.0), max(wall, 0.0)
            st["spend"] += claude
            st["local"] += local
            st["seen"][rung] = max(st["seen"][rung], claude)
            st["pairs"][rung] += 1
            for key, v in (("pairs", 1), ("claude", claude), ("local", local), ("wall", wall)):
                rungs[rung][key] += v
        return score

    screened, full, survivors, common = {}, {}, [], []
    sub, every = scn[::2][:MAX_SCREEN], scn[:MAX_FULL]
    try:
        for s in cands:  # screen: every candidate on the subset
            got = []
            for sid in sub:
                v = go(s, "screen", sid)
                if v is None:
                    break
                got.append(v)
            if sub and len(got) == len(sub):
                screened[s["id"]] = _mean(got)
        keep = kscreen.halving([screened], kscreen.KEEP)[0] if screened else []
        survivors = [s for s in cands if s["id"] in keep or (s["id"] == live["id"] and s["id"] not in st["pending"])]
        for sid in every:  # full: the survivors on every scenario, one scenario for all of them before the next
            for s in survivors:
                if s["id"] not in st["pending"]:
                    v = go(s, "full", sid)
                    if v is not None:
                        full.setdefault(s["id"], {})[sid] = v
    except _Stop as e:
        st["stopped"], st["error"] = e.why, e.error
    ids = [s["id"] for s in survivors if s["id"] not in st["pending"]]
    # the units are compared on the scenarios every one of them was graded on
    common = [sid for sid in every if ids and all(sid in full.get(i, {}) for i in ids)]
    units = tuple(kl.Unit(i, len(common)) for i in ids)
    results = {i: _mean([full[i][sid] for sid in common]) for i in ids if common}
    choice = kl.select(kl.Level(k, units), results, floor)
    chosen, act = choice, None
    if choice == kl.NOT_ENOUGH_SIGNAL:
        reason = (f"{kl.NOT_ENOUGH_SIGNAL}: {len(common)} scenarios graded for {len(ids)} setups (floor {floor}), "
                  "or the best two tie; the live setup stays")
    elif choice == live["id"]:
        reason = f"the live setup {choice} holds on {len(common)} scenarios"
    else:
        s = next(x for x in cands if x["id"] == choice)
        why = f"level {k} round {rnd}: {choice} beat {live['id']} on {len(common)} scenarios ({results[choice]:.3f} vs {results.get(live['id'], float('nan')):.3f})"
        try:
            act = ks.adopt(p, level, s, why)["id"]
            reason = why
        except ValueError as e:
            chosen, reason = kl.NOT_ENOUGH_SIGNAL, f"{kl.NOT_ENOUGH_SIGNAL}: the adoption was refused ({e}); the live setup stays"
    row = {"level": k, "round": rnd, "at": c.now(), "live": live["id"], "chosen": chosen, "reason": reason, "act": act,
           "candidates": [s["id"] for s in cands], "survivors": ids, "pending": st["pending"], "graded": len(common),
           "scores": {"screen": screened, "full": results}, "pairs": st["pairs"], "hits": st["hits"], "spend": st["spend"],
           "local": st["local"], "wall": clock() - t0, "budget": budget, "cap": cap, "stopped": st["stopped"],
           "error": st["error"], "rungs": [r for r in rungs.values() if r["pairs"]]}
    return row


def tick(p, rnd, runner=None, dry_run=False, deadline=None, base=None, frac=lc.FRAC, clock=time.monotonic, depth=None,
         floor=FLOOR):
    """Tick every level due on round rnd (1-based, level 1's rounds) and return the rows of those ticked now, lowest level
    first. runner(setup, pair) -> {score, claude, local, wall} grades one pair (default: kalevala_trials.spans_run, which
    leaves a setup that was never live pending); deadline is an absolute time on clock; base is level 1's budget (default
    Kalevala's share of the day cap). A level whose row is on record for this round is skipped; a tick stopped by the
    deadline before it graded anything is returned but not recorded, so the round can be tried again.
    dry_run=True returns one projection row per level (kalevala_screen.project, at the rates the journal measured, each row
    with due: whether the level ticks on rnd) and writes nothing; only a dry run may name a depth."""
    lc.due(0, rnd)  # a round is a whole number of 0 or more
    if deadline is not None and _number(deadline) is None:
        raise ValueError("deadline must be a finite number on the clock's scale")
    n = _depth(p, depth, dry_run)
    base = _base(base)
    if dry_run:
        rows = kscreen.project(n, base, frac, kscreen.rates(rate_rows(p)))
        return [dict(r, due=lc.due(r["level"] - 1, rnd)) for r in rows]
    due = [k for k in range(2, n + 1) if lc.due(k - 1, rnd)]
    done = {(r.get("level"), r.get("round")) for r in journal(p)}
    due = [k for k in due if (k, rnd) not in done]
    if not due:
        return []
    scn = kt.scenarios(p)
    out = []
    for k in due:
        row = _level_tick(p, k, rnd, runner, deadline, base, frac, clock, floor, scn)
        if row["stopped"] == "deadline" and not row["hits"] and not any(row["pairs"].values()):
            out.append(row)  # nothing started: the round stays open
            continue
        _append(p, row)
        out.append(row)
    return out


def _text(x, n):
    return x[:n] if isinstance(x, str) else None


def levels_block(p):
    """What the page draws, one entry per level 1..depth ([] below depth 2, or when the manifest can't be read): level, the
    live setup id of the level below it that it tunes (None for level 1), round of its last tick (None when it has none),
    what it chose (a setup id or "not enough signal"), why, spend, time and cap. Every field is a bounded plain value."""
    try:
        depth = kalevala.load(p).get("depth", 2)
        depth = kl._depth(depth)
    except (OSError, ValueError, TypeError, AttributeError):
        return []
    if depth < 2:
        return []
    last = {}
    for r in journal(p):
        k, rnd = r.get("level"), r.get("round")
        if isinstance(k, int) and not isinstance(k, bool) and isinstance(rnd, int) and not isinstance(rnd, bool) and rnd >= 0:
            last[k] = r
    out = []
    for k in range(1, depth + 1):
        r = last.get(k, {})
        try:
            below = ks.live(p, k - 1)["id"] if k > 1 else None
        except (OSError, ValueError, KeyError, TypeError):
            below = None
        out.append({"level": k, "below": below, "round": r.get("round"), "chosen": _text(r.get("chosen"), SHOWN),
                    "reason": _text(r.get("reason"), 200), "spend": _number(r.get("spend")), "at": _text(r.get("at"), 40),
                    "cap": kl.cap(k)})
    return out
