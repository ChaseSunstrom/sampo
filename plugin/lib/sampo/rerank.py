"""T-12182: the standing compound-value ranking. A new task is scored at capture (a compound score 1-5 and a flag: ok, dup,
stale, noise or umbrella) by one cheap-model call (claude-haiku-5-5 through models.complete). Once a day the hourly tick
runs a pass over the open backlog, the 2026-12-09 one-off's design made standing: export the open briefs, score them in
chunks, then a final pass that pins the oldest urgent tasks to the top score and drops flagged dups, stale and noise
tasks nobody asked for, each with its reason on its log. core.order_queue reads the score: it orders within the
existing tiers (active, the pipeline's own, urgent, the user's asks, concerns), ahead of age and type; an unscored
task reads as 3, so a repo with no scores queues exactly as before.

The scorer skips sensitive repos and FOREMAN_NO_NET. Without a key the configured CLI can still score.
Three matching failed passes pause automatic ranking until a deliberate resume. State: the project's rerank.json (last pass, counts, drops with reasons); each
score sits on its brief as compound_score, compound_flag, compound_tag, compound_why and compound_at."""
import json
import os
import re
import time

from sampo import core as c

MODEL = "claude-haiku-5-5"  # the cheap tier: one short judgement per task
CHUNK = 120  # first batch size
SMALLER = {CHUNK: 24, 24: 12, 12: 12}
MAX_CHUNKS = 48  # a pass scores at most this many chunks: the least recently scored first
CALL_S = 60  # seconds per chunk call
CAPTURE_S = 15  # the one call at capture: a slow model leaves the task unscored, never the capture late
GAP_S = 86400  # one scheduled pass a day
TOP_N = 20  # urgent tasks pinned to the top score, oldest first
DROP_MAX = 25  # dups, stale and noise dropped per pass at most; the rest wait for the next pass
FLAGS = ("ok", "dup", "stale", "noise", "umbrella")
DROP_FLAGS = ("dup", "stale", "noise")
DROPPABLE = ("captured", "planned", "deferred")  # never a running, blocked or done task
NEUTRAL = c.COMPOUND_NEUTRAL  # the score an unscored task reads as in the queue
TOP_SCORE = 5
DROPS_KEPT = 200  # the state keeps this many drops with their reasons

SCORING = """You score Sampo tasks for compound value: which work, done now, makes all later work land faster, cheaper,
at higher quality and with less lead involvement.
For EVERY task line (one JSON object per line) output one object in a single JSON array:
{"id": ..., "score": 1-5, "flag": ..., "tag": ..., "why": ...}
- score: 5 unblocks or multiplies the pipeline itself (landing throughput, test speed and reliability, trunk staying green,
  cost per landed task, builder first-try success, autonomy and self-repair, measuring whether fixes worked).
  4 a strong improvement to one of those, or a user-visible product the user asked for recently and nearly done.
  3 useful, contained improvement. 2 minor or nice to have. 1 cosmetic, speculative or very narrow.
- flag: ok; dup (the same as another task in this list: name it in why); stale (about a state that is likely gone: a dated
  red, a one-off exception, an old alarm, a promise from a closed conversation); noise (machine-filed signal with no
  actionable fix); umbrella (a batch whose parts are filed elsewhere).
- tag: one word: land, tests, cost, quality, autonomy, guard, ui, jarvis, docs, cards, research, security, perf, other.
- why: at most 12 words.
Judge from the title and request only. Be decisive: most tasks are 1-3. Output only the JSON array."""


def _net(p):
    """A cloud model may read a task only where the project allows it (not sensitive, no FOREMAN_NO_NET)."""
    return not os.environ.get("FOREMAN_NO_NET") and not c.read_meta(p).get("sensitive")


def _row(b):
    req = re.sub(r"\s+", " ", re.sub(r"^> ?", "", b.section("Raw request") or "", flags=re.M)).strip()
    return {"id": b.id, "type": b.type, "tier": b.tier, "status": b.status, "priority": b.priority,
            "created": str(b.meta.get("created") or "")[:10], "title": c.plain(b.title)[:220], "request": req[:300]}


