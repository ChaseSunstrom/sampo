"""T-4997 (slice of T-3112): the local arm gate. A local writer joins a work type only when its gate-pass rate and its pick
rate both clear the strongest other writer's by a bar; every decision is recorded to <state>/worksarm/decisions.jsonl.
Pure over the stats it is given: {type: {writer: {"local": bool, "made", "passed", "shown", "picked"}}}, where made and
passed count a writer's pieces and the ones that passed the type's gates, and shown and picked count the user picks that
offered the writer's piece and the ones that chose it. Each rate is held to the strongest other writer on that rate (local
ones included): the highest gate rate and, separately, the highest pick rate, ties going to the other rate, then the
first name. The bar for each comparison comes from the picks: the two pick samples' worst-case standard error, Z of it
(a lead smaller than the noise in the picks is not a lead), so it shrinks as picks pile up, and without picks there is
no bar and nobody joins. A writer booked as joined that stops qualifying is booked as a non-join on the next run. A
model advises here: the record only says who may write; no close or merge reads it. Reading the writer loop store
(T-3110) and the night job's use of members() are later slices."""
import json
import math
import os

from sampo import core as c

Z = 1.64  # one-sided 95%: a lead beyond this many standard errors is not the picks' noise
MIN_PICKS = 5  # fewer picks than this behind either rate and nothing joins
NAME_CAP = 80
MAX_TYPES, MAX_WRITERS = 500, 64  # a stats file past these is cut (the result says by how much), not read without end
MAX_COUNT = 10 ** 12  # a count past this is a corrupt stat (unreadable), not a number to divide by
MIN_RUNS = 5  # fewer gate runs than this behind either gate rate and nothing joins; its own floor, since bar() has no gate-run term
LOG = os.path.join("worksarm", "decisions.jsonl")
KEYS = ("type", "writer", "joined", "why", "gate", "pick", "bar", "vs", "vs_gate", "vs_pick_by", "vs_pick", "n", "vs_n")


def decisions_path():
    return os.path.join(c.state_dir(), LOG)


def bar(n, m):
    """The margin a rate must lead by given n and m picks behind the two rates; None when either has none."""
    if not n or not m or n < 0 or m < 0:
        return None
    return round(Z * math.sqrt(0.25 / n + 0.25 / m), 4)


def _count(x):
    return isinstance(x, int) and not isinstance(x, bool) and 0 <= x <= MAX_COUNT


def _stat(x):
    """x as (made, passed, shown, picked) ints, or None when it is not a consistent set of counts."""
    if not isinstance(x, dict):
        return None
    got = tuple(x.get(k) for k in ("made", "passed", "shown", "picked"))
    if not all(_count(v) for v in got) or got[1] > got[0] or got[3] > got[2]:
        return None
    return got


def _rates(s):
    made, passed, shown, picked = s
    return (passed / made if made else None), (picked / shown if shown else None), shown


def _strongest(writers, me):
    """(the other writer with the highest gate rate, the other writer with the highest pick rate, how many other writers
    there are, the first other writer whose stats are unreadable or else the first that has no gate runs, or None). Each
    rival is (name, gate, pick, picks shown, gate runs); the pick rival is None when no other writer has picks. Ties go
    to the other rate, then the first name."""
    others = [n for n in writers if n != me]
    rows, idle = [], None
    for n in sorted(others, key=str):
        s = _stat(writers[n])
        if s is None:
            return None, None, len(others), n
        if s[0] == 0:
            if idle is None:
                idle = n
            continue
        g, p, shown = _rates(s)
        rows.append((n, g, p, shown, s[0]))
    if idle is not None:
        return None, None, len(others), idle
    if not rows:
        return None, None, 0, None
    gate = min(rows, key=lambda r: (-r[1], -(r[2] or 0), str(r[0])))
    picked = [r for r in rows if r[2] is not None]
    pick = min(picked, key=lambda r: (-r[2], -r[1], str(r[0]))) if picked else None
    return gate, pick, len(others), None


def _row(kind, writer, joined, why, mine=None, rival=None, b=None):
    row = dict.fromkeys(KEYS)
    row.update(type=c.fit(str(kind), NAME_CAP), writer=c.fit(str(writer), NAME_CAP), joined=joined, why=why, bar=b)
    if mine:
        row.update(gate=round(mine[0], 4), pick=round(mine[1], 4), n=mine[2])
    if rival:  # (gate leader, its gate rate, pick leader, its pick rate, its picks shown): each name beside its own rate
        row.update(vs=c.fit(str(rival[0]), NAME_CAP), vs_gate=round(rival[1], 4), vs_pick_by=c.fit(str(rival[2]), NAME_CAP),
                   vs_pick=round(rival[3], 4), vs_n=rival[4])
    return row


