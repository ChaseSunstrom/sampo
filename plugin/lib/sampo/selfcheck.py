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
    def __new__(cls, text, action=None, tell=False, level=0, lead=False, target=None):
        s = super().__new__(cls, text)
        s.action, s.tell, s.level, s.lead = list(action) if action else None, bool(tell), level, bool(lead)
        s.target = target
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


def unshipped(p, briefs, now):
    """Commits since the last sampo ship (its ref) whose oldest is SHIP_H hours old: ship_waiting says how many only
    when no task is open, so a busy session never saw 22 hours of work wait."""
    got = unshipped_read(p, now)
    if not got or not got[0] or got[1] < SHIP_H * 3600:
        return None
    n, oldest = got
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


def concern_rows(held, max_days=ASK_DAYS):
    """T-4200: the open concerns from the last ASK_DAYS days, open ASK_H hours or more, oldest first: [(days, concern)].
    A shown or answered one is not waiting, nor one whose tasks are all done (landed); a concern said again after its proof is
    open again (concerns.fold says so)."""
    rows = []
    for x in held:
        made = c.age_days(x["opened"])
        if x["state"] != "open" or made is None or (max_days is not None and made > max_days) or made * 24 < ASK_H:
            continue
        if x.get("landed"):  # T-5473: its tasks are all done: landed, though nobody showed or answered it
            continue
        rows.append((made, x))
    rows.sort(key=lambda r: -r[0])
    return rows


def _concerns_waiting(held):
    rows = concern_rows(held)
    if not rows:
        return None
    shown = [f"{x['id']} ({_age(made * 86400)}, said {x['said']}x, surface: {x['surface'] or 'none'})"
             for made, x in rows[:3]]
    return Hit(f"{len(rows)} of the user's concerns from the last {ASK_DAYS} days aren't shown; oldest: "
               + "; ".join(shown) + " → show the oldest with a proof, or answer it", tell=True,
               level=len(rows) // 5)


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


def asks_waiting(p, briefs, now):
    """The user's own asks from the last ASK_DAYS days that are open ASK_H hours or more, oldest first, each with
    where it sits: they ask "why isn't X done" next."""
    held, rows = open_asks(p, briefs)
    if held:
        return _concerns_waiting(held)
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


def typical_s(p, event, now):
    """T-5034: the median seconds of the last HISTORY passing runs of a ledger event (check_run, ship_test) from the
    last HISTORY_DAYS days, None under 3 runs: one rule for slow_jobs and the live page's job rows (jobprog)."""
    past = [s for s in map(_secs, c.ledger_events(p, [event], since=c.iso(now - HISTORY_DAYS * 86400))) if s]
    past = sorted(past[-HISTORY:])
    return past[len(past) // 2] if len(past) >= 3 else None


def slow_jobs(p, briefs, now):
    """T-3482: "why is this stuff taking so long just to push?": a live job past SLOW_X its median of the last HISTORY
    passing runs, the ledger's own history (quiet under 3 runs)."""
    out = []
    for key, name, event in JOBS:
        start = c.parse_ts((c.gates_live(p, key=key) or {}).get("at"))
        if not start:
            continue
        ran = now - start.timestamp()
        typ = typical_s(p, event, now)
        if typ and ran > SLOW_X * typ and ran - typ > SLOW_OVER_S:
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
    from sampo import lanes
    real = os.path.realpath
    main = real(p.root or "")
    try:  # a tick from a builder in a lane has a project rooted at that lane: scan the main checkout's homes, siblings too
        main = c.main_worktree(main) or main
    except Exception:  # noqa: BLE001 — git unreadable: this root's own homes
        pass
    homes = (main, *lanes._lane_homes(main))  # the repo, <repo>.lanes/ and <repo>/.claude/worktrees/, real paths
    rows = [r for r in c.stuck_calls(STUCK_CALL_S, now)  # a stamp with no cwd belongs to no project: it would show in every one
            if r["cwd"] and any(real(r["cwd"]) == h or real(r["cwd"]).startswith(h + os.sep) for h in homes)]
    if not rows:
        return None
    # the command is the agent's text: a secret in it never reaches the alert, the log, the desktop or the user's command
    what = lambda r: c.fit(" ".join(c.plain(c.redact(r["cmd"])).split()), 80) if r["cmd"] else (r.get("tool") or "a tool call")
    shown = [f"agent {r['agent']} has run `{what(r)}` for {_age(now - r['at'])}" for r in rows[:2]]
    more = f" (+{len(rows) - 2} more)" if len(rows) > 2 else ""
    return Hit("; ".join(shown) + more + " → message it (SendMessage) to see where it waits, or stop it (TaskStop)",
               tell=True, level=int(rows[-1]["at"]))  # each new hang tells again, the same one once


CHECKS += (slow_jobs, repeats)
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
    last = c.read_meta(p).get(train.LIVE_SHAPE_BASE)
    last = [x for x in last["red"] if isinstance(x, str)] if isinstance(last, dict) and isinstance(last.get("red"), list) else []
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


def landing_rate(p, briefs, now):
    """T-3478: finished lanes waiting on a merge, the landings of the last RATE_H hours (minutes each) and the hours
    the pile takes to clear at that rate: 'why is this taking so long just to push?' was asked with ~50 waiting at
    ~15 min each, a number nobody had said."""
    from sampo import lanes as slanes
    waiting = slanes.awaiting_merge(p, briefs)
    if len(waiting) < WAIT_MIN:
        return None
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now - RATE_H * 3600))
    landed = {e.get("task") for e in c.ledger_events(p, ("lane_merge",), since=since)
              if str(e.get("ts", "")) >= since and not (e.get("data") or {}).get("undone")}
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


