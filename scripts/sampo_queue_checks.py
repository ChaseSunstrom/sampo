"""Share overlapping Sampo runner checks in a disposable checkout. Never update briefs or publish proof.

Use a read-only Sampo project snapshot. Discovery imports this checkout's tests. Only the optional
--run invokes run.py, with exact, rediscovered identifiers. Command-specific deadlines are reported
for separate acceptance runs. A combined run is diagnostic even when all selected tests pass.
For pytest, probe only native class and method names in the specified module. Pytest fixtures,
keywords, marks and collection rules still require the original acceptance command.
"""
from collections import defaultdict
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "plugin/lib"), str(ROOT / "plugin/tests")]
from sampo import core as c  # noqa: E402
import run  # noqa: E402

NAME = re.compile(r"test_\w+(?:\.\w+){0,2}", re.ASCII)


def _batch_groups(briefs, wanted, origins):
    """Use one host as the packing unit, with a distinct row for every member obligation.
    A missing criterion is unsupported. An otherwise complete host cannot hide it."""
    from sampo_batches import ownership
    hosts, _, members = ownership(briefs)
    if missing := wanted - hosts.keys():
        raise ValueError("expected open batch hosts " + ", ".join(sorted(missing)))
    commands = {}
    for host in sorted(wanted or hosts):
        group = commands[host] = []
        rows = []
        for tid in [host, *sorted(members[host])]:
            for number, command in briefs[tid].verify_cmds() or [(None, None)]:
                rows.append(dict(task=tid, criterion=number))
                group.append(command)
        if origins is not None:
            origins[host] = rows
    return commands


def requests(project, scope, tasks=None, *, origins=None, child_gaps=None):
    """Exclude a whole group if a split member needs its own check and child_gaps is requested."""
    def require_marker():
        marker = project / "run.require-proof"
        if marker.is_symlink() or not marker.is_file():
            raise ValueError("--require-child-check needs the snapshot's regular run.require-proof marker")

    if child_gaps is not None:
        require_marker()
    wanted = set(tasks or ())
    if any(not re.fullmatch(r"T-[0-9]+", tid) for tid in wanted):
        raise ValueError("expected a numeric Sampo task ID")
    briefs = {}
    # Membership of the queue depends on other briefs. Only open status is local to one file.
    for path in sorted((project / "tasks").glob("T-*.md")):
        if wanted and scope == "open":
            label = path.stem.split("-", 2)
            file_id = "-".join(label[:2])
            if file_id not in wanted:
                continue
        if path.is_symlink() or not path.is_file():
            raise ValueError("expected regular task files")
        b = c.Brief.parse(path.read_text(), str(path))
        if not re.fullmatch(r"T-[0-9]+", b.id) or b.id in briefs:
            raise ValueError("invalid or duplicate task ID")
        if wanted and scope == "open" and b.id != file_id:
            raise ValueError("task ID differs from the selected filename")
        if scope in ("cycle-roots", "batch-groups") and (
                not path.name.startswith(b.id + "-") or b.status not in c.OPEN | c.CLOSED):
            raise ValueError("invalid cycle snapshot" if scope == "cycle-roots" else "invalid batch snapshot")
        briefs[b.id] = b
    if not briefs and not wanted:
        raise ValueError("no Sampo task briefs found")

    def checked(commands, groups=None):
        if child_gaps is not None:
            for owner in list(commands):
                ids = {row["task"] for row in groups[owner]} if groups is not None else {owner}
                missing = sorted(t for t in ids if c.split_outcome_gap(briefs[t], directory=project))
                if missing:
                    child_gaps[owner] = missing
                    del commands[owner]
            require_marker()  # The core check is conditional on this file throughout the scan.
        return commands

    if scope == "batch-groups":
        groups = {} if origins is None else origins
        return checked(_batch_groups(briefs, wanted, groups), groups)
    # An unfinished host held in a paused lane can be absent from both the ready queue
    # and the inbox. Include it and every open member for a diagnostic without dispatch.
    selected = {tid: b for tid, b in briefs.items() if scope == "open" and b.status not in c.CLOSED}
    if scope == "cycle-roots":
        from sampo_batches import inspect
        selected = {row["id"]: briefs[row["id"]] for row in inspect(briefs)["outside_roots"]}
    if scope in ("landed", "queue", "all"):
        queued = c.order_queue(c.lane_view(list(briefs.values()), None))[0]
        for b in queued:
            if scope != "landed" or str(b.meta.get("lane_stop", "")).startswith("merged "):
                selected[b.id] = b
    if scope in ("inbox", "all"):
        inbox = project / "INBOX.md"
        if inbox.is_symlink() or not inbox.is_file():
            raise ValueError("expected regular INBOX.md")
        listed = set(re.findall(r"^- (T-[0-9]+) ", inbox.read_text(), re.M))
        for tid, b in briefs.items():
            if tid in listed and b.status not in c.CLOSED:
                selected.setdefault(tid, b)
    missing = wanted - selected.keys()
    if missing:
        raise ValueError("missing or outside the requested scope " + ", ".join(sorted(missing)))
    return checked({tid: [c.verify_of(a.text) for a in b.acceptance()] for tid, b in selected.items()
                    if not wanted or tid in wanted})


