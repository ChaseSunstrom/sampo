"""Verified problem-solving outcomes from the existing ledger. Never rerun work or store diagnostic text."""
import collections
import datetime
import os
import re
import statistics
import time

from sampo import core as c
from sampo import runway

DAYS = 28
EVENTS = tuple(k for k in runway.EVENTS if k not in ("task_new", "capture")) + (
    "audit_prepped", "changes_asked", "run_session", "lane_builder", "lane_start")
FIELDS = ("attempts", "rounds", "sessions", "turns", "tokens", "wall_minutes")


def _completed_exit(cmd, result):
    if not isinstance(cmd, str) or not isinstance(result, str) or c.NEVER_RAN in result:
        return None
    result = result.partition(c._RAN_MARK)[0]
    code = c.result_exit(result)
    # run_result flattens its last two output lines. Restore their boundaries for
    # incomplete_check's anchored missing-selector and zero-test checks.
    output = result.partition(" · ")[2].replace(" / ", "\n")
    if c.incomplete_check(cmd, code, output) or (not code and not c.passing_result(result)):
        return None
    return code


def _failure_pair(b):
    """Return the step and second failure's time for two consecutive, completed step runs.
    Typed notes, unrelated steps and AC checks cannot prove a failure. A missed selector,
    timeout, inconclusive run or red-as-expected check never supplies a strike."""
    step = b.current_step()
    if not step:
        return None
    latest = None
    for line in reversed(b.evidence()):
        if not line.startswith(f"- (step {step.n}) ") or c._RAN_MARK not in line:
            continue
        cmd, sep, result = line.partition("` → ")
        stamp = c._TS_TAIL.search(line)
        if not sep or not stamp or c._INCONCLUSIVE in line:
            continue
        if result.startswith("red as expected"):
            return None
        code = _completed_exit(cmd.partition("`")[2], result)
        if code == 0:
            return None
        if not code or not result.startswith("✗ exit "):
            continue
        if latest:
            return step.n, latest
        latest = stamp[1]


def _diagnosed(b, events, step, since):
    """Match fresh proposed claims to H numbers in insertion (rank) order. Only a completed
    mark --run of one of those probes counts. The ledger orders same-second evidence."""
    additions, tested = [], {}
    anchored = False
    for i, row in enumerate(events):
        if row.get("task") != b.id:
            continue
        ts, data = row.get("ts"), row.get("data")
        if not isinstance(ts, str) or ts < since or not isinstance(data, dict):
            continue
        if row.get("event") == "evidence" and data.get("step") == step:
            if not data.get("inconclusive") and _completed_exit(data.get("cmd"), data.get("result")):
                additions.clear()
                tested.clear()
                anchored = True
        elif row.get("event") == "hypothesis" and (anchored or ts > since):
            if isinstance(data.get("claim"), str):
                additions.append((i, data))
            elif type(data.get("n")) is int:
                if data.get("probed") is True:
                    tested[data["n"]] = i
                elif isinstance(data.get("ran"), str) and " → " in data["ran"]:
                    tested.pop(data["n"], None)  # a newer, incomplete attempt replaced the old result
    ranked = set()
    probed = False
    # task hypo add records the claim but no ordinal. Pair the newest additions with
    # the corresponding tail of the brief, never an earlier, identically named H.
    for (i, data), (n, _, text) in zip(reversed(additions), reversed(b.hypotheses())):
        proposal, _, result = text.partition(" · ran `")
        claim, _, probe = proposal.partition(" · why: ")[0].rpartition(" — probe: `")
        if not claim or data.get("proposed") is not True or c._ledger(data["claim"]) != claim[:200]:
            continue
        cmd = probe.removesuffix("`").strip()
        if not cmd or cmd in (":", "true", "false"):
            continue
        ranked.add(" ".join(claim.casefold().split()))
        ran, sep, _ = result.partition("` → ")
        if tested.get(n, -1) > i and sep and ran == cmd:
            probed = True
    return len(ranked) >= 2 and probed


