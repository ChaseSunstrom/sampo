"""T-0708 (Frontier 08, first slice): the control plane between Claude sessions on one machine, at zero tokens until
something happens. The bus: typed messages to a session or all, delivered by the hooks that already run (a note on
the next tool call; a session about to stop is held for its mail), and --wake types one short line into a session's
tmux pane. Leases: an edit leases the function it lands in; another session's edit inside it is refused, naming the
holder. The conductor: live sessions, their mail and leases, and one steer for all. Files under Sampo's state."""
import json
import os
import re
import sys
import time

from sampo import core as c
from sampo.core import subprocess  # T-2023: imported on first use

socket = c._Later("socket")  # T-3577: off the hooks' path too

LIVE_S = 15 * 60       # a session whose statusline wrote within this is live
LEASE_S = 20 * 60      # an edit holds its function this long, renewed by each edit
FRESH_ALL_S = 15 * 60  # a session reading mail for the first time gets broadcasts this recent
WATCH_S = 10           # a watcher whose heartbeat is this fresh delivers wakes; older, tmux is tried
LEASE_WHOLE_MAX = 1500  # T-5519: a take of a whole file longer than this names symbols (--whole REASON overrides)
KEEP = 500             # messages kept
INTERPRETERS = {"sh", "bash", "dash", "zsh", "node", "bun", "deno"}  # T-2512: what runs a shebang script
TYPES = ("note", "steer", "stop")
_DEF = c.lazy(r"^(\s*)(?:(?:export|pub|async|static|public|private)\s+)*(?:def|class|function|fn|func)\s+(\w+)")


def _dir():
    d = os.path.join(c.state_dir(), "bus")
    os.makedirs(d, exist_ok=True)
    return d


def _sid(s):
    return re.sub(r"[^\w-]", "", str(s or ""))[:80]


def _me(pl):
    """Who an edit belongs to for leases: the hook's session, or, inside an fm code worker turn (its own Claude
    session, one per turn), the fm code run that started it (T-1294): its judge and its next turn edit on."""
    run = os.environ.get("FOREMAN_WORKER_OF") or ""  # fm code's private channel: only its own value names a run
    return _sid(run if run.startswith("fm-code-") else pl.get("session_id"))


BUILDER_TAGS = ("scope", "edit", "lane")  # T-6238: the "by" tags of a builder's leases (its lane's scope, its edits, its takes)


def _task_of_lane(briefs, path):
    """T-6238: the task whose open brief's lane folder holds path, or None. A path in no lane names no task; a closed
    brief's lane is its successor's (an open brief on the same lane wins)."""
    if not path:
        return None
    want = os.path.normpath(path)
    for b in briefs:
        lane = str(b.meta.get("lane") or "").rstrip("/")
        if b.status not in c.CLOSED and lane and (
                want == os.path.normpath(lane) or want.startswith(os.path.normpath(lane) + os.sep)):
            return b.id
    return None


_BRIEFS_MEMO = {}  # T-6339: tasks folder -> (its stamp, its briefs), reused while the folder is unchanged and settled


def _briefs_now(p):
    """T-6339: c.load_briefs(p), reused while the tasks folder's stamp is unchanged and settled (a brief written since moves
    the folder's times: core's writer renames each one in). Read-only callers only: the list is shared."""
    tdir = os.path.join(p.dir, "tasks")
    key, settled = c._folder_stamp(tdir)
    if settled and _BRIEFS_MEMO.get(tdir, (None,))[0] == key:
        return _BRIEFS_MEMO[tdir][1]
    briefs = c.load_briefs(p)
    if settled:
        _BRIEFS_MEMO[tdir] = (key, briefs)
    return briefs


def _own_task(p, path):
    """T-6238: the task a fix session may edit under: its own lane's task, and only where that lane holds path. The lane is
    core.headless_lane() for a pilot (the marker, a lane its pinned project owns, read from the lane's .git file), or the
    session's own lane (p.lane) for any other session in a lane. Another task's session, or a main session in no lane,
    owns none: the leases on path hold it. The briefs come from _briefs_now (T-6339). No return gate: a lease of the task
    never holds against a session working the task's lane (the request), live builder or not."""
    lane = (c.headless_lane() if c.headless_pilot() else None) or p.lane
    if not lane:
        return None
    briefs = _briefs_now(p)
    mine = _task_of_lane(briefs, lane)
    if not mine or mine != _task_of_lane(briefs, path):
        return None
    return mine


def drop_session(sid):
    """T-1294: drop every lease a session holds (an fm code run that ended), so its code is free at once."""
    with c.lock(_dir()):
        data = _leases()
        _write_leases({k: v for k, v in data.items() if v["session"] != _sid(sid)})


# ---------------------------------------------------------------- bus

def send(to, text, kind="note", sender=None):
    if kind not in TYPES:
        raise ValueError(f"type is one of {', '.join(TYPES)}")
    msg = {"ts": c.now(), "t": time.time(), "from": _sid(sender) or "user", "to": "all" if to == "all" else _sid(to),
           "type": kind, "text": c.redact(str(text))[:2000]}
    path = os.path.join(_dir(), "mail.jsonl")
    with c.lock(_dir()):
        try:
            with open(path) as f:
                lines = f.read().splitlines()[-(KEEP - 1):]
        except OSError:
            lines = []
        c.write_atomic(path, "\n".join(lines + [json.dumps(msg)]) + "\n")
    return msg


def _addressed(to, sid):
    """Whether a message addressed to `to` (a full id or a 6+ char prefix, as fm bus list shows it) reaches session sid."""
    return to == "all" or (bool(to) and len(to) >= 6 and bool(sid) and sid.startswith(to))


def _for(msg, sid):
    return msg.get("from") != sid and _addressed(msg.get("to") or "", sid)


def unread(sid, mark=True):
    """Messages for this session it hasn't been shown, oldest first; shown now when mark."""
    sid = _sid(sid)
    if not sid:
        return []
    cur = os.path.join(_dir(), f"seen-{sid}")
    try:
        with open(os.path.join(_dir(), "mail.jsonl")) as f:
            msgs = [json.loads(x) for x in f if x.strip()]
    except (OSError, ValueError):
        return []
    try:
        with open(cur) as f:
            seen = float(f.read().strip() or 0)
        first = False
    except (OSError, ValueError):
        seen, first = 0.0, True
    out = [m for m in msgs if m.get("t", 0) > seen and _for(m, sid)
           and not (first and m.get("to") == "all" and m.get("t", 0) < time.time() - FRESH_ALL_S)]
    newest = max((m.get("t", 0) for m in msgs), default=None)
    # T-5301: the mark is written only when mail is newer than it (or none is stored): a call with no new mail does no fsync
    if mark and newest is not None and (first or newest > seen):
        try:
            c.write_atomic(cur, str(newest))
        except OSError:
            pass  # T-1449: a full disk shows the mail again next call rather than losing it
    return out


def render(msgs):
    return " ".join(("Steer" if m["type"] == "steer" else "Stop request" if m["type"] == "stop" else "Message")
                    + f" from {m['from'][:8]} ({m['ts'][11:16]}): {m['text']}"
                    + (" — apply it to your active task and log it (fm task log ID \"steer: …\")."
                       if m["type"] == "steer" else "") for m in msgs)


def note(sid):
    """The PreToolUse note: this session's unread mail, once."""
    msgs = unread(sid)
    return ("Sampo mail: " + render(msgs)) if msgs else None


def watched(sid):
    """T-0777: the session runs fm bus watch (its plugin monitor), which beat within WATCH_S."""
    sid = _sid(sid)
    try:
        names = [n for n in os.listdir(_dir()) if n.startswith(f"watch-{sid}")] if sid else []
        return any(time.time() - os.path.getmtime(os.path.join(_dir(), n)) < WATCH_S for n in names)
    except OSError:
        return False


def wake(sid):
    """Wake an idle session to read its mail: its watcher (fm bus watch) prints the mail itself; else one short line
    typed into its tmux pane (the statusline recorded it), only once the pane is the session's live Claude Code with an
    empty input box (T-5794: tmuxpane.ready, as the keeper asks). False when neither is known or safe."""
    if watched(sid):
        return True
    from sampo import tmuxpane
    snap = _snapshot(sid)
    pane = (snap or {}).get("tmux_pane")
    if not tmuxpane.valid(pane) or not tmuxpane.ready(pane, snap)[0]:
        return False
    return tmuxpane.send(pane, "Sampo mail waiting: read it (fm bus read) and act on it")


# ---------------------------------------------------------------- sessions

def _snapshot(sid):
    try:
        with open(os.path.join(c.state_dir(), "sessions", f"{_sid(sid)}.json")) as f:
            s = json.load(f)
    except (OSError, ValueError):
        return None
    return s if isinstance(s, dict) else None  # T-1097: side files share the folder (sid.outlined-<agent>.json)


def _last_seen(sid):
    """T-3978: the time of a session's last beat (its snapshot's ts), or None when no session by that id ever beat."""
    s = _snapshot(sid)
    return (str(s.get("ts") or "") or None) if s else None