LOW_PRIORITY = "nice -n 10 "
UNITTEST = "cd plugin/tests && python3 -m unittest "

PYTEST_KEYWORD = re.compile(
    r"(?:PYTHONPATH=plugin/lib )?python3? -m pytest (?:-q )?plugin/tests/(test_\w+)\.py (?:-q )?-k ([A-Za-z_]\w*)",
    re.ASCII)


def parse(cmd):
    """Extract a narrow named diagnostic. Never execute text from a brief."""
    if cmd:
        cmd = cmd.removeprefix(LOW_PRIORITY)
        if m := PYTEST_KEYWORD.fullmatch(cmd):
            keyword = m[2].lower()
            if keyword in ("not", "and", "or"):
                return None
            return (m[1],), (keyword,), 0
        if cmd.startswith(UNITTEST):
            # Whole modules can pull in imported TestCases that run.py assigns to another file.
            # Resolve each explicit name against the same discovery as a native request.
            names = cmd[len(UNITTEST):].split(" ")
            if all(NAME.fullmatch(name) and "." in name for name in names):
                return tuple(names), (), 0
            return None
    if not cmd or not re.fullmatch(r"python3 plugin/tests/run\.py [\w. -]+", cmd, re.ASCII):
        return None
    names, filters, deadline = [], [], 0
    words = iter(cmd.split()[2:])
    for token in words:
        if NAME.fullmatch(token):
            names.append(token)
        elif token == "-k" and re.fullmatch(r"[\w.]+", part := next(words, "")):
            filters.append(part)
        elif token == "--deadline" and not deadline and re.fullmatch(r"[1-9]\d{0,7}", part := next(words, "")):
            deadline = int(part)
        else:
            return None
    return (tuple(names), tuple(filters), deadline) if names else None


