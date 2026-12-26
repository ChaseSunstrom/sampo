"""TREE 2.3: the finished children of a big task are joined on its integration branch, and the parent is closed, without a
typed command. Off by default: `sampo big join on` (project meta `big_join`), `sampo big join off`.

The runner calls `tick` on its wakes and `settle` when its queue is empty. Both start one `sampo big join`, a process of its
own, so a review, a check or a gate run never blocks the runner. That process ends in `step`, one pass over one big task,
and `step` only types what a person would: `sampo lane train` for the finished children and `sampo big close` for the
parent, so every hold of those two commands still judges. On top of them it asks itself for a review and a passing check at
each child's tip (in live mode the train holds only a red check, and never asks about the review), acts only while no
builder of this parent works, counts a child as joined only on that child's own record, and never closes over a dropped
child unless a child made later joined for the same criterion.

A refusal is written down (big-join.json in the state folder, and the parent's log) with what it was judged on, and is tried
again only when that changed. A wait (a lock, a capped CPU, a trunk that moved, a red landed merge) is no refusal: it uses up
no try and is asked again after a pause that grows; closes that ran their gates for nothing are counted, told to the owner
once, and then tried only on a quiet trunk. The pause and the switch are read again before every step that acts.
What keeps a parent open stands in its own line (`big_missing` on its brief)."""
import contextlib
import hashlib
import json
import os
import re
import subprocess
import sys
import time

from sampo import core as c

SWITCH = "big_join"
STATE = "big-join.json"
MOVES = "moves"  # beside the task ids in STATE: how many passes changed something, for a runner that only looks on
TICK_S = 60  # the runner looks this often whether a pass is worth a process
IDLE_S = 600  # and starts one this often even when no brief changed: a saved file or a new commit shows in no brief
TRAIN_S, CLOSE_S = 3 * 3600, 4 * 3600  # one train, one close: their own gates have shorter limits
TRUNK_TRIES = 3  # a red close is tried on this many trunk heads, then only when the tree's own work changed
WAIT_S, WAIT_MAX_S = 60, 3600  # the pause after the first wait, doubled at each further one, and its ceiling
LOST_TRIES = 5  # closes that ran their gates and could not land: then the owner is told once, and only a quiet trunk is tried
ASKS = 3  # a review or a check that gave no answer is asked for this often at one commit
LANE_ASKS = 9  # and both together this often for one piece's lane, whatever commits it gets
ANSWERS = ("accepted", "changes", "rounds-spent")  # the pilot outcomes that judged the commit; any other means it could not run
SETTLE_S, LOOK_S, POLL_S = 2 * 3600, 30, 1  # how long an idle runner stays for a pass, looks for new work, and polls
BEAT_S = 600  # its sign of life meanwhile
KID_KEYS = ("lane", "lane_branch", "lane_stop", "lane_stop_tip", "accepted_tip", "reviewed_tip", "returned_tip", "builder_returned",
            "changes_asked", "changes_asked_tree", "check_state", "check_tip", "check_shape", "worker_proc")


def on(p):
    return c.read_meta(p).get(SWITCH) is True


def parents(p, briefs):
    """The open, expanded big tasks this may work on. A GIANT closes on its milestones' merges, not on a train."""
    up = {b.meta.get("parent") for b in briefs if b.meta.get("big_key")}
    return [b for b in briefs if b.id in up and c.is_big(b) and b.tier != "GIANT" and b.status in c.RUNNABLE
            and not b.meta.get("big_closed")]


def _halted(p, auto):
    """Why nothing more may be done now: the pause, a machine that fails every gate, or, for a pass the runner started, the
    switch. Asked before each tree and again right before each review, check, train and close."""
    from sampo import train
    return train.paused_stop(p) or train.machine_stop(p) or ("sampo big join was switched off" if auto and not on(p) else "")


# ---------------------------------------------------------------- what was refused, and on what

def _load(p):
    try:
        with open(os.path.join(p.dir, STATE), encoding="utf-8") as f:
            got = json.load(f)
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(p, state):
    c.write_atomic(os.path.join(p.dir, STATE), json.dumps(state, indent=1, sort_keys=True) + "\n")


def _digest(*facts):
    return hashlib.sha256(json.dumps(facts, sort_keys=True, default=str).encode()).hexdigest()[:16]


def _facts(p, b, kids, tips):
    """All a refusal of this tree can depend on, but for the trunk's own head (`_due` reads that apart): "WORK:BRANCH", the
    branch by itself because a close that is refused late has already brought it up to the trunk (`_same_work`)."""
    from sampo import big
    meta = c.read_meta(p)
    work = _digest([b.section(s) for s in (*big.SECTIONS, "Children")],
                   {k: meta.get(k) for k in ("checks", "affected", "train_mode")},
                   [(k.id, k.status, tips.get(k.id), k.section("Acceptance criteria"), len(k.audits()), len(k.evidence()),
                     {x: k.meta.get(x) for x in KID_KEYS}) for k in kids])
    return f"{work}:{big._ref(p, f'big/{b.id}')}"


