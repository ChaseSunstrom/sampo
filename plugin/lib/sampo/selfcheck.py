"""T-3127: self-checks: what the user would otherwise have to point out, named with its numbers before they ask. On
2026-11-06 they asked, one message each: why landed work hadn't reached GitHub in 22 hours, why a retired .foreman/
was tracked beside .sampo/, and why pages they had asked for weren't done, then "I shouldn't even need to send any of
the messages". Each check reads state and at most one git call; lines() caches the set CACHE_S per project, and
next_for (sampo next and the drive's line) shows it in every state, not only when idle."""
import calendar
import collections
import contextlib
import glob
import json
import os
import re
import subprocess
import sys
import time

from sampo import core as c

CACHE_S = 300
SHIP_H = 2  # landed work unshipped this long (its oldest commit since the last ship)
ASK_DAYS, ASK_H = 3, 2  # the user's asks from the last ASK_DAYS days, open ASK_H hours or more
OPEN = ("captured", "planned", "active", "verifying")  # deferred: the user said later; blocked: its own line says why


class Hit(str):
    """T-4118: a check's line that also acts (action: argv run detached, at the lowest priority) or tells the user
    (tell; level: told again the same day only when it rises). A plain str only prints, as before.
    T-5709: lead sorts the line first in sampo next, before its action (a regressed firm outcome target, the run-out
    forecast); target names the outcome target whose filing the action is (claimed once a day before it runs)."""
    def __new__(cls, text, action=None, tell=False, level=0, lead=False, target=None, *, notices=None, backoff=None,
                stamps="acted"):
        s = super().__new__(cls, text)
        s.action, s.tell, s.level, s.lead = list(action) if action else None, bool(tell), level, bool(lead)
        s.target = target
        s.backoff = backoff  # T-5316: seconds between actions, default ACT_BACKOFF_S
        s.stamps = stamps  # T-13538: the state field its actions count in: a check with two levels gives each its own caps
        s.notices = notices  # T-5231: {stable row id: line} when separate stalls need independent notices
        return s


def _lead(h):
    return bool(getattr(h, "lead", False))


def _fm(*args):
    return [os.path.join(c.PLUGIN_ROOT, "bin", "fm"), *args]


def _age(secs):
    h = secs / 3600
    return f"{h:.0f} h" if h >= 1 else f"{secs / 60:.0f} min"


UNSHIPPED_TITLE = f"Landed commits sit unshipped for {SHIP_H}+ h: find why sampo ship has not run and ship"


def _files_once(briefs, title):
    """T-6042: the capture action for a check's stable title, or None while a task with that title is still open: landing
    the filed task's own work adds an unshipped commit, which would keep the condition (and the filing) alive."""
    if any(b.status in OPEN and b.title.lower() == c.plain(title).strip().lower() for b in briefs or ()):
        return None
    return _fm("capture", "--source", "discovered", title)


def unshipped_read(p, now):
    """T-3845: (commits since the last sampo ship, the age in seconds of the oldest), (0, 0) when everything shipped;
    None when there is no ship ref or it isn't on this history. The read unshipped and sampo scorecard share."""
    last = "refs/foreman/shipped"  # release.SHIPPED; re-picked or rebased past it, the range isn't what main lacks
    if not (c._git(p.root, "merge-base", "--is-ancestor", last, "HEAD", proc=True, timeout=10).returncode == 0):
        return None
    times = c._git(p.root, "log", "--first-parent", "--format=%ct", f"{last}..HEAD", timeout=10).split()
    return (len(times), max(0, now - int(times[-1]))) if times else (0, 0)


SHIP_AUTO_H = 6  # T-4121: unshipped this long on a green main, sampo ship runs; on a red one the user is told why


def main_green(p):
    """T-4121: whether main's newest post-merge verify is green: True, False (red or still pending), or None when no
    record reads (lanes.pm_records, in landing order)."""
    from sampo import lanes
    try:
        recs = list(lanes.pm_records(p).values())
    except (OSError, ValueError, TypeError):
        return None
    if not recs or not isinstance(recs[-1], dict):
        return None
    return recs[-1].get("state") == "green"


def ship_grant(p):
    """T-4121 review: the id of the active task when it holds the user's publish grant, else None (also on any error: no
    grant read is no ship). The auto-ship runs only on a grant the user gave, so it never starts a ship that must refuse."""
    from sampo import release
    try:
        b = release._grant(p)
    except Exception:  # noqa: BLE001 — a check never costs the sweep
        return None
    return b.id if b else None


TRAIN_SHIP_S = 3600  # T-8117: still unshipped after an hour of back-to-back trains


def _live_train(p):
    """Avoid taking or creating a lock on the ordinary idle path."""
    from sampo import lanes
    return (bool(getattr(p, "dir", None)) and c.lock_held(os.path.join(p.dir, "train", ".lock"))
            and lanes.train_live(p))


def _train_ship_ready(p):
    """An early ship requires *both* explicit auto mode and the active task's own publish grant.
    The land alone can consume standing authority. No paused, occupied or unverified head is eligible."""
    from sampo import lanes, train
    try:
        if (p.lane or c.panicked() or not c.standing_ship(p) or c.ship_pause(p) or train.paused_stop(p)
                or train._ship_alive(p) or c.read_meta(p).get("ship_claim")):
            return None
        grant = ship_grant(p)
        if not grant or not re.fullmatch(r"T-\d+", grant):
            return None
        head = c.git_head(p.root)
        if head and (lanes.pm_records(p).get(head) or {}).get("state") == "green":
            return head, grant
    except (OSError, TypeError, ValueError, AttributeError, c.CorruptState, c.LockTimeout):
        pass
    return None


