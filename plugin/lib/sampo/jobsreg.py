"""T-5031 (slice of T-4329): a background job Claude starts by hand registers itself in the running-jobs journal
(recover's state/<project>/running/, T-3928) with a why, so the Board's jobs panel (T-4108) and `sampo jobs` can show it.
`sampo jobs add NAME --why WHY [--pid N] [--log FILE]` writes running/manual-<id>.json (kind "manual"), `sampo jobs end
ID [RESULT]` stamps its end and result, `sampo jobs` lists the manual entries beside this boot's own long jobs. A manual
entry is a record, never a command: it holds no argv a restart could run, recover.entries never returns it, and a
reboot leaves it listed as gone until it ages out a day after it ended. Data layer only: the Board draws it elsewhere."""
import contextlib
import json
import os
import re
import shlex
import stat
import tempfile
import time
import types
import uuid

from sampo import core as c
from sampo import recover

KIND = "manual"
KEEP_S = 24 * 3600  # an ended or gone entry stays listed this long, then the next add/end removes it
MAX_LIVE = 100  # running manual entries per project: a loop that never ends its jobs is refused, not unbounded
_NAME_W, _WHY_W, _RESULT_W = 80, 300, 300
_CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")


def _clean(text, width):
    """One line, controls gone, cut to width: what a caller typed is stored as data, never as a layout."""
    return c.fit(" ".join(_CTRL.sub(" ", str(text)).split()), width)


def is_secret(path, root=None):
    """T-5591 review: whether a file's name says it holds a credential: the guard's own test (fmguard._is_credential),
    so the registry never reads or names what the guard would refuse to read."""
    import fmguard  # plugin/lib, beside sampo/
    return fmguard._is_credential(os.path.realpath(path), types.SimpleNamespace(
        home=os.path.expanduser("~"), project_root=root, scratch=()))


def log_ok(p, path):
    """T-5591 review: a log a registry row may name is a file under the project's state, ~/.cache, or a temp or scratch
    run folder, and never a credential. A row's log is tailed by sampo pulse, so this is what it may read."""
    real = os.path.realpath(str(path))
    scratch = os.path.join(p.root, ".fm-scratch")
    # T-7642: a linked .fm-scratch is no root: resolving the link would widen the roots to its target, outside the repo
    roots = [p.dir, os.path.join(os.path.expanduser("~"), ".cache"), tempfile.gettempdir(),
             *([] if os.path.islink(scratch) else [scratch])]
    inside = any(real == os.path.realpath(r) or real.startswith(os.path.realpath(r).rstrip(os.sep) + os.sep)
                 for r in roots if r)
    return inside and not is_secret(real, p.root)


def _path(p, jid):
    return os.path.join(p.dir, recover.RUNNING, f"{KIND}-{jid}.json")


def _alive(pid, started=0):
    from sampo import killsafe
    if started and pid > 1:  # T-12148: a pid reused during the wait is another process
        return killsafe.alive(pid, started)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except (OSError, OverflowError, ValueError):
        return True  # another user's process: it exists
    return True


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            e = json.load(f)
    except (OSError, ValueError):
        return None
    return e if isinstance(e, dict) and e.get("kind") == KIND and isinstance(e.get("id"), str) else None


def _files(p):
    try:
        names = sorted(os.listdir(recover._dir(p)))
    except OSError:
        return []
    return [os.path.join(recover._dir(p), n) for n in names if n.startswith(f"{KIND}-") and n.endswith(".json")]


def _began_before_boot(e):
    up, start = recover.btime(), e.get("start")
    return bool(up) and isinstance(start, (int, float)) and start < up


def state(e, now_boot=None):
    """running | ended | gone (its pid is dead, or the machine rebooted since it was registered, without an end)."""
    if e.get("end"):
        return "ended"
    now_boot = recover.boot() if now_boot is None else now_boot
    if now_boot and e.get("boot") and e["boot"] != now_boot:
        return "gone"
    if not now_boot and _began_before_boot(e):
        return "gone"  # no boot id here: the boot time is the only sign of a reboot
    pid = e.get("pid")
    return "gone" if isinstance(pid, int) and not c.same_process(pid, e.get("ticks")) else "running"  # T-14810: pid and start