def _same_work(p, b, facts):
    """`facts` with the branch as the close left it: what the close itself moved is no news."""
    from sampo import big
    return f"{facts.partition(':')[0]}:{big._ref(p, f'big/{b.id}')}"


def _due(rec, what, facts, head=""):
    old = rec.get(what)
    return (not old or old["facts"] != facts
            or bool(head) and old.get("head") != head and old.get("tries", 1) < TRUNK_TRIES)


def _refused(p, b, rec, what, facts, why, head="", judged=""):
    """A verdict on the tree. `judged`: the facts it was asked on, where the attempt itself moved the branch since."""
    old = rec.get(what) or {}
    rec[what] = {"facts": facts, "head": head, "why": why, "at": c.now(),
                 "tries": old.get("tries", 0) + 1 if old.get("facts") in (facts, judged or facts) else 1}
    _settled(rec)
    if old.get("why") != why:
        _note(p, b, f"{what} refused: {why}", {"stage": what, "why": why})


def _note(p, b, text, data):
    from sampo import cli
    cli.mutate(p, b.id, lambda x: x.append_log(f"big join: {text}"), "big_join", data)


# A wait leaves two things in the record. `pause` ({until, why}) is a date: it lives only until a pass gets past it, whatever
# that pass then ends on, so no old date can wake a runner again. `waits` is the count that lengthens the next pause: it
# lives until something was decided (a full join, a verdict, the close: `_settled`). `lost` counts the closes that waited
# after their gates had run, until one is decided.

def _rest(rec, why, until=0.0):
    """A wait: no try is used up, and the next one comes after a pause twice as long as the last, or at `until`."""
    n = int(rec.get("waits") or 0)
    if not until:
        n = rec["waits"] = n + 1
        until = time.time() + min(WAIT_S * 2 ** min(n - 1, 10), WAIT_MAX_S)
    rec["pause"] = {"until": until, "why": why}
    return _resting(rec)


def _rests(rec):
    return float((rec.get("pause") or {}).get("until") or 0) > time.time()


def _resting(rec):
    x = rec["pause"]
    return (f"{x['why']} (asked {int(rec.get('waits') or 0)} time(s), again after "
            f"{time.strftime('%Y-%m-%d %H:%M:%SZ', time.gmtime(x['until']))})")


def _settled(rec):
    for k in ("pause", "waits", "lost"):
        rec.pop(k, None)


def _quiet_until(p, took):
    """When the trunk will have stood still for `took` seconds, by the last time its head moved here; 0 when it has."""
    from sampo import big
    at = (re.search(r"\{(\d+)\}", big._g(p, "log", "-g", "-1", "--format=%gd", "--date=unix", "HEAD").stdout)
          or re.search(r"(\d+)", big._g(p, "log", "-1", "--format=%ct", "HEAD").stdout))  # no reflog: the commit's own time
    end = float(at[1]) + took if at else 0.0
    return end if end > time.time() else 0.0


def _lost(p, b, rec, took):
    """One more close that ran its gates for nothing. At LOST_TRIES it is said once in the parent's log and once to the owner."""
    lost = rec.setdefault("lost", {"n": 0})
    lost.update(n=lost["n"] + 1, took=round(took))
    if lost["n"] < LOST_TRIES or lost.get("told"):
        return
    lost["told"] = True
    text = (f"{b.id}: {lost['n']} closes ran their gates and could not land, because something changed meanwhile, most likely "
            f"the main line. The next one waits until the main line has been quiet for as long as the last took "
            f"({_span(took)}).")
    _note(p, b, text, {"stage": "lost", "n": lost["n"], "took": lost["took"]})
    from sampo import serve
    with contextlib.suppress(Exception):  # the log line stands; a message that can't be sent never stops the join
        serve._fm(p.root, "decide", text, "--kind", "costly", "--task", b.id, "--why",
                  f"each try costs a full gate run; to land it sooner, hold other landings and run sampo big close {b.id}",
                  timeout=120)
        serve._notify(p, text)


def _span(seconds):
    return f"{round(seconds / 60)} min" if seconds >= 90 else f"{round(seconds)} s"


# ---------------------------------------------------------------- one child

def joined(p, b, kid, main):
    """Whether this child's own work stands on big/<parent>, by its own record: the train's `integrated` stop for this branch,
    at the commit its lane stands on, that commit is on the branch, and no revert there took it back. A sibling's commit that
    names it proves nothing."""
    from sampo import big, train
    tip = big.joined_at(kid, b)
    return bool(tip and train._lane_tip(main, kid, fresh=True) in ("", tip) and _holds(p, b, tip)
                and not big.reverted(p, b, kid, tip))