def select(commands, parts):
    parsed = {tid: [parse(x) for x in group] for tid, group in commands.items()}
    names = sorted({name for group in parsed.values() for req in group if req for name in req[0]})
    via = run._imported_classes(names)
    candidates = run._by_module(names, via)
    index = defaultdict(set)
    for tests in parts.values():
        for tid in tests:
            for name in candidates(tid):
                if run._named(name, tid, via.get(name, ())):
                    index[name].add(tid)

    def resolve(req, pytest):
        ns, ks, limit = req
        if pytest:
            # Imported aliases belong to different files. Do not infer a module-wide
            # selection from a filename or introduce pytest semantics into native -k.
            ids = sorted(t for t in index[ns[0]] if t.startswith(ns[0] + ".") and ks[0] in t.partition(".")[2].lower())
            if ids:
                return dict(status="selected", deadline=0, origin="pytest", ids=ids)
            return dict(status="unresolved", deadline=0, origin="pytest")
        hits = [{t for t in index[n] if not ks or any(k in t for k in ks)} for n in ns]
        matches = set().union(*hits)
        if not all(hits) or any(not any(k in t for t in matches) for k in ks):
            return dict(status="unresolved", deadline=limit)
        return dict(status="selected", deadline=limit, ids=sorted(matches))

    cache, tasks, used = {}, {}, set()
    low_priority = False
    total = 0
    for tid, group in parsed.items():
        rows = tasks[tid] = []
        for cmd, req in zip(commands[tid], group):
            if not req:
                rows.append(dict(status="unsupported"))
                continue
            pytest = bool(PYTEST_KEYWORD.fullmatch(cmd.removeprefix(LOW_PRIORITY)))
            key = pytest, req
            if key not in cache:
                cache[key] = resolve(req, pytest)
            row = cache[key]
            if cmd.removeprefix(LOW_PRIORITY).startswith(UNITTEST):
                row = dict(row, origin="unittest")  # the same selection may also have a native request
            rows.append(row)
            ids = row.get("ids", ())
            if ids and cmd.startswith(LOW_PRIORITY):
                low_priority = True
            total += len(ids)
            used.update(ids)
    # Compact against all discovered methods. Compacting a filtered class would expand the run.
    selectors = []
    for cls, ids in sorted(parts.items()):
        chosen = used.intersection(ids)
        if chosen:
            selectors.extend([cls] if chosen == set(ids) else sorted(chosen))
    coverage = dict(all_named=0, some_named=0, none_named=0, empty=0)
    for rows in tasks.values():
        n = sum(row["status"] == "selected" for row in rows)
        kind = "empty" if not rows else "all_named" if n == len(rows) else "some_named" if n else "none_named"
        coverage[kind] += 1
    return dict(diagnostic=True, low_priority=low_priority, tasks=tasks, coverage=coverage, distinct_requests=len(cache), matches=total,
                unique=len(used), duplicate_matches=total - len(used)), selectors


def whole_briefs(report, selectors, limit, previous=None, *, costs=None, cpu_ms=None):
    """Pack whole diagnostics. Prefer small shared sets, then add any complete subsets at zero cost.

    Always bound distinct current methods. Optionally budget measured class CPU as a
    planning estimate. Only current discovery can supply commands or test names.
    """
    def complete(rows):
        return bool(rows) and all(row["status"] == "selected" and not row.get("deadline") for row in rows)

    families, eligible, timed = defaultdict(list), {}, []
    for tid, rows in report["tasks"].items():
        if any(row.get("deadline") for row in rows):
            timed.append(tid)
        if not complete(rows):
            continue
        group = frozenset(m for row in rows for m in row["ids"])
        families[group].append(tid)
        if previous is None or not complete(previous.get(tid)):
            eligible[tid] = group
    used = set()
    # Equal method sets have one cost. Stable order makes the same snapshot reproducible.
    candidates = set(eligible.values())
    unpriced, charged, estimate = [], set(), 0
    if costs is not None:
        # Rank with whole-class prices. Even a partial request pays the entire
        # observed price of a class, once across every task in this batch.
        classes = {g: {m.rsplit(".", 1)[0] for m in g} for g in candidates}
        unpriced = sorted(t for t, g in eligible.items() if not classes[g] <= costs.keys())
        candidates -= {eligible[t] for t in unpriced}

    def rank(group):
        size, count = len(group), len(families[group])
        price = sum(costs[c] for c in classes[group]) if costs is not None else size
        return price / count, size, min(families[group])

    for group in sorted(candidates, key=rank):
        if len(used) == limit:
            break
        if len(group) > limit or len(group - used) > limit - len(used):
            continue
        if costs is not None:
            extra = sum(costs[c] for c in classes[group] - charged)
            if estimate + extra > cpu_ms:
                continue
            charged.update(classes[group])
            estimate += extra
        used.update(group)
    tasks = sorted(t for group, ids in families.items() if group <= used for t in ids)
    matches = sum(len(r["ids"]) for t in tasks for r in report["tasks"][t])
    report["batch"] = dict(tasks=tasks, ids=sorted(used), unique=len(used), matches=matches, limit=limit,
                           timed=sorted(timed), deferred=sorted(eligible.keys() - set(tasks)))
    if costs is not None:
        report["batch"]["cost"] = dict(estimated_ms=estimate, limit_ms=cpu_ms, unpriced=unpriced)
    # A class selector in the original plan certifies it was complete there. Compact only if
    # the new batch still includes every one of its methods. check() verifies this independently.
    full = {s for s in selectors if s.count(".") == 1}
    chosen = defaultdict(set)
    for rows in report["tasks"].values():
        for row in rows:
            for method in row.get("ids", ()):
                cls = method.rsplit(".", 1)[0]
                if method in used:
                    chosen[cls].add(method)
                else:
                    full.discard(cls)
    return [s for cls in sorted(chosen) for s in ([cls] if cls in full else sorted(chosen[cls]))]


