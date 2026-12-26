"""Read-only evidence for Sampo's open lane queue, including planned and blocked tasks.

Ancestry establishes history only. Path comparisons require the same path, mode and object,
including deletions. Neither proves a task complete. No lane checkout or working file is read.
"""
import argparse
import ast
from collections import Counter, defaultdict
import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import warnings

if __name__ == "__main__" and sys.flags.safe_path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from sampo_lanes import BUILD, _changed, _git, _read_env, census


OID = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})")
TASK = re.compile(r"(?<![A-Za-z0-9])T-[0-9]+(?![A-Za-z0-9])")
ABSENT = (b"000000", b"")


def branch_order(root, build=BUILD):
    """Assign history reads to the outer tips of a stack. Every tip still needs its own review.
    Read local objects only. Output contains no checkout paths, branch names or commit text."""
    env = _read_env()

    def read(*args, **kw):
        return _git(root, env, *args, **kw)[1]

    def snapshot():
        head = read("rev-parse", "--verify", "--end-of-options", build + "^{commit}").strip().decode("ascii")
        return head, read("for-each-ref", "--no-merged=" + head, "--format=%(objectname) %(refname)",
                          "refs/heads", "refs/remotes")

    head, refs = snapshot()
    names = defaultdict(list)
    for line in refs.splitlines():
        oid, ref = line.split(b" ", 1)
        names[oid.decode("ascii")].append(ref)
    args = "\n".join([*sorted(names), "^" + head, ""]).encode("ascii")
    graph = read("rev-list", "--topo-order", "--parents", "--stdin", stdin=args) if names else b""
    # Git emits children before their parents. Pass each outer tip down all its
    # parent edges, retaining only the unfinished part of the walk in memory.
    pending = defaultdict(set)
    rows = []
    for line in graph.decode("ascii").splitlines():
        oid, *parents = line.split()
        owners = pending.pop(oid, set())
        if oid in names:
            tasks = {m[1].decode("ascii") for ref in names[oid]
                     if (m := re.fullmatch(rb"refs/(?:heads|remotes/[^/]+)/foreman/(T-[0-9]+)", ref))}
            rows.append(dict(tip=oid, refs=len(names[oid]), tasks=sorted(tasks), review_with=sorted(owners)))
            if not owners:
                owners.add(oid)
        if not owners:
            raise ValueError("incomplete branch history")
        for parent in parents:
            pending[parent].update(owners)
    if {r["tip"] for r in rows} != names.keys() or snapshot() != (head, refs):
        raise ValueError("branch inputs changed")
    return dict(build=head, refs=sum(map(len, names.values())), commits=graph.count(b"\n"), unique_tips=len(rows),
                independent_tips=sum(not r["review_with"] for r in rows), rows=sorted(rows, key=lambda r: r["tip"]))


def _history(read, head):
    """Never publish commit text. A subject or revert message is a lead, never a content match."""
    ancestors, titles, tasks, reverts = set(), defaultdict(list), defaultdict(list), defaultdict(list)
    data = read("log", "--no-color", "--no-notes", "--no-show-signature",
                "--format=%H%x09%s%x00%b%x00", head, "--")
    chunks = data.rstrip(b"\n").split(b"\0")[:-1]
    for header, body in zip(chunks[::2], chunks[1::2], strict=True):
        oid, title = header.lstrip(b"\n").split(b"\t", 1)
        sha = oid.decode("ascii")
        ancestors.add(sha)
        for target in re.findall(rb"(?m)^This reverts commit ([a-f0-9]{40}|[a-f0-9]{64})[.,]", body):
            reverts[target.decode("ascii")].append(sha)
        if title and not title.startswith(b"Revert "):
            titles[title].append(sha)
            for tid in set(TASK.findall(os.fsdecode(title))):
                tasks[tid].append(sha)
    return ancestors, titles, tasks, reverts


def _changes(read, start, tip):
    fields = iter(read("diff-tree", "-r", "-z", "--raw", "--no-abbrev", "--no-renames", "--no-commit-id",
                       "--no-ext-diff", "--no-textconv", start, tip, "--").split(b"\0"))
    result = {}
    for header in fields:
        if header:
            old, new, before, after, _ = header[1:].split()
            result[next(fields)] = ((old, before) if old != b"000000" else ABSENT,
                                    (new, after) if new != b"000000" else ABSENT)
    return result