def _holds(p, b, sha):
    from sampo import big
    name = big._ref(p, f"big/{b.id}")
    return bool(name) and big._g(p, "merge-base", "--is-ancestor", sha, name).returncode == 0


def _wave(p, b, main, briefs=None):
    """big.wave_state with each child's own record as the only proof that it joined. A child whose id merely stands in a
    commit on the branch goes back to where it is: closed without joining, blocked, in its lane, or not built. One whose work
    was reverted there is a problem of its own: no new train brings it back, so none is tried and no review is asked for."""
    from sampo import big, train

    def taken_back(kid):
        tip = train._lane_tip(main, kid, fresh=True) or big.joined_at(kid, b)
        return big.reverted(p, b, kid, tip) if tip else ""
    briefs = c.load_briefs(p) if briefs is None else briefs
    by = {x.id: x for x in briefs}
    st = big.wave_state(p, b, briefs)
    out = {**st, **{k: [] for k in ("landed", "running", "problems", "waiting", "ready", "closed")}}
    for k in ("landed", "running", "problems", "waiting", "ready"):
        for r in st[k]:
            kid = by.get(r["id"]) or big.archived_brief(p, r["id"])
            if kid is None or k == "problems" and kid.status == "blocked":
                out["problems"].append({"reason": "its brief is missing", **r})
            elif kid.status == "blocked":
                out["problems"].append({**r, "reason": "blocked" + (f": {why}" if (why := big._blocked_why(kid)) else "")})
            elif joined(p, b, kid, main):
                out["landed"].append(r)
            elif by_revert := taken_back(kid):
                out["problems"].append({**r, "reverted": True, "reason": f"its work was reverted on big/{b.id} by {by_revert[:9]}: "
                                        f"merge big/{b.id} into its lane and build it again there"})
            elif k != "landed":
                out[k].append(r)
            elif kid.status in c.CLOSED:
                out["closed"].append(r)
            else:
                out["running" if kid.meta.get("lane") else "ready"].append(r)
    out["all_landed"] = bool(out["landed"]) and not any(out[k] for k in ("running", "problems", "waiting", "ready", "closed"))
    return out


def _working(p, kid, tip):
    """(whether a builder or a reviewer may still move this child's lane, why it can't be joined as it stands). In doubt about
    the builder, yes; a lane nobody works in holds back only its own child."""
    from sampo import lanes, pilotsig, serve
    path = str(kid.meta.get("lane") or "")
    if serve._worker_holds(kid):
        return True, "a builder is working on it"
    if pilotsig.held(kid):
        return True, "a review or its fix round is running"
    if not path:
        return True, "a builder was sent for it and has no lane yet"
    if not os.path.isdir(path):
        return False, f"its lane folder is missing ({path}): sampo lane recover {kid.id}"
    if not tip:
        return False, "its lane's branch can't be read"
    if not (tip in {str(kid.meta.get(k) or "") for k in c.TIP_KEYS}
            or lanes._builder_returned(kid) or serve._awaiting_land(kid, path)):
        return True, "its builder has not returned"
    clean = lanes._git(path, "status", "--porcelain", "--untracked-files=no")
    if clean.returncode:
        return False, "git can't read its lane"
    if clean.stdout.strip():
        return False, f"unsaved changes in its lane ({path})"
    head = lanes._git(path, "rev-parse", "HEAD")
    if head.returncode or head.stdout.strip() != tip:
        return False, "its lane folder stands on another commit than its branch"
    return False, ""


