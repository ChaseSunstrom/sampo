"""The commits of a lane with their diffs, from a machine to its hub (T-10618), so that a change's page shows what changed.

The agent's hook looks at the tips of the lanes in the report it just posted. When a lane's tip moved, it sends the new commits:
the subject and the unified diff, redacted and cut. Code is more than the titles a report holds, so it goes to a hub only
once the machine's owner said so in factory-share.json: {"diffs": true}.
A project marked sensitive has no lane in a report, so nothing of it is sent. The hub takes a commit only for a lane that the
machine reported, and records it as the lane.commit event the pages read. Stdlib only."""
import datetime
import json
import logging
import os
import re
import tempfile
import time

from sampo.factory import events
from sampo.factory import store as st
from sampo.factory import targets
from sampo.factory.livemap import DIFF_CAP, NOTE_CAP, NOTE_KINDS, NOTE_RESULTS, NOTES_KEPT
from sampo.factory.report import shown_text

log = logging.getLogger("sampo.factory.commits")
PATH = "/api/v1/machines/{id}/commits"
NOTES_PATH = "/api/v1/machines/{id}/notes"
ANONYMOUS = {("POST", PATH), ("POST", NOTES_PATH)}  # a machine's token, which the member authenticator can't read: _sender checks it
PER_HOUR = 60  # commits one machine may record in an hour: each holds up to 64 KiB for 30 days
NOTES_PER_HOUR = 600  # and notes, of at most NOTE_CAP characters
NOTE_KEYS = ("note", "text", "result")  # one note as it is sent
SUBJECT_MAX = 300
_SHA = re.compile(r"[0-9a-f]{40}")


# ---- the hub ----

def _error(status, code, message):
    return status, {"error": {"code": code, "message": message}}


def _sender(ctx, params):
    """(the machine whose live token the request carries, None), or (None, the refusal)."""
    from sampo.factory import machines
    try:
        actor = machines.Machines(ctx.store).authenticate(machines._secret(ctx.bearer))
    except machines.Denied:
        return None, _error(401, "unauthorized", "a machine token is required")
    if actor.machine_id != params["id"]:
        return None, _error(403, "forbidden", "a machine sends its own commits only")
    return actor, None


def _over(db, actor, kind, most):
    """Whether this machine recorded `most` events of the kind in the last hour."""
    hour_ago = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)).strftime(st.TIME_FORMAT)
    return db.execute("SELECT COUNT(*) FROM (SELECT at, type FROM events WHERE org_id = ? AND machine = ? ORDER BY seq DESC LIMIT 2000) "
                      "WHERE type = ? AND at > ?", (actor.org_id, actor.machine_id, kind, hour_ago)).fetchone()[0] >= most


def _take_notes(ctx, params, body):
    """POST NOTES_PATH {lane, notes: [{note, text, result}]}, with the machine's token: what the tests, the evidence and the reviews
    said of a lane it reported. A note told again with another result takes the place of the first."""
    from sampo.factory import machines
    actor, refused = _sender(ctx, params)
    if refused:
        return refused
    body = body if isinstance(body, dict) else {}
    lane, notes = body.get("lane"), body.get("notes")
    if not isinstance(notes, list) or not 0 < len(notes) <= NOTES_KEPT or not all(
            isinstance(n, dict) and n.get("note") in NOTE_KINDS and n.get("result") in NOTE_RESULTS and isinstance(n.get("text"), str) and n["text"].strip() for n in notes):
        return _error(400, "invalid", "notes must be 1 to %d of {note: %s, text, result: %s}" % (NOTES_KEPT, "|".join(NOTE_KINDS), "|".join(NOTE_RESULTS)))
    row = ctx.store.query("SELECT report FROM machines WHERE id = ?", (actor.machine_id,))
    if not isinstance(lane, str) or lane not in {r["task"] for r in machines._stored_report(row[0][0]).get("lanes") or ()}:
        return _error(404, "not_found", "this machine's last report has no such lane")
    with ctx.store.tx() as db:
        if _over(db, actor, "lane.note", NOTES_PER_HOUR):
            return _error(429, "rate_limited", "this machine recorded %d notes in the last hour" % NOTES_PER_HOUR)
        for n in notes:
            ctx.emit("lane.note", {"lane": lane, "note": n["note"], "text": shown_text(n["text"]).strip()[:NOTE_CAP], "result": n["result"],
                                   "machine": actor.machine_id}, org_id=actor.org_id)
    return 200, {"ok": True}