def _tree(read, head):
    result = {}
    for entry in read("ls-tree", "-rtz", head).split(b"\0"):
        if entry:
            meta, path = entry.split(b"\t", 1)
            mode, _, oid = meta.split()
            result[path] = mode, oid
    return result


def _compare(row, git, read, tree, head, tip, base, history):
    forks = read("merge-base", "--all", head, tip).decode("ascii").splitlines()
    if len(forks) != 1:
        row["reason"] = "no unique common ancestor"
        return "ambiguous"
    fork = row["fork"] = forks[0]
    # A resumed builder can record a base *inside* its own side history. Keep every change
    # since the common ancestor and every path changed relative to that lane-only start.
    # A start already on build can predate a later sync. Don't count imported build edits.
    changes = _changes(read, fork, tip)
    if base not in history:
        for path, pair in _changes(read, base, tip).items():
            changes.setdefault(path, pair)
    matches, original, missing, different = [], [], [], []
    for path, (before, after) in sorted(changes.items()):
        actual = tree.get(path, ABSENT)
        group = matches if actual == after else original if actual == before else missing if actual == ABSENT else different
        group.append(os.fsdecode(path))
    groups = dict(matched=matches, at_start=original, missing=missing, different=different)
    row.update(paths=len(changes), counts={k: len(v) for k, v in groups.items()},
               examples={k: v[:8] for k, v in groups.items() if v})
    if row["tree_equal"]:
        return "equal_tree"
    if not changes:
        row["reason"] = "no committed lane difference"
        return "ambiguous"
    if len(matches) == len(changes):
        return "paths_present"
    if matches:
        return "partial"
    if len(original) == len(changes):
        for target in row["reverts"]:
            if not set(changes).intersection(_changed(git, tip, target)):
                row["reverted_target"] = target
                return "reverted"
        return "at_start"
    if row["same_subject"] or row["same_id"]:
        return "history_only"
    return "missing" if missing else "diverged"


