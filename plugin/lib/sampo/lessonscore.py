"""T-8640: the pure part of lesson scoring: the one-shot rate, the verdict on a lesson's gap, the rewrite proposal and
the printed report. recall.lesson_score gathers the views and outcomes and calls these; nothing here reads state."""
import math
from bisect import bisect_left
from collections import defaultdict

from sampo import core as c

LESSON_MIN_VIEWS = 8  # tasks that saw a lesson before its effect is judged; fewer is too few to judge (each arm)
NO_EFFECT_VIEWS = 20  # tasks per arm before a flat gap reads "no effect", not "unclear" (8 views can't show it)
NO_EFFECT_GAP = 0.05  # one-shot rate with the lesson shown minus without, under this is no measurable effect
REWRITE_SHOWN = 5  # the bottom flagged lessons listed with a rewrite-or-retire proposal


def lesson_lines(b):
    """T-14996: a brief's Lessons section as lesson texts (the "- " bullet stripped). A drafted 'none: <why>' placeholder
    (T-7329) says there was no lesson, so no reader shows it in recall, playbooks, the map or a split."""
    out = []
    for x in b.section("Lessons").splitlines():
        text = x.lstrip("- ").strip()
        if text and not text.lower().startswith("none:"):
            out.append(text)
    return out


def _live_tasks(observations, start, changes):
    """Distinct tasks observed in any live interval, even if also observed during retirement."""
    tasks, live = set(), True
    i = bisect_left(observations, (start,))
    for at, active in changes:
        j = bisect_left(observations, (at,), lo=i)
        if live:
            tasks.update(t for _, t in observations[i:j])
        live, i = active, j
    if live:
        tasks.update(t for _, t in observations[i:])
    return tasks


def cohorts(rows, ledger, observations, first, refused):
    """T-15152: for each lesson yield its viewers and the count, one-shot rate and mean refusals of its controls."""
    published, changes = {}, defaultdict(list)
    for i, e in enumerate(ledger):
        kind, ts = e.get("event"), e.get("ts")
        if kind == "task_done" and isinstance(e.get("task"), str) and isinstance(ts, str):
            published[e["task"], ts] = i
        elif kind in ("lesson_retired", "lesson_unretired") and isinstance(e.get("data"), dict):
            lid = e["data"].get("lesson")
            if isinstance(lid, str) and c.parse_ts(ts):
                changes[lid].append(((ts, i), kind == "lesson_unretired"))

    measured, latest, views = [], {}, defaultdict(list)
    for task, at, ids in observations:
        if task in first:
            measured.append((at, task))
            latest[task] = max(at, latest.get(task, at))
            for lid in ids:
                views[lid].append((at, task))
    if changes:
        measured.sort()

    # For uninterrupted lessons only the last opportunity matters for eligibility.
    # Index those dates once so thousands of lessons can share the same control totals.
    dates, passes, refusals = [], [0], [0]
    for task in sorted(latest, key=latest.get):
        dates.append(latest[task])
        passes.append(passes[-1] + first[task])
        refusals.append(refusals[-1] + refused[task])

    for row in rows:
        lid, ts = row["id"], row.get("available") or ""
        start = ts, published.get((lid.partition(".")[0], ts), -1)
        history = sorted(changes.get(lid, ()))
        got = _live_tasks(sorted(views.get(lid, ())), start, history)
        if history:
            other = _live_tasks(measured, start, history) - got
            n, passed, denied = len(other), sum(first[t] for t in other), sum(refused[t] for t in other)
        else:
            i = bisect_left(dates, start)
            n = len(dates) - i - len(got)
            passed = passes[-1] - passes[i] - sum(first[t] for t in got)
            denied = refusals[-1] - refusals[i] - sum(refused[t] for t in got)
        yield row, got, n, round(passed / n, 4) if n else None, round(denied / n, 2) if n else None


def rate(flags):
    """The share of true flags, None for none at all."""
    flags = list(flags)
    return round(sum(1 for x in flags if x) / len(flags), 4) if flags else None


