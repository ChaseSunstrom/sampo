"""Read-only Sampo throughput and dispatch view. UTC bounds, no command or transcript content."""
import argparse
import collections
import datetime
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import time
import re

# Isolated Python omits the script directory. Resolve the helper beside this script, even from another checkout.
_SCRIPTS = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(_SCRIPTS.parent / "plugin/lib"), str(_SCRIPTS)]


def brief_cache(project, kind):
    """Read-only reports can also inspect snapshots taken before versioned names existed."""
    from sampo import core
    current = project / {"active": core.BRIEF_ACTIVE, "open": core.BRIEF_OPEN}[kind]
    return current if current.exists() else project / f"briefs-{kind}.json"


def rows(path, start, end):
    # Restrict JSON decoding to records in the interval. Keep physical order across concurrent writers.
    lo, hi = start.encode(), end.encode()
    with path.open("rb") as stream:
        for line in stream:
            stamp = re.search(rb'"ts"\s*:\s*"([^"]+)"', line[:150])
            if stamp and lo <= stamp[1] < hi:
                try:
                    yield json.loads(line)
                except (ValueError, UnicodeError):
                    continue


def _session(event):
    key = (event.get("data") or {}).get("session_hash")
    if isinstance(key, str) and re.fullmatch(r"[0-9a-f]{24}", key):
        return event["task"], key


_REVIEW_COUNTERS = ("input", "output", "cache_read", "cache_creation")


def _review_tokens(data):
    # A provider with no usage gives four zeroes. Older attempts may have cache and output counts only.
    numbers = {k: data[k] for k in _REVIEW_COUNTERS if type(data.get(k)) is int and data[k] >= 0}
    return numbers if any(numbers.values()) and data.get("missing_tokens", False) is False else {}


def _quoted_usd(value):
    return type(value) in (int, float) and 0 <= value < 2**63


class _ReviewEffort:
    """One stream of call receipts. Read retries are a subset, never a second charge.
    Count only observed phases. Incomplete lists, partial meters and unquoted prices
    withhold complete totals without losing measured subtotals or individual counters."""

    def __init__(self):
        self.all, self.reads, self.phases = (collections.Counter() for _ in range(3))
        self.incomplete = self.stops = self.cuts = 0

    def add(self, data):
        calls = data.get("calls")
        if not isinstance(calls, list):
            self.incomplete += 1
            return
        # The ledger caps long lists and keeps the original length in calls_n.
        size = data.get("calls_n", len(calls))
        partial = type(size) is not int or size != len(calls)
        lenses = data.get("lenses")
        if isinstance(lenses, list) and len(lenses) > len(calls):
            partial = True
        if not calls and (_review_tokens(data) or data.get("usd") or data.get("missing_token_calls")):
            partial = True
        for call in calls:
            phase = call.get("phase") if isinstance(call, dict) else None
            if phase not in ("initial", "repair", "permission", "read_retry"):
                partial = True
                continue
            self.phases[phase] += 1
            if type(call.get("cut")) is bool:
                self.stops += 1
                self.cuts += call["cut"]
            tokens, usd = _review_tokens(call), call.get("usd")
            for bucket in ((self.all, self.reads) if phase == "read_retry" else (self.all,)):
                bucket["calls"] += 1
                bucket.update(tokens)
                for field in tokens:
                    bucket[field + "_count"] += 1
                if len(tokens) == len(_REVIEW_COUNTERS):
                    bucket["measured_tokens"] += sum(tokens.values())
                else:
                    bucket["missing_token_calls"] += 1
                    bucket["partial_token_calls"] += bool(tokens)
                if _quoted_usd(usd):
                    bucket["reported_usd"] += usd
                else:
                    bucket["unpriced_calls"] += 1
            if phase == "read_retry":
                size = call.get("read_evidence_bytes")
                if type(size) is int and size >= 0:
                    self.reads["with_evidence" if size else "hint_only"] += 1
                    self.reads["measured_evidence_bytes"] += size
                else:
                    self.reads["unknown_evidence"] += 1
        self.incomplete += partial

    def totals(self, bucket):
        n = bucket["calls"]
        missing, unpriced = bucket["missing_token_calls"], bucket["unpriced_calls"]
        price = round(bucket["reported_usd"], 6) if n > unpriced else None
        # Legacy attempts often have only cache and output counts. Keep their lower bound
        # separate from complete receipts. Never fill holes from a parent run or a sibling.
        observed = sum(bucket[k] for k in _REVIEW_COUNTERS)
        return dict(calls=n, missing_token_calls=missing, unpriced_calls=unpriced,
                    partial_token_calls=bucket["partial_token_calls"], observed_tokens=observed or None,
                    measured_tokens=bucket["measured_tokens"], reported_usd=price,
                    tokens=None if self.incomplete or missing else bucket["measured_tokens"],
                    usd=None if self.incomplete or unpriced else (price if n else 0),
                    **{k: bucket[k] if n and not self.incomplete and bucket[k + "_count"] == n else None
                       for k in _REVIEW_COUNTERS})

    def report(self):
        retry = self.totals(self.reads)
        retry.update({k: self.reads[k] for k in ("with_evidence", "hint_only", "unknown_evidence", "measured_evidence_bytes")})
        retry["evidence_bytes"] = None if self.incomplete or retry["unknown_evidence"] else retry["measured_evidence_bytes"]
        return dict(attempts=self.totals(self.all), read_retry=retry, incomplete_call_runs=self.incomplete)


