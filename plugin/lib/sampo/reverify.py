"""T-1663: the re-verify queue. A commit made after a task closed that touches a file in that task's scope queues the
task's passing criteria checks; fm sentinel runs the queue first and captures a FIX naming the task when one fails.
State: reverify.json in the project's state dir, {"head": the last commit scanned, "queue": [entries], "test_gaps": {task: observation}}."""
import json
import os
import re

from sampo import core as c
from sampo import incident

PER_COMMIT = 5     # closed tasks one commit can queue (a CHANGELOG edit touches most tasks' scope)
MAX_COMMITS = 50   # commits read per scan: a long gap queues its newest changes, not the whole history
MAX_GAP_RECORDS = 100  # T-3491: recent observations only, never runnable work
MAX_QUEUE = 100    # entries kept; the oldest go first


def _path(p):
    return os.path.join(p.dir, "reverify.json")


def load(p):
    try:
        with open(_path(p), encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict) and isinstance(d.get("queue"), list):
            gaps = d.get("test_gaps")
            return {"head": str(d.get("head") or ""),
                    "test_gaps": gaps if isinstance(gaps, dict) else {},
                    "queue": [e for e in d["queue"] if isinstance(e, dict) and isinstance(e.get("cmd"), str)]}
    except (OSError, ValueError):
        pass
    return {"head": "", "queue": [], "test_gaps": {}}


def checks(b):
    """The criteria checks a closed task ran and passed (what fm sentinel reruns)."""
    return [line.split("`", 2)[1] for line in b.evidence()
            if line.startswith("- (ac ") and c._RAN_MARK in line and "` → exit 0" in line]


def _commits(root, last, head):
    """[(sha, unix time, subject, {Foreman-Task ids}, [files])] for last..head, newest first, merges skipped (their
    lane commits count); None when git failed (timeout, unknown commit), so the caller doesn't skip past them."""
    # -z: names come raw. The header is %x01, then sha, time, task ids and subject, tab-separated; the subject is the
    # rest of the header, so a tab in it survives.
    r = c._git(root, "log", "--no-merges", f"-n{MAX_COMMITS}", "-z", "--name-only",
               "--format=%x01%H%x09%ct%x09%(trailers:key=Sampo-Task,key=Foreman-Task,valueonly,separator=%x2C)%x09%s",
               f"{last}..{head}", "--", timeout=10, proc=True)
    log = c.git_log_names(r.stdout) if r.returncode == 0 else None
    if log is None:
        return None
    rows = []
    for header, files in log:
        sha, _, rest = header.partition("\t")
        ct, _, rest = rest.partition("\t")
        tasks, _, subject = rest.partition("\t")
        rows.append((sha, int(ct) if ct.isdigit() else 0, subject, {t.strip() for t in tasks.split(",") if t.strip()},
                     files))
    return rows


def _own(b, subject, tasks):
    """The commit is the task's own work: its Foreman-Task trailer, or, with no trailer, its id in the subject."""
    return b.id in tasks if tasks else b.id in subject and bool(re.search(rf"\b{re.escape(b.id)}\b", subject))