def orphaned_lanes(p, briefs, now):
    """T-4938: finished lanes with commits past trunk that nobody accepted for a day: no check ran, so no train took them
    and the land line never counted them as held (49 sat 5-12 days). The oldest is named with the two moves."""
    from sampo import lanes as slanes
    return slanes.never_accepted_line(slanes.never_accepted(p, c.load_briefs(p) if briefs is None else briefs, now)) or None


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
        got = {}
        for line in c._git(p.root, "ls-tree", "-l", rev, "--", *sorted(rels), timeout=10).splitlines():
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
        base = c._git(p.root, "merge-base", "HEAD", branch, timeout=10).strip()
        if not base:
            continue
        was, now = sizes(base), sizes(branch)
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
    title = f"{targets.PREFIX}usage_run_out {hours:g} h before reset"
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


def turn_waste_fix(p, briefs, now):
    """T-5731: a wasted-turn cause that cost 3 or more lead turns in the last day, across all its verbs, files one
    discovered FIX task, once a day per cause (claim_filing records each cause's filing). The most-lost cause that has
    not filed today, one per run; the generic target check leaves turn_waste to this. The title names the cause's most-
    lost verb when one verb carries all its turns, else how many verbs it spans (T-5731: no single verb is blamed for
    turns the others cost); the cause's total is in it. A gap is the failing call's own error text (hooks._retry_waste),
    and `sampo next` shows the title to the lead, so no gap rides in it (the ledger row and `sampo cost --turns` keep it)."""
    from sampo import cost, targets
    rows = cost.turn_waste_classes(p, 1)  # per (cause, verb), most first: a cause's first row is its top verb
    totals = collections.Counter()
    verbs = collections.Counter()
    for x in rows:
        totals[x["cause"]] += x["count"]
        verbs[x["cause"]] += 1
    for x in rows:
        total = totals[x["cause"]]
        if total < targets.TURN_WASTE_FIX_AT:
            continue
        key = targets.turn_waste_key({"cause": x["cause"], "what": ""})
        if targets.filed_recently(p, key, now):
            continue
        top = x["what"] or "no sampo verb"
        behind = top if x["count"] == total else f"{verbs[x['cause']]} sampo verbs, most {top}"
        title = f"Turns lost to {x['cause']} behind {behind}: {total} in a day"
        return Hit(title, action=_fm("capture", "--source", "discovered", "--type", "FIX", title), lead=True, target=key)
    return None


