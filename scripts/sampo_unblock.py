"""Plan the release of just enough queued work to let Sampo's batch hosts make progress.

The plan is pure. A released task retains its own checks. Its old host must verify those
checks too, but cannot close the task. Keep mutually dependent siblings together.
"""
import hashlib
import json
import os
import re
import stat
from pathlib import Path

import sampo_batches as batches
from sampo import bus, cli, core as c, pilotsig


def release_plan(by):
    """Refine the existing whole-host preview, protecting recorded work before saving other moves."""
    report = batches.inspect(by)
    if not report["cycles"]:
        return None
    draft = report["preview"]
    if not draft:
        raise ValueError("work cannot be separated without changing dependencies")
    affected = {tid for group in report["cycles"] for tid in group}
    owners = {t: h for h in affected for t in by[h].meta.get("batch") or [] if by[t].status in c.OPEN}
    selected = set(draft["separate"])
    joint = {t: group[0] for group in draft["together"] for t in group}
    free = {t for t in owners if owners[t] in selected}
    deps = {t: set(c.open_deps(by[t], by)) for t in affected | free}

    def circular(released):
        # A member joined back to a host moves every incoming edge back to that host.
        # Only a real sibling group can absorb its internal edges.
        graph = {joint.get(t, t): set() for t in affected | released}
        for t in affected | released:
            node = joint.get(t, t)
            if t in released:
                graph[owners[t]].add(node)
            for dep in deps[t]:
                target = joint.get(dep, dep) if dep in released else owners.get(dep, dep)
                if target in graph and (target != node or t not in joint or t == dep):
                    graph[node].add(target)
        return batches._cycles(graph)

    if circular(free):
        raise ValueError("unresolved binding in expanded graph")
    def priority(t):
        host = by[owners[t]]
        return (batches._marked(by[t]), bool(host.meta.get("accepted_tip")), bool(host.meta.get("lane")),
                bool(host.evidence()), owners[t] in report["recorded_work"], c.id_num(t))

    for t in sorted(free - set(joint), key=priority, reverse=True):
        if not circular(free - {t}):
            free.remove(t)
    # Never leave one active member in a manual batch. Its host remains the final verifier.
    for h in selected:
        kept = [t for t in by[h].meta["batch"] if t in owners and t not in free]
        if len(kept) == 1 and any(owners[t] == h for t in free):
            free.add(kept[0])
    if circular(free):
        raise ValueError("single-member release would introduce a cycle")
    moves = {h: sorted(t for t in free if owners[t] == h) for h in sorted({owners[t] for t in free})}
    return dict(release=moves, together=draft["together"], review_hosts=sorted(set(moves) & set(report["recorded_work"])),
                review_members=sorted(t for t in free if batches._marked(by[t])))


def _eligible(b):
    if pilotsig.held(b) or bus.proc_state(b.meta.get("builder_proc")) not in (None, "stopped"):
        raise ValueError(f"{b.id} worker ownership unresolved")
    if (b.status != "planned" or not b.acceptance() or not b.steps() or b.meta.get("confirm")
            or any(b.meta.get(k) for k in ("accepted_tip", "reviewed_tip", "hand_close", "lead_claim", "merged",
                                           "explore", "run_batch", "run_contracts", "intake_batch", "lane_batch",
                                           "batch_verify", "returned_tip", "claude_pid"))):
        raise ValueError(f"{b.id} needs separate review")


