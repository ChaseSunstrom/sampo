"""Stale-lane review for Sampo. Run separately from dispatch. Read only unless --record-stale is explicit.

Compare committed objects in a disposable bare repository. A recommendation never releases a
claim, checks out a branch or proves completion. Recording appends advice only. Worktree contents stay unknown.
"""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import time

BUILD = "refs/heads/foreman/build"


def _git(folder, env, *args, allowed=(0,), stdin=None):
    result = subprocess.run(["git", "--no-replace-objects", *args], cwd=folder, env=env, input=stdin,
                            capture_output=True, timeout=45)
    if result.returncode not in allowed:
        raise ValueError("unavailable git comparison")
    return result.returncode, result.stdout


def _changed(git, a, b):
    return set(git("diff", "--no-renames", "--name-only", "-z", a, b, "--")[1].split(b"\0")) - {b""}


def _trial_flags(git, head, tip, paths):
    """Only screen the proposed delta and side history. A message is a review lead, never evidence of intent."""
    import sys
    # Read the gate of this installation. Never import or execute the proposed branch.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin/lib"))
    try:
        from sampo import selfgate
    finally:
        sys.path.pop(0)
    flags = []
    if any(os.fsencode(f) in paths for f in selfgate.SEALED):
        flags.append("sealed_fixture")
    # Include a revert of a base sync under later edits. Never expose commit text.
    if git("rev-list", "-1", "--extended-regexp", "--grep=^This reverts commit ([a-f0-9]{40}|[a-f0-9]{64})[.,]",
           head + ".." + tip, "--")[1]:
        flags.append("revert_message")
    return flags


def _saved(read):
    """An exact task and parent pair only. Never use a snapshot subject as a path or revision."""
    saved = collections.defaultdict(set)
    fmt = "--format=%(objectname)%00%(parent)%00%(subject)"
    for line in read("for-each-ref", fmt, "refs/foreman/snapshots/").split("\n"):
        fields = line.split("\0", 2)
        if len(fields) != 3:
            continue
        commit, parent, subject = fields
        match = re.fullmatch(r"Sampo snapshot before: restart: (T-\d+)", subject)
        if match and parent and " " not in parent:
            saved[match[1], parent].add(commit)
    return saved


