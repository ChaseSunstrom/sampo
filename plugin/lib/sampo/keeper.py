"""T-5769: the context keeper for the lead. A lead session that sits idle at a task boundary (no active task) with its
context over 60% gets one `/compact <focus>` typed into its tmux pane (the focus is `sampo resume --line`: the next task
and the queue, plain words only), at most once per 30 minutes per session, and never over text in the input box, an open
dialog or a running turn. A session with no usable tmux pane gets the same line printed by the Stop hook instead.

One decision, three harnesses (the standing rule: every feature works in the Claude Code plugin, in `sampo code` and in
headless runs):
  decide(pct, at_boundary, last_at, state)   the neutral rule: act or not, and why not
  read_cc / read_code / read_headless        what each harness can read of its own context: the statusline's snapshot (or
                                             the transcript's last usage row), `sampo code`'s conversation against its
                                             room, a headless run's transcript
  sinks                                      Claude Code: sink_tmux (typed into the pane, after tmuxpane.ready: the pane is
                                             Claude Code's and its screen idle) or sink_line (the Stop hook prints it,
                                             when the pane is not Claude Code's); `sampo code`:
                                             code_tick (its own sight/trim already cuts old results: the keeper adds the
                                             journal row); headless: headless_row (the decision as a ledger row, nothing
                                             typed or printed)
State is one file, state/keeper.json: {"panes": {session: {"at", "snap", "pct", "how"}}, "first": epoch of the first
compact typed or shown}; `first` is what `sampo cost --lead` compares the lead's cache reads around.

The Stop hook fires while the pane still shows the turn's spinner, so it never types: it starts a detached, delayed
`fm keeper --session SID` (one per session at a time) that waits out a busy pane and then types.

Models advise and proof decides: nothing here asks a model; the percentage is the statusline's own, or the last usage row
of the session's transcript. The pane is read before anything is typed, and a failed read types nothing."""
import contextlib
import datetime
import json
import os
import re
import subprocess
import time

from sampo import core as c
from sampo import tmuxpane

THRESHOLD = 60       # percent of the window: over it, at a boundary, the keeper acts
CACHE_TTL_S = 300    # K40 (T-14457): the prompt cache's life after a turn: a compact typed while it is warm throws it away
LONG_TTL_S = 3600    # K40: the 1 h cache, when the turn's usage row wrote one (cost.one_hour says so)
HARD_PCT = 90        # K40: over this the context compacts whatever the cache holds
COLD_WAIT_S = CACHE_TTL_S + 60  # K40: the detached keeper waits this long for a warm cache to lapse, then gives up
WAIT_NAP_S = 60      # K40: while a warm cache is waited out, the detached keeper looks this often at most
GAP_S = 30 * 60      # one compact per session in this long
FRESH_S = 2 * 3600   # a snapshot older than this is a session that has gone quiet: left alone
TAIL = 256 * 1024    # bytes of a transcript's end read for the last usage row
WINDOW = 200000      # the context size taken when the snapshot gives none
FOCUS_MAX = 300      # characters of the focus after /compact
STAMP_S = 120        # a detached keeper started this recently is still to run: no second one
DELAY_S, POLL_S, TRIES = 5.0, 5.0, 6  # the detached child: wait for the spinner to clear, look this often, this many times


def _file():
    return os.path.join(c.state_dir(), "keeper.json")