def _unfit(p, kid, tip, main, asked, auto):  # trunk-path: reads review_hold to leave an unreviewed piece out; it moves no commit, `lane train` does and holds it again
    """(why this finished child may not be joined, whether something was asked for, whether that went without an answer). A
    missing review and a missing check are each asked for until they answered once at this tip, at most ASKS times: a
    reviewer that could not run, or a check that was cut off, has judged nothing. All commits of one lane together get
    LANE_ASKS. A lane that moved meanwhile is a wait too. What the answer left on the brief is then judged by the same two
    holds."""
    from sampo import lanes, pilotsig, train
    mine, did = asked.setdefault(kid.id, {}), False

    def tries(what):
        at, n = mine.get(what + " tries") or ("", 0)
        return n if at == tip else 0

    lane = f"{kid.meta.get('lane_branch')} {kid.meta.get('lane_cut')}"

    def of_lane():
        at, n = mine.get("lane") or ("", 0)
        return n if at == lane else 0

    def count(what, n):
        mine[what + " tries"], mine["lane"] = [tip, tries(what) + n], [lane, of_lane() + n]

    def ask(what):
        if mine.get(what) == tip or tries(what) >= ASKS or of_lane() >= LANE_ASKS or _halted(p, auto):
            return False
        count(what, 1)
        return True

    def open_end(what, why, asked_now=True):
        """Not answered at this tip: come again after a pause, or say that it was given up. It counts as no move."""
        if of_lane() >= LANE_ASKS:
            why = (f"{why} (reviews and checks asked {LANE_ASKS} times for this lane, and not again by itself: look at it, then "
                   f"sampo lane accept {kid.id})")
        elif tries(what) >= ASKS:
            why = f"{why} (asked {ASKS} times at this commit without an answer)"
        else:
            return why, did, asked_now
        return why, did, False
    why = lanes.review_hold(kid, tip)
    refused_here = kid.meta.get("changes_asked") and kid.meta.get("pilot_tip") == tip  # the builder's turn, not the reviewer's
    if why and not refused_here and not pilotsig._off(p) and ask("review"):
        got = pilotsig._verb(p, kid.id)
        if got.get("outcome") in ANSWERS or got.get("verdict") is True:
            did, mine["review"] = True, tip
        elif got.get("outcome") in ("queued", "wait", "waiting"):  # it had no turn yet: that uses up no try
            count("review", -1)
        kid = c.find_brief(p, kid.id) or kid
        if train._lane_tip(main, kid, fresh=True) != tip:  # the new commit gets its own review, after a pause
            return "its lane moved during the review", False, True
        why = lanes.review_hold(kid, tip)
        if why and got.get("why"):
            why = f"{why} (reviewer: {got.get('outcome')}: {got['why']})"
        if why and mine.get("review") != tip:
            return open_end("review", why)
    if why:
        return why if mine.get("review") == tip else open_end("review", why, False)[0], did, False

    def judged(x):
        return train._check_hold(x, tip, main) or train._unchecked(x, tip, main) or ""
    asked_now = bool(judged(kid)) and not train._check_alive(kid.meta) and ask("check")
    if asked_now and not _start_check(p, kid, tip, main):  # paused, or no background work allowed: not asked, so a later pass may
        asked_now = False
        count("check", -1)
    kid = _checked(p, kid)
    if train._lane_tip(main, kid, fresh=True) != tip:
        return "its lane moved during the check", False, True
    why = judged(kid)
    if asked_now and kid.meta.get("check_tip") == tip and kid.meta.get("check_state") in ("green", "red"):
        did, mine["check"] = True, tip
    if why and mine.get("check") != tip:
        return open_end("check", why, asked_now)
    return why, did, False


def _start_check(p, kid, tip, main):
    """The check `sampo lane accept` starts for this lane, at this tip. The green lane starts no land: a child never lands
    on the trunk by itself."""
    from sampo import cli, train
    cli.mutate(p, kid.id, lambda x: x.meta.__setitem__("accept_no_land", True), "big_join", {"stage": "check", "tip": tip[:12]})
    kid = c.find_brief(p, kid.id)
    try:
        return bool(train._start_check(p, kid, main, tip, train._check_since(main, kid, tip), 1))
    except train._ClaimLost:  # another accept started it in the same moment
        return True


def _checked(p, kid):
    """The child's brief once its check is over; this process has nothing else to do meanwhile."""
    from sampo import train
    end = time.monotonic() + TRAIN_S
    kid = c.find_brief(p, kid.id) or kid  # the start of the check is on the brief, not on this copy
    while train._check_alive(kid.meta) and kid.meta.get("check_state") == "running" and time.monotonic() < end:
        time.sleep(2)
        kid = c.find_brief(p, kid.id) or kid
    return kid


def _finish_record(p, b, kid, tip):
    """A train that was stopped after it moved the branch left the child without its record. Its reviewed and checked commit,
    past the cut its own lane started at, is on the branch: the record is written now. False: nothing of the sort."""
    from sampo import big, cli
    cut = c.full_sha(str(kid.meta.get("lane_cut") or ""))
    if not cut or not _holds(p, b, tip) or big._g(p, "merge-base", "--is-ancestor", tip, cut).returncode != 1:
        return False

    def put(x):
        if (x.meta.get("lane_branch"), x.meta.get("lane_cut")) != (kid.meta.get("lane_branch"), kid.meta.get("lane_cut")):
            raise c.PolicyError(f"{kid.id} changed while its join was recorded", then=f"sampo big join {b.id}")
        x.meta.update(lane_stop=f"integrated {c.now()} big/{b.id}", lane_stop_tip=tip)
        x.append_log(f"on big/{b.id} at {tip[:12]}: the record a stopped train left out")
    cli.mutate(p, kid.id, put, "big_join", {"stage": "record", "tip": tip[:12]})
    return True


