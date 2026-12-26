"""T-9121: the tool shells a dead claude session left behind. Listed by `sampo doctor` and `sampo orphans`; ended only by
`sampo orphans end ID...`, a person's or the lead's explicit call. No hook, tick or sweep ends anything on its own.

A dead tool shell is a session leader (pid = sid) whose command line names a Claude Code snapshot, at least MIN_AGE old,
whose ancestors reach init with no claude among them. Every ancestor must be readable: an unreadable or unknown one means
"not ours, leave it". Its session's other members (a nohup child, a disowned job, a claude -p helper) are listed under it,
never ended with it. Only the listed process is signalled, after its start time and owner are checked again."""
import os

from sampo import killsafe

SHELL_MARK = b"shell-snapshots/snapshot-"  # the snapshot Claude Code sources in every tool shell (bash, zsh, ...)
PROJECT_ENV = "FOREMAN_PROJECT"  # SessionStart exports the project into the shell; read, shown, never printed otherwise
MIN_AGE = 60.0  # s a shell must be old before it is listed
MAX_DEPTH = 256  # ancestors read before the chain is called unknown
REAP_GRACE = 3.0  # s between TERM and KILL for an ended process


def _stat(pid):
    """/proc/PID/stat after its comm: index 0 state, 1 ppid, 3 session, 19 start tick, 21 rss pages; None when unreadable."""
    try:
        with open(f"/proc/{pid}/stat", "rb") as f:
            fields = f.read().rsplit(b")", 1)[1].split()
    except (OSError, IndexError):
        return None
    return fields if len(fields) > 21 else None


def _argv(pid):
    """The command line's words, or None when it cannot be read (an unknown process is no evidence either way)."""
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            return [a for a in f.read().split(b"\0") if a]
    except OSError:
        return None


def _own(pid):
    """True when /proc says pid belongs to this user."""
    try:
        return os.stat(f"/proc/{pid}").st_uid == os.getuid()
    except OSError:
        return False


def _uptime():
    with open("/proc/uptime", "rb") as f:
        return float(f.read().split()[0])


def runs_claude(argv):
    """True when the words run claude: argv[0] or argv[1] is claude by name (claude-code too), a versioned binary under
    claude/versions, or any word is a claude cli.js (node with any flags before the script)."""
    if any(os.path.basename(w).startswith(b"claude") or b"/claude/versions/" in w for w in argv[:2]):
        return True
    return any(w.endswith(b"cli.js") and b"claude" in w for w in argv)


def ancestry(pid, read=_stat):
    """'claude' when a live claude is an ancestor, 'orphan' when the chain reaches init with none, 'unknown' when an
    ancestor cannot be read, the chain ends at pid 0, or it is too deep. Only 'orphan' may be listed."""
    fields = read(pid)
    if fields is None:
        return "unknown"
    ppid = int(fields[1])
    for _ in range(MAX_DEPTH):
        if ppid == 1:
            return "orphan"
        if ppid <= 0:
            return "unknown"
        argv = _argv(ppid)
        if argv is None:
            return "unknown"
        if runs_claude(argv):
            return "claude"
        fields = read(ppid)
        if fields is None:
            return "unknown"
        ppid = int(fields[1])
    return "unknown"


def _project(pid):
    """The FOREMAN_PROJECT value in the process's environment, or "?" when it has none or cannot be read."""
    try:
        with open(f"/proc/{pid}/environ", "rb") as f:
            entries = f.read().split(b"\0")
    except OSError:
        return "?"
    prefix = PROJECT_ENV.encode() + b"="
    for e in entries:
        if e.startswith(prefix):
            return e[len(prefix):].decode("utf-8", "replace") or "?"
    return "?"


def _name(pid):
    """The command's name (comm): the program's name only, never its arguments."""
    try:
        with open(f"/proc/{pid}/comm", "rb") as f:
            return f.read().strip().decode("utf-8", "replace")[:32] or "?"
    except OSError:
        return "?"


def _is_dead_shell(pid, fields, now):
    """A listed tool shell: a session leader of this user, not this process, its command names a snapshot, old enough,
    and its ancestry proved orphan."""
    if int(fields[3]) != pid or not _own(pid):
        return False
    argv = _argv(pid)
    if argv is None or SHELL_MARK not in b" ".join(argv):
        return False
    if now - int(fields[19]) / os.sysconf("SC_CLK_TCK") < MIN_AGE:
        return False
    return ancestry(pid) == "orphan"