def decide(kind, writers, name):
    """Whether local writer `name` may write work type `kind`, from writers {name: stats}: a row of KEYS with joined and
    why. It joins only when its gate-pass rate and its pick rate each lead the strongest other writer's by the bar."""
    writers = writers if isinstance(writers, dict) else {}
    if name not in writers:
        return _row(kind, name, False, "no stats for this writer")
    me = writers[name]
    if not isinstance(me, dict) or me.get("local") is not True:
        if isinstance(me, dict) and _stat(me) is not None:
            return _row(kind, name, False, "not local: the gate decides only for local writers")
        return _row(kind, name, False, "stats unreadable")
    s = _stat(me)
    if s is None:
        return _row(kind, name, False, "stats unreadable")
    g, p, shown = _rates(s)
    if s[0] == 0:
        return _row(kind, name, False, "no gate runs yet")
    if shown == 0:
        return _row(kind, name, False, "no picks yet")
    mine = (g, p, shown)
    grival, prival, others, bad = _strongest(writers, name)
    if bad is not None:
        if _stat(writers[bad]) is None:
            return _row(kind, name, False, f"rival stats unreadable: {c.fit(str(bad), NAME_CAP)}", mine)
        return _row(kind, name, False, f"rival has no gate runs: {c.fit(str(bad), NAME_CAP)}", mine)
    if prival is None:
        return _row(kind, name, False, "no other writer with picks to compare with" if others else "no other writer to compare with",
                    mine)
    # each rate is held to the strongest other writer on that rate, so one rival cannot hide another's lead
    vs = (grival[0], grival[1], prival[0], prival[2], prival[3])
    picks = min(shown, grival[3], prival[3])
    runs = min(s[0], grival[4], prival[4])
    miss = []
    if picks < MIN_PICKS:
        miss.append(f"too few picks ({picks} < {MIN_PICKS}) to tell a lead from noise")
    if runs < MIN_RUNS:
        miss.append(f"too few gate runs ({runs} < {MIN_RUNS}) to trust a gate rate")
    if miss:
        return _row(kind, name, False, " and ".join(miss), mine, vs, bar(shown, min(grival[3], prival[3])))
    bg, bp = bar(shown, grival[3]), bar(shown, prival[3])
    if round(g - grival[1], 9) < bg:
        miss.append(f"gate rate {g:.2f} vs {grival[0]}'s {grival[1]:.2f} (bar {bg:.2f})")
    if round(p - prival[2], 9) < bp:
        miss.append(f"pick rate {p:.2f} vs {prival[0]}'s {prival[2]:.2f} (bar {bp:.2f})")
    b = max(bg, bp)
    if miss:
        return _row(kind, name, False, "; ".join(miss) + ": lead under the bar", mine, vs, b)
    return _row(kind, name, True, f"gate {g:.2f} and pick {p:.2f} lead {grival[0]}'s gate {grival[1]:.2f} and {prival[0]}'s "
                f"pick {prival[2]:.2f} by at least the bars {bg:.2f} and {bp:.2f}", mine, vs, b)


def decide_all(stats):
    """Every local writer of every type in stats, decided: kinds, then writers, in name order. [] for stats that are
    not a dict; types and writers past MAX_TYPES and MAX_WRITERS are left out."""
    return _decide(stats)[0]


def _decide(stats):
    out, cut = [], 0
    if not isinstance(stats, dict):
        return out, cut
    kinds = sorted(stats, key=str)
    cut += max(0, len(kinds) - MAX_TYPES)
    for kind in kinds[:MAX_TYPES]:
        writers = stats[kind]
        if not isinstance(writers, dict):
            continue
        names = sorted(writers, key=str)
        cut += max(0, len(names) - MAX_WRITERS)
        names = names[:MAX_WRITERS]
        kept = {n: writers[n] for n in names}
        for n in names:
            if isinstance(kept[n], dict) and kept[n].get("local") is True:
                try:
                    out.append(decide(kind, kept, n))
                except Exception:  # one bad entry must not take the other decisions down with it
                    out.append(_row(kind, n, False, "decision failed: stats unusable"))
    return out, cut


def _same(a, b):
    return all(a.get(k) == b.get(k) for k in KEYS)


def _latest(path):
    """{(type, writer): its newest row} from one streaming pass over the whole record; a torn or foreign line is skipped."""
    out = {}
    try:
        f = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return out
    with f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r, dict) and isinstance(r.get("type"), str) and isinstance(r.get("writer"), str):
                out[(r["type"], r["writer"])] = r
    return out


def run(stats, write=True, wait=5.0):
    """Decide every local writer in stats and record each decision that differs from the newest one booked for that type
    and writer (a second run on the same stats records nothing). A writer booked as joined that is no longer decided
    here (its row is gone, its type is gone, or it is no longer local) is decided again against the stats and booked
    as the non-join it now is. {"decided": [rows], "recorded": [rows], "cut": n left out by the size caps, "reason": why
    nothing was written when the lock stayed busy for `wait` seconds}. write=False decides only."""
    decided, cut = _decide(stats)
    out = {"decided": decided, "recorded": [], "cut": cut, "reason": ""}
    if not write:
        return out
    path = decisions_path()
    if not decided and not os.path.exists(path):
        return out
    try:
        with c.lock(os.path.dirname(path), timeout=wait):  # two runs at once book a decision once
            last = _latest(path)
            rows = list(decided)
            have = {(d["type"], d["writer"]) for d in decided}
            raw_kinds = {c.fit(str(k), NAME_CAP): k for k in stats} if isinstance(stats, dict) else {}
            for (kind, writer), r in sorted(last.items()):
                if r.get("joined") is not True or (kind, writer) in have:
                    continue
                rk = raw_kinds.get(kind)
                writers = stats[rk] if rk is not None and isinstance(stats[rk], dict) else {}
                rn = {c.fit(str(n), NAME_CAP): n for n in writers}.get(writer, writer)
                rows.append(decide(kind, writers, rn))
            for d in rows:
                old = last.get((d["type"], d["writer"]))
                if old is not None and _same(old, d):
                    continue
                row = dict(d, at=c.now())
                c.append_line(path, json.dumps(row))
                out["recorded"].append(row)
    except c.LockTimeout as e:  # a busy lock books nothing: the next run decides the same again
        out["reason"] = str(e)
    return out


def members():
    """{type: [writers]} whose newest recorded decision is a join."""
    out = {}
    for (kind, writer), r in sorted(_latest(decisions_path()).items()):
        if r.get("joined") is True:
            out.setdefault(kind, []).append(writer)
    return out