def check(selectors, expected):
    if not selectors or not all(NAME.fullmatch(s) for s in selectors):
        raise ValueError("no safe named runner selection")
    hit, parts = set(), {}
    run.classes(["test*.py"], [], names=selectors, hit=hit, parts=parts)
    if set(selectors) != hit or expected != {x for group in parts.values() for x in group}:
        raise ValueError("runner discovery changed the requested selection")


def discover(commands):
    if run.skipped():
        raise ValueError("unset FOREMAN_SKIP_TESTS before collecting the diagnostic")
    parts = {}
    # Ask the runner for complete modules. Asking for a single method here could
    # make select() compact it to a class and inadvertently run unrequested tests.
    modules = {name.partition(".")[0] for group in commands.values() for cmd in group
               if (req := parse(cmd)) for name in req[0]}
    if modules:
        run.classes(["test*.py"], [], names=sorted(modules), parts=parts)
    report, selectors = select(commands, parts)
    if selectors:
        check(selectors, {x for group in report["tasks"].values() for row in group for x in row.get("ids", ())})
    return report, selectors


LOG_LIMIT = 8 * 1024 * 1024


def _bounded_file(path, limit):
    import stat
    try:
        with open(path, "rb", opener=lambda p, f: os.open(p, f | os.O_NOFOLLOW | os.O_NONBLOCK)) as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
                raise ValueError("expected a bounded regular diagnostic file")
            data = stream.read(limit + 1)
    except OSError:
        raise ValueError("could not open regular diagnostic file") from None
    if len(data) != info.st_size or b"\0" in data:
        raise ValueError("diagnostic file changed or contains binary data")
    return data


PLAN_LIMIT = 48 * 1024 * 1024


