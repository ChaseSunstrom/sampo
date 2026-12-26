"""Read-only Sampo audit of scheduler waits, folded prerequisites and literal closure checks.

Run with python3 -B scripts/sampo_fold_audit.py T-14235 [--root CHECKOUT].
Every edge points from waiter to prerequisite. Only the scheduler layer describes open_deps.
Each proposed redirect is [waiter, original depends_on ID]. It would point to a separate
review of the listed prerequisites, leaving all original checks with the downstream audit.
Roots are leaves in this snapshot. No task command runs and no result grants permission to close.
"""
import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import re
from types import SimpleNamespace

import sampo_batches as batches
import sampo_unblock
from sampo import core as c

_ID = r"T-[0-9]+"
_ANCESTOR = re.compile(rf"git merge-base --is-ancestor foreman/({_ID}) foreman/build")


def _criterion(ac):
    """Recognize only complete, literal verification forms. Mere references never add waits."""
    cmd = c.verify_of(ac.text) or ""
    if required := c.requires_done(cmd):
        return "requires_done", required
    if match := _ANCESTOR.fullmatch(cmd):
        return "ancestry", [match[1]]
    return "review", sorted(set(re.findall(r"\bT-[0-9]+\b", ac.text)))


def _folds(by):
    """Record each lookup in core's authoritative redirect walk, including intermediate drops."""
    paths = defaultdict(list)

    class Trace:
        def get(self, tid):
            trail.append(tid)
            return by.get(tid)

    for tid, b in sorted(by.items()):
        if b.status == "dropped":
            trail = []
            target = c.dependency_target(tid, Trace())
            if target in by and by[target].status in c.OPEN:
                paths[target].append(trail)
    return paths


def _waits(b, by):
    """Trace actual open_deps results to their original field, even on a batch member."""
    held = set(c.open_deps(b, by))
    members = c._live_members(b, by)
    seen = set()
    for source in [b, *members.values()]:
        for field in ("depends_on", "inferred_deps"):
            refs = source.meta.get(field) or []
            if not isinstance(refs, list) or not all(isinstance(d, str) and re.fullmatch(_ID, d) for d in refs):
                raise ValueError("invalid dependency list")
            # Ask core about one field at a time. Preserve host urgency and exclude internal waits.
            probe = source.copy()
            probe.meta.pop("inferred_deps" if field == "depends_on" else "depends_on", None)
            active = held.intersection(c._direct_deps(probe, by, guesses=source is b or b.priority != "urgent"))
            if source is not b:
                active.difference_update({b.id, *members})
            for ref in refs:
                target = c.dependency_target(ref, by) if field == "depends_on" else ref
                included = (target or ref) in active
                if included:
                    seen.add(target or ref)
                yield source.id, field, ref, target, included
    if seen != held:
        raise ValueError("unattributed scheduler wait")


def _split(root, edges, graph, cycles, required, retain):
    """Each distinct, direct two-way wait forces one redirect if the AC edges must stay.
    Decline indirect cases and recheck the entire reachable graph after the proposed split."""
    if not cycles:
        return None
    pairs = {(e["to"], e["source"]) for e in edges if e["from"] == root and e["layer"] == "requires_done"}
    redirect = sorted({(e["from"], e["via"]) for e in edges if e["layer"] == "scheduler"
                       and e["field"] == "depends_on" and e["to"] == root and e["source"] == e["from"]
                       and e["via"] != root and (e["from"], e["via"]) in pairs})
    if not redirect:
        return None
    prerequisites = {e["to"] for e in edges if e["from"] == root and e["layer"] != "requires_done"}
    if not prerequisites:
        return None
    after = {tid: set() for tid in graph}
    for e in edges:
        if (e["layer"] == "scheduler" and e["field"] == "depends_on" and e["source"] == e["from"]
                and (e["from"], e["via"]) in redirect):
            after[e["from"]].update(prerequisites)
        else:
            after[e["from"]].add(e["to"])
    if batches._cycles(after):
        return None
    return dict(redirect=[list(pair) for pair in redirect], prerequisites=sorted(prerequisites),
                keep_done=sorted(required), retain_criteria=retain, remaining_cycles=[])


def inspect(by, root):
    root = c.dependency_target(root, by)
    if root not in by or by[root].status not in c.OPEN:
        raise ValueError("expected an open audit task")
    folds = _folds(by)
    graph, scheduler, statuses = {}, {}, {}
    edges, inactive, criteria, paths, retain = [], [], [], [], []
    required, unresolved = set(), set()
    pending = {root}
    while pending:
        tid = min(pending)
        pending.remove(tid)
        graph[tid], scheduler[tid] = set(), set()
        statuses[tid] = by[tid].status
        paths.extend(folds[tid])
        for src in [tid, *(path[0] for path in folds[tid])]:
            b = by[src]
            for source, field, via, target, included in _waits(b, by):
                if field == "depends_on" and target not in by:
                    # A missing explicit dependency may be archived. A partial snapshot cannot tell.
                    unresolved.add(via)
                    continue
                if not included:
                    inactive.append(dict(source=source, field=field, via=via))
                    continue
                if target not in by or by[target].status not in c.OPEN:
                    unresolved.add(via)
                    continue
                edges.append({"from": tid, "source": source, "field": field, "via": via, "to": target,
                              "layer": "scheduler" if src == tid else "folded"})
                if src == tid:
                    scheduler[tid].add(target)
                graph[tid].add(target)
            for ac in b.acceptance():
                kind, ids = _criterion(ac)
                if tid == root:
                    retain.append([src, ac.n])
                if tid == root or src != tid or kind != "review":
                    criteria.append(dict(source=src, number=ac.n, kind=kind, ids=ids, checked=ac.checked))
                if kind != "requires_done":
                    continue
                for target in ids:
                    if tid == root:
                        required.add(target)
                    status = by[target].status if target in by else "missing"
                    statuses[target] = status
                    if status == "done":
                        continue
                    if status not in c.OPEN:  # a dropped replacement never satisfies a literal status: done
                        unresolved.add(target)
                        continue
                    edges.append({"from": tid, "source": src, "field": "acceptance", "number": ac.n,
                                  "to": target, "layer": kind})
                    graph[tid].add(target)
        pending.update(graph[tid] - graph.keys())
    cycles = batches._cycles(graph)
    proposal = None if unresolved else _split(root, edges, graph, cycles, required, retain)
    return dict(root=root, folds=paths, edges=edges, inactive=inactive, criteria=criteria, statuses=statuses,
                scheduler_cycles=batches._cycles(scheduler), audit_cycles=cycles,
                roots=sorted(t for t in graph if not graph[t]), unresolved=sorted(unresolved), proposal=proposal)


def snapshot(repo, root):
    # Use only the non-mutating task reader. No project discovery, indexes, lane access or locks.
    project = Path(os.path.abspath(repo)) / "state/projects/foreman-4a056f"
    return inspect(sampo_unblock.snapshot(SimpleNamespace(dir=project)), root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        print(json.dumps(snapshot(args.root, args.task), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        parser.error("expected an open task in a readable, unambiguous Sampo snapshot")
