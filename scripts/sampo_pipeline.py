"""Read-only Sampo queue replay. Outputs counts and optional escalation IDs without prompts, commands or filenames."""
import argparse
import collections
import datetime
import json
import math
from zoneinfo import ZoneInfo
import re
import sys
from pathlib import Path

from sampo_flow import rows

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin/lib"))
from sampo import core, lanepilot, models, serve  # noqa: E402

QUEUE = {"run_route", "resume_escalated", "run_lane", "run_serial", "run_session", "run_stalled", "gate_refused",
         "pilot_lens", "pilot_fix", "task_done", "lane_landed", "lane_reopened_by_revert", "task_block", "accepted"}


_WALL_STOP = re.compile(
    r"^(\d\d:\d\d:\d\d) sampo lane land: stopped: (?:"
    r"the merged batch's repo-shape run did not pass, nothing landed: its repo-shape run was cut \(no verdict\) at |"
    r"the repo-shape run of the base ([a-f0-9]{7,64}) has no verdict \(cut at )"
    r"SAMPO_SHAPE_BATCH_WALL_S=([1-9][0-9]{0,8}) s\b")


def land_stops(events, lines):
    """T-13183. Match undated primary stops to dated final-stage events in Chicago time.

    Replay only the evidence decision. A wall is a limit. It is never substituted for elapsed time.
    """
    from sampo import train

    def duration(n):
        return n if type(n) in (int, float) and 0 <= n < 10**9 and math.isfinite(n) else None

    candidates, steps, dependency = [], [], None
    zone = ZoneInfo("America/Chicago")
    for event in events:
        if not isinstance(event, dict):
            continue
        name, data = event.get("event"), event.get("data")
        if not isinstance(data, dict):
            if name in ("lane_train_dependents", "lane_train_step"):
                steps, dependency = [], None
            continue
        if name == "lane_train_dependents":
            steps, dependency = [], duration(data.get("wall"))
        elif name == "lane_train_step":
            steps.append(data)
        elif name == "lane_train_shape_unrun":
            stamp = core.parse_ts(event.get("ts"))
            if not stamp:
                continue
            # A base check may log a second unrun event after the extra modules.
            candidates.append((stamp.astimezone(zone), dependency, tuple(steps)))

    pairs = []
    for line_number, line in enumerate(lines, 1):
        found = _WALL_STOP.match(line)
        if not found:
            continue
        clock, base, limit = found.groups()
        try:
            clock = datetime.time.fromisoformat(clock)
        except ValueError:
            continue
        for index, (at, _, _) in enumerate(candidates):
            # Keep the time-of-day match unique in both directions, including across midnight.
            end = datetime.datetime.combine(at.date(), clock, tzinfo=zone)
            lag = (end - at).total_seconds() % 86400
            if lag <= 30:
                pairs.append((index, line_number, base, int(limit), lag))

    by_event = collections.Counter(pair[0] for pair in pairs)
    by_line = collections.Counter(pair[1] for pair in pairs)
    attempts = []
    for index, line_number, base, limit, lag in pairs:
        if by_event[index] != 1 or by_line[line_number] != 1:
            continue
        at, dep, steps = candidates[index]
        batches = [s for s in steps if s.get("step") == "batch"]
        if len(batches) != 1 or type(batches[0].get("lanes")) is not int or batches[0]["lanes"] <= 0:
            continue
        seconds, waits = {}, {}
        for stage in steps:
            key = stage.get("step")
            if key not in ("batch", "extras", "cull", "bisect", "alone", "base"):
                continue
            for total, metric in ((seconds, "seconds"), (waits, "waited_s")):
                value = duration(stage.get(metric))
                old = total.get(key, 0)
                total[key] = round(old + value, 2) if value is not None and old is not None else None
        if seconds.get("batch") is None:
            continue
        verdict = train.ShapeVerdict("red", repo_reds="recorded") if base else train.ShapeVerdict("cut")
        refused = False
        try:
            train.require_shape_evidence(verdict, base, lambda: None)
        except core.PolicyError:
            refused = True
        attempts.append(dict(stop_line=line_number, anchor=at.isoformat(), log_lag_s=lag,
                             reason="base_missing" if base else "batch_cut", recorded_limit_s=limit,
                             lanes=batches[0]["lanes"], seconds=seconds, waited_s=waits, dependency_s=dep,
                             scheduler_refused=refused))
    return dict(stops=len(attempts), attempts=attempts, current_limit_s=train.shape_batch_wall(),
                ambiguous_pairs=sum(by_event[i] != 1 or by_line[n] != 1 for i, n, *_ in pairs))