def _row(pid, fields, role, project, now):
    tick = os.sysconf("SC_CLK_TCK")
    page_mb = os.sysconf("SC_PAGE_SIZE") / 1048576
    return {"id": f"{pid}:{int(fields[19])}", "pid": pid, "role": role, "project": project,
            "age_s": int(now - int(fields[19]) / tick), "rss_mb": round(int(fields[21]) * page_mb, 1),
            "name": _name(pid)}


def listing():
    """The rows for this user's dead tool shells, each followed by the processes of its session. Read only: nothing is
    signalled. A session leader that is not a dead shell lists nothing under it."""
    now = _uptime()
    own = {os.getpid(), os.getsid(0)}
    procs = {}
    for name in os.listdir("/proc"):
        if name.isdigit():
            pid = int(name)
            fields = _stat(pid)
            if fields and fields[0] != b"Z" and pid not in own and _own(pid):
                procs[pid] = fields
    rows = []
    for pid, fields in procs.items():
        if not _is_dead_shell(pid, fields, now):
            continue
        project = _project(pid)
        rows.append(_row(pid, fields, "shell", project, now))
        for m, mf in procs.items():
            if m != pid and int(mf[3]) == pid:
                rows.append(_row(m, mf, "member", project, now))
    return rows


def _passes(pid, start):
    """The check made again just before each signal: same start time, this user's, and its session's leader (if it still
    lives) is a dead shell. A reused pid, another user's process, or a live claude's session fails it."""
    fields = _stat(pid)
    if fields is None or fields[0] == b"Z" or int(fields[19]) != start or not _own(pid):
        return False
    sid = int(fields[3])
    if sid == pid:
        return _is_dead_shell(pid, fields, _uptime())
    lead = _stat(sid)
    return lead is None or _is_dead_shell(sid, lead, _uptime())


def end(ids, grace=REAP_GRACE, kill=None):
    """Signals the listed ids named as pid:start (from listing()), TERM then KILL after grace, each only while _passes.
    Returns (ended pids, one line per id left alone). Runs in the caller's process, never in a hook."""
    from sampo import lanes  # the shared TERM-then-KILL loop; imported here so listing() stays light
    want, report = {}, []
    for raw in ids:
        pid_s, _, start_s = str(raw).partition(":")
        if not (pid_s.isdigit() and start_s.isdigit()):
            report.append(f"{raw}: not an id (take pid:start from sampo orphans)")
            continue
        pid, start = int(pid_s), int(start_s)
        if not _passes(pid, start):
            report.append(f"{raw}: left alone (gone, its start time changed, or no longer a dead tool shell)")
            continue
        want[pid] = start

    def find():
        return [(p, s) for p, s in want.items() if _passes(p, s)]

    sent = lanes.end_procs(find, grace=grace, kill=kill or killsafe.kill_other,
                           ok=lambda p: p in want and _passes(p, want[p]))
    return sorted(sent), report


def _age(s):
    h, rem = divmod(int(s), 3600)
    return f"{h}h{rem // 60:02d}m" if h else f"{rem // 60}m{rem % 60:02d}s"


def lines(rows):
    """One line per row: role, pid, age, memory, the command's name, the project, and the id to end it by."""
    out = []
    for r in rows:
        out.append(f"  {r['role']:<6} pid {r['pid']:<7} age {_age(r['age_s']):<9} {r['rss_mb']:>8.1f} MB  "
                   f"{r['name']:<16} project {r['project']}  id {r['id']}")
    return out


def cmd_orphans(args):
    """`sampo orphans` lists the dead tool shells and their session members; `sampo orphans end ID...` ends the listed
    ids that still pass the check. Nothing else is signalled."""
    if not os.path.exists("/proc/uptime"):  # T-9121: the listing reads /proc; without it the verb says so rather than fail
        print("sampo orphans needs /proc to find dead tool shells, and this system has none: nothing is listed or ended.")
        return None
    words = list(getattr(args, "words", None) or [])
    if words[:1] == ["end"]:
        if len(words) < 2:
            print("sampo orphans end: name at least one id from sampo orphans (pid:start)")
            return None
        sent, report = end(words[1:])
        for pid in sent:
            print(f"ended pid {pid}")
        for line in report:
            print(line)
        return None
    rows = listing()
    print(f"Tool shells a dead claude session left: {sum(r['role'] == 'shell' for r in rows)} "
          f"(with {sum(r['role'] == 'member' for r in rows)} session members). Nothing ended; `sampo orphans end ID` ends one.")
    for line in lines(rows):
        print(line)
    return None