def unshipped(p, briefs, now):
    """Commits since the last sampo ship (its ref) whose oldest is SHIP_H hours old: ship_waiting says how many only
    when no task is open, so a busy session never saw 22 hours of work wait. T-4121: past SHIP_AUTO_H, sampo ship runs
    itself on a green main, and a red one is told once per 6 h with its why."""
    got = unshipped_read(p, now)
    if not got or not got[0] or got[1] < TRAIN_SHIP_S:
        return None
    n, oldest = got
    if _live_train(p):
        text = f"{n} landed commit(s) unshipped {_age(oldest)} while trains run"
        ready = _train_ship_ready(p)
        if not ready:
            return Hit(text + " (waiting for an idle publisher, green head, auto mode and task grant)", tell=True)
        head, grant = ready
        hit = Hit(text + f" → sampo ship --task {grant}", tell=True, action=_fm("ship", "--task", grant))
        hit.train_ship = (head, grant)
        return hit
    if oldest < SHIP_H * 3600:
        return None
    if oldest >= SHIP_AUTO_H * 3600:
        if main_green(p):
            grant = ship_grant(p)
            if grant:  # the user's own publish grant, named: never the one a different active task holds by luck
                return Hit(f"{n} landed commit(s) unshipped {_age(oldest)} on a green main → sampo ship --task {grant}",
                           tell=True, level=int(oldest // (6 * 3600)), action=_fm("ship", "--task", grant))
            return Hit(f"{n} landed commit(s) unshipped {_age(oldest)} on a green main: sampo ship needs a publish grant "
                       "(fm ask ID publish)", tell=True, level=int(oldest // (6 * 3600)))
        return Hit(f"{n} landed commit(s) unshipped {_age(oldest)}: main is red (or not verified), so sampo ship "
                   "waits for green", tell=True, level=int(oldest // (6 * 3600)))
    # T-6042: files a task through act (backoff, daily cap) as well as telling: the 2-day no-push only told the lead
    return Hit(f"{n} landed commit(s) unshipped, the oldest {_age(oldest)} → sampo ship", tell=True,
               level=int(oldest // (6 * 3600)),  # T-4118: told; again each 6 h it grows (T-4121 ships it)
               action=_files_once(briefs, UNSHIPPED_TITLE))


def old_mirror(p, briefs, now):
    """The retired mirror folder tracked beside the current one: a process on pre-rename code (or a pull) brings it
    back, and a close commits it (T-3390's did, 6,233 files)."""
    old, new = c.MIRRORS[1], c.MIRROR
    if not os.path.isdir(os.path.join(p.root, old)) or not os.path.isdir(os.path.join(p.root, new)):
        return None
    if not c._git(p.root, "ls-files", "--", old, timeout=10).strip():
        return None
    return f"the retired {old}/ is tracked beside {new}/ → sampo sync export folds it in and commits it gone"


def concern_rows(held, max_days=ASK_DAYS, *, landed=False):
    """T-4200: the open concerns from the last ASK_DAYS days, open ASK_H hours or more, oldest first: [(days, concern)].
    Waiting and landed asks are separate. A shown or answered ask is in neither group."""
    rows = []
    for x in held:
        made = c.age_days(x["opened"])
        if x["state"] != "open" or made is None or (max_days is not None and made > max_days) or made * 24 < ASK_H:
            continue
        if bool(x.get("landed")) != landed:
            continue
        rows.append((made, x))
    rows.sort(key=lambda r: -r[0])
    return rows


def _unswept(held):
    """T-10734: the open concerns the backlog sweep has not sorted (no task, no verdict), any age past ASK_H hours."""
    from sampo import concerns
    return [x for x in concerns.unswept(held) if (made := c.age_days(x["opened"])) is not None and made * 24 >= ASK_H]


def _concerns_waiting(held, waits=()):
    """waits: the repeated wishes whose FIX is not filed yet (concerns.waiting). The open ones among them are named first,
    the ones no pass will file apart from the ones that wait."""
    line, said, waits = _concerns_line(held), [], dict(waits)
    ids = sorted(x["id"] for x in held if x["state"] == "open" and x["id"] in waits)
    if not ids:
        return line
    if failed := [i for i in ids if waits[i]]:
        from sampo import concerns
        said.append(f"{len(failed)} repeated wish(es) got no FIX, {concerns.FILING_FAILED}: {', '.join(failed)}")
    if slot := [i for i in ids if not waits[i]]:
        said.append(f"{len(slot)} repeated wish(es) wait for a day's slot, or for the owner of their task, to get a FIX: "
                    f"{', '.join(slot)} → do one now, or answer it")
    return Hit("; ".join(said + ([str(line)] if line else [])), tell=True, level=getattr(line, "level", 0) + len(ids))


def _concerns_line(held):
    rows, loose = concern_rows(held), _unswept(held)
    # T-7739: report completions without putting their IDs back in the waiting list or raising an alert.
    count = len(concern_rows(held, landed=True))
    landed = f"{count} user {'ask' if count == 1 else 'asks'} from the last {ASK_DAYS} days landed" if count else ""
    if not rows and not loose:
        return Hit(landed) if landed else None
    tail = f" · {landed}" if landed else ""
    sweep = (f"{len(loose)} open concern{'s are' if len(loose) != 1 else ' is'} unswept (no task, no landed commit "
             "found yet) → sampo concerns sweep") if loose else ""
    if not rows:
        return Hit(sweep + tail, tell=True, level=len(loose) // 25)
    shown = [f"{x['id']} ({_age(made * 86400)}, said {x['said']}x, surface: {x['surface'] or 'none'})"
             for made, x in rows[:3]]
    return Hit(f"{len(rows)} of the user's concerns from the last {ASK_DAYS} days aren't shown; oldest: "
               + "; ".join(shown) + " → show the oldest with a proof, or answer it" + ("; " + sweep if sweep else "") + tail,
               tell=True, level=len(rows) // 5)


def open_asks(p, briefs, max_days=ASK_DAYS):
    """T-3845: the user's own asks from the last ASK_DAYS days that are open ASK_H hours or more, oldest first:
    (held, rows), rows [(days old, brief)]. held: the open concerns the steer meter folded (T-4200), the count once
    it has read any message, else rows are the user's briefs. The read asks_waiting and sampo scorecard share;
    max_days None lifts the age cap (the scorecard: an ask left past it is neglect, not recovery)."""
    from sampo import concerns, foresight
    briefs = list(briefs)  # read twice below (the concerns' task links, then the old count): a generator would run dry
    held = concerns.fold(p, briefs)  # T-4200: once the steer meter has read any message, its concerns are the count
    if held:
        return held, []
    tower, rows = foresight._tower_ids(p), []  # review: the tower's own briefs and agent-noted ones aren't the user's
    for b in briefs:
        if b.meta.get("source") != "user" or b.status not in OPEN or b.id in tower \
                or c.is_noted(b):
            continue
        made = c.age_days(b.meta.get("created"))
        if made is None or (max_days is not None and made > max_days) or made * 24 < ASK_H:
            continue
        rows.append((made, b))
    rows.sort(key=lambda r: -r[0])
    return held, rows


def joined_asks(briefs, p=None):
    """T-14529: show a swept request until its destination closed with proof naming the original ID.
    T-14997: with p, a destination that tidy archived is read there, not called missing."""
    from sampo import cli, concerns
    if p is not None:
        briefs = list(briefs)
        briefs += concerns.archived_briefs(p, briefs, filter(None, map(c.swept_user_target, briefs)))
    by_id = {b.id: b for b in briefs}
    proven, rows = {}, []
    for b in by_id.values():
        target = c.swept_user_target(b)
        if not target or c.is_noted(b):
            continue
        host = by_id.get(target)
        if host and host.status == "done":
            if target not in proven:
                proven[target] = cli._proven_members(host, *cli._recorded_checks(host))
            if b.id in proven[target]:
                continue
        rows.append({"id": b.id, "joined_to": target, "status": host.status if host else "missing",
                     "age_days": c.age_days(b.meta.get("created")) or 0})
    return sorted(rows, key=lambda x: (-x["age_days"], x["id"]))


def joined_line(rows):
    if not rows:
        return ""
    shown = ", ".join(f"{x['id']} in {x['joined_to']} ({x['status']})" for x in rows[:3])
    return f"{len(rows)} joined user request(s) need proof, oldest first: {shown} → sampo task show {rows[0]['id']}"


def asks_waiting(p, briefs, now):
    briefs = list(briefs)
    ordinary = _ordinary_waiting(p, briefs, now)
    joined = joined_asks(briefs, p)
    if not joined:
        return ordinary
    return Hit((str(ordinary) + " · " if ordinary else "") + joined_line(joined),
               tell=True, level=max(getattr(ordinary, "level", 0), len(joined) // 5))


def _ordinary_waiting(p, briefs, now):
    """The user's own asks from the last ASK_DAYS days that are open ASK_H hours or more, oldest first, each with
    where it sits: they ask "why isn't X done" next."""
    held, rows = open_asks(p, briefs)
    if held:
        from sampo import concerns
        return _concerns_waiting(held, concerns.waiting(p))
    if not rows:
        return None
    shown = []
    for made, b in rows[:3]:
        where = b.status + (": its lane waits on a merge" if b.meta.get("builder_returned") else "")
        shown.append(f"{b.id} ({_age(made * 86400)}, {where})")
    return Hit(f"{len(rows)} of the user's asks from the last {ASK_DAYS} days aren't landed; oldest: " + "; ".join(shown)
               + " → land or unblock the oldest first", tell=True, level=len(rows) // 5)


CHECKS = (unshipped, old_mirror, asks_waiting)


SLOW_X, SLOW_OVER_S, HISTORY, HISTORY_DAYS = 1.5, 60, 20, 7
# T-3482: Sampo's live-job markers in meta (pid + start "at"), each with the ledger event that records its finished runs
JOBS = (("gates_running", "the full gates run", "check_run"), ("ship_testing", "sampo ship's test run", "ship_test"))


def _secs(e):
    """A passing run's seconds (its own "s", or its gates' sum); a red run stops early and the train is another job."""
    d = e.get("data") or {}
    rs = d.get("results") or []
    if d.get("train") or d.get("exit") or any(r.get("exit") for r in rs):
        return None
    return d["s"] if "s" in d else sum(r.get("s") or 0 for r in rs)


def _median_last(secs):
    """The median of the last HISTORY runs (oldest first in, as the ledger holds them), None under 3."""
    past = sorted([n for n in secs if type(n) in (int, float) and 0 < n < 2**63][-HISTORY:])
    return past[len(past) // 2] if len(past) >= 3 else None


def typical_s(p, event, now):
    """T-5034: the median seconds of the last HISTORY passing runs of a ledger event (check_run, ship_test) from the
    last HISTORY_DAYS days, None under 3 runs: one rule for slow_jobs and the live page's job rows (jobprog)."""
    return _median_last([s for s in map(_secs, c.ledger_events(p, [event], since=_history_since(now))) if s])


def _history_since(now):
    """The ISO start of the HISTORY_DAYS window (named apart from _since(b, key, now) below, which shadowed it)."""
    return c.iso(now - HISTORY_DAYS * 86400)


def _passing_commands(p, now):
    """T-5228: command and seconds in each passing run, oldest first: its check_run result (a run with any red result
    is out whole, as _secs reads it; a cached pass carries `since` and no real time) and its timed evidence (`s` is set
    only on a pass)."""
    for e in c.ledger_events(p, ["check_run", "evidence"], since=_history_since(now)):
        d = e.get("data") or {}
        if e.get("event") == "evidence":
            if d.get("cmd") and "s" in d and not d.get("exit") \
                    and not re.search(r"✗|\bexit\s+-?[1-9]\d*\b", str(d.get("result") or "")):
                yield str(d["cmd"])[:200], d["s"]
            continue
        rs = d.get("results") or []
        if d.get("train") or d.get("exit") or any(r.get("exit") for r in rs):
            continue
        for r in rs:
            if r.get("cmd") and "since" not in r and r.get("s"):
                yield str(r["cmd"])[:200], r["s"]


def command_tag(logged):
    """T-5229. A timing lookup key from the already redacted ledger spelling, never a raw command."""
    return c.sha1(logged[:200].encode("utf-8", "replace")).hexdigest()[:24]


def typical_commands(p, now, tags):
    """Match background starts in one ledger pass, even when the engine supplies no task list at Stop."""
    samples = {tag: collections.deque(maxlen=HISTORY) for tag in tags}
    for cmd, seconds in _passing_commands(p, now):
        tag = command_tag(cmd)
        if tag in samples and type(seconds) in (int, float) and 0 < seconds < 2**63:
            samples[tag].append(seconds)
    return {tag: _median_last(values) for tag, values in samples.items()}


def typical_of(p, now, *, cmd=None, event=None, train=False):
    """T-5228: one job's measured typical seconds, None under 3 passing runs: a command (cmd: its check_run results and
    timed evidence), an event (event: typical_s), or the train (train: its land_train seconds)."""
    if event:
        return typical_s(p, event, now)
    if train:
        secs = []
        for e in c.ledger_events(p, ["land_train"], since=_history_since(now)):
            data = e.get("data") or {}
            # T-10408 logs trains that landed nothing too. They cannot establish a successful wait time.
            if isinstance(data, dict) and data.get("lanes") != [] and not data.get("exit"):
                secs.append(data.get("seconds"))
        return _median_last(secs)
    return _median_last(s for name, s in _passing_commands(p, now) if name == cmd[:200]) if cmd else None


def over_typical(ran, typ):
    """T-5228: a job that has run `ran` seconds is over its typical `typ` only past SLOW_X times it and SLOW_OVER_S
    beyond it (no typical: never over)."""
    return bool(typ) and ran > SLOW_X * typ and ran - typ > SLOW_OVER_S


def slow_jobs(p, briefs, now):
    """T-3482: "why is this stuff taking so long just to push?": a live job past SLOW_X its median of the last HISTORY
    passing runs, the ledger's own history (quiet under 3 runs)."""
    out = []
    for key, name, event in JOBS:
        start = c.parse_ts((c.gates_live(p, key=key) or {}).get("at"))
        if not start:
            continue
        ran = now - start.timestamp()
        typ = typical_of(p, now, event=event)
        if over_typical(ran, typ):
            out.append(f"{name} has run {_age(ran)}, {ran / typ:.1f}x its typical {_age(typ)} → see what it waits on")
    return Hit(" · ".join(out), tell=True) if out else None


REPEAT_N, REPEAT_S = 3, 3600
_WRAP = c.lazy(r"^(?:cd \S+ && |nice (?:-n ?\d+ )?|(?:sampo|fm) quiet -- )+")


def repeats(p, briefs, now):
    """T-3482: the same command failing REPEAT_N+ times in the last hour, a retry storm. Failing runs only: plain 3+
    reruns are TDD's own (red, green, final) and fired in 77% of the real ledger's 10-minute windows."""
    runs = {}
    for e in c.ledger_events(p, ["evidence"], since=c.iso(now - REPEAT_S)):
        d = e.get("data") or {}
        if not d.get("cmd") or not isinstance(d.get("result"), str):
            continue
        cmd = _WRAP.sub("", " ".join(str(d["cmd"]).split()))
        r = runs.setdefault(re.sub(r"^(?:fm|sampo) ", "sampo ", cmd), [0, 0, set()])  # one key for either spelling
        r[0] += 1
        if d["result"].startswith("✗"):  # "red as expected" is a TDD red, not a failure
            r[1] += 1
            r[2].add(e.get("task") or "no task")
    hits = sorted(((r[1], r[0], cmd, r[2]) for cmd, r in runs.items() if r[1] >= REPEAT_N), reverse=True)
    if not hits:
        return None
    bad, n, cmd, tasks = hits[0]
    more = f"; {len(hits) - 1} more command(s) like it" if len(hits) > 1 else ""
    return (f"{bad} of {n} runs of `{c.fit(cmd, 80)}` in the last hour failed ({c.joinmore(sorted(tasks), 3)}){more} → "
            "read why it fails before running it again")


WAIT_N, WAIT_STALE_S = 3, 1800


def wait_turns(p, briefs, now):
    """T-3482: the agent's own wait-only replies in a row, counted by the Stop hook ([n, first, last] in gate.json's
    per-session drive state); a session quiet WAIT_STALE_S since says nothing. Read uncached: a small file."""
    try:
        with open(os.path.join(p.dir, "gate.json"), encoding="utf-8") as f:
            drive = json.load(f).get("drive") or {}
    except (OSError, ValueError, AttributeError):
        return None
    runs = [w for d in drive.values() if isinstance(d, dict) and isinstance(w := d.get("waits"), list) and len(w) == 3
            and now - w[2] < WAIT_STALE_S]
    n, first, _ = max(runs, default=(0, 0, 0))
    if n < WAIT_N:
        return None
    return (f"{n} wait-only replies in a row over {_age(now - first)} → name the slow job's elapsed vs its typical, "
            "or work on something else")


STUCK_CALL_S = 12 * 60  # T-5045: a Bash call may run 10 min at most (its own timeout cap); two more and it is hung


def stuck_agent_calls(p, briefs, now):
    """T-5045: a subagent's foreground tool call running past STUCK_CALL_S (the PreToolUse stamp, core.stamp_call; a Post or
    the agent's end clears it) is named with agent, command and age, and what to do about it. This project's calls only:
    the stamp's cwd is under the project's root (a lane's worktree is), so another project's builder isn't named here.
    Any tool counts, bar Agent/Task/Monitor (they wait on others by design). A parent thread waits on it silently, so
    nothing else would say it: besides the Stop sweep and the timer, any tool call's PreToolUse (the main thread's too,
    after the guard has answered) ticks this check once a minute (hooks._stuck_tick_after). Read uncached: a few small files."""
    calls = [r for r in c.stuck_calls(STUCK_CALL_S, now) if r["cwd"]]
    if not calls:
        return None
    from sampo import lanes
    real = os.path.realpath
    main = real(p.root or "")
    try:  # a tick from a builder in a lane has a project rooted at that lane: scan the main checkout's homes, siblings too
        main = c.main_worktree(main) or main
    except Exception:  # noqa: BLE001 — git unreadable: this root's own homes
        pass
    homes = (main, *lanes._lane_homes(main))  # the repo, <repo>.lanes/ and <repo>/.claude/worktrees/, real paths
    rows = [r for r in calls if any(real(r["cwd"]) == h or real(r["cwd"]).startswith(h + os.sep) for h in homes)]
    if not rows:
        return None
    # the command is the agent's text: a secret in it never reaches the alert, the log, the desktop or the user's command
    what = lambda r: c.fit(" ".join(c.plain(c.redact(r["cmd"])).split()), 80) if r["cmd"] else (r.get("tool") or "a tool call")
    shown = [f"agent {r['agent']} has run `{what(r)}` for {_age(now - r['at'])}" for r in rows[:2]]
    more = f" (+{len(rows) - 2} more)" if len(rows) > 2 else ""
    return Hit("; ".join(shown) + more + " → message it (SendMessage) to see where it waits, or stop it (TaskStop)",
               tell=True, level=int(rows[-1]["at"]))  # each new hang tells again, the same one once


CHECKS += (slow_jobs, repeats)

MERGE_STUCK_S = 20 * 60  # T-14057: a `sampo lane merge` alive this long is not a merge in progress


def _merge_procs(proc="/proc"):
    """T-14057: (pid, age in seconds, argv) of each live `sampo lane merge`, read from proc's files (no child process).
    Age is uptime less the process's start time in clock ticks (stat field 22)."""
    try:
        with open(os.path.join(proc, "uptime"), encoding="utf-8") as f:
            up = float(f.read().split()[0])
    except (OSError, ValueError, IndexError):
        return []
    tick = os.sysconf("SC_CLK_TCK")
    out = []
    for pid in os.listdir(proc):
        if not pid.isdigit():
            continue
        try:
            with open(os.path.join(proc, pid, "cmdline"), "rb") as f:
                argv = [a.decode("utf-8", "replace") for a in f.read().split(b"\0") if a]
            with open(os.path.join(proc, pid, "stat"), encoding="utf-8") as f:
                start = int(f.read().rsplit(")", 1)[1].split()[19])  # fields after the name start at 3: index 19 is 22
        except (OSError, ValueError, IndexError):
            continue  # the process ended meanwhile, or it isn't ours to read
        named = any(a == "lane" and b == "merge" for a, b in zip(argv, argv[1:]))
        if named and any("sampo" in os.path.basename(a) or os.path.basename(a) == "fm" for a in argv[:2]):
            out.append((int(pid), up - start / tick, argv))
    return out


def stuck_merge(p, briefs, now, *, proc="/proc"):
    """T-14057: a `sampo lane merge` process alive past MERGE_STUCK_S is named with its pid and command. Nothing else
    says it: the land log shows no merge, and the queue still shows the lane as going. Any project, this machine."""
    rows = [r for r in _merge_procs(proc) if r[1] >= MERGE_STUCK_S]
    if not rows:
        return None
    shown = [f"pid {pid} alive {_age(age)}: `{c.fit(' '.join(c.plain(c.redact(' '.join(argv))).split()), 80)}`"
             for pid, age, argv in rows[:2]]
    more = f" (+{len(rows) - 2} more)" if len(rows) > 2 else ""
    return Hit("sampo lane merge stuck: " + "; ".join(shown) + more + " → read its land.log, then sampo doctor -v",
               tell=True, level=max(r[0] for r in rows))  # T-14057: a pid, not an age: it stays put between looks, so a stuck merge tells once


CHECKS += (stuck_merge,)
LIVE = (wait_turns, stuck_agent_calls)  # cheap reads, run past the cache: a wait shows on the next turn, not 5 minutes on


def overrun_line(p, briefs, now):
    """T-10624: the overrun watch (overrun.tick) runs here, on the hook path, and tells the newest stop it made (a job
    stopped past 3x its typical, a verify queue a day without a green) with the task that files why. Quiet and cheap
    while no watched job is past 10 min: the journal's few files and one stat."""
    from sampo import overrun
    got = overrun.line(p, now)
    return Hit(got[0], tell=True, level=got[1]) if got else None


LIVE += (overrun_line,)  # its own line: another lane's live check joins the tuple above without a conflict


WAIT_MIN, RATE_H = 5, 2  # T-3478: lanes waiting before the rate is worth a line; the window it is measured over


def _trunk_red_hold(p):
    """T-10749: (trunk's HEAD, the repo-shape classes red on it, sorted) from the kept verdicts alone, else None: the
    base-shape entry kept for HEAD when it lists red classes; with none kept for HEAD (each merge moves it), the open
    trunk-red FIXes' classes that the last kept entry (any sha) still lists. An entry for HEAD that is green, or no entry
    and no FIX, is no hold. One meta read, one rev-parse, no run: a land started on a red trunk spent 35 min of alone
    probes blaming lanes. No HEAD (git failed or timed out) is no hold: the land starts as before."""
    from sampo import train
    head = c._git(c.main_worktree(p.root) or p.root, "rev-parse", "HEAD", timeout=5).strip()
    if not head:
        return None
    last = train._shape_entries(c.read_meta(p).get(train.LIVE_SHAPE_BASE))  # T-7771: the newest base run kept
    last = [x for x in last[-1]["red"] if isinstance(x, str)] if last and isinstance(last[-1].get("red"), list) else []
    kept = train._base_shape_cached(p, head)
    red = set(kept) if kept is not None else set(last) & train._fix_classes(p)
    return (head, sorted(red)) if red else None


def _trunk_red_fix(p, head, classes):
    """T-10749: the id of the open trunk-red FIX that holds `classes` (None when none could be filed). Classes no open
    FIX names are filed once as one urgent FIX (train._trunk_red_capture, keyed on the set: a second call finds it open
    and files none); an open one below urgent is raised, as a land that waits on it should not wait behind other work."""
    from sampo import cli, train
    if missing := sorted(set(classes) - train._fix_classes(p)):
        train._trunk_red_capture(p, head, missing)  # never raises: a failed capture is logged and leaves no FIX
    fixes = sorted((b for b in c.load_briefs(p) if b.status not in c.CLOSED and isinstance(b.meta.get("trunk_red"), list)
                    and {x for x in b.meta["trunk_red"] if isinstance(x, str)} & set(classes)),  # a hand-edited id is no class
                   key=lambda b: str(b.meta.get("created") or ""))
    for b in fixes:
        if b.meta.get("priority") != "urgent":
            with contextlib.suppress(Exception):  # a raise that fails leaves the FIX as filed: the hold still stands
                cli.mutate(p, b.id, lambda x: x.meta.update(priority="urgent"), "trunk_red_raised", {"classes": classes[:20]})
    return fixes[0].id if fixes else None


def landing_rate(p, briefs, now, *, pending=None):
    """T-3478: finished lanes waiting on a merge, the landings of the last RATE_H hours (minutes each) and the hours
    the pile takes to clear at that rate: 'why is this taking so long just to push?' was asked with ~50 waiting at
    ~15 min each, a number nobody had said."""
    from sampo import lanes as slanes
    waiting = slanes.awaiting_merge(p, briefs) if pending is None else pending
    if len(waiting) < WAIT_MIN:
        return None
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - RATE_H * 3600))
    from sampo import concerns  # T-7779: a merge later undone is no landing
    landed = concerns.landed_tasks(e for e in c.ledger_events(p, ("lane_merge",), since=since)
                                   if str(e.get("ts", "")) >= since)
    if not landed:
        try:  # T-10749: a read that fails is no hold (the land starts as before), never an error that drops the line
            held = _trunk_red_hold(p)
        except Exception:  # noqa: BLE001
            held = None
        if held:  # trunk's own shape classes are red: a train would only blame lanes for them
            head, red = held
            try:
                fix = _trunk_red_fix(p, head, red)
            except Exception:  # noqa: BLE001: the hold stands without a FIX id, and says so
                fix = None
            names = c.joinmore([c.fit(c.plain(k), 100) for k in red], 4)
            return Hit(f"{len(waiting)} finished lanes wait and none landed in the last {RATE_H} h, but trunk's own repo-shape "
                       f"classes are red ({names}): no land started → " +
                       (f"finish the trunk-red FIX {fix} first, then {c.merge_hint(waiting)}" if fix else "file the trunk-red FIX first (the capture failed)"),
                       tell=True, level=len(red))
        # T-4118: starts a land (a second one returns at once: "a land is already running")
        return Hit(f"{len(waiting)} finished lanes wait and none landed in the last {RATE_H} h → {c.merge_hint(waiting)}",
                   action=_fm("lane", "land"))
    each = RATE_H * 60 / len(landed)
    return (f"{len(waiting)} finished lanes wait; {len(landed)} landed in the last {RATE_H} h (~{each:.0f} min each), "
            f"so the pile clears in ~{len(waiting) * each / 60:.0f} h at this rate → measure the slowest step and cut it")


def orphaned_lanes(p, briefs, now, *, pending=None):
    """T-4938: finished lanes with commits past trunk that nobody accepted for a day: no check ran, so no train took them
    and the land line never counted them as held (49 sat 5-12 days). The oldest is named with the two moves."""
    from sampo import lanes as slanes
    briefs = c.load_briefs(p) if briefs is None else briefs
    return slanes.never_accepted_line(slanes.never_accepted(p, briefs, now, pending=pending)) or None


CHECKS += (landing_rate, orphaned_lanes)

VERDICT_WINDOW_S, VERDICT_N = 2 * 3600, 3  # T-6042: the window pilot runs are counted over; runs with no parsed verdict that file
VERDICT_TITLE = "Pilot reviewer verdicts are lost: runs parsed no verdict (compare auditrun.parse with the reply format)"


def verdict_rate(p, briefs, now):
    """T-6042: pilot runs whose reviewers' replies parsed to no verdict at all (lanepilot's pilot_unparsed event, parsed
    == 0) in the last VERDICT_WINDOW_S: VERDICT_N or more files a task. The whole of one day's pilot verdicts were lost
    to a parser drift and only the lead noticed; a window where verdicts parsed, or fewer runs, says nothing."""
    lost = [e for e in c.ledger_events(p, ("pilot_unparsed",), since=c.iso(now - VERDICT_WINDOW_S))
            if not (e.get("data") or {}).get("parsed")]
    if len(lost) < VERDICT_N:
        return None
    tasks = sorted({str(e.get("task")) for e in lost if e.get("task")})
    return Hit(f"{len(lost)} pilot runs in the last {VERDICT_WINDOW_S // 3600} h parsed no reviewer verdict "
               f"({c.joinmore(tasks, 3)}) → compare auditrun.parse with the reply format",
               action=_files_once(briefs, VERDICT_TITLE))


CHECKS += (verdict_rate,)  # its own line: another lane's check joins the tuple above without a conflict


UNTRACKED_H, UNTRACKED_STATS = 1, 500  # untracked this long is left behind, not work in progress; files stat'ed


def _older(path, now):
    try:
        return now - os.path.getmtime(path) >= UNTRACKED_H * 3600
    except OSError:
        return False


def untracked(p, briefs, now):
    """T-3548: untracked, non-ignored files in the main checkout are part of its code tree (core.worktree_tree), so no
    close there matches the train's pass on the merged commit and each reruns its linked tests: an untracked scripts/
    did that all day (78-309 s a close). The mirror's .md files are left out, as worktree_tree leaves them. From a lane
    (p.root is its worktree, the cache is the project's) it reads the main checkout all the same. Only files untouched
    UNTRACKED_H hours count: one made a minute ago is work in progress."""
    main = c.main_worktree(p.root) or p.root
    out = c._git(main, "ls-files", "-z", "--others", "--exclude-standard", "--", ".",
                 *(f":(exclude,glob){m}/**/*.md" for m in c.MIRRORS), timeout=10)
    # ponytail: only the first UNTRACKED_STATS listed are stat'ed; a bigger pile is named by its first part
    files = [f for f in out.split("\0")[:UNTRACKED_STATS] if f and _older(os.path.join(main, f), now)]
    if not files:
        return None
    tops = collections.Counter(f.split("/")[0] + ("/" if "/" in f else "") for f in files)  # ls-files order on ties
    shown = [t + (f" ({n})" if t.endswith("/") else "") for t, n in tops.most_common()]
    return (f"{len(files)} untracked file(s) in the main checkout ({c.joinmore(shown, 4)}) keep every close off the "
            "train's pass, so each reruns its tests → commit, .gitignore or remove them")


CHECKS += (untracked,)

MAP_ROOM = 2000  # bytes: a few map lines; under this a split is due before the next close adds one


def map_room(p, briefs, now):
    """T-4057: MASTER.md or a docs/map shard within MAP_ROOM of the cap a Read opens whole (test_docs and doctor hold it):
    the next close that maps a module there goes red, so the split is named first."""
    out, near = [], {}
    for path in [os.path.join(p.root, "MASTER.md")] + c.map_shards(p.root):
        try:
            left = c.MAP_FILE_BYTES - os.path.getsize(path)
        except OSError:
            continue
        rel = os.path.relpath(path, p.root).replace(os.sep, "/")
        if left < MAP_ROOM:
            out.append(f"{rel} has {left} bytes left of its {c.MAP_FILE_BYTES}")
        elif left < MAP_LANES_ROOM:
            near[rel] = left
    adds = _lane_adds(p, briefs, near) if near else {}
    if adds is None:  # decision: unreadable lanes leave their room unknown, so each near file is named as unknown, never as none
        out += [f"{rel} has {left} bytes left of its {c.MAP_FILE_BYTES}: git could not read the accepted lanes, so the room "
                f"they take is unknown" for rel, left in near.items()]
        near, adds = {}, {}
    for rel, left in near.items():  # T-4411: room on the trunk, none once the accepted lanes land
        rows = adds.get(rel) or []
        total = sum(n for _, n in rows)
        if rows and (left - total < MAP_ROOM or left < MAP_NAME_ROOM):  # T-4562: a lane that grows it names the room
            tail = ("a train that carries them goes red" if left - total < MAP_ROOM
                    else f"{left - total} bytes left after them")
            out.append(f"{rel} has {left} bytes left of its {c.MAP_FILE_BYTES} and {len(rows)} accepted lane(s) add "
                       f"{total} ({', '.join(f'{i} {n}' for i, n in rows[:6])}{', …' if len(rows) > 6 else ''}): "
                       f"{tail}")
    return (" · ".join(out) + " → split it: move a block of entries to a new docs/map shard and their MASTER.md index "
            "links with it") if out else None


MAP_LANES_ROOM = 10000  # bytes: only a file with less than this left on the trunk has its waiting lanes added up
MAP_NAME_ROOM = 4000  # bytes (T-4562): under this, an accepted lane that grows a map file gets the room it leaves named


def _lane_adds(p, briefs, rels):
    """T-4411: {map file: [(task id, bytes its lane adds)]} for the accepted lanes still open: each branch's blob sizes
    against its merge base with the trunk (three git calls a lane, only made when a file in `rels` is near its cap).
    The cap is checked on the trunk's tree; what waits to land filled files-lib-1.md past it twice in one afternoon."""
    def sizes(rev):
        rows = c.git_paths(c._git(p.root, "ls-tree", "-lz", rev, "--", *sorted(rels), timeout=10, fail=None))
        if rows is None:  # None: the caller can't say what the lane adds
            return None
        got = {}
        for line in rows:
            head, _, path = line.partition("\t")
            size = head.split()[-1] if head.split() else ""
            if size.isdigit():
                got[path] = int(size)
        return got
    out = {}
    for b in briefs:
        branch = b.meta.get("lane_branch")
        if not branch or not b.meta.get("accepted_at") or b.status in c.CLOSED:
            continue
        base = c._git(p.root, "merge-base", "HEAD", branch, timeout=10, fail=None)
        if base is None:  # decision: an unknown base can't show what the lane adds, so the caller names the room unknown
            return None
        base = base.strip()
        if not base:
            continue
        was, now = sizes(base), sizes(branch)
        if was is None or now is None:
            return None
        for rel in rels:
            n = now.get(rel, 0) - was.get(rel, 0)
            if n > 0:
                out.setdefault(rel, []).append((b.id, n))
    return out


CHECKS += (map_room,)


def cpu_goal(p, briefs, now):
    """T-3592: the session's 10-minute CPU average over the goal (10% of the machine), with the top consumer."""
    from sampo import cpu
    return cpu.goal_line(p, now)


CHECKS += (cpu_goal,)


def usage_burn(p, briefs, now):
    """T-4118: the usage-burn scan's run-out forecast (cost.burn_findings, state/burn.json, the last day): burn.json
    said 'on pace to run out 93 h before its reset' for hours and nothing told the user (the steer audit, T-4115).
    T-5709: the forecast's one freshness rule (targets.run_out_forecast); it files a discovered task once a day, and leads."""
    from sampo import targets
    r = targets.run_out_forecast(now)
    if r is None or r[0] is None:
        return None
    text, hours = r
    if targets.filed_recently(p, "usage_run_out", now) or hours is None:
        return Hit(text, tell=True, lead=True)  # filed today already, or no hours to file with: said, not filed
    top = re.search(r"top consumer (.+?) \d+% of tokens", text)  # T-14059: the title names the cause, not just the hours
    title = f"{targets.PREFIX}usage_run_out {hours:g} h before reset" + (f", top consumer {top.group(1)}" if top else "")
    return Hit(text, action=_fm("capture", "--source", "discovered", title), tell=True, lead=True, target="usage_run_out")


def _over(r):
    """How far past its target a regressed row is, as a fraction of the target (the worst leads)."""
    return (r["actual"] - r["target"]) / (abs(r["target"]) or 1)


def watchdog_note(p, briefs, now):
    """T-6859: the throughput watchdog's note from its last tick (a regressed outcome and the stage it names, or a stage
    alarm): a lead line in sampo next, no action. It is the one place the lead hears the watchdog, so it is not an inbox item."""
    from sampo import watchdog
    text = watchdog.note(p, now)
    return Hit(c.fit(c.plain(text), 300), lead=True) if text else None


def targets_regressed(p, briefs, now):
    """T-5709: a firm outcome target (plugin/data/targets.json) past its target files a discovered task with its numbers,
    once a day per target, and leads sampo next. A provisional one only tells (no action, no lead): its target is a
    starting value, except the CPU one (T-5736), which leads with its largest share as the next fix's pick. Usage run-out
    is usage_burn's (it files its own, above); turn_waste is turn_waste_fix's (T-5731)."""
    from sampo import targets
    targets.refresh(p, now)
    rows = [r for r in targets.evaluate(p, now)
            if r["status"] == "regressed" and r["name"] not in ("usage_run_out", "turn_waste")  # each files its own
            and not targets.filed_recently(p, r["name"], now)]
    firm = [r for r in rows if not r["provisional"]]
    if firm:
        worst = max(firm, key=_over)
        title = targets.title(worst)
        open_ = targets.open_capture(briefs, worst["name"])  # T-9063: still open → escalate it, file no second one
        if open_:
            return Hit(title, action=_fm("task", "escalate", open_.id, title), lead=True, target=worst["name"])
        return Hit(title, action=_fm("capture", "--source", "discovered", title), lead=True, target=worst["name"])
    # T-5736: the CPU target leads when it is past, its title naming the largest share the next fix should cut: once a day
    # (rows already skip a target filed in the last day; act's _may_file records the filing), and the other provisional
    # rows tell as before. T-9063: the claim used to be taken here too, so act's own claim refused the pick: never filed
    cpu = [r for r in rows if r["name"] == "cpu_per_lane"]
    if cpu:  # a led pick files its fix (a lead with no action is no pick); the title names the share to cut
        title = targets.title(cpu[0])
        open_ = targets.open_capture(briefs, "cpu_per_lane")  # T-9063: still open → escalate it, as the firm targets do
        argv = _fm("task", "escalate", open_.id, title) if open_ else _fm("capture", "--source", "discovered", title)
        return Hit(title, action=argv, tell=True, lead=True, target="cpu_per_lane")
    rest = [r for r in rows if r["name"] != "cpu_per_lane"]
    return Hit(targets.title(max(rest, key=_over)), tell=True) if rest else None


def _pending_waste(briefs, cause, label):
    """T-14673. A changing count alone need not create a daily backlog. Require a generated request with the same cause
    and leading label. An assigned brief, or one whose request now asks for something else, stands alone. T-8831: an escalated, scoped or batched one still counts (it is
    the open record of this cause), so a second is not filed beside it."""
    if cause == "guard_refusal" and not label:
        label = "unlabelled"  # targets.turn_waste_title's spelling for a still-unknown refusal
    if not label or cause not in c.TURN_WASTE_CAUSES:
        return None
    top = re.escape(label)
    if cause == "guard_refusal" and label.startswith("category "):
        # T-14777: these labels used to be empty. Only the old unlabelled title can stand for any category.
        top = rf"(?:{top}|unlabelled)"
    detail = rf"(?:{top}|[0-9]+ (?:sampo verbs|labels)(?:, most {top}| \({top} [0-9]+ of [0-9]+\)))"
    pattern = rf"Turns lost to {cause} behind {detail}: [0-9]+ in a day"
    if cause == "guard_refusal":
        pattern += rf"|guard_refusal · [0-9]+ events in a day · {detail}"
    for b in briefs:
        if not re.fullmatch(pattern, b.title):
            continue
        if any(b.meta.get(k) for k in ("owner", "builder", "lane", "lane_branch")):  # assigned work stands alone
            continue
        if not b.section("Raw request").strip().startswith(f"> {b.title}"):  # another goal under the old title hides other work
            continue
        return b
    return None


def turn_waste_fix(p, briefs, now):
    """T-5731. File the highest-count eligible cause once a day, across all labels. The daily
    threshold applies to the total. Keep failing calls' error text out of the title and sampo next."""
    from sampo import targets
    prior = candidates = None
    for cause, total, rows in targets.turn_waste_causes(p):
        if total < targets.TURN_WASTE_FIX_AT:
            break
        key = targets.turn_waste_key({"cause": cause, "what": ""})
        if targets.filed_recently(p, key, now):
            continue
        title = targets.turn_waste_title(cause, total, rows)
        if candidates is None:
            candidates = [b for b in briefs or () if b.status == "captured" and b.meta.get("source") == "discovered"
                          and b.meta.get("asked") == "derived" and b.type == "FIX"]
        if b := _pending_waste(candidates, cause, rows[0]["what"]):
            prior = prior or f"{b.id} tracks {title}"
            continue
        line = f"{title} · {prior}" if prior else title
        return Hit(line, action=_fm("capture", "--source", "discovered", "--type", "FIX", title), lead=True, target=key)
    return Hit(prior, lead=True) if prior else None


CHECKS += (turn_waste_fix,)  # T-5731: its own line, so other lanes' checks join the tuple without a conflict


def stale_beats(p, briefs, now):
    """T-4118: a background job's heartbeat (fm run, the merge loop) past its next beat: it stopped without a word."""
    if not next(glob.iglob(os.path.join(glob.escape(p.dir), "heartbeat-*.json")), None):
        return None
    from sampo import serve
    late = serve.stale_beats(p, now)
    return Hit("stale heartbeat: " + ", ".join(n for n, _ in late) + " → see whether it died", tell=True) if late else None


def stale_stats(p, briefs, now):
    """T-4868: the homepage's stats (site/data/stats.json) more than 2 days old: the daily refresh stalled for two weeks
    once and nothing said so. Told, so the session that sees it looks at sampo genesis."""
    if not os.path.isfile(os.path.join(p.root, "site", "stats.py")):
        return None
    from sampo import rune
    line = rune.stats_alarm(p, time.strftime("%Y-%m-%d", time.localtime(now)))
    return Hit(line, tell=True) if line else None


def pause_lingers(p, briefs, now):
    """T-4190: a pause that has outlasted its welcome, with who set it. A session's own pause is told (it lifts it with
    sampo pause off: it was the one that set it); the user's is only named, after an hour, and stays theirs."""
    info = c.pause_info()
    if not info:
        return None
    try:
        age = now - calendar.timegm(time.strptime(info["at"], "%Y-%m-%dT%H:%M:%SZ"))
    except (ValueError, OverflowError):
        return None
    if info["by"] == "agent":
        return Hit(f"{c.pause_line(info)}, {_age(age)} ago → lift it if it has done its job", tell=True) \
            if age >= PAUSE_AGENT_MIN * 60 else None
    return f"{c.pause_line(info)}, {_age(age)} ago" if age >= 3600 else None


PAUSE_AGENT_MIN = 10  # a session's own pause told after this many minutes


DISK_TIDY_BACKOFF_S = 3600


def _disk_tidy_allowed(p):
    """Only an explicit grant for the main checkout of this project can enable closed-lane cleanup."""
    if not p.slug or c.env_get("SAMPO_DISK_TIDY") != p.slug or p.lane or c.panicked():
        return False
    try:
        meta = c.read_meta(p)
    except (OSError, c.CorruptState):
        return False
    return (isinstance(meta, dict) and meta.get("slug") == p.slug and meta.get("path") == p.root
            and not meta.get("paused") and not meta.get("sensitive"))


DISK_KEEP_BYTES = 12e9  # T-13538: under this much free the keeper sweeps finished lanes (tidy --finished), before the fail


def disk_low(p, briefs, now):
    """T-4543: under 5 GB free (a doctor fail): hooks, tests and builders fail writing. A warn is doctor's to show; only
    a fail reaches the Next line, with what tidy would free of this project's finished lanes. Told once a day.
    T-13538: under DISK_KEEP_BYTES the keeper acts (tidy --apply --finished), with the same hourly backoff."""
    from sampo import lanes as slanes
    try:
        u = slanes.disk_usage()
    except OSError:
        return None
    fail = slanes.disk_level(u) == "fail"
    if not fail and u.free >= DISK_KEEP_BYTES:
        return None
    held = _disk_held(p, briefs, now)
    # T-13538: the flag matches the level the keeper acts at: under the fail floor, closed tasks' lanes (--lanes-only, the
    # one _spawn runs there); under DISK_KEEP_BYTES, the clean worktrees of finished lanes (--finished). Each runs only its own.
    flag, what = ("--lanes-only", "closed tasks' lanes") if fail else ("--finished", "clean worktrees of finished lanes")
    action = _fm("tidy", "--apply", flag) if _disk_tidy_allowed(p) else None
    return Hit(f"disk: {u.free / 1e9:.0f} GB free ({100 * u.free / u.total:.0f}%): writes fail when it fills{held} "
               f"→ sampo tidy --apply {flag} removes {what}, then sampo doctor names the rest", tell=fail,
               level=int(fail), action=action, backoff=DISK_TIDY_BACKOFF_S,
               stamps="acted" if fail else "kept")  # T-13538: the keeper's sweeps never spend the fail level's


def _disk_held(p, briefs, now):
    """"; N finished lanes hold X", or "" when none or when no scan may run. The scan walks worktrees (git per lane), and
    this runs from the Stop hook: at most one per CACHE_S, kept in a stamp written BEFORE the scan starts. When that
    stamp can't be written (the disk is full, which is when this runs) no scan runs at all: the bare disk reading, which
    needs no walk, is the line. The scan is itself bounded (lanes.finished's one deadline, 3 s here)."""
    from sampo import lanes as slanes
    path = os.path.join(p.dir, "disk_scan.json")
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        if 0 <= now - float(d["at"]) < CACHE_S:
            return str(d.get("held") or "")
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        pass
    try:
        c.write_atomic(path, json.dumps({"at": now, "held": ""}))
    except OSError:
        return ""
    try:
        rows = slanes.reclaimables(p, briefs, budget=3)
    except (OSError, c.PolicyError, ValueError):
        rows = []
    held = f"; {len(rows)} finished lane{'s' if len(rows) != 1 else ''} hold {slanes.human(sum(r['bytes'] or 0 for r in rows))}" \
        if rows else ""
    try:
        c.write_atomic(path, json.dumps({"at": now, "held": held}))
    except OSError:
        pass
    return held


def box_disk(p, briefs, now):
    """T-5320: each box record past ten minutes gets one detached refresh. A box at disk fail is repaired by
    `sampo conductor remote repair` (each box under its own hourly stamp, see bus.box_repair); a paused box is named
    and not repaired."""
    from sampo import bus, lanes
    fail, paused = [], []
    for name in bus.remotes():
        bus.box_stale(name)
        h = bus.box_health(name)
        disk = h and h["disk"]
        if disk and disk["level"] == "fail":
            (paused if h["pause"] else fail).append(f"{name} ({lanes.human(disk['free'])} free)")
    if not fail and not paused:
        return None
    text = "box disk fail: " + ", ".join(fail or ["none to repair"])
    if paused:
        text += "; paused, not repaired: " + ", ".join(paused)
    return Hit(text, action=_fm("conductor", "remote", "repair") if fail else None, tell=not fail)


CHECKS += (usage_burn, stale_beats, stale_stats, pause_lingers, disk_low, box_disk)
CHECKS += (targets_regressed,)  # T-5709: its own line, so other lanes' checks join without a conflict
CHECKS += (watchdog_note,)  # T-6859: the watchdog's lead line, its own line for the same reason


def lines(p, briefs=None, now=None):
    """The checks' hits, cached CACHE_S and renewed at most once per REFRESH_RETRY_S (a hook calls this on every Stop). A check that can't read its source is
    skipped, never a crash."""
    return _ordered(p, briefs, now)


def split(p, briefs=None, now=None, *, pending=None):
    """(leads, others): the lines of lines() that lead (a firm regressed target, the run-out forecast) and the rest, each
    in lines()' order. sampo next puts the leads before its action and the others after it (T-5709)."""
    hits = _ordered(p, briefs, now, pending)
    return [h for h in hits if _lead(h)], [h for h in hits if not _lead(h)]


def _ordered(p, briefs, now, pending=None):
    now = time.time() if now is None else now
    cached, live = _cached(p, briefs, now, pending), _run(LIVE, p, briefs, now)
    # T-5709: the leads first, the cached lines then the live ones (each group keeps its own order)
    return ([h for h in live if _lead(h)] + [h for h in cached if _lead(h)]
            + [h for h in cached if not _lead(h)] + [h for h in live if not _lead(h)])


def _run(checks, p, briefs, now, pending=None):
    out = []
    for check in checks:
        try:
            # T-2059. Reuse only this invocation's default quiet window. A failed scan stays unknown.
            if check in (landing_rate, orphaned_lanes, waiting_long):
                if pending is None:
                    from sampo import lanes
                    pending = lanes.awaiting_merge(p, briefs)
                hit = check(p, briefs, now, pending=pending)
            else:
                hit = check(p, briefs, now)
        except Exception:  # noqa: BLE001 — a check never costs the next action
            hit = None
        if hit:
            if isinstance(hit, Hit):
                hit.check = getattr(check, "__name__", "check")  # T-13969: the name a shown line is logged under
            out.append(hit)
    return out


def _cached_hit(x):
    """T-5709: a cached line {text, lead, check}; T-13969: check is the name the line was logged under."""
    h = Hit(x["text"], lead=x.get("lead"))
    h.check = x.get("check")
    return h


STALE_S = 3600  # T-15210: a saved pass older than this is not said again while its refresh runs
REFRESH_NOTE = "no recent lines are saved; a background refresh was started and its lines come on a later call"
PAUSED_NOTE = "no lines are saved, and a paused project starts no check: they come after sampo pause off"
REFRESH_LOCK = "selfcheck.refresh.lock"
REFRESH_STAMP = "selfcheck.refresh.stamp"
REFRESH_RETRY_S = 900


def _refresh_later(p, now):
    """T-15210: start one detached pass (nice 10) that saves the lines, unless one runs or began under REFRESH_RETRY_S
    ago. The pass took 206 s on 2026-12-27, longer than its callers wait, so it was never saved and every next and every
    Stop began it again. False when the caller has to run the pass itself: background work is off, or the process or its
    stamp can't be made."""
    if os.environ.get("FOREMAN_NO_BACKGROUND") or c.launch_paused(p):
        return False
    lock = os.path.join(p.dir, REFRESH_LOCK)
    held = c.lock_hold(lock, blocking=False)
    if not held:
        # T-15210 review: None is a refresh holding the lock (True: it saves the lines), or a folder that can't be written or
        # has no locks (False: this process runs the pass and says its lines, as before the background refresh)
        return c.lock_held(lock)
    try:
        stamp = os.path.join(p.dir, REFRESH_STAMP)
        try:
            with open(stamp, encoding="utf-8") as f:
                if 0 <= now - float(f.read()) < REFRESH_RETRY_S:
                    return True
        except (OSError, ValueError):
            pass
        c.write_atomic(stamp, repr(now), durable=False)
        # -I: no cwd on sys.path, so a module planted in the user's repo can't shadow the stdlib (T-6343)
        c.reap_later(subprocess.Popen(
            [sys.executable, "-I", "-c", "import os, sys; os.nice(10); sys.path.insert(0, sys.argv[1]); "
             "from sampo import selfcheck; selfcheck.refresh_main(sys.argv[2])",
             os.path.dirname(os.path.dirname(os.path.abspath(__file__))), p.slug],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
            cwd=os.sep, env=c.detached_env()))
        return True
    except OSError:
        with contextlib.suppress(OSError):  # nothing was started: the next call may try, and is not told of a refresh
            os.unlink(os.path.join(p.dir, REFRESH_STAMP))
        return False
    finally:
        held.close()


def refresh_main(slug):
    """What _refresh_later's process runs: one pass, saved for the next caller. The lock is held until it ends."""
    p = c.project_by_slug(slug)
    held = p and c.lock_hold(os.path.join(p.dir, REFRESH_LOCK))  # waits: the process that started it may still hold it
    if held:
        with held:
            if _saved_age(p, time.time()) >= CACHE_S:
                _pass(p, None, time.time())


def _saved_age(p, now):
    """Seconds since the saved pass began; infinite with none, or one from the future."""
    try:
        with open(os.path.join(p.dir, "selfcheck.json"), encoding="utf-8") as f:
            age = now - float(json.load(f)["at"])
        return age if age >= 0 else float("inf")
    except (OSError, ValueError, TypeError, KeyError):
        return float("inf")


def _cached(p, briefs, now, pending=None):
    try:
        with open(os.path.join(p.dir, "selfcheck.json"), encoding="utf-8") as f:
            d = json.load(f)
        age = now - float(d.get("at", 0))
        # T-5709: a line is {text, lead}; an older cache's plain string is a line that leads nothing
        saved = [_cached_hit(x) if isinstance(x, dict) else Hit(str(x))
                 for x in d.get("lines") or [] if isinstance(x, (dict, str))]
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        saved, age = [], float("inf")  # none yet, or a broken one: a refresh saves the first as it saves the next
    if 0 <= age < CACHE_S:
        return saved
    if c.launch_paused(p):  # a paused project starts no pass, and nobody waits minutes for one
        return saved if age != float("inf") else [Hit(PAUSED_NOTE)]
    if age < 0:  # the clock was set back: how old they are is unknown, so they stand until the refresh is in
        return saved if _refresh_later(p, now) else _pass(p, briefs, now, pending)
    if _refresh_later(p, now):
        if 0 <= age < STALE_S:
            return saved
        # T-15210 review: a pass over an hour old, or none, keeps its leads (a firm regressed target, the run-out forecast)
        # and says the refresh is pending; a caller an hour or more after the last one saw nothing before this
        return [h for h in saved if _lead(h)] + [Hit(REFRESH_NOTE)]
    return _pass(p, briefs, now, pending)


def _pass(p, briefs, now, pending=None):
    """Run CHECKS and save their lines."""
    path = os.path.join(p.dir, "selfcheck.json")
    # next reports joined requests from its current snapshot in text and JSON. Caching a second copy
    # here would repeat it and keep an old warning alive for five minutes after a member passed.
    checks = (_ordinary_waiting if check is asks_waiting else check for check in CHECKS)
    out = _run(checks, p, c.load_briefs(p) if briefs is None else briefs, now, pending)
    out.sort(key=lambda h: not _lead(h))  # T-5709: stable: the leads first, each group in the checks' order
    try:
        c.write_atomic(path, json.dumps({"at": now, "lines": [{"text": str(h), "lead": _lead(h),
                                                               "check": getattr(h, "check", None)} for h in out]}),
                       durable=False)
    except OSError:
        pass
    return out


LANE_YOUNG_S = 3600  # T-3540: a worktree this young with no task may be a builder's that hasn't run sampo focus yet


def leftover_lanes(p, briefs, now):
    """T-3540: lanes whose task closed and lanes with no task, still on disk. On 2026-11-06 13 closed tasks' lanes and
    11 taskless ones (old /tmp scratch worktrees, ../foreman.draft folders) sat among 126, and nothing said so until
    the user asked."""
    from sampo import lanes as slanes
    closed, loose = [], 0
    for path, _branch, tasks in slanes.listing(c.main_worktree(p.root) or p.root, briefs):
        if tasks:
            if all(b.status in c.CLOSED for b in tasks):
                closed.append(tasks[0].id)
            continue
        try:  # .git (a file in a linked worktree) is written once, when the worktree is made
            young = now - os.stat(os.path.join(path, ".git")).st_mtime < LANE_YOUNG_S
        except OSError:
            young = False  # a folder deleted by hand: its registration is left over too
        loose += not young
    if not closed and not loose:
        return None
    parts = ([f"closed: {c.joinmore(sorted(closed), 5)}"] if closed else []) + ([f"no task: {loose}"] if loose else [])
    n = len(closed) + loose
    return (f"{n} lane{'s' if n > 1 else ''} outlived their task ({'; '.join(parts)}) → sampo lane rm ID --why … or "
            f"sampo tidy" + ("; git worktree remove PATH for one with no task (sampo lane list names it)" if loose else ""))


def long_background(p, briefs, now):
    """T-3540: background jobs the Stop hook saw running past LONG_JOB_S that are still listed LONG_JOB_S after their
    agent reported (its SubagentStop in the ledger): four builders stayed listed 8-18 h after reporting, held by
    watchers they had started, and nothing said so. The drive state's since (each job first seen running) counts only
    as of a session's last Stop (since_at) within LONG_JOB_S, so a session that ended says nothing."""
    from sampo import hooks
    try:
        with open(os.path.join(p.dir, "gate.json"), encoding="utf-8") as f:
            drive = json.load(f).get("drive") or {}
    except (OSError, ValueError, AttributeError):
        return None
    seen = {}  # job id: (first seen running, as of)
    for d in drive.values():
        at = float(d.get("since_at") or 0) if isinstance(d, dict) else 0
        if 0 <= now - at < hooks.LONG_JOB_S:
            seen.update({k: (float(t), at) for k, t in (d.get("since") or {}).items()})
    if not seen:
        return None
    # a report can come before the first Stop that listed it: BG_WAIT_S further back; a service listed for days: 2 days
    first = max(min(t for t, _ in seen.values()) - hooks.BG_WAIT_S, now - 2 * 86400)  # (~2.5 MB of ledger a day)
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(first))
    reported = {}  # ponytail: a resumed agent (SendMessage) working past its old report reads as alive after it
    for e in c.ledger_events(p, ("subagent",), since=since):
        d, ts = e.get("data") or {}, c.parse_ts(e.get("ts"))
        if d.get("agent_id") in seen and ts:
            reported[d["agent_id"]] = (ts.timestamp(), str(d.get("agent_type") or "agent").rpartition(":")[2])
    rows = []
    for k, (r, kind) in reported.items():
        t0, at = seen[k]
        if min(at - r, at - t0) >= hooks.LONG_JOB_S:  # listed this long, and this long after its report
            rows.append((at - r, k, kind))
    rows.sort(key=lambda r: -r[0])  # the longest first; a tie keeps the reports' order
    if not rows:
        return None
    lo, hi = _age(rows[-1][0]), _age(rows[0][0])
    span = lo if lo == hi else f"{lo.removesuffix(' h')}-{hi}" if lo.endswith(" h") else f"{lo}-{hi}"
    return (f"{len(rows)} background job{'s' if len(rows) > 1 else ''} alive {span} after their agent reported: "
            + c.joinmore([f"{k} ({kind}, {_age(a)})" for a, k, kind in rows], 4)
            + " → stop them (TaskStop ID) and end the watchers they started")


CHECKS += (leftover_lanes, long_background)  # its own line: other lanes' checks join the tuple without a conflict


def feature_fit(p, briefs, now):
    """T-3499: "how can we make all sampo commands and features be used effectively? I shouldn't even need to ask":
    the top 2 features sampo usage counts unused whose situation holds now (fits.PROBES), each with its numbers."""
    from sampo import fits
    got = fits.hits(p, briefs, now)
    return "unused, and fits now: " + c.joinmore(got, 2, " · ") if got else None


CHECKS += (feature_fit,)  # its own line: another lane's check joins the tuple above without a conflict


def dead_feature(p, briefs, now):
    """T-5710: a feature that declared a real-use signal, landed 7 or more days ago, and has no real use in the last 14
    days: one 'Wire or retire: X' capture a day, the worst first (deadfeatures.hit: a card counts its real calls only)."""
    from sampo import deadfeatures
    return deadfeatures.hit(p, briefs, now)


CHECKS += (dead_feature,)  # its own line: another lane's check joins the tuple above without a conflict

# T-3123 part 2: a turn-end check per class of miss the user points out (selfaware.CLASSES), each naming its numbers
STALL_H, WORKAROUND_H, WAIT_LONG_MIN, SILENT_MIN = 1, 1, 30, 20  # T-14536: two ten-minute checks with no progress
STORE_ITEMS, BACKLOG_DAYS, CLEAR_DAYS, BACKLOG_MIN = 500, 3, 7, 3  # a store over 500; asks open vs. landings of 3 days
PAGE_SOURCES = ("web/live/*.js", "web/live/*.html", "lib/sampo/serve.py", "lib/sampo/live.py", "lib/sampo/page.py",
                "lib/sampo/panels.py")  # the code behind the pages, under the plugin folder
PAGE_READ = 2 << 20  # one page source's bytes read; a store named past it reads as unlisted (the tell is an advice)
STORE_SCAN = 64 << 20  # bytes of one store read for its item count: it stops at STORE_ITEMS lines


def _iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def _mins(secs):
    return f"{secs / 60:.0f} min"


def _user_asks(p, briefs):
    """The user's own open tasks (a Sampo note or the tower's own is not one): the read open_asks does, without its ages."""
    from sampo import foresight
    tower = foresight._tower_ids(p)
    return [b for b in briefs if b.meta.get("source") == "user" and b.status in OPEN and b.id not in tower
            and not c.is_noted(b)]


def _since(b, key, now):
    """Seconds since the brief's meta[key] (a ts), or None when it has none."""
    t = c.parse_ts(str(b.meta.get(key) or ""))
    return now - t.timestamp() if t else None


def stalled_asks(p, briefs, now):
    """T-3123 (stalled): "why isn't X done yet": the user's tasks no step, log or evidence has touched for STALL_H hour or
    more (within ASK_DAYS days), longest first, each with its minutes: the age of the last change to its brief."""
    rows = []
    for b in _user_asks(p, briefs):
        idle = _since(b, "updated", now)
        if idle is not None and STALL_H * 3600 <= idle <= ASK_DAYS * 86400:
            rows.append((idle, b))
    if not rows:
        return None
    rows.sort(key=lambda r: -r[0])
    shown = [f"{b.id} ({_age(idle)}, {b.status})" for idle, b in rows[:3]]
    return Hit(f"{len(rows)} of the user's tasks unmoved {STALL_H} h or more; longest: " + "; ".join(shown)
               + " → move the longest (a step, a lane) or say what it waits on", tell=True, level=len(rows) // 5)


def workaround_unfiled(p, briefs, now):
    """T-3123 (unfiled): a scratch script that calls a sampo verb (a turn_waste workaround_script row) stands in for a
    refusal or a gap; "are you also tracking the workarounds you come across" is the ask. The scripts of the last
    WORKAROUND_H hour with no capture in the ledger since the first of them."""
    since = _iso(now - WORKAROUND_H * 3600)
    c.flush_turn_waste(p)
    rows = [e for e in c.ledger_events(p, ("turn_waste",), since=since) if (e.get("data") or {}).get("cause") == "workaround_script"]
    if not rows or c.ledger_events(p, ("capture",), since=min(str(e.get("ts")) for e in rows)):
        return None
    verbs = collections.Counter(c.plain(str((e.get("data") or {}).get("what") or "?")) for e in rows)  # T-13969: printed as-is
    n = len(rows)
    return Hit(f"{n} script{'s' if n > 1 else ''} routed around sampo verbs ({c.joinmore([f'{v} x{k}' for v, k in verbs.most_common()], 3)}) "
               f"in the last {WORKAROUND_H} h and nothing was captured since → capture what each stood in for "
               "(sampo capture --source discovered)", tell=True, level=n // 3)


def waiting_long(p, briefs, now, *, pending=None):
    """T-3123 (unmeasured): "how can we speed up the merge queue": a finished lane that waits WAIT_LONG_MIN minutes or
    more on a merge (since its builder returned), and a free builder slot beside a planned ask of the user's that waited as
    long, each with its minutes."""
    from sampo import hooks
    from sampo import lanes as slanes
    by_id = {b.id: b for b in briefs}
    waiting = slanes.awaiting_merge(p, briefs) if pending is None else pending
    waits = [w for i in waiting if i in by_id
             and (w := _since(by_id[i], "builder_returned", now)) is not None and w >= WAIT_LONG_MIN * 60]
    parts = []
    if waits:
        n = len(waits)
        parts.append(f"{n} finished lane waits {_mins(max(waits))} on a merge" if n == 1
                     else f"{n} finished lanes wait up to {_mins(max(waits))} on a merge")
    if hooks.lanes_free(briefs, p):
        idle = [(w, b) for b in _user_asks(p, briefs) if b.status == "planned"
                and (w := _since(b, "updated", now)) is not None and w >= WAIT_LONG_MIN * 60]
        if idle:
            w, b = max(idle, key=lambda r: r[0])
            parts.append(f"a builder slot is free and {b.id} ({_mins(w)}, planned) waits for one")
    if not parts:
        return None
    return Hit("; ".join(parts) + " → sampo lane land, sampo lane brief ID", tell=True, level=len(parts))


def _page_text():
    """What the pages' code says, for a store's name to be found in: the PAGE_SOURCES files, each read to PAGE_READ bytes."""
    out = []
    for pat in PAGE_SOURCES:
        for path in sorted(glob.glob(os.path.join(c.PLUGIN_ROOT, pat))):
            try:
                with open(path, "rb") as f:
                    out.append(f.read(PAGE_READ).decode("utf-8", "replace"))
            except OSError:
                pass
    return "\n".join(out)


def _lines_over(path, items):
    """Whether the file holds more than `items` lines: read in chunks, stopping at the count or STORE_SCAN bytes."""
    n = read = 0
    with open(path, "rb") as f:
        while read < STORE_SCAN and (chunk := f.read(1 << 16)):
            read += len(chunk)
            n += chunk.count(b"\n")
            if n > items:
                return True
    return False


def unviewed_store(p, briefs, now):
    """T-3123 (invisible): "how can I view all of the X": a store (a project's .jsonl file) of over STORE_ITEMS items that
    no page's code names (by its file stem), with its size. Only the files' first lines are counted, past their size
    minimum, so a big ledger costs a few chunk reads."""
    try:
        names = sorted(n for n in os.listdir(p.dir) if n.endswith(".jsonl") and not n.startswith("turn_waste.pending."))
    except OSError:
        return None
    big = []
    for n in names:
        path = os.path.join(p.dir, n)
        try:
            size = os.stat(path).st_size
            if size > STORE_ITEMS * 2 and _lines_over(path, STORE_ITEMS):  # an item is at least 2 bytes: a smaller file is under
                big.append((n, size))
        except OSError:
            continue
    if not big:
        return None
    text = _page_text()
    unlisted = [(n, s) for n, s in big if n[:-len(".jsonl")] not in text]
    if not unlisted:
        return None
    return Hit(f"{len(unlisted)} store{'s' if len(unlisted) > 1 else ''} over {STORE_ITEMS} items that no page lists: "
               + c.joinmore([f"{n} ({s / 1024:.0f} KB)" for n, s in unlisted], 3)
               + " → list it on a page (sampo ui) or retire it", tell=True, level=len(unlisted) // 3)


def backlog_rate(p, briefs, now):
    """T-3123 (unreachable): the target "the user's open asks cleared within CLEAR_DAYS days", at the measured rate of
    landings over the last BACKLOG_DAYS days: with BACKLOG_MIN asks or more open, none landed or the days they take past
    the target is named with both numbers."""
    asks = _user_asks(p, briefs)
    if len(asks) < BACKLOG_MIN:
        return None
    since = _iso(now - BACKLOG_DAYS * 86400)
    from sampo import concerns  # T-7779: a merge later undone is no landing
    landed = concerns.landed_tasks(c.ledger_events(p, ("lane_merge",), since=since))
    n = len(asks)
    tail = " → land the finished lanes (sampo lane land), start the planned ones, or drop what is not wanted"
    if not landed:
        return Hit(f"{n} of the user's asks are open and none landed in the last {BACKLOG_DAYS} days" + tail, tell=True)
    rate = len(landed) / BACKLOG_DAYS
    days = n / rate
    if days <= CLEAR_DAYS:
        return None
    return Hit(f"{n} of the user's asks are open and {len(landed)} landed in {BACKLOG_DAYS} days ({rate:.1f} a day): "
               f"{n} asks take ~{days:.0f} days, past {CLEAR_DAYS}" + tail, tell=True, level=int(days) // 10)


def silent_jobs(p, briefs, now):
    """T-3123 (dead): "is it stuck": a builder still running (hooks._running's every-session pass) whose own last tool call
    in this project, in events.jsonl's newest rows, was SILENT_MIN minutes ago or more. A builder with no call of its own
    in them, or only another project's, is not named: nothing says whose it is."""
    from sampo import hooks
    running = {}
    hooks._running(None, every=running)
    if not running:
        return None
    last = {}
    for e in c._tail_matches(os.path.join(c.state_dir(), "events.jsonl"), 4000, re.compile(rb'"agent_id"')):
        t = c.parse_ts(e.get("ts")) if isinstance(e, dict) else None
        if t and e.get("agent_id") in running and e.get("project") == p.slug:
            last[e["agent_id"]] = max(last.get(e["agent_id"], 0), t.timestamp())
    rows = []
    for k, at in last.items():
        began = c.parse_ts(str(running[k]))
        quiet = now - max(at, began.timestamp() if began else 0)
        if quiet >= SILENT_MIN * 60:
            rows.append((quiet, k))
    if not rows:
        return None
    rows.sort(reverse=True)
    n = len(rows)
    return Hit(f"{n} running builder{'s' if n > 1 else ''} silent {SILENT_MIN}+ min: "
               + c.joinmore([f"{k} ({_mins(q)})" for q, k in rows], 3)
               + " → ask for a progress update with SendMessage. If a background check vanished, rerun it in the foreground.",
               tell=True, level=n // 2)


def stalled_work(p, briefs, now):
    """T-5231. Report work quiet past its normal gap only while there is an agent to help."""
    from types import SimpleNamespace
    from sampo import bus, lanes, steward_stall as watch
    active = {b.id: b for b in briefs if b.status in c.ACTIVE_STATUS}
    args = SimpleNamespace(top=1 << 30,  # every row: the filters below pick, and a cut before them would hide a stall
                           task_states={tid: b.status for tid, b in active.items()})
    rows = watch.stalled(p, args)
    candidates = {}
    for r in rows:
        if r["kind_of"] != "task" or r["silent_s"] <= r["threshold_s"]:
            continue
        b = active.get(r["id"])
        if not b or not re.fullmatch(r"T-[0-9]+", b.id) or lanes._builder_returned(b):
            continue
        # A new builder may have started since the last ledger row. It has no measured gap yet.
        launch = c.parse_ts(b.meta.get("builder") or "")
        last = c.parse_ts(r["last_ts"])
        if launch and (not last or launch > last):
            continue
        if bus.proc_state(b.meta.get("builder_proc")) == "alive":
            candidates[b.id] = b
    held = [b for b in candidates.values() if b.meta.get("lane")]
    named = lanes.stalled(p, held) if held else {}
    notices = {}
    for r in rows:
        ident, kind = r["id"], r["kind_of"]
        if r["silent_s"] <= r["threshold_s"]:
            continue
        if kind == "session" and (r.get("state") == "live" or "state" not in r and watch.live_session(ident)):
            action = "message the agent to check where it is waiting"
        elif kind == "task" and ident in candidates and ident not in named:
            action = (f"sampo lane recover {ident}" if candidates[ident].meta.get("lane")
                      else f'sampo task block {ident} "builder quiet past the stall threshold"')
        else:
            continue
        usual = f"{r['usual_s']}s" if r["usual_s"] is not None and r["basis"] == "history" else "unknown"
        name = c.fit(c.plain(ident), 72)
        # The quiet interval gets longer each sweep. Its start, unlike its length or order, stays fixed.
        key = json.dumps([kind, ident, r["last_ts"]])
        notices[key] = (f"{kind} {name} quiet {r['silent_s']}s (usual {usual}, threshold {r['threshold_s']}s) "
                        f"→ {action}")
    if notices:
        return Hit("\n".join(notices.values()), tell=True, notices=notices)
    return None


CHECKS += (stalled_asks, workaround_unfiled, waiting_long, unviewed_store, backlog_rate, silent_jobs)
CHECKS += (stalled_work,)
# T-3123: the checks that answer each class of miss (selfaware.CLASSES: stalled ... dead), a test holds every class covered
MISS_CLASS = {"stalled": ("stalled_asks", "asks_waiting"), "unfiled": ("workaround_unfiled", "turn_waste_fix"),
              "unmeasured": ("waiting_long", "landing_rate"), "invisible": ("unviewed_store",),
              "unreachable": ("backlog_rate", "targets_regressed"), "unused": ("feature_fit", "dead_feature"),
              "dead": ("silent_jobs", "long_background")}

# T-4118: findings act or tell, with drive on or off (night.tick runs act: the Stop hook's sweep and the hourly timer).
# An action runs detached at most once per ACT_BACKOFF_S and ACT_PER_DAY times a day per check; a tell, an action that
# couldn't start, or one whose finding outlives ESCALATE_S reaches the user once a day per check, sooner only when its
# level rises. State per check in selfcheck-act.json; a resolved check keeps only when it was last told.
ACT_BACKOFF_S, ACT_PER_DAY, ESCALATE_S, TELL_EVERY_S = 1800, 3, 2 * 3600, 86400


def alerts(p, now=None, keep=5):
    """The last tells of the past day, oldest first, for the pane (fm ui --json alerts)."""
    cut = (now or time.time()) - TELL_EVERY_S
    rows = []
    try:
        with open(os.path.join(p.dir, "alerts.jsonl"), encoding="utf-8") as f:
            for ln in f.readlines()[-50:]:
                try:
                    r = json.loads(ln)
                    at = c.parse_ts(r["at"])
                    if at and at.timestamp() >= cut:
                        rows.append({"at": r["at"], "text": str(r["text"])[:300]})
                except (ValueError, KeyError, TypeError):
                    continue
    except OSError:
        return []
    return rows[-keep:]


def notify(p, text):
    """The user's notify command (sampo notify), else a desktop notification where a display exists; always a row in
    alerts.jsonl for the pane."""
    try:
        c.append_line(os.path.join(p.dir, "alerts.jsonl"), json.dumps({"at": c.now(), "text": c.plain(text)}) + "\n")
    except OSError:
        pass
    deliver(p, text)


def deliver(p, text):
    """notify's slow half: the user's notify command (30 s) or notify-send (10 s), no alerts.jsonl row."""
    if c.read_meta(p).get("notify"):
        from sampo import serve
        serve._notify(p, text)
        return
    import shutil
    import subprocess
    if os.environ.get("FOREMAN_NO_BACKGROUND"):
        return  # tests: never a popup on the desktop running the suite
    if shutil.which("notify-send") and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        try:
            subprocess.run(["notify-send", "Sampo", c.plain(text)[:300]], timeout=10, stdin=subprocess.DEVNULL,
                           capture_output=True)
        except (OSError, subprocess.SubprocessError):
            pass


def _spawn(p, argv):
    """argv detached at nice 19 (the desktop first), its pid, or None when it couldn't start."""
    if os.environ.get("FOREMAN_NO_BACKGROUND"):
        return None
    if argv in (_fm("tidy", "--apply", "--lanes-only"), _fm("tidy", "--apply", "--finished")):
        # A pinned reading exercises the decision with an injected spawn only. Check permission, pause and
        # the actual pressure again here, after the scan and the durable reservation. T-13538: the keeper's
        # argv (--finished) runs under DISK_KEEP_BYTES, the closed-lane one under the fail floor.
        from sampo import lanes
        floor = DISK_KEEP_BYTES if argv == _fm("tidy", "--apply", "--finished") else lanes.DISK_FAIL_BYTES
        if lanes.disk_pinned() or not _disk_tidy_allowed(p):
            return None
        try:
            if lanes.disk_usage().free >= floor:
                return None
        except OSError:
            return None
    import subprocess
    try:
        return subprocess.Popen(["nice", "-n", "19", *argv], cwd=p.root, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True).pid
    except OSError:
        return None


_DELIVER_PY = ("import sys; sys.path.insert(0, sys.argv[1]); from sampo import core as c, selfcheck; "
               "p = c.find_project(sys.argv[2]); p and selfcheck.deliver(p, sys.argv[3])")


def notify_detached(p, text):
    """notify for a caller that must not wait (a hook): the alerts.jsonl row now, the desktop or the user's command (up to
    30 s) from a detached child at nice 19. No child where _spawn starts none (FOREMAN_NO_BACKGROUND): the row is it."""
    try:
        c.append_line(os.path.join(p.dir, "alerts.jsonl"), json.dumps({"at": c.now(), "text": c.plain(text)}) + "\n")
    except OSError:
        pass
    import sys
    lib = os.path.dirname(os.path.dirname(os.path.abspath(c.__file__)))
    _spawn(p, [sys.executable, "-I", "-c", _DELIVER_PY, lib, p.root, c.plain(text)[:300]])


def _may_file(p, hit, now):
    """A hit that files for an outcome target files only when that target has not filed in the last day. The record is
    written here, before the action runs: a capture that folds into another, or is held or refused, still counts (T-5709)."""
    target = getattr(hit, "target", None)
    if not target:
        return True
    from sampo import targets
    return targets.claim_filing(p, target, now)


def act(p, briefs=None, now=None, checks=None, spawn=_spawn, tell=notify):
    """Each hit's action run, or the user told, per the rules above: [(check, 'act' | 'tell', text)]. With `checks` (a
    subset), only those checks' state is judged: a check that did not run keeps its ledger and when its finding began."""
    now = time.time() if now is None else now
    briefs = c.load_briefs(p) if briefs is None else briefs
    hits = []
    # The automatic sweep runs in every managed project. Only Sampo's own
    # checkout can repair its routing and instrumentation. Keep these findings
    # as alerts elsewhere, including after the normal two-hour escalation.
    advisory = checks is None and not c.sampo_shape_checkout(p.root)
    for check in (CHECKS + LIVE if checks is None else checks):
        try:
            hit = check(p, briefs, now)
        except Exception:  # noqa: BLE001 — a check never costs the sweep
            continue  # A read failure does not prove resolution or clear the last reservation.
        if advisory and hit and check in (usage_burn, turn_waste_fix, targets_regressed):
            hit = Hit(str(hit), tell=True, level=getattr(hit, "level", 0))
        hits.append((getattr(check, "__name__", "check"), hit))
    # The minute tick and Stop sweep share this ledger. Do not hold its lease for a check or a slow notifier.
    # A tick that loses the race can try on its next pass.
    try:
        with c.lock(os.path.join(p.dir, "selfcheck-actions"), timeout=0):
            out = _act_locked(p, now, hits, spawn)
    except (c.LockTimeout, OSError):
        return []
    for _, kind, line in out:
        if kind == "tell":
            tell(p, line)
    return out


def _act_state(path):
    """Unreadable state might hide an existing reservation. Never treat it as a fresh allowance."""
    import stat

    def opener(name, flags):
        return os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)

    def unique(pairs):
        row = dict(pairs)
        if len(row) != len(pairs):
            raise ValueError("duplicate action state keys")
        return row

    try:
        with open(path, encoding="utf-8", opener=opener) as f:
            info = os.fstat(f.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                return None
            state = json.load(f, object_pairs_hook=unique)
    except FileNotFoundError:
        return {}
    except (ValueError, OSError, RecursionError):
        return None
    if not isinstance(state, dict):
        return None
    for row in state.values():
        if not isinstance(row, dict):
            return None
        times, kept, notices = row.get("acted", []), row.get("kept", []), row.get("notices", [])
        expiry = notices.values() if isinstance(notices, dict) else ()
        if (not isinstance(times, list) or not isinstance(kept, list) or not isinstance(notices, (list, dict))
                or any(not isinstance(k, str) for k in notices)
                or any(type(t) not in (int, float) or not 0 <= t < 2**63
                       for t in [*times, *kept, *expiry, *(row[k] for k in ("first", "told", "level") if k in row)])):
            return None
    return state


def action_state(p, briefs, now):
    """Explain a damaged reservation file even when its own action and tell path is unavailable."""
    if _act_state(os.path.join(p.dir, "selfcheck-act.json")) is None:
        return Hit("Self-check actions and alerts are on hold. Inspect selfcheck-act.json in project state "
                   "and restore the last valid reservations.", lead=True)
    return None


CHECKS += (action_state,)


def _act_locked(p, now, hits, spawn):
    path = os.path.join(p.dir, "selfcheck-act.json")
    st = _act_state(path)
    if st is None:
        return []
    out = []
    for k, hit in hits:
        if not hit:
            if k in st:
                # A momentary recovery must not erase the disk action's hourly or daily cap.
                keep = ("told", "level", "acted", "kept") if k == "disk_low" else ("told", "level")
                st[k] = {field: st[k][field] for field in (*keep, "notices") if field in st[k]}
            continue
        s = st.setdefault(k, {})
        if s.get("first") is None:
            s["first"] = now
        if notices := getattr(hit, "notices", None):
            from sampo.steward_stall import DORMANT_S
            # A lane warning or an unreadable marker can hide this interval temporarily. Keep its
            # identity until the steward can no longer report it. Older files contain just the keys.
            prior = s.get("notices", {})
            if isinstance(prior, list):
                prior = dict.fromkeys(prior, now + DORMANT_S)
            prior = {key: until for key, until in prior.items() if until > now}
            for key, line in notices.items():
                if key not in prior:
                    c.log_event(p, "self_tell", data={"check": k, "text": c.plain(line)[:300]})
                    out.append((k, "tell", line))
                    prior[key] = now + DORMANT_S
            s["notices"] = prior
            continue
        say, action = getattr(hit, "tell", False), getattr(hit, "action", None)
        if request := getattr(hit, "train_ship", None):
            # T-8117: a train may have advanced or lost its grant between the scan and this reservation.
            # The regular ship command still checks the grant and runs its release gates.
            if not _live_train(p) or _train_ship_ready(p) != request:
                continue
        if action:
            stamps = getattr(hit, "stamps", "acted")
            day = [t for t in s.get(stamps) or [] if now - t < 86400]
            wait = getattr(hit, "backoff", None) or ACT_BACKOFF_S
            if (not day or now - max(day) >= wait) and len(day) < ACT_PER_DAY and _may_file(p, hit, now):
                # Reserve before spawning. A full disk or an interrupted sweep must never cause a launch storm.
                s[stamps] = day + [now]
                try:
                    c.write_atomic(path, json.dumps(st), mode=0o600)
                except OSError:
                    s[stamps] = day
                    continue
                day.append(now)
                pid = spawn(p, action)
                c.log_event(p, "self_act", data={"check": k, "cmd": c.cmd_for_log(" ".join(action), 200), "pid": pid})
                out.append((k, "act", str(hit)))
                say = say or pid is None
            s[stamps] = day
            say = say or (bool(day) and now - s["first"] >= ESCALATE_S)
        elif getattr(hit, "lead", False) and now - s["first"] >= ESCALATE_S and s.get("filed") != s["first"]:
            # T-14210: a lead held two hours with no action to take files one FIX for this episode (`first` is reset
            # when the hit clears, so a later episode files its own); the sweep must go on if the filing fails.
            s["filed"] = s["first"]
            try:
                from sampo import eco
                text = c.plain(str(hit))[:300]
                eco.capture_once(p, f"Selfcheck {k} held 2 h with no action: {text}\n\nHeld since {c.iso(s['first'])}.",
                                 "FIX", "discovered", key=f"CONTEXT: selfcheck {k} held, ", trigger="selfcheck",
                                 open_only=True)  # T-14210: a closed FIX from an earlier episode doesn't stand for this one
            except Exception as e:  # noqa: BLE001 - a sweep never dies on one filing
                c.log_event(p, "self_file_failed", data={"check": k, "why": c.fit(str(e), 200)})
        level = getattr(hit, "level", 0)
        if say and (now - (s.get("told") or 0) >= TELL_EVERY_S or level > s.get("level", -1)):
            s["told"], s["level"] = now, level
            c.log_event(p, "self_tell", data={"check": k, "text": c.plain(str(hit))[:300]})
            out.append((k, "tell", str(hit)))
    c.write_atomic(path, json.dumps(st), mode=0o600)
    return out