def prepare(p, by, plan, ids):
    """Construct new brief objects. Check the real queue twice, including inferred ordering edges."""
    moves, groups = plan["release"], plan["together"]
    changed = set(moves).union(*moves.values())
    if len(ids) != len(groups) or set(ids) & set(by) or len(ids) != len(set(ids)):
        raise ValueError("fresh joint host ids required")
    after = dict(by)
    for t in changed:
        b = by[t]
        _eligible(b)
        # A parsed brief with a path appends log lines directly to disk.
        after[t] = c.Brief.parse(b.render())
        after[t].detached = True
    for h, members in moves.items():
        host = after[h]
        tagged = {a.text.partition(":")[0] for a in host.acceptance()}
        if not set(members) <= tagged:
            raise ValueError(f"{h} lacks member criteria")
        host.meta["batch_verify"] = members
        host.meta["depends_on"] = list(dict.fromkeys([*host.meta.get("depends_on", []), *members]))
        host.meta["batch"] = [t for t in host.meta["batch"] if t not in members]
        if not host.meta["batch"]:
            host.meta.pop("batch")
        host.append_log("batch cycle repair: wait for independent completion of " + ", ".join(members)
                        + ". Verify those results against the existing criteria. Do not redo their implementation.")
        for tid in members:
            b = after[tid]
            if (b.meta.get("batched_in") != h or tid not in by[h].meta["batch"]
                    or b.meta.get("lane") or b.meta.get("lane_branch") or b.meta.get("batch")):
                raise ValueError(f"{tid} independent assignment or membership changed")
            b.meta.pop("batched_in")
            b.append_log(f"batch cycle repair: released from {h}. It waits for this task and retains final verification.")
    for new, group in zip(ids, groups, strict=True):
        members = [after[t] for t in group]
        if any(t not in changed or c.intake_assigned(b) or b.evidence() or not b.verify_cmds()
               for t, b in zip(group, members)):
            raise ValueError("joint work requires independent unstarted members with checks")
        host = c.Brief.new(new, "Joint verification and implementation of " + ", ".join(group),
                           members[0].type, max((b.tier for b in members), key=c.TIER_EFFORT.get),
                           raw=cli._batch_raw(members), source="user" if any(b.meta.get("source") == "user"
                           for b in members) else members[0].meta.get("source", "self"),
                           scope=sorted({x for b in members for x in b.meta.get("scope") or []}),
                           priority="urgent" if any(b.priority == "urgent" for b in members) else "normal",
                           depends=sorted({x for b in members for x in b.meta.get("depends_on") or []} - set(group)),
                           status="planned")
        host.meta["asked"] = "derived"
        cli._fill_host(p, host, members, group)
        for b in members:
            b.meta["batched_in"] = new
            b.append_log(f"batched into {new} with mutually dependent siblings")
        after[new] = host
    if batches.inspect(after)["cycles"] or c.order_queue(list(after.values()))[1]:
        raise ValueError("result still contains cycles")
    for tid in changed:
        old, new = by[tid], after[tid]
        if (cli._member_contract(old) != cli._member_contract(new) or old.status != new.status
                or old.evidence() != new.evidence() or old.verify_cmds() != new.verify_cmds()
                or not set(old.meta.get("depends_on") or []) <= set(new.meta.get("depends_on") or [])):
            raise ValueError(f"contract changed on {tid}")
    return {t: after[t] for t in sorted(changed | set(ids))}


def fingerprint(by, plan):
    keys = sorted(set(plan["release"]).union(*plan["release"].values()))
    rows = [plan, [(t, hashlib.sha256(by[t].render().encode()).hexdigest()) for t in keys]]
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()


def _current(path):
    try:
        mode = path.lstat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(mode.st_mode) or mode.st_nlink != 1 or mode.st_uid != os.getuid():
        raise ValueError("unsafe task file")
    return path.read_bytes().decode()


def snapshot(p):
    root = Path(p.dir) / "tasks"
    if root.resolve() != root or not root.is_dir():
        raise ValueError("unsafe task directory")
    by = {}
    for path in sorted(root.glob("T-*-*.md")):
        b = c.Brief.parse(_current(path), str(path))
        if (not re.fullmatch(r"T-[0-9]+", b.id) or not path.name.startswith(b.id + "-")
                or b.id in by or b.status not in c.OPEN | c.CLOSED):
            raise ValueError("invalid task index")
        by[b.id] = b
    return by


def _file(root, tid, name):
    if not (re.fullmatch(r"T-[0-9]+", tid) and name == Path(name).name and
            name.startswith(tid + "-") and name.endswith(".md") and root.resolve() == root):
        raise ValueError("invalid journal path")
    return root / name


def save_plan(p, by, changes, folder):
    """Durable before images and checked replacements. Caller holds project and log locks."""
    tasks = Path(p.dir) / "tasks"
    journal = {}
    for tid, new in changes.items():
        old = by.get(tid)
        name = Path(old.path).name if old else f"{tid}-joint-verification.md"
        path = _file(tasks, tid, name)
        before = old.render() if old else None
        if _current(path) != before or c.Brief.parse(new.render(), str(path)).id != tid:
            raise ValueError("brief changed before staging")
        journal[tid] = [name, before, new.render()]
    folder.mkdir(mode=0o700)
    contents = json.dumps([p.slug, journal], ensure_ascii=False)
    c.write_atomic(str(folder / "tasks.json"), contents, mode=0o600)
    return hashlib.sha256(contents.encode()).hexdigest()


def publish(p, folder, digest, *, undo=False):
    """Refuse edits since staging, even on recovery. Reapplying after a crash is idempotent."""
    contents = _current(folder / "tasks.json")
    if not contents or hashlib.sha256(contents.encode()).hexdigest() != digest:
        raise ValueError("unrecognized journal")
    owner, changes = json.loads(contents)
    if owner != p.slug:
        raise ValueError("wrong project")
    tasks = Path(p.dir) / "tasks"
    writes = []
    for tid, (name, before, after) in changes.items():
        path = _file(tasks, tid, name)
        old, new = (after, before) if undo else (before, after)
        now = _current(path)
        if now == new:
            continue
        if now != old:
            raise ValueError(f"{tid} changed since staging")
        writes.append((path, old, new))
    for path, old, new in writes:
        if _current(path) != old:
            raise ValueError("concurrent task update")
        if new is None:
            # The only removable item is our unchanged, newly allocated joint host. Retain it.
            os.rename(path, folder / path.name)
        else:
            c.write_atomic(str(path), new, mode=0o600)
        if _current(path) != new:
            raise ValueError("task write did not persist")
    return len(writes)
