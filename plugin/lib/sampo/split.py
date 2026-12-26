"""T-0709 (Frontier 09, first slice): a task too big for one session splits along the code's seams into child tasks,
and only a capsule comes back up. fm task split partitions the task's files over the work graph (fm graph: code,
co-change and test edges) so the cut between parts is light, and makes each part a child brief scoped to its files.
fm task capsule is a child's return to its parent: a bounded summary, never the transcript. A parent can't close while
a child is open (fmcli's done gate). Children run through the lanes and builders like any task, and can split again."""
import contextlib
import fnmatch
import json
import os
import re
import stat
import sys

from sampo import core as c

CAPSULE_LINES = 15
KINDS = {"uses": 1.0, "cochange": 1.0, "tests": 2.0}  # a test goes with what it tests


_PATHISH = re.compile(r"[\w.@+-]+(?:/[\w.@+-]+)*\.\w{1,8}")


def cited(b, tracked):
    """T-8994: the tracked files the parent's title and request name by path: a file the parent names is the parent's."""
    text = f"{b.title}\n{b.section('Raw request')}"
    known = set(tracked)
    return sorted({m.strip(".") for m in _PATHISH.findall(text)} & known)


def named_files(b, tracked):
    """T-8994: every tracked file the parent names: its scope entries (globs and folders) and the paths its request cites."""
    scope = b.meta.get("scope") or []
    hit = [f for f in tracked if any(fnmatch.fnmatch(f, g) or f.startswith(g.rstrip("*/") + "/") for g in scope)]
    return sorted(set(hit) | set(cited(b, tracked)))


def uncovered(b, tracked, covered):
    """The parent-named files that no child covers, sorted."""
    return sorted(set(named_files(b, tracked)) - set(covered))


def _files(p, b, given, tracked):
    from sampo import graph
    if given:
        return sorted(dict.fromkeys(given))
    scope = b.meta.get("scope") or []
    if scope:
        return named_files(b, tracked)
    # T-5830: a lane's worktree copy under .claude/worktrees/ is the repo's own files touched by a builder, never a part
    # of this one: filtered before the cut at 12, so the twelve are repo files
    ranked = [f for f, _ in graph.pack(p, b.title + " " + b.section("Interpretation"), top=10**6)
              if not _worktree_copy(f)]
    return sorted(set(ranked[:12]) | set(cited(b, tracked)))  # T-8994: a cited file is never cut by the twelve


def _worktree_copy(f):
    """True for a path inside a lane's worktree copy (T-5830): .claude/worktrees/ anywhere in the repo-relative path."""
    return "/.claude/worktrees/" in "/" + f


def _weights(p, files):
    from sampo import graph
    con = graph.db(p)
    marks = ",".join("?" * len(files))
    w = {}
    for s, d, k, _, x in con.execute(f"SELECT src, dst, kind, t, w FROM edges WHERE src IN ({marks}) AND dst IN "
                                     f"({marks})", (*files, *files)):
        if k in KINDS and s != d:
            key = tuple(sorted((s, d)))
            w[key] = w.get(key, 0) + KINDS[k] * (x or 1)
    return w