def _probe_hold(p, b):
    """No user text or command escapes the ledger. The existing hypo verb runs probes."""
    failure = _failure_pair(b)
    if not failure:
        return None
    step, since = failure
    # A busy peer can displace a whole diagnosis from a 5,000-event project tail.
    # Bound the read and count this task's rows. Missing history needs fresh evidence.
    task = re.compile(rb'"task"\s*:\s*"' + re.escape(b.id.encode()) + rb'"')
    rows = c._tail_matches(os.path.join(p.dir, "ledger.jsonl"), 5000, task, cap=4 << 20)
    events = (row for row in rows if isinstance(row, dict) and not c.probe_row(row))
    if not _diagnosed(b, events, step, since):
        return (f"Sampo: {b.id} step {step} failed twice. Before editing, rank two distinct causes in order with "
                f"sampo task hypo {b.id} add '<claim>' --probe '<cmd>' for each. Run one proposed probe with "
                f"sampo task hypo {b.id} mark N ruled-out --run '<cmd>' --why '<result>' (or confirmed).")


def _total(sessions, key):
    # run_session's zero tokens also means no usage report. Never mix partial sums with complete ones.
    values = [s.get(key) for s in sessions]
    if values and all(type(x) is int and 0 < x < 2**63 for x in values):
        return sum(values)


_ATTEMPT = ("run_lane", "run_serial", "run_session", "finish", "changes_asked", "touched", "audit_prepped",
            "task_verifying", "gate_passed", "gate_refused", "task_done")


def _copied(events, index):
    """Only the first start can confirm its preview. A plan preflight was already filtered."""
    digest = events[index][2].get("brief_sha256")
    if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
        return False
    # Workset, lessons and repeated focus events can all precede the actual copy.
    # Never pair a preview across a different brief, a launch or recorded work.
    for i in range(index + 1, len(events)):
        _, key, data = events[i]
        if key == "lane_start":
            return data.get("brief_sha256") == digest
        if key == "lane_builder" or key in _ATTEMPT:
            break
    return False


def _row(events, end, owners):
    from sampo import outcomes
    closed = events[end][0]
    start = failure = recalled = source = None
    first_brief = True
    decision = None
    reviews, attempts = [], 0
    launches, sessions = set(), {}
    ended = ambiguous = False
    for index, (at, key, data) in enumerate(events):
        if key in ("run_lane", "run_serial", "run_session"):
            sid = data.get("session_hash")
            if key == "run_session":
                if not sid or sid not in launches or sid in sessions or data.get("session_mismatch"):
                    ambiguous = True
                else:
                    sessions[sid] = data
            elif not ended:
                launches.add(sid)
                if sid and owners[sid] is None:
                    ambiguous = True
        if ended:
            continue
        # serve._lane_start_work focuses and starts a new lane before building the
        # command. Only that exact prefix can precede a fresh run_lane prompt.
        # A re-brief, retained lane or earlier worker is never the initial exposure.
        direct = key in ("run_lane", "run_serial") and "recalled" in data
        if (key == "lane_builder" or direct) and decision is None:
            if direct:
                first_brief = (key == "run_serial" and index == 0 or
                               key == "run_lane" and index == 2 and data.get("resume") is False and
                               events[0][1] == "focus" and events[1][1] == "lane_start")
            if not first_brief:
                decision = "late_brief"
            elif not direct and type(data.get("recalled")) is bool and not _copied(events, index):
                decision = "unconfirmed_copy"
            elif type(data.get("recalled")) is bool and (not direct or not ambiguous and None not in launches):
                recalled = data["recalled"]
                source = data["_pointer"] if recalled else None
                decision = "shown" if recalled else "not_shown"
            else:
                decision = "unavailable_decision" if "recalled" in data else "legacy_brief"
            first_brief = False
        elif key in ("focus", "lane_start") or key in _ATTEMPT:
            first_brief = False  # an observed retry cannot supply the original brief
        if key == "focus" and start is None:
            start = at
        if key in ("changes_asked", "audit_prepped"):
            reviews.append({"event": key, "data": data})
            if key == "changes_asked":
                failure = failure or "review"
        elif key == "finish":
            runs, failed = data.get("runs"), data.get("failed")
            if type(runs) is int and type(failed) is int and runs > 0 and 0 <= failed <= runs:
                attempts += 1
                if failed:
                    failure = failure or "check"
        elif key == "gate_refused":
            failure = failure or "gate"
        elif key == "run_session" and type(data.get("exit")) is int and data["exit"] != 0:
            failure = failure or "runner"
        elif index == end:
            ended = True  # a session's terminal usage may follow its task's close
    identified = bool(launches) and None not in launches and not ambiguous
    matched = list(sessions.values()) if identified and launches == sessions.keys() else []
    tokens = _total(matched, "tokens")
    usage = ("no_launch" if not launches else "missing_session_id" if None in launches else
             "ambiguous_session" if ambiguous else
             "missing_report" if not matched else "missing_tokens" if tokens is None else "complete_tokens")
    year, week, _ = closed.isocalendar()
    return dict(recalled=recalled, source=source, closed_at=closed.timestamp(),
                first_brief=decision or ("runner_without_brief" if launches else "no_brief"), usage=usage,
                week=f"{year}-W{week:02d}", failure=failure or "none recorded", attempts=attempts or None,
                rounds=outcomes.review_rounds(reviews),
                sessions=len(launches) if identified else None,
                turns=_total(matched, "turns"), tokens=tokens,
                wall_minutes=round((closed - start).total_seconds() / 60, 1) if start and start <= closed else None)