CHECKS += (turn_waste_fix,)  # T-5731: its own line, so other lanes' checks join the tuple without a conflict


def stale_beats(p, briefs, now):
    """T-4118: a background job's heartbeat (fm run, the merge loop) past its next beat: it stopped without a word."""
    from sampo import serve
    late = serve.stale_beats(p, now)
    return Hit("stale heartbeat: " + ", ".join(n for n, _ in late) + " → see whether it died", tell=True) if late else None


def stale_stats(p, briefs, now):
    """T-4868: the homepage's stats (site/data/stats.json) more than 2 days old: the daily refresh stalled for two weeks
    once and nothing said so. Told, so the session that sees it looks at sampo genesis."""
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


def disk_low(p, briefs, now):
    """T-4543: under 5 GB free (a doctor fail): hooks, tests and builders fail writing. A warn is doctor's to show; only
    a fail reaches the Next line, with what tidy would free of this project's finished lanes. Told once a day."""
    from sampo import lanes as slanes
    try:
        u = slanes.disk_usage()
    except OSError:
        return None
    if slanes.disk_level(u) != "fail":
        return None
    held = _disk_held(p, briefs, now)
    return Hit(f"disk: {u.free / 1e9:.0f} GB free ({100 * u.free / u.total:.0f}%): writes fail when it fills{held} "
               f"→ sampo tidy --apply, then sampo doctor names the rest", tell=True)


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


CHECKS += (usage_burn, stale_beats, stale_stats, pause_lingers, disk_low)
CHECKS += (targets_regressed,)  # T-5709: its own line, so other lanes' checks join without a conflict
CHECKS += (watchdog_note,)  # T-6859: the watchdog's lead line, its own line for the same reason


def lines(p, briefs=None, now=None):
    """The checks' hits, cached CACHE_S (a hook calls this on every Stop). A check that can't read its source is
    skipped, never a crash."""
    return _ordered(p, briefs, now)


def split(p, briefs=None, now=None):
    """(leads, others): the lines of lines() that lead (a firm regressed target, the run-out forecast) and the rest, each
    in lines()' order. sampo next puts the leads before its action and the others after it (T-5709)."""
    hits = _ordered(p, briefs, now)
    return [h for h in hits if _lead(h)], [h for h in hits if not _lead(h)]


def _ordered(p, briefs, now):
    now = time.time() if now is None else now
    cached, live = _cached(p, briefs, now), _run(LIVE, p, briefs, now)
    # T-5709: the leads first, the cached lines then the live ones (each group keeps its own order)
    return ([h for h in live if _lead(h)] + [h for h in cached if _lead(h)]
            + [h for h in cached if not _lead(h)] + [h for h in live if not _lead(h)])


def _run(checks, p, briefs, now):
    out = []
    for check in checks:
        try:
            hit = check(p, briefs, now)
        except Exception:  # noqa: BLE001 — a check never costs the next action
            hit = None
        if hit:
            out.append(hit)
    return out