def _unique_fields(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate fields")
    return data


def read_class_costs(path):
    """Only fully measured local rows from run.py's .json.classes sidecar can set a price."""
    try:
        raw = json.loads(_bounded_file(path, 8 * 1024 * 1024).decode("utf-8"), object_pairs_hook=_unique_fields)
        rows = raw["classes"]
        if not isinstance(rows, dict) or len(rows) > 16384:
            raise ValueError
        costs = {}
        for cls, row in rows.items():
            if not isinstance(row, list) or len(row) != 5:
                raise ValueError
            decision, cpu, count, missing, remote = row
            if (decision in ("bypass", "forced", "sampled", "changed", "cold")
                    and type(cpu) in (int, float) and 0 < cpu <= 86400
                    and all(type(i) is int for i in (count, missing, remote))
                    and count > 0 and missing == remote == 0):
                costs[cls] = math.ceil(cpu * 1000)
        if not costs:
            raise ValueError
        return costs
    except (ValueError, RecursionError, TypeError, KeyError):
        raise ValueError("expected a runner class profile with local CPU measurements") from None


def read_plan(path):
    """Load a previous diagnostic for comparison only. No historical ID goes into argv."""
    raw = _bounded_file(path, PLAN_LIMIT)
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_fields)
        if not isinstance(obj, dict) or obj.get("diagnostic") is not True or not isinstance(obj.get("tasks"), dict):
            raise ValueError
        for task, rows in obj["tasks"].items():
            if not re.fullmatch(r"T-[0-9]{1,16}", task) or not isinstance(rows, list):
                raise ValueError
            for row in rows:
                if not isinstance(row, dict) or row.get("status") not in ("unsupported", "selected", "unresolved"):
                    raise ValueError
                ids = row.get("ids", [])
                if (not isinstance(ids, list) or bool(ids) != (row["status"] == "selected")
                        or any(not isinstance(m, str) or not NAME.fullmatch(m) or m.count(".") != 2 for m in ids)
                        or ids != sorted(set(ids)) or type(row.get("deadline", 0)) is not int):
                    raise ValueError
        return obj["tasks"]
    except (ValueError, RecursionError):
        raise ValueError("invalid previous diagnostic plan") from None


def compare(report, previous):
    """Show both task-local changes and the net change in distinct method IDs."""
    def methods(tasks):
        return {m for rows in tasks.values() for row in rows for m in row.get("ids", ())}

    current = report["tasks"]
    old, new = methods(previous), methods(current)
    added = new - old
    report["drift"] = dict(added=len(added), removed=len(old - new),
                           new_tasks=sorted(current.keys() - previous.keys()),
                           dropped_tasks=sorted(previous.keys() - current.keys()),
                           changed_tasks=sorted(t for t in current.keys() & previous.keys() if current[t] != previous[t]))
    return added


def partial_jobs(path):
    """Retry jobs with unittest skips or expected failures only after an otherwise successful run."""
    try:
        rec = json.loads(_bounded_file(path, LOG_LIMIT).decode("utf-8"), object_pairs_hook=_unique_fields)
    except (ValueError, RecursionError):
        raise ValueError("expected one partial runner record") from None
    jobs = rec.get("partial_jobs") if isinstance(rec, dict) else None
    if (not run.valid_job_index(jobs) or rec.get("ok") is not True or rec.get("partial") is not True
            or type(rec.get("n_partial")) is not int or len(jobs) != rec["n_partial"]
            or type(rec.get("ran")) is not int or rec["ran"] < len(jobs)
            or any(type(rec.get(k)) is not int or rec[k] for k in ("n_failed", "n_not_run", "n_admission_stop"))
            or rec.get("not_run") != [] or rec.get("failed_jobs") or rec.get("failed") or rec.get("unconfirmed")
            or any(n.count(".") == 2 and n.rsplit(".", 1)[0] in jobs for n in jobs)):
        raise ValueError("expected a finished partial run with distinct, non-overlapping job IDs")
    return jobs