def _proc(pid):
    """(parent pid, start time) of a live process, or None."""
    try:
        with open(f"/proc/{pid}/stat") as f:
            rest = f.read().rsplit(")", 1)[1].split()
        return int(rest[1]), rest[19]
    except (OSError, IndexError, ValueError):
        pass
    if os.path.isdir("/proc"):
        return None
    for wait in (5, 20):  # no procfs (macOS, BSD); T-2492: a loaded host's ps can pass 5 s, and a timeout read as
        try:              # "no such process" made a live builder look gone; one patient retry first
            out = subprocess.run(["ps", "-o", "ppid=,lstart=", "-p", str(pid)], capture_output=True, text=True,
                                 timeout=wait).stdout.split(None, 1)
            return (int(out[0]), out[1].strip()) if len(out) == 2 else None
        except subprocess.TimeoutExpired:
            continue
        except (OSError, ValueError, subprocess.SubprocessError):
            return None
    return None


def _chain(pid, depth):
    """pid and its ancestors, nearest first, each with its start time."""
    out = []
    while pid > 1 and len(out) < depth and (info := _proc(pid)):
        out.append((pid, info[1]))
        pid = info[0]
    return out


def record_pid(sid):
    """SessionStart: the hook's ancestors (the claude process among them) map to this session, so a monitor the
    session runs finds its id by walking its own parents (fm bus watch). Entries of dead processes go."""
    sid = _sid(sid)
    d = os.path.join(c.state_dir(), "sessions", "by-pid")
    os.makedirs(d, exist_ok=True)
    for n in os.listdir(d):
        try:
            os.kill(int(n), 0)
        except ProcessLookupError:
            try:
                os.remove(os.path.join(d, n))
            except OSError:  # T-0820: an overlapping SessionStart removed it first
                pass
        except (OSError, ValueError):
            pass
    for pid, start in _chain(os.getppid(), 4) if sid else []:  # sh, a re-exec'd python, then claude
        c.write_atomic(os.path.join(d, str(pid)), json.dumps({"sid": sid, "start": start}))
        if _comm(pid) == "claude":  # T-0820: never past it, into the session whose Bash ran this claude -p
            break


def claude_pid():
    """T-0841: the nearest ancestor process named claude (the session's Claude Code), or None."""
    for pid, _ in _chain(os.getpid(), 12):
        if _comm(pid) == "claude":
            return pid
    return None


def host_id():
    """T-1028: this machine and PID namespace; a pid means nothing from another one."""
    try:
        ns = os.readlink("/proc/self/ns/pid")
    except OSError:
        ns = ""
    return f"{socket.gethostname()}|{ns}"


def claude_proc():
    """T-1028: "host|ns|pid|start" of the session's Claude Code, to tell later whether it ended; None if not under one."""
    pid = claude_pid()
    info = pid and _proc(pid)
    return f"{host_id()}|{pid}|{info[1]}" if info else None


def proc_state(rec):
    """T-1028: "alive", "stopped", "unknown" (recorded on another host or PID namespace) or None (no record)."""
    host, ns, pid, start = (str(rec or "").split("|", 3) + ["", "", "", ""])[:4]
    if not pid.isdecimal():
        return None
    if f"{host}|{ns}" != host_id():
        return "unknown"
    return "alive" if proc_alive(int(pid), start) else "stopped"


def proc_alive(pid, start):
    """T-1028: the process pid is still the one that began at `start` (a reused pid has another start time)."""
    info = _proc(pid) if isinstance(pid, int) and pid > 1 else None
    return bool(info) and info[1] == str(start)


def _comm(pid):
    """A process's command name ("claude"), or ""."""
    try:
        with open(f"/proc/{pid}/comm") as f:
            return f.read().strip()
    except OSError:
        pass
    if os.path.isdir("/proc"):
        return ""
    ps = lambda field: subprocess.run(["ps", "-o", f"{field}=", "-p", str(pid)], capture_output=True,  # noqa: E731
                                      text=True, timeout=5).stdout.strip()
    try:  # no procfs (macOS, BSD)
        comm = ps("comm").rsplit("/", 1)[-1]
        if comm in INTERPRETERS:  # T-2512: macOS names a shebang script (npm's claude, the lanes drill's stub) by its
            # interpreter; the script is the interpreter's first argument that isn't a flag
            script = next((w for w in ps("args").split()[1:] if not w.startswith("-")), "")
            if script.rsplit("/", 1)[-1] == "claude":
                return "claude"
        return comm
    except (OSError, subprocess.SubprocessError):
        return ""


def _by_pid():
    """(session id, its claude pid) from the nearest recorded ancestor of this process, or (None, None)."""
    d = os.path.join(c.state_dir(), "sessions", "by-pid")
    for pid, start in _chain(os.getpid(), 12):
        try:
            with open(os.path.join(d, str(pid))) as f:
                rec = json.load(f)
        except (OSError, ValueError):
            continue
        if rec.get("start") == start and rec.get("sid"):  # not a reused pid
            return rec["sid"], pid
    return None, None


def own_session():
    return _sid(c.session_id()) or _by_pid()[0]


def watch(sid=None, interval=2.0, out=None, stop=None):
    """T-0777, the plugin monitor: one line per new message for this session (or all), nothing otherwise; never marks
    mail read (the PreToolUse note does). Polls mail.jsonl's size every interval, beats a heartbeat so senders skip
    tmux (wake), and ends with its session: parent gone, claude process gone, or stdout closed."""
    import sys
    out, ppid = out or sys.stdout, os.getppid()
    stop = stop or (lambda: os.getppid() != ppid)
    mail, since, sig, beat, anchor = os.path.join(_dir(), "mail.jsonl"), time.time(), None, None, None
    follow, tries = sid is None, 30
    try:
        while not stop():
            if follow and (anchor or (tries := tries - 1) >= 0):  # SessionStart records the claude process
                found, a = _by_pid()
                anchor = anchor or a
                now = found or _sid(c.session_id())  # T-0841: a resume moves its claude process to a new id
                if now and now != sid:
                    if beat:
                        try:
                            os.remove(beat)
                        except OSError:
                            pass
                    sid, beat, sig = now, None, None  # re-read the mail for the new id
            if anchor:
                try:
                    os.kill(anchor, 0)
                except ProcessLookupError:
                    return
                except OSError:
                    pass
            if sid:
                beat = beat or os.path.join(_dir(), f"watch-{_sid(sid)}")
                try:
                    os.utime(beat)
                except OSError:
                    open(beat, "a").close()
                try:
                    st = os.stat(mail)
                    now_sig = (st.st_size, st.st_mtime_ns)
                except OSError:
                    now_sig = None
                if now_sig and now_sig != sig:
                    sig = now_sig
                    try:
                        with open(mail) as f:
                            msgs = [json.loads(x) for x in f if x.strip()]
                    except (OSError, ValueError):
                        msgs = []
                    for m in msgs:
                        if m.get("t", 0) > since and _for(m, _sid(sid)):
                            out.write(f"Sampo {m.get('type', 'note')} from {str(m.get('from'))[:8]}: "
                                      f"{c.fit(' '.join(str(m.get('text', '')).split()), 160)} (read it: fm bus read)\n")
                            out.flush()
                    since = max([since] + [m.get("t", 0) for m in msgs])
            time.sleep(interval)
    except (BrokenPipeError, KeyboardInterrupt):
        pass
    finally:
        if beat:
            try:
                os.remove(beat)
            except OSError:
                pass


def live():
    """Snapshots of the sessions seen within LIVE_S, newest first."""
    import datetime
    d = os.path.join(c.state_dir(), "sessions")
    cut = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=LIVE_S)).strftime(
        "%Y-%m-%dT%H:%M:%SZ")
    out, gone = [], _gone()
    for n in os.listdir(d) if os.path.isdir(d) else []:
        if n.endswith(".json"):
            s = _snapshot(n[:-5])
            if s and str(s.get("ts", "")) >= cut and s.get("session_id") not in gone and _owner_alive(s):
                out.append(s)
    return sorted(out, key=lambda s: str(s.get("ts")), reverse=True)


def _owner_alive(s):
    """T-1003: the claude pid the statusline recorded in the snapshot still runs with the same start (older snapshots
    carry none: alive)."""
    pid = s.get("claude_pid")
    if not isinstance(pid, int):
        return True
    info = _proc(pid)
    return bool(info) and info[1] == s.get("claude_start")


def _gone():
    """T-1001: sessions whose every recorded process (SessionStart's record_pid) has ended or is a reused pid: a killed
    session leaves no SessionEnd, and its snapshot read as live for LIVE_S."""
    d = os.path.join(c.state_dir(), "sessions", "by-pid")
    alive, seen = set(), set()
    for n in os.listdir(d) if os.path.isdir(d) else []:
        try:
            with open(os.path.join(d, n)) as f:
                rec = json.load(f)
            pid = int(n)
        except (OSError, ValueError):
            continue
        if not rec.get("sid"):
            continue
        seen.add(rec["sid"])
        info = _proc(pid)
        if info and info[1] == rec.get("start"):
            alive.add(rec["sid"])
    return seen - alive


# ---------------------------------------------------------------- leases

def _leases():
    try:
        with open(os.path.join(_dir(), "leases.json")) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    now = time.time()
    return {k: v for k, v in data.items() if v.get("until", 0) > now}


def _write_leases(data):
    c.write_atomic(os.path.join(_dir(), "leases.json"), json.dumps(data, indent=1))


LINES_MAX = 2_000_000  # the characters _lines reads; a file at or past it is cut (conflict fails closed on that)


