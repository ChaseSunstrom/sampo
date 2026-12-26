"""T-5167. A belt for each active or recently finished job. Never project argv."""
from sampo import core as c
from sampo.panelfeed import _num, _rows


def jobs(s, ctx):
    owner = (s.get("project") or {}).get("slug")
    allowed = {p.get("slug") for p in _rows(s.get("projects")) if not p.get("sensitive")}
    rows = _rows(s.get("jobs"))
    if s.get("all"):
        rows = [r for r in rows if r.get("project") and r["project"] in allowed]
    else:
        rows += _rows((s.get("board") or {}).get("recent_jobs"))
        rows = [r for r in rows if not r.get("project") or r["project"] == owner]
    if not rows:
        return {"empty": "No running or recently ended jobs"}
    active = [r for r in rows if not r.get("ended")]
    ended = [r for r in rows if r.get("ended")]

    def text(value, n):
        return c.fit(ctx["clean"](str(value or "")), n)

    def worker(r):
        kind = text(r.get("kind"), 12) or "job"
        # A process row's name can contain its command even after a registry match.
        name = text(r.get("name"), 12) if r.get("id") and not r.get("line") else ""
        p = r.get("progress") or {}
        done, total = _num(p.get("done")), _num(p.get("total"))
        elapsed, typical = _num(r.get("elapsed")), _num(r.get("typical"))
        start, now = c.parse_ts(r.get("since")), c.parse_ts(s.get("at"))
        if r.get("elapsed") is None and start and now and not r.get("ended"):
            elapsed = _num((now - start).total_seconds())
        readings = []
        if total:
            readings.append(f"{done:g}/{total:g}")
        if elapsed or r.get("elapsed") is not None:
            readings.append(f"{elapsed:g}s" + (f" / {typical:g}s" if typical else ""))
        progress = done / total if total else elapsed / typical if typical else 0
        if r.get("ended"):
            readings = ["Ended", text(r.get("result"), 30)]
            progress = 1
        detail = [text(r.get("project"), 15), text(r.get("why"), 23), text(r.get("last") or p.get("note"), 32)]
        return dict(label=kind, job=name, progress=min(100, 100 * progress),
                    reading=text(" · ".join(filter(None, readings)) or "Running", 45),
                    detail=" · ".join(filter(None, detail)))

    visible = [worker(r) for r in (active + ended)[:5]]
    rest = 0 if s.get("all") else int(_num((s.get("board") or {}).get("recent_more")))
    more = len(rows) + rest - len(visible)
    return {"data": dict(workers=visible, queue=[], done=len(ended) + rest),
            "stat": text(f"{len(active)} running · {len(ended) + rest} ended", 24),
            "foot": f"{more} more" if more else "Progress · elapsed / typical"}


PANELS = [dict(key="jobs", title="Jobs", what="Progress, timing, last line and result",
               accent=3, kind="conveyor", build=jobs)]
