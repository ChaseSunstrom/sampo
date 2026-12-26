"""T-5104: compare today's affected selector with recorded red merges. Never run their tests."""
import collections
import json
import os
import re

from sampo import core as c


_SHA = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})")
_CLASS = re.compile(r"(test_\w+\.\w+)(?:\.\w+)?")
_LIMIT = ("Replay uses today's selector, templates and available run cache, without task history or graph edges. "
          "It measures selection only. No tests ran.")


def selected(command):
    """Whole modules or explicit classes. An unfamiliar command or filter cannot prove coverage."""
    result = set()
    if not command:
        return result
    for part in command.split(" && "):
        if not re.fullmatch(r"python3 plugin/tests/run\.py(?: test_\w+(?:(?:::|\.)\w+)?)+", part):
            return None
        result.update(name.replace("::", ".") for name in part.split()[2:])
    return result


def _records(p, since):
    from sampo import lanes
    for sha, row in lanes.pm_records(p).items():
        if row.get("state") not in ("red", "kept", "semantic", "reverted", "conflict") and not row.get("kept_at"):
            continue
        at = c.utc_iso(row.get("at"))
        if not c.parse_ts(at):
            yield None, None
        elif at >= since:
            # A re-verify after other reverts judged a different tree from the merge.
            if row.get("after_reverts") or row.get("run_at", sha) != sha:
                yield None, None
            else:
                yield sha, row.get("classes")
    # land_train names landed lanes. The matching left-out verdicts live in lane_train_red.
    # Older rows lack the merge and the branch may since have changed. Never substitute its tip.
    for row in c.ledger_events(p, ("lane_train_red",), since=since):
        data = row.get("data")
        if isinstance(data, dict) and c.parse_ts(c.utc_iso(row.get("ts"))):
            yield data.get("merge"), data.get("failing")
        else:
            yield None, None


def _replay(p, sha):
    from sampo import cli
    pre = c.driver_args(p.root)
    if pre is None:
        return None
    parent = c._git(p.root, *pre, "rev-parse", "--verify", sha + "^1").strip()
    if not _SHA.fullmatch(parent):
        return None
    with c.scratch_dir("sampo-select-", p.root) as folder:
        root = os.path.join(folder, "tree")
        state = os.path.join(folder, "state")
        os.mkdir(state)
        meta = c.read_meta(p)
        scratch = c.Project(p.slug, root, state, lane=root)
        c.write_atomic(os.path.join(scratch.dir, "meta.json"),
                       json.dumps({k: meta[k] for k in ("checks", "affected", "affected_by") if k in meta}))
        try:
            # Keep the original git common dir for the run cache. Do not run checkout hooks,
            # materialize symlinks or let a historical attributes file launch a filter.
            if c._git(p.root, *pre, "-c", "core.symlinks=false", "worktree", "add", "-q", "--detach",
                      root, sha, timeout=120, fail=None) is None:
                return None
            if c._git(root, "rev-parse", "HEAD").strip() != sha:
                return None
            paths = c._git(root, "diff", "--name-only", "--no-renames", "-z", parent, sha, timeout=30, fail=None)
            if paths is None or "\ufffd" in paths:
                return None
            changed = paths.rstrip("\0").split("\0") if paths else []
            command, _, _ = cli.affected(scratch, since=parent, only=changed, replay=True)
            return selected(command)
        finally:
            c._git(p.root, *pre, "worktree", "remove", "--force", root, timeout=60)


def report(p, days):
    from sampo import cli
    by_merge = collections.defaultdict(set)
    gaps = collections.Counter()
    for sha, names in _records(p, c.iso(c.clock().timestamp() - days * 86400)):
        if not isinstance(sha, str) or not _SHA.fullmatch(sha):
            gaps["missing merge, date or exact judged tree"] += 1
            continue
        if not isinstance(names, list) or not names:
            gaps["no failing class"] += 1
            continue
        classes = set()
        for name in names:
            match = _CLASS.fullmatch(name) if isinstance(name, str) else None
            if match:
                classes.add(match[1])
            else:
                gaps["unrecognized failure"] += 1
        if classes:
            by_merge[sha].update(classes)
    merges = classes_seen = 0
    misses = []
    for sha, classes in by_merge.items():
        try:
            picked = _replay(p, sha)
        except (OSError, ValueError, cli.UsageError, c.PolicyError):
            picked = None
        if picked is None:
            gaps["unavailable merge or unsupported selector"] += 1
            continue
        merges += 1
        classes_seen += len(classes)
        for name in sorted(classes):
            if name not in picked and name.partition(".")[0] not in picked:
                misses.append({"merge": sha, "class": name})
    if not merges and not gaps:
        gaps["no recorded red merges in window"] += 1
    return dict(merges=merges, classes=classes_seen, missed=len(misses), misses=misses, limit=_LIMIT,
                inconclusive=sum(gaps.values()), gaps=dict(gaps))


def cmd(args):
    from sampo import cli
    if (args.action != "run" or not args.affected or args.words or not 1 <= args.backtest <= 36500 or
            any(getattr(args, k, None) for k in ("why", "since", "hold", "shape_green", "evidence", "step", "ac",
                                                 "all_steps", "lock", "repeat", "python", "clear", "for_ext"))):
        raise cli.UsageError("use sampo check --affected --backtest DAYS alone (1 to 36500 days)")
    data = report(cli.resolve(args), args.backtest)
    lines = [_LIMIT] + [f"miss {m['merge']} {m['class']}" for m in data["misses"]]
    lines += [f"{key}: {n}" for key, n in data["gaps"].items()]
    lines.append(f"Replayed {data['merges']} red merges, {data['classes']} classes, {data['missed']} missed, "
                 f"{data['inconclusive']} gaps" + (" (inconclusive)" if data["inconclusive"] or not data["merges"] else ""))
    cli.out(args, data, "\n".join(lines))
    return 1 if data["missed"] else 2 if data["inconclusive"] or not data["merges"] else 0
