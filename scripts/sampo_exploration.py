"""Read-only T-6052 builder reply accounting. No prompts, paths, commands or model output in reports."""
import argparse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugin/lib"))
from sampo import core, cost  # noqa: E402


def _tools(content):
    """Observed calls, not inferred intent. A mixed edit and read is an edit."""
    flags = set()
    for block in content if isinstance(content, list) else ():
        if not isinstance(block, dict) or block.get("type") != "tool_use":
            continue
        name = str(block.get("name", "")).lower().split("__")[-1]
        if name in ("write", "edit", "multiedit", "notebookedit", "apply_patch"):
            flags.add("edit")
        if name in ("read", "grep", "glob", "outline"):
            flags.add("explore")
        args = block.get("input")
        if name == "bash" and isinstance(args, dict):
            cmd = str(args.get("command", "")).strip()
            if re.match(r"(?:apply_patch|patch|sed -i\S*)(?:\s|$)", cmd):
                flags.add("edit")
            if re.match(r"(?:cat|head|tail|grep|rg|git grep|(?:sampo|fm) outline)(?:\s|$)", cmd):
                flags.add("explore")
    return flags


def _events(path):
    if path:
        try:
            with core.open_regular(path) as stream:
                left = cost.PER_LANE_MAX_BYTES
                while line := stream.readline(min(left, 4 << 20) + 1):
                    if len(line) > min(left, 4 << 20):
                        break
                    left -= len(line)
                    if line.strip():
                        yield json.loads(line)
                else:
                    return
        except (ValueError, OSError, RecursionError):
            pass
    yield None  # incomplete transcripts are never treated as free work


def summarize(transcripts):
    """Merge streamed content by ID and order the first block of each reply across a lane's sessions."""
    unknown, lanes, owner = set(), defaultdict(dict), {}
    for task, rows in transcripts:
        seen = lanes[task]
        for event in rows:
            if not isinstance(event, dict):
                unknown.add(task)
                break
            if event.get("type") != "assistant":
                continue
            m = event.get("message")
            try:
                when = datetime.fromisoformat(event["timestamp"])
                mid = m["id"]
                if not when.tzinfo or not isinstance(mid, str) or not mid:
                    raise ValueError
            except (KeyError, ValueError, TypeError, OverflowError):
                unknown.add(task)
                break
            prior = owner.setdefault(mid, task)
            if prior != task:
                unknown.update((task, prior))
                break
            row = seen.setdefault(mid, [when, set(), None])
            row[0] = min(when, row[0])
            row[1].update(_tools(m.get("content")))
            usage = m.get("usage")
            if isinstance(usage, dict):
                amounts = {k: usage.get(field, 0) for k, field in cost.PER_LANE_KINDS.items()}
                if ("input_tokens" not in usage or "output_tokens" not in usage
                        or any(type(v) is not int or v < 0 for v in amounts.values())):
                    unknown.add(task)
                else:
                    row[2] = amounts
    report, shares, tokens = {}, [], []
    no_edit = 0
    for task, msgs in lanes.items():
        if task in unknown or not msgs or any(row[2] is None for row in msgs.values()):
            unknown.add(task)
            continue
        ordered = sorted(msgs.values(), key=lambda row: row[0])
        first = next((i for i, row in enumerate(ordered) if "edit" in row[1]), None)
        if first is None:
            no_edit += 1
            continue
        def sums(rows):
            return {key: sum(row[2][key] for row in rows) for key in cost.PER_LANE_KINDS}
        before = ordered[:first]
        amounts = sums([r for r in before if "explore" in r[1]])
        total = sums(ordered)
        if not sum(total.values()):
            unknown.add(task)
            continue
        shares.append(100 * sum(amounts.values()) / sum(total.values()))
        tokens.append(sum(amounts.values()))
        report[task] = dict(total=total, pre_edit=sums(before), explore=amounts)
    return dict(measured=len(report), no_edit=no_edit, incomplete=len(unknown), lanes=report,
                median_explore_tokens=statistics.median(tokens) if tokens else None,
                median_explore_pct=round(statistics.median(shares), 2) if shares else None)


def measure(p, days):
    now = datetime.now(timezone.utc).replace(microsecond=0)
    start = (now - timedelta(days=days)).isoformat().replace("+00:00", "Z")
    end = now.isoformat().replace("+00:00", "Z")
    bound, runs = defaultdict(set), set()
    for e in core.ledger_events(p, ("subagent", "builder_mark", "lane_builder"), since=start):
        data = e.get("data")
        if not isinstance(data, dict) or not start <= str(e.get("ts")) < end:
            continue
        if e["event"] == "subagent":
            if data.get("agent_type") and cost._role_of(data["agent_type"]) == "builder":
                runs.add((str(data.get("agent_id") or ""), str(data.get("transcript") or "")))
            continue
        agent = data.get("agent")
        if e["event"] == "lane_builder":
            match = re.search(r"agent-([\w-]+)/?$", str(data.get("path") or ""))
            agent = match[1] if match else None
        if agent:
            bound[str(agent)].update(cost._tids(e.get("task")))
    roots = cost.transcript_roots(cost.project_folders(p))
    matched = [(next(iter(bound[a])), path) for a, path in sorted(runs)
               if a and len(bound[a]) == 1 and re.fullmatch(r"T-\d+", next(iter(bound[a])))]
    result = summarize((task, _events(cost._safe(path, roots))) for task, path in matched)
    return dict(start=start, end=end, builder_runs=len(runs), unmatched_runs=len(runs) - len(matched), **result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=14, choices=range(1, 32))
    args = parser.parse_args()
    project = core.find_project(str(Path.cwd()))
    if not project or Path(project.root).resolve() != Path.cwd() or not Path("scripts/sampo_flow.py").is_file():
        parser.error("run from the Sampo integration checkout")
    print(json.dumps(measure(project, args.days), sort_keys=True))