def _lines(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read(LINES_MAX)
    except OSError:
        return None


def _region(text, snippet):
    """(first, last) 0-based lines of snippet in text, or None."""
    found = _regions(text, snippet)
    return found[0] if found else None


def _regions(text, snippet, every=False):
    """(first, last) 0-based lines of each occurrence of snippet in text: the first only, or all of them when every (an
    Edit's replace_all rewrites each one, so each is a region the edit lands in). Every occurrence counts (review: a cap
    let an edit past the 1000th match through unseen); the newlines are counted once, forward, so the scan is linear."""
    out, i, a, at = [], (text.find(snippet) if snippet else -1), 0, 0
    while 0 <= i:
        a += text.count("\n", at, i)
        at = i
        out.append((a, a + snippet.count("\n")))
        i = text.find(snippet, i + 1) if every else -1
    return out


def _unseen(text, edits):
    """T-6158 review: a multi-edit call (MultiEdit) whose later edit's old text is not in the file as read may match what an
    earlier edit of the same call writes, so it has no place in the file as read: True, and the caller counts it as a cut
    (a lease on any symbol there is a hit), never as a pass."""
    # T-7447 review: a later edit whose old text an earlier edit of the call writes can first match in that new text, a
    # place _regions (which reads only the unedited text) never sees: that is a cut too, so the check fails closed
    for i in range(1, len(edits)):
        old = edits[i][0] or ""
        if old not in text or any(old in (edits[j][1] or "") for j in range(i)):
            return True
    return False


def _indent(s):
    return len(s) - len(s.lstrip())


def enclosing(text, region, outer=False):
    """The innermost definition around a region, by indentation: its name, or None at top level.
    outer=True: the outermost function instead (a method is its own lease, not its class; T-3948).
    ponytail: indentation, not a parser; a language whose bodies aren't indented gets file-free edits."""
    lines = text.split("\n")
    a = region[0]
    want = next((_indent(lines[i]) for i in range(a, min(region[1] + 1, len(lines))) if lines[i].strip()), 0)
    found = None
    for i in range(min(a, len(lines) - 1), -1, -1):
        m = _DEF.match(lines[i])
        if m and (len(m.group(1)) < want or i == a):
            if not outer:
                return m.group(2)
            if found and re.search(r"\bclass\b", lines[i]):
                break  # the class around a method isn't the lease
            found, want = m.group(2), len(m.group(1))
    return found


def span(text, name):
    """(first, last) lines of the definition named name, or None."""
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        m = _DEF.match(ln)
        if m and m.group(2) == name:
            ind, end = len(m.group(1)), len(lines) - 1
            for j in range(i + 1, len(lines)):
                if lines[j].strip() and _indent(lines[j]) <= ind:
                    end = j - 1
                    break
            return i, end
    return None


def _edits(tool, ti):
    """(old, new, replace_all) per edit of an Edit or MultiEdit call."""
    if tool == "MultiEdit":
        return [(e.get("old_string"), e.get("new_string"), bool(e.get("replace_all")))
                for e in ti.get("edits") or [] if isinstance(e, dict)]
    return [(ti.get("old_string"), ti.get("new_string"), bool(ti.get("replace_all")))] if tool == "Edit" else []


def _builder_caller(p, briefs):
    """T-6238: whether a verb's caller is a builder: a headless pilot, or a folder a brief names as its lane. A lane
    shares its lead's session id, so the session alone never says the caller is a builder: a lead's take stays the
    lead's whatever leases its session holds (its builder's leases included), and a builder's take from the main
    checkout is the lead's take (a person's, kept past the return). A person's linked worktree that no brief names is no
    lane, so its takes stay theirs."""
    if c.headless_pilot():
        return True
    # the lane of the project it was handed (a lane's own Project), else the caller's folder's lane
    here = getattr(p, "lane", None)
    if not here:
        try:
            here = getattr(c.find_project(os.getcwd()), "lane", None)
        except OSError:
            here = None
    if here:
        want = os.path.realpath(here)
        if any(b.meta.get("lane") and os.path.realpath(str(b.meta.get("lane"))) == want for b in briefs):
            return True
    return False


def _lease_rel(p, path):
    """T-7341: the lease key of a file in the project. A tracked file keys by its path under the root, which lanes share, so
    a clash there is real. .fm-scratch is git-ignored and per worktree: its key is the resolved path in its own worktree,
    or two lanes' .fm-scratch/report.txt would be one file and the second lane would be refused by the first."""
    real = os.path.realpath(path)  # resolved: a symlink to a scratch folder keys the same file as the folder
    if ".fm-scratch" in os.path.relpath(real, os.path.realpath(p.root)).split(os.sep):  # also a lane nested under the root
        return real
    return os.path.relpath(path, p.root)


def after_edit(pl, p, path):
    """PostToolUse: lease what this session's edit landed in (a Write leases the file)."""
    sid, tool = _me(pl), pl.get("tool_name")
    if not sid or not path.startswith(p.root.rstrip("/") + "/"):
        return
    if tool == "Write":
        names = ["*"]
    else:
        text = _lines(path) or ""
        names = {n for _, new, _ in _edits(tool, pl.get("tool_input") or {})
                 if (r := _region(text, new)) and (n := enclosing(text, r, outer=True))}
    if not names:
        return
    if _unmerged(p, os.path.relpath(path, p.root)):  # T-8101: a merge resolution takes no lease on the file its index still holds unmerged
        return
    with c.lock(_dir()):  # T-6238: the return's mark precedes its release, which takes this lock: read the mark under it
        briefs = c.load_briefs(p)
        act = c.active_brief(briefs, p.lane)
        # T-3905: the lane the edited file sits in names its task, whoever's session edits it: a main session's edit in a
        # lane worktree is credited to that lane's task, not to the focused task of the main checkout
        lane_tid = _task_of_lane(briefs, path)
        if lane_tid and (act is None or act.id != lane_tid):
            act = next((b for b in briefs if b.id == lane_tid), None)
        # T-6238: a lane whose brief is not active (blocked, deferred, open) leases its edit under that brief's task, so its
        # return drops it; a closed brief's lane takes none (its successor's, or none); a plain linked worktree that no brief
        # names as its lane leases its edit as a main session does
        task = act
        # T-6238: the lane compares normalized (a brief's lane may carry a trailing slash, as _task_of_lane allows)
        if act is None and p.lane and any(os.path.normpath(str(b.meta.get("lane") or "")) == os.path.normpath(p.lane)
                                          for b in briefs):
            tid = _task_of_lane(briefs, p.lane)
            task = next((b for b in briefs if b.id == tid), None)
        # T-6339: an edit with no task (no active brief, no lane task) takes no lease, so no lease sits under task None
        if task is None:
            return
        # T-6238 review: a returned task's lane takes no lease from any session (nothing renews the return's release); an edit
        # outside that lane (a main session after a refocus) is leased under the task as any edit is
        if task.meta.get("builder_returned") and _task_of_lane(briefs, path) == task.id:
            return
        data = _leases()
        # T-6238: a lane's edit is tagged "edit" (its return drops it); a main checkout's edit under the focused task is the
        # person's, tagged "take" (its return keeps it, and it replaces a builder's tag on the same key: _claim)
        for n in names:
            _claim(data, p, sid, task.id, _lease_rel(p, path), n, LEASE_S,
                   by="edit" if (p.lane or lane_tid) else "take")
        _write_leases(data)


def _sh(s):  # a lane claim's id is short already and its prefix is what names it
    return s if s.startswith("lane-") else s[:8]


def _who(v):
    """T-5519: by its task when it has one (builders of one lead share its session id, so the session alone names the lead)."""
    if v.get("task"):
        return f"task {v['task']} (session {_sh(v['session'])})"
    return f"session {_sh(v['session'])}"


def _big_whole(path):
    """T-5519: (line count, first function names) of a file over LEASE_WHOLE_MAX lines, else None. An unreadable or
    missing file is not big: the take of a file that isn't there yet stays as it was."""
    try:
        if not os.path.isfile(path) or os.path.getsize(path) < LEASE_WHOLE_MAX:
            return None
        with open(path, errors="replace") as f:
            lines = f.read().split("\n")
    except OSError:
        return None
    if len(lines) <= LEASE_WHOLE_MAX:
        return None
    names = []
    for ln in lines:
        m = _DEF.match(ln)
        if m and not m.group(1) and m.group(2) not in names:
            names.append(m.group(2))
            if len(names) == 4:
                break
    return len(lines), names


def claim_overlaps(p, rel, sym, me, act=None, data=None):
    """T-1068: live leases of other sessions on the same file where either side is file-wide or the symbols match.
    A lease under my own task (a lane brief's pre-claim) is mine. T-1588: builder lanes share their main session's
    id, so a lease of my session under another task is that task's, not mine."""
    task = act.id if act else None
    return [v for v in (_leases() if data is None else data).values()
            if v["project"] == p.slug and v["file"] == rel
            and (v["session"] != me or (task and v.get("task") and v["task"] != task))
            and not (act and v["session"] == f"lane-{act.id}") and (v["symbol"] == sym or "*" in (sym, v["symbol"]))]


def _claim(data, p, me, task, rel, sym, seconds, advisory=False, by=None):
    """A claim is keyed per session and task (T-1588: lanes share a session), so claims on one file and symbol coexist
    instead of displacing each other. An advisory one (fm lease take --warn over an overlap) is listed but denies
    nobody's edit. The tag `by` says who took it: "scope" (lane start), "edit" (a lane's edit), "lane" (a lane builder's
    `lease take`), or "take" (a person's, in the main checkout). T-6238: the tags a builder's return drops are
    BUILDER_TAGS; "take" and no tag are the person's and survive it. A person's tag always wins its key (a lead's edit or
    take replaces a builder's tag); a builder's tag never replaces a person's; no tag keeps the old one."""
    key = f"{p.slug}:{rel}::{sym}@{me}" + (f"#{task}" if task else "")
    old_by = (data.get(key) or {}).get("by")
    if by != "take" and (not by or (key in data and old_by not in BUILDER_TAGS)):
        by = old_by
    data[key] = {
        "session": me, "task": task, "project": p.slug, "file": rel, "symbol": sym, "until": time.time() + seconds,
        "advisory": advisory, "boot": _boot()}  # T-3928: a lease of an older boot is dropped by sampo recover
    if by:
        data[key]["by"] = by


def _boot():
    from sampo import recover
    return recover.boot()


def preclaim(p, task_id, files, seconds=LEASE_S):
    """T-1068: a lane brief claims the task's concrete scope files up front, under the task id. A file another
    session holds live isn't taken from it: those come back as (file, holder) pairs."""
    me, skipped = f"lane-{task_id}", []
    with c.lock(_dir()):
        data = _leases()
        for f in files:
            if _big_whole(os.path.join(p.root, f)):  # T-3941: a whole file over LEASE_WHOLE_MAX lines is no pre-claim
                continue
            held = claim_overlaps(p, f, "*", me, data=data)
            if held:
                skipped.append((f, _who(held[0])))
            else:
                _claim(data, p, me, task_id, f, "*", seconds)
        _write_leases(data)
    return skipped


def scope_targets(p, b):
    """T-5594: the (file, symbol) pairs a task's scope names outright, the one place a brief's scope becomes leases (lane
    start's take and the brief's pre-claim both use it). A glob, a path outside the worktree and a directory name no
    file; a racing task names none (both sides edit the same files by design). A `./` is dropped, and `file::symbol`
    splits on the `::` (the symbol "*", the default, is the whole file)."""
    if b.meta.get("race") or b.meta.get("race_of"):
        return []
    named = {}  # T-9349: file -> the functions its plan names ("*": the whole file); a plain scope file then leases those
    for s in b.meta.get("functions") or []:
        f, _, n = str(s).rpartition("::")
        named.setdefault(f, set()).add(n or "*")
    out = []
    for s in b.meta.get("scope") or []:
        f, _, sym = str(s).strip().partition("::")
        f, sym = os.path.normpath(f.strip().rstrip("/") or "."), sym.strip() or "*"
        if f in (".", "..") or f.startswith("../") or os.path.isabs(f) or re.search(r"[*?\[]", f) \
                or (sym != "*" and re.search(r"[*?\[]", sym)) or os.path.isdir(os.path.join(p.root, f)) \
                or (f, sym) in out:
            continue
        if sym == "*" and named.get(f) and "*" not in named[f]:
            continue  # its plan names functions: those are the leases below, the rest of the file stays free
        out.append((f, sym))
    for f, names in named.items():  # T-9349: a function a plan names is leased by its name, whether or not scope lists the file
        for n in ["*"] if "*" in names else sorted(names):
            if (f, n) not in out and not os.path.isabs(f) and not f.startswith("../"):
                out.append((f, n))
    return out


def auto_take(pl, p, path):
    """T-6158: a builder's first edit of a symbol its focused task's scope names takes that symbol's lease before the edit
    lands, under the task id and tagged "scope" (as lane start's take does), so the builder never takes it by hand. Only
    free symbols are taken: one another live session holds stays with conflict, which refuses the edit as before. Writes
    only when it takes something, and an edit outside every scope target does nothing."""
    from sampo import cli
    if not p.lane:  # a builder's lane only: the main checkout's focused task is the lead's, and its edits take no lease
        return
    act = c.active_brief_fast(p, p.lane)  # T-6158 speed: only a brief whose frontmatter is active is parsed, never all
    # a returned builder's brief stays active, so its lane takes no lease after the return (after_edit's gate)
    if not act or act.meta.get("builder_returned") or not os.path.isfile(path):
        return
    rel = os.path.relpath(path, p.root)
    targets = [(f, s) for f, s in scope_targets(p, act) if f == rel]
    if not targets:
        return
    ti = pl.get("tool_input") or {}
    if pl.get("tool_name") == "Write":
        names = {"*"}
    elif (text := _lines(path)) is None or len(text) >= LINES_MAX:
        names = {"*"}  # T-6158 review: cut at LINES_MAX or unreadable: the symbol the edit replaces is past what we read
    else:
        edits = list(_edits(pl.get("tool_name"), ti))  # the text the edit replaces: still in the file
        names = {"*"} if _unseen(text, edits) else {n for old, _, every in edits  # T-6158 review: a later MultiEdit edit's text
                 for r in _regions(text, old, every) if (n := enclosing(text, r, outer=True))}
    want = [(f, s) for f, s in targets if s in names or s == "*" or "*" in names]
    if want:
        take_scope(p, act.id, want, me=_me(pl))


def take_scope(p, task_id, targets, seconds=LEASE_S, me=None):
    """T-5594: a builder's `sampo lane start` takes the task's concrete scope files (scope_targets' pairs) as its session's
    leases under the task id, so it never takes them by hand, and tags them "scope" so the return drops them alone. A
    target another live session holds (on an overlapping symbol, or the whole file, or a session's lease under another
    task) isn't taken: those come back as (name, holder) pairs, as preclaim's do. The lane's own pre-claim is not a
    holder. One lock, one write; a second start re-takes the same keys."""
    from sampo import cli
    me, taken, held = _sid(me) or _sid(cli.session()) or "user", [], []
    with c.lock(_dir()):
        data = _leases()
        for f, sym in targets:
            name = f if sym == "*" else f"{f}::{sym}"
            if sym == "*" and _big_whole(os.path.join(p.root, f)):  # T-3941: a whole file over LEASE_WHOLE_MAX lines is no take
                continue  # (the manual take refuses it too without --whole): its functions stay free for the other lanes
            busy =[v for v in data.values() if v["project"] == p.slug and v["file"] == f
                    and v["session"] != f"lane-{task_id}" and (v["symbol"] == sym or "*" in (sym, v["symbol"]))
                    and (v["session"] != me or (v.get("task") and v["task"] != task_id))]
            if busy:
                held.append((name, _who(busy[0])))
            else:
                _claim(data, p, me, task_id, f, sym, seconds, by="scope")
                taken.append(name)
        if taken:
            _write_leases(data)
    return taken, held


def release(p, task_id, preclaim=True, by=None, wait=5.0):
    """T-1068: drop a lane's pre-claims (its lane is merged, removed or being resumed), and (T-1588) the leases its
    builder's edits and takes made under the task. T-3398: only this project's (task ids repeat across projects);
    preclaim=False keeps the lane pre-claim (a blocked lane resumes). T-5594: `by` narrows the task's leases to those
    taken by one of those tags; T-6238: a builder's return passes BUILDER_TAGS, so a person's take on the task stays.
    `wait` is the bus lock's wait in seconds."""
    by = (by,) if isinstance(by, str) else tuple(by or ())
    with c.lock(_dir(), timeout=wait):
        data = _leases()
        lane = lambda v: v["session"] == f"lane-{task_id}"  # its pre-claim is tagged with the task too
        keep = {k: v for k, v in data.items() if v.get("project") != p.slug
                or (lane(v) and not preclaim) or (not lane(v) and (v.get("task") != task_id
                                                                   or (by and v.get("by") not in by)))}
        gone = [v for k, v in data.items() if k not in keep]
        if gone:
            _write_leases(keep)
    _resolved(p, [v for v in gone if v["project"] == p.slug and not v["session"].startswith("lane-")])  # T-3950
    if not by:  # T-9351: a lane released whole (merged, removed, recovered) posts no more; a return keeps its post for the land
        drop_intents(p, task_id, wait)


def release_return(p, task_id):
    """A builder's return drops its task's builder leases (BUILDER_TAGS), whichever path records the return
    (the SubagentStop hook, a local builder, a headless resolver). One try under a 5 s bus-lock wait, one under 15 s.
    True when dropped; False when both waits timed out or the bus state folder is unusable (the leases stand until
    they lapse). An OSError from the state folder (a file where it should be, a root-owned folder) never escapes."""
    try:
        for wait in (5.0, 15.0):
            try:
                release(p, task_id, preclaim=False, by=BUILDER_TAGS, wait=wait)
                finish_intent(p, task_id, wait)  # T-10733: the post stays, as a finished one, until the lane lands
                return True
            except c.LockTimeout:
                pass
    except OSError:
        return False
    return False


# ---------------------------------------------------------------- intents (T-9351)
# A lane posts what its task plans to edit at start (its files and functions) and what its commits changed (functions),
# to bus/intents.json. A peer's post is a claim: a queued task whose planned function a live peer claims waits, and a
# builder about to edit a function a live peer changed is told to merge that peer's branch first (intent_conflict).

INTENT_S = 2 * LEASE_S  # a post lives this long past the lane's last post; a release or the task's close drops it at once
FINISHED_S = 24 * 3600  # T-10733: a finished lane's post (its builder returned) lives this long: until its land, not a building lane's lapse
GIT_COMMIT = re.compile(r"\bgit\b(?:\s+(?:-C\s+\S+|-c\s+\S+|--no-pager|--\S+))*\s+commit\b")  # a Bash command that commits


def _intent_key(p, task_id):
    return f"{p.slug}:{task_id}"


def _intents(strict=False):
    """The posts still live (renewed by each post within INTENT_S), keyed by project and task. A file that is not a JSON
    object reads as no posts; strict (a writer's read) raises instead, so a writer never overwrites peers' posts it can't read."""
    try:
        with open(os.path.join(_dir(), "intents.json")) as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("intents.json is not an object")
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        if strict:
            raise
        return {}
    now = time.time()
    return {k: v for k, v in data.items() if isinstance(v, dict) and v.get("until", 0) > now}


def _write_intents(data):
    c.write_atomic(os.path.join(_dir(), "intents.json"), json.dumps(data, indent=1))


def live_intents(p, building=False):
    """T-9351: the live posts of p's project whose task is still open: a closed task's lane is no peer. T-10733:
    building=True leaves out the finished ones (a lane whose builder returned and that waits to land)."""
    status = {b.id: b.status for b in _briefs_now(p)}
    return [v for v in _intents().values() if v.get("project") == p.slug and status.get(v.get("task")) not in c.CLOSED
            and not (building and v.get("finished"))]


def _put_intent(p, task_id, fill):
    """One post's record under the bus lock: fill(rec) gets the record as it stands (planned and changed empty when new)
    and returns the record's new fields; the lane, task, project and branch are kept or set; the post is renewed.
    A post written here is a building lane's: a finished flag is cleared (T-10733: a builder that works again is building)."""
    key = _intent_key(p, task_id)
    with c.lock(_dir()):
        data = _intents(strict=True)  # a file it can't read is raised, never overwritten: peers' posts stay
        rec = dict(data.get(key) or {"planned": [], "changed": [], "files": []})
        rec.pop("finished", None)
        rec.update(fill(rec))
        rec.update({"project": p.slug, "task": task_id, "lane": p.root,
                    "branch": rec.get("branch") or f"foreman/{task_id}", "until": time.time() + INTENT_S})
        data[key] = rec
        _write_intents(data)
    return rec


def post_intent(p, task_id, targets, branch=None):
    """T-9351: a lane's start posts the files its task plans to edit and the functions among them (scope_targets' pairs,
    file::symbol; a whole-file target names no function)."""
    planned = sorted({f"{f}::{s}" for f, s in targets if s != "*"})
    files = sorted({f for f, _ in targets})
    return _put_intent(p, task_id, lambda rec: {"branch": branch or rec.get("branch"), "files": files, "planned": planned})


def _changed_functions(root):
    """The functions the lane's last commit changed, as file::symbol: the new side of each hunk, the function around it.
    ponytail: indentation, not a parser (enclosing); top-level code names no function and is left out."""
    try:
        out = subprocess.run(["git", "-C", root, "-c", "core.quotePath=false", "show", "-U0", "--format=", "--no-color",
                              "--no-ext-diff", "HEAD"],  # quotePath off: a non-ASCII path reads as itself, not quoted
                             capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return []
    if out.returncode != 0:
        return []
    names, path, spans = [], None, {}
    for ln in out.stdout.splitlines():
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None  # a deleted file (/dev/null) changes no function
            if path and path.endswith("\t"):  # git ends a header with a TAB when the path has a space
                path = path[:-1]
            continue
        m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", ln)
        if m and path:
            start, count = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
            spans.setdefault(path, []).append((start - 1, start + max(count, 1) - 2))  # 0-based, the new side's lines
    for path, regions in spans.items():
        text = _lines(os.path.join(root, path))
        if text is None:
            continue
        for region in regions:
            fn = enclosing(text, region, outer=True)
            if fn and f"{path}::{fn}" not in names:
                names.append(f"{path}::{fn}")
    return sorted(names)


def post_commit(p):
    """T-9351: a builder's commit posts the functions it changed, under its lane's task (renews the post). A commit outside
    a lane, or in a lane whose task is no longer open, posts nothing."""
    if not p.lane:
        return None
    task = _task_of_lane(_briefs_now(p), p.lane)
    if not task:
        return None
    changed = _changed_functions(p.root)
    if not changed:
        return None

    def fill(rec):
        files = set(rec.get("files") or []) | {n.split("::", 1)[0] for n in changed}
        return {"changed": sorted(set(rec.get("changed") or []) | set(changed)), "files": sorted(files)}
    return _put_intent(p, task, fill)


def finish_intent(p, task_id, wait=5.0):
    """T-10733: a builder's return makes its lane's post a finished one: the claim stays until the lane lands (its release
    drops it) or FINISHED_S passes. A task with no live post makes none; an unreadable file or a busy lock leaves the post
    as it is (it lapses like a building one). True when the post is finished."""
    key = _intent_key(p, task_id)
    try:
        with c.lock(_dir(), timeout=wait):
            try:
                data = _intents(strict=True)
            except ValueError:
                return False
            rec = data.get(key)
            if not rec:
                return False
            rec.update({"finished": c.now(), "until": time.time() + FINISHED_S})
            _write_intents(data)
            return True
    except (OSError, c.LockTimeout):
        return False


def intent_claims(p, task_id, functions, posts=None, building=False):
    """T-9351: the live peers' posts that claim one of these functions (file::symbol), planned or changed: (function, peer
    task) pairs. The task's own post never claims against it; posts is live_intents(p), read once by a caller's pass.
    T-10733: building=True counts a building peer's post only; a finished one (it waits to land) is no hold on a queued task."""
    want = set(functions)
    if not want:
        return []
    return [(fn, v["task"]) for v in (live_intents(p) if posts is None else posts) if v.get("task") != task_id
            and not (building and v.get("finished"))
            for fn in sorted((set(v.get("planned") or []) | set(v.get("changed") or [])) & want)]


def _landed(root, branch):
    """Whether the lane's branch is already in the worktree's HEAD (or the branch is gone): then its changes are here."""
    try:
        has = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", f"{branch}^{{commit}}"],
                             capture_output=True, text=True, timeout=30).returncode == 0
        if not has:
            return True
        return subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", branch, "HEAD"],
                              capture_output=True, text=True, timeout=30).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return True