def _prune(p, now):
    for f in _files(p):
        e = _read(f)
        if e is None:
            continue
        if state(e) == "running":
            continue
        if not e.get("end") and not e.get("gone_at"):
            # first seen gone: the day's grace runs from now, not from when the job started
            with contextlib.suppress(OSError):
                c.write_atomic(f, json.dumps({**e, "gone_at": now}))
            continue
        if now - max(float(e.get("end") or 0), float(e.get("gone_at") or 0)) > KEEP_S:
            with contextlib.suppress(OSError):
                os.remove(f)


def add(p, name, why, pid=None, log=None, ticks=None):
    """Register a hand-started job; its entry. A name and a why are required (the why is the point: the Board's row
    says what the job is for). pid: the job's process, when it has one (without it, the job runs until `end`)."""
    name, why = _clean(name or "", _NAME_W), _clean(why or "", _WHY_W)
    if not name or not why:
        raise ValueError("a job needs a name and a why (--why 'what it is for')")
    if pid is not None and (isinstance(pid, bool) or not isinstance(pid, int) or pid < 1):
        raise ValueError(f"pid must be a positive process id, not {pid!r}")
    if log and not log_ok(p, os.path.abspath(str(log))):
        raise ValueError("a job's log must be a file under the project's state, ~/.cache or a temp folder, and never a "
                         "credential (.env, keys, tokens)")
    now = time.time()
    with c.lock(recover._dir(p)):
        _prune(p, now)
        if sum(1 for f in _files(p) if (e := _read(f)) and state(e) == "running") >= MAX_LIVE:
            raise ValueError(f"{MAX_LIVE} manual jobs are still running: end the finished ones (sampo jobs end ID)")
        jid = uuid.uuid4().hex[:6]
        while os.path.exists(_path(p, jid)):
            jid = uuid.uuid4().hex[:6]
        e = {"kind": KIND, "id": jid, "name": name, "why": why, "argv": [], "cwd": os.getcwd(), "pid": pid,
             "log": os.path.abspath(str(log)) if log else None, "boot": recover.boot(), "project": p.slug,
             "start": now, "end": None, "result": None}
        if isinstance(ticks, int) and not isinstance(ticks, bool) and ticks > 0:  # T-10624: pid AND start time
            e["ticks"] = ticks
        c.write_atomic(_path(p, jid), json.dumps(e))
    return e


def progress(p, jid, name, phase):
    """Update a manual job from its own registered process, before it ends."""
    if not isinstance(jid, str) or len(jid) != 6 or not all(x in "0123456789abcdef" for x in jid):
        return False
    with c.lock(recover._dir(p)):
        path = _path(p, jid)
        entry = _read(path)
        if (not entry or entry.get("end") or entry.get("name") != name or entry.get("id") != jid
                or entry.get("pid") != os.getpid() or not c.same_process(os.getpid(), entry.get("ticks"))):
            return False
        entry["phase"] = _clean(phase, 40)
        c.write_atomic(path, json.dumps(entry))
    return True


def _find(p, ident):
    ident = str(ident or "").strip()
    hits = [(f, e) for f in _files(p) if (e := _read(f)) and ident and e["id"].startswith(ident)]
    exact = [h for h in hits if h[1]["id"] == ident]
    hits = exact or hits
    if not hits:
        raise KeyError(f"no manual job {ident!r} (sampo jobs lists them)")
    if len(hits) > 1:
        raise ValueError(f"{ident!r} matches {', '.join(e['id'] for _, e in hits)}: name one")
    return hits[0]


def end(p, ident, result=""):
    """Stamp the job's end and result (an id or its unique prefix); its entry. A second end keeps the first result."""
    with c.lock(recover._dir(p)):
        f, e = _find(p, ident)
        if e.get("end"):
            return {**e, "again": True}
        now = time.time()
        e = {**e, "end": now, "result": _clean(result, _RESULT_W) or "done"}
        c.write_atomic(f, json.dumps(e))
        _prune(p, now)
    return e