def reconcile(root, briefs, cache, build=BUILD):
    if build != BUILD and not OID.fullmatch(build):
        raise ValueError("use foreman/build or a full commit")
    env = _read_env()

    def git(*args):
        return _git(root, env, *args)

    def read(*args):
        return git(*args)[1]

    if read("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("requires full local history")
    head = read("rev-parse", "--verify", build + "^{commit}").strip().decode()
    head_tree = read("rev-parse", head + "^{tree}").strip().decode()
    history, titles, ids, reverts = _history(read, head)
    tree = _tree(read, head)
    refs = {}
    fmt = "--format=%(objectname) %(tree) %(refname:strip=2)%09%(subject)"
    for record in read("for-each-ref", fmt, "refs/heads/").split(b"\n"):
        if record:
            meta, subject = record.split(b"\t", 1)
            sha, tree_id, name = os.fsdecode(meta).split()
            refs[name] = sha, tree_id, subject
    lanes = [b for b in briefs if b.get("lane") and TASK.fullmatch(str(b.get("id")))]
    names = Counter(b["id"] for b in lanes)
    tips = Counter(refs[b["lane_branch"]][0] for b in lanes if b.get("lane_branch") in refs)
    pending = [b for b in lanes if refs.get(b.get("lane_branch"), (None,))[0] not in history]
    # Only outstanding branch tips need the existing disposable, offline merge simulation.
    trial = census(root, pending, build=head, days=0, bound_only=True)["tasks"]
    facts = cache.get("lanes") or {}
    fresh = (cache.get("key") or [None])[0] == head
    result = {}
    for task in lanes:
        tid, branch, base = task["id"], task.get("lane_branch"), task.get("base")
        row = result[tid] = dict(category="ambiguous", status=task.get("status"), cached_clean=None)
        if branch not in refs or names[tid] != 1:
            row.update(reason="missing branch or duplicate task")
            continue
        tip, tree_id, subject = refs[branch]
        row.update(tip=tip, ancestor=tip in history, tree_equal=tree_id == head_tree)
        fact = facts.get(tid) or {}
        if fresh and fact.get("sha") == tip and type(fact.get("clean")) is bool:
            row["cached_clean"] = fact["clean"]
        check = trial.get(tid, {})
        if check.get("tip") == tip:
            row.update({k: check[k] for k in ("merge", "ahead", "behind", "saved", "age_days", "review_flags")
                        if k in check})
        named = re.fullmatch(r"(?:foreman|fix)/(T-\d+)", branch)
        if named and named[1] != tid:
            row.update(reason="task and branch differ")
            continue
        row["same_id"], row["same_subject"] = ids.get(tid, []), titles.get(subject, [])
        row["reverts"] = {h: reverts[h] for h in [tip, *row["same_id"], *row["same_subject"]] if h in reverts}
        if row["ancestor"]:
            row["category"] = "ancestor_revert_recorded" if tip in reverts else "ancestor"
            continue
        if (check.get("tip") != tip or check.get("merge") == "unknown" or not isinstance(base, str)
                or not OID.fullmatch(base) or tips[tip] > 1):
            row["reason"] = "moving or shared tip, missing base or unknown comparison"
            continue
        try:
            read("merge-base", "--is-ancestor", base, tip)
            row["base"] = base
            row["category"] = _compare(row, git, read, tree, head, tip, base, history)
            if any(s.get("different") != 0 for s in check.get("saved", [])):
                row.update(category="ambiguous", reason="saved restart work differs or could not be read")
        except (OSError, ValueError, subprocess.SubprocessError):
            row["reason"] = "recorded base or comparison unavailable"
    # A resolver can move the branch while the simulation runs. Quarantine that evidence,
    # even though every individual object comparison was pinned to its original hash.
    latest = dict(os.fsdecode(line).split() for line in read(
        "for-each-ref", "--format=%(refname:strip=2) %(objectname)", "refs/heads/").splitlines())
    for task in lanes:
        row = result[task["id"]]
        if row.get("tip") and latest.get(task.get("lane_branch")) != row["tip"]:
            row.update(category="ambiguous", cached_clean=None, reason="branch moved during comparison")
    clean = [r for r in result.values() if r["cached_clean"]]
    return dict(head=head, history_is_not_completion=True, worktree_contents="unknown", tasks=result,
                categories=Counter(r["category"] for r in result.values()),
                cache_matches_build=fresh, cached_clean=Counter(r["category"] for r in clean),
                cache_without_open_lane=sorted(t for t in facts if TASK.fullmatch(t) and t not in names))


def _inputs(project):
    from sampo_flow import brief_cache
    index = brief_cache(project, "open").read_bytes()
    cache = (project / "finished.json").read_bytes()
    briefs = [r[3] for r in json.loads(index)["e"].values() if len(r) > 3 and isinstance(r[3], dict)]
    return briefs, json.loads(cache), dict(open_sha256=hashlib.sha256(index).hexdigest(),
                                          cache_sha256=hashlib.sha256(cache).hexdigest())


def _bindings(briefs, cache):
    """Ignore changing poll timestamps, but flag any change in ownership, start or cached worktree state."""
    result = defaultdict(list)
    for b in briefs:
        if b.get("lane") and TASK.fullmatch(str(b.get("id"))):
            fact = cache.get("lanes", {}).get(b["id"]) or {}
            result[b["id"]].append((b.get("lane"), b.get("lane_branch"), b.get("base"), b.get("status"),
                                    fact.get("sha"), fact.get("clean")))
    return result


# An unknown field can be a new owner, hold, dependency or planning record.
_INTAKE_KEYS = set("""id type tier status priority scope depends_on source allow created updated asked swept
                     inferred_deps compound_score compound_flag compound_tag compound_why compound_at""".split())
_TEST = re.compile(rb"plugin/tests/(test_[A-Za-z0-9_]{1,100})\.py")
_CASES = {"unittest": {"TestCase"}, "helpers": {"ForemanTestCase", "SampoTestCase"},
          "test_lane_train": {"TrainCase"}, "test_lane_land": {"LandCase"}, "test_code": {"CodeCase"}}


def _capture(data, tid, *, sources=("user",)):
    """Accept only a fresh Sampo intake form. Never parse a task as code or include its text in a report."""
    header, sep, body = data.partition("\n---\n")
    if not sep or not header.startswith("---\n"):
        return None
    fields = [line.partition(": ") for line in header.splitlines()[1:]]
    meta = {key: value for key, mid, value in fields if mid}
    if (len(meta) != len(fields) or meta.keys() - _INTAKE_KEYS or meta.get("id") != tid
            or meta.get("status") != "captured" or meta.get("source") not in sources
            or any(meta.get(k) != "[]" for k in ("scope", "allow", "depends_on"))
            or meta.get("inferred_deps", "[]") != "[]" or meta.get("swept", "kept") != "kept"
            or meta.get("compound_flag", "ok") != "ok"):
        return None
    sections = re.split(r"(?m)^## ([^\n]+)\n", body)
    text = dict(zip(sections[1::2], sections[2::2]))
    if (len(text) != len(sections) // 2 or not {"Acceptance criteria", "Steps", "Log"} <= text.keys()
            or not text.get("Raw request", "").strip() or not re.fullmatch(r"# [^\n]+\n+", sections[0])
            or any(v.strip() for k, v in text.items() if k not in ("Raw request", "Log"))):
        return None
    stamp = meta.get("created", "")
    lines = text["Log"].strip().splitlines()
    if (not lines or lines[0] != f"- {stamp} created"
            or any(not re.match(r"^- \S+ (?:reported again on |placed: new\b|T-[0-9]+ review: |add: )", line)
                   for line in lines[1:])):
        return None
    try:
        return datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
    except ValueError:
        return None


def _captures(project, only=None):
    tasks, inbox = project / "tasks", project / "INBOX.md"
    if (project.is_symlink() or tasks.is_symlink() or not tasks.is_dir()
            or inbox.is_symlink() or not inbox.is_file()):
        raise ValueError("Sampo inbox unavailable")
    raw = inbox.read_bytes()
    visible = Counter(re.findall(r"(?m)^- (T-[0-9]+) ", raw.decode("utf-8")))
    paths = defaultdict(list)
    for path in tasks.glob("T-*-*.md"):
        tid = "T-" + path.name.split("-", 2)[1]
        if visible[tid] == 1 and (only is None or tid in only):
            paths[tid].append(path)
    captures = {}
    for tid, files in paths.items():
        if len(files) != 1:
            continue
        path, = files
        try:
            if path.is_symlink() or not path.is_file() or path.stat().st_size > 128 * 1024:
                continue
            data = path.read_bytes()
            created = _capture(data.decode("utf-8"), tid)
            if created is not None:
                captures[tid] = (created, hashlib.sha256(data).digest())
        except (OSError, ValueError, OverflowError):
            continue
    return hashlib.sha256(raw).digest(), captures


def _inbox_history(read, head, captures):
    """One topological scan. Follow first parents for ownership, but look for recorded reverts on all sides."""
    fields = read("log", "--topo-order", "--no-notes", "--no-color", "--no-show-signature",
                  "--format=%H%x09%P%x09%at%x09%ct%x09%s%x00%b%x00", head, "--").rstrip(b"\n").split(b"\0")
    records, reverted, undone = {}, set(), set()
    trunk = head
    for header, body in zip(fields[:-1:2], fields[1::2], strict=True):
        sha, parents, author, committed, title = os.fsdecode(header).lstrip("\n").split("\t", 4)
        targets = re.findall(rb"(?im)^This reverts commit ([a-f0-9]{40}|[a-f0-9]{64})\b", body)
        reverted.update(t.decode("ascii").lower() for t in targets)
        if title.startswith("Revert "):
            undone.add(title[7:].strip('"'))
        if sha != trunk:
            continue
        chain = parents.split()
        trunk = chain[0] if chain else ""
        if len(chain) != 1 or targets or re.match(r"(?i)^(merge |revert |fixup! |squash! )", title):
            continue
        match = re.match(r"^(T-[0-9]+)(?:: | )", title) or re.search(r"\((T-[0-9]+)\)$", title)
        if not match or (tid := match[1]) not in captures:
            continue
        if (min(int(author), int(committed)) <= captures[tid][0]
                or set(TASK.findall(title + "\n" + os.fsdecode(body))) != {tid}):
            continue
        records[sha] = (tid, title)
    if trunk or fields[-1]:
        raise ValueError("incomplete Sampo history")
    return {sha: tid for sha, (tid, title) in records.items() if sha not in reverted and title not in undone}


def _test_methods(source):
    """Keep all old names to avoid crediting a rewrite, move or a newly enabled test as a new check."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        module = ast.parse(source.decode("utf-8"))
    names, selectors, bases = set(), set(), set()
    classes = Counter(c.name for c in module.body if isinstance(c, ast.ClassDef))

    def reassigned(scope):
        return {n.id for stmt in scope.body if isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Delete))
                for n in ast.walk(stmt) if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load)}

    hidden = reassigned(module)
    for c in module.body:
        if isinstance(c, ast.Import) and any(a.name == "unittest" and not a.asname for a in c.names):
            bases.add("unittest.TestCase")
        if isinstance(c, ast.ImportFrom) and not c.level:
            bases.update(a.name for a in c.names if not a.asname and a.name in _CASES.get(c.module, ()))
        if not isinstance(c, ast.ClassDef):
            continue
        funcs = [f for f in c.body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))]
        counts = Counter(f.name for f in funcs)
        names.update(counts)
        if (classes[c.name] != 1 or c.name in hidden or c.decorator_list or c.keywords or not c.name.isascii()
                or len(c.bases) != 1 or ast.unparse(c.bases[0]) not in bases):
            continue
        replaced = reassigned(c)
        if "__unittest_skip__" in replaced:
            continue
        bases.add(c.name)
        for fn in funcs:
            if (counts[fn.name] != 1 or not re.fullmatch("test_[A-Za-z0-9_]{1,240}", fn.name)
                    or fn.name in replaced or fn.decorator_list or not isinstance(fn, ast.FunctionDef)
                    or [a.arg for a in fn.args.args] != ["self"] or fn.args.posonlyargs or fn.args.kwonlyargs):
                continue
            calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
            if any(n.func.attr == "skipTest" for n in calls):
                continue
            if any(n.func.attr.startswith("assert") for n in calls) or any(isinstance(n, ast.Assert) for n in ast.walk(fn)):
                selectors.add((c.name, fn.name))
    return names, selectors


_BATCH_BYTES = 24 << 20
_SCAN_BYTES = 512 << 20


def _read_test_batch(git, batch, tests):
    raw = io.BytesIO(git("cat-file", "--batch", stdin=b"".join(oid + b"\n" for oid, _ in batch)))
    for expected, length in batch:
        oid, kind, size = raw.readline().split()
        if oid != expected or kind != b"blob" or int(size) != length:
            raise ValueError("unexpected Sampo object")
        blob = raw.read(length)
        if len(blob) != length or raw.read(1) != b"\n":
            raise ValueError("incomplete Sampo objects")
        try:
            tests[oid] = _test_methods(blob)
        except (ValueError, SyntaxError, RecursionError):
            continue
    if raw.read(1):
        raise ValueError("extra Sampo objects")


class _ScanLimit(ValueError):
    """The complete set of blob sizes exceeded the per-scan budget before any content was loaded."""


def _test_blobs(git, oids):
    """Bound each read, independent of owner order. Keep only names between batches."""
    if not oids:
        return {}
    sizes = git("cat-file", "--batch-check", stdin=b"".join(oid + b"\n" for oid in oids))
    batches, total, used = [[]], 0, 0
    for expected, line in zip(oids, sizes.splitlines(), strict=True):
        oid, kind, size = line.split()
        length = int(size)
        if oid != expected or kind != b"blob" or length < 0:
            raise ValueError("unexpected Sampo object metadata")
        if length > 2 << 20:
            continue
        total += length
        if total > _SCAN_BYTES:
            raise _ScanLimit("Sampo history exceeds scan limit")
        if used + length > _BATCH_BYTES:
            batches.append([])
            used = 0
        batches[-1].append((oid, length))
        used += length
    tests = {}
    for batch in batches:
        if batch:
            _read_test_batch(git, batch, tests)
    return tests


def _new_selectors(git, head, owners, coverage=None):
    """Query only candidate commits, in bulk. Require the new direct test method to still exist on build."""
    if not owners:
        return {}
    tree = {}
    for row in git("ls-tree", "-rz", head, "--", "plugin/tests").split(b"\0"):
        if row:
            meta, path = row.split(b"\t", 1)
            mode, kind, oid = meta.split()
            if kind == b"blob" and mode in (b"100644", b"100755"):
                tree[path] = oid
    diff = git("diff-tree", "--stdin", "-r", "-z", "--raw", "--no-abbrev", "--no-renames", "--no-ext-diff",
               "--no-textconv", "--", "plugin/tests", stdin="".join(sha + "\n" for sha in owners).encode("ascii"))
    changes, removed = [], set()
    fields = iter(diff.rstrip(b"\0").split(b"\0")) if diff else ()
    sha = None
    for row in fields:
        if not row.startswith(b":"):
            sha = row.decode("ascii")
            if sha not in owners:
                raise ValueError("unexpected Sampo change")
            continue
        old, new, before, after, status = row[1:].split()
        path = next(fields, None)
        if sha is None or not path:
            raise ValueError("incomplete Sampo change")
        if not (match := _TEST.fullmatch(path)):
            continue
        if status == b"D":  # A renamed module must not supply a list of supposedly new tests.
            removed.add(sha)
        if (status in (b"A", b"M") and old in (b"000000", b"100644", b"100755")
                and new in (b"100644", b"100755") and path in tree):
            changes.append((sha, match[1].decode("ascii"), before if old != b"000000" else None, after, tree[path]))
    found = defaultdict(set)
    seen, parsed, incomplete = set(), set(), set()

    def scan(rows):
        objects = dict.fromkeys(oid for _, _, *versions in rows for oid in versions if oid)
        try:
            blobs = _test_blobs(git, objects)
        except _ScanLimit:
            # A staged history can outgrow one scan. Split only between modules, keeping all owners
            # (including unheld tasks) together. A single oversize module still refuses the report.
            modules = sorted({row[1] for row in rows})
            if coverage is None or len(modules) < 2:
                raise
            left = set(modules[:len(modules) // 2])
            scan([row for row in rows if row[1] in left])
            scan([row for row in rows if row[1] not in left])
            return
        seen.update(objects)
        parsed.update(blobs)
        # An unreadable version can hide a second owner of a selector in the same module.
        incomplete.update(module for _, module, *versions in rows if any(oid and oid not in blobs for oid in versions))
        for sha, module, before, after, current in rows:
            if sha in removed or module in incomplete:
                continue
            existing = blobs[before][0] if before else set()
            for cls, fn in blobs[after][1] & blobs[current][1]:
                if fn not in existing:
                    found[sha].add(f"{module}.{cls}.{fn}")

    scan(changes)
    if coverage is not None:
        coverage.update(versions=len(seen), parsed=len(parsed), incomplete_modules=sorted(incomplete))
    # A removed and reintroduced selector cannot establish which matching commit owns it.
    counts = Counter(name for names in found.values() for name in names)
    return {sha: {name for name in names if counts[name] == 1} for sha, names in found.items()}


def inbox_recovery(root, project):
    """Review leads only. Pin the local Sampo build and recheck eligible requests before publishing anything."""
    env = _read_env()

    def read(*args, stdin=None):
        return _git(root, env, *args, stdin=stdin)[1]

    def tip():
        return read("rev-parse", "--verify", BUILD + "^{commit}").strip().decode("ascii")

    if read("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("requires full local history")
    head = tip()
    inbox, captures = _captures(project)
    records = _inbox_history(read, head, captures) if captures else {}
    # Cap detail, never imply omitted commits were checked or mark candidates complete.
    selected = list(records)[:48]
    checks = _new_selectors(read, head, selected)
    grouped = defaultdict(list)
    for sha in selected:
        if checks.get(sha):
            names = sorted(checks[sha])
            grouped[records[sha]].append(dict(sha=sha, selectors=names[:16], omitted_selectors=max(0, len(names) - 16)))
    if (inbox, captures) != _captures(project, only=captures) or tip() != head:
        raise ValueError("Sampo build or inbox moved during discovery")
    return dict(head=head, review_only=True, history_is_not_completion=True, eligible=len(captures),
                matching_commits=len(records), commits_examined=len(selected), candidate_tasks=len(grouped),
                candidates=dict(grouped))


def _staged_holds(project, wanted):
    """Use the brief and its last block reason, never a list of attempted holds or an old index."""
    from sampo_lanes import _brief_bytes, _core
    c = _core()
    from sampo import blocked

    tasks = project / "tasks"
    if tasks.resolve() != tasks or not tasks.is_dir():
        raise ValueError("missing Sampo task store")
    holds, seen = {}, set()
    for path in tasks.glob("T-*-*.md"):
        tid = "T-" + path.name.split("-", 2)[1]
        if tid not in wanted:
            continue
        if tid in seen:
            raise ValueError("duplicate Sampo task")
        seen.add(tid)
        raw = _brief_bytes(path)
        b = c.Brief.parse(raw.decode("utf-8"), path=str(path))
        if b.id != tid or len(b.meta) != sum(bool(k) for k, _ in b._fm_lines):
            raise ValueError("ambiguous Sampo task metadata")
        if b.status != "blocked" or not blocked.last_block(b)[1].startswith("built in a fleet batch on the staging branch"):
            continue
        stamp = datetime.datetime.strptime(str(b.meta.get("created")), "%Y-%m-%dT%H:%M:%SZ")
        holds[tid] = (path.name, hashlib.sha256(raw).digest(), stamp.replace(tzinfo=datetime.timezone.utc).timestamp(),
                      len(b.acceptance()))
    return holds


def _staged_history(read, base, head):
    """Follow merged sides too. Count all leading IDs, but keep mixed, reverted and older work out of leads."""
    if (base == head or not all(OID.fullmatch(sha) and
            read("rev-parse", "--verify", sha + "^{commit}").strip().decode("ascii") == sha for sha in (base, head))
            or read("rev-parse", "--is-shallow-repository").strip() != b"false"):
        raise ValueError("expected two pinned Sampo commits with complete history")
    read("merge-base", "--is-ancestor", base, head)
    log = read("log", "--max-count=10001", "--no-notes", "--no-color", "--no-show-signature",
               "--format=%H%x09%P%x09%at%x09%ct%x09%s%x00%b%x00", f"{base}..{head}", "--")
    fields = log.rstrip(b"\n").split(b"\0")
    if fields[-1] or not 1 < len(fields) <= 20001:
        raise ValueError("incomplete or excessive Sampo staging range")
    records, reverted, undone = {}, set(), set()
    for header, body in zip(fields[:-1:2], fields[1::2], strict=True):
        sha, parents, author, committed, title = os.fsdecode(header).lstrip("\n").split("\t", 4)
        targets = re.findall(rb"(?im)^This reverts commit ([a-f0-9]{40}|[a-f0-9]{64})\b", body)
        reverted.update(t.decode("ascii").lower() for t in targets)
        if title.startswith("Revert "):
            undone.add(title[7:].strip('"'))
        match = re.match(r"^(T-[0-9]+)(?=\s|:|$)", title)
        if match and len(parents.split()) == 1:
            mixed = set(TASK.findall(title + "\n" + os.fsdecode(body))) != {match[1]}
            records[sha] = (match[1], min(int(author), int(committed)), title, bool(targets), mixed)
    return {sha: (tid, stamp, "reverted" if undo or sha in reverted or title in undone else "mixed" if mixed else "")
            for sha, (tid, stamp, title, undo, mixed) in records.items()}


def staged_recovery(root, project, base, head):
    """Match current holds to a fixed range. A test name is a review lead, never proof or permission to close."""
    env = _read_env()

    def read(*args, stdin=None):
        return _git(root, env, *args, stdin=stdin)[1]

    records = _staged_history(read, base, head)
    wanted = {tid for tid, _, _ in records.values()}
    # Parse immutable history before taking a snapshot of the changing queue.
    # Include IDs outside the current hold list in the ownership comparison.
    coverage = dict(versions=0, parsed=0, incomplete_modules=[])
    checks = _new_selectors(read, head, records, coverage)
    holds = _staged_holds(project, wanted)
    selected = [sha for sha, (tid, _, _) in records.items() if tid in holds]
    rows = {tid: dict(criteria=criteria, commits=0, excluded=Counter(), leads=[])
            for tid, (_, _, _, criteria) in holds.items()}
    for sha in selected:
        tid, stamp, excluded = records[sha]
        row = rows[tid]
        row["commits"] += 1
        if excluded or stamp <= holds[tid][2]:
            row["excluded"][excluded or "predates"] += 1
        elif checks.get(sha):
            row["leads"].append(dict(sha=sha, selectors=sorted(checks[sha])))
    if _staged_holds(project, wanted) != holds:
        raise ValueError("Sampo staging holds moved during discovery")
    tree = read("rev-parse", "--verify", head + "^{tree}").strip().decode("ascii")
    return dict(base=base, head=head, tree=tree, review_only=True, history_is_not_completion=True,
                leading_ids=len(wanted), held=len(rows), matching_commits=len(selected), scan=coverage,
                multiple_commits=sum(r["commits"] > 1 for r in rows.values()),
                missing_criteria=sum(not r["criteria"] for r in rows.values()),
                candidate_tasks=sum(bool(r["leads"]) for r in rows.values()), tasks=rows)


# Inspect recorded claims, including stale ones. A read-only scan cannot confirm a live process or release a lock.
_OWNER_MARKERS = ("worker_proc", "lane_branch", "lead_claim", "pilot_started", "pilot_pid", "claude_pid",
                  "claude_starting", "run_kept", "parked_tip", "parked_for", "run_claim", "builder_proc", "batched_in")


def accepted_recovery(root, project):
    """Find prior acceptances in the build, even after lane removal. Never infer completion."""
    from sampo_lanes import _core, _lane_briefs
    c = _core()

    env = _read_env()
    def read(*args):
        return _git(root, env, *args)[1]

    def tip():
        return read("rev-parse", "--verify", BUILD + "^{commit}").strip().decode("ascii")

    tasks = project / "tasks"
    if (not tasks.is_dir() or tasks.resolve() != tasks
            or read("rev-parse", "--is-shallow-repository").strip() != b"false"):
        raise ValueError("incomplete Sampo recovery inputs")
    head, stamps = tip(), {}
    briefs = _lane_briefs(project, accepted=stamps)
    history = set(read("rev-list", head).decode("ascii").splitlines())
    valid = {k: b.meta["accepted_tip"] for k, b in briefs.items()
             if isinstance(b.meta["accepted_tip"], str) and OID.fullmatch(b.meta["accepted_tip"])}
    owners, rows = Counter(valid.values()), {}
    for tid, oid in valid.items():
        if oid not in history:
            continue
        b = briefs[tid]
        m = b.meta
        # Actions partition the queue. Reasons can overlap, so an owner never hides a review hold.
        reasons = []
        if c.intake_assigned(b) or any(m.get(k) for k in _OWNER_MARKERS):
            reasons.append("check_owner")
        if m.get("changes_asked") or m.get("pilot_escalated") or m.get("verify_gaps"):
            reasons.append("held")
        if owners[oid] > 1:
            reasons.append("shared")
        if m.get("reviewed_tip") != oid or (m.get("returned_tip") and m["returned_tip"] != oid):
            reasons.append("changed")
        rows[tid] = dict(status=b.status, tip=oid, action=reasons[0] if reasons else "recheck", reasons=reasons)
    after = {}
    _lane_briefs(project, accepted=after)
    if stamps != after or head != tip():
        raise ValueError("Sampo acceptance inputs changed")
    return dict(head=head, recommendations_only=True, accepted_records=len(briefs),
                invalid=len(briefs) - len(valid), unreachable=len(valid) - len(rows),
                actions=dict(Counter(r["action"] for r in rows.values())),
                reason_counts=dict(Counter(reason for r in rows.values() for reason in r["reasons"])), tasks=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", default=BUILD)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--branch-order", action="store_true",
                      help="group unmerged tips sharing history in one local walk, without reading the task queue")
    mode.add_argument("--inbox-recovery", action="store_true",
                        help="review new test selectors on Sampo's landed user requests without running them")
    mode.add_argument("--accepted-recovery", action="store_true",
                        help="find open Sampo tasks with an accepted commit in the build, including removed lanes")
    mode.add_argument("--staged-recovery", nargs=2, metavar=("BASE", "HEAD"),
                      help="find review leads for held Sampo tasks between two full commit IDs")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.branch_order:
        try:
            order = branch_order(root, args.build)
        except (OSError, ValueError, subprocess.SubprocessError):
            parser.error("Sampo branch inputs unavailable, incomplete or moving")
        print(json.dumps(order, sort_keys=True, indent=2))
        return
    common = _git(root, _read_env(), "rev-parse", "--path-format=absolute", "--git-common-dir")[1]
    project = Path(os.fsdecode(common).strip()).parent / "state/projects/foreman-4a056f"
    if args.inbox_recovery or args.accepted_recovery or args.staged_recovery:
        if args.build != BUILD:
            parser.error("recovery does not accept a build override")
        try:
            if args.staged_recovery:
                result = staged_recovery(root, project, *args.staged_recovery)
            else:
                result = accepted_recovery(root, project) if args.accepted_recovery else inbox_recovery(root, project)
        except (OSError, ValueError, subprocess.SubprocessError):
            parser.error("Sampo recovery inputs unavailable, incomplete or moving")
        print(json.dumps(result, sort_keys=True, indent=2))
        return
    briefs, cache, hashes = _inputs(project)
    result = reconcile(root, briefs, cache, args.build)
    latest, facts, after = _inputs(project)
    before, now = _bindings(briefs, cache), _bindings(latest, facts)
    result.update(hashes, inputs_changed=hashes != after, cache_key_changed=cache.get("key") != facts.get("key"),
                  changed_lanes=sorted(k for k in before.keys() | now.keys() if before.get(k) != now.get(k)))
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