def verdict(with_rate, without_rate, n_with, n_without):
    """"too few" when either arm has under LESSON_MIN_VIEWS tasks (a single control is no baseline) or a rate is missing;
    a flat gap (under NO_EFFECT_GAP) is "no effect" only when both arms reach NO_EFFECT_VIEWS, else "unclear"; a gap the
    binomial noise of both arms can't tell from zero (under two standard errors) is "unclear"; else helps or hurts."""
    if min(n_with, n_without) < LESSON_MIN_VIEWS or with_rate is None or without_rate is None:
        return "too few"
    gap = with_rate - without_rate
    if abs(gap) < NO_EFFECT_GAP:
        return "no effect" if min(n_with, n_without) >= NO_EFFECT_VIEWS else "unclear"
    se = math.sqrt(with_rate * (1 - with_rate) / n_with + without_rate * (1 - without_rate) / n_without)
    if abs(gap) < 2 * se:
        return "unclear"
    return "helps" if gap > 0 else "hurts"


def proposal(x):
    return (f"rewrite or retire: the {x['views']} tasks that saw it closed one-shot "
            f"{x['with']:.0%} of the time, the rest {x['without']:.0%}; reword it to name the cause they "
            "share, or retire it (sampo lessons score --retire-flagged)")


def fmt_rate(x):
    return "—" if x is None else f"{x:.0%}"


def fmt_count(x):
    return "—" if x is None else f"{x:g}"


def render(res, steps):
    lines = [f"Lessons scored: {res['judged']} judged, {len(res['too_few'])} too few to judge. "
             f"Each lesson needs at least {res['min_views']} eligible views and {res['min_views']} controls."]
    if coverage := res.get("coverage"):
        views, count = coverage["eligible_views"], len(res["lessons"])
        if count:
            lines.append(f"{views} eligible {'view' if views == 1 else 'views'} across {coverage['lessons_with_views']} "
                         f"of {count} {'lesson' if count == 1 else 'lessons'}. "
                         f"The most viewed lesson had {coverage['max_eligible_views']}.")
        else:
            lines.append("No lessons to score.")
        total = coverage["tripwires"]
        if total:
            lines.append(f"{coverage['tripwires_without_viewer']} of {total} edit "
                         f"{'tripwire' if total == 1 else 'tripwires'} had no recorded viewing task. "
                         "Only named viewers count.")
        else:
            lines.append("No edit tripwires were found.")
    if res.get("history_skipped"):
        lines.append("Incomplete hook history. Skipping automatic retirement and the weekly record.")
    if res["lessons"]:
        lines.append("One-shot rate with the lesson shown vs without:")
    for x in res["lessons"]:
        gap = "—" if x["gap"] is None else f"{x['gap'] * 100:+.0f} pts"
        rounds = "—" if x["rounds"] is None else f"{x['rounds']:g}"
        lines.append(f"  {x['id']}  with {fmt_rate(x['with'])} ({x['views']} views) · without {fmt_rate(x['without'])} "
                     f"({x['control']} tasks) · gap {gap} · rounds {rounds} · refusals {fmt_count(x['refused_with'])} "
                     f"with vs {fmt_count(x['refused_without'])} without · {x['status']}"
                     f"{' (retired)' if x['retired'] else ''}")
    if res["rewrite"]:
        lines.append("Rewrite or retire (the bottom flagged lessons, no measurable effect):")
        for x in res["rewrite"]:
            lines.append(f"  {x['id']} \"{c.fit(c.plain(x['text']), 120)}\": with {fmt_rate(x['with'])}, without "
                         f"{fmt_rate(x['without'])} over {x['views']} views; recurred in "
                         f"{c.joinmore(x['recurred'], 4) or 'none'} → {x['proposal']}")
    if steps:
        lines.append("Playbook steps (follow rate over the tasks that loaded the book; a candidate is under a fifth "
                     "of at least 20 loads):")
        for x in steps:
            lines.append(f"  {x['playbook']} step {x['step']}: {fmt_rate(x['rate'])} of {x['loads']} loads"
                         + ("  → candidate for a mechanical check or removal" if x["candidate"] else ""))
    return "\n".join(lines)