def rows(p, now=None):
    """What `sampo jobs` and the Board's jobs panel read: manual entries (state running/ended/gone, name, why, pid, log,
    result, start, end) then this boot's own long jobs (kind land/train/run/night/ship, no why), running ones first."""
    now = time.time() if now is None else now
    boot = recover.boot()
    out = []
    for f in _files(p):
        e = _read(f)
        if e is not None:
            out.append({**{k: e.get(k) for k in ("id", "kind", "name", "why", "pid", "log", "cwd", "start", "end", "result", "gone_at")},
                        **({"phase": e["phase"]} if e.get("phase") else {}),
                        "state": state(e, boot), "source": "manual"})
    for e in recover.entries(p):
        if not boot or e.get("boot") in (boot, "", None):
            pid = e.get("pid")
            out.append({"id": os.path.basename(e["file"])[:-5], "kind": e["kind"], "name": "sampo " + " ".join(e["argv"]),
                        "why": None, "pid": pid, "log": None, "cwd": e.get("cwd"), "start": e.get("start"), "end": None,
                        "result": None, "state": "running" if not isinstance(pid, int) or c.same_process(pid, e.get("ticks"))
                        else "gone",  # T-14810: the pid and its start time, as state() reads it
                        "source": "journal"})
    order = {"running": 0, "gone": 1, "ended": 2}
    return sorted(out, key=lambda r: (order[r["state"]], -(r.get("start") or 0)))


def _ago(t, now):
    s = max(0, int(now - (t or now)))
    return f"{s}s" if s < 90 else f"{s // 60}m" if s < 5400 else f"{s // 3600}h" if s < 172800 else f"{s // 86400}d"


def text(rs, now=None):
    now = time.time() if now is None else now
    if not rs:
        return "No background jobs registered (sampo jobs add NAME --why 'what it is for')."
    lines = []
    for r in rs:
        tail = f" -> {r['result']}" if r["state"] == "ended" else ""
        why = f" · {r['why']}" if r["why"] else ""
        pid = f" pid {r['pid']}" if r["pid"] else ""
        age = _ago(r["end"] if r["state"] == "ended" else r["start"], now)
        lines.append(f"{r['id']}  {r['state']:<7} {age:>4}  {r['name']}{why}{pid}{tail}")
    return "\n".join(lines)


def cmd_jobs(args):
    from sampo import cli
    p = cli.resolve(args)
    action, words = getattr(args, "action", None) or "ls", list(getattr(args, "words", None) or [])
    if action == "add":
        if not words:
            raise cli.UsageError("sampo jobs add NAME --why 'what it is for' [--pid N] [--log FILE]")
        try:
            e = add(p, " ".join(words), getattr(args, "why", None), getattr(args, "pid", None), getattr(args, "log", None))
        except ValueError as err:
            raise cli.UsageError(str(err))
        return cli.out(args, e, f"Registered {e['id']}: {e['name']} · {e['why']}")
    if action == "wait":  # T-5659: one call waits for a job to end, then shows its last log lines
        if len(words) != 1:
            raise cli.UsageError("sampo jobs wait ID|NAME [--max S]")
        ns = types.SimpleNamespace(**{**vars(args), "job": words[0], "pid": None, "path": None, "grep": None,
                                      "timeout": getattr(args, "max", None)})
        return cmd_wait(ns)
    if action == "end":
        if not words:
            raise cli.UsageError("sampo jobs end ID [RESULT]")
        try:
            e = end(p, words[0], " ".join(words[1:]))
        except (KeyError, ValueError) as err:
            raise cli.UsageError(err.args[0])
        if e.get("again"):
            return cli.out(args, e, f"{e['id']} had already ended ({e['result']}); kept.")
        return cli.out(args, e, f"Ended {e['id']}: {e['result']}")
    if action == "stop":  # T-15144: the command the overrun watch names for a job that is slow but still moves
        if len(words) != 1:
            raise cli.UsageError("sampo jobs stop ID|PID")
        from sampo import overrun
        try:
            j = overrun.stop(p, words[0])
        except KeyError as err:
            raise cli.UsageError(err.args[0])
        return cli.out(args, j, f"Asked `sampo {j['kind']}` (pid {j['pid']}) and its process tree to stop.")
    rs = rows(p)
    return cli.out(args, {"jobs": rs}, text(rs))


