"""T-5168. Machine projects and the latest event kinds, never raw ledger text."""
from sampo import core as c


def projects(snapshot, ctx):
    machine = (ctx or {}).get("machine") or {}
    rows = machine.get("projects") or []
    if not rows:
        return {"empty": "Waiting for registered projects"}
    clusters = []
    for row in rows[:40]:
        item = {"label": c.fit(str(row.get("name") or row["slug"]), 16)}
        if not row.get("sensitive"):
            queue = max(0, int(row.get("queue") or 0))
            item.update(project=row["slug"], n=min(60, max(1, queue)),
                        detail=c.fit(f"{row.get('task') or 'idle'} {row.get('stage') or ''} · {queue} queued", 60))
        clusters.append(item)
    return {"data": {"clusters": clusters}, "stat": f"{len(rows)} projects",
            "foot": f"{len(rows)-40} more" if len(rows) > 40 else "Focus and queue"}


def events(snapshot, ctx):
    rows = snapshot.get("events") or []  # live.events is newest first
    if not rows:
        return {"empty": "Waiting for activity"}
    items = []
    for row in reversed(rows[:8]):
        kind = str(row.get("kind") or "event")
        event = {"label": c.fit(kind, 14), "lane": 2 if "fail" in kind else 0 if "done" in kind else 1}
        if row.get("project"):
            event["project"] = row["project"]
        items.append(event)
    if len(items) == 1:
        items.insert(0, {"label": "start", "lane": 1})
    return {"data": {"events": items}, "stat": f"{len(rows)} events",
            "foot": f"{len(rows)-8} more" if len(rows) > 8 else "Latest events"}


PANELS = [
    dict(key="projects", title="Projects", what="Focus and queue by project", accent=0, kind="cluster", build=projects),
    dict(key="events", title="Events", what="Recent activity", accent=3, kind="river", build=events),
]