def _take(ctx, params, body):
    """POST PATH {lane, sha, subject, diff}, with the machine's token: one commit of a lane it reported."""
    from sampo.factory import machines
    actor, refused = _sender(ctx, params)
    if refused:
        return refused
    body = body if isinstance(body, dict) else {}
    lane, sha, subject, diff = (body.get(k) for k in ("lane", "sha", "subject", "diff"))
    if not (isinstance(sha, str) and _SHA.fullmatch(sha) and isinstance(subject, str) and isinstance(diff, str)):
        return _error(400, "invalid", "a commit needs a full sha, a subject and a diff")
    row = ctx.store.query("SELECT report FROM machines WHERE id = ?", (actor.machine_id,))
    if not isinstance(lane, str) or lane not in {r["task"] for r in machines._stored_report(row[0][0]).get("lanes") or ()}:
        return _error(404, "not_found", "this machine's last report has no such lane")
    data = {"lane": lane, "sha": sha, "subject": shown_text(subject)[:SUBJECT_MAX], "diff": diff[:DIFF_CAP + 1], "machine": actor.machine_id}
    while len(json.dumps(data, sort_keys=True)) > events.MAX_EVENT_BYTES:  # an event is ASCII: other scripts take six bytes a character
        data["diff"] = data["diff"][:len(data["diff"]) * 3 // 4]
    with ctx.store.tx() as db:
        if _over(db, actor, "lane.commit", PER_HOUR):
            return _error(429, "rate_limited", "this machine recorded %d commits in the last hour" % PER_HOUR)
        ctx.emit("lane.commit", data, org_id=actor.org_id)
    return 200, {"ok": True}


def _budget(store, params, bearer):
    from sampo.factory import machines
    return machines._report_budget(store, params, bearer)


_take.limit_key = _take_notes.limit_key = _budget


def routes():
    return [("POST", PATH, None, _take), ("POST", NOTES_PATH, None, _take_notes)]


# ---- the machine ----

SHARE_NAME = "factory-share.json"
SENT_NAME = "factory-commits.json"  # {project/task: the tip whose commits were sent}
PER_TICK = 8
GIT_SECONDS = 20


def _state(name):
    from sampo import core
    return os.path.join(core.state_dir(), name)


def shares():
    """Whether this machine sends its diffs to its hub: only when its owner said so. An address on this machine says nothing: it
    may be a tunnel, or a hub that serves others through a proxy."""
    said = targets._owner_list(_state(SHARE_NAME), "what this machine sends its hub").get("diffs", False)
    if not isinstance(said, bool):
        raise ValueError('%s must be {"diffs": true} or {"diffs": false}' % _state(SHARE_NAME))
    return said


def _load():
    try:
        with open(_state(SENT_NAME), encoding="utf-8") as f:
            got = json.load(f)
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in got.items() if isinstance(v, str)} if isinstance(got, dict) else {}


def _save(sent):
    path = _state(SENT_NAME)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=SENT_NAME + ".")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(sent, f)
    os.replace(tmp, path)


def _git(root, *args):
    """The output of a git command in root, or None when it fails."""
    from sampo import core
    return core._git(root, *args, timeout=GIT_SECONDS, fail=None, fresh=True)


def _new_commits(root, was, head):
    """[(sha, subject)] from `was` to `head`, oldest first: the newest PER_TICK, since a lane rebased onto the trunk brings the trunk's
    commits with it. Merges are left out: what a lane took in that way is not its own change."""
    out = _git(root, "log", "--no-merges", "--first-parent", "--reverse", "-n", str(PER_TICK), "--format=%H%x1f%s", "%s..%s" % (was, head))
    return [tuple(line.split("\x1f", 1)) for line in (out or "").splitlines() if "\x1f" in line]


def _diff(root, sha):
    from sampo import core
    out = _git(root, "show", "--no-ext-diff", "--no-textconv", "--no-color", "--format=", "--patch", sha)
    return None if out is None else core.redact(out[:DIFF_CAP * 2])[:DIFF_CAP + 1]


def agent_tick(client, snapshot):
    """Send the commits of the lanes whose tip moved since the last tick. A lane seen for the first time is only noted: its tip may
    be the trunk's. What the hub refuses for good is not sent again; what it did not get waits for the next tick. Never raises."""
    lanes = snapshot.get("lanes") if isinstance(snapshot, dict) else None
    mid = snapshot.get("machine_id") if isinstance(snapshot, dict) else None
    try:
        if not lanes or not isinstance(mid, str) or not shares():
            return
        rows = [r for r in lanes if isinstance(r, dict)]
        _send(client, mid, rows, _load())
        try:
            _send_notes(client, mid, rows)
        except Exception as e:  # noqa: BLE001 - a brief or ledger that won't read costs its notes, never the agent's tick
            log.warning("factory commits: the notes of the lanes were not sent: %s", e)
    except (OSError, ValueError) as e:
        log.warning("factory commits: %s", e)


def _send(client, mid, lanes, sent):
    from sampo import core
    heads = {"%s/%s" % (r.get("project"), r.get("task")): r for r in lanes if isinstance(r.get("head"), str) and _SHA.fullmatch(r["head"])}
    moved = [k for k, r in heads.items() if k in sent and sent[k] != r["head"]]
    now = {k: sent.get(k, r["head"]) for k, r in heads.items()}  # a lane that is gone is forgotten
    if moved:
        roots, left, began = {p.slug: p.root for p, meta in core.all_projects() if not meta.get("sensitive")}, PER_TICK, time.monotonic()
        for key in moved:
            row = heads[key]
            root = roots.get(row.get("project"))
            for sha, subject in _new_commits(root, sent[key], row["head"]) if root else ():
                if left <= 0 or time.monotonic() - began > GIT_SECONDS:
                    break
                diff = _diff(root, sha)
                if diff is not None and not _post(client, mid, {"lane": row["task"], "sha": sha, "subject": core.redact(subject)[:SUBJECT_MAX], "diff": diff}):
                    break
                left, now[key] = left - 1, sha
            else:
                now[key] = row["head"]
    if now != sent:
        _save(now)