def failed_jobs(path):
    """Read one finished run.py report. Its job names can only narrow discovery."""
    data = _bounded_file(path, LOG_LIMIT)
    if data.lstrip().startswith(b"{"):
        try:
            rec = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_fields)
        except (ValueError, RecursionError):
            raise ValueError("expected one runner record") from None
        names = c.record_failed_jobs(rec)
        if (not names or type(rec.get("n_not_run")) is not int or rec["n_not_run"] != 0 or rec.get("not_run") != []
                or any(n.count(".") == 2 and n.rsplit(".", 1)[0] in names for n in names)):
            raise ValueError("expected a finished run with distinct, non-overlapping failed job IDs")
        return names
    names = []
    summary = False
    for raw in data.splitlines():
        if len(raw) > 65536:
            raise ValueError("overlong runner log line")
        line = raw.decode("utf-8", errors="replace").strip()
        if not line:
            continue
        if line.startswith(("not run (", "not run class:", "INCOMPLETE", "NO TESTS RAN")):
            raise ValueError("expected one complete runner log")
        if line.startswith("failed class:"):
            job = line.removeprefix("failed class:").strip()
            if summary or not NAME.fullmatch(job) or job.count(".") not in (1, 2):
                raise ValueError("invalid runner job")
            names.append(job)
        elif line.startswith("Ran ") and " jobs," in line:
            if summary or not names:
                raise ValueError("expected one complete runner log")
            summary = True
        elif not summary and line.startswith("FAILED (") and " classes:" in line:
            raise ValueError("runner summary without jobs")
    # The native runner may show classes rather than individual jobs in its final five names.
    # Use its shared display grammar for both versions. Only the full job block can narrow a retry.
    distinct = set(names)
    if not summary or c.runner_class_count("plugin/tests/run.py", data.decode("utf-8", "replace"), names) is None:
        raise ValueError("expected distinct failures and a complete runner summary")
    if any(job.count(".") == 2 and job.rsplit(".", 1)[0] in distinct for job in names):
        raise ValueError("overlapping class and method failures")
    return names