# ---------------------------------------------------------------- the parent's missing pieces

def _made(p, b):
    """{child id: which expansion made it}, oldest 0."""
    out = {}
    for n, e in enumerate(c.ledger_events(p, ["big_expand"])):
        if e.get("task") == b.id:
            for tid in ((e.get("data") or {}).get("created") or {}).values():
                out.setdefault(tid, n)
    return out


def gaps(p, b, st, unfit):
    """[(id, key, title, why)]: the pieces that keep the parent open, from `_wave`. A dropped child counts as finished only
    when children made by a later expansion joined for every criterion it covered."""
    from sampo import big
    blocks = {x["key"]: x for x in big.parse_blocks(b.section("Breakdown"))[0]}
    covers = {}
    for row in st["landed"] + st["dropped"] + st["problems"]:
        kid = c.find_brief(p, row["id"]) or big.archived_brief(p, row["id"])
        kept = str((kid.meta.get("big_covers") if kid else "") or "")
        covers[row["id"]] = set((blocks.get(row["key"]) or {}).get("covers") or [int(n) for n in kept.split() if n.isdigit()])
    made = _made(p, b)
    out = []
    for k, x in blocks.items():
        if k not in {r["key"] for s in ("landed", "dropped", "running", "problems", "waiting", "ready", "closed") for r in st[s]}:
            out.append(("", k, x["title"], "no task was made for it: sampo big expand " + b.id))
    out += [(r["id"], r["key"], r["title"], f"it is closed, but its work is not on big/{b.id}: reopen it so it can join")
            for r in st["closed"]]

    def uncovered(tid):
        later = [x["id"] for x in st["landed"] if tid in made and made.get(x["id"], -1) > made[tid]]
        left = covers[tid] - set().union(*(covers[i] for i in later))
        return (f"criterion {', '.join(map(str, sorted(left)))}" if left else "") if covers[tid] else "what it was to deliver"
    for r in st["dropped"]:
        if what := uncovered(r["id"]):
            out.append((r["id"], r["key"], r["title"], f"it was dropped, and no replacement that landed covers {what}"))
    for r in st["problems"]:  # the close itself refuses an open child, so one whose replacement landed is still to be dropped
        why = unfit.get(r["id"]) or r["reason"]
        out.append((r["id"], r["key"], r["title"], why if uncovered(r["id"]) else
                    f"{why}; a replacement landed, so drop it: sampo task drop {r['id']} \"replaced\""))
    # what someone must see to first, then what only takes its time
    out += sorted(((r["id"], r["key"], r["title"], unfit.get(r["id"]) or "its lane is not finished") for r in st["running"]),
                  key=lambda x: x[0] not in unfit)
    out += [(r["id"], r["key"], r["title"], "it waits: " + "; ".join(r["why"])) for r in st["waiting"]]
    return out + [(r["id"], r["key"], r["title"], "it is not built yet") for r in st["ready"]]


def _say(p, b, text):
    """The parent's own line: written only when it changed."""
    if str(b.meta.get("big_missing") or "") == text:
        return
    from sampo import cli

    def put(x):
        x.meta.pop("big_missing", None)
        if text:
            x.meta["big_missing"] = text
    cli.mutate(p, b.id, put, "big_join", {"missing": text})


def _missing(rows):
    tid, key, title, why = rows[0]
    text = f"missing: {tid + ' ' if tid else ''}[{key}] {c.fit(title, 60)}: {why}"
    if len(rows) > 1:
        text += f" (and {len(rows) - 1} more: {c.joinmore([r[0] or r[1] for r in rows[1:]], 6)})"
    return text


# ---------------------------------------------------------------- one pass

def _answer(r):
    lines = [x.strip() for x in ((r.stderr or "") + "\n" + (r.stdout or "")).splitlines() if x.strip()]
    return c.fit(c.plain(c.redact(" · ".join(lines))), 600) or f"exit {r.returncode}, no message"


def _type(p, *words, timeout):
    """(what the command a person would type in the main checkout said, whether it only asks to wait: "wait", "lost" when its
    gates had already run, else ""). The command says so by its exit code (cli.WAIT_EXIT and LOST_EXIT, asked for by
    cli.WAIT_ENV) or by a busy lock's 3; a pause or a full disk that came while it ran is a wait too, whatever it died of."""
    from sampo import cli, serve
    try:
        r = serve._fm(p.root, *words, timeout=timeout, env={cli.WAIT_ENV: "1"})
    except subprocess.TimeoutExpired:
        return f"sampo {' '.join(words[:2])} gave no answer in {timeout // 60} minutes", ""  # not a list: the first two words name the command
    if r.returncode == cli.LOST_EXIT:
        return _answer(r), "lost"
    return _answer(r), "wait" if r.returncode and (r.returncode in (cli.WAIT_EXIT, 3) or _halted(p, False)) else ""


