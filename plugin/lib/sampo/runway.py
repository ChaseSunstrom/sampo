"""Queue forecast for T-13603. Count distinct deliveries with ordered proof, never a handoff or reopen."""
from collections import Counter
import math
import os
from statistics import median
import time

from sampo import ledger


DAY = 86400
WINDOW_DAYS = 7
MIN_DAYS = 3
RESET = ("task_reopen", "lane_reopened_by_revert", "task_verifying", "run_lane", "run_serial")
EVENTS = RESET + ("focus", "touched", "gate_passed", "gate_refused", "finish", "task_done", "task_new", "capture")
COVERAGE_EVENTS = EVENTS + ledger.COVERAGE_EVENTS


class Deliveries:
    """The shared evidence rule for the runner report and the forecast. Observe events in ledger order."""
    def __init__(self, status=None, root=None, fixes=()):
        self.status = status
        self.fixes = set(fixes)  # T-7865: follow-ups filed for landed work: checked like any close, but not progress
        self.notes = {"CHANGELOG.md"}
        if root:
            self.notes.add(os.path.join(root, "CHANGELOG.md"))
        self.ready, self.clean, self.done = set(), set(), set()
        self.verified, self.excluded = {}, {}
        self.deferred = {}

    def revoke(self, tid, reason="proof_revoked"):
        # Keep the first invalidation until a new close supersedes it.
        if tid in self.verified and tid in self.done:
            self.excluded[tid] = reason
        self.ready.discard(tid)
        self.clean.discard(tid)
        self.verified.pop(tid, None)

    def observe(self, event):
        tid, key = event.get("task"), event.get("event")
        if key in ledger.COVERAGE_EVENTS:
            ledger.update_deferrals(self.deferred, event)
            return
        if not tid or not isinstance(tid, str):
            return
        data = event.get("data")
        if not isinstance(data, dict):
            data = {}
        if key in RESET:
            self.done.discard(tid)
            self.excluded.pop(tid, None)
            self.revoke(tid)
        elif key == "touched":
            # The closer writes the release note after recording the delivery.
            if not (tid in self.done and data.get("tool") == "close" and isinstance(data.get("file"), str)
                    and data["file"] in self.notes):
                self.revoke(tid, "edited_after_close")
            else:
                self.ready.discard(tid)
                self.clean.discard(tid)
        elif key in ("focus", "gate_refused"):
            self.revoke(tid, key + "_after_close")
        elif key == "gate_passed":
            gates = data.get("gates")
            if isinstance(gates, list) and any(isinstance(g, str) and g.startswith("close:") for g in gates):
                self.ready.add(tid)
        elif key == "finish":
            runs, failed = data.get("runs"), data.get("failed")
            if tid in self.ready and type(runs) is int and runs > 0 and type(failed) is int and failed == 0:
                self.clean.add(tid)
            else:
                self.revoke(tid, "checks_invalidated_after_close")
        elif key == "task_done":
            self.excluded.pop(tid, None)
            state = data.get("close_status")
            if state in ("done", None):
                # An explicit historical close cannot supersede a currently open or missing brief.
                state = self.status(tid) if self.status else "done"
            if state != "done":
                self.done.discard(tid)
                self.revoke(tid)
                return
            self.done.add(tid)
            if data.get("verified") == "strong" and tid in self.clean:
                self.verified.setdefault(tid, event.get("ts"))
            else:
                reason = ("weak_close" if data.get("verified") != "strong" else
                          "missing_close_gate" if tid not in self.ready else "missing_checks")
                self.revoke(tid, reason)
                self.excluded[tid] = reason

    def covered(self):
        """Ordered close evidence with no linked checks still outstanding."""
        return {tid: at for tid, at in self.verified.items() if tid not in self.deferred and tid not in self.fixes}

    def unverified_counts(self):
        counts = Counter(self.excluded.values())
        if pending := len(self.verified.keys() & self.deferred.keys()):
            counts["linked_checks_pending"] = pending
        return dict(counts)


def window(events, now, status, root=None, *, excluded=None, fixes=()):
    from sampo import core as c
    since = now - WINDOW_DAYS * DAY
    deliveries = Deliveries(status, root, fixes)
    arrivals = []
    for event in events:
        stamp = c.parse_ts(event.get("ts"))
        tid = event.get("task")
        if not stamp or not since <= stamp.timestamp() <= now:
            continue
        if isinstance(tid, str) and event.get("event") in ("capture", "task_new"):
            arrivals.append((tid, stamp.timestamp()))
        # Both check_run and linked_suite_pass can be project-wide. Deliveries validates coverage before task IDs.
        deliveries.observe(event)
    if excluded is not None:
        excluded.update(deliveries.unverified_counts())
    accepted = [c.parse_ts(at).timestamp() for at in deliveries.covered().values()]
    return accepted, first_seen(arrivals)