def scan(p):
    """Queue re-verify entries for the commits since the last scan; returns the whole queue. The first scan in a
    project, and one after history was rewritten or the branch switched (the last head isn't an ancestor), only records
    HEAD: no flood from history, no checks for commits that aren't on this tree. When git fails, nothing moves."""
    head = c._git(p.root, "rev-parse", "--verify", "-q", "HEAD").strip()
    previous = load(p)
    last = previous["head"]
    if not head or head == last:
        return previous["queue"]
    new, rows = [], []
    if last:  # the briefs and git read outside the lock: hooks wait on it
        anc = c._git(p.root, "merge-base", "--is-ancestor", last, head, timeout=10, proc=True).returncode
        if anc in (124, 127):  # timed out, or git can't run: try again next time
            return load(p)["queue"]
        rows = _commits(p.root, last, head) if anc == 0 else []  # 1: not an ancestor; 128: unknown (pruned)
        if rows is None:
            return load(p)["queue"]
    review, tracked = {}, None
    if rows:
        closed = []
        for b in c.load_briefs(p, include_archive=True):
            scope = b.meta.get("scope") or incident.scope(b)  # T-2388: an incident's files are its fix's
            ts = c.parse_ts(b.meta.get("updated")) if b.status == "done" and isinstance(scope, list) else None
            cmds = checks(b) if ts and scope else []
            if cmds:
                closed.append((int(ts.timestamp()), b, scope, cmds))
        closed.sort(key=lambda t: -t[0])  # the most recently closed first, under the per-commit cap
        for sha, at, subject, tasks, files in reversed(rows):
            # ponytail: "updated" stands in for the close time; a later edit to a done brief hides older commits
            hit, own = [], []
            changed = set(files)
            for closed_at, b, scope, cmds in closed:
                if _own(b, subject, tasks):
                    if len(own) < PER_COMMIT and (touched := [s for s in scope if isinstance(s, str) and s in changed]):
                        own.append((b, touched))
                elif len(hit) < PER_COMMIT and at >= closed_at and any(
                        c.glob_match(f, str(s)) for f in files for s in scope):
                    hit.append((b, cmds))
            # T-3491: a filename match is only a hint. Do no tree scan for unrelated or non-source changes.
            for b, touched in own:
                if not any(f.endswith(SOURCE_EXT) for f in touched):
                    continue
                if tracked is None:
                    tracked = _tracked_names(p)
                    if tracked is None:  # unreadable: no gap this scan; nothing moves, so the next scan reads it again
                        return load(p)["queue"]
                paths, names = tracked
                gaps = _untested([f for f in touched if f in paths], names)
                if gaps:
                    review.pop(b.id, None)
                    review[b.id] = {"sha": sha, "files": gaps[:5]}
            subject = c.defang(c.fit(c.plain(c.redact(subject)), 120))  # outside text: stored, then shown in a FIX
            new += [{"task": b.id, "cmd": cmd, "sha": sha, "subject": subject} for b, cmds in hit for cmd in cmds]
    with c.lock(p.dir):
        state = load(p)
        if state["head"] != last:  # another scan got here first
            queue = state["queue"]
        else:
            have = {(e.get("task"), e["cmd"]): e for e in state["queue"]}
            for e in new:
                key = e["task"], e["cmd"]
                if key in have:
                    # Keep the newest trigger while preserving queue order and the running timeout count.
                    have[key].update(e)
                else:
                    have[key] = e
                    state["queue"].append(e)
            for tid, note in review.items():
                state["test_gaps"].pop(tid, None)
                state["test_gaps"][tid] = note
            state["test_gaps"] = dict(list(state["test_gaps"].items())[-MAX_GAP_RECORDS:])
            state["head"], state["queue"] = head, state["queue"][-MAX_QUEUE:]
            c.write_atomic(_path(p), json.dumps(state, indent=1))
            queue = state["queue"]
    return queue


SOURCE_EXT = (".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".rb", ".java", ".sh")


def _tracked_names(p):
    """Tracked paths and test basenames, read once; None when git can't list them, so no gap is judged from a list
    that is missing."""
    listed = c.git_paths(c._git(p.root, "ls-files", "-z", timeout=10, fail=None))
    if listed is None:
        return None
    paths = set(listed)
    return paths, {os.path.basename(f) for f in paths}


def _untested(scope, names):
    """T-3491: the scope's literal source files with no test file of their own name (test_<stem>, <stem>_test, <stem>.test
    or <stem>.spec, same extension) among the tracked basenames `names`."""
    gaps = []
    for s in scope:
        f = str(s).strip().rstrip("/")
        base = os.path.basename(f)
        stem, ext = os.path.splitext(base)
        if not f.endswith(SOURCE_EXT) or any(ch in f for ch in "*?[") or base.startswith("test_") \
                or stem.endswith(("_test", ".test", ".spec")):
            continue
        if not {f"test_{stem}{ext}", f"{stem}_test{ext}", f"{stem}.test{ext}", f"{stem}.spec{ext}"} & names:
            gaps.append(f)
    return gaps


MAX_TRIES = 3  # T-2944: timeouts one entry may have before it is dropped (each costs a full timeout per sentinel run)


def settle(p, batch, unrun, results):
    """Apply a single execution to every matching entry in the scanned batch, including its timeout budget.
    A later scan can add another task with the same check or refresh its triggering commit. Neither was tested."""
    attempted = {r["cmd"]: r["timed"] for r in results if "assumption" not in r}
    seen = {(e.get("task"), e["cmd"]): e for e in batch
            if e["cmd"] in attempted or (e.get("task"), e["cmd"]) in unrun}
    if not seen:
        return []
    gone, keep = [], []
    with c.lock(p.dir):
        state = load(p)
        for e in state["queue"]:
            key = (e.get("task"), e["cmd"])
            if seen.get(key) != e:
                keep.append(e)
            elif key not in unrun and attempted[e["cmd"]]:
                e["tries"] = int(e.get("tries") or 0) + 1
                (gone if e["tries"] >= MAX_TRIES else keep).append(e)
        state["queue"] = keep
        c.write_atomic(_path(p), json.dumps(state, indent=1))
    return gone
