"""T-5900: the one place Sampo signals a process. Imports os, signal and subprocess (the last to record every Popen).

kill(-1, SIGKILL) is every process of the user, kill(0, ...) is our own group, killpg(1, ...) is kill(-1, ...), and a
Mock's pid converts to 1: on 2026-11-22 a test's mocked Popen sent exactly that and killed everything three times. The four
helpers (kill, killpg, kill_other, killpg_other) return False without signalling unless `type(pid) is int and pid > 1` (a
bool, a str, None and a Mock are not plain ints), and True once the signal was sent. T-6095: `kill` and `killpg` also
refuse a plain int that this process did
not start: a pid is ours when it is this process, a pid this process's real subprocess.Popen started (recorded when the
Popen is constructed, so a group kill after its leader was reaped still reaches the group), or a live child of this
process (its /proc/<pid>/stat ppid is our pid). T-11849: a recorded pid is ours only while its process has the start time it was
recorded with (or no process is there now); a number a later process took is not ours. This process itself is refused too, except for a stop of itself (Ctrl-Z,
smithterm.suspend): a stub with this process's pid must not SIGKILL it or its group. A Mock(pid=N) stub never runs the
real Popen.__init__, so it is never recorded. kill_other and killpg_other are for a pid another process started, named by
a record their caller checked (a pidfile with its start time, a process's environment marker): they also require the same uid, but
do not require a parent-child relationship.
The OSError of a process that is gone (ESRCH) or not ours (EPERM) is the caller's, as with os.kill itself: each site keeps
its own handling. A signal of 0 signals nothing, so a bare os.kill(pid, 0) is not refused; `alive` is the
existence check to use (T-12148: it knows a reused pid); test_killguard holds that no other os.kill/os.killpg is left in lib."""
import os
import signal
import subprocess
import sys
import threading

REGISTRY_MAX = 4096  # the started pids kept for the life of this process; the oldest is dropped past this

_STARTED = {}  # pid -> its start time (0 when none was readable), insertion-ordered: the pids real Popens of this process started


def safe(pid):
    """True for a pid that names one process (or its group): a plain int above 1."""
    return type(pid) is int and pid > 1


def _start_ticks(pid, *, missing=0):
    """A process's start time in clock ticks (field 22 of /proc/PID/stat, the id a reused pid can't share); 0 when it is
    gone or no /proc is readable. Keep a zombie’s ticks too to distinguish group leaders before reap."""
    try:
        with open(f"/proc/{int(pid)}/stat", "rb") as f:
            rest = f.read().rsplit(b")", 1)[1].split()
        return int(rest[19])
    except (FileNotFoundError, ProcessLookupError):  # T-14722: the second when it ends after the open
        return missing
    except (OSError, IndexError, ValueError):
        return 0


def _same_user(pid, *, reaped_group=False):
    """Require the real, effective, saved and filesystem uids to be ours. An absent leader of a group
    this process started can still have children to clean up. Never make that exception for a record
    supplied by another process, an unreadable status or a leader with a different start time."""
    try:
        with open(f"/proc/{pid}/status", "rb") as f:
            for line in f:
                if line.startswith(b"Uid:"):
                    return line.split()[1:] == [str(os.geteuid()).encode()] * 4
    except (FileNotFoundError, ProcessLookupError):  # T-14722
        return bool(reaped_group and _STARTED.get(pid) and os.path.isdir("/proc/self"))
    except OSError:
        pass
    return False


def _remember(pid):
    """Record a started pid as the newest entry, dropping the oldest entries past REGISTRY_MAX."""
    if not safe(pid):
        return
    _STARTED.pop(pid, None)
    _STARTED[pid] = _start_ticks(pid)
    while len(_STARTED) > REGISTRY_MAX:
        oldest = next(iter(_STARTED), None)  # pop with a default: another thread may have dropped it already
        if oldest is None:
            break
        _STARTED.pop(oldest, None)


def _wrap_popen_init():
    """Wrap subprocess.Popen.__init__ once: call the real one, then record self.pid. A stub (a Mock) never runs it."""
    original = subprocess.Popen.__init__
    if getattr(original, "_killsafe_records", False):  # already wrapped (a re-import): wrap nothing twice
        return

    def __init__(self, *args, **kwargs):
        original(self, *args, **kwargs)
        _remember(getattr(self, "pid", None))

    __init__._killsafe_records = True
    subprocess.Popen.__init__ = __init__


_wrap_popen_init()


def started(proc):
    """Explicit alias for the recording the Popen wrap already does: registers a real subprocess.Popen (the exact type,
    not a Mock, a MagicMock with a spec, or a subclass). Returns proc."""
    if type(proc) is subprocess.Popen:
        _remember(proc.pid)
    return proc


def started_pid(pid):
    """T-8023: records a pid this process spawned without a Popen (os.posix_spawn), so the guarded killpg can signal its
    group on every platform, macOS included. Returns pid."""
    _remember(pid)
    return pid