def partition(files, weights, k):
    """Agglomerative: merge the two most-linked groups (smallest first on ties) until k remain, no group past an even
    share plus one. ponytail: O(n³) over a task's files, fine to ~60; a real min-cut if tasks get bigger."""
    groups = [[f] for f in files]
    cap = -(-len(files) // max(k, 1)) + 1

    def link(g, h):
        return sum(weights.get(tuple(sorted((a, b))), 0) for a in g for b in h)
    while len(groups) > k:
        cands = [(link(g, h), -(len(g) + len(h)), i, j) for i, g in enumerate(groups) for j, h in enumerate(groups)
                 if i < j and len(g) + len(h) <= cap]
        if not cands:
            cap += 1
            continue
        _, _, i, j = max(cands)
        groups[i] += groups.pop(j)
    return [sorted(g) for g in groups], link


def task_split(p, args):
    from sampo import cli
    b = cli.need_brief(p, args.id)
    if b.status in c.CLOSED:
        raise cli.UsageError(f"{b.id} is {b.status}")
    tracked = c.git_paths(c._git(p.root, "ls-files", "-z", timeout=60, fail=None))
    if tracked is None:  # T-8994: no file list means no cover can be checked: refuse, never an empty list that covers nothing
        raise cli.UsageError(f"cannot list the repo's files (git ls-files failed), so {b.id}'s split can't be checked "
                             f"for uncovered files: try again")
    files = _files(p, b, args.files, tracked)
    if len(files) < 2:
        raise cli.UsageError(f"{b.id} has {len(files)} file(s) to split: give its scope (fm task set {b.id} "
                               f"scope=…) or --files")
    gap = uncovered(b, tracked, files)  # T-8994: a part nobody owns is a file nobody changes, and the parent still closes
    if gap:
        raise cli.UsageError(f"the parts leave {c.joinmore(gap, 8)} of {b.id}'s files uncovered ({len(gap)}): add "
                             f"them to --files, or narrow {b.id}'s scope or request to what the parts change")
    k = args.parts or min(4, max(2, -(-len(files) // 4)))
    weights = _weights(p, files)
    groups, link = partition(files, weights, k)
    seams = [(i, j, link(g, h)) for i, g in enumerate(groups) for j, h in enumerate(groups) if i < j and link(g, h)]
    children = []
    if not args.dry_run:
        with c.lock(p.dir):
            for i, g in enumerate(groups, 1):
                touching = [f"part {j + 1 if a == i - 1 else a + 1}" for a, j, _ in seams if i - 1 in (a, j)]
                raw = (f"Part {i} of {len(groups)} of {b.id} ({b.title}): change only {', '.join(g)}. "
                       + (f"It meets {', '.join(sorted(set(touching)))} at shared names: keep those interfaces as they "
                          f"are, or record the change in this task's Log so the parent sees it in the capsule. "
                          if touching else "")
                       + f"The parent's request: {c.fit(b.section('Raw request').replace('>', '').strip(), 600)}")
                kid = cli._create(p, f"{b.title} — part {i}: {c.fit(', '.join(os.path.basename(f) for f in g), 60)}",
                                    b.type, "S" if len(g) <= 3 else "M", "planned", raw=raw, scope=g)
                kid.meta["parent"] = b.id
                kid.add_step(f"change {c.fit(', '.join(g), 120)} and keep the parent's checks green")
                for n, v in b.verify_cmds():
                    if v:
                        kid.add_ac(f"the parent's check {n} still passes", v)
                c.save_brief(p, kid)
                children.append({"id": kid.id, "files": g})
            b = c.find_brief(p, b.id)
            # T-7150: the parent waits for its parts wherever a start is decided (queue, run, pool, lane brief): the parts
            # change its files, so a builder on it beside them does the work twice
            b.meta["depends_on"] = list(dict.fromkeys(list(b.meta.get("depends_on") or []) + [x["id"] for x in children]))
            b.append_log(f"split into {', '.join(x['id'] for x in children)} along the code's seams")
            c.save_brief(p, b)
            c.log_event(p, "task_split", task=b.id, data={"children": [x["id"] for x in children]},
                        session=cli.session())
            c.regen_views(p)
    else:
        children = [{"id": None, "files": g} for g in groups]
    text = (f"{b.id} split into {len(groups)} part(s) over {len(files)} files"
            + (" (dry run)" if args.dry_run else "") + ":\n"
            + "\n".join(f"  {x['id'] or f'part {i}'}: {', '.join(x['files'])}" for i, x in enumerate(children, 1))
            + ("\nSeams (links crossing parts): " + ", ".join(f"{i + 1}–{j + 1} {w:.1f}" for i, j, w in seams)
               if seams else "\nNo links cross the parts.")
            + ("" if args.dry_run else f"\nRun each in a lane (fm lane brief ID), read each one's fm task capsule; "
                                       f"{b.id} closes after its children."))
    return cli.out(args, {"children": children, "seams": [{"a": i + 1, "b": j + 1, "weight": w} for i, j, w in seams]},
                     text)


def open_children(p, b, briefs=None):
    return [k for k in briefs or c.load_briefs(p) if k.meta.get("parent") == b.id and k.status not in c.CLOSED]


def tick_named_steps(p, child):
    """T-3524: a child's close ticks the open step of another task that names it ('child T-N'), with the child's own
    passing runs as that step's proof. A parent whose steps are then all done says so; one with steps left names them.
    Returns one line per parent touched."""
    named = re.compile(rf"\bchild {re.escape(child.id)}\b")
    proof = [l for l in child.evidence() if c._RAN_MARK in l and '` → exit 0' in l]
    # T-6658 review: look first, lock after: a close that no step names takes no project lock at all
    names = [b.id for b in c.load_briefs(p) if b.id != child.id and b.status not in c.CLOSED
             and any(not s.done and named.search(s.text) for s in b.steps())]
    if not names:
        return []
    try:
        with c.lock(p.dir):
            return _tick_locked(p, child, named, proof, names)
    except c.LockTimeout:  # T-6658 review: a held project lock past its wait ticks nothing and says so, not an error
        return [f"{child.id}: no parent step ticked: the project lock was held past its wait; the parent step naming it is left for a hand tick"]


def _tick_locked(p, child, named, proof, names):
    out = []
    for tid in names:  # reread under the lock: what the unlocked look saw may have changed
        b = c.find_brief(p, tid)
        if b is None or b.status in c.CLOSED:
            continue
        steps = [s.n for s in b.steps() if not s.done and named.search(s.text)]
        if not steps:
            continue
        if not proof:
            out.append(f"{b.id}: step {', '.join(map(str, steps))} names child {child.id}, which left no passing run to carry")
            continue
        for n in steps:
            b.adopt_proof(child.id, n, proof)
        left = [s for s in b.steps() if not s.done]
        if not left and b.status in ("planned", "active"):  # T-6658 review round 2: all steps done, only its finish is left
            b.meta["status"] = "verifying"
        # T-3524 review: what is left goes in the Log too, since a land's close discards this function's stdout; a
        # parent whose steps are all done names its close there, so the Log shows it is ready for sampo task finish
        what = (f"left: {'; '.join(f'{s.n} {s.text}' for s in left)}" if left
                else f"every step is done: sampo task finish {b.id}")
        at = ', '.join(map(str, steps))
        b.append_log(f"steps {at} ticked by child {child.id}; {what}")
        c.save_brief(p, b)
        out.append(f"{b.id}: step {at} ticked by child {child.id}; {what}")
    return out


def task_capsule(p, args):
    """The child's return to its parent, at most CAPSULE_LINES lines: status, files and lines changed, verification,
    decisions, follow-ups and risks."""
    from sampo import cli
    b = cli.need_brief(p, args.id)
    commits = c._git(p.root, "log", "--format=%h", *c.trailer_grep(b.id), timeout=30).split()
    stat = (c._git(p.root, "show", "--numstat", "--format=", *commits, timeout=30) if commits else
            (c.task_diff(p.root, base, "--numstat") or "") if (base := c.task_base(p.root, b)) else "")
    changed = {}
    for row in stat.splitlines():
        a, d, f = (row.split("\t") + ["", "", ""])[:3]
        if f:
            x = changed.setdefault(f, [0, 0])
            x[0] += int(a) if a.isdigit() else 0
            x[1] += int(d) if d.isdigit() else 0
    grade, why = b.grade()
    log = b.section("Log").splitlines()
    pick = lambda pat: [re.sub(r"^- \S+ ", "", x) for x in log if re.search(pat, x, re.I)][-2:]
    lines = [f"{b.id} {b.status}: {b.title}" + (f" (part of {b.meta['parent']})" if b.meta.get("parent") else ""),
             "changed: " + (c.joinmore([f"{f} +{a}/-{d}" for f, (a, d) in sorted(changed.items())], 8) or "nothing yet")
             + (f" in {c.joinmore(commits, 3)}" if commits else ""),
             f"verification: {grade} ({why})"]
    lines += [f"decision: {c.fit(x, 140)}" for x in pick(r"decid|interface|seam|steer")]
    from sampo import lessonscore  # T-14996: a 'none:' placeholder is no lesson
    lines += [f"lesson: {c.fit(x, 140)}" for x in lessonscore.lesson_lines(b)[-1:]]
    lines += [f"follow-up: {c.fit(x.lstrip('- '), 140)}" for x in b.section("Follow-ups captured").splitlines()[-3:]
              if x.strip()]
    lines += [f"risk: {c.fit(x, 140)}" for x in pick(r"risk|block|fail|regress")]
    text = c.redact("\n".join(c.fit(x, 200) for x in lines[:CAPSULE_LINES]))
    return cli.out(args, {"id": b.id, "status": b.status, "files": changed, "commits": commits, "text": text}, text)


HOLDOUT_FILE = "holdout.json"
HOLDOUT_LOCK = ".holdout.lock"  # T-12593: its own lock, not the project's: recall runs under the project lock (focus does)


def _holdout_state(path):
    """(checked, held) id sets read from the manifest file; both empty when it is missing, None when it exists but is
    unreadable (T-10448 review: an unreadable manifest must never read as empty, or every id re-hashes under the
    current rule)."""
    def plain(name, flags):
        return os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)

    try:
        with open(path, encoding="utf-8", opener=plain) as fh:
            if not stat.S_ISREG(os.fstat(fh.fileno()).st_mode):
                return None
            got = json.load(fh)
        for field in ("checked", "ids"):
            values = got[field]
            if not isinstance(values, list) or not all(isinstance(x, str) and x for x in values):
                return None
        checked, held = set(got["checked"]), set(got["ids"])
        return (checked, held) if held <= checked else None
    except FileNotFoundError:
        return set(), set()
    except (OSError, ValueError, LookupError, TypeError, RecursionError):
        return None


def holdout_manifest(p, closed):
    """T-10448: the sorted ids of the closed tasks that bench.split_of holds out, frozen in the project's state. Each
    closed id is hashed once, the first time it is seen; the file keeps every id checked and every holdout id, and only
    grows, so a split never flips (not even if the hash rule changes later) and a holdout task stays out of recall and
    the brief-time Related section. `closed` is the ids of the finished tasks the caller holds."""
    path = os.path.join(p.dir, HOLDOUT_FILE)
    closed = {str(x) for x in closed}
    state = _holdout_state(path)
    if state is not None and not closed - state[0]:
        return sorted(state[1])  # nothing new to hash: the common call reads the file and takes no lock
    from sampo import bench  # lazy: bench is heavy, and a recall with no newly closed task never needs it
    # T-12593: the read and the write sit under the manifest's lock, so two calls can't each save a set that drops the
    # other's ids; the read is repeated under it, since another call may have saved meanwhile
    with _manifest_lock(p.dir) as locked:
        state = _holdout_state(path)
        if state is None:
            # T-10448 review: an unreadable manifest holds only the holdout ids, by the current rule, so recall keeps
            # every other finished task; the corrupt file is left as it is, and the warning says so on every call
            sys.stderr.write(f"sampo: {path} is unreadable: holdout tasks are held by the current hash rule until "
                             f"it is repaired or removed\n")
            return sorted(x for x in closed if bench.split_of(x) == "holdout")
        checked, held = state
        new = closed - checked
        if not new:
            return sorted(held)
        held |= {x for x in new if bench.split_of(x) == "holdout"}
        if not locked:
            sys.stderr.write(f"sampo: could not save {path}: manifest lock unavailable. "
                             "New holdout tasks will be hashed again on the next call.\n")
            return sorted(held)
        checked |= new
        try:
            c.write_atomic(path, json.dumps({"checked": sorted(checked), "ids": sorted(held)}) + "\n")
        except OSError as e:  # T-12593: warned, not raised: recall keeps working; this call's ids are right, and the next
            sys.stderr.write(f"sampo: could not save {path} ({e}): its new holdout tasks are hashed again on the next call\n")
        return sorted(held)


@contextlib.contextmanager
def _manifest_lock(folder):
    """Bound contention on the recall path. A failed lock permits reads only."""
    held = c.lock_wait(os.path.join(folder, HOLDOUT_LOCK), timeout=0.5)
    try:
        yield held is not None
    finally:
        if held is not None:
            held.close()
