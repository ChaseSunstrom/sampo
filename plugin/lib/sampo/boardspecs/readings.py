"""T-5177. Board readings from the existing live snapshot, with the detailed controls kept on Network."""

from sampo import core as c


def totals(s):
    stats = s.get("stats") or {}
    cards = stats.get("cards") or {}
    rows = [["Cards", cards.get("general")], ["UI cards", cards.get("ui")], ["Filled cells", cards.get("ui_cells")]]
    if isinstance(stats.get("spend"), list) and stats["spend"]:
        rows.append(["Spend today", f'${sum(stats["spend"]):.2f}'])
    counts = [m["calls_5m"] for m in s.get("models") or [] if m.get("calls_5m") is not None]
    if counts:
        rows.append(["Calls · 5 min", sum(counts)])
    if isinstance(s.get("lanes"), list):
        rows.append(["Builders", sum(not x.get("waiting") for x in s["lanes"])])
    if isinstance(s.get("jobs"), list):
        rows.append(["Running jobs", sum(not x.get("ended") for x in s["jobs"])])
    if isinstance(s.get("queue"), list):
        rows.append(["Queue shown", len(s["queue"])])
    return [row for row in rows if row[1] is not None], "Current readings"


def queue(s):
    return [[r.get("id"), r.get("tier"), r.get("status")] for r in s.get("queue") or []], "Queue preview"


def table(read, title, columns, accent):
    def build(s, ctx):
        rows, stat = read(s)
        if not rows:
            return {"empty": f"No {title.lower()} readings"}
        def cell(v):
            return c.fit(ctx["clean"](str(v)), 18) if v is not None and v != "" else "—"
        return {"data": {"command": "sampo live", "columns": columns, "rows": [[cell(v) for v in r] for r in rows[:8]]},
                "stat": c.fit(stat, 24), "foot": f"{len(rows)-8} more" if len(rows) > 8 else title}

    return dict(key=read.__name__, title=title, what=" · ".join(columns), kind="terminal", accent=accent, build=build)


PANELS = [
    table(totals, "Live totals", ["Measure", "Reading"], 0),
    table(queue, "Queue", ["Task", "Tier", "Status"], 5),
]