def collect(events, details=False):
    """Keep only queue state and distinct paths used for offline retrieval scoring."""
    launches, gates, refusals, findings = {}, collections.Counter(), collections.Counter(), collections.Counter()
    routes, queue = collections.defaultdict(collections.Counter), []
    outcomes = []
    for event in events:
        name, tid = event.get("event"), event.get("task")
        data = event.get("data") or {}
        if name == "pilot_escalate":
            outcomes.append(dict(event=name, task=tid, data={k: data.get(k) for k in ("code", "digest")}))
        elif name in lanepilot.OUTCOME_EVENTS:
            ids = data.get("tasks") if name == "lane_landed" else None
            if isinstance(ids, list) and ids:
                tid_list = ",".join(t for t in ids if isinstance(t, str))
            else:
                tid_list = tid
            outcomes.append(dict(event=name, task=tid_list))
        if name in QUEUE:
            keep = ("model", "tier", "tasks", "tip", "verdict")
            queue.append(dict(event=name, task=tid, data={k: data[k] for k in keep if k in data}))
        if name in ("run_route", "resume_escalated", "review_cost"):
            model = data.get("model")
            routes[name][model if model in ("sonnet", "haiku", "opus", "qwen4-35b") else "other"] += 1
        if name in ("run_lane", "run_serial") and tid:
            launches.setdefault(tid, set())
        elif name == "gate_refused":
            gate = data.get("gate")
            gates[gate if isinstance(gate, str) and re.fullmatch("[a-z_:.-]{1,48}", gate) else "other"] += 1
        elif name == "plan_refused":
            refusals[tid, str(data.get("refused"))] += 1
        elif name == "finding" and tid and data.get("severity") and data.get("verdict") == "reported":
            findings["total"] += 1
            if not data.get("file") and str(data.get("text")).startswith("— "):
                findings["displaced_shape"] += 1
                findings["with_fix"] += bool(data.get("fix"))
                findings["high"] += data.get("severity") == "HIGH"
        elif name == "touched" and tid in launches and data.get("tool") in ("Edit", "Write"):
            path = str(data.get("file") or "")
            if "/plugin/" in path:
                path = "plugin/" + path.rsplit("/plugin/", 1)[1]
            if path.startswith(("plugin/", "scripts/")):
                launches[tid].add(path)
    summary = dict(routes=routes, gates=gates, gate_count=sum(gates.values()), findings=findings,
                   plan_refusals=sum(refusals.values()), repeated_groups=sum(n >= 3 for n in refusals.values()),
                   beyond_three=sum(max(n - 3, 0) for n in refusals.values()), worst=max(refusals.values(), default=0))
    joined = lanepilot.escalation_outcomes(outcomes)
    summary["escalation_outcomes"] = collections.Counter(row["outcome"] for row in joined)
    if details:
        def label(value, pattern):
            return value if isinstance(value, str) and re.fullmatch(pattern, value) else ""
        summary["escalations"] = [dict(task=label(r["tid"], r"T-\d+"),
                                        code=label(r["code"], "run_failed|reply_unparsed|fix_exit"),
                                        digest=label(r["digest"], "[0-9a-f]{8,64}"), outcome=r["outcome"])
                                    for r in joined]
    return summary, queue, launches


def _lookup_commands(text):
    """Direct fm/sampo invocations in simple shell lists. Skip scripts, wrappers and incomplete input."""
    import shlex
    if not isinstance(text, str) or ("sampo" not in text and "fm" not in text) or "<<" in text:
        return
    lexer = shlex.shlex(text, posix=True, punctuation_chars=";&|\n")
    lexer.whitespace, lexer.whitespace_split = " \t\r", True
    try:
        tokens = list(lexer)
    except ValueError:
        return
    chunk = []
    for token in tokens + [";"]:
        if not token or not all(char in ";&|\n" for char in token):
            chunk.append(token)
            continue
        if len(chunk) >= 2 and chunk[0] in ("sampo", "fm"):
            args = chunk[1:chunk.index("--") if "--" in chunk else len(chunk)]
            if args:
                yield args[0], (args[0] in ("which", "help") or bool({"-h", "--help"}.intersection(args)))
        chunk.clear()


