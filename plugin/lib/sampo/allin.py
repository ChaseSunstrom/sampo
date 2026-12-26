"""T-9657: the all-in bill. `sampo cost --all-in` prices every message once across every transcript family of the project
(the lead and its subagents, the lanes' runners, the agent worktrees), and rolls the dollars up per landed lane, per day
and per bucket. A message id seen in two files counts once; a model with no price is no dollar figure (never $0).
Read-only; the same price table as cost.usd."""
import collections
import datetime
import json
import os
import statistics

from sampo import core as c
from sampo import cost

BUCKETS = ("lead", "subagent", "lane", "agent")
RATCHET_RISE = 1.2  # a day whose dollars per landed lane reach this multiple of the trailing median files a FIX
RATCHET_DAYS = 7  # the trailing median's window
RATCHET_MIN_DAYS = 3  # fewer prior days with a figure is no median


def bucket_of(folder, sidechain=False, path=None):
    """The bucket a transcript's reply belongs to: a subagent's reply (in a `subagents` folder or a sidechain), a lane's
    runner (`-lanes-` folders), an agent worktree (`--claude-worktrees-`), else the lead's own folder."""
    if sidechain or cost._subagent_path(path or folder, (folder,)):
        return "subagent"
    name = os.path.basename(folder.rstrip(os.sep))
    if "--claude-worktrees-" in name:
        return "agent"
    if "-lanes-" in name:
        return "lane"
    return "lead"


def replies(folders, since):
    """{message id: (day, bucket, model, tokens)} for every assistant reply since the cutoff across the folders.
    As in per-lane attribution, keep the largest observation of a repeated message ID."""
    seen = {}
    for folder in sorted(folders):
        for path, e in cost._entries(folder, since):
            m = e.get("message")
            if e.get("type") != "assistant" or not isinstance(m, dict) or not isinstance(m.get("usage"), dict):
                continue
            mid = m.get("id")
            ts = str(e.get("timestamp") or "")
            if not isinstance(mid, (str, int)) or not mid or len(ts) < 10 or ts[:19] < since[:19]:
                continue
            u = m["usage"]
            if not any(u.get(src) is not None for src in cost.PER_LANE_KINDS.values()):
                continue  # an empty usage object cannot establish even a zero-token reply
            tokens = cost._lane_tokens(u)
            if mid in seen and cost._usage_rank(tokens) <= cost._usage_rank(seen[mid][3]):
                continue
            seen[mid] = (ts[:10], bucket_of(folder, bool(e.get("isSidechain")), path), str(m.get("model") or ""), tokens)
    return seen


def rollup(p, days=7, folders=None, landed=None, table=None):
    """The all-in bill over the last `days`: {days, covered_days, messages, landed, total_usd, usd_per_landed, buckets:
    {bucket: usd}, per_day: [{day, usd}], unpriced, prices}. `landed` is {task: landing day} (default: the landed lanes of
    cost.per_lane). Any unpriced model makes the dollar figures None: one unknown share is no total."""
    table = table or cost.prices()
    folders = cost.project_folders(p) if folders is None else folders
    floor = cost._since(days)
    got = replies(folders, floor)
    if landed is None:
        # Role attribution can be absent for a real landing. Count the same tasks as per_lane["landed"].
        times, _ = cost.landing_times(p, floor)
        landed = {t: ts[:10] for t, ts in sorted(times.items())}
    # cost.usd apportions shared tokens by turn count. We know each reply's actual model.
    recs = collections.defaultdict(lambda: {"turns": 0, "models": collections.Counter(),
                                            **{k: 0.0 for k in cost.PER_LANE_KINDS}})
    missing = set()
    for day, bucket, model, tokens in got.values():
        if tokens is None:
            missing.add("malformed usage")
            continue
        rec = recs[(day, bucket, model)]
        rec["turns"] += 1
        rec["models"][model] += 1
        for k, v in tokens.items():
            rec[k] = rec.get(k, 0.0) + v
    usd_of = {key: cost.usd({**rec, "models": dict(rec["models"])}, table) for key, rec in recs.items()}
    unpriced = sorted(missing | {f for x in usd_of.values() for f in x["unpriced"]})
    priced = bool(got) and not unpriced
    buckets = {b: 0.0 for b in BUCKETS}
    by_day = collections.defaultdict(lambda: {b: 0.0 for b in BUCKETS})
    for (day, bucket, _model), x in usd_of.items():
        if priced:
            buckets[bucket] = buckets.get(bucket, 0.0) + x["usd"]
            by_day[day][bucket] = by_day[day].get(bucket, 0.0) + x["usd"]
    total = round(sum(buckets.values()), 8) if priced else None
    n = len(landed)
    return {"days": days, "covered_days": sorted({d for d, _, _ in recs}), "messages": len(got),
            "landed": n, "landed_at": landed, "total_usd": total,
            "usd_per_landed": round(total / n, 8) if priced and n else None,
            "buckets": {b: round(v, 8) for b, v in buckets.items()} if priced else None,
            "per_day": [{"day": d, "usd": round(sum(v.values()), 8)} for d, v in sorted(by_day.items())] if priced else None,
            "per_day_buckets": {d: {b: round(x, 8) for b, x in v.items()} for d, v in by_day.items()} if priced else None,
            "unpriced": unpriced, "prices": {"date": table["date"], "source": table["source"]}}


