"""T-3159: `sampo worklog [--since ISO]`, the running log of what Sampo did. It reads the project ledger (every verb,
hook and session note is a ledger event already), so keeping the log costs nothing and the morning's question
("what has been done?") is one line per event since a time, oldest first. Default window: the last 12 hours."""
import datetime
import json

from sampo import core as c

DEFAULT_HOURS = 12
SUMMARY_CAP = 160


def default_since(hours=DEFAULT_HOURS):
    return (c.clock() - datetime.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _summary(e):
    data = e.get("data") if isinstance(e.get("data"), dict) else {}
    name = e.get("event") or "?"
    if name == "log" and data.get("event"):  # a session's note: its own name rides in data.event (T-2244)
        head = str(data.get("event"))
        rest = {k: v for k, v in data.items() if k != "event"}
    else:
        head, rest = name, data
    tail = json.dumps(rest, ensure_ascii=False, sort_keys=True, default=str) if rest else ""
    text = f"{head} {tail}".strip()
    return text if len(text) <= SUMMARY_CAP else text[:SUMMARY_CAP - 1] + "…"


def rows(p, since):
    """One record per ledger event at or after since, oldest first: ts, event, task, summary."""
    out = []
    for e in c.ledger_events(p, since=since):
        out.append({"ts": str(e.get("ts") or ""), "event": str(e.get("event") or ""),
                    "task": e.get("task"), "summary": _summary(e)})
    out.sort(key=lambda r: r["ts"])
    return out


def _one_line(s):
    """T-6615: a record is one line; a control byte in an event name (a session's note) prints escaped, never raw."""
    return "".join(ch if ch.isprintable() else ch.encode("unicode_escape").decode() for ch in s)


def text(records):
    if not records:
        return "(nothing recorded in this window)"
    lines = []
    for r in records:
        task = f" {r['task']}" if r.get("task") else ""
        lines.append(_one_line(f"{r['ts']}{task}  {r['summary']}"))
    return "\n".join(lines)
