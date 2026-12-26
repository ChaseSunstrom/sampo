"""T-5123. Learn optional audit lenses from recent local findings. Only exam-approved lenses can join a review."""
import os
import re

from sampo import core as c, steward_head as head, steward_labels as labels

# Bound the work on every audit prep, including one in a very large project. Cold history leaves the rules intact.
MAX_TASKS, MAX_AUDITS, MAX_BYTES = 64, 256, 2 << 20
AUDIT = re.compile(rb'"event"\s*:\s*"audit"')
LENSES = tuple(x for x in c.AUDIT_LENSES if x != "self")
MIN_HITS, BAR = 3, .8


def _paths(files):
    return {f for f in files[:80] if isinstance(f, str) and f and len(f) <= 400
            and not os.path.isabs(f) and ".." not in f.split("/")} if isinstance(files, (list, tuple)) else set()


def _text(b, paths):
    # Put the paths first, so a long raw request cannot crowd them out. The diff and review prose stay out.
    return f"tier{b.tier} {b.type} {' '.join(sorted(paths))[:1200]} {labels._full(b)}"


def _history(p, current):
    """One outcome per reviewed task and lens. A clean follow-up cannot erase the original fix."""
    events = c._tail_matches(os.path.join(p.dir, "ledger.jsonl"), MAX_AUDITS, AUDIT, cap=MAX_BYTES)
    tasks, answers = set(), {}
    for e in reversed(events):
        tid, data = e.get("task"), labels._data(e)
        lens = data.get("lens")
        if (e.get("event") != "audit" or c.probe_row(e) or lens not in LENSES or not isinstance(tid, str)
                or tid == current or not isinstance(data.get("result"), str) or not data["result"].strip()):
            continue
        if tid not in tasks and len(tasks) >= MAX_TASKS:
            continue
        tasks.add(tid)
        stamp, hit, files = answers.get((tid, lens), (str(e.get("ts") or ""), False, set()))
        answers[tid, lens] = (stamp, hit or labels._hit(data["result"]), files | _paths(data.get("files")))
    if not answers:
        return
    # Only read those briefs, not the whole archive. Scope is the historical path list on a closed brief.
    index = c._task_paths(p)
    cached = {}
    for (tid, lens), (stamp, hit, files) in reversed(answers.items()):
        if tid not in index:
            continue
        if tid not in cached:
            try:
                old = c.find_brief(p, tid)
            except (ValueError, OSError):
                old = None
            if old and old.id == tid and old.status == "done":
                cached[tid] = old
            else:
                cached[tid] = None
        if old := cached[tid]:
            paths = files or _paths(old.meta.get("scope"))
            yield lens, paths, old.tier, (_text(old, paths), "hit" if hit else "miss", stamp)


def pick(p, brief, files, diff):
    """Return {lens: why} for live recommendations. An omitted lens is the no-finding baseline for this choice."""
    paths = _paths(files)
    if not paths and isinstance(diff, str):
        paths = _paths(re.findall(r"(?m)^diff --git a/.+? b/(.+)$", diff[:MAX_BYTES]))
    if not paths:
        return {}
    rows = {lens: [] for lens in LENSES}
    local = {lens: [] for lens in LENSES}
    for lens, past, tier, row in _history(p, brief.id):
        rows[lens].append(row)
        if tier == brief.tier and paths & past:
            local[lens].append(row[1])
    picks = {}
    for lens, history in rows.items():
        hits = local[lens].count("hit")
        if hits < MIN_HITS:
            continue
        name = "audit-" + lens
        classes = head.HEADS[name]
        choice = head.predict(head.train(history, classes), _text(brief, paths), BAR)
        if not choice or choice["choice"] != "hit":
            continue
        # The decision is whether to add this lens. Skipping it predicts no extra finding. A low-confidence
        # prediction also skips it. Neither the score alone nor a live decision for another lens is permission.
        score = head.evaluate(history, classes, rule="miss", bar=BAR)
        win = score["test"] and score["model"] > score["rule"]
        why = (f"Steward recommends {lens}. It found fixes on {hits} of {len(local[lens])} same-tier tasks "
               f"touching these files. Predicted hit {choice['p']:.0%}, held-out accuracy {score['model']:.0%} "
               f"against {score['rule']:.0%} for skipping the lens ({score['test']} tasks).")
        from sampo import models
        use = "steward-" + name
        if win and models.live(p, use):
            picks[lens] = why
        else:
            models.shadow(p, use, why, "rules", task=brief.id)
    return picks


def run(p, args):
    """Preview a task's scoped files without opening or storing a diff."""
    from sampo import cli
    ids = getattr(args, "title", None) or []
    if len(ids) != 1 or not re.fullmatch(r"T-\d+", ids[0].upper()):
        raise cli.UsageError("sampo steward gate needs one task id")
    b = cli.need_brief(p, ids[0].upper())
    return {"id": b.id, "picks": pick(p, b, b.meta.get("scope"), "")}


def cmd_steward(args):
    from sampo import cli
    data = run(cli.resolve(args), args)
    return cli.out(args, data, "\n".join(data["picks"].values()) or "Keep the standard review lenses.")