def step(p, tid, rec, auto=True):
    """One pass over the big task `tid`; `rec` is its record in big-join.json, `auto` a pass nobody typed (it keeps to the
    switch and to the pauses). -> (state, why, moved): moved is True when the tree is not as it was (a child joined, the
    parent closed, a review or a check asked for), so another pass is worth it."""
    from sampo import big, train
    main = c.main_worktree(p.root) or p.root
    if auto and _rests(rec):
        return "waits", _resting(rec), False
    b = c.find_brief(p, tid)
    if c.needs_approval(b, c.effective_autonomy(p)):
        return "waits", "its plan waits for the owner's yes", False
    briefs = c.load_briefs(p)
    by = {x.id: x for x in briefs}
    st = _wave(p, b, main, briefs)
    # a close that was stopped with its merge in the index is finished first; its files are no one's unsaved changes
    merging = big._g(p, "rev-parse", "-q", "--verify", "MERGE_HEAD").stdout.strip()
    ours = bool(merging) and merging == big._ref(p, f"big/{tid}")
    moved, unfit, asked, out, live, unanswered = False, {}, rec.setdefault("asked", {}), [], False, False
    for r in st["running"] + st["problems"]:
        kid = by.get(r["id"])
        if kid is None or kid.status in c.SET_ASIDE or r.get("reverted") and not kid.meta.get("lane"):
            continue
        tip = train._lane_tip(main, kid, fresh=True)
        busy, why = _working(p, kid, tip)
        live = live or busy
        if r.get("reverted") and not busy:  # nothing to ask or to join until someone deals with the revert
            continue
        if why:
            unfit[kid.id] = why
        else:
            out.append((kid, tip))
    if live:
        return "waits", _missing(gaps(p, b, st, unfit)), False
    if (out or st["all_landed"]) and not ours and big._dirty(p):
        return "stuck", "unsaved changes in the main checkout: commit or put them away", False
    ready = []
    for kid, tip in out:
        if hold := _halted(p, auto):
            return "waits", hold, moved
        why, did, again = _unfit(p, kid, tip, main, asked, auto)
        moved, unanswered = moved or did, unanswered or again
        if why:
            unfit[kid.id] = why
        elif _finish_record(p, b, kid, tip):
            moved = True
        else:
            ready.append(kid.id)
    tips = {k.id: tip for k, tip in out}

    def facts():
        return _facts(p, c.find_brief(p, tid), [x for x in c.load_briefs(p) if x.meta.get("parent") == tid], tips)
    if ready:
        if _due(rec, "join", facts()):
            if hold := _halted(p, auto):
                return "waits", hold, moved
            said, wait = _type(p, "lane", "train", ",".join(ready), timeout=TRAIN_S)
            left = [i for i in ready if not joined(p, b, c.find_brief(p, i), main)]
            moved = moved or len(left) < len(ready)
            if not left:
                rec.pop("join", None)
                _settled(rec)
            elif wait and len(left) == len(ready):
                return "waits", _rest(rec, said), moved
            else:
                _refused(p, b, rec, "join", facts(), said)
            ready = left
        if rec.get("join"):
            unfit.update({i: "the join was refused: " + rec["join"]["why"] for i in ready})
    b = c.find_brief(p, tid)
    st = _wave(p, b, main)
    if missing := gaps(p, b, st, unfit):
        if unanswered:
            return "waits", _rest(rec, _missing(missing)), moved
        return ("stuck" if unfit or st["problems"] or st["dropped"] or st["closed"] else "waits"), _missing(missing), moved
    head, now = big._g(p, "rev-parse", "HEAD").stdout.strip(), facts()
    # an interrupted merge is finished without asking what was refused before, once per tree and trunk head
    first = ours and rec.get("resumed") != f"{now}@{head}"
    if first or _due(rec, "close", now, head):
        if hold := _halted(p, auto):
            return "waits", hold, moved
        lost = rec.get("lost") or {}
        if auto and not ours and lost.get("told") and (until := _quiet_until(p, lost["took"])):
            return "waits", _rest(rec, f"{lost['n']} closes ran their gates for nothing; the main line must be quiet for "
                                       f"{_span(lost['took'])} first", until), moved
        began = time.monotonic()
        said, wait = _type(p, "big", "close", tid, "--unattended", "on" if auto else "any", timeout=CLOSE_S)
        b = c.find_brief(p, tid)
        if b.meta.get("big_closed"):
            for k in ("join", "close", "asked", "resumed"):
                rec.pop(k, None)
            _settled(rec)
            return "closed", f"{len(st['landed'])} children closed in one merge, {b.meta['big_closed'][:9]}", True
        if wait:
            if wait == "lost":
                _lost(p, b, rec, time.monotonic() - began)
            return "waits", _rest(rec, said), moved
        after = _same_work(p, b, now)
        if ours:
            rec["resumed"] = f"{after}@{head}"
        _refused(p, b, rec, "close", after, said, head, judged=now)
    last = rec["close"]
    why = "the close was refused: " + last["why"]
    if big._g(p, "rev-parse", "-q", "--verify", "MERGE_HEAD").stdout.strip():
        why = "a merge is in progress in the main checkout; finish or abort it there. " + why
    if last["tries"] >= TRUNK_TRIES:
        why += (f" (tried on {last['tries']} heads of the main line, and not again by itself until a piece or the plan changes: "
                f"sampo big close {tid})")
    return "stuck", why, moved