def lookups(entries, start, end):
    """One session per transcript with a distinct tool call. Never include commands, tasks or paths in the result."""
    seen, sessions, used = set(), collections.defaultdict(set), collections.defaultdict(set)
    commands, kinds = collections.Counter(), collections.defaultdict(collections.Counter)
    for path, e in entries:
        if e.get("type") != "assistant" or not start[:19] <= str(e.get("timestamp") or "")[:19] < end[:19]:
            continue
        msg = e.get("message")
        if not isinstance(msg, dict) or not isinstance(msg.get("content"), list):
            continue
        side = "sub" if "/subagents/" in path else "main"
        for x in msg["content"]:
            if not isinstance(x, dict) or x.get("type") != "tool_use" or not isinstance(x.get("id"), str) or not x["id"]:
                continue
            key = (str(msg.get("id") or path), x["id"])
            if key in seen:
                continue
            seen.add(key)
            sessions[side].add(path)
            if x.get("name") != "Bash" or not isinstance(x.get("input"), dict):
                continue
            for verb, lookup in _lookup_commands(x["input"].get("command")):
                commands[side] += 1
                if lookup:
                    used[side].add(path)
                    label = verb if verb in ("task", "lane", "capture", "edit", "check", "which", "help") else "other"
                    kinds[side][label] += 1
    out = {}
    for side in ("main", "sub"):
        n, hits = len(sessions[side]), sum(kinds[side].values())
        out[side] = dict(sessions=n, commands=commands[side], lookups=hits, with_lookups=len(used[side]),
                         per_session=round(hits/n, 4) if n else None, kinds=dict(kinds[side]))
    return out


def smith_evidence(folder, start, end):
    """Count only Smith's per-task event streams. The message journals repeat diagnostics."""
    lo, hi = (datetime.datetime.fromisoformat(stamp).timestamp() for stamp in (start, end))
    counts = dict(checks=0, passes=0, lock_denied=0, affected_tasks=0, missing_receipt_blocks=0,
                  invalid_rows=0, unreadable_files=0)
    for path in folder.glob("T-*.events.jsonl"):
        if not re.fullmatch(r"T-[0-9]+\.events\.jsonl", path.name) or path.is_symlink():
            continue
        affected = False
        try:
            with path.open("rb") as stream:
                for line in stream:
                    try:
                        row = json.loads(line)
                        if not isinstance(row, dict) or type(row.get("ts")) not in (float, int):
                            raise ValueError
                    except (ValueError, UnicodeError):
                        counts["invalid_rows"] += 1
                        continue
                    if not lo <= row["ts"] < hi:
                        continue
                    if row.get("event") == "verify":
                        counts["checks"] += 1
                        code = row.get("exit")
                        counts["passes"] += type(code) is int and code == 0
                        if code == 4 and ".lock: permission denied" in str(row.get("output")):
                            counts["lock_denied"] += 1
                            affected = True
                    elif row.get("event") == "blocked" and str(row.get("reason")).startswith(
                            "fm code: no matching evidence for criterion "):
                        counts["missing_receipt_blocks"] += 1
        except OSError:
            counts["unreadable_files"] += 1
        counts["affected_tasks"] += affected
    return counts


def replay(project, start, end, retrieval=False, details=False):
    summary, events, touched = collect(rows(project / "ledger.jsonl", start, end), details=details)
    paths = {"-".join(f.name.split("-", 2)[:2]): f for f in (project / "tasks").glob("T-*-*.md")}
    criteria, tiers, fixes = collections.Counter(), {}, set()
    for tid in touched.keys() & paths.keys():
        b = core.Brief.parse(paths[tid].read_text())
        tiers[tid] = b.tier
        if b.type == "FIX":
            fixes.add(tid)
        count = len(b.acceptance())
        criteria["briefs"] += 1
        criteria["criteria"] += count
        criteria["one"] += count == 1
        criteria["over_three"] += count > 3
        if b.meta.get("batch") or "compound batch" in b.title.lower():
            criteria["batch"] += 1
            criteria["batch_over_three"] += count > 3
            criteria["batch_one"] += count == 1
    summary.update(criteria=criteria, queue=models.queue_funnel(events, tiers), fixes=models.queue_funnel(
        (e for e in events if e["event"] == "lane_landed" or e["task"] in fixes), tiers))
    summary["smith_evidence"] = smith_evidence(project / "code", start, end)
    if retrieval:
        summary["retrieval"] = evaluate(touched, paths, start)
    return summary


