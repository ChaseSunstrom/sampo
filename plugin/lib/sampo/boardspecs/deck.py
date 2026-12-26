"""T-5169. Bounded GPU and benchmark gauges, today's closures, and moonshot stages."""
from sampo import core as c
from sampo.panelfeed import _num, _rows


def _label(ctx, value, length=12):
    return c.fit(ctx["clean"](str(value or "—")), length) or "—"


def _full(ctx, value, length=12):
    """The whole name for the title of a label that is cut."""
    name = _label(ctx, value, 80)
    return {"full": name} if len(name) > length else {}


def _foot(label, more):
    return c.fit(label + (f" · {more} more" if more > 0 else ""), 70)


def gpu(s, ctx):
    g = s.get("gpu") or {}
    total, used = _num(g.get("total_mb")), _num(g.get("used_mb"))
    gauges = []
    if g.get("util_pct") is not None:
        gauges.append(dict(label="Busy", value=round(_num(g["util_pct"], 100), 1)))
    if total and g.get("used_mb") is not None:
        gauges.append(dict(label="VRAM", value=min(100, round(100 * used / total, 1)), sub=f"{used:g} MB"))
    models = [m for m in _rows(s.get("models")) if m.get("loaded") and m.get("where") == "gpu" and _num(m.get("vram_mb"))]
    extra = []  # T-5169: the old deck's "other processes" (VRAM not held by a loaded model) and "free" segments
    if total and g.get("used_mb") is not None:
        other = max(0.0, used - sum(_num(m["vram_mb"]) for m in models))
        if other > 64:
            extra.append(dict(label="other processes", sub=f"{other:g} MB", value=min(100, round(100 * other / total, 1))))
        extra.append(dict(label="free", sub=f"{max(0.0, total - used):g} MB", value=min(100, round(100 * max(0.0, total - used) / total, 1))))
    shown = models[:max(0, 6 - len(gauges) - len(extra))] if total else []
    gauges += extra if total else []
    for m in shown:
        mb = _num(m["vram_mb"])
        gauges.append(dict(label=_label(ctx, m.get("name")), sub=f"{mb:g} MB", value=min(100, round(100 * mb / total, 1)),
                           **_full(ctx, m.get("name"))))
    if not gauges:
        return {"empty": "No GPU utilization or capacity reading"}
    stat = f"{used:g}/{total:g} MB" if total and g.get("used_mb") is not None else "GPU utilization"
    return dict(data=dict(tanks=gauges), stat=c.fit(stat, 24),
                foot=_foot(_label(ctx, g.get("name") or "GPU", 36), len(models) - len(shown)))


def bench(s, ctx):
    rows = _rows((s.get("stats") or {}).get("bench"))
    gauges = []
    for r in rows[:3]:
        for field, prefix in (("accuracy", "A"), ("coverage", "C")):
            if r.get(field) is not None:
                v = _num(r[field], 100)
                gauges.append(dict(label=prefix + " " + _label(ctx, r.get("use"), 10),
                                   sub=_label(ctx, r.get("contestant")), value=round(v * 100 if v <= 1 else v, 1),
                                   **_full(ctx, r.get("contestant"))))
    if not gauges:
        return {"empty": "No benchmark readings"}
    return dict(data=dict(tanks=gauges), stat="Latest results", foot=_foot("A accuracy · C coverage", len(rows) - 3))


def closed(s, ctx):
    rows = _rows(s.get("closed_today"))
    n = int(_num((s.get("stats") or {}).get("closed_today", len(rows))))
    if not rows:
        return {"empty": "No closures listed today", "stat": f"{n} closed" if n else ""}
    events = []
    for i, row in enumerate(reversed(rows[:8])):  # collector is newest first
        label = _label(ctx, row.get("id"), 8)
        stamp = _label(ctx, row.get("at"), 24)[11:16]
        events.append(dict(label=(label + " " + stamp).strip(), lane=2 * (i % 2)))
    return dict(data=dict(events=events), stat=f"{n} closed", foot=_foot("UTC · latest last", max(n, len(rows)) - 8))


def moons(s, ctx):
    m = (s.get("stats") or {}).get("moons") or {}
    stages = m.get("stages") or {}
    sources = []
    for stage, row in list(stages.items())[:8]:
        counts = [int(_num(row.get(k))) for k in ("kept", "rejected", "waiting")]
        sources.append(dict(label=_label(ctx, stage, 18), value=min(sum(counts), 10**9), sub="/".join(map(str, counts))))
    if not sources:
        return {"empty": "No moonshot stages"}
    pace = m.get("pace") or {}
    rates = pace.get("per_hour") or {}
    stat = f"{int(_num(m['candidates']))} candidates" if m.get("candidates") is not None else "Moonshots"
    result = dict(label="Candidates", sub=stat.split()[0] if " " in stat else "—")
    if pace.get("kept") is not None:
        rate = _num(rates.get("1h") or rates.get("6h") or rates.get("24h"))
        sub = f"{int(_num(pace['kept']))}/{int(_num(pace.get('target', 10000)))}"
        fin = pace.get("finish") or {}  # T-5169: the old counter's "10,000 by <date>" forecast
        if fin.get("from"):
            sub += f" by {fin['from']}" if fin.get("from") == fin.get("to") else f" by {fin['from']} to {fin.get('to')}"
        result = dict(label=f"{rate:g}/h", sub=c.fit(sub, 24))
    return dict(data=dict(sources=sources, gate="Stages", result=result), stat=stat,
                foot=_foot("Kept / rejected / waiting", len(stages) - 8))


PANELS = [
    dict(key="gpu", title="GPU", what="Utilization and memory by model", kind="tanks", accent=2, build=gpu),
    dict(key="bench", title="Benchmarks", what="Accuracy and coverage by model", kind="tanks", accent=1, build=bench),
    dict(key="closed", title="Closed today", what="Tasks completed today", kind="river", accent=4, build=closed),
    dict(key="moons", title="Moons funnel", what="Candidates and verdicts by stage", kind="funnel", accent=1, build=moons),
]