WAIT_CAP_S = 570  # T-13825: standalone waits only
_WAIT_READ = 1 << 20  # a --grep reads the file's last MiB at most, however large it grows


def _match_wait(lines, rx):
    """Bound each poll even for a slow user expression. Leave other timers intact."""
    import signal
    from sampo import cli

    def expire(*_):
        raise TimeoutError

    if signal.getitimer(signal.ITIMER_REAL) != (0, 0):
        raise cli.UsageError("--grep cannot run while another alarm is active")
    try:
        old = signal.signal(signal.SIGALRM, expire)
    except ValueError:
        raise cli.UsageError("--grep needs the main thread to limit the match time") from None
    try:
        signal.setitimer(signal.ITIMER_REAL, 0.5)
        return any(rx.search(line) for line in lines)
    except TimeoutError:
        raise cli.UsageError("--grep took too long, use a simpler pattern") from None
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def _changed_file(path, rx, root):
    """(changed, what) for a file condition: it exists (no --grep), or its last MiB holds a line that matches rx. Only a
    regular file is watched: a FIFO would block the read, a directory or device never changes, so each is a usage error.
    Opened O_NONBLOCK, so the poll never holds on a pipe either."""
    from sampo import cli
    try:  # existence needs no read permission: a stat, not an open, so a file mode 000 still exists
        st = os.lstat(path)
        if is_secret(path, root):
            raise cli.UsageError("--file never watches a credential (.env, keys, tokens): name another file")
    except FileNotFoundError:
        return False, "not there yet"
    except OSError:
        return False, "unreadable"
    if not stat.S_ISREG(st.st_mode):
        raise cli.UsageError(f"--file watches a regular file, and {path} is not one")
    if rx is None:
        return True, f"{path} exists"
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    except FileNotFoundError:
        return False, "not there yet"
    except PermissionError:  # T-14541: a --grep that can never read the file ends now, not at the timeout
        raise cli.UsageError(f"--file cannot read {path} to match --grep: permission denied")
    except OSError:
        return False, "unreadable"
    with os.fdopen(fd, "rb") as f:
        if not os.path.samestat(st, os.fstat(fd)) or is_secret(path, root):  # the path may have changed to a FIFO since the stat
            raise cli.UsageError(f"--file watches a regular file, and {path} is not one")
        try:
            size = f.seek(0, os.SEEK_END)
            offset = max(0, size - _WAIT_READ)
            f.seek(max(0, offset - 1))
            partial = offset and f.read(1) not in (b"\r", b"\n")
            lines = f.read(_WAIT_READ).decode("utf-8", "replace").splitlines()
        except OSError:
            return False, "unreadable"
    if partial:
        lines = lines[1:]
    return (True, "a line matched") if _match_wait(lines, rx) else (False, "no line matches yet")


