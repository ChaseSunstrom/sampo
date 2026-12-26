"""T-10550 (c9 of T-10491): `sampo work history`, the run history of work that is not a code change.

One row per task of a non-code kind (DOCUMENT, ANALYSIS, OPS, MESSAGE; kinds.py), including each run of a standing order that
captured one, newest first: its status, the reason it is in that status, the evidence it left (the files in its workspace,
work.produced, and its recorded runs) and, for a run that waits on a person, which draft or which ask it waits on. It reads
the task files and a few ledger kinds (the block, drop and ask events, the order captures), never the whole ledger.
"""
import re

from sampo import core as c
from sampo import kinds
from sampo import work

REASON_EVENTS = ("task_block", "task_drop", "task_defer", "task_unblock", "noncode_approval")
_LOG_LINE = re.compile(r"^-\s*\d{4}-\d\d-\d\dT[\d:]+Z\s*")
RUNS_SHOWN = 3  # the recorded runs a row names; the task file has the rest


def _reasons(p, ids):
    """task id → the reason of its latest block, drop, defer, unblock or ask event, and → the order that captured it."""
    why, order = {}, {}
    for e in c.ledger_events(p, kinds=REASON_EVENTS + ("capture",)):
        t, d = e.get("task"), e.get("data") if isinstance(e.get("data"), dict) else {}
        if t not in ids:
            continue
        if e.get("event") == "capture":
            if d.get("source") == "order":
                order[t] = d.get("order")
        elif d.get("reason") or d.get("why"):
            why[t] = str(d.get("reason") or d.get("why"))  # oldest first, so the last one read is the latest
    return why, order


def _log_tail(b):
    lines = [_LOG_LINE.sub("", ln).strip() for ln in b.section("Log").splitlines() if ln.strip().startswith("-")]
    return lines[-1] if lines else ""


def _waits(b, files):
    """Who a run waits on and for what: a pending approval names the draft in its workspace, or the ask itself."""
    if b.status in c.CLOSED or b.meta.get("approval") != "pending":
        return None
    draft = next((f for f in files if "draft" in f.lower()), None)
    if draft:
        return f"approval of the draft {draft}"
    return f"the ask: approval before a {b.type} goes out (no draft yet)"


def _row(p, b, why, order):
    try:
        files = work.produced(b.id, project=p)
    except ValueError:
        files = []
    runs = b.evidence()
    waits = _waits(b, files)
    reason = why.get(b.id) or (f"asks first: a {b.type} goes out only after a yes" if waits else "") or _log_tail(b) \
        or f"{b.status}: nothing recorded yet"
    return {"id": b.id, "kind": b.type, "title": b.title, "status": b.status, "reason": reason,
            "evidence": {"files": files, "runs": runs[-RUNS_SHOWN:], "run_count": len(runs)},
            "waits_on": waits, "approval": b.meta.get("approval"), "order": order.get(b.id),
            "updated": str(b.meta.get("updated") or b.meta.get("created") or "")}


def rows(p):
    """The rows, newest first (by the task's own updated time, then its id so a tie is stable)."""
    mine = [b for b in c.load_briefs(p, include_archive=True) if kinds.get(b.type)]
    why, order = _reasons(p, {b.id for b in mine}) if mine else ({}, {})
    out = [_row(p, b, why, order) for b in mine]
    out.sort(key=lambda r: (r["updated"], r["id"]), reverse=True)
    return out


def text(rs):
    if not rs:
        return "No non-code work yet (a DOCUMENT:, ANALYSIS:, OPS: or MESSAGE: request, or an order with --kind, makes it)."
    lines = []
    for r in rs:
        ev = r["evidence"]
        have = (f"{len(ev['files'])} file(s): {', '.join(ev['files'][:4])}" if ev["files"] else "no files") + (
            f", {ev['run_count']} run(s)" if ev["run_count"] else "")
        by = f" (order {r['order']})" if r["order"] else ""
        lines.append(f"{r['id']} {r['kind']} {r['status']}{by}: {r['title']}\n"
                     f"    why: {r['reason']}\n    evidence: {have}"
                     + (f"\n    waits on a person: {r['waits_on']}" if r["waits_on"] else ""))
    return "\n".join(lines)


def cmd_work(args):
    from sampo import cli
    p = cli.resolve(args)
    rs = rows(p)
    return cli.out(args, {"rows": rs}, text(rs))