def _earlier_work(git, merged, tip, checkpoint, history):
    """Find a longer first-parent comparison for a resumed task. This never replaces its recorded base."""
    if (tip in merged or not isinstance(checkpoint, str) or checkpoint in merged
            or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", checkpoint)):
        return None
    # Reuse the build ancestry and walk at most 256 commits outside it per distinct tip.
    # A merge can bring a newer build onto the second parent. Stay on the lane's first parent.
    if tip not in history:
        try:
            lines = git("rev-list", "--first-parent", "--max-count=257", tip, "--")[1].decode().splitlines()
        except (OSError, subprocess.SubprocessError, ValueError):
            lines = []
        history[tip] = lines
    chain = history[tip]
    for i, sha in enumerate(chain):
        if sha in merged:
            if checkpoint in chain[:i]:
                return dict(first_parent_base=sha, commits=i, through_checkpoint=i - chain.index(checkpoint))
            break
    return None


def _choose(row, git, head, tip, base):
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", base or ""):
        return "REVIEW", "missing start commit"
    if git("merge-base", "--is-ancestor", base, tip, allowed=(0, 1))[0]:
        return "REVIEW", "lane does not contain recorded start"
    if row["merge"] == "conflict":
        return "REWORK", "overlapping edits"
    if row["net"]:
        return "MODERNIZE", "clean trial merge with changes"

    # A branch that was merged and reverted also gives an empty merge. Compare its actual
    # paths against the current trunk, including removals and both sides of a rename.
    paths = _changed(git, base, tip)
    if not paths:
        return "REVIEW", "no committed lane change"
    if paths & _changed(git, tip, head):
        if not paths & _changed(git, base, head):
            return "REWORK", "all lane paths back at their start"
        return "REVIEW", "later edits need acceptance recheck"
    return "CLOSE", "committed paths match trunk, verify acceptance first"


def _read_env():
    return dict(PATH=os.environ["PATH"], GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0", LC_ALL="C")


def runner_census(root):
    """Screen committed Sampo test runners for state writes in one neutral lane. Never authorize a command."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin/lib"))
    try:
        import fmguard
    finally:
        sys.path.pop(0)
    env = _read_env()
    common = _git(root, env, "rev-parse", "--path-format=absolute", "--git-common-dir")[1]
    main = Path(os.fsdecode(common).strip()).resolve().parent
    lanes = main.with_name(main.name + ".lanes")
    entries = _git(root, env, "worktree", "list", "--porcelain", "-z")[1].split(b"\0\0")
    scans, review, unknown = {}, [], []
    ids, queries = [], []
    for entry in entries:
        parts = os.fsdecode(entry).split("\0")
        lane = Path(parts[0].removeprefix("worktree "))
        if lane.parent != lanes or not re.fullmatch(r"T-[0-9]+", lane.name):
            continue
        tip = parts[1].removeprefix("HEAD ") if len(parts) > 1 else ""
        if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", tip):
            unknown.append(lane.name)
            continue
        ids.append(lane.name)
        queries.append(f"{tip}:plugin/tests/run.py\n")
    total = len(ids) + len(unknown)
    fields = "--batch-check=%(objectmode) %(objecttype) %(objectname) %(objectsize)"
    rows = _git(root, env, "cat-file", fields, stdin="".join(queries).encode("ascii"))[1].splitlines()
    with tempfile.TemporaryDirectory(prefix="runner-review-") as folder:
        home = Path(folder).resolve()
        cwd = str(home / "fixture.lanes" / "T-1")
        ctx = fmguard.Ctx(cwd=cwd, project_root=cwd, home=str(home), foreman_home=str(home / "fixture"))
        for task, row in zip(ids, rows, strict=True):
            try:
                mode, kind, oid, size = row.split()
                if mode not in (b"100644", b"100755") or kind != b"blob" or int(size) > fmguard._SCRIPT_LIMIT:
                    raise ValueError("runner needs inspection")
                if oid not in scans:
                    text = _git(root, env, "cat-file", "blob", oid.decode("ascii"))[1].decode("utf-8")
                    scans[oid] = bool(fmguard._py_state_writes(text, cwd, ctx))
                if scans[oid]:
                    review.append(task)
            except (ValueError, RecursionError, OSError, subprocess.TimeoutExpired):
                unknown.append(task)
    return dict(scope="committed runner state literals only", registered=total, distinct_scans=len(scans),
                review=sorted(review), unknown=sorted(unknown))


def _conflict_review(rows, conflicts):
    """Group reported conflict files only. These rounds separate reviews, never authorize simultaneous writes."""
    by_path = collections.defaultdict(list)
    work = {}
    for tid, row in sorted(rows.items()):
        paths = conflicts.get(row.get("tip"))
        if row["verdict"] == "REWORK" and paths:
            work[tid] = paths
            for path in paths:
                by_path[path].append(tid)
    common = collections.Counter(tuple(ids) for ids in by_path.values() if len(ids) > 1)
    shared = [dict(tasks=list(ids), paths=count) for ids, count in
              sorted(common.items(), key=lambda pair: (-len(pair[0]), pair[0]))]
    # Give the most contested reviews a round first, then fill gaps with independent files.
    pressure = {tid: sum(len(by_path[path]) - 1 for path in paths) for tid, paths in work.items()}
    rounds, used = [], []
    for tid in sorted(work, key=lambda t: (-pressure[t], t)):
        for i, taken in enumerate(used):
            if taken.isdisjoint(work[tid]):
                break
        else:
            i = len(used)
            used.append(set())
            rounds.append([])
        used[i].update(work[tid])
        rounds[i].append(tid)
    return dict(occurrences=sum(map(len, work.values())), distinct_paths=len(by_path), shared=shared, rounds=rounds)


def returned_review(root, index):
    """Trial only current returns lacking acceptance. Recheck the input snapshot before publishing any advice."""
    from sampo_flow import unmerged_census
    data = index.read_bytes()
    records = list(json.loads(data)["e"].values())
    before = unmerged_census(root, records, include_returns=True)
    if "returned_tips" not in before:
        return before
    tips = before["returned_tips"]
    candidates = [r[3] for r in records if len(r) >= 4 and isinstance(r[3], dict) and str(r[3].get("id")) in tips]
    bound = [t for t in candidates if t.get("lane")]
    trial = census(root, bound, build=before["build"], days=0, bound_only=True) if bound else {
        "tasks": {}, "conflict_review": _conflict_review({}, {})}
    if unmerged_census(root, records, include_returns=True) != before or index.read_bytes() != data:
        return {"changed": True}
    rows = {}
    for tid, tip in tips.items():
        item = trial["tasks"].get(tid)
        if item is None:
            item = dict(tip=tip, verdict="REVIEW", reason="no recorded checkout")
        elif item.get("tip") != tip:
            return {"changed": True}
        rows[tid] = item
    return dict(head=before["build"], recommendations_only=True, worktree_contents="unknown",
                unmerged=before["unmerged"], by_stage=before["by_stage"], tasks=rows,
                all_local_unmerged=before["all_local_unmerged"], bound_unmerged=before["bound_unmerged"],
                return_markers=before["return_markers"],
                conflict_review=trial["conflict_review"],
                verdicts=dict(collections.Counter(r["verdict"] for r in rows.values())))


def replay_census(root, build=BUILD):
    """Find linear side histories already applied change for change, even across later edits.

    Compare full raw file transitions including path, mode and both object IDs. No similarity
    or whitespace normalization. A history match cannot establish that a fix survived a revert.
    """
    if build != BUILD and not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", build):
        raise ValueError("build must be the local build branch or a pinned commit")
    env = _read_env()

    def read(*args, stdin=None):
        return _git(root, env, *args, stdin=stdin)[1]

    head = read("rev-parse", "--verify", build + "^{commit}").strip().decode()
    if read("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("replay review requires complete history")
    tips = collections.Counter()
    occupied = set()
    for row in read("for-each-ref", "--no-merged=" + head,
                    "--format=%(objectname) %(if)%(worktreepath)%(then)yes%(else)no%(end)",
                    "refs/heads/").splitlines():
        tip, busy = row.decode().split()
        tips[tip] += 1
        if busy == "yes":
            occupied.add(tip)

    def history(*args, stdin=None):
        # Raw Git output without -z quotes control characters in paths. NUL therefore
        # separates commits, and the bytes of a trailing path space must stay intact.
        raw = read("-c", "core.quotePath=true", "log", "--no-color", "--no-notes", "--no-renames",
                   "--no-ext-diff", "--no-textconv", "--no-abbrev", "--raw", "--format=%x00%H %P",
                   *args, "--", stdin=stdin)
        for item in raw.split(b"\0")[1:]:
            record, _, paths = item.partition(b"\n")
            sha, *parents = record.decode().split()
            paths = paths.lstrip(b"\n")
            if len(parents) == 1 and paths.startswith(b":"):
                yield sha, parents[0], paths.rstrip(b"\n")

    order, equiv, pending = {}, {}, {}
    if tips:
        # First collect candidate edges, then compare the build with that index once.
        side = ("\n".join(tips) + "\n^" + head + "\n").encode()
        pending = {sha: (parent, key) for sha, parent, key in history("--stdin", stdin=side)}
        keys = {key for _, key in pending.values()}
        for sha, _, key in history(head):
            if key in keys:
                equiv[key] = None if key in equiv else sha

    def ancestor(left, right):
        if (left, right) not in order:
            order[left, right] = not _git(root, env, "merge-base", "--is-ancestor", left, right, allowed=(0, 1))[0]
        return order[left, right]

    series = []
    for tip in sorted(tips):
        sha, pairs = tip, []
        while sha in pending:
            parent, key = pending[sha]
            match = equiv.get(key)
            if not match or (pairs and (match == pairs[-1][1] or not ancestor(match, pairs[-1][1]))):
                break
            pairs.append([sha, match])
            sha = parent
        else:
            # Missing, empty and merge commits have no candidate edge. Only the common
            # ancestor can terminate the walk successfully.
            if pairs and ancestor(sha, head):
                series.append(dict(tip=tip, checked_out=tip in occupied, aliases=tips[tip], pairs=pairs[::-1]))
    return dict(head=head, history_only=True, unmerged=sum(tips.values()),
                exact_refs=sum(r["aliases"] for r in series), series=series)


def census(root, tasks, days=2, behind=250, now=None, build=BUILD, *, bound_only=False, only=None):
    if days < 0 or behind < 0:
        raise ValueError("negative stale threshold")
    if build != BUILD and not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", build):
        raise ValueError("build must be the local build branch or a pinned commit")
    now = int(time.time() if now is None else now)
    env = _read_env()
    def read(*args):
        return os.fsdecode(_git(root, env, *args)[1]).strip()

    head = read("rev-parse", "--verify", build + "^{commit}")
    objects = read("rev-parse", "--path-format=absolute", "--git-path", "objects")
    fmt = read("rev-parse", "--show-object-format")
    tips = {}
    refs, occupied = collections.Counter(), collections.Counter()
    fields = "%(refname:strip=2) %(objectname) %(committerdate:unix) %(if)%(worktreepath)%(then)1%(else)0%(end)"
    for line in read("for-each-ref", "--format=" + fields, "refs/heads/").splitlines():
        ref, tip, ts, busy = line.split()
        tips[ref] = (tip, int(ts))
        refs[tip] += 1
        occupied[tip] += int(busy)
    tasks = [t for t in tasks if t.get("lane") and re.fullmatch(r"T-\d+", t.get("id", ""))]
    by_tip = collections.defaultdict(list)
    for task in tasks:
        ref = task.get("lane_branch")
        if ref in tips:
            by_tip[tips[ref][0]].append(task["id"])
    if only is not None:
        tasks = [t for t in tasks if t["id"] == only]
    saved = _saved(read)
    results, compared, history = {}, {}, {}
    counts = collections.Counter()
    with tempfile.TemporaryDirectory(prefix="sampo-lanes-") as folder:
        _git(folder, env, "init", "--bare", "--template=", "--object-format=" + fmt)
        alternate = dict(env, GIT_ALTERNATE_OBJECT_DIRECTORIES=objects)

        def git(*args, **kwargs):
            return _git(folder, alternate, *args, **kwargs)

        # One ancestry walk for the whole inventory. Only bound tasks need exact drift counts.
        merged = set(git("rev-list", head)[1].decode().splitlines())
        bound = {tip for tip, owners in by_tip.items() if only is None or only in owners}
        conflicts = {}

        def compare(tip):
            if tip not in compared:
                try:
                    row = {}
                    if tip in bound:
                        drift, ahead = map(int, git("rev-list", "--left-right", "--count", head + "..." + tip)[1].split())
                        row.update(behind=drift, ahead=ahead)
                    if tip in merged:
                        row.update(merge="merged", net=0)
                    else:
                        status, data = git("merge-tree", "--write-tree", "--name-only", "--no-messages", "-z",
                                           head, tip, allowed=(0, 1))
                        tree, *paths = data.split(b"\0")
                        if status:
                            row.update(merge="conflict", conflicts=sum(bool(path) for path in paths))
                            if tip in bound:
                                conflicts[tip] = set(paths) - {b""}
                        else:
                            delta = _changed(git, head, tree.decode())
                            row.update(merge="clean" if delta else "no-change", net=len(delta))
                            if delta and (flags := _trial_flags(git, head, tip, delta)):
                                row["review_flags"] = flags
                except (OSError, subprocess.SubprocessError, ValueError):
                    row = dict(merge="unknown")
                compared[tip] = row
            return compared[tip]

        for tip, _ in tips.values():
            if bound_only and tip not in bound:
                continue
            counts[compare(tip)["merge"]] += 1
        for t in tasks:
            tid, branch = t["id"], t.get("lane_branch")
            item = dict(worker_recorded=bool(t.get("worker_proc")), verdict="REVIEW", reason="missing branch")
            results[tid] = item
            if branch not in tips:
                continue
            tip, ts = tips[branch]
            row = compare(tip)
            age = max(0, now - ts)
            item.update(row, tip=tip, age_days=age // 86400)
            named = re.fullmatch(r"(?:foreman|fix)/(T-\d+)", branch)
            if len(by_tip[tip]) > 1 or (named and named[1] != tid):
                item["reason"] = "shared task commit or mismatched task branch"
            elif row["merge"] == "unknown":
                item["reason"] = "git comparison failed"
            elif row.get("review_flags"):
                item["reason"] = "review clean merge for " + ", ".join(row["review_flags"])
            elif age < days * 86400 and row["behind"] < behind:
                item.update(verdict="FRESH", reason="below both thresholds")
            else:
                try:
                    item["verdict"], item["reason"] = _choose(row, git, head, tip, t.get("base"))
                except (OSError, subprocess.SubprocessError, TypeError, ValueError):
                    item["reason"] = "cannot compare recorded start"

            earlier = _earlier_work(git, merged, tip, t.get("base"), history)
            if earlier:
                item["earlier_work"] = earlier
            for commit in sorted(saved.get((tid, tip), ())):
                evidence = {"commit": commit}
                item.setdefault("saved", []).append(evidence)
                try:
                    paths = _changed(git, tip, commit)
                    evidence.update(paths=len(paths), different=len(paths & _changed(git, commit, head)))
                except (OSError, subprocess.SubprocessError, ValueError):
                    evidence["different"] = None
                if evidence["different"] != 0 and item["verdict"] == "CLOSE":
                    item.update(verdict="REVIEW", reason="check saved restart work before closing")

    return dict(head=head, at=now, days=days, behind=behind, recommendations_only=True,
                unmerged=dict(count=sum(counts[k] for k in ("clean", "no-change", "conflict")),
                              clean=counts["clean"], equivalent=counts["no-change"], conflict=counts["conflict"]),
                unknown_refs=counts["unknown"], distinct_tips=len(compared),
                conflict_review=_conflict_review(results, conflicts),
                pending_tips={tip: dict(r, refs=refs[tip], occupied=occupied[tip], tasks=sorted(by_tip[tip]))
                              for tip, r in compared.items() if r["merge"] != "merged"},
                equivalent_tips=sorted(tip for tip, r in compared.items() if r["merge"] == "no-change"),
                verdicts=dict(collections.Counter(r["verdict"] for r in results.values())), tasks=results)


def _core():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin/lib"))
    try:
        from sampo import core
        return core
    finally:
        sys.path.pop(0)


def _project(root):
    common = _git(root, _read_env(), "rev-parse", "--path-format=absolute", "--git-common-dir")[1]
    main = Path(os.fsdecode(common).rstrip("\n")).resolve().parent
    project = main / "state/projects/foreman-4a056f"
    tasks = project / "tasks"
    if not tasks.is_dir() or tasks.resolve() != tasks:
        raise ValueError("Sampo task store unavailable")
    return project


def _regular_file(path):
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_uid != os.getuid():
        raise ValueError("unsafe Sampo task file")


def _brief_bytes(path):
    _regular_file(path)
    return path.read_bytes()


def _lane_briefs(project, snapshots=None, *, accepted=None):
    """The active index omits parked lanes. Read authoritative bindings without refreshing any caches."""
    c = _core()
    seen, briefs = set(), {}
    for path in (project / "tasks").glob("T-*-*.md"):
        tid = "T-" + path.name.split("-", 2)[1]
        if tid in seen or not re.fullmatch(r"T-[0-9]+", tid):
            raise ValueError("invalid or duplicate Sampo task")
        seen.add(tid)
        raw = _brief_bytes(path)
        header = raw.partition(b"\n---\n")[0]
        if accepted is not None:
            if b"\naccepted_tip:" not in header:
                continue
        elif b"\nlane:" not in header and b"\nlane_branch:" not in header:
            continue
        b = c.Brief.parse(raw.decode("utf-8"), path=str(path))
        if (b.id != tid or not isinstance(b.status, str) or b.status not in c.OPEN | c.CLOSED
                or any(not isinstance(b.meta.get(k, ""), str) for k in ("lane", "lane_branch", "base"))
                or len(b.meta) != sum(bool(key) for key, _ in b._fm_lines)):
            raise ValueError("ambiguous Sampo task metadata")
        if accepted is not None and b.status in c.OPEN and b.meta.get("accepted_tip"):
            accepted[tid] = (path.name, hashlib.sha256(raw).digest())
            briefs[tid] = b
        elif accepted is None and b.status in c.OPEN and (b.meta.get("lane") or b.meta.get("lane_branch")):
            briefs[tid] = b
            if snapshots is not None and tid in snapshots:
                snapshots[tid] = (path, raw)
    return briefs


def _registrations(root):
    rows = {}
    data = _git(root, _read_env(), "worktree", "list", "--porcelain", "-z")[1]
    for record in data.split(b"\0\0"):
        fields = dict(os.fsdecode(line).partition(" ")[::2] for line in record.split(b"\0") if line)
        if path := fields.get("worktree"):
            rows[path] = fields
    return rows


def check_builders(root, requests):
    """Read-only preflight for a batch of fresh, independent Sampo lanes.
    Each request is [task ID, exact relative file, ...]. Never execute brief text.
    A pass describes this snapshot only. Native worker and publication gates still apply.
    """
    project = _project(root)
    c = _core()
    snapshots = {req[0]: None for req in requests if req}
    briefs = _lane_briefs(project, snapshots)
    registrations = _registrations(root)
    env = _read_env()

    def head():
        return _git(root, env, "rev-parse", "--verify", BUILD + "^{commit}")[1].decode().strip()

    base = head()
    tree = _git(root, env, "rev-parse", base + "^{tree}")[1].decode().strip()
    checked, claimed = {}, set()
    for request in requests:
        if len(request) < 2 or not re.fullmatch(r"T-[0-9]+", request[0]) or request[0] in checked:
            raise ValueError("expected one distinct task ID and its file list per builder")
        tid, *files = request
        b = briefs.get(tid)
        if not b or b.status != "active":
            raise ValueError(f"{tid} needs an active lane and focus")
        meta = b.meta
        branch = "foreman/" + tid
        lane = meta.get("lane", "")
        if (not os.path.isabs(lane) or os.path.realpath(lane) != lane or meta.get("lane_branch") != branch
                or any(x.id != tid and (x.meta.get("lane") == lane or x.meta.get("lane_branch") == branch)
                       for x in briefs.values())):
            raise ValueError(f"{tid} needs one unambiguous native owner")
        reg = registrations.get(lane, {})
        if (reg.get("branch") != "refs/heads/" + branch or reg.get("HEAD") != base
                or meta.get("base") != base or meta.get("base_tree") != tree or "prunable" in reg):
            raise ValueError(f"{tid} needs a fresh worktree at the current build")
        if any(meta.get(k) for k in ("batch", "batched_in", "depends_on", "inferred_deps", "builder_proc", "hand_close")):
            raise ValueError(f"{tid} needs separate dependency or ownership review")
        cmds = b.verify_cmds()
        if (not (b.section("Interpretation").strip() or b.section("Goal").strip()) or not cmds
                or any(not cmd or not cmd.strip() or c._hollow_cmd(cmd) or c._masked(cmd) for _, cmd in cmds)
                or any(ac.checked or not c.strip_verify(ac.text) for ac in b.acceptance())):
            raise ValueError(f"{tid} needs a fresh goal and checkable criteria")
        if (not isinstance(meta.get("scope"), list) or sorted(files) != sorted(meta["scope"])
                or len(set(files)) != len(files) or claimed.intersection(files)
                or any(not name or name.startswith(("/", "-")) or set(name.split("/")) & {"", ".", "..", ".git"}
                       or os.path.realpath(os.path.join(lane, name)) != os.path.join(lane, name)
                       for name in files)):
            raise ValueError(f"{tid} needs the exact independent file scope")
        if (_git(lane, env, "rev-parse", "--show-toplevel")[1] != os.fsencode(lane) + b"\n"
                or _git(lane, env, "-c", "core.fsmonitor=false", "status", "--porcelain", "--ignore-submodules=all")[1]):
            raise ValueError(f"{tid} needs a clean lane")
        checked[tid] = len(cmds)
        claimed.update(files)
    if (not checked or head() != base or _registrations(root) != registrations
            or any(_brief_bytes(path) != raw for path, raw in snapshots.values())):
        raise ValueError("empty or changing builder batch")
    return dict(base=base, tasks=checked)


def _git_generation(root):
    """Fence the local refs, restart snapshots and checkout bindings around the disposable comparison."""
    env = _read_env()
    refs = _git(root, env, "for-each-ref", "--format=%(refname) %(objectname)",
                "refs/heads/", "refs/foreman/snapshots/")[1]
    worktrees = _git(root, env, "worktree", "list", "--porcelain", "-z")[1]
    return hashlib.sha256(refs + b"\0" + worktrees).digest()


def _note(head, row):
    return (f"stale lane advice {row['verdict']} for {row['tip']} on build {head}, {row['reason']}. "
            "Keep the checkout and all verification gates.")


def _record_key(b, head, row, days, behind):
    # Bind the exact task version and advice. Elapsed whole days may change between review and recording.
    review = [Path(b.path).name, b.render(), head, row["tip"], row.get("saved"), row["triggers"],
              row["verdict"], row["reason"], days, behind]
    return hashlib.sha256(json.dumps(review, sort_keys=True).encode()).hexdigest()


def record_stale(root, tid, token, days=2, behind=250):
    """Append one reviewed advisory under both native locks. Never detach, restart or close a task."""
    if not re.fullmatch("T-[0-9]+", tid) or not re.fullmatch("[a-f0-9]{64}", token):
        raise ValueError("invalid stale review")
    c = _core()
    project = _project(root)
    tasks = project / "tasks"
    revision = tasks.stat().st_mtime_ns
    generation = _git_generation(root)
    review = stale_review(root, days, behind, only=tid)
    row = review["tasks"].get(tid)
    if not row or row["holds"] or row.get("record_key") != token:
        raise ValueError("review changed or cannot be recorded")
    paths = list(tasks.glob(tid + "-*.md"))
    if len(paths) != 1:
        raise ValueError("task binding changed")
    path, = paths
    original = _brief_bytes(path)
    b = c.Brief.parse(original.decode("utf-8"), str(path))
    b.detached = True
    if (b.id != tid or b.render().encode() != original
            or _record_key(b, review["head"], row, days, behind) != token
            or sum(heading.strip() == "Log" for heading, _ in b.sections) != 1):
        raise ValueError("task changed or has ambiguous log")
    previous = b.section("Log")
    if previous and not previous.endswith("\n"):
        raise ValueError("unterminated task log")
    b.append_log(_note(review["head"], row))
    rendered = b.render()
    # Prepare outside the project lock. A concurrent log writer, task move or ownership change cancels the write.
    for lockfile in (project / ".lock", tasks / ".log.lock"):
        try:
            _regular_file(lockfile)
        except FileNotFoundError:
            pass
    try:
        with c.lock(str(project), timeout=2):
            if tasks.stat().st_mtime_ns != revision or tasks.resolve() != tasks:
                raise ValueError("task inventory changed")
            guard = c.lock_hold(str(tasks / ".log.lock"), blocking=False)
            if guard is None:
                raise ValueError("task log lock unavailable")
            with guard:
                if generation != _git_generation(root) or original != _brief_bytes(path):
                    raise ValueError("review is stale")
                c.write_atomic(str(path), rendered)
    except c.LockTimeout as error:
        raise ValueError("Sampo project busy") from error
    return dict(task=tid, recorded=row["verdict"], head=review["head"], tip=row["tip"], recommendations_only=True)


def stale_review(root, days=2, behind=250, *, only=None, now=None):
    """Review all open task lanes, including planned, blocked and branch-only work. Never infer completion."""
    project = _project(root)
    generation = _git_generation(root)
    briefs = _lane_briefs(project)
    occupants = collections.Counter(b.meta.get("lane") for b in briefs.values())
    registrations = _registrations(root)
    # A retained branch still merits a review. Never pass a synthetic checkout to a writer.
    tasks = [dict(b.meta, lane=True) for b in briefs.values()]
    trial = census(root, tasks, days=days, behind=behind, now=now, bound_only=True, only=only)
    stale, unresolved = {}, {}
    for tid, row in sorted(trial["tasks"].items()):
        b = briefs[tid]
        triggers = []
        if row.get("age_days", -1) >= days:
            triggers.append("age")
        if row.get("behind", -1) >= behind:
            triggers.append("behind")
        if not triggers:
            if "behind" not in row:
                unresolved[tid] = row["reason"]
            continue
        lane = b.meta.get("lane")
        wt = registrations.get(lane, {})
        holds = []
        if row["verdict"] == "REVIEW":
            # A new evaluation against today's build is safe to recommend. Keep every review veto.
            holds.append(row["reason"])
            row.update(verdict="REWORK", reason="reassess the brief on current trunk, " + row["reason"])
        if any(s.get("different") != 0 for s in row.get("saved", ())):
            holds.append("saved restart work differs or is unreadable")
        if not lane:
            holds.append("branch without a recorded checkout")
        elif occupants[lane] != 1:
            holds.append("more than one task names this checkout")
        elif (wt.get("branch") != "refs/heads/" + str(b.meta.get("lane_branch"))
              or wt.get("HEAD") != row.get("tip") or "locked" in wt or "prunable" in wt):
            holds.append("checkout binding missing, moved or locked")
        if any(b.meta.get(key) for key in ("worker_proc", "builder_proc", "lead_claim", "claude_pid", "claude_start")):
            holds.append("worker or lead ownership recorded")
        if b.meta.get("lane_branch") in ("main", "master", BUILD.removeprefix("refs/heads/")):
            holds.append("protected branch")
        row["triggers"] = triggers
        if not holds:
            note = _note(trial["head"], row)
            if any(line.endswith(" " + note) for line in b.section("Log").splitlines()):
                row["recorded"] = True
            else:
                row["record_key"] = _record_key(b, trial["head"], row, days, behind)
        stale[tid] = dict(row, status=b.status, holds=holds)
    moved = generation != _git_generation(root)
    if moved:
        # A long inventory can straddle a landing. Keep the dated advice visible but never issue a recording key.
        for row in stale.values():
            row.pop("record_key", None)
            row["holds"].append("refs or checkout registrations moved during review")
    return dict(head=trial["head"], at=trial["at"], days=days, behind=behind, recommendations_only=True,
                worktree_contents="unknown", bindings=len(briefs), changed_during_scan=moved, unresolved=unresolved,
                held=sum(bool(row["holds"]) for row in stale.values()),
                recordable=dict(collections.Counter(row["verdict"] for row in stale.values() if "record_key" in row)),
                verdicts=dict(collections.Counter(row["verdict"] for row in stale.values())), tasks=stale)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=2)
    parser.add_argument("--behind", type=int, default=250)
    parser.add_argument("--build", default=BUILD)
    parser.add_argument("--runners", action="store_true", help="screen registered Sampo lanes for runner state writes")
    parser.add_argument("--replayed", action="store_true", help="review linear side histories with exact changes on the build")
    parser.add_argument("--returned", action="store_true", help="trial current Sampo returns without acceptance")
    parser.add_argument("--stale", action="store_true", help="review all stale Sampo bindings, including parked lanes")
    parser.add_argument("--task", help="limit --stale to one task without losing shared ownership checks")
    parser.add_argument("--record-stale", nargs=2, metavar=("TASK", "RECORD_KEY"),
                        help="recheck and append one stale recommendation to its Sampo task log")
    parser.add_argument("--check-builder", action="append", nargs="+", metavar="TASK_OR_PATH",
                        help="check a fresh Sampo lane before launch. Supply TASK PATH [PATH ...] once per builder")
    args = parser.parse_args()
    if args.check_builder:
        if any((args.stale, args.task, args.record_stale, args.returned, args.runners, args.replayed, args.build != BUILD)):
            parser.error("--check-builder runs separately from other review modes")
        try:
            result = check_builders(Path(__file__).resolve().parents[1], args.check_builder)
        except (OSError, ValueError, TypeError, subprocess.SubprocessError):
            parser.error("builder held. Check the active contract, exclusive lane, clean base and exact file scope.")
        print(json.dumps(result, sort_keys=True))
        raise SystemExit(0)
    del args.check_builder
    if args.stale or args.record_stale:
        if args.returned or args.runners or args.replayed or args.build != BUILD:
            parser.error("--stale requires Sampo's local build and no other review mode")
        if args.record_stale and (args.stale or args.task):
            parser.error("use --record-stale separately from --stale and --task")
        if args.task and not re.fullmatch(r"T-[0-9]+", args.task):
            parser.error("--task requires one task ID")
        try:
            root = Path(__file__).resolve().parents[1]
            if args.record_stale:
                result = record_stale(root, *args.record_stale, days=args.days, behind=args.behind)
            else:
                result = stale_review(root, args.days, args.behind, only=args.task)
        except (OSError, ValueError, subprocess.SubprocessError):
            parser.error("Sampo review stale, held or unavailable. Refresh --stale with the same thresholds.")
        print(json.dumps(result, sort_keys=True, indent=2))
        raise SystemExit(0)
    if args.task:
        parser.error("--task requires --stale")
    del args.stale, args.task, args.record_stale
    if args.returned:
        if args.runners or args.replayed or args.build != BUILD:
            parser.error("--returned requires the current build and no other review mode")
        from sampo_flow import brief_cache
        index = brief_cache(Path("state/projects/foreman-4a056f"), "open")
        print(json.dumps(returned_review(Path.cwd(), index), indent=2, sort_keys=True))
        raise SystemExit(0)
    del args.returned
    if args.replayed:
        print(json.dumps(replay_census(Path.cwd(), args.build), indent=2, sort_keys=True))
        raise SystemExit(0)
    del args.replayed
    if args.runners:
        print(json.dumps(runner_census(Path(__file__).resolve().parents[1]), indent=2, sort_keys=True))
        raise SystemExit(0)
    del args.runners
    from sampo_flow import brief_cache
    index = brief_cache(Path("state/projects/foreman-4a056f"), "active")
    tasks = [r[3] for r in json.loads(index.read_text())["e"].values() if len(r) > 3 and isinstance(r[3], dict)]
    print(json.dumps(census(Path.cwd(), tasks, **vars(args)), indent=2, sort_keys=True))