def intent_conflict(pl, p, path, tool, ti):
    """T-9351: why a live peer's changed function asks this builder to merge that peer's branch before its edit, or None.
    Only a builder's lane is asked; a Write asks about every changed function of the file; a file the index holds
    unmerged is a merge resolution (no block); a peer already merged into HEAD asks nothing."""
    if not p.lane or not path.startswith(p.root.rstrip("/") + "/"):
        return None
    rel = _lease_rel(p, path)
    mine = _own_task_of(p)
    if mine:
        _renew_intent(p, mine)  # T-9351: every edit renews the lane's post, so a long edit run without a commit keeps its claim
    peers = [v for v in live_intents(p) if v.get("task") != mine
             and any(fn.split("::", 1)[0] == rel for fn in v.get("changed") or [])]  # this file only, before any git call
    if not peers or _unmerged(p, rel):
        return None
    text = _lines(path)
    edits = list(_edits(tool, ti))
    if tool == "Write" or text is None or len(text) >= LINES_MAX or _unseen(text, edits):
        names = None  # a whole-file write, or a text we can't read whole: any changed function of the file is hit
    else:
        names = {n for old, _, every in edits for r in _regions(text, old, every)
                 if (n := enclosing(text, r, outer=True))}
        if not names:
            names = None  # no enclosing function (a decorator or comment above a def): fail closed, any changed function of the file
    for v in peers:
        hits = sorted(fn for fn in v["changed"] if fn.split("::", 1)[0] == rel
                      and (names is None or fn.split("::", 1)[1] in names))
        if hits and not _landed(p.root, v.get("branch") or f"foreman/{v['task']}"):
            branch = v.get("branch") or f"foreman/{v['task']}"
            return (f"Sampo intent: {v['task']} changed {hits[0]} on its branch {branch}, which is not in your HEAD yet: "
                    f"merge it first (git merge {branch}), then edit.")
    return None