def retry_selection(report, selectors, jobs, *, key="retry"):
    """Intersect diagnostic jobs with already approved methods. Never widen a -k filter."""
    approved = {s for s in selectors if s.count(".") == 1}
    jobs = set(jobs)
    affected, used, hit = set(), set(), set()
    matches = 0
    for tid, rows in report["tasks"].items():
        for row in rows:
            for method in row.get("ids", ()):
                cls = method.rsplit(".", 1)[0]
                if cls in jobs or method in jobs:
                    hit.add(cls if cls in jobs else method)
                    used.add(method)
                    affected.add(tid)
                    matches += 1
    if (not jobs and key == "retry") or jobs != hit:
        raise ValueError("diagnostic job outside rediscovered selection")
    by_class = defaultdict(list)
    for test in sorted(used):
        by_class[test.rsplit(".", 1)[0]].append(test)
    selected = []
    for cls, methods in by_class.items():
        selected.extend([cls] if cls in approved and cls in jobs else methods)
    report[key] = dict(tasks=sorted(affected), ids=sorted(used), unique=len(used), matches=matches)
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Sampo project snapshot containing tasks/")
    parser.add_argument("--scope", choices=("landed", "queue", "inbox", "all", "open", "cycle-roots", "batch-groups"), default="landed",
                        help="all combines the queue and open inbox. open also includes held, batched, "
                             "blocked and deferred briefs in tasks/ without changing dispatch eligibility. "
                             "cycle-roots selects outside prerequisites of circular waits, including held tasks. "
                             "batch-groups packs each open host with every open member, selected by host ID")
    parser.add_argument("--task", action="append", metavar="ID", help="select an ID within the scope, repeat to combine")
    parser.add_argument("--require-child-check", action="store_true",
                        help="use the snapshot's run.require-proof marker. Exclude and report groups whose "
                             "split children have only inherited checks, before test discovery")
    parser.add_argument("--compare-plan", type=Path, metavar="JSON",
                        help="compare current test coverage against a saved diagnostic report")
    parser.add_argument("--new-only", action="store_true",
                        help="select only method IDs absent from the previous plan, regardless of past outcomes")
    parser.add_argument("--batch-methods", type=int, metavar="N",
                        help="fit complete, untimed briefs into at most N distinct diagnostic methods")
    parser.add_argument("--batch-cpu", type=int, metavar="SECONDS",
                        help="with --batch-methods, estimate local CPU from --class-costs and defer unpriced tasks")
    parser.add_argument("--class-costs", type=Path, metavar="PATH",
                        help="run.py .json.classes profile for --batch-cpu. Does not limit runtime or prove any result")
    parser.add_argument("--newly-covered", action="store_true",
                        help="with --compare-plan, batch briefs newly complete on this tree and free subsets")
    retry = parser.add_mutually_exclusive_group()
    retry.add_argument("--failed-log", type=Path, metavar="PATH",
                       help="retry only failed classes or methods from one finished runner log or indexed JSON record within this selection")
    retry.add_argument("--partial-record", type=Path, metavar="JSON",
                       help="retry jobs with skips or expected failures from one successful indexed runner record")
    parser.add_argument("--require-all", action="store_true",
                        help="refuse empty briefs and unresolved or unsupported checks before running any tests")
    parser.add_argument("--run", action="store_true", help="execute the diagnostic once, sending runner output to stderr")
    parser.add_argument("-j", type=int, choices=range(1, 5), default=2)
    parser.add_argument("--deadline", type=int, default=5400)
    args = parser.parse_args()
    if args.deadline <= 0:
        parser.error("deadline must be positive")
    narrowing = args.failed_log or args.partial_record
    if args.batch_methods is not None and (args.batch_methods < 1 or args.new_only or narrowing):
        parser.error("--batch-methods needs a positive limit and excludes --new-only and retry options")
    if args.batch_cpu is not None or args.class_costs:
        if not args.batch_methods or not args.class_costs or not args.batch_cpu or args.batch_cpu < 1:
            parser.error("use --class-costs with --batch-methods and a positive --batch-cpu")
    if args.newly_covered and (not args.compare_plan or not args.batch_methods):
        parser.error("--newly-covered needs --batch-methods and --compare-plan")
    if args.new_only and (not args.compare_plan or narrowing):
        parser.error("--new-only needs --compare-plan and cannot be combined with retry options")
    try:
        costs = read_class_costs(args.class_costs) if args.class_costs else None
        previous = read_plan(args.compare_plan) if args.compare_plan else None
        if narrowing:
            jobs = partial_jobs(narrowing) if args.partial_record else failed_jobs(narrowing)
        gaps, options = {}, {}
        if args.require_child_check:
            options["child_gaps"] = gaps
        if args.scope == "batch-groups":
            options["origins"] = {}
        report, selectors = discover(requests(args.project, args.scope, args.task, **options))
        if "origins" in options:
            report["batch_groups"] = options["origins"]  # includes excluded hosts, never criterion text
        if args.require_child_check:
            report["missing_child_checks"] = gaps
        if previous is not None:
            added = compare(report, previous)
            if args.new_only:
                selectors = retry_selection(report, selectors, added, key="new_only")
                if selectors:
                    check(selectors, added)
        if args.batch_methods:
            selectors = whole_briefs(report, selectors, args.batch_methods, previous if args.newly_covered else None,
                                     costs=costs, cpu_ms=(args.batch_cpu or 0) * 1000)
            if selectors:
                check(selectors, set(report["batch"]["ids"]))
        if narrowing:
            key = "partial_retry" if args.partial_record else "retry"
            selectors = retry_selection(report, selectors, jobs, key=key)
            check(selectors, set(report[key]["ids"]))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, sort_keys=True), flush=True)
    if args.require_all:
        incomplete = [tid for tid, rows in report["tasks"].items()
                      if not rows or any(row["status"] != "selected" for row in rows)]
        if args.batch_methods:
            incomplete = sorted(report["tasks"].keys() - set(report["batch"]["tasks"]))
        incomplete.extend(sorted(gaps))
        if incomplete or not report.get("unique"):
            parser.error("no complete test selection for " + (", ".join(sorted(incomplete)) or "this scope"))
    if args.run:
        if not selectors:
            parser.error("no named tests to run")
        argv = [sys.executable, "plugin/tests/run.py", "-j", str(args.j), "--deadline", str(args.deadline)]
        # Overlapping checks share one invocation with the lower requested CPU priority.
        if report.get("low_priority"):
            argv = LOW_PRIORITY.split() + argv
        return subprocess.run(argv + selectors, cwd=ROOT, stdout=sys.stderr).returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