def _load():
    try:
        with open(_file(), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    d = d if isinstance(d, dict) else {}
    if not isinstance(d.get("panes"), dict):
        d["panes"] = {}
    return d


def first_compact():
    """Epoch seconds of the first compact the keeper typed or showed, or None."""
    f = _load().get("first")
    return float(f) if isinstance(f, (int, float)) and not isinstance(f, bool) else None


# ---------------------------------------------------------------- the neutral decision

def decide(pct, at_boundary, last_at, state):
    """(act, why): whether a session at `pct` percent of its context, at a task boundary or not, last compacted at
    `last_at` (epoch or None), should be compacted now. `state` carries "now" and, for a harness whose reading only
    changes when it is rewritten, "snap" and "last_snap" (the reading's mark now and at the last compact). Pure: no
    clock, file or pane is touched here."""
    now = state.get("now") or time.time()
    if pct is None:
        return False, "no context reading"
    if pct <= THRESHOLD:
        return False, f"{pct}% is not over {THRESHOLD}%"
    if last_at is not None and now - last_at < GAP_S:
        return False, f"one in {GAP_S // 60} minutes: the last was {int((now - last_at) // 60)} minutes ago"
    snap, last = state.get("snap"), state.get("last_snap")
    if last_at is not None and snap is not None and last is not None and snap <= last:
        return False, "same snapshot as the last one: its context isn't re-read yet"
    if not at_boundary:
        return False, "mid-task"
    idle = state.get("idle")  # K40 (T-14457): seconds since the last turn; a warm cache is kept, not thrown away
    ttl = state.get("ttl") or CACHE_TTL_S
    if idle is not None and idle < ttl and pct < HARD_PCT:
        return False, f"cache warm: the last turn ended {int(idle)} s ago; compacting once the {ttl} s cache lapses"
    return True, ""


# ---------------------------------------------------------------- readers, one per harness

def _transcript_path(sid, snap):
    from sampo import cost
    cwd, path = str(snap.get("cwd") or ""), snap.get("transcript_path")
    if not (isinstance(path, str) and os.path.isfile(path)):
        path = os.path.join(cost.transcripts_dir(cwd), re.sub(r"[^\w.-]", "_", sid) + ".jsonl")
    return path


def _usage_row(sid, snap):
    """Read at most one tail. A torn final record, non-object or malformed usage is not a turn."""
    path = _transcript_path(sid, snap)
    try:
        with open(path, "rb") as f:
            start = max(0, f.seek(0, os.SEEK_END) - TAIL)
            f.seek(start)
            lines = f.read(TAIL).splitlines()
    except OSError:
        return None
    for ln in reversed(lines[1:] if start else lines):
        try:
            e = json.loads(ln)
            u = e["message"]["usage"] if e.get("type") == "assistant" else None
            counts = [int(u.get(k) or 0) for k in c.PROMPT_TOKENS]
            if min(counts) >= 0 and sum(counts):
                return e.get("timestamp"), u, sum(counts)
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError):
            continue
    return None


def _cache_age(row, now):
    """Accept timezone-aware transcript timestamps locally. Keeper snapshots retain Sampo's own format."""
    if not row:
        return None, None
    stamp, usage, _ = row
    try:
        ts = datetime.datetime.fromisoformat(stamp.removesuffix("Z") + "+00:00" if stamp.endswith("Z") else stamp)
        if ts.tzinfo is None:
            return None, None
        age = max(0.0, now - ts.timestamp())
    except (AttributeError, TypeError, ValueError, OverflowError, OSError):
        return None, None
    cc = usage.get("cache_creation")
    long = cc.get("ephemeral_1h_input_tokens") if isinstance(cc, dict) else None
    return age, LONG_TTL_S if type(long) is int and long > 0 else CACHE_TTL_S