def local_window(report, brief, adaptive, edited):
    """Replay the single-task local prompt without optional feedback or revision-specific prefill."""
    prefix = (f"Task {brief.id}: {core.fit(core.plain(core.redact(brief.title)), 200)}\n"
              f"Brief:\n{serve._contract_data(brief)}\nFiles:\n")
    prompt = prefix + serve._group_files(adaptive)
    messages = [dict(role="system", content=serve.DIRECT_PLAN_SYSTEM), dict(role="user", content=prompt)]
    profile = dict(context=4096)
    if models.fit_output(profile, messages, None, 4096) >= 1024:
        report["local_full"] += 1
        return
    # With this contract the old path sent just the first 24 rows if they fit.
    base = adaptive[:24]
    messages[1]["content"] = prefix + "\n".join(base)
    if models.fit_output(profile, messages, None, 4096) < 1024:
        report["local_tight"] += 1
        return
    cost = models.prompt_tokens(messages)
    messages[1]["content"] = prompt
    cap = serve._local_plan_context(profile, messages, True)
    fitted = messages[1]["content"]
    paths = fitted[len(prefix):].splitlines()
    if (not fitted.startswith(prefix) or paths[:len(base)] != base or not set(paths).issubset(adaptive)
            or len(paths) > len(base) + 8 or cap < 1024):
        raise ValueError("local planner lost its contract, paths or reply budget")
    report["local_compared"] += 1
    report["local_added_paths"] += len(paths) - len(base)
    report["local_added_estimate"] += models.prompt_tokens(messages) - cost
    for mode, choices in (("prefix", base), ("named", paths)):
        report[mode + "_hits"] += len(edited.intersection(choices))
        report[mode + "_complete"] += edited.issubset(choices)


def evaluate(touched, paths, start):
    """Same contract snapshot for both rankers. Use history strictly before the observation window."""
    root = str(ROOT)
    tracked = list(filter(None, core._git(root, "ls-files", "-z", timeout=30).split("\0")))
    prior = core._git(root, "log", "-150", "--no-merges", "--before=" + start, "--format=",
                      "--no-renames", "--name-only", "-z", timeout=30)
    if not tracked or not prior:
        raise ValueError("file replay needs tracked paths and prior history")
    recent, known = tuple(filter(None, prior.split("\0"))), set(tracked)
    eligible = sorted(t for t in touched if t in paths and known.intersection(touched[t]))
    reports = {"sample": collections.Counter(), "holdout": collections.Counter()}
    for i, tid in enumerate(eligible):
        report = reports["sample" if i % 5 == 0 else "holdout"]
        b = core.Brief.parse(paths[tid].read_text())
        b.sections = [(k, v) for k, v in b.sections if k in
                      ("Raw request", "Acceptance criteria", "Steps", "Non-goals", "Interpretation")]
        edited = known.intersection(touched[tid])
        report["briefs"] += 1
        report["edited_pairs"] += len(edited)
        wide = serve._plan_files([b], tracked)
        adaptive = serve._augment_candidates([b], tracked, wide, recent)
        local_window(report, b, adaptive, edited)
        if not set(wide).issubset(adaptive):
            raise ValueError("adaptive selection discarded a baseline candidate")
        for label, choices in (("wide", wide), ("adaptive", adaptive)):
            report[label + "_chars"] += len(serve._group_files(choices) if label == "adaptive" else "\n".join(choices))
            report[label + "_hits"] += len(edited.intersection(choices))
            report[label + "_complete"] += edited.issubset(choices)
    return reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--retrieval", action="store_true", help="also score file selection on current briefs")
    parser.add_argument("--escalations", action="store_true", help="include one row per pilot escalation with its next outcome")
    parser.add_argument("--lookups", action="store_true", help="Count Sampo help lookups per transcript only")
    parser.add_argument("--land-stops", action="store_true", help="Replay dated shape wall stops only")
    args = parser.parse_args()
    for value in (args.start, args.end):
        if datetime.datetime.fromisoformat(value).utcoffset() != datetime.timedelta(0) or not value.endswith("Z"):
            parser.error("use UTC bounds ending in Z")
    if args.start >= args.end:
        parser.error("end must follow start")
    state = Path("state/projects/foreman-4a056f")
    if args.lookups:
        if args.retrieval or args.escalations or args.land_stops:
            parser.error("--lookups is a separate report")
        from types import SimpleNamespace
        from sampo import cost
        folders = [d for d in cost.project_folders(SimpleNamespace(root=str(ROOT))) if not Path(d).is_symlink()]
        entries = cost._entries(folders, args.start, need='"tool_use"')
        summary = lookups(entries, args.start, args.end)
    elif args.land_stops:
        if args.retrieval or args.escalations:
            parser.error("--land-stops is a separate report from --retrieval or --escalations")
        with (state / "land.log").open(encoding="utf-8", errors="replace") as log:
            summary = land_stops(rows(state / "ledger.jsonl", args.start, args.end), log)
    else:
        summary = replay(state, args.start, args.end, args.retrieval, args.escalations)
    print(json.dumps(summary, indent=2))
