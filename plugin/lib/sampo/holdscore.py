"""T-5224. Read the outcome of each concern named by Stop, one hour after the hold."""
import time

from sampo import concerns, core as c

HOUR = 3600


def _holds(p, start, end):
    for event in c.ledger_events(p, kinds=("concern_hold",), since=c.iso(start)):
        at = concerns._epoch(event.get("ts"))
        data = event.get("data")
        ids = data.get("concerns") if isinstance(data, dict) else None
        if at is None or not start <= at <= end or not isinstance(ids, list):
            continue
        # A second Stop counts separately, a duplicated id in one Stop does not.
        for cid in dict.fromkeys(x for x in ids if isinstance(x, str) and concerns._ID.fullmatch(x)):
            yield cid, at


def _actions(p, held):
    by_id = {}
    for event in concerns._events(p):
        cid, kind = event["concern"], event["event"]
        if cid not in held or kind not in ("show", "answer", "split", "remeasure"):
            continue
        if kind == "show" and concerns._filed_proof(p, event.get("proof")):
            continue  # a path to the filing alone was never proof
        if kind == "remeasure" and not event.get("worse"):
            continue
        at = concerns._epoch(event["ts"])
        if at is not None:
            by_id.setdefault(cid, []).append((at, kind))
    return by_id


def _outcome(at, now, row, actions, created):
    deadline = at + HOUR
    if now < deadline:
        return "pending"
    if any(at <= t <= deadline and kind == "split" for t, kind in actions):
        return "false"
    # A repeat after an answer reopens the concern. An old answer cannot
    # invalidate a later hold, and a late answer cannot repair an ignored hold.
    said = [concerns._epoch(t) for t in row.get("said_at", ())]
    said.extend(t for t, kind in actions if kind == "remeasure")
    opened = max((t for t in said if t is not None and t <= at), default=0)
    responses = [t for t, kind in actions if kind in ("show", "answer") and t >= opened]
    responses.extend(created[tid] for tid in row.get("tasks", ()) if created.get(tid) is not None)
    if any(t < at for t in responses):
        return "false"
    if any(t <= deadline for t in responses):
        return "acted"
    return "ignored"


def score(p, days, now=None, *, folded=None):
    """Each held concern counts once per Stop. Unheld counts open concerns first raised
    in this window, old enough to score, with no linked task or recorded hold.
    The fold supplies today's live task links and the brief creation time dates each link."""
    end = time.time() if now is None else now
    start = end - days * 86400
    holds = list(_holds(p, start, end))
    held = {cid for cid, _ in holds}
    briefs = c.load_briefs(p) if folded is None or holds else []
    if folded is None:
        folded = concerns.fold(p, briefs)
    index = {x["id"]: x for x in folded}
    unheld = sum(1 for x in folded if x["state"] == "open" and not x["tasks"] and x["id"] not in held
                 and (opened := concerns._epoch(x["opened"])) is not None and start <= opened <= end - HOUR)
    result = dict(held=len(holds), acted=0, ignored=0, false=0, unheld=unheld, pending=0, rows=[])
    if not holds:
        return result
    actions = _actions(p, held)
    created = {b.id: concerns._epoch(b.meta.get("created")) for b in briefs}
    for cid, at in holds:
        outcome = _outcome(at, end, index.get(cid, {}), actions.get(cid, ()), created)
        result[outcome] += 1
        result["rows"].append(dict(concern=cid, at=c.iso(at), outcome=outcome))
    return result
