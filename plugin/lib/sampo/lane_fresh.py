"""T-10727: waiting lanes stay fresh without the pilot. A lane that waits for a later train of a land was merge-checked
against trunk once, when the land sorted it; every train after that moves trunk, and the lane's clash with the new
trunk was read only at its own turn (the train parks it then, and its resolver starts after that train). The land asks
this module's sweep after each train and at its end: each waiting lane is read against the new trunk (git merge-tree,
no checkout, no ref moved), a conflicting one is parked at once and its resolver starts while the next train runs.

Pure logic with the git reads injected (the land passes `train._refused_clash` and its git diffs): nothing here runs a
process of its own, so the sweep never touches a work folder or a lane. The memo it keeps lives in the land.

  sweep       the lanes that conflict with trunk's new head, read within a time budget, each (tip, head) pair once
  fold_order  the waiting lanes folded onto one running tip in land order: a lane that clashes with an earlier waiting
              lane moves behind the clean ones
  reasons     the park reason a conflict gets (the one the land's sort writes)
  rerun_set   the test modules of a lane's own that depend on a file the land changed
"""
import time

SWEEP_BUDGET_S = 120.0  # one sweep's wall time: the lanes it did not reach are read at the next train's end
READ_S = 60  # the bound of one lane's read (a hung merge-tree is no one's verdict)
FOLD_BUDGET_S = 120.0  # one fold-order pass's wall time (the lanes it did not reach keep their order)


def reasons(branch, files, why):
    """The park reason of a lane that conflicts with trunk: the line the land's sort writes, so `lanes.stop_mark`, the
    pilot and `_park_kind` read it as any other conflict park."""
    from sampo import core as c
    return (f"conflicts with {branch}" + (f": {c.joinmore(files, 8)}" if files else "") + (f" ({why})" if why else ""))


def _parents(path):
    parts = path.split("/")
    return {"/".join(parts[:k]) for k in range(1, len(parts))}


def touches(moved, own):
    """True when a change to the files `moved` can conflict with a lane that changes the files `own`: they share a file,
    or one has a file where the other has a folder of that name (a/b.txt against a)."""
    if moved & own:
        return True
    return any(_parents(f) & own for f in moved) or any(_parents(f) & moved for f in own)


def sweep(cands, head, memo, refused, own_files=None, moved=None, budget=SWEEP_BUDGET_S, clock=time.monotonic):
    """[(lane id, the conflicted files, why)] of the lanes in `cands` [(id, tip)] whose tip conflicts with trunk at
    `head` (`refused(tip)`: None, or (files, why) as train._refused_clash gives them for HEAD). A (tip, head) pair is
    read once: `memo["seen"]` {id: (tip, head)} is stamped before the read, so a hung or failed read (any exception from
    `refused`) leaves the lane unparked and is not retried until the tip or the head moves (fails closed: the train
    still judges it at its turn). A lane clean at (tip, h0) is not read again at a later head when the files trunk
    changed between them (`moved(h0, head)`) touch none of the lane's own (`own_files(id, tip)`); either one unknown
    means a read. Reads are made within `budget` seconds, the lanes never read first, then the oldest read: those the
    budget did not reach are read at the next sweep."""
    seen, clean = memo.setdefault("seen", {}), memo.setdefault("clean", {})
    todo = []
    for tid, tip in cands:
        if not tip or seen.get(tid) == (tip, head):
            continue
        was = clean.get(tid)
        if was and was[0] == tip and was[1] != head and moved and own_files:
            try:
                gone, mine = moved(was[1], head), own_files(tid, tip)
            except Exception:  # noqa: BLE001 — a prefilter that cannot tell is a read
                gone = mine = None
            if gone is not None and mine is not None and not touches(set(gone), set(mine)):
                clean[tid] = (tip, head, was[2])
                seen[tid] = (tip, head)
                continue
        todo.append((tid, tip, was[2] if was and was[0] == tip else -1.0))
    todo.sort(key=lambda x: x[2])  # stable: never read (-1) first, then the oldest
    end, hits = clock() + budget, []
    for tid, tip, _ in todo:
        if clock() >= end:
            break
        seen[tid] = (tip, head)
        clean.pop(tid, None)  # a timeout must retire the prior clean result too
        try:
            got = refused(tip)
        except Exception:  # noqa: BLE001 — a hung or failed read parks nothing
            continue
        if got:
            hits.append((tid, list(got[0]), got[1]))
        else:
            clean[tid] = (tip, head, clock())
    return hits


def fold_order(ids, tips, head, fixed, fold, memo, budget=FOLD_BUDGET_S, clock=time.monotonic):
    """(the lanes in the order to train them, the lanes moved back): `ids` folded onto one running tip in their order
    (`fold(run, tip)` -> (status, the new running tip), train._fold: only a clean merge advances it). A lane whose merge
    onto the running tip conflicts is moved behind the others: it trains after the lanes it clashes with have landed,
    when trunk answers for it (the sweep parks it then if it still conflicts). A lane in `fixed` (an express lane, a lane
    named --first) keeps its place and still advances the running tip; a lane whose status is 'union' or 'error', or
    that the budget did not reach, stays where it is. Memoized on (ids, tips, head): the same queue is not folded twice."""
    key = (tuple(ids), tuple(tips.get(t, "") for t in ids), head, tuple(sorted(fixed & set(ids))))
    if memo.get("fold", (None,))[0] == key:
        return memo["fold"][1]
    run, keep, late, end = head, [], [], clock() + budget
    for tid in ids:
        tip = tips.get(tid)
        if not tip or not run or clock() >= end:
            keep.append(tid)
            continue
        try:
            st, nxt = fold(run, tip)
        except Exception:  # noqa: BLE001
            st, nxt = "error", run
        if st == "conflict" and tid not in fixed:
            late.append(tid)
            continue
        keep.append(tid)
        if st == "clean":
            run = nxt  # None (a commit git could not write) stops the folding: the rest keeps its order
    out = (keep + late, late)
    memo["fold"] = (key, out)
    return out


def rerun_set(own, dependents):
    """The test modules to rerun for a lane: those of `dependents` (module names whose tests depend on a file the land
    changed) that are the lane's own (`own`: core.own_test_modules, which may hold globs; None when it can't be told).
    [] when either is unknown: the train's gate still judges the lane."""
    from sampo import core as c
    if not own or not dependents:
        return []
    return sorted(m for m in dependents if c.is_own_test(m, own))
