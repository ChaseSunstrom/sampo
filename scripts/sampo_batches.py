"""Read-only analysis of Sampo batch waits. The proposed schedule changes no task, branch or proof."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin/lib"))
from sampo import core as c  # noqa: E402


def _marked(b):
    return (b.status not in ("planned", "captured") or any(b.meta.get(k) for k in (
        "lane", "builder", "lane_branch", "lane_stop", "hand_close", "accepted_tip", "reviewed_tip", "base",
        "confirm", "merged")) or bool(b.evidence()) or any(x.done for x in b.steps())
        or any(x.checked for x in b.acceptance()))


def _cycles(graph):
    # Process in stable ID order. Only report edges joining open tasks in this snapshot.
    return sorted(c._cycles({k: sorted(d for d in deps if d in graph) for k, deps in sorted(graph.items())}))


def _outside_roots(graph, affected, by, *, through=False):
    """Follow only paths leaving a circular wait. Count one vote per waiting unit, even in a diamond.
    Blocked, claimed and already reviewed roots are diagnostic targets, never a dispatch decision."""
    consumers = {}
    for start in sorted(affected):
        seen = set()
        pending = list(graph[start])
        while pending:
            tid = pending.pop()
            if tid in seen or (not through and tid in affected) or tid not in graph:
                continue
            seen.add(tid)
            if graph[tid]:
                pending.extend(graph[tid])
            else:
                consumers.setdefault(tid, []).append(start)
    return [{"id": tid, "status": by[tid].status, "waiters": ids}
            for tid, ids in sorted(consumers.items(), key=lambda item: (-len(item[1]), item[0]))]


def ownership(by):
    """Validate both sides of open batch membership before using a host as one unit."""
    hosts = {k: b for k, b in by.items() if b.status in c.OPEN and b.meta.get("batch")}
    owner, members = {}, {}
    for h, b in hosts.items():
        members[h] = set()
        for tid in b.meta["batch"]:
            if tid not in by or tid == h or tid in hosts:
                raise ValueError("incomplete or nested batch")
            if by[tid].status in c.CLOSED:
                continue
            if tid in owner or by[tid].meta.get("batched_in") != h:
                raise ValueError("inconsistent ownership")
            owner[tid] = h
            members[h].add(tid)
    for tid, b in by.items():
        if b.status in c.OPEN and c.batched(b, by) and tid not in owner:
            raise ValueError("incomplete membership")
    return hosts, owner, members


def _review(current, members, waits, by):
    """Rank reviews, never grant dispatch. Count a host's obligations once per upstream root.
    Keep unresolved explicit waits on blocked or assigned siblings out of the root list."""
    held = {h: sorted(ds) for h, group in members.items() if (ds := waits[h] & group)}
    graph = dict(current)
    for h, ids in held.items():
        graph[h] = current[h].union(ids)
    starts = {h for h, group in members.items() if group}
    roots = []
    for row in _outside_roots(graph, starts, by, through=True):
        count = sum(len(members[h]) for h in row["waiters"])
        roots.append(dict(id=row["id"], status=row["status"], hosts=len(row["waiters"]), members=count))
    roots.sort(key=lambda r: (-r["members"], -r["hosts"], r["id"]))

    # Textual checks only. Still compare each member's obligation, confirm command support,
    # then recheck ownership, scope and every gate against a fresh locked snapshot.
    groups, internal = {}, {}
    for h in sorted(starts):
        group = members[h]
        if cycles := _cycles({t: waits[t] & group for t in group}):
            internal[h] = cycles
        if graph[h] or by[h].status != "planned":
            continue
        counts = {}
        for tid in [h, *sorted(group)]:
            b = by[tid]
            if (_marked(b) or b.meta.get("builder_proc") or b.meta.get("worker_proc") or not b.meta.get("scope")
                    or any(d not in by for d in b.meta.get("depends_on") or ())):
                break
            checks = b.acceptance()
            if not checks or not all(c.verify_of(a.text) for a in checks):
                break
            counts[tid] = len(checks)
        else:
            groups[h] = counts
    return dict(diagnostic=True, prerequisites=roots, retained_member_holds=held,
                internal_cycles=internal, checks_to_compare=groups)


def inspect(by, *, review=False):
    """Project open_deps onto the hosts that can run. Try releasing members in memory only.
    A separated host remains as a verification step after its members and all its own prerequisites.
    A mutually dependent group of siblings can be scheduled together, subject to independent review.
    """
    hosts, owner, members = ownership(by)
    waits = {tid: set(c.open_deps(b, by)) for tid, b in by.items() if b.status in c.OPEN}

    def project(separate, together=()):
        # An intact host already carries effective member dependencies, including its urgency policy.
        unit = {tid: h for tid, h in owner.items() if h not in separate}
        for group in together:
            if owner[group[0]] in separate:
                unit.update(dict.fromkeys(group, group[0]))
        graph = {}
        for tid, deps in waits.items():
            if tid in owner and owner[tid] not in separate:
                continue
            key = unit.get(tid, tid)
            out = graph.setdefault(key, set())
            for dep in deps | (members[tid] if tid in separate else set()):
                target = unit.get(dep, dep)
                if target != key or dep == tid:  # only the work internal to a group can run together
                    out.add(target)
        return graph

    current = project(set())
    cycles = _cycles(current)
    affected = {tid for group in cycles for tid in group}
    candidates = affected.intersection(hosts)
    protected = {h for h in candidates if _marked(by[h]) or any(_marked(by[t]) for t in members[h])}
    base = dict(outside_roots=_outside_roots(current, affected, by),
                open_batches=len(hosts), open_units=len(current), cycles=cycles, affected_batches=len(candidates),
                affected_members=sum(len(members[h]) for h in candidates), recorded_work=sorted(protected),
                additional_holds={h: sorted(extra) for h in sorted(hosts)
                                  if (extra := waits[h] - set(c._direct_deps(hosts[h], by)))})
    if review:
        base["review"] = _review(current, members, waits, by)
    if not candidates:
        return dict(base, preview=None)
    expanded = _cycles(project(candidates))
    siblings = [g for g in expanded if len(g) > 1 and owner.get(g[0]) in candidates
                and all(owner.get(tid) == owner[g[0]] for tid in g)]
    remaining = _cycles(project(candidates, siblings))
    if remaining:
        return dict(base, preview=None, unresolved=remaining)
    # Greedy, not a minimum cut. Prefer keeping hosts with recorded work intact.
    separate = set(candidates)
    for host in sorted(candidates, key=lambda h: (h not in protected, -len(members[h]), h)):
        trial = separate - {host}
        if not _cycles(project(trial, siblings)):
            separate = trial
    together = [g for g in siblings if owner[g[0]] in separate]
    final = project(separate, together)
    return dict(base, preview=dict(
        separate=sorted(separate), review_first=sorted(separate & protected), together=together,
        remaining_cycles=_cycles(final), retained_verification_steps=len(separate),
        open_units=len(final), free_of_known_dependencies=sum(not deps for deps in final.values())))


def snapshot(tasks, *, review=False):
    """Never interpret unreadable or ambiguous records as resolved dependencies."""
    try:
        if tasks.is_symlink() or not tasks.is_dir():
            return None
        by = {}
        for path in sorted(tasks.glob("T-*-*.md")):
            if path.is_symlink() or not path.is_file():
                return None
            b = c.Brief.parse(path.read_text(encoding="utf-8"), str(path))
            if (not re.fullmatch(r"T-[0-9]+", b.id) or not path.name.startswith(b.id + "-")
                    or b.id in by or b.status not in c.OPEN | c.CLOSED):
                return None
            by[b.id] = b
        return inspect(by, review=review) if by else None
    except (OSError, ValueError, AttributeError, TypeError, KeyError, RecursionError):
        return None


# Offline workflow export. The launcher can disappear between dispatch and its final reduce.
# Read each terminal record once. Only emit validated identifiers, counts and dispositions.
def read_archive(path, limit=8 << 20):
    import json
    with c.open_regular(path) as f:
        data = f.read(limit + 1)
    if len(data) > limit:
        raise ValueError("oversized workflow record")
    return json.loads(data)


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError("missing or invalid count")
    return value


def _manifest(args, labels, owners):
    if not isinstance(args, list) or not args:
        raise ValueError("missing workflow manifest")
    lanes = {}
    for arg in args:
        if not isinstance(arg, dict):
            raise ValueError("missing lane")
        name, host, members = arg.get("label"), arg.get("host"), arg.get("members")
        if (not isinstance(name, str) or not re.fullmatch(r"w[0-9]+-[a-z0-9-]{1,32}", name)
                or name in labels or not isinstance(members, list) or host not in members):
            raise ValueError("invalid or repeated lane")
        labels.add(name)
        for task in members:
            if not isinstance(task, str) or not re.fullmatch(r"T-[0-9]{1,12}", task) or task in owners:
                raise ValueError("invalid or overlapping member")
            owners.add(task)
        lanes[name + " " + host] = dict(label=name, host=host, members=members, outcome="no_start", claimed=None)
    return lanes


def workflow_report(archives):
    """Account for every requested lane. Claims are self reports, never close or dispatch instructions."""
    out = {"lanes": [], "tokens": 0, "tool_calls": 0}
    labels, owners = set(), set()
    for record in archives:
        if not isinstance(record, dict) or record.get("status") not in ("killed", "failed", "completed"):
            raise ValueError("expected a terminal workflow")
        lanes = _manifest(record.get("args"), labels, owners)
        progress, logs = record.get("workflowProgress"), record.get("logs")
        if not isinstance(progress, list) or not isinstance(logs, list):
            raise ValueError("incomplete workflow data")
        seen = set()
        for e in progress:
            if not isinstance(e, dict):
                raise ValueError("malformed progress")
            if e.get("type") == "workflow_phase":
                continue
            k = e.get("label")
            if e.get("type") != "workflow_agent" or not isinstance(k, str) or k not in lanes or k in seen:
                raise ValueError("unmatched or repeated worker")
            seen.add(k)
            state = e.get("state")
            lanes[k].update(tokens=_count(e.get("tokens")), tool_calls=_count(e.get("toolCalls")),
                            outcome={"progress": "interrupted", "done": "returned", "failed": "failed",
                                     "queued": "queued"}.get(state, "unknown") if isinstance(state, str) else "unknown")
        if len(seen) != _count(record.get("agentCount")):
            raise ValueError("partial progress records")
        for line in logs:
            m = re.fullmatch(r"(w[0-9]+-[a-z0-9-]+ T-[0-9]+): ([0-9]+) built of ([0-9]+)", line) if isinstance(line, str) else None
            if not m:
                continue
            if m[1] not in seen:
                raise ValueError("report without matching agent")
            lane = lanes[m[1]]
            if (lane["claimed"] is not None or lane["outcome"] != "returned" or
                    int(m[3]) != len(lane["members"]) or int(m[2]) > int(m[3])):
                lane.update(outcome="disputed", claimed=None)
            else:
                lane["claimed"] = int(m[2])
        out["tokens"] += _count(record.get("totalTokens"))
        out["tool_calls"] += _count(record.get("totalToolCalls"))
        out["lanes"].extend(lanes.values())
    if not out["lanes"]:
        raise ValueError("no workflow lanes")
    return out


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description="Read terminal Sampo batch archives without starting a worker.")
    parser.add_argument("archives", type=Path, nargs="*")
    parser.add_argument("--review-tasks", type=Path, help="inspect Sampo tasks/ for batch prerequisites and check counts only")
    args = parser.parse_args()
    if bool(args.archives) == bool(args.review_tasks):
        parser.error("provide either workflow archives or --review-tasks TASKS")
    if args.review_tasks:
        result = snapshot(args.review_tasks, review=True)
        if result is None:
            parser.error("invalid or incomplete task snapshot")
        print(json.dumps(result, indent=2))
        sys.exit(0)
    try:
        print(json.dumps(workflow_report(read_archive(f) for f in args.archives), indent=2))
    except (OSError, ValueError, RecursionError):
        parser.error("invalid, missing, partial or overlapping archives. Review the source records before recovery.")