def _cached(p, briefs, now):
    path = os.path.join(p.dir, "selfcheck.json")
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        if 0 <= now - float(d.get("at", 0)) < CACHE_S:
            # T-5709: a line is {text, lead}; an older cache's plain string is a line that leads nothing
            return [Hit(x["text"], lead=x.get("lead")) if isinstance(x, dict) else Hit(str(x))
                    for x in d.get("lines") or [] if isinstance(x, (dict, str))]
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        pass
    out = _run(CHECKS, p, c.load_briefs(p) if briefs is None else briefs, now)
    out.sort(key=lambda h: not _lead(h))  # T-5709: stable: the leads first, each group in the checks' order
    try:
        c.write_atomic(path, json.dumps({"at": now, "lines": [{"text": str(h), "lead": _lead(h)} for h in out]}))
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
STALL_H, WORKAROUND_H, WAIT_LONG_MIN, SILENT_MIN = 1, 1, 30, 30  # an hour unmoved; an hour of scripts; 30 min waits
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
            and not c._NOTE_RAW.search(b.section("Raw request"))]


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
    rows = [e for e in c.ledger_events(p, ("turn_waste",), since=since) if (e.get("data") or {}).get("cause") == "workaround_script"]
    if not rows or c.ledger_events(p, ("capture",), since=min(str(e.get("ts")) for e in rows)):
        return None
    verbs = collections.Counter(str((e.get("data") or {}).get("what") or "?") for e in rows)
    n = len(rows)
    return Hit(f"{n} script{'s' if n > 1 else ''} routed around sampo verbs ({c.joinmore([f'{v} x{k}' for v, k in verbs.most_common()], 3)}) "
               f"in the last {WORKAROUND_H} h and nothing was captured since → capture what each stood in for "
               "(sampo capture --source discovered)", tell=True, level=n // 3)


def waiting_long(p, briefs, now):
    """T-3123 (unmeasured): "how can we speed up the merge queue": a finished lane that waits WAIT_LONG_MIN minutes or
    more on a merge (since its builder returned), and a free builder slot beside a planned ask of the user's that waited as
    long, each with its minutes."""
    from sampo import hooks
    from sampo import lanes as slanes
    by_id = {b.id: b for b in briefs}
    waits = [w for i in slanes.awaiting_merge(p, briefs) if i in by_id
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
    landed = {e.get("task") for e in c.ledger_events(p, ("lane_merge",), since=since) if not (e.get("data") or {}).get("undone")}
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
               + " → SendMessage it to see where it waits, or stop it (TaskStop)", tell=True, level=n // 2)


CHECKS += (stalled_asks, workaround_unfiled, waiting_long, unviewed_store, backlog_rate, silent_jobs)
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
    path = os.path.join(p.dir, "selfcheck-act.json")
    try:
        with open(path, encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = {}
    out, seen = [], set()
    ran = None if checks is None else {getattr(check, "__name__", "check") for check in checks}  # T-5045: a subset run (the hook's minute tick) judges only these
    for check in (CHECKS + LIVE if checks is None else checks):
        try:
            hit = check(p, briefs, now)
        except Exception:  # noqa: BLE001 — a check never costs the sweep
            hit = None
        if not hit:
            continue
        k = getattr(check, "__name__", "check")
        seen.add(k)
        s = st.setdefault(k, {})
        if s.get("first") is None:
            s["first"] = now
        say, action = getattr(hit, "tell", False), getattr(hit, "action", None)
        if action:
            day = [t for t in s.get("acted") or [] if now - t < 86400]
            if (not day or now - day[-1] >= ACT_BACKOFF_S) and len(day) < ACT_PER_DAY and _may_file(p, hit, now):
                pid = spawn(p, action)
                day.append(now)
                c.log_event(p, "self_act", data={"check": k, "cmd": c.cmd_for_log(" ".join(action), 200), "pid": pid})
                out.append((k, "act", str(hit)))
                say = say or pid is None
            s["acted"] = day
            say = say or (bool(day) and now - s["first"] >= ESCALATE_S)
        level = getattr(hit, "level", 0)
        if say and (now - (s.get("told") or 0) >= TELL_EVERY_S or level > s.get("level", -1)):
            tell(p, str(hit))
            s["told"], s["level"] = now, level
            c.log_event(p, "self_tell", data={"check": k, "text": c.plain(str(hit))[:300]})
            out.append((k, "tell", str(hit)))
    for k, s in st.items():
        if k not in seen and (ran is None or k in ran):  # resolved (a check that did not run says nothing): a new finding starts fresh; when it was last told still holds the day's limit
            st[k] = {key: s[key] for key in ("told", "level") if key in s}
    try:
        c.write_atomic(path, json.dumps(st))
    except OSError:
        pass
    return out