def _usage_pct(row, snap):
    if not row:
        return None
    try:
        window = int(snap.get("context_size") or 0)
    except (TypeError, ValueError, OverflowError):
        window = 0
    return min(100, row[2] * 100 // (window if window > 0 else WINDOW))


def transcript_pct(sid, snap):
    """Context share from the most recent usable assistant turn."""
    return _usage_pct(_usage_row(sid, snap), snap)


def read_cc(sid, snap):
    """Claude Code: the statusline's own percentage, else the transcript's last usage row."""
    v = snap.get("context_pct")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return int(v)
    return transcript_pct(sid, snap)


_pct = read_cc


def read_headless(sid, pl):
    """A headless run has no statusline: the transcript the Stop payload names."""
    return transcript_pct(sid, {"cwd": pl.get("cwd") or "", "transcript_path": pl.get("transcript_path")})


def read_code(msgs, profile):
    """`sampo code`: its conversation's size (chars over four, as the harness counts) as a percent of its context room.
    None for a priced profile (it is trimmed on every send, no room to fill) and for one with no known context."""
    from sampo import smith
    room = smith._room(profile)
    return min(100, int(smith._tokens(msgs) * 100 / room)) if room else None


# ---------------------------------------------------------------- sinks, one per harness

def compact_text(q):
    """The one line typed or shown: /compact and the resume line as plain words (tmuxpane.plain), FOCUS_MAX at most."""
    from sampo import cli
    return ("/compact " + tmuxpane.plain(cli.resume_line(q), FOCUS_MAX)).strip()


def sink_tmux(pane, text):
    return tmuxpane.send(pane, text)


def sink_line(row, why, q):
    """No pane the keeper may type into: the Stop hook shows the line."""
    row.update(action="print", why=why, line=compact_text(q))


def code_tick(run, name, msgs, profile, now=None):
    """`sampo code`, at the start of a send: the run's own sight/trim cuts old results past 70% of its room (a priced
    profile's every send): that is this harness's compact. At 60% and over, once per 30 minutes, the keeper's row goes
    in the run's journal (kind keeper) so the decision is on record there too. The row, or None."""
    now = now or time.time()
    pct = read_code(msgs, profile)
    act, _ = decide(pct, True, getattr(run, "keeper_at", None), {"now": now})
    if not act:
        return None
    run.keeper_at = now
    row = {"session": name, "pct": pct, "action": "trim", "how": "code", "why": "its own sight cuts old results"}
    run.log(kind="keeper", phase=name, pct=pct, action="trim", how="code")
    return row


def headless_row(p, sid, pl, now=None):
    """A headless run (the SDK, a drive worker in the main checkout): nobody reads its screen and no pane takes keys. The
    same decision, recorded as the `keeper_compact` ledger row with how "headless". Never sets `first`: nothing was
    compacted. The row, or None when the run is no lead of this project."""
    now = now or time.time()
    row = {"session": sid, "pct": read_headless(sid, pl), "action": "skipped", "why": ""}
    try:
        with c.lock(os.path.join(c.state_dir(), "keeper"), timeout=2):
            st = _load()
            rec = st["panes"].get(sid) if isinstance(st["panes"].get(sid), dict) else None
            act, row["why"] = decide(row["pct"], not c.active_brief_fast(p, p.lane), rec.get("at") if rec else None,
                                     {"now": now})
            if act:
                row.update(action="recorded", line=compact_text(p))
                st["panes"][sid] = {"at": now, "snap": 0, "pct": row["pct"], "how": "headless"}
                c.write_atomic(_file(), json.dumps(st), durable=False)
                c.log_event(p, "keeper_compact", data={"pct": row["pct"], "how": "headless",
                                                       "focus": row["line"][:FOCUS_MAX + 9]}, session=sid)
    except c.LockTimeout:
        row["why"] = "locked"
    return row


# ---------------------------------------------------------------- Claude Code: one pass over the snapshots

def tick(p, now=None, dry=False, only_sid=None, print_ok=False, tmux_ok=True, cache_gate=True):
    """One pass over the lead sessions of project `p` (the statusline's snapshots in state/sessions): rows
    {session, pct, action, why[, line]}. action is "sent" (typed into the pane), "print" (print_ok: no pane the keeper
    may type into, the caller shows `line`), "would send" (dry) or "skipped" with the why. `only_sid` looks at that
    session alone (the Stop hook, the detached keeper); `tmux_ok` False treats every pane as unusable (the Stop hook
    already found it so); `cache_gate` False skips the warm-cache wait (the Stop hook cannot wait: it only shows the
    line). A session of another project, a worktree's (a builder's) or one whose snapshot is stale gets no
    row. A state file another keeper holds for more than two seconds is one "locked" row, not an error."""
    now = now or time.time()
    sdir = os.path.join(c.state_dir(), "sessions")
    try:
        names = [only_sid + ".json"] if only_sid else sorted(n for n in os.listdir(sdir) if n.endswith(".json"))
    except OSError:
        return []
    rows = []
    try:
        with contextlib.nullcontext() if dry else c.lock(os.path.join(c.state_dir(), "keeper"), timeout=2):
            _pass(p, now, dry, only_sid, print_ok, tmux_ok, sdir, names, rows, cache_gate)
    except c.LockTimeout:
        return [{"session": "-", "pct": None, "action": "skipped", "why": "locked"}]
    return rows


def _pass(p, now, dry, only_sid, print_ok, tmux_ok, sdir, names, rows, cache_gate=True):
    st, changed = _load(), False
    for name in names:
        sid, path = name[:-5], os.path.join(sdir, name)
        try:
            with open(path, encoding="utf-8") as f:
                snap = json.load(f)
            mtime = os.stat(path).st_mtime_ns
        except (OSError, ValueError):
            continue
        ts = c.parse_ts(snap.get("ts")) if isinstance(snap, dict) else None
        if not ts or not 0 <= now - ts.timestamp() <= FRESH_S:
            continue
        cwd = snap.get("cwd")
        # A session filter selects a snapshot. Its checkout still has to belong to this project.
        q = c.find_project(cwd) if isinstance(cwd, str) and os.path.isdir(cwd) else None
        if not q or q.slug != p.slug or q.lane:
            continue
        cached = isinstance(snap.get("context_pct"), (int, float)) and not isinstance(snap["context_pct"], bool)
        usage = None if cached else _usage_row(sid, snap)
        pct = read_cc(sid, snap) if cached else _usage_pct(usage, snap)
        row = {"session": sid, "pct": pct, "action": "skipped", "why": ""}
        rows.append(row)
        rec = st["panes"].get(sid) if isinstance(st["panes"].get(sid), dict) else None
        dstate = {"now": now, "snap": mtime, "last_snap": (rec.get("snap") or 0) if rec else None}
        if cache_gate and pct is not None and THRESHOLD < pct < HARD_PCT:
            dstate["idle"], dstate["ttl"] = _cache_age(_usage_row(sid, snap) if cached else usage, now)
            if dstate["idle"] is not None and dstate["idle"] < dstate["ttl"]:
                row["wait_s"] = round(dstate["ttl"] - dstate["idle"])  # the cache's remaining life: watch naps by it
        act, row["why"] = decide(pct, not c.active_brief_fast(q, q.lane), rec.get("at") or 0 if rec else None, dstate)
        if not act:
            continue
        pane = snap.get("tmux_pane")
        pane = pane if tmuxpane.valid(pane) else None
        # T-10194: the one shared check (tmuxpane.ready) decides whether typing is safe. A refusal on a pane that is not
        # Claude Code's own (or with no pane) is printed by the Stop hook; a refusal on Claude Code's pane (typed text, a
        # dialog, a running turn) is only skipped, never printed.
        # T-14201: the same ready call reports whether the pane is Claude Code's (seen), so a refusal needs no second look.
        # A ready that reports nothing counts as Claude Code's: the skip is the safe side.
        seen = {}
        usable, why_not = (False, "no tmux pane") if not (pane and tmux_ok) else tmuxpane.ready(pane, snap, seen=seen)
        if not usable:
            if not print_ok or (pane and tmux_ok and seen.get("claude", True)):
                row["why"] = why_not
                continue
            sink_line(row, why_not, q)
            how = "print"
        else:
            row.update(action="would send" if dry else "sent", why="", line=compact_text(q))
            how = "tmux"
            # ponytail: ready and the send are two tmux calls, so a keystroke typed between them lands first. tmux has no
            # atomic check-then-type; the window is a few milliseconds. Ceiling accepted: a lock tmux does not offer.
            if not dry and not sink_tmux(pane, row["line"]):
                row.update(action="skipped", why="tmux failed")
                row.pop("line", None)
                continue
        if not dry:
            st["panes"][sid] = {"at": now, "snap": mtime, "pct": pct, "how": how}
            if not st.get("first"):
                st["first"] = now  # the printed line counts too: `cost --lead` can measure without tmux
            changed = True
            c.log_event(q, "keeper_compact", data={"pct": pct, "how": how, "focus": row["line"][:FOCUS_MAX + 9]},
                        session=sid)
    if changed:
        live = {n[:-5] for n in names}  # a session whose snapshot is gone keeps no record
        st["panes"] = {k: v for k, v in st["panes"].items() if k in live or now - (v.get("at") or 0) < 7 * 86400}
        c.write_atomic(_file(), json.dumps(st), durable=False)


def watch(p, sid, delay=DELAY_S, poll=POLL_S, tries=TRIES):
    """The detached keeper: wait `delay` s for the turn's spinner to clear, then look up to `tries` times, `poll` s
    apart, while the pane is busy; any other answer (typed, dialog, sent, skipped) is final. The last rows."""
    if delay > 0:
        time.sleep(delay)
    busy_n, cold_until = 0, None
    while True:
        rows = tick(p, only_sid=sid)
        first = rows[0] if rows else {}
        if first.get("action") != "skipped":
            return rows
        why = str(first.get("why") or "")
        if why == "busy":
            busy_n += 1
            if busy_n >= max(1, tries):
                return rows
            nap = poll
        elif why.startswith("cache warm"):
            wait = first.get("wait_s")
            wait = min(LONG_TTL_S, max(0, wait)) if type(wait) in (int, float) else 0
            now = time.monotonic()
            if cold_until is None:  # freeze the first deadline. A new turn cannot extend this process.
                cold_until = now + (max(COLD_WAIT_S, wait + 60) if wait else COLD_WAIT_S)
            if poll <= 0 or now >= cold_until:
                return rows
            nap = min(cold_until - now, WAIT_NAP_S, max(poll, wait))
        else:
            return rows
        if poll > 0:
            # The launch stamp also protects a live watcher after the initial 120 seconds.
            with contextlib.suppress(OSError):
                os.utime(_stamp(sid), follow_symlinks=False)
            time.sleep(nap)


def _stamp(sid):
    name = re.sub(r"[^\w.-]", "_", str(sid))[:80]  # a file name, cut at 80 characters
    return os.path.join(c.state_dir(), "keeper-run-" + name)


def spawn(p, sid):
    """The Stop hook's part with a pane: a detached `fm keeper --session SID --delay 5`, one per session at a time (a
    stamp younger than STAMP_S means the one before is still to run; a child that died leaves no lock for good). Tests
    (FOREMAN_NO_BACKGROUND) run it inline at once."""
    if os.environ.get("FOREMAN_NO_BACKGROUND"):
        watch(p, sid, delay=0, poll=0, tries=1)
        return
    stamp = _stamp(sid)
    try:
        if time.time() - os.path.getmtime(stamp) < STAMP_S:
            return
    except OSError:
        pass
    try:
        os.makedirs(os.path.dirname(stamp), exist_ok=True)
        open(stamp, "w").close()
    except OSError:
        pass
    try:
        subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "keeper", "--session", str(sid), "--delay", str(DELAY_S)],
                         cwd=p.root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        pass