def rows(events, statuses, now, root=None, *, files=None):
    """One row per still-verified delivery, in ledger order. A reopen starts a new measurement."""
    # Status is needed only for tasks still carrying close proof at the end of the stream.
    status = statuses if callable(statuses) else statuses.get
    proof = runway.Deliveries(root=root)
    records, ends, generations = collections.defaultdict(list), {}, {}
    edited, later_files = set(), set()
    owners = {}
    for index, e in enumerate(events):
        tid, key = e.get("task"), e.get("event")
        if not isinstance(tid, str):
            continue
        at = c.parse_ts(e.get("ts"))
        if not at or at.timestamp() < now - DAYS * 86400:
            continue
        if at.timestamp() > now:
            # --as-of reads today's file lists. A later attempt on either side makes
            # their overlap unknown. Keep the original close and recorded exposure.
            if files and (key in runway.RESET or key in ("touched", "task_done")):
                later_files.add(tid)
            continue
        if key in ("task_reopen", "lane_reopened_by_revert"):
            records.pop(tid, None)
            edited.discard(tid)
        credited = tid in proof.verified
        proof.observe(e)
        if not credited and tid in proof.verified:
            ends[tid] = len(records[tid])
            generations[tid] = index
        if key in ("task_reopen", "lane_reopened_by_revert"):
            continue
        # An edit already happened before a later briefing. Keep one boundary per
        # task, never a path or a per-edit history.
        if key == "touched" and tid not in edited:
            edited.add(tid)
            records[tid].append((at, key, {}))
        if key != "touched":
            data = e["data"] if isinstance(e.get("data"), dict) else {}
            if key == "gate_passed" and data.get("where") == "focus" and data.get("gates") == ["plan"]:
                continue  # cmd_focus records this preflight immediately before the focus itself
            if key in ("lane_builder", "run_lane", "run_serial"):
                # Bind to a prior verified generation in ledger order. A later re-close cannot
                # supply a different fix, even if both timestamps round to the same second.
                source = data.get("recalled_task")
                stamp = (c.parse_ts(proof.verified[source]) if isinstance(source, str) and source != tid
                         and source in proof.verified else None)
                pointer = (source, generations[source]) if stamp and stamp <= at else None
                choice = {"recalled": data["recalled"], "_pointer": pointer} if "recalled" in data else {}
                if key == "lane_builder":
                    choice["brief_sha256"] = data.get("brief_sha256")
                else:
                    choice.update(session_hash=data.get("session_hash"), resume=data.get("resume"))
                data = choice
            elif key == "lane_start":
                data = {"brief_sha256": data.get("brief_sha256")}
            elif key in ("changes_asked", "audit_prepped"):
                from sampo import outcomes
                data = {"tree": outcomes.row_tree(e)}
            elif key == "finish":
                data = {k: data.get(k) for k in ("runs", "failed")}
            elif key == "run_session":
                data = {k: data.get(k) for k in ("session_hash", "exit", "turns", "tokens", "session_mismatch")}
            else:
                data = {}
            if key in ("run_lane", "run_serial", "run_session"):
                # A session has one launch and one owner across the window, even if
                # the task was reopened. An orphan report cannot bind to a future run.
                sid = data.get("session_hash")
                if not isinstance(sid, str) or not re.fullmatch("[a-f0-9]{24}", sid):
                    data["session_hash"] = None
                elif key != "run_session":
                    owners[sid] = tid if sid not in owners else None
                elif owners.get(sid) != tid:
                    owners[sid] = None
            records[tid].append((at, key, data))
    result = []
    verified = {tid: True for tid in proof.verified if status(tid) == "done"}
    for tid in verified:
        row = _row(records[tid], ends[tid], owners)
        source = row.pop("source")
        row["overlap"] = False if row["recalled"] is False else None
        if source and files and row["rounds"] >= 3:
            prior, generation = source
            if prior in verified and generations[prior] == generation and prior not in later_files and tid not in later_files:
                earlier, final = files(prior), files(tid)
                if earlier and final:
                    row["overlap"] = not earlier.isdisjoint(final)
        result.append(row)
    return result