def _ours(pid):
    """True for this process, a pid a real Popen of this process started, or a live child of this process (by /proc)."""
    if pid == os.getpid():
        return True
    recorded = _STARTED.get(pid)
    if recorded is not None:
        if sys.platform != "linux" and not os.path.isdir("/proc/self"):
            return True  # a registered Popen on a host without Linux procfs
        now = _start_ticks(pid, missing=None)
        return bool(recorded and (now is None or now == recorded))
    try:  # "pid (comm) state ppid ...": comm may hold spaces and ')', so the fields are the ones after the last ')'
        with open(f"/proc/{pid}/stat", "rb") as f:
            fields = f.read().rsplit(b")", 1)[1].split()
    except (OSError, IndexError):  # no /proc (not Linux) or no such process: not one this process can show it started
        return False
    return len(fields) > 1 and fields[1] == str(os.getpid()).encode()


def alive(pid, started=None):
    """T-12148: whether pid names a live process (signal 0; EPERM means it exists, another user's). With `started`, the
    start ticks recorded with the pid by _start_ticks (never core.proc_ticks, whose macOS answer is another clock), it is
    True only for a process shown to be that one: a kill rests on it, so an unreadable start is False. Pid 1 is
    asked too, though never signalled: in a container it can be the run that wrote the record."""
    if not (safe(pid) or type(pid) is int and pid == 1):
        return False
    try:
        os.kill(pid, 0)
    except PermissionError:
        pass
    except (ProcessLookupError, OSError, OverflowError):
        return False
    if started is None:
        return True
    return _start_ticks(pid, missing=None) == started


def ours(pid):
    """True for a plain int above 1 that this process started (killpg and kill would signal it); no signal is sent."""
    return safe(pid) and _ours(pid)


_SELF_STOPS = (signal.SIGSTOP, signal.SIGTSTP)  # a stop ends nothing; any other signal to self is refused


def _may_signal(pid, sig, group):
    """kill (group False) and killpg (group True) signal a pid this process started, or a child of it, never this process
    itself: a group kill of our own group reaches every child we have, and a self kill ends us; only a stop of ourselves
    is allowed."""
    if pid == os.getpid():
        return not group and sig in _SELF_STOPS
    if not _ours(pid):
        return False
    if sys.platform != "linux" and not os.path.isdir("/proc/self"):
        return pid in _STARTED
    return _same_user(pid, reaped_group=group)


def killpg(pid, sig):
    """os.killpg(pid, sig) for a plain int pid above 1 that this process started; False, nothing sent, for any other.
    Raises what os.killpg raises."""
    if not (safe(pid) and _may_signal(pid, sig, True)):
        return False
    os.killpg(pid, sig)
    return True


def kill(pid, sig):
    """os.kill(pid, sig) for a plain int pid above 1 that this process started; False, nothing sent, for any other.
    Raises what os.kill raises."""
    if not (safe(pid) and _may_signal(pid, sig, False)):
        return False
    os.kill(pid, sig)
    return True


def _owner_is_us(pid):
    """T-14605: _same_user reads /proc, which a host without it (macOS) lacks, so there the owner comes from ps: its
    effective and real uid both ours. Any error, timeout or empty output refuses. Linux reads /proc as before."""
    if sys.platform == "linux" or os.path.isdir("/proc/self"):
        return _same_user(pid)
    try:
        r = subprocess.run(["ps", "-o", "uid=,ruid=", "-p", str(pid)], capture_output=True, text=True, timeout=2, check=False)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0 and r.stdout.split() == [str(os.geteuid())] * 2


def _other(send, pid, sig):
    """The shared body of kill_other and killpg_other: a plain int above 1 that is neither this process nor its own group
    (a checked record can still name either; neither is another process's to signal)."""
    if not safe(pid) or pid in (os.getpid(), os.getpgrp()) or not _owner_is_us(pid):
        return False
    send(pid, sig)
    return True


def interrupt_main(sig=signal.SIGINT):
    """SIGINT to this process's own main thread (KeyboardInterrupt there, and a blocked call of its ends with it): the one
    thread and the one signal a watchdog thread may send. No pid is taken, so no other process can be named. `sig` is for
    core.after_compile alone: a stop this very process was sent, given again to the handler that asked for it."""
    signal.pthread_kill(threading.main_thread().ident, sig)


def kill_other(pid, sig):
    """os.kill(pid, sig) for a plain int pid above 1 that another process started, when the caller has checked the record
    it came from; False, nothing sent, for any other value. Raises what os.kill raises."""
    return _other(os.kill, pid, sig)  # os.kill looked up at call time, so a test's mock.patch still takes it


def killpg_other(pid, sig):
    """os.killpg(pid, sig): kill_other for a process group (T-6184: a session's runner leads its own group, and `fm pause
    --now` runs in another process, so the group is no child of this one). Same plain-int rule, same checked record."""
    return _other(os.killpg, pid, sig)


def killpg_self(pid, sig):
    """os.killpg(pid, sig) for exactly our own group, and no other pid: the one named exception to killpg_other's refusal.
    fm pause --now (T-1821) stops an fm session whose group it sits in, after it has written its record, so that session
    ends last; nothing else may end its own group (a group kill reaches this process). Plain int, and equal to getpgrp()."""
    if not safe(pid) or pid != os.getpgrp():
        return False
    os.killpg(pid, sig)
    return True