def _own_task_of(p):
    return _task_of_lane(_briefs_now(p), p.lane) if p.lane else None


def _renew_intent(p, task_id):
    """T-9351: an edit renews the lane's live post once half its life has passed. A post that is gone or lapsed is not
    revived here (its lane was released); an unreadable file or a busy lock is skipped, the post lapses on its own."""
    key = _intent_key(p, task_id)
    try:
        with c.lock(_dir(), timeout=5.0):
            data = _intents(strict=True)
            rec = data.get(key)
            if not rec or rec.get("until", 0) - time.time() > INTENT_S / 2:
                return
            rec["until"] = time.time() + INTENT_S
            _write_intents(data)
    except (OSError, ValueError, c.LockTimeout):
        return


def drop_intents(p, task_id, wait=5.0):
    """T-9351: a task's post is dropped when its lane is released (merged, removed or recovered). A file it can't read or
    a busy lock leaves the post to lapse: a release never fails on it."""
    key = _intent_key(p, task_id)
    try:
        with c.lock(_dir(), timeout=wait):
            try:
                data = _intents(strict=True)
            except ValueError:
                return  # a file that is not a post list is left as it is
            if data.pop(key, None) is not None:
                _write_intents(data)
    except (OSError, c.LockTimeout):
        return


NOTE_EVERY_S = 600  # T-3950: one lease-block note per sender and holder in this long
BLOCK_NOTE = "Sampo lease note: session "


def _mail():
    try:
        with open(os.path.join(_dir(), "mail.jsonl")) as f:
            return [m for m in (json.loads(x) for x in f if x.strip()) if isinstance(m, dict)]
    except (OSError, ValueError):
        return []


