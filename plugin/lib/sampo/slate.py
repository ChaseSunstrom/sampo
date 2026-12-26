"""T-13515: a standing list of batches that refills itself, so the runner always has related work in hand without the lead.
`sampo run --slate K` (kept with --save, 0 turns it off) keeps K batches open: when one is done, blocked or dropped, the
next pass makes the next one from the list, and the runner builds, reviews and lands it like any other task (finished lanes
land together in the land's trains). The list is ranked by leverage: groups of related tasks from queue and inbox
(core.related_groups), the ones whose tasks scored highest in the daily ranking (T-12182) first. Below K groups it is made
again. An urgent task is never put in a batch: it goes alone, and first. No model is called here. Stdlib only."""
import json
import os
import time

from sampo import core as c

FILE = "slate.json"
SIZE = 10  # tasks in one batch, at most; the brief's size cap (cli._split_batch) may make it smaller
MIN_SCORE = 3  # a task scored below this stays a task of its own
POOL = 300  # the best-scored tasks looked at in one refill: the pairing is quadratic
REFILL_S = 900  # a list that is short but not empty is made again at most this often
EMPTY_S = 60  # ... and an empty one
WIDTH_MAX = 8
OK_FLAGS = (None, "", "ok")


def width(p, args=None):
    """The batches to keep open: --slate, else the kept choice, else 0 (off)."""
    n = getattr(args, "slate", None)
    if n is None:
        n = c.read_meta(p).get("run_slate")
    return max(0, min(n, WIDTH_MAX)) if type(n) is int else 0


def _read(p):
    try:
        with open(os.path.join(p.dir, FILE), encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = {}
    st = st if isinstance(st, dict) else {}
    for k in ("ready", "made", "used"):
        st[k] = st[k] if isinstance(st.get(k), list) else []
    return st


def _score(b):
    return c.compound_score(b) or c.COMPOUND_NEUTRAL


def _fits(b, by_id, used):
    return (b.status in ("captured", "planned") and b.tier in ("S", "M") and b.priority != "urgent"
            and not c.batched(b, by_id) and not b.meta.get("batch") and not b.meta.get("lane")
            and b.meta.get("compound_flag") in OK_FLAGS and _score(b) >= MIN_SCORE and b.id not in used)


def rank(briefs, used=()):
    """Groups of related open tasks, best first: by their mean score, then by how many tasks one brief read settles."""
    by_id, used = {b.id: b for b in briefs}, set(used)
    pool = sorted((b for b in briefs if _fits(b, by_id, used)), key=lambda b: (-_score(b), c.id_num(b.id)))[:POOL]
    groups = c.related_groups(pool, cap=SIZE)
    return sorted(groups, key=lambda g: (-sum(map(_score, g)) / len(g), -len(g), c.id_num(g[0].id)))


def keep(p, want, now=None):
    """One pass: the id of the batch made now, or None when `want` are open already or nothing related is left. A task
    is put in a batch once: one that came back from a batch is worked alone."""
    from sampo import cli
    if want <= 0:
        return None
    now = time.time() if now is None else now
    st, briefs = _read(p), c.load_briefs(p)
    by_id = {b.id: b for b in briefs}
    st["made"] = [t for t in st["made"] if t in by_id and by_id[t].status not in c.CLOSED and by_id[t].status not in c.SET_ASIDE]
    if len(st["made"]) >= want:
        return None
    used = set(st["used"])
    ready = [[t for t in g if t in by_id and _fits(by_id[t], by_id, used)] for g in st["ready"] if isinstance(g, list)]
    ready = [g for g in ready if len(g) > 1]
    age = now - float(st.get("at") or 0)
    if len(ready) < want and not 0 <= age < (REFILL_S if ready else EMPTY_S):
        ready, st["at"] = [[b.id for b in g] for g in rank(briefs, used)], now
    host = None
    while ready and host is None:
        group = ready.pop(0)
        for ids in cli._split_batch(p, [by_id[t] for t in group]):
            if len(ids) < 2:
                continue
            if host is not None:
                ready.insert(0, ids)  # the rest of a group too big for one brief is the next batch
                continue
            try:
                h, members = cli._make_batch(p, ids, None)
            except (c.PolicyError, cli.UsageError):  # a member moved on, or its rules keep it alone
                st["used"] = sorted(used := used | set(ids))
                continue
            host, best = h.id, max(_score(by_id[t]) for t in members)
            st["used"] = sorted(used := used | set(members))
            st["made"].append(host)
            cli.mutate(p, host, lambda x, best=best: x.meta.update(compound_score=best, compound_flag="ok",
                                                                   compound_why="a batch from the slate"),
                       "slate_batch", {"members": members})
    st["ready"] = ready[:50]
    st["used"] = [t for t in st["used"] if t in by_id and by_id[t].status not in c.CLOSED]
    c.write_atomic(os.path.join(p.dir, FILE), json.dumps(st, indent=1) + "\n", durable=False)
    return host