def first_seen(rows):
    """The time each task id is first named in rows ((task id, epoch) pairs, any order), one per task: a task is
    captured and then made, or closed twice, and counts once. Rows with no id are skipped."""
    seen = {}
    for tid, ts in rows:
        if tid and (tid not in seen or ts < seen[tid]):
            seen[tid] = ts
    return list(seen.values())


def forecast(done_ts, arrival_ts, queue_n, urgent_n, now=None):
    """The runway as a dict, from the epoch times of closes and of arrivals (one per task), the queue length and its
    urgent count. Pure: nothing is read."""
    now = time.time() if now is None else now
    lo = now - WINDOW_DAYS * DAY
    done = [t for t in done_ts if lo <= t <= now]
    came = [t for t in arrival_ts if lo <= t <= now]
    history = (now - min(done + came)) / DAY if done or came else 0.0
    span = max(float(MIN_DAYS), min(float(WINDOW_DAYS), history))  # a rate over the days the rows really cover
    c7, a7 = len(done) / span, len(came) / span
    c24 = float(sum(1 for t in done if t > now - DAY))
    a24 = float(sum(1 for t in came if t > now - DAY))
    out = {"queue": queue_n, "urgent": urgent_n, "history_days": round(min(history, WINDOW_DAYS), 1),
           "closes_per_day_7d": round(c7, 1), "closes_per_24h": c24,
           "arrivals_per_day": round(a7, 1), "arrivals_per_24h": a24, "days_to_drain": None, "net_per_day": None, "drains": None}
    # T-7864. Observed spacing is wall time between deliveries across all workers, never worker runtime.
    closes, arrivals = min(c7, c24), max(a7, a24)
    ordered = sorted(done)
    out.update(verified_per_hour=round(closes / 24, 4) if history >= MIN_DAYS else None, hours_to_drain=None,
               median_delivery_gap_minutes=(round(median(b - a for a, b in zip(ordered, ordered[1:])) / 60, 1)
                                            if len(ordered) >= 3 else None))
    if queue_n <= 0:
        out["drains"], out["days_to_drain"], out["hours_to_drain"] = True, 0.0, 0
        out["verdict"] = "drained: nothing is queued"
        return out
    if history < MIN_DAYS:
        out["verdict"] = f"not enough history: {history:.1f} days of rows, {MIN_DAYS} needed for a figure"
        return out
    net = closes - arrivals
    out["net_per_day"], out["drains"] = round(net, 2), net > 0
    if net <= 0:
        out["verdict"] = (f"does not drain: arrivals {arrivals:.1f}/day meet or beat closes {closes:.1f}/day "
                          f"(net {net:+.1f}/day), {queue_n} queued")
        return out
    out["days_to_drain"] = round(queue_n / net, 1)
    out["hours_to_drain"] = math.ceil(24 * queue_n / net)
    span_text = f"{out['days_to_drain']:.1f} days" if out["days_to_drain"] else "an hour"
    out["verdict"] = (f"drains in about {span_text}: {queue_n} queued at net {net:+.1f}/day "
                      f"(closes {closes:.1f}/day, arrivals {arrivals:.1f}/day)")
    return out


def project_window(p, now, briefs, archived=None, *, excluded=None, every_close=False):
    """One ledger read supplies both verified deliveries and distinct arrivals for a project. every_close counts a
    follow-up's close too: the backlog sets closes against arrivals, and its arrivals hold the follow-ups."""
    from sampo import core as c
    statuses = {b.id: b.status for b in briefs}
    archived = c.archived_paths(p) if archived is None else archived

    def status(tid):
        # Archived can also mean dropped. Read only the archived tasks named in close evidence.
        if tid not in statuses and tid in archived:
            statuses[tid] = None
            try:
                b = c._read_brief(archived[tid])
                if b.id == tid:
                    statuses[tid] = b.status
            except (OSError, ValueError):
                pass
        return statuses.get(tid)

    events = c.ledger_events(p, COVERAGE_EVENTS, since=c.iso(now - WINDOW_DAYS * DAY))
    # T-7865: a task filed as a discovered follow-up is a fix for landed work, not progress; the runway counts the rest
    fixes = () if every_close else {b.id for b in briefs if b.meta.get("source") == "discovered"}
    return window(events, now, status, p.root, excluded=excluded, fixes=fixes)