def daily_series(p, days=RATCHET_DAYS + 1, table=None):
    """[{day, lanes, usd_per_lane, buckets}] for the last `days` calendar days, oldest first, today last: the all-in
    dollars of a day over the tasks that landed on it (the landing day). A day with no reply or no landing, or a model with
    no price, has no figure (None): it is left out of a median, never read as $0."""
    r = rollup(p, days=days, table=table)
    lanes = collections.Counter(str(ts)[:10] for ts in (r["landed_at"] or {}).values())
    per_day = {x["day"]: x["usd"] for x in r["per_day"] or []}
    buckets = r["per_day_buckets"] or {}
    series = []
    for back in range(days - 1, -1, -1):
        day = (c.clock() - datetime.timedelta(days=back)).strftime("%Y-%m-%d")
        n = lanes.get(day, 0)
        ok = n and day in per_day
        series.append({"day": day, "lanes": n,
                       "usd_per_lane": round(per_day[day] / n, 8) if ok else None,
                       "buckets": {b: round(v / n, 8) for b, v in buckets.get(day, {}).items()} if ok else None})
    return series


def ratio(series):
    """Today over the trailing median, read by ratchet and the outcome target: {day, today, median, ratio, rise, bucket}
    (rise is the ratio less one; bucket the one whose per-lane dollars grew most against its own median) or None when
    today has no figure or the median has too few prior days (RATCHET_MIN_DAYS)."""
    if not series:
        return None
    today = series[-1]
    prior = [x for x in series[-1 - RATCHET_DAYS:-1] if x.get("usd_per_lane") is not None]
    if today.get("usd_per_lane") is None or len(prior) < RATCHET_MIN_DAYS:
        return None
    med = statistics.median(x["usd_per_lane"] for x in prior)
    if med <= 0:
        return None
    grew = {}
    for b, v in (today.get("buckets") or {}).items():
        grew[b] = v - statistics.median([(x.get("buckets") or {}).get(b, 0.0) for x in prior])
    bucket = max(grew, key=grew.get) if grew else None
    return {"day": today["day"], "today": today["usd_per_lane"], "median": med,
            "ratio": round(today["usd_per_lane"] / med, 6), "rise": round(today["usd_per_lane"] / med - 1, 6),
            "bucket": bucket, "grew": round(grew.get(bucket, 0.0), 6) if bucket else None}


def ratchet(series, rise=RATCHET_RISE):
    """The daily ratchet: the ratio() of today when today is `rise` times the median or more (a 20 percent rise files),
    else None."""
    r = ratio(series)
    return r if r and r["ratio"] >= rise else None


def text(r):
    """The verb's text: the all-in dollars per landed lane, the bucket split and the days covered; an unpriced model is
    named and gets no dollar figure."""
    money = lambda x: "n/a" if x is None else f"${x:.4f}" if x < 1 else f"${x:.2f}"  # noqa: E731
    out = [f"All-in USD per landed lane, last {r['days']:g} day(s): {money(r['usd_per_landed'])} "
           f"({r['landed']} lane(s) landed; total {money(r['total_usd'])} over {r['messages']} replies, "
           f"prices {r['prices']['date']})"]
    if r["unpriced"]:
        out.append(f"Refused: no price for {', '.join(r['unpriced'])}; no dollar figure is printed for a model with no price")
    elif not r["messages"]:
        out.append("Unavailable: no usage recorded for the requested window")
    else:
        out.append("Buckets: " + ", ".join(f"{b} {money(v)}" for b, v in r["buckets"].items()))
    out.append("Days covered: " + (", ".join(r["covered_days"]) or "none"))
    return "\n".join(out)


def as_json(r):
    return json.dumps(r, indent=2, sort_keys=True)