def _groups(records, field):
    groups = collections.defaultdict(list)
    for row in records:
        groups[row[field]].append(row)
    result = {}
    for name, group in sorted(groups.items()):
        values = {k: [r[k] for r in group if r[k] is not None] for k in FIELDS}
        result[name] = {"n": len(group), "samples": {k: len(v) for k, v in values.items()},
                        **{k: round(statistics.median(v), 1) if v else None for k, v in values.items()}}
    return result


def replay(records):
    """Use only the earlier pointer recorded at brief time. No inference from the files the task eventually edited."""
    known = [r for r in records if r["recalled"] is not None]
    shown = [r for r in known if r["recalled"]]
    hard = [r for r in known if r["rounds"] >= 3]
    return dict(closes=len(records), measured=len(known), shown=len(shown),
                single_finish_after_pointer=sum(r["attempts"] == 1 for r in shown),
                hard_measured=len(hard), hard_shown=sum(r["recalled"] for r in hard))


def coverage(records):
    """Partition all verified closes by observed evidence. Never convert missing exposure to a miss."""
    return {**{key: dict(collections.Counter(row[key] for row in records)) for key in ("first_brief", "usage")},
            "missing_wall_time": sum(row["wall_minutes"] is None for row in records)}


def replay_details(records, now):
    """Compare consecutive 14-day windows on complete cases. File overlap is a proxy, never proof of use."""
    start = now - DAYS * 86400
    mid = now - (DAYS // 2) * 86400
    window = [row for row in records if start <= row["closed_at"] <= now]
    hard = [row["overlap"] for row in window if row["rounds"] >= 3 and row["overlap"] is not None]
    fields = ("rounds", "tokens", "wall_minutes")

    def summary(group):
        complete = [row for row in group if all(row[k] is not None for k in fields)]
        return dict(total=len(group), measured=len(complete),
                    **{k: statistics.median(r[k] for r in complete) if complete else None for k in fields})

    previous = summary([row for row in window if row["closed_at"] < mid])
    recent = summary([row for row in window if row["closed_at"] >= mid])
    lower = None
    if previous["measured"] and recent["measured"]:
        lower = all(recent[k] < previous[k] for k in fields)
    overlap = dict(measured=len(hard), hits=sum(hard), rate=round(sum(hard) / len(hard), 4) if hard else None)
    return dict(previous=previous, recent=recent, all_lower=lower, hard_file_overlap=overlap)


def report(p, *, recall=False, now=None):
    now = time.time() if now is None else now  # T-10101: --as-of centres the windows on a chosen day
    found = {}
    active = archived = None

    def status(tid):
        nonlocal active, archived
        if active is None:
            active = c._task_paths(p, fresh=True)
        path = active.get(tid)
        if not path:
            if archived is None:
                archived = c.archived_paths(p)
            path = archived.get(tid)
        if path:
            try:
                b = c._read_brief(path)
            except (OSError, ValueError):
                return None
            if b.id == tid:
                found[tid] = b
                return b.status

    def files(tid):
        from sampo.recall import fix_files
        return fix_files(found[tid], complete=True)

    records = rows(c.ledger_stream(p, EVENTS, since=c.iso(now - DAYS * 86400)), status, now, p.root,
                   files=files if recall else None)
    if recall:
        return {**replay(records), **replay_details(records, now), "coverage": coverage(records)}
    return {"days": DAYS, "n": len(records), "by_class": _groups(records, "failure"), "by_week": _groups(records, "week")}


def day_start(text):
    """T-10101: the epoch second at the start of a UTC day. The windows end there, so 2026-12-16 centres on 12-02."""
    return datetime.datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc).timestamp()