NOTES_NAME = "factory-notes.json"  # {project/task: {"mark", "sent": [[note, text, result]], "held": {an open finding's text: when it was told}}}
NOTES_EVERY = 600  # seconds after which an unchanged brief is read again: a finding stands in the ledger before the brief changes


def _notes_of(p, b):
    """[[note, text, result]] of a lane's brief, oldest first: each recorded check and review, then the review findings still open."""
    from sampo import core, lanes
    out = []
    for line in b.evidence():
        lens, step = core._AUDIT_RE.match(line), core._EV_RE.match(line)
        if lens:
            out.append(["evidence", "%s review: %s" % (lens.group(1), line[lens.end():].strip(" `")), "pass"])
        elif step:
            said = line[step.end():].strip()
            out.append(["test", "%s %s: %s" % ("criterion" if step.group(1) == "ac" else "step", step.group(2), said), "fail" if "\u2192 \u2717" in said else "pass"])
    out += [["finding", "%s: %s" % (f.get("lens") or "review", f["text"]), "open"] for f in lanes.fixes_for(p, b)["findings"] if isinstance(f.get("text"), str)]
    cut = [[kind, shown_text(core.redact(text)).strip()[:NOTE_CAP], result] for kind, text, result in out]
    return list({(kind, text): [kind, text, result] for kind, text, result in cut if text}.values())[-NOTES_KEPT:]


def _settled(b, held):
    """The findings of `held` ({text: when it was told}) that their reviewer has passed since: a review of that lens is on record after
    it was told. A builder's return takes a finding off the open list whether or not it was fixed, so that alone says nothing."""
    from sampo import core
    passed = {}
    for lens, at, _ in b.audits():
        when = core.parse_ts(at)
        if when is not None:
            passed[lens] = max(passed.get(lens, 0), when.timestamp())
    return [text for text, at in held.items() if passed.get(text.partition(":")[0], 0) > at]


def _send_notes(client, mid, lanes):
    """Send what is new in each lane's brief since the last tick: its evidence and findings (T-10618). A finding stays open until its
    reviewer passed the lane (_settled); then it is told once more, as passed. A brief that did not change is read every NOTES_EVERY."""
    from sampo import core
    try:
        with open(_state(NOTES_NAME), encoding="utf-8") as f:
            was = json.load(f)
    except (OSError, ValueError):
        was = {}
    was = was if isinstance(was, dict) else {}
    projects, now = {p.slug: p for p, meta in core.all_projects() if not meta.get("sensitive")}, {}
    began = time.monotonic()
    for r in lanes:
        key, p = "%s/%s" % (r.get("project"), r.get("task")), projects.get(r.get("project"))
        old = was.get(key) if isinstance(was.get(key), dict) else {}
        now[key] = old
        if p is None or not isinstance(r.get("task"), str) or time.monotonic() - began >= GIT_SECONDS:
            continue
        path = core._task_paths(p).get(r["task"])
        try:
            mark = [os.stat(path).st_mtime_ns, int(time.time() // NOTES_EVERY)]  # before the read: what changes meanwhile is read next time
        except (OSError, TypeError):
            continue
        b = core.find_brief(p, r["task"]) if old.get("mark") != mark else None
        if b is None:
            continue
        rows, sent = _notes_of(p, b), [n for n in old.get("sent") or [] if isinstance(n, list) and len(n) == 3]
        held = {t: at for t, at in (old.get("held") or {}).items() if isinstance(at, (int, float))} if isinstance(old.get("held"), dict) else {}
        found = {text for kind, text, _ in rows if kind == "finding"}
        fixed = [text for text in _settled(b, held) if text not in found]
        new = ([n for n in rows if n not in sent] + [["finding", text, "pass"] for text in fixed])[-NOTES_KEPT:]
        if not new or _post(client, mid, {"lane": r["task"], "notes": [dict(zip(NOTE_KEYS, n)) for n in new]}, NOTES_PATH):
            held = {t: at for t, at in held.items() if t not in fixed}
            now[key] = {"mark": mark, "sent": rows, "held": {**held, **{t: held.get(t, time.time()) for t in found}}}
    if now != was:
        core.write_atomic(_state(NOTES_NAME), json.dumps(now))


def _post(client, mid, body, path=PATH):
    """False when it should be sent again: no answer, or one that is about now (401, 408, 429, a failing hub)."""
    try:
        client.post(path.replace("{id}", mid), body)
    except (OSError, ValueError) as e:
        status = getattr(e, "status", None)
        return isinstance(status, int) and 400 <= status < 500 and status not in (401, 408, 429)
    return True
