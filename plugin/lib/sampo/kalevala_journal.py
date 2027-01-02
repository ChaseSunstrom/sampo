"""Lightweight progress records for a depth run. Full trial scores remain in the stack journal."""
import json
import os
import re

from sampo import core as c


def path(p):
    # Keep the compact hook's empty path free of stack, model and budget imports.
    return os.path.join(p.dir, "research", "genesis", "kalevala", "depth.jsonl")


def rows(p):
    try:
        with open(path(p), encoding="utf-8", errors="replace") as f:
            for line in f:
                if not line.endswith("\n"):
                    continue
                try:
                    r = json.loads(line)
                except (ValueError, RecursionError):
                    continue
                if isinstance(r, dict) and (r.get("kind") == "compact" or _tick(r)):
                    yield r
    except FileNotFoundError:
        return


def _tick(r):
    return all(type(r.get(key)) is int and r[key] > 0 for key in ("level", "round"))


def resume_point(p):
    """Newest completed round per level, independent of the calling session or manifest."""
    last = {}
    for r in rows(p):
        if _tick(r):
            last[r["level"]] = max(last.get(r["level"], 0), r["round"])
    return last


def append(p, row):
    """Refuse repeats and old rounds. Record short summaries only, with no scenario contents."""
    if not _tick(row):
        raise ValueError("a depth tick needs a positive level and round")
    with c.lock(p.dir):
        if resume_point(p).get(row["level"], 0) >= row["round"]:
            return False
        os.makedirs(os.path.dirname(path(p)), exist_ok=True)
        record = {"at": c.now(), "session": c.session_id(), **row}
        c.append_line(path(p), json.dumps(c.redact_obj(record)), nofollow=True)
    return True


def mark_compaction(p, sid):
    if os.path.isfile(path(p)):
        record = {"kind": "compact", "session": sid, "at": c.now()}
        c.append_line(path(p), json.dumps(c.redact_obj(record)), nofollow=True)


def _progress(p, depth):
    sessions, compact, rnd = set(), 0, 0
    latest = {}
    for row in rows(p):
        if row.get("kind") == "compact":
            compact += 1
        else:
            level = row["level"]
            if depth and (level > depth or row["round"] > 2**53 - 1):
                continue
            if depth and row["round"] > latest.get(level, {}).get("round", 0):
                latest[level] = row
            rnd = max(rnd, row["round"])
            if isinstance(row.get("session"), str) and row["session"]:
                sessions.add(row["session"])
    return {"sessions": len(sessions), "compactions": compact, "rounds": rnd}, latest


def across(p):
    return _progress(p, 0)[0]


def _charge(n):
    return n if type(n) in (int, float) and 0 <= n <= 2**53 - 1 else None


def export_levels(p, levels):
    """Enrich the page's stack at depth 3+ in one pass. A newer stack tick wins after an interrupted summary write."""
    from sampo.kalevala_levels import NOT_ENOUGH_SIGNAL
    across_run, latest = _progress(p, len(levels))
    for target in levels:
        k = target["level"]
        tick = latest.get(k)
        if tick and tick["round"] >= (target["round"] or 0):
            choice = tick.get("chosen")
            if not isinstance(choice, str) or not (k == 1 and choice == "tower round" or re.fullmatch("[0-9a-f]{12}", choice)):
                choice = NOT_ENOUGH_SIGNAL
            target.update(round=tick["round"], chosen=choice, spend=_charge(tick.get("spent")),
                          budget=_charge(tick.get("budget")))
        elif not target["chosen"]:
            target["chosen"] = NOT_ENOUGH_SIGNAL
    return across_run


def lines(p):
    from sampo import kalevala, levelcache
    depth = kalevala.load(p).get("depth", 2)
    last = {r["level"]: r for r in rows(p) if _tick(r)}
    base = kalevala.share(p)
    out = []
    for i in range(1, depth + 1):
        row = last.get(i, {})
        choice = c.fit(c.plain(row.get("chosen") or "not enough signal"), 60)
        budget = row.get("budget", levelcache.budget(i - 1, base))
        out.append(f"level {i}: round {row.get('round', 0)}, {choice}, spent ${row.get('spent', 0):.2f} of ${budget:.2f}")
    return out


def note(p):
    """Only numbers from the run reach SessionStart. Never quote the journal's free text."""
    if not os.path.isfile(path(p)):
        return ""
    from sampo import kalevala, levelcache
    m = kalevala.load(p)
    depth = m.get("depth", 2)
    if depth < 3 or m.get("halted"):
        return ""
    from sampo import rune
    if rune.retired_off():  # T-15593: switched off: no tick comes, so none is announced
        return ""
    last = resume_point(p)
    rnd = last.get(1, 0)
    due = []
    for i in range(2, depth + 1):
        period = levelcache.EVERY ** (i - 1)
        tick = max(period, rnd // period * period)
        if last.get(i, 0) >= tick:
            tick += period
        due.append((tick, i))
    rnd, i = min(due)
    return f"Kalevala next stack tick is level {i} at round {rnd}. See sampo kalevala status."