def _clean(r):
    """One model row checked: a score 1-5, a known flag, a short tag and why. None when the score is not usable."""
    score = r.get("score")
    if isinstance(score, str) and re.fullmatch("[1-5]", score.strip()):
        score = int(score)
    if type(score) is not int or not 1 <= score <= TOP_SCORE:
        return None
    flag = str(r.get("flag") or "ok").strip().lower()
    tag = re.sub(r"[^a-z]", "", str(r.get("tag") or "").lower())[:12] or "other"
    reason = r.get("why")
    why = re.sub(r"[#\[\]]", "", " ".join(reason.split()))[:120].strip() if isinstance(reason, str) else ""
    if why.lower() in ("true", "false"):  # and a bare true or false as a bool
        why = ""
    if flag in DROP_FLAGS and not why:
        return None
    return {"score": score, "flag": flag if flag in FLAGS else "ok", "tag": tag, "why": why}


def parse_scores(text, ids):
    """{id: {score, flag, tag, why}} for the ids asked, read from the model's JSON array; anything else is left out."""
    i = (text or "").find("[")
    if i < 0:
        return {}
    try:
        rows, _ = json.JSONDecoder().raw_decode(text[i:])
    except ValueError:
        return {}
    out, seen = {}, set()
    for r in rows if isinstance(rows, list) else []:
        tid = r.get("id") if isinstance(r, dict) else None
        if not isinstance(tid, str) or tid not in ids:
            continue
        if tid in seen:  # repeated judgments cannot authorize a drop, regardless of order
            out.pop(tid, None)
            continue
        seen.add(tid)
        if got := _clean(r):
            out[tid] = got
    return out


def default_scorer(timeout):
    """The cloud Haiku scorer: fn(rows) -> {id: score dict}. Its API call falls back to the claude CLI's Haiku when the key
    is missing or refused (T-13180); None when there is neither a key nor a claude CLI."""
    from sampo import models
    prof = models.cloud_fallback_profile(MODEL)
    if prof is None:
        return None

    def run(rows):
        msgs = [{"role": "user", "content": SCORING + "\n\nTasks, one JSON object per line:\n"
                 + "\n".join(json.dumps(r) for r in rows)}]
        r = models.complete(prof, msgs, max_tokens=8000, timeout=timeout, purpose="structured")
        return parse_scores(r.get("text", ""), {row["id"] for row in rows})
    return run


def _snapshot(b):
    return b.path, c.brief_revision(b.path), _row(b)


def apply_scores(p, got, today, expected):
    """Return the exact post-write versions, only for still-current requests from this call."""
    written = {}
    if not got:
        return written
    with c.lock(p.dir):
        # Each atomic write changes the tasks directory. Resolve the paths before the first write.
        current = {tid: c.find_brief(p, tid) for tid in got if tid in expected}
        for tid, s in got.items():
            prior = expected.get(tid)
            if not prior or not prior[1]:
                continue
            b = current[tid]
            if b is None or b.status not in c.OPEN or _snapshot(b) != prior:
                continue
            b.meta.update(compound_score=s["score"], compound_flag=s["flag"], compound_tag=s["tag"],
                          compound_why=s["why"], compound_at=today)
            c.save_brief(p, b, touch=False)
            written[tid] = {b.path: c.brief_revision(b.path)}
    if written:
        c.regen_views(p, mirror=False)
    return written


def score_capture(p, tid, scorer=None):
    """T-12182: the new task's compound score, one model call. None when the project is sensitive, offline, has no
    key, or the call fails: the task then waits for the next pass."""
    if scorer is None and os.environ.get("FOREMAN_AUTO_RANK") in ("off", "daily"):
        return None
    if not _net(p):
        return None
    scorer = scorer or default_scorer(CAPTURE_S)
    if scorer is None:
        return None
    b = c.find_brief(p, tid)
    if b is None or b.status not in c.OPEN:
        return None
    prior = _snapshot(b)
    try:
        got = scorer([dict(prior[2])]).get(tid)
    except Exception:  # noqa: BLE001: a model failure never costs the capture
        return None
    if got and apply_scores(p, {tid: got}, time.strftime("%Y-%m-%d"), {tid: prior}):
        return got
    return None