def _tell_holder(p, sender, v, what, now=None):
    """T-3950: tell the lease holder a session was denied its file, as a bus note its next tool call shows. At most one
    per sender and holder in NOTE_EVERY_S (a retrying edit isn't a stream of mail). The sent message, or None."""
    sender, holder, now = _sid(sender), v["session"], time.time() if now is None else now
    if not sender or sender == holder or holder.startswith("lane-"):
        return None
    for m in reversed(_mail()):
        if now - m.get("t", 0) >= NOTE_EVERY_S:
            break  # mail is in time order: older ones are outside the window
        if m.get("from") == sender and m.get("to") == holder and str(m.get("text", "")).startswith(BLOCK_NOTE):
            return None
    return send(holder, f"{BLOCK_NOTE}{_sh(sender)} was denied {what}, which you hold. Tell it when you are done "
                        f"(fm bus send {_sh(sender)} \"<text>\") or drop it: fm lease drop {what.partition('::')[0]}.",
                "note", sender)


def read_receipt(to, t):
    """T-3950: whether session `to` has been shown mail sent at time t (its seen mark passed it)."""
    try:
        with open(os.path.join(_dir(), f"seen-{_sid(to)}")) as f:
            return float(f.read().strip() or 0) >= t
    except (OSError, ValueError):
        return False


def _minutes(a, b):
    ta, tb = c.parse_ts(a), c.parse_ts(b)
    return max(0.0, (tb - ta).total_seconds() / 60) if ta and tb else None