def after_stop(pl):
    """The Stop hook's part: the line to show the user (no pane the keeper may type into) or None. A stop that continues a
    block and a session in a lane worktree are left alone. A headless run is recorded as a row. With a pane that is the
    session's own Claude Code the hook only starts the detached keeper (the pane still shows the spinner now) and shows
    nothing."""
    sid = pl.get("session_id")
    if not sid or pl.get("stop_hook_active"):
        return None
    sid = re.sub(r"[^\w.-]", "_", str(sid))
    p = c.find_project(pl.get("cwd") or os.getcwd())
    if not p or p.lane:
        return None
    if c.headless():
        headless_row(p, sid, pl)
        return None
    try:
        with open(os.path.join(c.state_dir(), "sessions", sid + ".json"), encoding="utf-8") as f:
            snap = json.load(f)
    except (OSError, ValueError):
        return None
    pct = read_cc(sid, snap) if isinstance(snap, dict) else None
    if pct is None or pct <= THRESHOLD or c.active_brief_fast(p, p.lane):
        return None  # cheap: the decision proper is tick's
    pane = snap.get("tmux_pane")
    if tmuxpane.valid(pane) and tmuxpane.claude_here(pane, snap)[0]:
        spawn(p, sid)
        return None
    # cache_gate off: the turn that just ended is the cache's newest write, so the gate would hold every line back
    for r in tick(p, only_sid=sid, print_ok=True, tmux_ok=False, cache_gate=False):
        if r["action"] == "print":
            return (f"Sampo: this session's context is {r['pct']}% and no task is open. To compact when ready, "
                    f"run `{r['line']}`")
    return None


def cmd_keeper(args):
    """sampo keeper [--dry] [--session SID]: one pass of the keeper over this project's lead sessions: what each one was,
    or would be, sent. --session SID is the Stop hook's detached run: that session alone, after a short wait."""
    from sampo import cli
    p = cli.resolve(args)
    sid = getattr(args, "session", None)
    if sid:
        sid = re.sub(r"[^\w.-]", "_", str(sid))
    if sid and not getattr(args, "dry", False):
        try:
            rows = watch(p, sid, getattr(args, "delay", 0) or 0, getattr(args, "poll", POLL_S), getattr(args, "tries", TRIES))
        finally:
            with contextlib.suppress(OSError):
                os.unlink(_stamp(sid))
    else:
        rows = tick(p, dry=getattr(args, "dry", False), only_sid=sid or None)
    text = "\n".join(f"{r['session'][:12]} {r['pct'] if r['pct'] is not None else '?'}% {r['action']}"
                     + (f": {r['why']}" if r["why"] else "") for r in rows) or "No lead session of this project is live."
    return cli.out(args, {"sessions": rows}, text)