def _inspect_queue(p, briefs, queue):
    """T-7865. Read a bounded prefix in canonical order. No claims, dispatch decisions or verification here."""
    from sampo import core as c
    by = {b.id: b for b in briefs}
    holds, candidate, proof = Counter(), None, None
    meta = c.read_meta(p)
    pending, autonomy = set(c.pending_tasks(meta)), None
    checked, plans = 0, 0
    for b in queue[:128]:
        if c.intake_assigned(b) or any(b.meta.get(k) for k in (
                "run_kept", "lane_branch", "kept_branch", "run_claim", "race", "race_of", "builder_returned", "run_batch_returned")):
            holds["assigned"] += 1
        elif b.meta.get("parked_tip") or b.meta.get("lane_stop"):
            holds["stopped"] += 1
        elif c.open_deps(b, by):
            holds["dependency"] += 1
        else:
            if plans >= 10:
                break
            plans += 1
            if autonomy is None:
                autonomy = c.effective_autonomy(p, meta)
            if c.waits_on_user(b, pending, autonomy, p.root):
                holds["user or budget"] += 1
            elif c.plan_gaps(b, autonomy, p.root) or not all(cmd for _, cmd in b.verify_cmds()):
                holds["plan"] += 1
            elif (acs := b.acceptance()) and all(a.checked for a in acs) and all(s.done for s in b.steps()):
                # A checkmark is a reason to inspect the existing work before briefing a new builder.
                holds["proof review"] += 1
                proof = proof or b.id
            elif candidate is None:
                candidate = b.id
        checked += 1
    return dict(inspect_next=candidate, inspect_proof=proof, queue_holds=dict(holds), queue_inspected=checked)


def compute(p, now=None):
    from sampo import core as c
    now = time.time() if now is None else now
    briefs = c.load_briefs(p)
    archived = c.archived_paths(p)
    queue = c.order_queue(c.lane_view(briefs, p.lane), archived)[0]
    excluded = {}
    done, arrived = project_window(p, now, briefs, archived, excluded=excluded)
    result = forecast(done, arrived, len(queue), sum(b.priority == "urgent" for b in queue), now)
    result.update(verified_7d=len(done), arrivals_7d=len(arrived), unverified_closes_7d=excluded,
                  open_tasks=sum(b.status in c.OPEN for b in briefs),
                  blocked=sum(b.status == "blocked" for b in briefs))
    result.update(_inspect_queue(p, briefs, queue), captured=sum(b.status == "captured" for b in briefs))
    if not queue and result["open_tasks"]:
        result["verdict"] = f"No tasks in this queue, {result['open_tasks']} open across the project"
    return result


def cmd_runway(args):
    from sampo import cli
    f = compute(cli.resolve(args, create=False))
    rate, hours, gap = f["verified_per_hour"], f["hours_to_drain"], f["median_delivery_gap_minutes"]
    pace = f"{rate:g} verified tasks/hour" if rate is not None else "Too little history for hourly pace"
    if gap is not None:
        pace += f" · median gap between deliveries {gap:g} minutes"
    if hours:
        pace += f" · estimated {hours} h if holds clear and the slower close and faster arrival rates continue"
    holds = ", ".join(f"{n} {why}" for why, n in sorted(f["queue_holds"].items()))
    inspect = "No independent plan identified in the inspected queue"
    if f["inspect_next"]:
        inspect = f"Inspect independent plan: sampo task show {f['inspect_next']} --next (dispatch gates still apply)"
    if f.get("inspect_proof"):
        inspect += f"\nReview existing proof with sampo task show {f['inspect_proof']} before assigning another builder"
    if f["captured"]:
        inspect += f" · {f['captured']} captured: sampo inbox"
    reasons = ", ".join(f"{count} {key.replace('_', ' ')}" for key, count in
                        sorted(f["unverified_closes_7d"].items(), key=lambda item: (-item[1], item[0])))
    text = "\n".join((f"Queue: {f['queue']} · Urgent: {f['urgent']} · Open project tasks: {f['open_tasks']} · Blocked: {f['blocked']}",
                      f"Closes/day with verification: {f['closes_per_day_7d']} (7 d) · {f['closes_per_24h']:g} (24 h)",
                      f"Unverified closes (7 d) · {reasons or 'none'}",
                      f"Arrivals/day: {f['arrivals_per_day']} (7 d) · {f['arrivals_per_24h']:g} (24 h)",
                      pace, f"Queue holds (first {f['queue_inspected']} inspected): {holds or 'none seen'}",
                      inspect, f"Verdict: {f['verdict']}"))
    cli.out(args, f, text)
    return 0