def lease_stats(events, mail):
    """T-3950: the A/B for lease blocks, from lease_block and lease_resolved events (oldest first) and the mail kept:
    blocks (a retry of one block counts once), those resolved, those resolved with no steer from outside the two
    sessions between (the main thread or the user: no lane waited on it), and the median minutes to resolve (n)."""
    blocks, resolved = [], [e for e in events if e.get("event") == "lease_resolved"]
    open_ = {}
    for e in events:
        d = e.get("data") or {}
        if e.get("event") == "lease_block":
            k = (e.get("session_id"), d.get("holder"), d.get("what"))
            if k not in open_:
                open_[k] = e
                blocks.append(e)
        elif e.get("event") == "lease_resolved":
            for k in [k for k in open_ if k[1:] == (d.get("holder"), d.get("what"))]:
                del open_[k]  # the next block on it is a new one
    mins, free = [], 0
    for b in blocks:
        d = b.get("data") or {}
        r = next((x for x in resolved if (x.get("data") or {}).get("holder") == d.get("holder")
                  and (x.get("data") or {}).get("what") == d.get("what") and x["ts"] >= b["ts"]), None)
        m = _minutes(b["ts"], r["ts"]) if r else None
        if m is None:
            continue
        mins.append(m)
        t0, t1 = c.parse_ts(b["ts"]).timestamp(), c.parse_ts(r["ts"]).timestamp()
        pair = {b.get("session_id"), d.get("holder")}
        if not any(t0 <= x.get("t", 0) <= t1 and x.get("from") not in pair and (x.get("to") in pair or x.get("to") == "all")
                   for x in mail):
            free += 1
    mins.sort()
    mid = (mins[(len(mins) - 1) // 2] + mins[len(mins) // 2]) / 2 if mins else None
    return {"blocks": len(blocks), "resolved": len(mins), "without_main": free, "median_minutes": mid, "n": len(mins)}


def _resolved(p, gone):
    """T-3950: leases that were released: for each a recent block was recorded on, a lease_resolved event."""
    if not gone:
        return
    blocked = {((e.get("data") or {}).get("holder"), (e.get("data") or {}).get("what"))
               for e in c.ledger_events(p, kinds=["lease_block"], since=c.iso(time.time() - 86400))}
    for v in gone:
        what = v["file"] if v["symbol"] == "*" else f"{v['file']}::{v['symbol']}"
        if (v["session"], what) in blocked:
            c.log_event(p, "lease_resolved", data={"holder": v["session"], "what": what}, session=v["session"])


def _unmerged(p, rel):
    """T-8101: whether the index of the worktree p.root lists rel unmerged (a merge's conflict that git add has not settled).
    Only that worktree's own index counts, and the path must match exactly (-z: no quoting, no pathspec globs). Any git
    failure answers False, so the lease holds: an index that cannot be read never lets an edit past a lease."""
    try:
        r = c._git(p.root, "ls-files", "-u", "-z", timeout=10, proc=True)
    except Exception:  # noqa: BLE001 - unreadable index: fail closed, the lease stands
        return False
    return r.returncode == 0 and rel in {row.split("\t", 1)[-1] for row in r.stdout.split("\0") if "\t" in row}


def conflict(pl, p, path):
    """PreToolUse: why another session's lease forbids this edit, or None."""
    sid, tool = _me(pl), pl.get("tool_name")
    if not path.startswith(p.root.rstrip("/") + "/"):
        return None
    rel = _lease_rel(p, path)
    # T-1138: a lane's pre-claim (lane-<id>) is advisory: lanes edit separate worktrees and the merge settles overlaps;
    # blocking stalled a parallel builder on a 5,000-line shared file. Explicit leases (fm lease take) still deny.
    # T-6158: builder lanes of one lead share its session id, so in a lane a lease under another task is held whoever's session
    act = c.active_brief_fast(p, p.lane) if p.lane else None
    held = [v for v in _leases().values() if v["project"] == p.slug and v["file"] == rel
            and (v["session"] != sid or (act and v.get("task") and v["task"] != act.id))
            and not v.get("advisory") and not v["session"].startswith("lane-")]
    # T-6238: a lease of the editing pilot's own task is that task's (a fix session of its lane): no block, no holder
    # note, whoever took it (a builder's or a person's take). Only where its lane holds this edit: a session of another
    # task is held by the lease. Only a pilot pays for that check (its briefs are read only when a lease stands on the file)
    if held:
        own = _own_task(p, path)
        held = [v for v in held if not (own and v.get("task") == own)]
    if not held:
        return None
    if _unmerged(p, rel):  # T-8101: a lane settling its own merge conflict edits the file its index holds unmerged: no block
        return None
    text = _lines(path)
    # T-6158 review: a file cut at LINES_MAX (or unreadable) has symbols and matches past the cut that we can't see, so
    # it counts as a conflict with any lease held on it, never as a pass
    cut = text is None or len(text) >= LINES_MAX
    text = text or ""
    edits = list(_edits(tool, pl.get("tool_input") or {}))
    cut = cut or _unseen(text, edits)  # T-6158 review: a MultiEdit's later edit can match text its earlier one writes
    regions = [r for old, _, every in edits for r in _regions(text, old, every)]
    for v in held:
        s = None if v["symbol"] == "*" else span(text, v["symbol"])
        hit = tool in ("Write", "NotebookEdit") or v["symbol"] == "*" or cut or (
            s and any(r[0] <= s[1] and s[0] <= r[1] for r in regions))
        if hit:
            left = int((v["until"] - time.time()) // 60) + 1
            what = rel if v["symbol"] == "*" else f"{rel}::{v['symbol']}"
            if sid:  # T-3950: the holder learns it blocks someone, once per pair per 10 min
                try:
                    told = _tell_holder(p, sid, v, what)
                    c.log_event(p, "lease_block", data={"holder": v["session"], "what": what, "note_sent": bool(told)},
                                session=sid)
                except Exception:  # noqa: BLE001
                    pass  # the denial stands whatever the note does: a LockTimeout (not an OSError) would let the edit through
            return (f"Sampo lease: {what} is leased by {_who(v)} for {left} more min, which is editing it now. "
                    f"Work elsewhere meanwhile, or ask it: fm bus send {_sh(v['session'])} \"<what you need>\".")
    return None


# ---------------------------------------------------------------- commands

def cmd_bus(args):
    from sampo import cli
    me = cli.session()
    if args.action == "send":
        if len(args.words) < 2:
            raise cli.UsageError('fm bus send <session|all> "<text>" [--type note|steer|stop] [--wake]')
        msg = send(args.words[0], " ".join(args.words[1:]), args.type, me)
        woke = [s for s in ([x["session_id"] for x in live()] if msg["to"] == "all" else [msg["to"]])
                if args.wake and wake(s)]
        # review: a 6+ char prefix delivers (_for), so it is alive too
        alive = msg["to"] == "all" or any(_addressed(msg["to"], x.get("session_id") or "") for x in live())
        seen = None if alive else _last_seen(msg["to"])  # T-3978: a dead target is said so, never taken silently
        text = f"Sent to {msg['to']}" + (f"; woke {len(woke)}" if woke else "") + "."
        if not alive:
            text += (f" {msg['to']} has not been seen alive in the last {LIVE_S // 60} min"
                     + (f" (last seen {seen})" if seen else " (no session by that id)")
                     + "; the note waits in the bus and is shown on its next tool call or stop.")
        return cli.out(args, dict(msg, woke=woke, alive=alive, last_seen=seen), text)
    if args.action == "watch":
        import signal
        import sys
        for s in (signal.SIGTERM, signal.SIGHUP):  # T-0819: Claude Code ends a monitor with a signal; exit runs finally
            signal.signal(s, lambda *_: sys.exit(0))
        watch(args.words[0] if args.words else None)
        return 0
    if args.action == "receipt":  # T-3950: for the notes this session sent, whether each was shown to its addressee
        rows = [dict(to=m["to"], ts=m["ts"], text=m["text"], read=read_receipt(m["to"], m["t"]))
                for m in _mail() if _sid(me) and m.get("from") == _sid(me) and m.get("to") != "all"][-8:]
        return cli.out(args, {"receipts": rows}, "\n".join(
            f"{r['ts'][11:16]} to {r['to'][:8]}: {'read' if r['read'] else 'unread'}: {c.fit(r['text'], 70)}"
            for r in rows) or "No notes sent.")
    msgs = unread(me or (args.words[0] if args.words else ""), mark=True)
    return cli.out(args, {"messages": msgs}, render(msgs) if msgs else "No unread mail.")


def cmd_lease(args):
    from sampo import cli
    p = cli.resolve(args)
    if args.action == "stats":  # T-3950: the A/B for lease blocks, from the ledger's lease events and the mail kept
        r = lease_stats(c.ledger_events(p, kinds=["lease_block", "lease_resolved"]), _mail())
        mid = r["median_minutes"]
        return cli.out(args, r, f"{r['blocks']} block(s) on a lease; {r['resolved']} resolved, "
                                f"{r['without_main']} of them without the main thread; median "
                                + (f"{mid:.1f} min to resolve" if mid is not None else "n/a") + f" (n={r['n']}). "
                                "Blocks whose lease expired or is still held count as unresolved: expiries aren't logged.")
    me = _sid(cli.session()) or "user"
    forced, wholes, already = [], [], []  # already: T-4475, the named paths no live lease held when the drop ran
    if args.force and not (args.action == "drop" and args.target):
        raise cli.UsageError("--force names a lease to drop: fm lease drop FILE[::SYMBOL]... --force")
    with c.lock(_dir()):
        data = _leases()
        before = dict(data)
        briefs = c.load_briefs(p) if args.action in ("take", "drop") else []
        act = c.active_brief(briefs, p.lane) if briefs else None
        closed_ids = {b.id for b in briefs if b.status in c.CLOSED}

        def mine(v):  # T-1216, T-1416: the active task's only: builder lanes share their main session's id
            if v["project"] != p.slug:
                return False
            if p.lane and act is not None and v["session"] == f"lane-{act.id}":  # only from the lane itself
                return True  # T-3371: the active task's own lane pre-claims are the caller's (a lane's bare drop said "Dropped 0")
            if v["session"] != me:
                return False
            if p.lane:  # T-4208: a lane's bare drop frees its own tasks' leases; the parent's taskless and other tasks' stay
                own = {act.id} if act is not None else set()
                own |= {b.id for b in briefs if b.id in closed_ids and b.meta.get("lane") == p.lane}  # a closed own task too (review)
                return v.get("task") in own  # a lane shares its parent's session id: the parent's leases stay
            if act is not None:
                return v.get("task") in (act.id, None)
            return v.get("task") is None or v["task"] in closed_ids  # T-2870, T-3371: an id this checkout can't see is another lane's
        if args.action == "drop" and not args.target:  # T-1134: bare drop releases what this session holds here
            data = {k: v for k, v in data.items() if not mine(v)}
            _write_leases(data)
        elif args.action in ("take", "drop"):
            if not args.target:
                raise cli.UsageError(f"fm lease {args.action} FILE[::SYMBOL]...")
            todo = []
            for t in args.target:
                rel, _, sym = t.partition("::")
                if not os.path.exists(rel) and os.path.exists(os.path.join(p.root, rel)):  # T-1148: root-relative from a subdir
                    rel = os.path.join(p.root, rel)
                rel = _lease_rel(p, os.path.abspath(rel))
                big = _big_whole(os.path.join(p.root, rel)) if args.action == "take" and sym in ("", "*") else None  # FILE::* is whole too
                if big and not (getattr(args, "whole", None) or "").strip():  # T-5519: a module-wide claim blocks every builder
                    raise cli.UsageError(
                        f"{rel} is {big[0]} lines: name the functions you edit, {rel}::name"
                        + (f" (it has {', '.join(big[1])}…; sampo outline {rel} lists them)" if big[1]
                           else f" (sampo outline {rel} lists them)")
                        + ", or --whole \"reason\" to claim the whole file (logged)")
                if big:
                    wholes.append((rel, args.whole.strip()))
                todo.append((rel, sym or "*"))

            def sibling(v):  # T-5720: a builder lane shares its parent's session id, so another task's hold of mine here
                return bool(p.lane) and act is not None and v["session"] == me and v.get("task") != act.id
            hits = [(f"{r}::{s}", v) for r, s in todo for v in claim_overlaps(p, r, s, me, act, data)]
            # T-3283: a lane's pre-claim (lane-<id>) is advisory, as edits treat it (T-1138): a take notes it, never refuses
            lanes = [(t, v) for t, v in hits if v["session"].startswith("lane-")]
            sibs = [(t, v) for t, v in hits if sibling(v)]  # T-5720: advisory like a pre-claim: noted, never refused
            hits = [(t, v) for t, v in hits if not v["session"].startswith("lane-") and not sibling(v)]
            if args.action == "take" and hits and not args.warn:  # T-1068: refuse the whole claim, taking none of it
                if getattr(args, "json", False):
                    cli.out(args, {"refused": [{"target": t, "session": v["session"], "task": v.get("task")}
                                                 for t, v in hits]}, None)
                    return 1
                raise cli.UsageError("; ".join(f"{t} overlaps {_who(v)}" for t, v in hits)
                                       + " (--warn takes it anyway)")
            for t, v in hits if args.action == "take" else []:
                print(f"warning: {t} overlaps {_who(v)}", file=sys.stderr)
            for t, v in lanes if args.action == "take" else []:
                print(f"note: {t} overlaps lane pre-claim {_who(v)}; taken (pre-claims are advisory)", file=sys.stderr)
            for t, v in sibs if args.action == "take" else []:
                print(f"note: {t} overlaps {_who(v)} in a sibling lane (a lane shares its parent's session id); taken",
                      file=sys.stderr)
            builder = _builder_caller(p, briefs) if args.action == "take" else False  # T-6238: a person's take is theirs
            took = []  # T-6238: what was taken, not what was asked: a target a return skips is no take
            for rel, sym in todo:
                if args.action == "drop":  # T-1216: a file named alone drops each of its symbol leases too
                    # T-4475: a symbol named drops the file-wide lease that covers it too (a builder's whole-file take)
                    # T-4475: a symbol drop takes the caller's own file-wide lease; another holder's file-wide claim stays
                    # (the review: --force on f dropped A's whole-file take), but is named as covering the path
                    covers = lambda v: v["project"] == p.slug and v["file"] == rel and (sym == "*" or v["symbol"] in (sym, "*"))
                    hit = lambda v: v["project"] == p.slug and v["file"] == rel and (
                        sym == "*" or v["symbol"] == sym or (v["symbol"] == "*" and mine(v)))
                    if not any(covers(v) for v in before.values()):  # T-4475: no live lease holds this path: already gone
                        already.append(f"{rel}::{sym}")
                    for v in data.values():  # T-3371: another holder's lease goes only with --force
                        if covers(v) and not mine(v):
                            if not hit(v):
                                print(f"kept: {rel}::{v['symbol']} is held by {_who(v)} (a file-wide claim, not released by {rel}::{sym})",
                                      file=sys.stderr)
                            elif args.force:
                                forced.append(v)
                            else:
                                print(f"kept: {rel}::{v['symbol']} is held by {_who(v)} (--force drops it)", file=sys.stderr)
                    data = {k: v for k, v in data.items() if not (hit(v) and (args.force or mine(v)))}
                elif (act is not None and p.lane and act.meta.get("builder_returned")
                      and _task_of_lane(briefs, os.path.join(p.root, rel)) == act.id):  # T-6238: nothing renews a return
                    print(f"note: {rel}::{sym} not leased: {act.id}'s builder has returned, its lane takes no lease", file=sys.stderr)
                else:
                    took.append(f"{rel}::{sym}")
                    _claim(data, p, me, act.id if act else None, rel, sym, args.minutes * 60,
                           by="lane" if builder else "take",  # T-6238: a builder's take is its lane's, not a person's
                           advisory=any(not v["session"].startswith("lane-") and not sibling(v)  # T-3283, T-5720: not holds
                                        for v in claim_overlaps(p, rel, sym, me, act, data)))
            _write_leases(data)
    for rel, why in wholes:  # T-5519: a whole-file claim on a big file is logged with its reason
        c.log_event(p, "lease.whole", task=act.id if act else None, data={"file": rel, "reason": why[:200], "by": me})
    for v in forced:  # T-3371: a forced drop of another holder's lease is logged and the holder told
        c.log_event(p, "lease.forced_drop", task=v.get("task"), data={"file": v["file"], "symbol": v["symbol"],
                                                                        "holder": v["session"], "by": me})
        send(v["session"], f"your lease on {v['file']}::{v['symbol']} was dropped with --force by {me}", sender=me)
    rows = [v for v in data.values() if v["project"] == p.slug]
    if args.action == "drop":  # T-1205, T-1729: what this drop released, only that (fm lease list shows the rest)
        gone = [f"{v['file']}::{v['symbol']}" for k, v in before.items() if k not in data]
        _resolved(p, [v for k, v in before.items() if k not in data])  # T-3950
        # T-1731 review: a lane's pre-claims are held under lane-<ID>, not this session: say they stay
        lane = sum(1 for v in rows if act and v.get("task") == act.id and v["session"] != me) if not args.target else 0
        # T-4244: a bare drop says which of the session's leases it kept, and whose task holds them (the count alone hid that)
        kept = [] if args.target else [v for v in before.values()
                                       if v["project"] == p.slug and v["session"] == me and not mine(v)]
        kept_text = (f"\nkept {len(kept)} lease(s) of this session under other tasks or none:"
                     + "".join(f"\nkept: {v['file']}::{v['symbol']} ({v.get('task') or 'no task'})" for v in kept[:8])
                     + (f"\n… {len(kept) - 8} more" if len(kept) > 8 else "")) if kept else ""
        return cli.out(args, {"leases": rows, "dropped": len(gone), "released": gone, "lane_claims": lane,
                              "kept": [f"{v['file']}::{v['symbol']}" for v in kept], "already_gone": already},
                         f"Dropped {len(gone)} lease(s)." + "".join(f"\ndropped: {x}" for x in gone[:8])
                         + (f"\n… {len(gone) - 8} more" if len(gone) > 8 else "")
                         + kept_text
                         + (f"\nalready gone: {', '.join(already)}" if already else "")  # T-4475: zero is not a miss
                         + (f"\nstill held: {lane} lane claim(s) of {act.id}, freed when its lane merges or is removed "
                            "(fm lease list)" if lane else ""))  # T-1837: a bare count read as unfinished work
    if args.action == "take":  # T-1748: what this take claimed, only that (overlaps were warned on stderr)
        return cli.out(args, {"leases": rows, "took": took},
                         f"Took {len(took)} lease(s)." + "".join(f"\ntook: {x}" for x in took[:8])
                         + (f"\n… {len(took) - 8} more" if len(took) > 8 else ""))
    return cli.out(args, {"leases": rows}, "\n".join(
        f"{v['file']}::{v['symbol']}  {_who(v)}"
        + f", {int((v['until'] - time.time()) // 60) + 1} min left" for v in rows) or "No leases held.")


REMOTE_S = 60  # a remote's tiles are refreshed (detached, over the user's own ssh) when older than this
REMOTE_FM = "$HOME/.claude/sampo/plugin/bin/fm"  # T-6600 review: a fixed default, never this machine's home name (stored into remotes.json); pass FM_PATH for an older remote


def rows(sessions=None):
    """The conductor's view of each live session here."""
    leases = _leases().values()
    out = []
    for s in live() if sessions is None else sessions:
        sid = s["session_id"]
        p = c.find_project(s["cwd"]) if s.get("cwd") and os.path.isdir(s["cwd"]) else None
        act = c.active_brief_fast(p, p.lane) if p else None  # T-3580: not every brief parsed per session per pane poll
        out.append({"session": sid, "project": s.get("project"), "task": act.id if act else None,
                    "title": c.fit(act.title, 80) if act else None, "context_pct": s.get("context_pct"),
                    "seen": s.get("ts"), "model": s.get("model"),  # T-3701: the pane's SESSIONS panel names it
                    "tmux": bool(s.get("tmux_pane")), "mail": len(unread(sid, mark=False)),
                    "leases": sum(v["session"] == sid for v in leases)})
    return out


def _fm_ok(fm):
    """T-4240 review: an fm path is a plain path, never a shell line: every ssh command runs it unquoted on the remote."""
    return isinstance(fm, str) and bool(re.fullmatch(r"[\w./$~-]{1,200}", fm))


def remotes():
    """{name: {"target": ssh target, "fm": its fm path}}: only machines the user added (fm conductor remote add).
    An entry whose fm isn't a plain path (stored before the add check, or edited by hand) is left out, so no ssh runs it."""
    try:
        with open(os.path.join(_dir(), "remotes.json")) as f:
            data = json.load(f)
        return {k: v for k, v in data.items() if isinstance(v, dict) and v.get("target") and _fm_ok(v.get("fm") or REMOTE_FM)}
    except (OSError, ValueError):
        return {}


def _ssh(r, command, timeout=20):
    return subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", r["target"], command],
                          capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)


def refresh(name):
    """Fetch a remote's live sessions into its cache (run detached by fleet())."""
    r = remotes().get(name)
    if not r:
        return
    try:
        out = _ssh(r, f"{r.get('fm') or REMOTE_FM} conductor --json")
        data = {"ts": c.now(), "sessions": json.loads(out.stdout).get("sessions") or []} if not out.returncode else \
            {"ts": c.now(), "sessions": [], "error": c.fit(out.stderr.strip() or f"exit {out.returncode}", 160)}
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        data = {"ts": c.now(), "sessions": [], "error": c.fit(str(e), 160)}
    c.write_atomic(os.path.join(_dir(), f"remote-{name}.json"), json.dumps(data))


def fleet():
    """Live sessions here and the cached tiles of each added remote; a stale cache starts a detached refresh."""
    import datetime
    out = rows()
    for name in remotes():
        path = os.path.join(_dir(), f"remote-{name}.json")
        try:
            with open(path) as f:
                cache = json.load(f)
        except (OSError, ValueError):
            cache = {}
        try:
            age = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(
                str(cache.get("ts")).replace("Z", "+00:00"))).total_seconds()
        except ValueError:
            age = None
        if (age is None or age > REMOTE_S) and not os.environ.get("FOREMAN_NO_BACKGROUND"):
            subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "conductor", "refresh", name],
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        out += [dict(x, remote=name, age_s=round(age) if age is not None else None) for x in cache.get("sessions") or []
                if isinstance(x, dict)]
        if cache.get("error"):
            out.append({"session": "-", "remote": name, "error": cache["error"]})
    return out