def _protected(b):
    """The tasks a pass never drops: the user's own asks, urgent ones, anything running or held by a builder."""
    from sampo import backlog
    return (b.status not in DROPPABLE or bool(b.meta.get("builder")) or b.meta.get("source") in backlog.USER_SOURCES
            or c.is_asked(b) or backlog.protected(b))


def _drop(p, b, flag, why, expected):
    from sampo import cli
    reason = f"compound re-rank: {flag}: {why or 'no reason given'}"

    def change(x):
        x.meta["status"] = "dropped"
        x.append_log(f"dropped by the compound re-rank ({flag}): {why or 'no reason given'}")
    saved, _ = cli.mutate(p, b.id, change, "task_dropped", {"reason": reason, "by": "rerank"}, expected=expected)
    return saved is not None


def final_pass(p, today, written):
    """The last step of a pass: pin the TOP_N oldest urgent tasks to the top score, then drop up to DROP_MAX flagged
    dups, stale and noise tasks, lowest score first. Returns {pinned, dropped: [{id, flag, why}]}."""
    briefs = c.load_briefs(p)
    open_ = [b for b in briefs if b.status in c.OPEN]
    urgent = sorted((b for b in open_ if b.priority == "urgent"), key=lambda b: str(b.meta.get("created") or ""))
    pin = [b for b in urgent[:TOP_N] if c.compound_score(b) != TOP_SCORE]
    if pin:
        pinned = []
        with c.lock(p.dir):
            for b in [c.find_brief(p, candidate.id) for candidate in pin]:
                if not b or b.status not in c.OPEN or b.priority != "urgent" or c.compound_score(b) == TOP_SCORE:
                    continue
                pinned.append(b)
                b.meta.update(compound_score=TOP_SCORE, compound_flag="ok", compound_tag=b.meta.get("compound_tag") or "other",
                              compound_why="urgent: kept at the top", compound_at=today)
                c.save_brief(p, b, touch=False)
        pin = pinned
        if pin:
            c.regen_views(p, mirror=False)
    cands = sorted((b for b in open_ if b.id in written and b.meta.get("compound_flag") in DROP_FLAGS and not _protected(b)),
                   key=lambda b: (c.compound_score(b) or NEUTRAL, b.id))[:DROP_MAX]
    dropped = []
    for b in cands:
        flag, why = b.meta.get("compound_flag"), str(b.meta.get("compound_why") or "")
        if _drop(p, b, flag, why, written[b.id]):
            dropped.append({"id": b.id, "flag": flag, "why": why})
    return {"pinned": [b.id for b in pin], "dropped": dropped}