def cmd_solving(args):
    from sampo import cli
    now = None
    if args.as_of:
        try:
            now = day_start(args.as_of)
        except ValueError:
            return cli.out(args, {"error": "as-of"}, f"--as-of wants a UTC date as YYYY-MM-DD, not {args.as_of!r}")
    result = report(cli.resolve(args, create=False), recall=args.replay, now=now)
    if args.replay:
        text = (f"First observed briefs over {DAYS} days · {result['measured']} of {result['closes']} verified closes "
                f"have a recorded decision.\nAn earlier fix was shown in {result['shown']} briefs. "
                f"{result['single_finish_after_pointer']} of those tasks took one checked finish.\n"
                f"With 3+ review rounds, {result['hard_shown']} of {result['hard_measured']} measured briefs showed "
                "a prior fix. These counts measure exposure. They cannot establish that the builder used the fix.")
        overlap = result["hard_file_overlap"]
        for key in ("first_brief", "usage"):
            counts = result["coverage"][key]
            if counts:
                text += "\n" + key.replace("_", " ").capitalize() + " · " + ", ".join(
                    f"{name.replace('_', ' ')} {value}" for name, value in sorted(counts.items()))
        text += f"\nMissing wall time · {result['coverage']['missing_wall_time']}"
        text += (f"\nThe actual pointer shared a final file in {overlap['hits']} of {overlap['measured']} "
                 "measurable hard cases. Missing proof is unknown.")
        for label in ("previous", "recent"):
            group = result[label]
            text += f"\n{label.capitalize()} 14 days · {group['measured']} complete of {group['total']} closes"
            if group["measured"]:
                text += (f" · medians {group['rounds']} rounds, {group['tokens']} tokens, "
                         f"{group['wall_minutes']} minutes")
        trend = {None: "insufficient data", False: "at least one median did not fall", True: "all three medians fell"}
        text += f"\nRolling comparison · {trend[result['all_lower']]}. No causal attribution."
        return cli.out(args, result, text)
    lines = [f"{result['n']} verified closes in {DAYS} days. Medians use events in this window.",
             "Attempts count checked finishes. Rounds count distinct review trees and uncovered change requests.",
             "Wall time starts at first observed focus.",
             "Sessions count runner launches. Turns and input-equivalent tokens require complete matched reports."]
    for title, key in (("First recorded failure", "by_class"), ("UTC week", "by_week")):
        for name, group in result[key].items():
            values = [f"{k} {group[k]} (n={group['samples'][k]})" for k in FIELDS if group[k] is not None]
            lines.append(f"{title} · {name} · {group['n']} closes · " + ", ".join(values))
    return cli.out(args, result, "\n".join(lines))