def cmd_conductor(args):
    from sampo import cli
    import shlex
    if args.action == "remote":
        data = remotes()
        if args.words[:1] == ["add"] and len(args.words) in (3, 4):
            name, target = args.words[1], args.words[2]
            fm = args.words[3] if len(args.words) == 4 else REMOTE_FM
            if not re.fullmatch(r"[\w.-]{1,40}", name) or not re.fullmatch(r"[\w.@:-]{1,200}", target) or not _fm_ok(fm):
                raise cli.UsageError("fm conductor remote add NAME [user@]host [FM_PATH]")
            data[name] = {"target": target, "fm": fm}
        elif args.words[:1] == ["rm"] and len(args.words) == 2:
            data.pop(args.words[1], None)
            try:
                os.unlink(os.path.join(_dir(), f"remote-{args.words[1]}.json"))
            except OSError:
                pass
        elif args.words:
            raise cli.UsageError("fm conductor remote [add NAME [user@]host [FM_PATH] | rm NAME]")
        if args.words:
            c.write_atomic(os.path.join(_dir(), "remotes.json"), json.dumps(data, indent=1))
        return cli.out(args, {"remotes": data}, "\n".join(f"{k}: {v['target']}" for k, v in data.items())
                         or "No remotes (fm conductor remote add NAME user@host). Nothing is fetched from elsewhere.")
    if args.action == "refresh":
        for name in args.words or list(remotes()):
            refresh(name)
        return 0
    sessions = live()
    if args.action == "send":  # T-3932: one remote the user added, or one live session by its id prefix
        if len(args.words) < 2:
            raise cli.UsageError('fm conductor send <session|remote> "<text>"')
        name, text = args.words[0], " ".join(args.words[1:])
        r = remotes().get(name)
        if r:
            try:
                ok = not _ssh(r, f"{r.get('fm') or REMOTE_FM} bus -- send all {shlex.quote(text)}").returncode  # T-3955: after --, a dash-led text is text
            except (OSError, subprocess.SubprocessError):
                ok = False
            if not ok:
                raise cli.UsageError(f"{name} did not take the message (ssh or its fm failed)")
            return cli.out(args, {"remote": name}, f"Sent to {name}.")
        ids = [s["session_id"] for s in sessions]
        hits = [i for i in ids if _sid(name) and i.startswith(_sid(name))]
        if len(hits) == 1:
            msg = send(hits[0], text, "note", cli.session())
            return cli.out(args, {"session": msg["to"]}, f"Sent to session {msg['to'][:8]}.")
        if len(hits) > 1:
            raise cli.UsageError(f"{name} matches {len(hits)} live sessions: give more of the id")
        known = [f"remote {k}" for k in remotes()] + [f"session {i}" for i in ids]
        raise cli.UsageError(f"No remote or live session named {name}. Known: {', '.join(known) or 'none'}")
    if args.action == "steer":
        if not args.words:
            raise cli.UsageError("fm conductor steer \"<text>\" [--wake]")
        text = " ".join(args.words)
        send("all", text, "steer", cli.session())
        woke = [s["session_id"] for s in sessions if args.wake and wake(s["session_id"])]
        reached = []
        for name, r in remotes().items():  # the user's own machines, added by them
            try:
                ok = not _ssh(r, f"{r.get('fm') or REMOTE_FM} bus --type steer -- send all {shlex.quote(text)}").returncode
            except (OSError, subprocess.SubprocessError):
                ok = False
            reached.append(name) if ok else None
        return cli.out(args, {"sessions": len(sessions), "woke": woke, "remotes": reached},
                         f"Steer sent to {len(sessions)} live session(s)" + (f" and {', '.join(reached)}" if reached
                                                                             else "")
                         + (f"; woke {len(woke)}" if woke else "") + ".")
    found = rows(sessions)
    return cli.out(args, {"sessions": found}, ("Live sessions:\n" + "\n".join(
        f"  {r['session'][:8]}  {r['project'] or '-'}  {r['task'] or 'no task'}  ctx {r['context_pct']}%  "
        f"seen {str(r['seen'])[11:16]}  mail {r['mail']}  leases {r['leases']}" + ("  tmux" if r["tmux"] else "")
        for r in found)) if found else "No live sessions (none wrote a statusline in the last 15 min).")