def counts(events, status=None, root=None, sessions=None, *, verified_ids=None):
    from sampo.runway import Deliveries
    delivery = Deliveries(status, root)
    stalled = set()
    attempts, launched = set(), set()
    # A lane can be started by a supervised agent, an operator or the runner.
    # Report distinct observations. They overlap and are never extra automatic launches.
    lane = {k: set() for k in ("briefed", "started", "builder_marked", "returned")}
    kinds = collections.Counter()
    minutes, elapsed_ms, stops, reviews = [], [], collections.Counter(), collections.Counter()
    effort = _ReviewEffort()
    agents = {}
    latest, endings, dispatched = {}, {}, set()
    blocked = {}
    retry_workers = dict(failed=0, timeouts=0, held=0)
    pressure = dict(unmerged_cap=0, missing_reader_attempts=0, escalations=0, missing_reader_escalations=0)
    # Older pilots only recorded the per-lens diagnostic fingerprint on escalation.
    missing = hashlib.sha256(b"review incomplete: a requested read or search tool is unavailable").hexdigest()[:12]
    for event in events:
        tid, key = event.get("task"), event["event"]
        kinds[key] += 1
        data = event.get("data") or {}
        if key == "lane_refused" and data.get("reason") == "unmerged_cap":
            pressure["unmerged_cap"] += 1  # Hook calls can have no task ID.
        elif key == "pilot_lens" and data.get("gap") == "missing_reader":
            pressure["missing_reader_attempts"] += 1
        elif key == "pilot_escalate":
            pressure["escalations"] += 1
            pressure["missing_reader_escalations"] += int(data.get("digest") == missing)
        delivery.observe(event)  # a project-wide check_run need not name a task
        if not tid:
            continue
        if key == "lane_builder":
            lane["briefed"].add(tid)
        elif key == "lane_start":
            lane["started"].add(tid)
        elif key == "builder_mark":
            lane["builder_marked"].add(tid)
            if data.get("returned") is True:
                lane["returned"].add(tid)
        if key in ("run_lane", "run_serial", "run_session") and sessions is not None and (key_pair := _session(event)):
            sessions.add(key_pair)
        if key == "run_session":
            duration = data.get("minutes")
            ms = data.get("elapsed_ms")
            if type(ms) is int and 0 <= ms < 2**63:
                elapsed_ms.append(ms)
                duration = ms / 60_000
            if type(duration) in (int, float) and 0 <= duration < float("inf"):
                minutes.append(duration)
            stop = data.get("stop")
            if stop in ("timeout", "stalled", "landed", "paused"):
                stops[stop] += 1
            elif type(data.get("exit")) is int:
                stops["exited" if data["exit"] == 0 else "failed"] += 1
            else:
                stops["unknown"] += 1
        if key == "review_cost" and isinstance(data, dict):
            # Run totals remain a diagnostic subtotal, never added to the project spend ledger.
            tokens = _review_tokens(data)
            reviews.update(runs=1, tokens=sum(tokens.values()), cache_read=tokens.get("cache_read", 0),
                           missing_tokens=int(len(tokens) != len(_REVIEW_COUNTERS) or bool(data.get("missing_token_calls"))))
            if _quoted_usd(data.get("usd")):
                reviews["reported_usd"] += data["usd"]
            else:
                reviews["unpriced_runs"] += 1
            effort.add(data)
        if key in ("run_lane", "run_serial"):
            launched.add(tid)
            agents[tid] = event["ts"]
            latest[tid] = _session(event)
            if latest[tid]:
                if latest[tid] in dispatched:
                    endings[latest[tid]] = False
                dispatched.add(latest[tid])
            blocked.pop(tid, None)
        if key == "run_session":
            pair = _session(event)
            # A late exit from a previous session cannot end a newer run on the same task.
            if not latest.get(tid) or pair == latest[tid]:
                agents.pop(tid, None)
                if pair and pair == latest.get(tid):
                    endings[pair] = (pair not in endings and not data.get("session_mismatch")
                                     and not data.get("stop") and type(data.get("exit")) is int and data["exit"] == 0)
        if key in ("task_done", "task_verifying", "run_stalled"):
            agents.pop(tid, None)
        if key == "task_unblock" and blocked.get(tid) == "task_block":
            blocked.pop(tid)
        if key in ("retry_close_ended", "retry_close_stalled"):
            retry_workers["failed"] += 1
            retry_workers["timeouts"] += int(data.get("exit") == 124)
            retry_workers["held"] += int(key == "retry_close_stalled")
        if key in ("run_stalled", "retry_close_stalled"):
            stalled.add(tid)
        if key in ("run_escalated", "run_contract_hold", "run_stalled", "task_block", "close_audit_held",
                   "close_fields_held", "retry_close_stalled"):
            blocked[tid] = key
        if key == "audit" and blocked.get(tid) == "close_audit_held":
            blocked.pop(tid, None)
        if key == "gate_passed" and tid in delivery.ready:
            if blocked.get(tid) in ("close_fields_held", "retry_close_stalled"):
                blocked.pop(tid)
        if key in ("task_verifying", "task_done"):
            attempts.add(tid)
        if key == "task_done":
            blocked.pop(tid, None)
    done, strong = delivery.done, delivery.covered().keys()
    if verified_ids is not None:
        verified_ids.update(strong)
    minutes.sort()
    elapsed_ms.sort()
    # The legacy parallel ledger rounded to six seconds. Do not manufacture millisecond samples from it.
    runtime = dict(observations=len(minutes), total_minutes=round(sum(minutes), 2),
                   measured_ms=len(elapsed_ms),
                   p50_p95_ms=[elapsed_ms[int((len(elapsed_ms)-1)*q)] for q in (.5, .95)] if elapsed_ms else [],
                   p50_p95_minutes=[minutes[int((len(minutes)-1)*q)] for q in (.5, .95)] if minutes else [],
                   at_least_hour=sum(m >= 60 for m in minutes), stops=dict(stops))
    review_log = dict(reviews)
    if reviews:
        review_log.update(effort.report(), unpriced_runs=reviews["unpriced_runs"])
        if "reported_usd" not in reviews:
            review_log["reported_usd"] = None
    # One matched exit at the most recent launch per task. This never grants delivery credit.
    zero = {tid for tid, pair in latest.items() if endings.get(pair) and tid not in agents}
    unresolved = {tid: blocked.get(tid, "no_verified_close") for tid in sorted(zero - strong)}
    worker_exits = dict(zero=len(zero), verified=len(zero & strong), blocked=len(unresolved.keys() & blocked.keys()),
                        unresolved=unresolved)
    return dict(lane_activity={k: len(ids) for k, ids in lane.items()}, worker_exits=worker_exits,
                worker_runtime=runtime, review_log=review_log, close_attempts=len(attempts), done=len(done),
                strong_closes=len(delivery.verified), verified=len(strong), unverified_closes=delivery.unverified_counts(), stalled=len(stalled),
                launch_cohort=dict(started=len(launched), done=len(done & launched),
                                   verified=len(strong & launched), verified_without_launch=len(strong - launched)),
                sessions=kinds["run_session"], retries=kinds["run_readmit"],
                launches=kinds["run_lane"] + kinds["run_serial"], recoveries=kinds["run_resume"],
                unmatched_launches=agents, last_blocks=blocked, retry_workers=retry_workers, pressure=pressure)


def review_rounds(events):
    """T-14249. One review_cost is one run, possibly with several lenses and retries.
    A unique medium pilot tier in the window is a proxy only for old, untiered records.
    Escalations are independent events, with no synthetic pairing to review rounds."""
    tiers = collections.defaultdict(set)
    runs, escalations = [], []
    for event in events:
        tid, kind, d = event.get("task"), event.get("event"), event.get("data")
        if not isinstance(tid, str) or not tid or not isinstance(d, dict):
            continue
        if kind == "pilot_review" and isinstance(d.get("class"), str):
            tiers[tid].add(d["class"].partition("/")[0])
        elif kind == "review_cost" and d.get("model") == "haiku":
            runs.append((tid, d))
        elif kind == "pilot_escalate" and d.get("from") == "haiku" and d.get("to") == "sonnet":
            escalations.append(tid)
    by_size = collections.defaultdict(collections.Counter)
    tasks, effort = set(), _ReviewEffort()
    count = legacy = inferred = 0
    for tid, d in runs:
        if d.get("tier") != "M" and ("tier" in d or tiers.get(tid) != {"M"}):
            continue
        tasks.add(tid)
        count += 1
        inferred += "tier" not in d
        lenses = d.get("lenses")
        bucket = by_size[len(lenses) if isinstance(lenses, list) else 0]
        bucket["runs"] += 1
        for field in ("cache_read", "cache_creation", "input", "output"):
            if type(d.get(field)) is int and d[field] >= 0:
                bucket[field] += d[field]
        legacy += not isinstance(d.get("calls"), list)
        effort.add(d)
    return dict(runs=count, tasks=len(tasks), legacy_runs=legacy, inferred_tier=inferred, by_lens_count=dict(by_size),
                phases=dict(effort.phases), measured_stops=effort.stops, explicit_cuts=effort.cuts if effort.stops else None,
                escalations=sum(tiers.get(tid) == {"M"} for tid in escalations), **effort.report())