def run(p, only=None, wait=False, say=print, auto=True):
    """Passes over every open big task (or `only`) until nothing moves. -> whether anything did. One process at a time per
    project: a second one leaves at once, or with `wait` takes its turn."""
    hold = c.lock_hold(os.path.join(p.dir, "big-join.lock"), blocking=wait)
    if hold is None:
        return False
    any_moved = False
    with hold:
        briefs = c.load_briefs(p)
        _forget_closed(p, briefs)
        todo = [b.id for b in parents(p, briefs) if only in (None, b.id)]
        for tid in todo:
            again = not (auto and not on(p))  # switched off, or the project's switch taken back, since the last tree
            while again:
                state = _load(p)
                rec = state.setdefault(tid, {})
                if not (auto and _rests(rec)) and rec.pop("pause", None):
                    _save(p, state)  # its date is over: whatever ends this pass, a kill too, it wakes no runner again
                try:
                    kind, why, again = step(p, tid, rec, auto)
                except c.LockTimeout as e:
                    kind, why, again = "waits", _rest(rec, str(e)), False
                except Exception as e:  # noqa: BLE001 - one tree's fault is written down; the others and the runner go on
                    # it may have come after a gate run, so the next try waits as well
                    kind, why, again = "stuck", _rest(rec, f"{type(e).__name__}: {c.fit(c.plain(c.redact(str(e))), 300)}"), False
                with contextlib.suppress(Exception):  # the one place that writes the parent's line: no ending leaves an old one
                    _say(p, c.find_brief(p, tid), "" if kind == "closed" else why if why.startswith("missing: ") else f"{kind}: {why}")
                if again:
                    any_moved, state[MOVES] = True, int(state.get(MOVES) or 0) + 1
                line = f"{tid}: big join: {kind}: {why}"
                if rec.get("said") != line:
                    rec["said"] = line
                    say(line)
                _save(p, state)
                again = again and kind != "closed" and not _rests(rec)  # a wait is sat out, by a typed pass too
    return any_moved


def _forget_closed(p, briefs):
    """Drop the records of trees that are closed or gone; a blocked one keeps its own."""
    state = _load(p)
    there = {b.id for b in briefs if b.status not in c.CLOSED and not b.meta.get("big_closed")}
    old = [k for k in state if k != MOVES and k not in there]
    if old:
        _save(p, {k: v for k, v in state.items() if k not in old})


def _switched(p):
    """The switch was set: no pause and no line of the other setting stays behind. A pass at work writes both itself."""
    if hold := c.lock_hold(os.path.join(p.dir, "big-join.lock"), blocking=False):
        with hold:
            state = _load(p)
            for rec in state.values():
                if isinstance(rec, dict):
                    for k in ("pause", "waits", "said"):
                        rec.pop(k, None)
            if state:
                _save(p, state)
            for b in c.load_briefs(p):
                if b.meta.get("big_missing"):
                    _say(p, b, "")


# ---------------------------------------------------------------- the runner's two calls

def _seen(p):
    """A digest of the briefs a pass would read, or '' when there is nothing to join: no git, so a wake can ask often."""
    briefs = c.load_briefs(p)
    ups = {b.id for b in parents(p, briefs)}
    return _digest([(b.id, b.status, {k: b.meta.get(k) for k in KID_KEYS}) for b in briefs
                    if b.id in ups or b.meta.get("parent") in ups]) if ups else ""


def _wake_at(p):
    """When the earliest pause of an open tree ends, or None."""
    state = _load(p)
    ends = [float(((state.get(b.id) or {}).get("pause") or {}).get("until") or 0) for b in parents(p, c.load_briefs(p))]
    return min((x for x in ends if x), default=None)


def _log_path(p):
    return os.path.join(p.dir, "big-join.log")


def _alive(args):
    proc = getattr(args, "_join_proc", None)
    return proc is not None and proc.poll() is None


def _launch(p, args, seen):
    """Start one join process. When, and what it was to look at (`seen`), stay with the run: tick and settle share them."""
    args._join_seen = seen, time.monotonic()
    _start(p, args)