def _state(p):
    try:
        with open(os.path.join(p.dir, "rerank.json"), encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _failure(error):
    text = str(error).lower()
    if isinstance(error, TimeoutError) or "timed out" in text or "timeout" in text:
        return "timeout"
    status = getattr(error, "status", None)
    return type(error).__name__ + (f"-{status}" if type(status) is int else "")


def _policy(st):
    size = st.get("next_chunk")
    if type(size) is not int or size not in SMALLER:
        size = CHUNK
    count = st.get("streak")
    if type(count) is int and count >= 0:
        return size, st.get("failure"), count
    # Older state has the first timeout, without a counter. Avoid repeating its full-size call.
    if st.get("last_scored") == 0 and _failure(st.get("errors")) == "timeout":
        return SMALLER[CHUNK], "timeout", 1
    return size, "", 0


def rescore(p, scorer, now=None):
    """One pass: score the open backlog in chunks (least recently scored first, at most MAX_CHUNKS), then the final pass.
    A failed chunk ends the scoring and is kept in the state's errors; the rows scored so far stand."""
    now = time.time() if now is None else now
    today = time.strftime("%Y-%m-%d", time.localtime(now))
    open_ = [b for b in c.load_briefs(p) if b.status in c.OPEN]
    todo = sorted(open_, key=lambda b: (c.compound_score(b) is not None, str(b.meta.get("compound_at") or ""), b.id))
    st = _state(p)
    size, previous, streak = _policy(st)
    todo = todo[:size * MAX_CHUNKS]
    got, errors, expected = {}, [], {}
    failure = ""
    calls = 0
    for i in range(0, len(todo), size):
        try:
            batch = {b.id: _snapshot(b) for b in todo[i:i + size]}
            calls += 1
            answers = scorer([dict(prior[2]) for prior in batch.values()])
            valid = {k: v for k, v in answers.items() if k in batch}
            if not valid:
                failure = "no scores"
                errors.append("no requested task received a score")
                break
            got.update(valid)
            expected.update(batch)
        except Exception as e:  # noqa: BLE001: a failed chunk ends the scoring; the pass still finishes what it has
            failure = _failure(e)
            errors.append(c.fit(c.plain(c.redact(str(e))), 120))
            break
    with c.views_later(p):
        written = apply_scores(p, got, today, expected)
        scored = len(written)
        fin = final_pass(p, today, written)
    # T-13180: a pass with open tasks that scores none (every chunk failed, or none came back) is a concern, not a quiet 0
    concern = ""
    if open_ and not scored:
        why = errors[-1] if errors else "no chunk came back with a score"
        concern = c.fit(f"the pass scored 0 of {len(open_)} open tasks: {why}", 300)
    elif failure:
        concern = f"partial pass scored {scored} of {len(open_)} open tasks before {failure}"
    streak = (streak + 1 if previous == failure else 1) if failure else 0
    next_size = SMALLER[size] if failure in ("timeout", "no scores") else size
    if streak >= 3:
        concern = (f"ranking paused after {streak} consecutive {failure} failures. "
                   "Review the scorer before sampo night --resume-ranking. " + concern)
    health = dict(failure=failure, streak=streak, chunk=size, next_chunk=next_size, calls=calls)
    st.update(health)
    st.update(last_pass=now, last_scored=scored, last_tasks=len(open_), last_pinned=fin["pinned"], errors=errors,
              concern=concern)
    st["drops"] = (st.get("drops") or [])[-DROPS_KEPT:] + [dict(d, at=today) for d in fin["dropped"]]
    c.write_atomic(os.path.join(p.dir, "rerank.json"), json.dumps(st, indent=1))
    c.log_event(p, "rerank_pass", data={**health, "scored": scored, "open": len(open_), "pinned": len(fin["pinned"]),
                                       "dropped": [d["id"] for d in fin["dropped"]], "errors": errors,
                                       "concern": concern})
    return {**health, "scored": scored, "open": len(open_), "pinned": len(fin["pinned"]), "dropped": fin["dropped"],
            "errors": errors, "concern": concern}


def resume(p):
    """Acknowledge a persistent failure, preserving the smaller batch and the daily interval."""
    import fcntl
    with open(os.path.join(p.dir, "tick.lock"), "a", opener=c.lock_opener) as lease:
        try:
            fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as e:
            raise ValueError("the scheduled tick is running") from e
        st = _state(p)
        if _policy(st)[2] < 3:
            return False
        st.update(streak=0, failure="", concern="")
        c.write_atomic(os.path.join(p.dir, "rerank.json"), json.dumps(st, indent=1))
        c.log_event(p, "rerank_resumed")
    return True


def concern(p):
    """Last failed or incomplete pass to surface in sampo next."""
    return str(_state(p).get("concern") or "")


def tick(p, now=None, scorer=None):
    """The hourly tick's share: one pass a day. None when it is not due or the project is sensitive or offline;
    {"skipped": why} when no model key is set."""
    now = time.time() if now is None else now
    if scorer is None and os.environ.get("FOREMAN_AUTO_RANK") == "off":
        return None
    st = _state(p)
    if not _net(p) or now - float(st.get("last_pass") or 0) < GAP_S:
        return None
    if _policy(st)[2] >= 3:
        return {"skipped": st.get("concern") or "ranking paused"}
    scorer = scorer or default_scorer(CALL_S)
    if scorer is None:
        return {"skipped": "no ANTHROPIC_API_KEY and no claude CLI: the backlog stays as it is"}
    return rescore(p, scorer, now)