def costs(events, project, worker_sessions=(), *, verified_ids=None):
    """Window traffic and task-linked spend are separate. A matching ID is evidence
    of usage in this window only. It cannot account for unlogged or earlier work."""
    from sampo import cost

    def count(n):
        return n if type(n) is int and n > 0 else 0

    total = collections.Counter()
    sessions, metered = set(), set()
    for event in events:
        if event.get("project") != project:
            continue
        usage = event.get("use")
        usage = usage if isinstance(usage, dict) else {}
        # T-14322: separate the full traffic from the price-weighted components.
        # A lump count has no recoverable input/output split and cannot be weighted.
        inp, out, read, write = (count(usage.get(k)) for k in ("input", "output", "cache_read", "cache_write"))
        tokens = inp + out + read + write
        if tokens:
            hour = min(write, count(event.get("cache_write_1h")))
            total.update(input_tokens=inp, output_tokens=out, cache_read=read, cache_write=write,
                         cache_write_1h=hour, itemized_rows=1)
            total["weighted_itemized_tokens"] += cost.weighted(
                dict(input_tokens=inp, output_tokens=out, cache_read_input_tokens=read, cache_creation_input_tokens=write,
                     cache_creation={"ephemeral_1h_input_tokens": hour}))
        else:
            tokens = count(event.get("tokens"))
            total["unitemized_tokens"] += tokens
        total["tokens"] += tokens
        tid = event.get("task")
        if verified_ids and isinstance(tid, str) and tid in verified_ids:
            if tokens:
                metered.add(tid)
                total["verified_task_tokens"] += tokens
            else:
                total["verified_missing_rows"] += 1
        if event.get("estimated"):
            total["estimated_usd"] += event.get("usd") or 0
        else:
            total["reported_usd"] += event.get("usd") or 0
        if event.get("role") == "builder":
            total["builder_tokens"] += tokens
            total["builder_rows"] += 1
            total["builder_missing_tokens"] += not tokens
            if (event.get("task"), event.get("session_hash")) in worker_sessions:
                total["matched_builder_tokens"] += tokens
                total["matched_builder_rows"] += bool(tokens)
        if event.get("usage_source") == "transcript":
            total["transcript_tokens"] += tokens
        if not event.get("task") and event.get("task_group"):
            total["group_tokens"] += tokens
        total["rows"] += 1
        total["unpriced"] += event.get("usd") is None or bool(event.get("estimated"))
        total["missing_tokens"] += not tokens
        if event.get("task"):
            total["assigned_tokens"] += tokens
            sid = event.get("session_hash")
            if isinstance(sid, str) and re.fullmatch(r"[0-9a-f]{24}", sid) and tokens:
                sessions.add((str(event["task"]), sid))
                total["session_tokens"] += tokens
    total["task_sessions"] = len(sessions)
    if verified_ids is not None:
        total["verified_tasks_metered"] = len(metered)
        total["verified_task_tokens"] = total.get("verified_task_tokens", 0)
        complete = metered and metered == verified_ids and not total["verified_missing_rows"]
        total["linked_tokens_per_verified"] = round(total["verified_task_tokens"] / len(metered)) if complete else None
    if total["itemized_rows"]:
        total["weighted_itemized_tokens"] = round(total["weighted_itemized_tokens"], 2)
    return total


def observe_runner(project, proc=pathlib.Path("/proc")):
    """An interrupted run can leave its final published counts on disk indefinitely."""
    view = dict(runner=None, runner_status="unknown", last_run=None)
    try:
        row = json.loads((project / "run.state.json").read_text())
    except FileNotFoundError:
        return dict(view, runner_status="absent")
    except (OSError, ValueError, RecursionError):
        return view
    if not isinstance(row, dict) or not all(type(row.get(k)) is int and row[k] >= 0
                                            for k in ("pid", "cap", "finished", "live")):
        return view
    view["last_run"] = row
    ticks = row.get("queue_start", row.get("run_start"))
    if type(ticks) is not int or ticks <= 0 or not 0 < row["pid"] <= 2**31 - 1:
        return view
    try:
        fields = (proc / str(row["pid"]) / "stat").read_text().rsplit(")", 1)[1].split()
        if fields[19] != str(ticks) or fields[0] in ("Z", "X", "x"):
            return dict(view, runner_status="stale")
        if fields[0] in ("T", "t"):
            return dict(view, runner_status="paused")
    except FileNotFoundError:
        return dict(view, runner_status="stale") if proc.is_dir() else view
    except (OSError, ValueError, IndexError):
        return view
    return dict(view, runner=row, runner_status="running")


def idle_holds(project, root, open_ids, *, now=None):
    """Durable idle launch holds. None means unreadable. Never echo error text, paths or signatures."""
    from sampo import core
    try:
        with core.open_regular(project / "idle_start.json") as stream:
            raw = stream.read((1 << 20) + 1)
        if len(raw) > 1 << 20:
            return None
        rows = json.loads(raw).get("failed", {})
        if not isinstance(rows, dict):
            return None
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, AttributeError, RecursionError):
        return None
    if not rows:
        return {}
    from types import SimpleNamespace
    from sampo import lanes
    launch = lanes._idle_launch_key(SimpleNamespace(root=root), os.path.join(core.PLUGIN_ROOT, "bin", "fm"))
    now = time.time() if now is None else now
    held = {}
    for tid, row in rows.items():
        if (tid in open_ids and re.fullmatch(r"T-[0-9]+", tid) and isinstance(row, dict)
                and row.get("launch") == launch and type(row.get("count")) is int
                and row["count"] == 3 and isinstance(row.get("times"), list) and lanes._idle_waiting(row, now)):
            cause = row.get("errno")
            held[tid] = dict(count=3, errno=cause if type(cause) is int else None)
    return held


def worker_rows(records, proc=pathlib.Path("/proc")):
    """Check the PID start time too. During exec, the runner's published live count can lag."""
    workers = {}
    for record in records:
        if len(record) < 4 or not isinstance(record[3], dict):
            continue
        meta = record[3]
        try:
            _, pid, ticks = meta.get("worker_proc", "").rsplit("|", 2)
            if not pid.isdecimal():
                continue
            fields = (proc / pid / "stat").read_text().rsplit(")", 1)[1].split()
            if fields[0] != "Z" and fields[19] == ticks:
                workers[meta["id"]] = dict(pid=int(pid), status=meta.get("status"),
                                          paused=fields[0] in ("T", "t"),
                                          model=meta.get("builder_model"), updated=meta.get("updated"))
        except (AttributeError, KeyError, ValueError, OSError, IndexError):
            continue
    return workers