def cmd_wait(args):
    """T-5593: block until one condition changes, or --timeout passes (default and cap 570 s): a job from sampo jobs
    (its state leaves running: ended or gone), a --pid (that process is gone), or a --file (it exists, or with --grep a
    line matches). Exit 0 when it changed, 124 at the timeout, 1 for a usage error. It polls every 0.5 s."""
    from sampo import cli
    p = cli.resolve(args)
    job, pid, path, grep = (getattr(args, k, None) for k in ("job", "pid", "path", "grep"))
    timeout = getattr(args, "timeout", None)
    timeout = float(WAIT_CAP_S if timeout is None else timeout)
    if not 0 <= timeout <= WAIT_CAP_S:  # also refuses nan
        raise cli.UsageError(f"--timeout is 0 to {WAIT_CAP_S} seconds, not {timeout:g}")
    if len([x for x in (job, pid, path) if x is not None]) != 1:
        raise cli.UsageError("sampo wait JOB | --pid PID | --file PATH [--grep RE] [--timeout S]: name one condition")
    if pid is not None and not 1 <= pid <= 2**31 - 1:
        raise cli.UsageError(f"pid must be a positive process id, not {pid!r}")
    if path is not None and not path:
        raise cli.UsageError("--file needs a path")
    if grep is not None and path is None:
        raise cli.UsageError("--grep reads a --file: sampo wait --file PATH --grep RE")
    if path is not None and is_secret(path, p.root):  # T-13825: refuse before waiting and again before reading
        raise cli.UsageError("--file never watches a credential (.env, keys, tokens): name another file")
    rx = None
    if grep is not None:
        try:
            rx = re.compile(grep)
        except (re.error, OverflowError, RecursionError) as err:
            raise cli.UsageError(f"--grep is not a regular expression: {err}")
    ident = None
    if job is not None:
        try:
            record, entry = _find(p, job)
            ident = entry["id"]
        except (KeyError, ValueError) as err:
            raise cli.UsageError(err.args[0])
    target = f"job {ident}" if ident else f"pid {pid}" if pid is not None else path
    seen = {}
    from sampo import killsafe
    started = killsafe._start_ticks(pid) if pid is not None else 0

    def check():
        if ident:
            e = _read(record)
            if e is None or e.get("id") != ident:
                raise cli.UsageError(f"cannot verify the state of {target}")
            st = state(e)
            return st != "running", f"{target} {st}"
        if pid is not None:
            gone = not _alive(pid, started)
            return gone, f"{target} is gone" if gone else f"{target} is running"
        try:
            st = os.lstat(path)
            now = (st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
        except OSError:
            now = None
        if now is None or now != seen.get("stat"):  # T-14541: an unchanged file is not read again, up to 1 MiB every 0.5 s
            seen["was"] = _changed_file(path, rx, p.root)
            seen["stat"] = now  # the state before the read: a write during it is read at the next look
        return seen["was"]

    start = time.monotonic()
    end = start + timeout
    changed, what = check()
    if changed and pid is not None:  # T-14541: gone at the first look means it never ran
        what = f"{target} was not running when the wait began"  # (or ended before it), so the wait says so; exit 0
    while not changed and time.monotonic() < end:
        time.sleep(min(0.5, max(0.0, end - time.monotonic())))
        changed, what = check()
    tail = []
    if changed:
        msg = f"{what}."
        e = _read(record) if ident else None
        tail = _tail(p, e.get("log") if e else None)  # T-5659: the job's last log lines, in the same reply
        if tail:
            msg += "\n" + "\n".join(tail)
    else:  # T-5659: the command that continues this condition (sampo jobs wait takes only a job)
        again = (f"`sampo jobs wait {ident}`" if ident else f"`sampo wait --pid {pid}`" if pid is not None else
                 f"`sampo wait --file {shlex.quote(path)}`" + (f" --grep {shlex.quote(grep)}" if grep else ""))
        msg = f"still waiting after {round(time.monotonic() - start, 1):g} s: {target} ({what}). {again} again for the rest."
    cli.out(args, {"target": target, "changed": changed, "what": what, "timeout": timeout, "tail": tail}, msg)
    return 0 if changed else 124


def _tail(p, path, n=10):
    """T-5659: the last n lines of a job's log, read as sampo pulse reads a row's log; [] when the registry may not read
    it (log_ok refuses a credential or a path outside the state, cache and temp roots)."""
    if not path or not log_ok(p, path) or not os.path.isfile(path):
        return []
    try:
        with open(path, "rb") as f:
            size = f.seek(0, os.SEEK_END)
            f.seek(max(0, size - _WAIT_READ))
            data = f.read(_WAIT_READ).decode("utf-8", "replace").splitlines()
    except OSError:
        return []
    return [_clean(x, 200) for x in data[-n:]]