def _start(p, args):
    from sampo import serve
    with open(_log_path(p), "a", encoding="utf-8") as log:
        args._join_proc = c.reap_later(subprocess.Popen(
            [sys.executable, serve.FM_BIN, "big", "join"], cwd=p.root, stdin=subprocess.DEVNULL, stdout=log,
            stderr=subprocess.STDOUT, start_new_session=True))


def tick(p, args):
    """A pool wake: start one `sampo big join` when a child or parent changed since the last look, or a pause is over. Never
    waits, never raises."""
    now = time.monotonic()
    if now < getattr(args, "_join_due", 0) or os.environ.get("FOREMAN_NO_BACKGROUND"):
        return
    args._join_due = now + TICK_S
    with contextlib.suppress(Exception):
        if _alive(args) or not on(p):
            return
        seen = _seen(p)
        old, at = getattr(args, "_join_seen", ("", 0))
        rested = (wake := _wake_at(p)) is not None and wake <= time.time()
        if not seen or seen == old and now - at < IDLE_S and not rested:
            return
        _launch(p, args, seen)


def _echo(p, at):
    """The lines the join wrote past `at`, on the runner's own output; the new end."""
    with contextlib.suppress(OSError):
        with open(_log_path(p), encoding="utf-8", errors="replace") as f:
            f.seek(at)
            text = f.read()
            if text.strip():
                print(text.rstrip("\n"), flush=True)
            return f.tell()
    return at


def settle(p, args, more):
    """The run has nothing else to pick. One join process works while this looks on: True as soon as the tree moved or
    `more()` finds new work, so the run picks again; False when nothing is left to do, or after SETTLE_S (the process then
    goes on by itself, and a later run sees what it did). A pause of a waiting tree is sat out here, up to the same limit.
    Two processes for the same tree start TICK_S apart at least, whatever the records say; the run's heartbeat goes on."""
    from sampo import serve
    try:
        if not on(p) or not (ups := parents(p, c.load_briefs(p))):
            return False
        at = os.path.getsize(_log_path(p)) if os.path.exists(_log_path(p)) else 0
        moves, end, looked, started = _load(p).get(MOVES), time.monotonic() + SETTLE_S, time.monotonic(), False
        beat = looked
        while (now := time.monotonic()) < end:
            if now >= beat:
                serve.beat(p, "run", 2 * BEAT_S, f"big join of {c.joinmore([b.id for b in ups], 4)}: it works or waits")
                beat = now + BEAT_S
            alive = _alive(args)
            at = _echo(p, at)
            if not alive:
                if _load(p).get(MOVES) != moves:
                    return True
                wake = _wake_at(p)
                if started and wake is None or not on(p):
                    return False
                last, began = getattr(args, "_join_seen", ("", -TICK_S))
                early = now - began < TICK_S
                if not started:
                    seen = _seen(p)
                    if early and seen == last:  # the last process looked at this very tree: only its pause is left to sit out
                        if wake is None:
                            return False
                    else:
                        _launch(p, args, seen)
                    started = True
                elif wake <= time.time() and not early:
                    _launch(p, args, _seen(p))
            if time.monotonic() - looked >= LOOK_S:
                looked = time.monotonic()
                if more():
                    return True
            time.sleep(POLL_S)
        print(f"fm run: big join still at work or waiting after {SETTLE_S // 60} min; the run ends without it", flush=True)
    except Exception as e:  # noqa: BLE001 - the run ends as it would have
        print(f"fm run: big join failed ({type(e).__name__}: {c.fit(str(e), 200)})", file=sys.stderr, flush=True)
    return False


def cmd(p, args):
    """sampo big join on|off|ID: the project's switch, or one pass now. Without a word: a pass over every tree, as the runner
    starts it, which keeps to the switch and the pauses."""
    from sampo import big, cli
    big._main_only(p, "join")
    if args.id in ("on", "off"):
        c.update_meta(p, **{SWITCH: args.id == "on"})
        _switched(p)
        return cli.out(args, {"on": args.id == "on"},
                       "big join: on: sampo run joins finished children and closes their parent (off: sampo big join off)"
                       if args.id == "on" else "big join: off: finished children wait for sampo lane train and sampo big close")
    if not args.id:
        if not on(p):
            return cli.out(args, {"on": False}, "big join: off (sampo big join on)")
        run(p, wait=True, say=lambda line: print(line, flush=True))
        return 0
    big._need_expanded(p, cli.need_brief(p, args.id))
    lines = []
    moved = run(p, args.id, say=lines.append, auto=False)
    return cli.out(args, {"on": on(p), "moved": moved, "lines": lines}, "\n".join(lines) or "big join: nothing changed")