def merged_task_refs(root):
    """Look up current named task tips in the build branch without examining other checkouts."""
    try:
        proc = subprocess.run(["git", "--no-replace-objects", "for-each-ref", "--merged=refs/heads/foreman/build",
                               "--format=%(refname:strip=2) %(objectname) %(subject)", "refs/heads/foreman/T-*",
                               "refs/heads/fix/T-*"],
                              cwd=root, capture_output=True, text=True, errors="replace", check=True, timeout=20,
                              env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
        refs = {}
        for line in proc.stdout.splitlines():
            ref, oid, title = line.split(" ", 2)
            tid = ref.rsplit("/", 1)[-1]
            named = title.startswith(tid + ":") or (title.endswith("(" + tid + ")")
                                                    and not title.startswith(("Revert ", "Merge ")))
            refs[ref] = (oid, named)
        return refs
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


# Parent of the system map. The later lane census omits the first 182 recovery commits.
RECOVERY_BASE = "244425adf7e84c4e9c4f063ef3bf6e4140199c7e"


def inbox_leads(history, report_text):
    """Prefer direct task labels. A mention, test log or merged tip alone never closes a task."""
    revisions = [row.strip().split("\t", 2) for row in history.split("\0") if row.strip()]
    prefixes = collections.Counter(row[0][:10] for row in revisions)
    reverted = {oid for row in revisions if len(row) == 3 and row[1].startswith("Revert ")
                for oid in re.findall(r"(?m)^This reverts commit ([a-f0-9]{40})\b", row[2])}
    notes = collections.defaultdict(set)
    for line in report_text.splitlines():
        cells = [x.strip() for x in line.split("|")]
        if len(cells) != 6 or not cells[3]:
            continue
        revisions_in_row = [item.strip() for item in cells[1].split(",")]
        task = re.match(r"(T-[0-9]+)\b", cells[2])
        if task and all(re.fullmatch("[0-9a-f]{10}", item) for item in revisions_in_row):
            for revision in revisions_in_row:
                notes[revision].add(task[1])
    leads = collections.defaultdict(dict)
    for row in revisions:
        if len(row) < 2:
            continue
        oid, title = row[:2]
        short = oid[:10]
        if (prefixes[short] != 1 or oid in reverted or not re.fullmatch("[a-f0-9]{40}", oid)
                or title.startswith(("Revert ", "Merge "))):
            continue
        label = re.match(r"(T-[0-9]+)\b", title) or re.search(r"\((T-[0-9]+)\)$", title)
        if label:
            leads[label[1]][short] = "subject"
        for tid in notes[short]:
            leads[tid][short] = "report"
    return dict(leads)


def recovery_leads(root):
    try:
        result = subprocess.run(["git", "--no-replace-objects", "log", "--first-parent", "--no-show-signature",
                                 "--format=%H%x09%s%x09%b%x00", RECOVERY_BASE + "..refs/heads/foreman/build"],
                                cwd=root, check=True, capture_output=True, text=True, errors="replace", timeout=20,
                                env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
        report_file = root / "REPORT.md"
        if report_file.is_symlink() or not report_file.is_file():
            return None
        return inbox_leads(result.stdout, report_file.read_text(encoding="utf-8"))
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def inbox_census(project, leads):
    """Separate visible Sampo captures from unresolved entries. No queue writes or task text."""
    inbox, tasks = project / "INBOX.md", project / "tasks"
    if inbox.is_symlink() or not inbox.is_file() or tasks.is_symlink() or not tasks.is_dir():
        return None
    ids = set(re.findall(r"^- (T-[0-9]+) ", inbox.read_text(encoding="utf-8"), re.M))
    files = collections.defaultdict(list)
    for path in tasks.glob("T-*-*.md"):
        tid = path.name.split("-", 2)[1]
        if "T-" + tid in ids:
            files["T-" + tid].append(path)
    sources = collections.defaultdict(collections.Counter)
    counts = collections.Counter()
    unresolved, priority, review = [], [], {}
    criteria = steps = 0
    for tid in sorted(ids, key=lambda t: int(t[2:])):
        try:
            path, = files[tid]
            if path.is_symlink() or not path.is_file():
                raise ValueError
            header, sep, body = path.read_text(encoding="utf-8").partition("\n---\n")
            fields = re.findall(r"^(id|status|source): (.*)$", header, re.M)
            meta = dict(fields)
            if not sep or len(fields) != len(meta) or meta.get("id") != tid or meta.get("status") != "captured":
                raise ValueError
        except (OSError, ValueError):
            unresolved.append(tid)
            continue
        source = meta.get("source")
        if source not in {"user", "steer", "discovered", "followup", "self", "escape-gap",
                          "trial", "ahead", "foresight", "genesis"}:
            source = "other"
        criteria += bool(re.search(r"^-\s+\[[ xX]\]\s+\S", body.partition("\n## Acceptance criteria\n")[2]
                                   .partition("\n## ")[0], re.M))
        steps += bool(re.search(r"^\d+\.\s+\[[ xX]\]\s+\S", body.partition("\n## Steps\n")[2]
                                .partition("\n## ")[0], re.M))
        hits = leads.get(tid, {}) if leads is not None else {}
        kind = ("report" if "report" in hits.values() else "subject" if hits else
                "unmatched" if leads is not None else "unknown")
        counts[kind] += 1
        sources[source][kind] += 1
        if hits:
            review[tid] = hits
        elif source in ("user", "steer") and leads is not None:
            priority.append(tid)
    return dict(visible=len(ids), captured=sum(counts.values()), unresolved=unresolved, criteria=criteria,
                steps=steps, counts=dict(counts) if leads is not None else None, by_source=dict(sources),
                review=review if leads is not None else None, priority_unmatched=priority if leads is not None else None)


def contract_census(tasks, merged):
    """Count repeated criteria in open Sampo briefs. A reachable tip warrants review, never completion."""
    from sampo import core
    folded = dict(parents=0, members=0, missing_checks=0, without_checks=0, malformed=[], missing={})
    result = dict(open=0, criteria=0, extra_copies=0, repeated_tasks=0, unreadable=0, folded=folded)
    repeats, review, refs = [], {}, collections.Counter()
    for path in tasks.glob("T-*-*.md"):
        try:
            if path.is_symlink() or not path.is_file():
                raise ValueError
            text = path.read_text(encoding="utf-8")
            header, sep, body = text.partition("\n---\n")
            fields = re.findall(r"^(id|status|lane_branch|base|accepted_tip|reviewed_tip):[ \t]*(.*)$", header, re.M)
            meta = dict(fields)
            tid = meta.get("id", "")
            if (not sep or not header.startswith("---\n") or len(meta) != len(fields)
                    or not re.fullmatch(r"T-\d+", tid) or not path.name.startswith(tid + "-")
                    or meta.get("status") not in core.STATUSES):
                raise ValueError
            if meta["status"] not in core.OPEN:
                continue
            # Parse only folded requests. Finish all lazy reads before crediting any members.
            if "> Consolidated on " in body:
                brief = core.Brief.parse(text)
                members = core.folded_members(brief)
                if members:
                    missing = core.missing_folded(members, brief.acceptance())
                    checked = any(cmd for _, cmd in brief.verify_cmds())
                    folded["parents"] += 1
                    folded["members"] += len(members)
                    folded["without_checks"] += not checked
                    if missing:
                        folded["missing_checks"] += len(missing)
                        folded["missing"][tid] = missing
                elif brief.section("Raw request").startswith("> Consolidated on "):
                    folded["malformed"].append(tid)
        except (OSError, ValueError, TypeError, AttributeError, RecursionError, core.PolicyError):
            result["unreadable"] += 1
            continue
        section = body.partition("\n## Acceptance criteria\n")[2].partition("\n## ")[0]
        criteria = re.findall(r"^- \[[ xX]\] (.+)$", section, re.M)
        extra = len(criteria) - len(set(criteria))
        result["open"] += 1
        result["criteria"] += len(criteria)
        result["extra_copies"] += extra
        if extra:
            result["repeated_tasks"] += 1
            repeats.append((extra, tid))
        branch = meta.get("lane_branch")
        if branch in ("foreman/" + tid, "fix/" + tid) and merged and branch in merged:
            tip, named = merged[branch]
            if meta.get("base") == tip:
                refs["at_recorded_base"] += 1
            elif not re.fullmatch(r"[a-f0-9]{40,64}", meta.get("base", "")):
                refs["missing_base"] += 1
            elif tip == meta.get("accepted_tip") == meta.get("reviewed_tip") or named:
                reason = "reviewed" if tip == meta.get("accepted_tip") == meta.get("reviewed_tip") else "subject"
                refs[reason] += 1
                review[tid] = dict(tip=tip[:12], status=meta["status"], evidence=reason)
            else:
                refs["unattributed"] += 1
    folded["malformed"].sort()
    result["largest_repeats"] = {tid: n for n, tid in sorted(repeats, reverse=True)[:10]}
    result["reachable_refs"] = dict(refs) if merged is not None else None
    result["review_merged_refs"] = dict(sorted(review.items())) if merged is not None else None
    return result


def backlog(records):
    """One record per open ID. Do not treat similar titles as permission to drop work."""
    items = {r[3]["id"]: r for r in records if len(r) >= 5 and "id" in r[3]}
    titles = collections.defaultdict(list)
    waiting, scope, statuses = collections.Counter(), collections.Counter(), collections.Counter()
    for tid, record in items.items():
        meta = record[3]
        statuses[meta["status"]] += 1
        if meta["status"] not in {"planned", "captured"}:
            continue
        title = " ".join(record[4].casefold().split())
        if title:
            titles[title].append(tid)
        if meta.get("batched_in"):
            waiting["batched"] += 1
        elif meta.get("lane"):
            waiting["lane"] += 1
        elif any(dep in items for dep in meta.get("depends_on") or []):
            waiting["dependency"] += 1
        elif not meta.get("scope"):
            waiting["unscoped"] += 1
        else:
            waiting["scoped"] += 1
            scope.update(set(meta["scope"]))
    duplicates = [sorted(ids) for ids in titles.values() if len(ids) > 1]
    return dict(statuses=statuses, intake=waiting, duplicate_title_groups=len(duplicates),
                largest_groups=sorted(duplicates, key=len, reverse=True)[:5], shared_scope_counts=scope.most_common(5))


def merge_inventory(cache, records, now):
    """One cached observation per lane. Never treat a cache entry as permission to merge."""
    lanes = cache.get("lanes") if isinstance(cache, dict) else None
    key = cache.get("key") if isinstance(cache, dict) else None
    if not isinstance(lanes, dict) or not isinstance(key, list) or not key or not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", str(key[0])):
        return None
    briefs = {r[3]["id"]: r[3] for r in records if len(r) >= 4 and isinstance(r[3], dict) and "id" in r[3]}
    stages = collections.Counter()
    ahead = clean = unknown = other = stale = retained = 0
    stamped, recent = [], []
    for tid, fact in lanes.items():
        if not isinstance(fact, dict) or type(fact.get("ct")) not in (float, int):
            continue
        ahead += 1
        clean += int(fact.get("clean") is True)
        unknown += int(tid not in briefs)
        tip, checked = fact.get("sha"), fact.get("checked_at")
        brief = briefs.get(tid, {})
        accepted = brief.get("accepted_tip")
        valid = (re.fullmatch(r"T-[0-9]+", tid) and isinstance(tip, str)
                 and re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", tip))
        if fact.get("clean") is True:
            # The furthest recorded step for this exact revision. A review may request changes.
            if tid not in briefs:
                stage = "missing_brief"
            elif not valid:
                stage = "invalid_tip"
            elif accepted == tip:
                stage = "accepted"
            elif brief.get("reviewed_tip") == tip:
                stage = "reviewed"
            elif brief.get("builder_returned"):
                stage = "returned" if brief.get("returned_tip") == tip else "stale_return"
            else:
                stage = "no_return"
                retained += int(bool(brief.get("run_kept")))
            stages[stage] += 1
            stale += int(bool(valid and accepted and accepted != tip))
        if not tip or accepted != tip:
            continue
        if fact.get("clean") is True and valid:
            stamped.append(tid)
            if type(checked) in (float, int) and 0 <= now - checked < 60:
                recent.append(tid)
        else:
            other += 1
    return dict(cache_base=key[0][:12], ahead=ahead, clean=clean, unknown_task=unknown,
                clean_stage=stages, clean_stale_acceptance=stale, retained_without_return=retained,
                accepted_clean=sorted(stamped), accepted_recent_clean=sorted(recent), accepted_other=other)


def recent_lands(records, end):
    cut = end - datetime.timedelta(minutes=30)
    tasks = set()
    for row in records:
        try:
            when = datetime.datetime.fromisoformat(row["at"].replace("Z", "+00:00"))
            if cut <= when < end and row.get("task") and row.get("sha"):
                tasks.add(row["task"])
        except (KeyError, TypeError, AttributeError, ValueError):
            continue
    return len(tasks)


def probe_holds(records):
    """Open integration batches awaiting a retry or a different revision. Omit test output and fingerprints."""
    out = []
    for item in records:
        if item.get("state") != "pending":
            continue
        for field, counter in (("probe_hold", "attempts"), ("probe_interrupt", "count")):
            hold = item.get(field)
            count = hold.get(counter) if isinstance(hold, dict) else None
            if type(count) is not int or count < 1:
                continue
            reason = "interrupted" if field == "probe_interrupt" else hold.get("reason")
            out.append(dict(task=item.get("task"), head=str(hold.get("head") or "")[:12], reason=reason,
                            attempts=count, retry_at=hold.get("retry_at"), stalled=count >= 3))
    return out


def pending_checks(pending):
    """Count the commands a combined probe would deduplicate, without disclosing or authorizing them."""
    distinct, sequences = set(), set()
    suite_only = extra = malformed = references = 0
    for row in pending:
        checks = row.get("behind", [])
        if not isinstance(checks, list) or any(not isinstance(cmd, str) or not cmd.strip() for cmd in checks):
            malformed += 1
        elif checks:
            extra += 1
            references += len(checks)
            distinct.update(checks)
            sequences.add(tuple(checks))
        else:
            suite_only += 1
    return dict(suite_only=suite_only, with_extra_checks=extra, malformed=malformed,
                check_references=references, distinct_checks=len(distinct), distinct_sequences=len(sequences))


def revert_counts(pending):
    """Report invalidations separately from actual verification attempts."""
    impacted = collections.Counter()
    depth = collections.Counter()
    for row in pending:
        history = row.get("after_reverts") or []
        if not isinstance(history, list):
            depth["unknown"] += 1
            continue
        unique = {sha for sha in history if isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", sha)}
        impacted.update(unique)
        valid = all(isinstance(sha, str) and sha in unique for sha in history)
        depth[str(len(unique)) if valid else "unknown"] += 1
    return dict(depth=dict(depth), affected_by_revert=impacted.most_common(10))


def _missing_return(b, tip):
    """Partition missing handoffs by the first recorded impediment. No liveness or clearance inferred."""
    if b.get("status") != "planned":
        return b["status"] if b.get("status") in ("active", "blocked", "verifying") else "other_status"
    if not b.get("lane"):
        return "no_recorded_lane"
    if b.get("run_kept") != b["lane"]:
        return "not_retained"
    if b.get("builder_returned"):
        return "missing_tip"
    if b.get("reviewed_tip") == tip:
        return "review_current"
    if b.get("reviewed_tip") or b.get("accepted_tip"):
        return "prior_review"
    if b.get("lane_stop") or tip in (b.get("lane_stop_tip"), b.get("parked_tip")):
        return "stop_recorded"
    if b.get("pilot_escalated"):
        return "pilot_escalated"
    if b.get("pilot_outcome") == "exception":
        return "pilot_exception"
    if b.get("start_refused"):
        return "start_refused"
    if b.get("resume_model"):
        return "resume_escalated"
    if str(b.get("resume_why") or "").startswith("its builder stopped"):
        return "builder_stopped"
    return "retained"


def _return_markers(b, tip):
    """Evidence on the recorded return. No checkout reads or readiness decisions."""
    flags = []
    if not b.get("lane"):
        flags.append("no_checkout_record")
    if b.get("base") == tip:
        flags.append("tip_is_base")
    if b.get("lane_stop_tip") == tip:
        stop = str(b.get("lane_stop") or "").split(maxsplit=1)
        if stop and stop[0] in ("conflict", "guard", "refused"):
            flags.append(stop[0])
    if b.get("pilot_done_tip") == tip and b.get("pilot_outcome") == "exception":
        flags.append("pilot_exception")
    return flags


def unmerged_census(root, records, *, include_returns=False):
    """Live task refs outside the build. Stamps help triage. Only the train can judge a merge."""
    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root, text=True,
                                       errors="replace", timeout=20, stderr=subprocess.DEVNULL,
                                       env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0")).strip()

    build = ("rev-parse", "--verify", "refs/heads/foreman/build^{commit}")
    try:
        base = git(*build)
        select = ("for-each-ref", "--no-merged=" + base, "--format=%(refname:strip=2) %(objectname)",
                  "refs/heads/")
        refs = git(*select)
        by_id, owners = collections.defaultdict(list), collections.defaultdict(list)
        for row in records:
            if len(row) >= 4 and isinstance(row[3], dict):
                b = row[3]
                by_id[str(b.get("id"))].append(b)
                if isinstance(b.get("lane_branch"), str):
                    owners[b["lane_branch"]].append(b)
        states, markers, tips = collections.Counter(), {}, {}
        bindings = collections.Counter()
        returns = {}
        missing = collections.defaultdict(list)
        for line in refs.splitlines():
            # Keep the conventional branch census stable. The separate binding census
            # follows the recorded owner, including generated names and reassigned lanes.
            name, _, sha = line.rpartition(" ")
            claimed = owners.get(name)
            if claimed and re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", sha):
                owner = claimed[0]
                key = owner.get("id")
                named = re.fullmatch(r"(?:foreman|fix)/(T-[0-9]+)", name)
                if (len(claimed) != 1 or not isinstance(key, str) or not re.fullmatch(r"T-[0-9]+", key)
                        or len(by_id[key]) != 1):
                    bindings["ambiguous"] += 1
                elif named and named[1] != key:
                    bindings["mismatched_owner"] += 1
                elif owner.get("changes_asked"):
                    bindings["changes_requested"] += 1
                elif owner.get("accepted_tip") == sha:
                    bindings["acceptance_recorded"] += 1
                elif not owner.get("returned_tip") or (name != "foreman/" + key and not owner.get("builder_returned")):
                    bindings["return_missing"] += 1
                elif owner["returned_tip"] != sha:
                    bindings["return_stale"] += 1
                else:
                    bindings["returned"] += 1
                    if flags := _return_markers(owner, sha):
                        returns[key] = flags
                    if include_returns:
                        tips[key] = sha
            match = re.fullmatch(r"foreman/(T-[0-9]+) ([a-f0-9]{40}|[a-f0-9]{64})", line)
            if not match:
                continue
            tid, tip = match.groups()
            rows = by_id[tid]
            if len(rows) != 1:
                states["duplicate" if rows else "outside_index"] += 1
                continue
            b = rows[0]
            if b.get("lane_branch") != "foreman/" + tid:
                states["unbound"] += 1
                continue
            returned = b.get("returned_tip")
            accepted = b.get("accepted_tip") == tip
            if accepted:
                flags = markers[tid] = []
                if b.get("changes_asked"):
                    flags.append("changes_requested")
                if b.get("reviewed_tip") != tip:
                    flags.append("review_mismatch")
                if returned != tip:
                    flags.append("return_mismatch")
                if str(b.get("lane_stop") or "").split()[:1] == ["conflict"]:
                    flags.append("conflict")
            if b.get("changes_asked"):
                states["changes_requested"] += 1
            elif accepted:
                aligned = returned == tip == b.get("reviewed_tip")
                states["accepted_reviewed_returned" if aligned else "acceptance_mismatch"] += 1
            elif not returned:
                states["return_missing"] += 1
                missing[_missing_return(b, tip)].append(tid)
            else:
                states["returned" if returned == tip else "return_stale"] += 1
        if git(*select) != refs or git(*build) != base:
            return {"changed": True}
    except (OSError, subprocess.SubprocessError):
        return {"unavailable": True}
    result = dict(build=base, unmerged=sum(states.values()), by_stage=states, acceptance_markers=markers,
                  all_local_unmerged=len(refs.splitlines()), bound_unmerged=dict(bindings),
                  return_markers=returns,
                  missing_returns={reason: dict(count=len(ids), tasks=ids) for reason, ids in missing.items()})
    if include_returns:
        result["returned_tips"] = tips
    return result


def landing_census(project, records, merges):
    """Snapshot the Sampo branch mismatch. These counts cannot assign credit or authorize cleanup."""
    root = project.parents[2]
    def git(*args):
        result = subprocess.run(["git", "--no-replace-objects", *args], cwd=root, capture_output=True,
                                text=True, errors="replace", check=True, timeout=20,
                                env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
        return result.stdout.splitlines()

    def tips(branch):
        return dict(line.rsplit(" ", 1) for line in git("for-each-ref", "--merged=refs/heads/" + branch,
                    "--format=%(refname:strip=2) %(objectname)", "refs/heads/"))

    try:
        default, build = tips("main"), tips("foreman/build")
        landed = {}
        for line in git("log", "--first-parent", "--merges", "--format=%H %P %s", "refs/heads/foreman/build", "--"):
            match = re.match(r"^([a-f0-9]+) [a-f0-9]+ ([a-f0-9]+) Merge (T-\d+):", line)
            if match:
                landed.setdefault(match[3], (match[1], match[2]))
    except (OSError, subprocess.SubprocessError, ValueError):
        return {"unavailable": True}
    states = {(m.get("task"), m.get("sha")): m.get("state") for m in merges}
    result = collections.Counter()
    for name, row in records.items():
        meta = row[3]
        if meta.get("status") != "verifying":
            continue
        result["verifying"] += 1
        tid = meta["id"]
        if not re.fullmatch(r"T-\d+[-.][^/]+", name):
            result["unreadable"] += 1
            continue
        try:
            text = (project / "tasks" / name).read_text(errors="replace")
        except OSError:
            result["unreadable"] += 1
            continue
        marks = re.findall(r"^- \S+ land: close (commit pending|committed)[ \t]*$", text, re.M)
        if not marks or marks[-1] != "commit pending":
            continue
        result["pending_commit"] += 1
        branch = meta.get("lane_branch") or "foreman/" + tid
        if branch in default:
            result["also_in_main"] += 1
        if branch not in build:
            result["not_in_build"] += 1
            continue
        result["in_build"] += 1
        sha, second = landed.get(tid, (None, None))
        if build[branch] != second:
            result["no_matching_merge"] += 1
        else:
            state = states.get((tid, sha)) or "absent"
            result["postmerge_" + state] += 1
    return dict(result)


def tree_census(pending, root):
    """Read only tree identities. An identical tree alone never authorizes check reuse."""
    revisions = [r.get("run_at") for r in pending]
    valid = [s for s in revisions if isinstance(s, str) and re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", s)]
    trees = collections.Counter()
    if valid:
        try:
            batch = subprocess.run(["git", "--no-replace-objects", "cat-file", "--batch-check=%(objectname) %(objecttype)"],
                                   input="".join(s + "^{tree}\n" for s in valid), text=True, cwd=root,
                                   capture_output=True, check=True, timeout=20,
                                   env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
            lines = batch.stdout.splitlines()
            if len(lines) == len(valid):
                trees.update(line.split()[0] for line in lines if re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})? tree", line))
        except (OSError, subprocess.SubprocessError, UnicodeError):
            pass
    return dict(distinct=len(trees), unknown=len(pending)-sum(trees.values()),
                repeated_groups=sum(n > 1 for n in trees.values()), extra_records=sum(trees.values())-len(trees))


def _timed(ms):
    return type(ms) in (float, int) and 0 <= ms < float("inf")


def tool_steps(events):
    """Keep the historical tool-only series comparable. Include tool_fail in all_tools."""
    ordinary, failed_calls = [], []
    counts = collections.Counter()

    def failed():
        for event in events:
            kind = event.get("kind")
            if kind not in ("tool", "tool_fail"):
                continue
            error = event.get("ok") is False
            ms = event.get("ms")
            if _timed(ms):
                (ordinary if kind == "tool" else failed_calls).append(ms)
                counts[kind] += error
            else:
                counts["unmeasured"] += 1
                counts["unmeasured_errors"] += error
            if error:
                yield event

    def summary(times, errors):
        times.sort()
        return dict(steps=len(times), errors=errors,
                    ms=[times[int((len(times) - 1) * q)] for q in (.5, .95)] if times else [])

    failures = tool_failures(failed())
    result = summary(ordinary, counts["tool"])
    ordinary.extend(failed_calls)
    result["all_tools"] = dict(summary(ordinary, counts["tool"] + counts["tool_fail"]),
                               unmeasured=counts["unmeasured"], unmeasured_errors=counts["unmeasured_errors"])
    return dict(result, tool_failures=failures)


def tool_failures(events):
    """Disjoint observed outcomes. Keep unclassified and untimed calls without echoing any error text."""
    from sampo import friction
    groups = {}
    for event in events:
        if event.get("kind") not in ("tool_fail", "tool") or event.get("ok") is not False:
            continue
        err = str(event.get("error") or "").lower()
        if event["kind"] == "tool":
            reason = "finish_refused" if "not finished" in err or "can't be marked done" in err else "command_refused"
        elif friction._a_no(event):
            reason = "expected_answer"
        elif code := re.match(r"exit code ([0-9]{1,3})\b", err):
            reason = "exit_" + code[1]
        else:
            reason = next((name for name, pat in (
                ("timeout", r"timed? ?out|time limit|deadline"),
                ("resources", r"no space|out of memory"),
                ("busy", r"\block\b|busy|in use"),
                ("missing", r"no such file|not found|not exist|missing file|cannot find|never been read"),
                ("invalid", r"invalid|parameter|required|expected|argument|validation")
            ) if re.search(pat, err)), "unknown")
        group = groups.setdefault(reason, dict(events=0, ms=0, unmeasured=0, at_least_590s=0))
        group["events"] += 1
        ms = event.get("ms")
        if _timed(ms):
            group["ms"] += ms
            group["at_least_590s"] += ms >= 590000
        else:
            group["unmeasured"] += 1
    totals = {key: sum(g[key] for g in groups.values()) for key in ("events", "ms", "unmeasured")}
    return dict(totals, groups=dict(sorted(groups.items(), key=lambda pair: -pair[1]["ms"])))


def _verification_group(records):
    def values(key):
        return [v for row in records if type(v := row.get(key)) in (int, float) and 0 <= v < float("inf")]

    def total(key):
        vs = values(key)
        return round(sum(vs), 3) if vs else None

    cpu = sum(r["cpu_s"] for r in records)
    failed = [r for r in records if not r["ok"]]
    lost = sum(r["cpu_s"] for r in failed)
    wall = sorted(values("wall_s"))
    return dict(runs=len(records), ok=len(records) - len(failed), unsuccessful=len(failed),
                whole=sum(r.get("whole") is True for r in records),
                ok_without_fresh_tests=sum(r["ok"] and r.get("ran") == 0 for r in records),
                cpu_s=round(cpu, 2), unsuccessful_cpu_s=round(lost, 2),
                unsuccessful_cpu_pct=round(100 * lost / cpu, 2) if cpu else None,
                wall_s=total("wall_s"), wall_p50_p95_s=[wall[int((len(wall)-1)*q)] for q in (.5, .95)] if wall else [],
                tests_run=total("ran"), tests_cached=total("cached"), failed_jobs=total("n_failed"),
                not_run_jobs=total("n_not_run"), measured_result_runs=len(values("n_not_run")),
                admission_s=total("admission_s"), waited_wall_s=total("waited_wall_s"),
                measured_wait_runs=len(values("waited_wall_s")))


def _test_cache(root, cache):
    if cache is None:
        base = pathlib.Path(os.environ.get("XDG_CACHE_HOME") or pathlib.Path.home() / ".cache")
        cache = base / "sampo" / "run-cache"
    common = subprocess.check_output(["git", "-C", str(root), "rev-parse", "--git-common-dir"],
                                     stderr=subprocess.DEVNULL, timeout=5).rstrip(b"\n")
    return cache, hashlib.sha1(os.fsencode((root / os.fsdecode(common)).resolve())).hexdigest()[:16]


def _marker_json(path, limit):
    """Ignore replaced, malformed and oversized cache entries. Never wait for a pipe."""
    import stat
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_size > limit or info.st_uid != os.getuid():
                return {}
            raw = os.read(fd, limit + 1)
        finally:
            os.close(fd)
        row = json.loads(raw) if len(raw) <= limit else None
        return row if isinstance(row, dict) else {}
    except (OSError, ValueError, RecursionError):
        return {}


def live_check(root, pid, cache=None, proc=pathlib.Path("/proc")):
    """Read the running suite's local join markers without importing its tests or taking its locks."""
    import math

    def identity():
        fields = (proc / str(pid) / "stat").read_text().rsplit(")", 1)[1].split()
        if fields[0] in ("Z", "X", "x") or not fields[19].isdigit():
            raise ValueError
        # A fenced run writes os.getpid() inside its PID namespace. /proc on the
        # host gives the outer PID first and the writer's own PID last.
        status = (proc / str(pid) / "status").read_text()
        line = next((s for s in status.splitlines() if s.startswith("NSpid:")), None)
        ids = list(map(int, line.split()[1:])) if line else [pid]
        if ids[0] != pid or min(ids) <= 0:
            raise ValueError
        return (fields[19], ids[-1]), "paused" if fields[0] in ("T", "t") else "running"

    counts = dict(green=0, red=0, running=0)
    reds, unreadable = [], 0
    try:
        if type(pid) is not int or not 0 < pid < 2**31 or not hasattr(os, "O_NOFOLLOW"):
            return dict(available=False)
        (ticks, writer), _ = identity()
        cache, key = _test_cache(root, cache)
        pattern = re.compile(re.escape(key) + r"\.([a-f0-9]{12})\.[a-f0-9]{24}")
        for path in (cache / "running").iterdir():
            match = pattern.fullmatch(path.name)
            if not match:
                continue
            row = _marker_json(path, 1 << 20)
            if not row:
                unreadable += 1
                continue
            if row.get("ticks") != ticks or row.get("pid") != writer or type(row["pid"]) is not int:
                continue
            state = row.get("state")
            stamp = row.get("at" if state == "running" else "done")
            if (not isinstance(state, str) or state not in counts or type(stamp) not in (int, float)
                    or not 0 < stamp < math.inf):
                unreadable += 1
                continue
            counts[state] += 1
            if state == "red":
                reason = row.get("reason")
                if reason not in ("nonzero", "skip_or_expected_failure", "untracked_inputs", "unconfirmed_inputs"):
                    reason = "unknown"
                reds.append((match[1], reason))
        names = collections.defaultdict(set)
        if reds:
            for job in _marker_json(cache / (key + ".times.json"), 8 << 20):
                if match := re.fullmatch(r"(test_\w+\.\w+)(?:\.\w+)?", job, re.ASCII):
                    name = match[1]
                    names[hashlib.sha1(name.encode()).hexdigest()[:12]].add(name)
        labels = [(next(iter(names[h])), reason) for h, reason in reds if len(names[h]) == 1]
        current, process = identity()
        if (ticks, writer) != current or not any(counts.values()):
            return dict(available=False)
    except (IndexError, OSError, ValueError, subprocess.SubprocessError):
        return dict(available=False)
    return dict(available=True, pid=pid, process=process, markers=counts, unreadable=unreadable,
                red_classes=sorted(name for name, _ in labels), unmapped_red=len(reds) - len(labels),
                red_reasons=dict(collections.Counter(reason for _, reason in reds)),
                nonzero_classes=sorted(name for name, reason in labels if reason == "nonzero"),
                scope="Local join markers only. Red means unshareable, including skips. Await the final verdict.")


def verification_cost(root, start, end, cache=None):
    """Only this repository's retained run.py CPU records. Concurrent runs overlap and the file rotates."""
    def epoch(value):
        stamp = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return (stamp if stamp.tzinfo else stamp.replace(tzinfo=datetime.timezone.utc)).timestamp()

    lo, hi = epoch(start), epoch(end)
    try:
        cache, key = _test_cache(root, cache)
        stream = (cache / (key + ".cpu.jsonl")).open("rb")
    except (OSError, subprocess.SubprocessError):
        return dict(available=False)
    groups = collections.defaultdict(list)
    checkouts = collections.defaultdict(list)
    scopes = collections.defaultdict(list)
    selected, invalid, earliest = [], 0, None
    with stream:
        for line in stream:
            try:
                row = json.loads(line)
                if (not isinstance(row, dict) or type(row.get("ok")) is not bool
                        or any(type(row.get(k)) not in (int, float) or not 0 <= row[k] < 1e12
                               for k in ("t", "cpu_s"))):
                    raise ValueError
            except (ValueError, UnicodeError):
                invalid += 1
                continue
            stamp = row["t"]
            earliest = stamp if earliest is None else min(earliest, stamp)
            if lo <= stamp < hi:
                origin = row.get("origin")
                if origin not in ("land", "builder", "verify", "ship", "probe"):
                    origin = "other"
                groups[origin].append(row)
                # task_prove_hunks runs both its control and reversals in fm-hunks-*/wt.
                # A red there may be expected. Never infer a verdict or print the path.
                path = row.get("worktree")
                kind = "unknown"
                if isinstance(path, str) and path:
                    kind = "hunk_proof" if re.search(r"(?:^|[/\\])fm-hunks-[a-z0-9_]{8}[/\\]wt\Z", path) else "other"
                checkouts[kind].append(row)
                whole = row.get("whole")
                scope = "whole" if whole is True else "selection" if whole is False else "unknown"
                scopes[scope].append(row)
                selected.append(row)
    return dict(available=True, invalid_rows=invalid, earliest_retained_epoch=earliest,
                starts_after_window_open=earliest is not None and earliest > lo,
                all=_verification_group(selected),
                by_checkout={k: _verification_group(rs) for k, rs in sorted(checkouts.items())},
                by_scope={k: _verification_group(rs) for k, rs in sorted(scopes.items())},
                by_origin={origin: _verification_group(rs) for origin, rs in sorted(groups.items())})


def brief_status(project):
    """Resolve each close against the current brief. A live task wins over an old archived copy."""
    from functools import cache
    from types import SimpleNamespace
    from sampo import core
    paths = {m[1]: f for f in (project / "tasks").glob("T-*.md") if (m := core._BRIEF_FILE.match(f.name))}

    @cache
    def archived():
        return core.archived_paths(SimpleNamespace(dir=project))

    @cache
    def status(tid):
        path = paths.get(tid) or archived().get(tid)
        if path:
            try:
                with core.open_regular(path) as stream:
                    brief = core.Brief.parse(stream.read().decode("utf-8"), path)
                if brief.id == tid:
                    return brief.status
            except (OSError, ValueError):
                pass
        return None

    return status


def report(state, start, end, steps=False, trees=False, tests=False, contracts=False, inbox=False, batches=False):
    p = state / "projects" / "foreman-4a056f"
    status = brief_status(p)
    sessions, verified_ids = set(), set()
    result = counts(rows(p / "ledger.jsonl", start, end), status, state.resolve().parent, sessions,
                    verified_ids=verified_ids)
    result.update(start=start, end=end, **observe_runner(p))
    records = json.loads(brief_cache(p, "active").read_text())["e"]
    result["workers_now"] = worker_rows(records.values())
    spend = costs(rows(state / "spend.jsonl", start, end), p.name, sessions, verified_ids=verified_ids)
    # Counter supplies a zero even when no usage was recorded. Keep partial totals visible,
    # but only report a ratio for windows with measured tokens in every spend row.
    measured = spend["rows"] and not spend["missing_tokens"]
    ratio = round(spend["tokens"] / result["verified"]) if measured and result["verified"] else None
    result["spend"] = dict(spend, tokens_per_verified=ratio, ratio_basis="project_window",
                           builder_usage_match_pct=round(100 * spend["matched_builder_rows"] / spend["builder_rows"], 2)
                           if spend["builder_rows"] else None)
    queue = collections.Counter()
    pending, merges = [], []
    for path in (p / "postmerge").glob("*.json"):
        try:
            item = json.loads(path.read_text())
            if isinstance(item, dict) and item.get("state"):
                merges.append(item)
                queue[item["state"]] += 1
                if item["state"] == "pending":
                    pending.append(item)
        except (OSError, ValueError):
            queue["unreadable"] += 1
    result["postmerge_now"] = queue
    result["probe_holds"] = probe_holds(pending)
    result["pending_checks"] = pending_checks(pending)
    opened = json.loads(brief_cache(p, "open").read_text())["e"]
    result["backlog_now"] = backlog(opened.values())
    result["idle_spawn_holds"] = idle_holds(p, state.resolve().parent, {
        r[3].get("id") for r in opened.values() if len(r) >= 4 and isinstance(r[3], dict)})
    try:
        cache = json.loads((p / "finished.json").read_bytes())
    except (OSError, ValueError):
        cache = None
    result["merge_cache_now"] = merge_inventory(cache, opened.values(), datetime.datetime.now(datetime.timezone.utc).timestamp())
    stop = datetime.datetime.fromisoformat(end.replace("Z", "+00:00"))
    result["landed_30m"] = recent_lands(merges, stop if stop.tzinfo else stop.replace(tzinfo=datetime.timezone.utc))
    result["unverified_now"] = sum(queue[key] for key in ("pending", "running", "conflict", "red"))
    result["pending_distinct"] = {k: len({r[k] for r in pending if r.get(k)}) for k in ("task", "sha", "run_at")}
    result["pending_requeued"] = sum(bool(r.get("requeued")) for r in pending)
    result["invalidations"] = revert_counts(pending)
    if tests:
        result["verification"] = verification_cost(state.resolve().parent, start, end)
    if inbox:
        result["inbox_now"] = inbox_census(p, recovery_leads(state.resolve().parent))
    if batches:
        from sampo_batches import snapshot
        result["batches_now"] = snapshot(p / "tasks")
    if contracts:
        result["contracts_now"] = contract_census(p / "tasks", merged_task_refs(state.resolve().parent))
    if trees:
        result["pending_trees"] = tree_census(pending, state.resolve().parent)
        result["landing_now"] = landing_census(p.resolve(), opened, merges)
        result["unmerged_now"] = unmerged_census(state.resolve().parent, opened.values())
    if steps:
        result.update(tool_steps(event for event in rows(state / "events.jsonl", start, end)
                                 if event.get("project") == p.name))
    return result


if __name__ == "__main__":
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default=now[:10])
    parser.add_argument("--end", default=now)
    parser.add_argument("--steps", action="store_true")
    parser.add_argument("--review-rounds", action="store_true", help="Only medium Haiku review costs and retry coverage")
    parser.add_argument("--trees", action="store_true", help="Compare pending verification trees without running checks")
    parser.add_argument("--tests", action="store_true", help="Include retained test times and outcomes by launch origin")
    parser.add_argument("--contracts", action="store_true", help="Scan open briefs for repeated checks and reachable task branches")
    parser.add_argument("--inbox", action="store_true", help="Group Sampo captures by source and recovery references")
    parser.add_argument("--batches", action="store_true", help="Show circular waits and preview splitting affected batches")
    parser.add_argument("--live-check", type=int, metavar="PID",
                        help="Only show provisional local markers for this repository's run.py process")
    args = parser.parse_args()
    if args.live_check is not None:
        print(json.dumps(live_check(pathlib.Path.cwd(), args.live_check), indent=2))
        sys.exit(0)
    if args.review_rounds:
        ledger = pathlib.Path("state/projects/foreman-4a056f/ledger.jsonl")
        print(json.dumps(review_rounds(rows(ledger, args.start, args.end)), indent=2))
        sys.exit(0)
    print(json.dumps(report(pathlib.Path("state"), args.start, args.end, args.steps, args.trees, args.tests, args.contracts,
                            args.inbox, args.batches), indent=2))
