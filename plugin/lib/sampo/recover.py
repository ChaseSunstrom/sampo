"""T-3928: a restart nobody announced. Long jobs (lane land, lane train, run, night, ship) journal themselves while they
run (state/<project>/running/<boot>-<pid>.json: argv, cwd, boot id, start) and remove the entry on any clean exit, so
an entry from an older boot is a job the reboot interrupted. The first SessionStart of a new boot scans what a hard stop
leaves (those entries, a merge half-done in main or a lane, index.lock files, old-boot leases, dirty lanes whose builder
died) and says so in one line; `sampo recover` brings it back: restarts the jobs with their original arguments, aborts
the merges, drops the locks and leases, snapshots the dead builders' lane files under refs/foreman/snapshots (no commit), prints one short report.
Running it twice changes nothing the second time. Nothing here needs systemd or a session that remembers a script."""
import contextlib
import functools
import json
import math
import os
import re
import stat
import sys
import time

from sampo import core as c
from sampo.core import subprocess

KINDS = ("land", "train", "run", "night", "ship")  # the journaled verbs
# T-7793: the kinds that take one project lock and exit when another holds it: restarting several after a reboot makes
# the one that runs a race (a --max 1 run won it and the runner stopped after one task), so only the newest comes back
LOCK_GROUP = {"run": "run", "land": "train", "train": "train", "ship": "ship"}
_OWN = []  # the journal records this process wrote and still owns (T-7793: forget() drops them before an exec)
_QUICK_NIGHT = ("stage", "install", "uninstall", "tick", "dry_run")  # night's one-shot flags: not a long job


@functools.lru_cache(maxsize=4)
def _read_boot(path):
    try:
        with open(path, encoding="ascii") as f:
            return f.read().strip()
    except OSError:
        return ""


@functools.lru_cache(maxsize=1)
def _mac_boot():
    """T-4633: macOS has no /proc: its kernel's boot session id (kern.bootsessionuuid), '' when sysctl says nothing."""
    try:
        got = subprocess.run(["sysctl", "-n", "kern.bootsessionuuid"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ""
    return got.stdout.strip() if got.returncode == 0 else ""


def boot():
    """The kernel's boot id ('' where there is none: nothing here then claims a reboot)."""
    h = sys.modules.get("sampo.hooks")  # its BOOT_ID, without importing the hooks into every sampo call
    got = _read_boot(getattr(h, "BOOT_ID", "/proc/sys/kernel/random/boot_id"))
    return got or (_mac_boot() if sys.platform == "darwin" else "")


def btime():
    """Epoch seconds the machine booted (/proc/stat; kern.boottime on macOS, T-4633), or None."""
    try:
        with open("/proc/stat", encoding="ascii") as f:
            for ln in f:
                if ln.startswith("btime "):
                    return float(ln.split()[1])
    except (OSError, ValueError, IndexError):
        pass
    if sys.platform == "darwin":
        try:  # "{ sec = 1731500000, usec = 123456 } Fri Nov 14 ..."
            out = subprocess.run(["sysctl", "-n", "kern.boottime"], capture_output=True, text=True, timeout=10).stdout
        except (OSError, subprocess.SubprocessError):
            return None
        m = re.search(r"sec = (\d+)", out)
        return float(m.group(1)) if m else None
    return None


RUNNING = "running"


def _dir(p):
    return os.path.join(p.dir, RUNNING)


# ---------------------------------------------------------------- the journal

def _kind(args):
    cmd, action = getattr(args, "verb", None), getattr(args, "action", None)
    if cmd == "lane" and action in ("land", "train") and not getattr(args, "bg", False):
        return None if getattr(args, "dry", False) else action
    if cmd == "night" and not any(getattr(args, k, False) for k in _QUICK_NIGHT):
        return "night"
    return cmd if cmd in ("run", "ship") else None


# T-5591: the verbs that register themselves in the jobs registry while they run (sampo pulse and sampo jobs show them),
# keyed by the verb's name: the registry's row is "sampo <verb>"
REGISTERED_WHY = {
    "lane land": "lands the reviewed lanes on the trunk",
    "lane train": "one gate run over the finished lanes, then their merges",
    "lane verify": "the full suite on each landed merge",
    "lane precheck": "a lane's criteria, checked ahead of its merge",
    "check": "the project's gate commands: the full gate",
    "task finish": "the one-call close: checks, audits, docs, done and commit",
}


def _registered(args):
    """The REGISTERED_WHY key of a verb that registers, or None. A --bg starter returns at once (the job it starts
    registers itself); a check of one affected test set, of one lock or of one step's evidence is a short run, not a gate."""
    cmd, action = getattr(args, "verb", None), getattr(args, "action", None)
    if getattr(args, "bg", False):
        return None
    if cmd == "lane" and action == "verify" and getattr(args, "dry", False):
        return None  # T-14743: a registration preview cannot start the suite or report a running verifier
    if cmd == "lane" and action in ("land", "train", "verify", "precheck"):
        return f"lane {action}"
    if cmd == "check" and action in (None, "run") and not any(getattr(args, k, None) for k in ("affected", "lock", "evidence")):
        return "check"
    if cmd == "task" and getattr(args, "task_cmd", None) == "finish":
        return "task finish"
    return None


class Exit:
    """What the verb ends with: cli.main sets code to the rc it returns, and the registry row says 'exit N' (T-5591)."""
    code = None


def _mapped(err):
    """The exit code cli.main maps an error to, or None: a PolicyError is 2, a LockTimeout 3, a CorruptState 4, a
    UsageError, a KeyError or any other ValueError 1. Most specific first (CorruptState is a ValueError)."""
    from sampo import cli
    code = getattr(err, "exit_code", None)
    if isinstance(code, int):
        return code
    for kind, rc in ((c.PolicyError, 2), (c.LockTimeout, 3), (c.CorruptState, 4), (cli.UsageError, 1),
                     (KeyError, 1), (ValueError, 1)):
        if isinstance(err, kind):
            return rc
    return None


def _result(job, err):
    if isinstance(err, SystemExit):  # argparse's usage error, a verb's sys.exit(N)
        return f"exit {err.code if isinstance(err.code, int) else 1}"
    if err is not None:
        code = _mapped(err)
        return f"exit {code}" if code is not None else f"stopped by {type(err).__name__}"
    return f"exit {job.code if isinstance(job.code, int) else 0}"


@contextlib.contextmanager
def registered(p, label, job, log_done=True):
    """Hand-register the running verb as a 'manual' job (the record sampo jobs add writes: nothing here restarts it).
    A registry that can't be written never stops the verb; the row is ended with its result on any exit. log_done False
    (a --dry run, which changes nothing, the ledger included) leaves the job_done row out."""
    from sampo import jobprog, jobsreg
    e = None
    with contextlib.suppress(Exception):
        log = jobprog.log_path(os.getpid())
        if log and not jobsreg.log_ok(p, log):  # a stdout the registry may not name (a credential): registered without it
            log = None
        e = jobsreg.add(p, f"sampo {label}", REGISTERED_WHY[label], pid=os.getpid(), log=log, ticks=c.proc_ticks(os.getpid()))
    err, began = None, time.time()
    try:
        yield job
    except BaseException as x:
        err = x
        raise
    finally:
        with contextlib.suppress(Exception):
            res = _result(job, err)
            with contextlib.suppress(Exception):  # T-10624: what a run took, for overrun.typicals
                if log_done:
                    c.log_event(p, "job_done", data={"kind": label, "s": round(time.time() - began), "ok": res == "exit 0"})
            if e:
                jobsreg.end(p, e["id"], res)


@contextlib.contextmanager
def journal(p, kind, argv, cwd=None):
    """Record the job in the running journal for as long as the body runs; any exit that runs the finally (clean, an
    error, a KeyboardInterrupt) removes it, a SIGKILL or a power cut leaves it. A journal that can't be written never
    stops the job."""
    path = os.path.join(_dir(p), f"{boot()[:8] or 'noboot'}-{os.getpid()}.json")
    with contextlib.suppress(Exception):  # T-8045: stale-record cleanup must never prevent a new job
        _prune(p)
    try:
        os.makedirs(_dir(p), exist_ok=True)
        entry = {"kind": kind, "argv": list(argv), "cwd": cwd or os.getcwd(), "pid": os.getpid(),
                 "boot": boot(), "project": p.slug, "start": time.time(), "ticks": c.proc_ticks(os.getpid())}
        with contextlib.suppress(Exception):  # T-15144: a growing output file shows the overrun watch that it moves
            from sampo import jobprog, jobsreg
            log = jobprog.log_path(os.getpid())
            if log and jobsreg.log_ok(p, log):
                entry["log"] = log
        # T-6008: an existing journal was written for manual recovery. Never opt it in retrospectively.
        with contextlib.suppress(Exception):  # uncertainty leaves a manual-only entry
            if _train_job(p, entry) and _restart_allowed(p):
                entry["hourly_eligible"] = True
        c.write_atomic(path, json.dumps(entry))
        _OWN.append(path)
    except OSError:
        path = None
    began, clean = time.time(), False
    try:
        yield
        clean = True
    finally:
        if kind == "ship" and clean:  # T-10624: what a ship took, for overrun.typicals (an error leaves no row)
            with contextlib.suppress(Exception):
                c.log_event(p, "job_done", data={"kind": kind, "s": round(time.time() - began), "ok": True})
        if path in _OWN:  # a record forget() dropped before an exec is gone already
            _OWN.remove(path)
            with contextlib.suppress(OSError):
                os.remove(path)


def forget():
    """Drop this process's journal records just before an exec replaces it (T-7793): the exec'd command journals
    itself, under its own pid when a wrapper (systemd-inhibit) runs it, and the finally that removes these never runs,
    so each fm run left a record the next reboot restarted. An exec that keeps the pid rewrites the same file."""
    for path in _OWN:
        with contextlib.suppress(OSError):
            os.remove(path)
    _OWN.clear()


def _alive(pid, ticks=0):
    """Whether a journaled job's process still runs (T-8137). A record with its start ticks is that process only when the
    pid AND the ticks match (core.same_process): a reused pid is another process. A record without ticks (written before
    journal() kept them) gets the pid answering: _prune reads this boot's records only, so no reboot is in question."""
    if isinstance(pid, int) and not isinstance(pid, bool) and pid > 1 and isinstance(ticks, int) and ticks > 0:
        return c.same_process(pid, ticks)
    try:
        os.kill(int(pid), 0)
    except (ProcessLookupError, OverflowError):  # T-7999: a pid past the kernel's range names no process
        return False
    except (OSError, TypeError, ValueError):  # another user's process (EPERM) is alive; a bad pid is not ours to judge
        return True
    return True


def _journal_alive(entry):
    """An impossible PID identifies no job, even when the entry carries positive start ticks."""
    pid = entry.get("pid")
    # same_process treats an unreadable live owner conservatively. Reject impossible journal IDs first.
    if type(pid) is int and pid >= 2**31:
        return False
    return _alive(pid, entry.get("ticks") or 0)


def _prune(p):
    """Remove this boot's records whose process is gone (T-7793): a job killed this boot (SIGKILL, an OOM kill) never
    ran its finally, and the next reboot would restart a job that ended hours before it. A reused pid is another
    process, so its record goes too (T-8137: the start ticks tell them apart); a hand-registered job is a record, not a
    command, and stays."""
    now = boot()
    if not now:
        return
    for e in entries(p):
        if e.get("boot") == now and e.get("pid") and not _journal_alive(e):
            with contextlib.suppress(OSError):
                os.remove(e["file"])


@contextlib.contextmanager
def around(args, argv):
    """cli.main's one call site: journal the command when it is one of the long jobs, and register the long verbs in the
    jobs registry (T-5591); nothing otherwise. Yields an Exit whose code the caller sets to the verb's rc."""
    kind, label, job = _kind(args), _registered(args), Exit()
    p = None
    if kind or label:
        try:
            from sampo import cli
            p = cli.resolve(args, create=False)  # no project here: nothing is made, and nothing is journaled or registered
        except Exception:  # run --all-projects, no project here: not journaled
            p = None
    if p is None:
        yield job
        return
    with contextlib.ExitStack() as stack:
        if kind:
            stack.enter_context(journal(p, kind, argv))
        if label:
            stack.enter_context(registered(p, label, job, log_done=not getattr(args, "dry", False)))
            fn = getattr(args, "fn", None)
            if callable(fn):  # the rc the verb returns is its exit code: set here, not in cli.main
                def run(a, _fn=fn):
                    job.code = _fn(a)
                    return job.code
                args.fn = run
        yield job


def entries(p):
    """Every restartable journal entry of this project, oldest first. A hand-registered job (kind "manual",
    sampo jobs add, T-5031) is a record, not a command: it is not in KINDS, so nothing here restarts or removes it."""
    rows = []
    try:
        names = sorted(os.listdir(_dir(p)))
    except OSError:
        return rows
    for n in names:
        try:
            with open(os.path.join(_dir(p), n), encoding="utf-8") as f:
                e = json.load(f)
            if isinstance(e, dict) and isinstance(e.get("argv"), list) and e.get("kind") in KINDS:
                rows.append({**e, "file": os.path.join(_dir(p), n)})
        except (OSError, ValueError):
            continue

    def started(entry):
        # T-8045: an unreadable time sorts first, so it cannot displace a known restart for the same lock.
        stamp = entry.get("start")
        return stamp if type(stamp) is int or (type(stamp) is float and math.isfinite(stamp)) else -math.inf

    return sorted(rows, key=started)


def interrupted(p):
    """Journal entries from an older boot, one per distinct (kind, argv, cwd): a job listed twice is restarted once.
    The lock-taking kinds (LOCK_GROUP: run, land, train, ship) come back once per project, the newest: the others would
    exit on the lock, and which one ran would be a race (T-7793). Oldest first."""
    now, seen, out = boot(), set(), []
    for e in reversed(entries(p)):  # newest first, so a lock group keeps its newest entry
        if not now or e.get("boot") in (now, "", None):
            continue
        # one per project lock, the newest (T-7999): a run and a land hold different locks, so both come back
        key = ("lock", LOCK_GROUP[e["kind"]]) if e["kind"] in LOCK_GROUP else (e["kind"], tuple(e["argv"]), e.get("cwd"))
        if key not in seen:
            seen.add(key)
            out.append(e)
    return out[::-1]


# ---------------------------------------------------------------- what a hard stop leaves

def _main_tree(p):
    """Main-only checks never need lane discovery or the task history."""
    return c.main_worktree(p.root) or p.root


def _trees(p, briefs):
    main = _main_tree(p)
    lanes = [b.meta["lane"] for b in briefs if b.meta.get("lane") and b.status not in c.CLOSED
             and os.path.isdir(str(b.meta["lane"]))]
    return list(dict.fromkeys([main] + lanes))


def _gitpaths(tree, *names):
    """T-14622. A missing gitdir must never resolve to the lane folder or an enclosing checkout."""
    args = [arg for name in names for arg in ("--git-path", name)]
    result = c._git(tree, "rev-parse", "--show-toplevel", *args, timeout=20, fresh=True, proc=True)
    lines = result.stdout.splitlines()
    if (result.returncode or len(lines) != len(names) + 1 or not all(lines)
            or os.path.realpath(lines[0]) != os.path.realpath(tree)
            or any(os.path.basename(path) != name for path, name in zip(lines[1:], names))):
        raise OSError("unreadable worktree")
    return [os.path.join(tree, path) for path in lines[1:]]


def _first_line(text):
    """git's first non-empty error line (its message is the part a person can act on)."""
    return next((x.strip() for x in (text or "").splitlines() if x.strip()), "git printed no error text")


def _merge_head_state(tree):
    """'MERGE_HEAD still there' or 'MERGE_HEAD gone', or why git cannot tell (a worktree whose gitdir is missing)."""
    try:
        r = subprocess.run(["git", "-C", tree, "rev-parse", "--git-path", "MERGE_HEAD"], capture_output=True, text=True,
                           timeout=20)
    except (OSError, subprocess.SubprocessError) as exc:
        return f"MERGE_HEAD unknown ({type(exc).__name__})"
    if r.returncode:
        return f"MERGE_HEAD unknown: git cannot read this worktree ({_first_line(r.stderr)})"
    path = r.stdout.strip()
    path = path if os.path.isabs(path) else os.path.join(tree, path)
    return "MERGE_HEAD still there" if os.path.exists(path) else "MERGE_HEAD gone"


def _old(path, bt):
    try:
        return bt is not None and os.path.getmtime(path) < bt
    except OSError:
        return False


def stale_git(p, briefs=None, *, unreadable=None, observed=None):
    """([trees with a MERGE_HEAD from the old boot], [index.lock paths older than the boot])."""
    bt = btime()
    merges, locks = [], []
    for t in _trees(p, c.load_briefs(p) if briefs is None else briefs):
        try:
            m, lk = _gitpaths(t, "MERGE_HEAD", "index.lock")
        except (OSError, subprocess.SubprocessError):
            if unreadable is not None:
                unreadable.append(t)
            continue
        if _old(m, bt):
            merges.append(t)
        try:
            st = os.lstat(lk)
        except FileNotFoundError:
            continue
        except OSError:
            if unreadable is not None:
                unreadable.append(t)
            continue
        if bt is not None and st.st_mtime < bt:
            locks.append(lk)
            if observed is not None:
                observed[lk] = t, st
    return merges, locks


_SAMPO_MERGE = re.compile(r"foreman/T-|worktree-agent-|Merge T-\d")


def sampos_merge(p, tree):
    """A merge Sampo started: in a lane, or one whose MERGE_MSG names a lane branch or 'Merge T-NNNN'. A person's hand
    merge in the main checkout is not (aborting it would throw their resolved conflicts away)."""
    if os.path.realpath(tree) != os.path.realpath(_main_tree(p)):
        return True
    try:
        with open(_gitpaths(tree, "MERGE_MSG")[0], encoding="utf-8", errors="replace") as f:
            return bool(_SAMPO_MERGE.search(f.readline()))
    except (OSError, subprocess.SubprocessError):
        return False


def _stale_lease(v, now_boot, bt):
    if v.get("boot"):
        return v["boot"] != now_boot
    from sampo import bus  # a lease from before this field: renewed before the boot, then
    return bt is not None and v.get("until", 0) - bus.LEASE_S < bt


def old_leases(p):
    from sampo import bus
    bt, now = btime(), boot()
    try:
        with open(os.path.join(bus._dir(), "leases.json"), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    return [k for k, v in data.items() if v.get("project") == p.slug and _stale_lease(v, now, bt)]


def dead_dirty_lanes(p, briefs=None):
    """{task id: lane path} for lanes whose builder's process ended and whose tree holds uncommitted work."""
    # The boot report already has the briefs. Nothing can satisfy lanes.stopped without
    # an open lane. A returned builder may have no PID, so leave every open lane to it.
    if isinstance(briefs, (list, tuple)) and not any(b.meta.get("lane") and b.status not in c.CLOSED for b in briefs):
        return {}
    from sampo import lanes
    out = {}
    for tid in lanes.stopped(p, briefs=briefs):
        b = c.find_brief(p, tid)
        path = str(b.meta.get("lane") or "") if b else ""
        if os.path.isdir(path):
            st = c._git(path, "status", "--porcelain", timeout=30, proc=True, fresh=True)
            if st.returncode or st.stdout.strip():  # T-8253: a lane git can't read may hold work: named, not passed over
                out[tid] = path
    return out


def stuck_reverts(p, *, report=False):
    """T-7750: [the main checkout] when a revert Sampo started there is left half done (any boot), else []."""
    main = _main_tree(p)
    # An ordinary checkout with no REVERT_HEAD needs no lane manager on SessionStart.
    # Git files, uncertain reads, any marker and actual recovery keep the full ownership check.
    gitdir = os.path.join(main, ".git")
    if report and os.path.isdir(gitdir):
        try:
            os.lstat(os.path.join(gitdir, "REVERT_HEAD"))
        except FileNotFoundError:
            return []
        except OSError:
            pass
    from sampo import lanes
    return [main] if lanes.stuck_revert(p, main) else []


def scan(p):
    # This read-only boot report can share one lane listing. Recovery itself reads again before acting.
    briefs = c.load_briefs(p)
    unreadable = []
    merges, locks = stale_git(p, briefs, unreadable=unreadable)
    return {"unreadable": unreadable, "jobs": [{"kind": e["kind"], "argv": e["argv"], "cwd": e.get("cwd")} for e in interrupted(p)],
            "merges": [t for t in merges if sampos_merge(p, t)], "locks": locks, "leases": len(old_leases(p)),
            "lanes": sorted(dead_dirty_lanes(p, briefs)), "reverts": stuck_reverts(p, report=True)}


def _empty(s):
    return not (s["jobs"] or s["merges"] or s["locks"] or s["leases"] or s["lanes"] or s.get("reverts"))


def line(s):
    parts = [f"{len(s['jobs'])} job(s) ({', '.join(sorted({j['kind'] for j in s['jobs']}))})" if s["jobs"] else "",
             f"{len(s['merges'])} half-done merge(s)" if s["merges"] else "",
             f"{len(s['locks'])} stale lock(s)" if s["locks"] else "",
             f"{s['leases']} lease(s)" if s["leases"] else "",
             f"{len(s['lanes'])} lane(s) of dead builders with unsaved work" if s["lanes"] else ""]
    out = []
    if any(parts):
        out.append("The machine restarted and interrupted " + ", ".join(x for x in parts if x) + ".")
    if s.get("reverts"):
        out.append(f"Main is mid-revert ({len(s['reverts'])} stuck revert(s) Sampo started).")
    return " ".join(out)[:-1] + ": sampo recover brings it back (run it now, unasked)."


# ---------------------------------------------------------------- T-8999: a lane pilot's heartbeat
# One small file per lane (state/<project>/lanebeat/<task>.json: {phase, at, pid, ticks}) the pilot rewrites at each phase
# change (gate, review, fix, accept, done): one atomic write, no process, no poll. sampo doctor names a lane whose beat is
# silent for BEAT_MIN minutes (FM_LANE_BEAT_MIN) and sampo recover takes it up (stale_beats).
BEAT_DIR, BEAT_MIN = "lanebeat", 30
BEAT_PHASES = ("gate", "review", "fix", "accept", "done")


def beat_minutes():
    """N minutes of silence: FM_LANE_BEAT_MIN (a whole number of 1 or more), else BEAT_MIN."""
    try:
        return max(1, int(os.environ.get("FM_LANE_BEAT_MIN") or BEAT_MIN))
    except ValueError:
        return BEAT_MIN


def _beat_path(p, tid):
    return os.path.join(p.dir, BEAT_DIR, f"{tid}.json")


def beat(p, tid, phase, now=None):
    """The pilot of lane `tid` is at `phase`: one atomic write of its beat (phase done removes it), True when done. Never raises: a beat is a
    record, and a full disk or a read-only state dir must never fail the pilot."""
    try:
        if not re.fullmatch(r"T-\d+", str(tid)):
            return False
        if phase == "done":  # a finished pilot leaves no beat: nothing piles up under lanebeat/, nothing reads as silent
            drop_beat(p, tid)
            return True
        pid = os.getpid()
        c.write_atomic(_beat_path(p, tid), json.dumps({"phase": str(phase), "at": float(time.time() if now is None else now),
                                                       "pid": pid, "ticks": c.proc_ticks(pid)}), durable=False)
        return True
    except Exception:
        return False


def beats(p):
    """{task id: beat} of the lanes with a readable beat; an unreadable or malformed file names nothing."""
    out = {}
    try:
        names = os.listdir(os.path.join(p.dir, BEAT_DIR))
    except OSError:
        return out
    for n in names:
        tid = n[:-5] if n.endswith(".json") else ""
        if not re.fullmatch(r"T-\d+", tid):
            continue
        try:
            with c.open_regular(os.path.join(p.dir, BEAT_DIR, n)) as f:
                raw = f.read(16385)
                rec = json.loads(raw) if len(raw) <= 16384 else None
            if not isinstance(rec, dict) or rec.get("phase") not in BEAT_PHASES:
                continue
            # An invalid pid does not prove the pilot died. Non-finite times cannot be aged by doctor.
            at, pid = rec.get("at"), rec.get("pid")
            if type(at) in (int, float) and math.isfinite(at) and at >= 0 and type(pid) is int and pid > 1:
                out[tid] = rec
        except (OSError, ValueError, OverflowError, RecursionError):
            continue
    return out


def stale_beats(p, minutes=None, now=None, *, live=None):
    """[(task id, beat, dead)]: each lane whose pilot's last beat is over `minutes` old (default beat_minutes()) and not at
    phase done, oldest first. `dead` is True only when the beat's process is gone (pid or start ticks do not match): sampo
    recover takes those up. A pilot that is alive but silent (a long review, a suspended laptop, a clock step) is never
    dead however old its beat is: sampo doctor names it and recover leaves it running."""
    minutes = beat_minutes() if minutes is None else minutes
    now = time.time() if now is None else now
    out = []
    for tid, rec in beats(p).items():
        age = now - rec["at"]
        if rec["phase"] == "done" or (live is None and age <= minutes * 60):
            continue
        pid, ticks = rec.get("pid"), rec.get("ticks") or 0
        gone = not (isinstance(pid, int) and not isinstance(pid, bool) and pid > 1 and
                    _alive(pid, ticks if isinstance(ticks, int) and not isinstance(ticks, bool) else 0))  # no -1 or 0 to os.kill
        # Recovery also needs the active owners of fresh beats. Use the same read and PID identity check.
        if live is not None and not gone:
            live.add(tid)
        if age > minutes * 60:
            out.append((tid, rec, gone))
    return sorted(out, key=lambda x: x[1]["at"])


def drop_beat(p, tid):
    with contextlib.suppress(OSError):
        os.remove(_beat_path(p, tid))


# T-3926: preparing for an announced reboot. Private local refs, with no checkout, reset or hook execution.
_CHECKPOINT_MESSAGE = "Sampo checkpoint before restart"


def _snap_name(wt):
    base = re.sub(r"[^A-Za-z0-9_-]+", "-", os.path.basename(wt)).strip("-") or "wt"
    return f"{base[:64]}-{c.sha256(os.fsencode(os.path.realpath(wt))).hexdigest()[:12]}"


def _safe_git(wt, end, *args, data=None, index=None, missing=False):
    # Discard inherited Git location overrides. A parent process can be running in another worktree.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1")
    if index:
        env["GIT_INDEX_FILE"] = index
    left = end - time.monotonic()
    if left <= 0:
        raise TimeoutError("snapshot deadline expired")
    git = c.git_argv(wt, "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",
                     "-c", "user.name=Sampo", "-c", "user.email=sampo@localhost", "-c", "commit.gpgSign=false", *args, env=env)
    proc = subprocess.run(git, input=data, env=env, capture_output=True, timeout=left)
    if proc.returncode == 1 and missing:
        return ""
    if proc.returncode:
        raise RuntimeError(f"git {args[0]} failed")
    return os.fsdecode(proc.stdout).removesuffix("\n")


def _snapshot(wt, end):
    """Save dirty working files under a local recovery ref. Stage only the exact bytes checked, in a private index."""
    import tempfile
    from sampo import lanes, secrets
    wt = os.path.realpath(wt)
    git = functools.partial(_safe_git, wt, end)
    ref = "refs/sampo/safe/" + _snap_name(wt)
    if git("symbolic-ref", "-q", "--no-recurse", ref, missing=True):
        raise RuntimeError("refusing a symbolic recovery ref")
    previous = git("rev-parse", "--verify", "-q", ref, missing=True)
    head = git("rev-parse", "--verify", "HEAD")
    paths = git("diff", "--name-only", "-z", "--no-renames", "--no-ext-diff", "--no-textconv", head, "--")
    paths += git("ls-files", "-z", "--others", "--exclude-standard")
    if not paths:
        return None
    updates = bytearray()
    for rel in sorted(set(paths.split("\0")) - {""}):
        path = os.path.join(wt, rel)
        if not os.path.lexists(path):
            mode, blob = "0", "0" * len(head)
        else:
            if not stat.S_ISREG(os.lstat(path).st_mode) or os.path.realpath(path) != path:
                raise RuntimeError("only regular files can be snapshotted")
            if lanes.is_credential(path) or lanes._SECRETISH.search(os.path.basename(path)):
                raise RuntimeError("sensitive path, no snapshot written")
            with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
                mode = "100755" if os.fstat(f.fileno()).st_mode & 0o100 else "100644"
                data = f.read(4 * 1024 * 1024 + 1)
            if len(data) > 4 * 1024 * 1024 or b"\0" in data:
                raise RuntimeError("binary or oversized change, cannot check for secrets")
            if secrets.scan_text(data.decode("utf-8"), config=True):
                raise RuntimeError("sensitive content, no snapshot written")
            blob = git("hash-object", "-w", "--stdin", data=data)
        updates.extend(os.fsencode(f"{mode} {blob}\t{rel}\0"))
    with tempfile.TemporaryDirectory(prefix="sampo-safe-") as tmp:
        index = os.path.join(tmp, "index")
        git("read-tree", head, index=index)
        git("update-index", "-z", "--index-info", index=index, data=bytes(updates))
        tree = git("write-tree", index=index)
    if tree == git("rev-parse", f"{head}^{{tree}}"):
        return None
    commit = git("commit-tree", tree, "-p", previous or head, "-m", _CHECKPOINT_MESSAGE)
    git("update-ref", "--no-deref", ref, commit, previous or ("0" * len(head)))
    return ref


def retire_lane_checkpoint(main, wt):
    """T-3942: after a successful removal, retire only saved versions already recoverable on trunk.

    A later checkpoint can hide an earlier, still unique edit. Require a continuous chain of Sampo
    checkpoints ending on trunk, and a trunk commit with the exact tree of every checkpoint. A long
    chain, an old base, a reboot in progress or an uncertain read leaves the entire ref alone.
    """
    from sampo import lanes
    try:
        if os.path.lexists(wt) or os.path.realpath(wt) == os.path.realpath(main):
            return
        ref = "refs/sampo/safe/" + _snap_name(wt)
        git = functools.partial(_safe_git, main, time.monotonic() + 2, "--no-replace-objects")
        fields = git("for-each-ref", "--count=1", "--format=%(refname) %(objectname) %(symref)", ref).split()
        if len(fields) != 2 or fields[0] != ref:  # absent, symbolic, or a child of this ref
            return
        tip = fields[1]
        branch = "refs/heads/" + lanes._trunk(main)
        head = git("show-ref", "--verify", "--hash", branch)
        if os.path.lexists(os.path.join(main, git("rev-parse", "--git-path", "info/grafts"))):
            return
        recent = git("rev-list", "--no-commit-header", "--max-count=256", "--format=%H %T", head)
        trees = dict(line.split() for line in recent.splitlines())
        expected = tip
        if expected not in trees:
            marker = "Sampo <sampo@localhost> " + _CHECKPOINT_MESSAGE
            saved = git("rev-list", "--no-commit-header", "--max-count=64", "--format=%H %T %P %an <%ae> %s",
                        tip, "^" + head)
            for line in saved.splitlines():
                commit, tree, parent, author_subject = line.split(" ", 3)
                if commit != expected or tree not in trees.values() or author_subject != marker:
                    return
                expected = parent
            if expected not in trees:
                return
        folder = _safe_dir()
        with c.lock(folder, timeout=0):
            if os.path.lexists(os.path.join(folder, "PANIC")) or os.path.lexists(wt):
                return
            # Changing either side invalidates the proof. Never follow a replacement to a branch.
            transaction = f"verify {branch} {head}\ndelete {ref} {tip}\n"
            git("update-ref", "--no-deref", "--stdin", data=os.fsencode(transaction))
    except (OSError, RuntimeError, ValueError, c.LockTimeout, subprocess.SubprocessError):
        pass  # cleanup is optional after Git has already removed the lane


SNAP_DEADLINE = 12
DRAIN_SECONDS = 3


def _safe_dir():
    return os.path.join(c.state_dir(), "safe")


def _live_jobs(p):
    """Use the project's job journal and boot identity. Command-line guesses can attribute another project's job to us."""
    return [e["kind"] for e in entries(p) if e.get("boot") == boot() and e.get("project", p.slug) == p.slug
            and _journal_alive(e)]


def _prepare(p, rec, end):
    from sampo import serve, train
    rec["jobs"] = _live_jobs(p)
    try:
        with open(os.path.join(p.dir, "land-first", "ids")) as f:
            rec["land_first"] = [s for s in f.read(4096).split() if re.fullmatch(r"T-\d+", s)]
    except FileNotFoundError:
        pass
    stopped = serve.panic_stop()
    if stopped.get("errors"):
        rec["errors"].append("a session or service could not be stopped")
    drain = min(end, time.monotonic() + DRAIN_SECONDS)
    while train.landing(p) or train.merged_landing(p) or _live_jobs(p):
        if time.monotonic() >= drain:
            rec["errors"].append("a landing or journaled job is still running")
            return
        time.sleep(0.1)
    if c.active_brief_fast(p):
        with c.lock(p.dir, timeout=1):
            task = c.checkpoint(p)
            rec["task"] = task.id if task else None
    main = _main_tree(p)
    trees = _safe_git(main, end, "worktree", "list", "--porcelain", "-z")
    paths = [field[len("worktree "):] for field in trees.split("\0") if field.startswith("worktree ")]
    if not paths:
        raise RuntimeError("no worktrees found")
    for wt in paths:
        name = _snap_name(wt)
        try:
            if not os.path.isdir(wt):
                rec["errors"].append(f"{name} unavailable")
                continue
            gd = _safe_git(wt, end, "rev-parse", "--absolute-git-dir")
            held = [x for x in ("MERGE_HEAD", "index.lock") if os.path.lexists(os.path.join(gd, x))]
            if held:
                rec["errors"].append(f"{name} has " + ", ".join(held))
                continue
            if _snapshot(wt, end):
                rec["lanes"].append(name)
        except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as exc:
            rec["errors"].append(f"{name} snapshot failed ({type(exc).__name__})")
        if time.monotonic() >= end:
            rec["errors"].append("snapshot deadline expired")
            break
    if train.landing(p) or train.merged_landing(p) or _live_jobs(p):
        rec["errors"].append("a landing or journaled job is still running")


def safe(p):
    """Hold new work first. Keep the reboot hold independent of any operator pause, including a later replacement."""
    folder = _safe_dir()
    rec = dict(boot=boot(), at=c.now(), project=p.slug, task=None, lanes=[], land_first=[], jobs=[], errors=[])
    if not rec["boot"]:
        raise c.PolicyError("No boot identifier available. Cannot prepare automatic recovery.")
    end = time.monotonic() + SNAP_DEADLINE
    with c.lock(folder, timeout=1):
        path = os.path.join(folder, f"{p.slug}.json")
        c.write_atomic(os.path.join(folder, "PANIC"), f"{rec['at']} hard\n")
        c.write_atomic(path, json.dumps(dict(rec, errors=["preparation interrupted"])))
        try:
            _prepare(p, rec, end)
        except (OSError, RuntimeError, ValueError, c.LockTimeout, subprocess.SubprocessError) as exc:
            rec["errors"].append(f"checkpoint failed ({type(exc).__name__})")
        c.write_atomic(path, json.dumps(rec))
    return rec


def safe_text(rec):
    status = ("NOT safe to restart. " + ", ".join(rec["errors"])) if rec["errors"] else "Safe to restart."
    return (f"{status}\nSaved {len(rec['lanes'])} worktree(s) under refs/sampo/safe/. "
            "Unattended work is paused. Run sampo safe off to cancel.")


def _consume_safe(slug=None, new_boot=None):
    """Consume only requested records. Keep the hold until the last project is released. Never relaunch a job."""
    folder = _safe_dir()
    hold = os.path.join(folder, "PANIC")
    if not os.path.isfile(hold) or (new_boot and not slug):
        return []
    notes = []
    with c.lock(folder, timeout=0 if new_boot else 1):
        # Only a global operator pause-off may consume other projects' records.
        files = [f"{slug}.json"] if slug is not None else sorted(os.listdir(folder))
        for file in files:
            name = file.removesuffix(".json")
            if not file.endswith(".json") or not re.fullmatch(r"[a-z0-9-]+", name):
                continue
            path = os.path.join(folder, file)
            if not os.path.isfile(path) or os.path.islink(path):
                continue
            if new_boot:
                try:
                    with open(path) as f:
                        rec = json.load(f)
                except (OSError, ValueError):
                    continue
                if (not isinstance(rec, dict) or rec.get("project") != name or not isinstance(rec.get("boot"), str)
                        or not rec["boot"] or rec["boot"] == new_boot
                        or not all(isinstance(rec.get(k), list) and all(isinstance(v, str) for v in rec[k])
                                   for k in ("land_first", "jobs", "lanes", "errors"))):
                    continue
                items = ["check incomplete preparation" if rec.get("errors") else "checkpoint saved"]
                ids = [s for s in rec.get("land_first") or [] if isinstance(s, str) and re.fullmatch(r"T-\d+", s)]
                if ids or set(rec.get("jobs") or ()) & {"land", "train"}:
                    items.append("sampo lane land" + (" --first " + ",".join(ids) if ids else ""))
                lanes = [s for s in rec.get("lanes") or [] if isinstance(s, str) and re.fullmatch(r"[a-zA-Z0-9_-]+", s)]
                if lanes:
                    items.append("refs/sampo/safe/ " + c.joinmore(lanes, 5))
                if re.fullmatch(r"T-\d+", str(rec.get("task"))):
                    items.append(f"sampo resume for {rec['task']}")
                notes.append(f"[{name}] " + ", ".join(items))
            else:
                notes.append(name)
            os.remove(path)
        if (notes or not (new_boot or slug)) and not any(s.endswith(".json") for s in os.listdir(folder)):
            with contextlib.suppress(FileNotFoundError):
                os.remove(hold)
    return notes


def safe_off(slug=None):
    return bool(_consume_safe(slug))


def cmd_safe(args):
    from sampo import cli
    if c.headless() or c.caller_is_lane() or c.harness() != "unknown" or os.environ.get("CODEX_THREAD_ID"):
        raise cli.UsageError("Please run sampo safe yourself in a terminal in the main checkout.")
    p = cli.resolve(args)
    if args.action == "off":
        released = safe_off(p.slug)
        return cli.out(args, {"released": released}, "Project reboot hold cleared." if released else "No reboot hold here.")
    rec = safe(p)
    cli.out(args, rec, safe_text(rec))
    return 1 if rec["errors"] else 0


# ---------------------------------------------------------------- the SessionStart note and sampo next's lead

def _mark(p):
    return os.path.join(p.dir, "reboot.json")


def note(p):
    notes = []
    if os.path.isfile(os.path.join(_safe_dir(), "PANIC")):
        with contextlib.suppress(OSError, ValueError, TypeError, c.LockTimeout):
            if current := boot():
                notes = _consume_safe(p.slug, new_boot=current)
    return " ".join(filter(None, ["After sampo safe. " + ". ".join(notes) if notes else "", _interrupted_note(p)]))


def _interrupted_note(p):
    """The first SessionStart of a new boot scans once and, when the reboot left anything, writes the record and says so
    in one line; a later session says it again until sampo recover runs. '' otherwise (and on any error)."""
    try:
        now = boot()
        if not now:
            return ""
        seen = os.path.join(p.dir, "recovered-boot")
        if _read_boot_file(seen) == now:
            return ""
        rec = _record(p)
        if rec is None or rec.get("boot") != now:
            s = scan(p)
            if _empty(s):
                c.write_atomic(seen, now, durable=False)  # an empty scan can safely run again
                return ""
            rec = {"boot": now, "scan": s}
            c.write_atomic(_mark(p), json.dumps(rec))
        return line(rec["scan"])
    except Exception:  # a scan that fails must never cost the session its start
        return ""


def _read_boot_file(path):
    try:
        with open(path, encoding="ascii") as f:
            return f.read().strip()
    except OSError:
        return ""


def _record(p):
    try:
        with open(_mark(p), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def next_lead(p):
    """sampo next's leading clause while a scanned reboot is unrecovered (one small file read; '' otherwise)."""
    rec = _record(p)
    if rec and rec.get("boot") and rec["boot"] == boot() and isinstance(rec.get("scan"), dict):
        return line(rec["scan"]) + " · then: "
    return ""


# ---------------------------------------------------------------- sampo recover

def _job_argv(e):
    """The restarted job is already detached. Preserve all other flags, including any legacy --dry."""
    return [a for a in e["argv"] if a != "--bg"]


def _job_command(e):
    import shlex
    return c.cmd_for_log(shlex.join(["sampo", *_job_argv(e)]), 512)


def _job_log(p, e):
    """T-7785: use the paths the land, ship and runner monitors already read."""
    if e["kind"] == "run":
        return os.path.join(c.state_dir(), "logs", f"run-{p.slug}.log")
    name = {"land": "land.log", "ship": "ship.log", "train": "restart-train.log", "night": "restart-night.log"}
    return os.path.join(p.dir, name[e["kind"]])


def _open_job_log(path, flags):
    """A detached child's output must go to a regular file, never a link or a pipe."""
    directory, name = os.path.split(path)
    parent = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=parent)
    finally:
        os.close(parent)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise OSError("unsafe restart log")
        os.set_blocking(fd, True)
        return fd
    except BaseException:
        os.close(fd)
        raise


def spawn(p, e):
    """Restart one job detached with its own log. Leave it listed when background starts are off."""
    if os.environ.get("FOREMAN_NO_BACKGROUND") or os.environ.get("SAMPO_NO_BACKGROUND") or c.launch_paused(p):
        return None
    cwd = e.get("cwd") if os.path.isdir(str(e.get("cwd"))) else p.root
    opts = {}
    if e.get("hourly"):
        from sampo import hitl
        env = c.env_without_sessions(c.scrubbed_env(os.environ, ("FM_POSTMERGE",)))
        for key in (hitl.APPROVAL_FD_ENV, hitl.APPROVAL_PID_ENV, hitl.APPROVAL_ACK_ENV):
            env.pop(key, None)
        opts["env"] = env
    if e["kind"] == "land":  # T-7879: a restarted land stamps its lines as a detached land does (train.py, FOREMAN_LAND_STAMP)
        opts["env"] = {**(opts.get("env") or os.environ), "FOREMAN_LAND_STAMP": "1"}
    log = _job_log(p, e)
    os.makedirs(os.path.dirname(log), mode=0o700, exist_ok=True)
    with open(log, "a", encoding="utf-8", opener=_open_job_log) as out:
        if c.launch_paused(p):
            return None
        print(f"{c.now()} sampo recover: starting {_job_command(e)}", file=out, flush=True)
        from sampo import cpu
        # T-13922 (T-10193): under the lane memory ceiling when one is set, as the other detached starts
        return subprocess.Popen(cpu.guard_argv([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), *_job_argv(e)], owned=True),
                                cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                                start_new_session=True, **opts).pid


def _git(tree, *args):
    return subprocess.run(c.git_argv(tree, "-c", "user.name=Sampo", "-c", "user.email=sampo@localhost", *args),
                          capture_output=True, text=True, timeout=60)


def _ref_missing(root):
    """T-14592: (the objects a ref's history lacks, why): rev-list --missing=print names each as ?sha; the list is None
    when git can't say, and why says how it failed: a repo whose answer is unknown is held as before. The commit-graph is
    switched off for the walk: rev-list reads a commit it lists there without opening its object, so a commit the crash
    lost went unmarked (and was missed). T-14592 (review): --all covers refs only, not a linked worktree's detached HEAD
    (a job's cwd can stand on one), so each worktree's HEAD is a root too; an unborn HEAD (all zeros) has none."""
    try:
        wt = _git(root, "worktree", "list", "--porcelain")
        if wt.returncode != 0:
            told = c.joinmore([x.strip() for x in wt.stderr.splitlines() if x.strip()], 2, "; ")
            return None, f"worktree list exit {wt.returncode}: {told}" if told else f"worktree list exit {wt.returncode}"
        tips = [x[len("HEAD "):] for x in wt.stdout.splitlines()
                if x.startswith("HEAD ") and set(x[len("HEAD "):]) != {"0"}]
        r = subprocess.run(["git", "-C", root, "-c", "core.commitGraph=false", "rev-list", "--objects", "--missing=print",
                            "--all", *tips],
                           capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as e:
        return None, f"{type(e).__name__}: {e}"
    if r.returncode != 0:
        told = c.joinmore([x.strip() for x in r.stderr.splitlines() if x.strip()], 2, "; ")
        return None, f"exit {r.returncode}: {told}" if told else f"exit {r.returncode}"
    return [x[1:] for x in r.stdout.splitlines() if x.startswith("?")], ""


def damaged(p):
    """T-4074: what git fsck --connectivity-only finds wrong in the project's repo, '' when it is whole (or no git repo,
    or git can't tell in time): the 2026-11-09 reboot left 11 loose objects empty, and recover restarted a land on them.
    T-14592: fsck also fails on a stale commit-graph that names commits whose objects the crash lost. Those commits are
    no ref's (rev-list --all finds nothing missing), so no restart touches them: the repo is held only when a ref or a
    worktree's HEAD reaches a missing object, or git can't say (T-14592 review: worktree HEADs are walked too)."""
    if not c.git_root(p.root):
        return ""
    try:
        r = subprocess.run(["git", "-C", p.root, "fsck", "--connectivity-only", "--no-dangling", "--no-progress"],
                           capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError):
        return ""
    if r.returncode == 0:
        return ""
    missing, why = _ref_missing(p.root)
    if missing == []:
        return ""
    named = c.joinmore([x.strip() for x in (r.stderr + r.stdout).splitlines() if x.strip()], 3, "; ") or f"exit {r.returncode}"
    if missing is None:
        return f"{named}; git rev-list could not say which a ref reaches ({why})"
    return f"{named}; a ref reaches {c.joinmore(missing, 3, ', ')}"


# ---------------------------------------------------------------- T-5903: what ended the session, before a relaunch

LOSS_WINDOW_S = 60  # a lane's command counts as just before the loss when it started within this many seconds of it
LOOKBACK_S = 6 * 3600  # how far back the journal and the kernel log are read for the kill
LOOKBACK = f"-{LOOKBACK_S // 3600}h"
STAMP_CMD = 1000  # the characters of a command the guard's stamp keeps (hooks._stamp_lastcmd cuts there, import-free)
JOURNAL_LINES = 20000 # the newest entries the journal read returns (a bound on its size)
DMESG_LINES = 20000  # the newest lines of the kernel log kept (it holds the whole boot)
CLUSTER_S = 120  # kill lines closer than this are one loss
HOLD_AT = 2  # kills (OOM or SIGKILL) a lane's command preceded before the lane is held
HOLDING = ("oom", "sigkill")  # the causes that can be a command's doing: a reboot or a logout is nobody's
LOSSES_KEPT = 20
STAMPS_KEPT_S = 7 * 86400
_RANK = {"oom": 0, "reboot": 1, "logout": 2, "sigkill": 3}  # one loss, several lines: the first of these that is there names it
# Every pattern is anchored at the start of the fixed message format (`match`): a unit's Description is free text the user
# writes, and it comes after "Started ", "Stopped " or "Reached target " in systemd's own lines, so text that only
# contains the words is no loss. A line that starts that way is dropped before any pattern is tried. Where systemd gives
# a MESSAGE_ID (its catalog: `journalctl --list-catalog`), that decides before any text does.
_PRE = r"(?:[\w@.\\:-]+\.(?:scope|service|slice): )?"  # the unit name systemd puts first (no space in it: no Description fits)
_OOM = re.compile(_PRE + r"A process of this unit has been killed by the OOM killer|Out of memory: Kill|oom-kill:|"
                  r"Memory cgroup out of memory: Kill|[\w@.\\:-]+\.(?:scope|service|slice): systemd-oomd killed|"
                  r"Killed \S+ due to (?:memory|swap)", re.I)
_REBOOT = re.compile(r"System is (?:rebooting|powering off|halting)\.?$|Journal stopped\.?$", re.I)
_REACHED = re.compile(r"Reached target ", re.I)  # which target it was is the line's UNIT or USER_UNIT field, not its text
_SIGKILL = re.compile(r"([\w@.\\:-]+\.(?:scope|service|slice)): (?:Killing process \d+ \([^)]*\) with signal SIGKILL|"
                      r"Failed with result 'signal'|Main process exited, code=killed, status=9/KILL)")
_NOISE = re.compile(r"(?:Start(?:ed|ing)|Stop(?:ped|ping)|Failed to start)\b", re.I)
_MID_OOM = frozenset(("fe6faa94e7774663a0da52717891d8ef", "d989611b15e44c9dbf31e3c81256e4ed"))  # unit OOM kill; systemd-oomd kill
_MID_SHUTDOWN = "98268866d1d54a499c4e98921d93bc40"  # system shutdown initiated
_STOP_SYSTEM = {"reboot.target": "reboot", "poweroff.target": "reboot", "halt.target": "reboot", "shutdown.target": "logout"}
_STOP_ANY = {"shutdown.target": "logout"}  # the user manager has one of its own; only a logout, never a reboot
_UNIT = re.compile(r"^([\w@.\\:-]+\.(?:scope|service|slice)): ")
_ISO = re.compile(r"^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(?:[,.]\d+)?(?:([+-])(\d\d):?(\d\d)|Z)?\s+(.*)$")
# the journal fields journald itself sets (the ones that start with `_`: a client cannot write them) say who wrote a line:
# only systemd's own binaries (the system manager as PID 1, a user manager, its logind, journald and oomd) and the kernel
# are read, so a `logger` or `systemd-cat` line cannot forge a loss
_TRUSTED_EXE = frozenset(f"{d}/{n}" for d in ("/usr/lib/systemd", "/lib/systemd")
                         for n in ("systemd", "systemd-journald", "systemd-logind", "systemd-oomd"))


def _safe(s, n=200):
    """Text from the journal or a command, cut and made plain (no control or format characters) and defanged: it reaches
    the terminal and the lead's model."""
    return c.defang(c.cmd_for_log(s, n))


def _scope():
    """The unit this process runs in (the last part of its cgroup path: the session's own scope), or ''."""
    try:
        with open("/proc/self/cgroup", encoding="ascii") as f:
            return f.readline().rstrip("\n").rsplit("/", 1)[-1][:100]
    except (OSError, ValueError):
        return ""


def _own_units(path="/proc/self/cgroup"):
    """The units this process sits in, all the way up (its scope, user@UID.service, user-UID.slice): the user-wide ones
    stay the same after a session is lost, so a new session knows them too."""
    try:
        with open(path, encoding="ascii") as f:
            return {part for ln in f for part in ln.rstrip("\n").rsplit(":", 1)[-1].split("/")
                    if part.endswith((".scope", ".service", ".slice"))}
    except (OSError, ValueError):
        return set()


def _read_stamps(p):
    """{task id: stamp} of every readable stamp, open lane or not."""
    d, rows = os.path.join(p.dir, "lastcmd"), {}
    try:
        names = os.listdir(d)
    except OSError:
        return rows
    for n in names:
        try:
            with open(os.path.join(d, n), encoding="utf-8") as f:
                e = json.load(f)
        except (OSError, ValueError):
            continue
        if n.endswith(".json") and isinstance(e, dict) and isinstance(e.get("ts"), (int, float)):
            rows[n[:-5]] = e
    return rows


def last_cmds(p):
    """{task id: {ts, cmd, boot, scope}} of the lanes still open (a brief with a lane folder, not closed), from the
    stamps. The stamp holds the command as cmd_for_log spells it (redacted, up to 1 KB, T-6364); here, when reported,
    the whole text is made plain and redacted first and cut to 200 after, so a secret never straddles the cut."""
    live = {}
    for tid, e in _read_stamps(p).items():
        b = c.find_brief(p, tid)
        if b and b.status not in c.CLOSED and os.path.isdir(str(b.meta.get("lane") or "")):
            live[tid] = dict(e, cmd=_report_cmd(e.get("cmd")))
    return live


_KEY_TAIL = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----(?:(?!-----END)[\s\S])*\Z")
_HEAD_TAIL = re.compile(r"-----BEGIN [A-Z ]*\Z")


def _report_cmd(raw):
    """A stamped command as it is reported: redacted whole, then cut to 200. A stamp at its 1000-character cap lost
    what followed, so its last word may be half a token (dropped) and a private key may have lost its end (the whole
    tail, from its BEGIN line, reads as one marker): neither matches a secret pattern once cut."""
    text = str(raw or "")[:STAMP_CMD]
    if len(text) >= STAMP_CMD:
        text = _HEAD_TAIL.sub("", text)
        text = text.rsplit(None, 1)[0] if len(text.split(None, 1)) > 1 and not text[-1:].isspace() else text
    text = _KEY_TAIL.sub("[REDACTED PRIVATE KEY]", text)
    return _safe(text)


def _run(argv, keep=None):
    """(stdout, '') or ('', why): one read-only command, never past 20 s; off where background starts are off (tests).
    Undecodable bytes read as replacement characters; `keep` bounds the output to its newest lines."""
    if os.environ.get("FOREMAN_NO_BACKGROUND"):
        return "", "reads are off (FOREMAN_NO_BACKGROUND)"
    try:
        r = subprocess.run(argv, capture_output=True, text=True, errors="replace", timeout=20)
    except (OSError, subprocess.SubprocessError) as e:
        return "", f"{argv[0]} did not run ({type(e).__name__})"
    if r.returncode != 0:
        error = (r.stderr or r.stdout).strip().splitlines()
        return "", f"{argv[0]} exit {r.returncode}: {_safe(error[0] if error else 'no output', 100)}"
    return ("\n".join(r.stdout.splitlines()[-keep:]) if keep else r.stdout), ""


def read_journal():
    """(text, why): the user journal of the last LOOKBACK as `-o json` (one object a line, the `_` fields journald sets
    among them), the newest JOURNAL_LINES entries."""
    return _run(["journalctl", "--user", f"--since={LOOKBACK}", "-o", "json", "-n", str(JOURNAL_LINES),
                 "--output-fields=MESSAGE,MESSAGE_ID,UNIT,USER_UNIT,_PID,_COMM,_EXE,_TRANSPORT", "--no-pager", "-q"])


def read_dmesg():
    """(text, why): the newest DMESG_LINES of the kernel log with ISO times; '' and the reason where the host keeps it
    from this user."""
    return _run(["dmesg", "--time-format=iso"], keep=DMESG_LINES)


def _iso(m):
    import calendar  # Only recover cause reads kernel timestamps.
    sign, hh, mm = m.group(7), m.group(8), m.group(9)
    off = (-1 if sign == "-" else 1) * (int(hh) * 3600 + int(mm) * 60) if sign else 0
    return calendar.timegm(tuple(int(m.group(i)) for i in range(1, 7))) - off


def _trusted(e):
    return e.get("_TRANSPORT") == "kernel" or e.get("_PID") == "1" or e.get("_EXE") in _TRUSTED_EXE


def _text(msg):
    """A journal MESSAGE as text: journald gives one with bytes that are no UTF-8 as a list of numbers."""
    if isinstance(msg, list) and all(isinstance(x, int) and 0 <= x < 256 for x in msg):
        return bytes(msg).decode("utf-8", "replace")
    return msg if isinstance(msg, str) else ""


def _journal_events(journal, units):
    """[(time, cause, message)] of the trusted journal lines that name a loss; a new boot id between two entries is a
    reboot at the last entry of the old boot."""
    out, prev = [], None
    for ln in (journal or "").splitlines():
        try:
            e = json.loads(ln)
            ts = int(e["__REALTIME_TIMESTAMP"]) / 1e6
        except (ValueError, KeyError, TypeError):
            continue
        if not isinstance(e, dict):
            continue
        boot_id = str(e.get("_BOOT_ID") or "")
        if prev and boot_id and prev[1] and boot_id != prev[1]:
            out.append((prev[0], "reboot", "the journal's boot id changed"))
        prev = (ts, boot_id or (prev[1] if prev else ""))
        if not _trusted(e):
            continue
        msg = _text(e.get("MESSAGE"))
        cause = _cause(e, msg, units)
        if cause:
            out.append((ts, cause, msg))
    return out


def _cause(e, msg, units):
    """The loss a trusted journal entry names, or None. The entry's MESSAGE_ID decides first (the OOM kills, the system
    shutdown); a "Started ..." or "Stopped ..." line is none; the rest is the fixed message formats, anchored at the
    start, and a stopping target is read from the entry's UNIT or USER_UNIT field, never from its text."""
    mid, user, system = e.get("MESSAGE_ID"), e.get("USER_UNIT"), e.get("UNIT")
    if any(v is not None and not isinstance(v, str) for v in (mid, user, system)):
        return None  # a field sent twice reads as a list: never a loss
    if mid in _MID_OOM:
        return "oom"
    if mid == _MID_SHUTDOWN:
        return "reboot"
    if _NOISE.match(msg):
        return None
    if _OOM.match(msg):
        return "oom"
    if _REBOOT.match(msg):
        return "reboot"
    if _REACHED.match(msg):
        # the user manager can run a reboot.target of its own: only the system manager's UNIT names a reboot
        return _STOP_SYSTEM.get(system) if user is None else _STOP_ANY.get(user)
    hit = _SIGKILL.match(msg)
    field = user or system  # when systemd names the unit in a field too, the two must agree
    return "sigkill" if hit and hit.group(1) in units and field in (None, hit.group(1)) else None


def events(journal, dmesg, now=None, units=None):
    """[(time, cause, line)] oldest first for the lines that name a loss: an OOM kill, a shutdown, a SIGKILL of the
    session's own scope or a user-wide unit (`units`; this process's own units by default). Kernel log events older
    than LOOKBACK_S before `now` are dropped: dmesg holds the whole boot."""
    now = time.time() if now is None else now
    out = _journal_events(journal, _own_units() if units is None else set(units))
    for ln in (dmesg or "").splitlines():
        m = _ISO.match(ln.strip())
        if m and _OOM.match(m.group(10)) and now - _iso(m) <= LOOKBACK_S:
            out.append((float(_iso(m)), "oom", m.group(10)))
    return sorted(out)


def classify(journal, dmesg, boot_changed_at=None, now=None, units=None):
    """The latest loss as {cause, when, detail}, or None: the newest cluster of loss lines (CLUSTER_S apart at most), named
    by its first OOM kill, else its shutdown, else its logout, else its SIGKILL. A boot id that changed since the stamps
    (boot_changed_at, the newest old-boot stamp) is a reboot when the journal says nothing more specific."""
    evs = events(journal, dmesg, now, units)
    if evs:
        end = len(evs)
        start = end - 1
        while start > 0 and evs[start][0] - evs[start - 1][0] <= CLUSTER_S:
            start -= 1
        got = min(evs[start:end], key=lambda e: (_RANK[e[1]], e[0]))
        return {"cause": got[1], "when": got[0], "detail": _safe(got[2])}
    if boot_changed_at is not None:
        return {"cause": "reboot", "when": boot_changed_at, "detail": "the boot id changed since the lanes' last commands"}
    return None


CAUSE_WORDS = {"oom": "an out-of-memory kill", "reboot": "a reboot or shutdown of the machine",
               "logout": "a logout or the user manager stopping (not a kill)",
               "sigkill": "a SIGKILL of the session's processes (user-wide kill, not a reboot)"}


def _losses_path(p):
    return os.path.join(p.dir, "losses.json")


def _losses(p):
    try:
        with open(_losses_path(p), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    return [x for x in data if isinstance(x, dict) and isinstance(x.get("lanes"), dict)] if isinstance(data, list) else []


def held(p):
    """{task id: why} for each lane whose last command came before HOLD_AT or more recorded kills (an OOM or a SIGKILL: a
    reboot or a logout is nobody's command). The reason names them, its text plain and defanged."""
    seen = {}
    for loss in _losses(p):
        if loss.get("cause") in HOLDING:
            for tid, cmd in loss["lanes"].items():
                seen.setdefault(tid, []).append((loss.get("cause"), cmd))
    return {tid: f"its commands came right before {len(xs)} session losses ({'; '.join(f'{k}: {_safe(v, 60)}' for k, v in xs[-3:])}): "
                 f"suspect it before relaunching; sampo recover --release {_safe(tid, 40)} --why \"...\" lifts the hold"
            for tid, xs in seen.items() if len(xs) >= HOLD_AT}


def refuse_held(p, tid):
    """Raise the PolicyError naming the hold when the lane is held: every way back into a lane (recover, resume, the
    builder's brief) asks this first."""
    why = held(p).get(tid)
    if why:
        raise c.PolicyError(f"{tid} is held: {why}")


def release(p, tid):
    """Drop a lane from every recorded loss, so it is no longer held; whether anything was dropped."""
    data, hit = _losses(p), False
    for loss in data:
        hit = loss["lanes"].pop(tid, None) is not None or hit
    if hit:
        c.write_atomic(_losses_path(p), json.dumps(data, indent=1))
    return hit


def diagnose(p):
    """{cause, when, detail, journal, lanes, held}: what likely ended the session (read from the user journal and the
    kernel log, or 'unknown' with the reason they could not say), the open lanes' last command in the LOSS_WINDOW_S
    before it, and the lanes held. A loss is recorded once (the same cause within CLUSTER_S of one recorded is the same
    loss), so a second run adds nothing. Nothing raised here may stop a recovery."""
    stamps, now, at = last_cmds(p), boot(), time.time()
    jtext, jwhy = read_journal()
    dtext, dwhy = read_dmesg()
    old = [e["ts"] for e in stamps.values() if e.get("boot") and now and e["boot"] != now]
    units = _own_units() | {str(e["scope"]) for e in _read_stamps(p).values() if e.get("scope")}  # a lost session's scope too
    got = classify(jtext, dtext, max(old) if old else None, at, units)
    why = "; ".join(x for x in (f"journal: {jwhy}" if jwhy else "", f"dmesg: {dwhy}" if dwhy else "") if x)
    rep = {"cause": got["cause"] if got else "unknown", "when": got["when"] if got else None,
           "detail": got["detail"] if got else "", "journal": why, "lanes": {}, "held": {}}
    if got:
        near = {tid: {"cmd": e.get("cmd", ""), "ago": max(0, round(got["when"] - e["ts"]))} for tid, e in stamps.items()
                if -5 <= got["when"] - e["ts"] <= LOSS_WINDOW_S}
        rep["lanes"] = near
        data = _losses(p)  # one loss whatever the lines called it: an OOM kill ends in SIGKILLs, a shutdown in more
        if not any(abs((x.get("ts") or 0) - got["when"]) <= CLUSTER_S for x in data):
            data.append({"ts": got["when"], "cause": got["cause"],
                         "lanes": {t: v["cmd"] for t, v in near.items()}})
            c.write_atomic(_losses_path(p), json.dumps(data[-LOSSES_KEPT:], indent=1))
    else:  # no kill found, no time to measure from: each open lane's last command and its age, nothing recorded
        rep["lanes"] = {tid: {"cmd": e.get("cmd", ""), "ago": max(0, round(at - e["ts"]))} for tid, e in stamps.items()
                        if at - e["ts"] <= 600}
    rep["held"] = held(p)
    d = os.path.join(p.dir, "lastcmd")
    with contextlib.suppress(OSError):  # a stamp a week old belongs to no loss anyone is asking about
        for n in os.listdir(d):
            if time.time() - os.path.getmtime(os.path.join(d, n)) > STAMPS_KEPT_S:
                os.remove(os.path.join(d, n))
    return rep


def loss_lines(loss):
    """The report's lines for a diagnosis, the cause first."""
    if not loss or (loss["cause"] == "unknown" and not loss["lanes"] and not loss["held"]):
        return []  # nothing found and nothing to name: the report has no loss to speak of
    out = []
    if loss["cause"] == "unknown":
        out.append("likely cause: unknown (no kill, OOM or shutdown found in the user journal or kernel log"
                   + (f"; {loss['journal']}" if loss.get("journal") else "") + ")")
    else:
        t = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(loss["when"]))
        out.append(f"likely cause: {CAUSE_WORDS[loss['cause']]} at {t} ({loss['detail']})"
                   + (f"; {loss['journal']}" if loss.get("journal") else ""))
    for tid, v in sorted(loss["lanes"].items()):
        out.append(f"  {tid} last ran, {v['ago']} s {'before the loss' if loss['cause'] != 'unknown' else 'ago'}: {v['cmd']}")
    for tid, why in sorted(loss["held"].items()):
        out.append(f"HELD {tid}: {why}")
    return out


def _hourly_path(p):
    return os.path.join(p.dir, "hourly-recovery.json")


def _hourly_record(p, now):
    try:
        with open(_hourly_path(p)) as f:
            row = json.load(f)
    except FileNotFoundError:
        return None
    if not isinstance(row, dict) or not row.get("boot"):
        raise ValueError("unreadable hourly recovery record")
    return row if row["boot"] == now or not row.get("pid") else None


def _restart_allowed(p):
    meta = c.read_meta(p)
    return (not p.lane and meta.get("drive") is True
            and not meta.get("paused") and not meta.get("sensitive")
            and not os.environ.get("FOREMAN_NO_BACKGROUND") and not os.environ.get("SAMPO_NO_BACKGROUND")
            and not c.panicked())


def _train_job(p, e):
    # A journal entry is data, not authority to start a different command or carry approval past a reboot.
    args = e["argv"]
    if (e["kind"] not in ("land", "train") or e.get("project") != p.slug
            or e.get("cwd") != p.root or args[:2] != ["lane", e["kind"]]):
        return False
    tail = args[2:]
    if tail in ([], ["--keep"]):
        return True
    return (len(tail) == 2 and tail[0] == "--first" and isinstance(tail[1], str)
            and re.fullmatch(r"T-[0-9]{1,12}(?:,T-[0-9]{1,12})*", tail[1]) is not None)


def tick(p):
    """T-6008: one journalled land or train per boot, under the same lock as manual recovery."""
    from sampo import lanes, train
    now = boot()
    if not now or not _restart_allowed(p):
        return None
    with c.lock(os.path.join(p.dir, "restart"), timeout=0):
        if _hourly_record(p, now):
            return None
        job = next((e for e in interrupted(p) if e["kind"] in ("land", "train")), None)
        if not job or job.get("hourly_eligible") is not True or not _train_job(p, job):
            return None
        # The damage check can take time. Defer before it and recheck before
        # spending this boot's single attempt or consuming any journal entry.
        if train.landing(p) or lanes.automatic_start_hold(p) or damaged(p):
            return None
        if not _restart_allowed(p) or train.landing(p) or lanes.automatic_start_hold(p):
            return None
        # Record intent before spawn. A power cut between spawn and receipt must never double-launch.
        path = _hourly_path(p)
        row = {"boot": now, "kind": job["kind"], "command": _job_command(job), "at": c.now(), "pid": None}
        c.write_atomic(path, json.dumps(row))
        try:
            pid = spawn(p, dict(job, hourly=True))
        except OSError:
            os.unlink(path)
            raise
        if pid is None:
            os.unlink(path)
            return None
        row["pid"] = pid
        c.write_atomic(path, json.dumps(row))
        for entry in entries(p):  # older entries sharing this lock are superseded, other jobs stay for the operator
            if (entry.get("hourly_eligible") is True and entry.get("boot") not in (now, "", None)
                    and _train_job(p, entry)):
                with contextlib.suppress(FileNotFoundError):
                    os.unlink(entry["file"])
        return row


def _restart_jobs(p, rep):
    now, kept = boot(), set()
    hourly = _hourly_record(p, now)
    if hourly:
        rep["hourly"] = hourly
    for e in interrupted(p):
        if hourly and e["kind"] in ("train", "land"):
            rep["left"].append("hourly recovery already attempted a launch, check the train and its log")
            continue
        command, log = _job_command(e), os.path.basename(_job_log(p, e))
        print(f"restarting {e['kind']}: {command}", file=sys.stderr, flush=True)
        try:
            pid = spawn(p, e)
        except OSError as exc:
            pid, why = None, f"could not open {log} or start the job ({type(exc).__name__})"
        else:
            why = "background starts are off (FOREMAN_NO_BACKGROUND or paused)"
        if pid is None:  # the next recovery can retry this job independently
            kept.add((e["kind"], tuple(e["argv"]), e.get("cwd")))
            rep["left"].append(f"{e['kind']}: {why}: {command}")
            continue
        rep["restarted"].append(f"{e['kind']} (pid {pid}, log {log}): {command}")
    for e in entries(p):  # every old-boot entry (a duplicate of a restarted job too) goes, except the ones left
        if hourly and e["kind"] in ("train", "land"):
            continue  # retain any untagged or ambiguous records for inspection
        if now and e.get("boot") not in (now, "", None) and (e["kind"], tuple(e["argv"]), e.get("cwd")) not in kept:
            with contextlib.suppress(OSError):
                os.remove(e["file"])


def _index_open(path, st, procs):
    """A Git process may hold the inode by another name or from outside the checkout.
    Check its descriptors and our own. Unrelated desktop processes can be private."""
    from sampo import lanes
    if not os.path.isdir(os.path.join(lanes.PROC, "self")):
        owners = lanes._tool(["lsof", "-t", "--", path], ok=(0, 1))
        return None if owners is None else bool(owners.strip())
    try:
        for pid in {os.getpid(), *(p for p, _, _ in procs)}:
            try:
                with os.scandir(os.path.join(lanes.PROC, str(pid), "fd")) as fds:
                    for fd in fds:
                        try:
                            if os.path.samestat(st, fd.stat()):
                                return True
                        except (FileNotFoundError, ProcessLookupError):
                            continue  # closed since listing
            except (FileNotFoundError, ProcessLookupError):
                continue  # process exited
    except OSError:
        return None
    return False


def _clear_old_index(path, observed, rep):
    """Both boot cleanup paths require an old, unchanged lock with no known or uncertain Git holder."""
    from sampo import lanes
    tree, st = observed[path]
    procs = lanes._git_procs()
    if (not stat.S_ISREG(st.st_mode) or procs is None
            or lanes.git_pids([os.path.dirname(path), tree], procs=procs) != []
            or _index_open(path, st, procs) is not False):
        rep["left"].append(f"kept {path} because a holder could not be ruled out")
        return False
    rows = lanes.remove_stale([{"path": path, "state": "stale", "mtime_ns": st.st_mtime_ns,
                                "_seen": lanes._lock_identity(st)}])
    if not rows:  # the original lock disappeared independently
        return True
    if rows[0]["state"] != "removed":
        rep["left"].append(f"kept {path} because it changed or removal failed")
        return False
    rep["locks"].append(path)
    return True


def recover(p):
    """Bring back what the reboot interrupted; the report as {restarted, left, merges, locks, leases, snapshots,
    relaunch, fsync, loss}. Idempotent: a second run finds nothing to do. A repo git finds broken holds every restart.
    The loss (T-5903) is diagnosed first, before any job or lane is relaunched."""
    from sampo import bus, py
    try:
        loss = diagnose(p)
    except Exception as e:  # a diagnosis that fails says so and never costs the recovery
        loss = {"cause": "unknown", "when": None, "detail": "", "journal": f"the diagnosis failed ({type(e).__name__})",
                "lanes": {}, "held": {}}
    rep = {"restarted": [], "left": [], "merges": [], "reverts": [], "locks": [], "leases": 0, "snapshots": [], "relaunch": [],
           "fsync": py.ensure_fsync(c.foreman_home()), "loss": loss}  # T-4074: T-3727's setting, for installs that never rerun setup
    bad = damaged(p)
    if bad:  # the jobs stay listed: the run after the repair restarts them
        rep["damaged"] = True  # T-6387 review: cmd_recover applies no lane either (no removal, no relaunch)
        rep["left"].append(f"nothing restarted: the repo is damaged (git fsck: {bad}); move the missing or empty objects aside, "
                           f"rebuild the commits they held, then run sampo recover again")
        return rep
    from sampo import budget
    try:
        if count := budget.recover_agents():  # all projects draw from the same spend ledger
            rep["remote_charges"] = count
    except budget.BudgetError as e:
        rep["left"].append(str(e))
    except (OSError, c.LockTimeout) as e:
        rep["left"].append(f"remote agent charges await settlement ({type(e).__name__}). Paid starts recheck them.")
    with c.lock(os.path.join(p.dir, "restart")):
        _restart_jobs(p, rep)
    unreadable, own, observed = [], {}, {}
    merges, locks = stale_git(p, unreadable=unreadable, observed=observed)
    for t in merges:
        if sampos_merge(p, t):
            try:
                own[t] = _gitpaths(t, "index.lock")[0]
            except (OSError, subprocess.SubprocessError):
                unreadable.append(t)  # the registration disappeared after the scan
    rep["left"].extend(f"unreadable worktree {t}, check its Git registration" for t in unreadable)
    for lk in locks:  # git merge --abort needs the index: the other stale locks go first
        if lk in own.values():
            continue
        _clear_old_index(lk, observed, rep)
    for t in merges:
        if t in unreadable:
            continue
        if t not in own:
            rep["left"].append(f"merge in {t} from before the reboot: not Sampo's, finish or abort it by hand")
            continue
        r = _git(t, "merge", "--abort")
        # T-14601: a failed abort with an old-boot lock: clear the lock and retry once (git's message is not parsed,
        # so the lock is not proven to be what blocked it)
        if r.returncode != 0 and own[t] in observed and _clear_old_index(own[t], observed, rep):
            r = _git(t, "merge", "--abort")
        if r.returncode == 0:
            rep["merges"].append(t)
        else:  # T-14601: say why git refused and whether the merge is still there, so the person knows what to do
            rep["left"].append(f"merge in {t}: git merge --abort failed ({_first_line(r.stderr)}); "
                               f"{_merge_head_state(t)}; resolve it by hand")
    from sampo import lanes
    for t in stuck_reverts(p):  # T-7750: any boot: a revert Sampo left half done holds every verb importing main's code
        sha = lanes.stuck_revert(p, t)
        if sha and lanes._pm_unstick(p, t, sha):
            rep["reverts"].append(t)
        elif sha:
            rep["left"].append(f"revert of {sha[:12]} in {t}: still unmerged paths after undoing it; resolve by hand")
    with c.lock(bus._dir()):  # old-boot leases
        stale = set(old_leases(p))
        if stale:
            path = os.path.join(bus._dir(), "leases.json")
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            c.write_atomic(path, json.dumps({k: v for k, v in data.items() if k not in stale}, indent=1))
            rep["leases"] = len(stale)
    for tid, path in dead_dirty_lanes(p).items():
        try:  # refs only: the branch stays put (a WIP commit would make the lane look finished) and the files stay
            if c.worktree_tree(path) in _git(path, "for-each-ref", "--format=%(tree)", c.SNAPSHOTS).stdout.split():
                continue  # this exact tree is already saved: a second run changes nothing
            if c.snapshot(path, f"restart: {tid}"):
                rep["snapshots"].append(tid)
        except (RuntimeError, OSError, subprocess.SubprocessError):
            rep["left"].append(f"{tid}: its snapshot failed; the lane {path} keeps its files")
    from sampo import lanes
    rep["relaunch"] = [t for t in lanes.stopped(p) if t not in loss["held"]]  # a held lane is not offered again
    if not rep["left"]:
        now = boot()
        if now:
            c.write_atomic(os.path.join(p.dir, "recovered-boot"), now)
        with contextlib.suppress(OSError):
            os.remove(_mark(p))
    return rep


# ---------------------------------------------------------------- T-9679: done tasks whose kept branch never reached trunk
# A removal keeps a done task's foreman/T-N branch when its work was not merged, and a lost land can leave that work
# only there. The sweep reads each such branch against trunk: noop (its work is in trunk: the branch is deleted), adds (a
# clean merge: re-attached as its lane, queued for the land) or conflict (re-attached too, and named for a resolver). A
# task whose lane folder is still on disk is left alone: its branch is checked out there, and a second worktree would fail.
NOOP, ADDS, CONFLICT, LEFT, UNREADABLE, OTHER = "noop", "adds", "conflict", "left", "unreadable", "other"
LEFT_WORK = "left_work"  # T-13909: a lane still on disk that holds commits trunk lacks (sweep_done sets it back)


def _kept_tip(p, main, b):
    """(branch, tip) of the first kept branch of done task b that exists, or (None, None) when it keeps none. A corrupt
    ref comes back as (branch, "") so the caller names it: a 0-byte ref is not an absent branch (review, T-9679). A ref
    that is well formed but names a commit git does not have comes back as (branch, None) (T-14082: its own wording)."""
    from sampo import lanes
    for name in lanes._kept_branches(b):
        state = lanes._ref_state(main, name)
        if state == "ok":  # refs/heads/: a tag of the same name must not shadow the branch
            tip = lanes._git(main, "rev-parse", "--verify", "-q", f"refs/heads/{name}^{{commit}}").stdout.strip()
            return name, tip or None
        if state == "corrupt":
            return name, ""
    return None, None


def _classify(main, tip):
    """NOOP when trunk holds the tip's work, ADDS for a clean merge into trunk, CONFLICT for one that stops, else UNREADABLE
    (git could not say: the task is left for a later sweep, never guessed)."""
    from sampo import lanes
    if not lanes._unmerged_tip(main, tip):
        return NOOP
    r = lanes._git(main, "merge-tree", "--write-tree", lanes._trunk(main), tip)
    # a conflict prints the merged tree: git's 1 with nothing printed is a merge it could not make
    return ADDS if r.returncode == 0 else CONFLICT if r.returncode == 1 and r.stdout.strip() else UNREADABLE


def _binding(b):
    return b.path, c.brief_revision(b.path), b.status, b.meta.get("lane"), b.meta.get("lane_branch"), b.meta.get("kept_branch")


def done_unlanded(p, main, briefs=None, *, observed=None):
    """T-9679: [{id, kind, branch, text}] for each done task whose kept branch exists, classified against trunk. A task
    with no kept branch, or one that is not done, is not listed. A damaged brief has unknown status or ownership and
    gets an unreadable row with no branch. Read only: sweep_done acts on the rows."""
    from sampo import lanes
    rows = []
    if briefs is None:
        errors = []
        briefs = c.load_briefs(p, errors=errors)
        # T-12324: an unreadable brief proves neither its status nor ownership of a kept branch.
        for path, _ in errors:
            if m := c._BRIEF_FILE.match(os.path.basename(path)):
                rows.append({"id": m[1], "kind": UNREADABLE, "branch": None,
                             "text": f"{m[1]}: unreadable brief, branch ownership unknown: left alone"})
    for b in briefs:
        if b.status != "done":
            continue
        if b.path and (m := c._BRIEF_FILE.match(os.path.basename(b.path))) and b.id != m[1]:
            rows.append({"id": m[1], "kind": UNREADABLE, "branch": None,
                         "text": f"{m[1]}: mismatched brief ID, branch ownership unknown: left alone"})
            continue
        try:
            branch, tip = _kept_tip(p, main, b)
            if branch is None:
                continue
            if tip is None:  # T-14082: the ref is fine and its commit object is not in this repository
                rows.append({"id": b.id, "kind": UNREADABLE, "branch": branch,
                             "text": f"{b.id}: branch {branch}'s commit object is missing: left alone"})
                continue
            if not tip:  # review (T-9679): a corrupt ref is named, never skipped as if the task kept no branch
                rows.append({"id": b.id, "kind": UNREADABLE, "branch": branch,
                             "text": f"{b.id}: branch {branch} is corrupt (its ref file is empty or unreadable): left alone"})
                continue
            if observed is not None:  # T-14390. Capture before the potentially long merge classification.
                observed[b.id] = (_binding(b), tip)
            lane = str(b.meta.get("lane") or "")
            if branch != f"foreman/{b.id}":  # a binding names another task's or a non-task branch: never this task's
                kind = OTHER
            elif lane and os.path.isdir(lane):  # T-13909: its HEAD or kept branch holds work trunk lacks: not left alone
                # (a folder that is no worktree can't take the task back: it is left, and named)
                kind = LEFT_WORK if os.path.exists(os.path.join(lane, ".git")) and lanes._landable_work(main, b, lane) else LEFT
            else:
                kind = _classify(main, tip)
        except (c.PolicyError, OSError, ValueError) as e:  # a branch ref that cannot be read is named, never guessed
            rows.append({"id": b.id, "kind": UNREADABLE, "branch": None, "text": f"{b.id}: branch not read ({e})"})
            continue
        text = {NOOP: f"{b.id}: no-op: its work is in {lanes._trunk(main)}; branch {branch} is deleted if ancestry is confirmed",
                ADDS: f"{b.id}: adds work trunk lacks: branch {branch} re-attached as a lane, queued for the land",
                CONFLICT: f"{b.id}: conflicts with trunk: branch {branch} re-attached as a lane; a resolver is needed there",
                LEFT: f"{b.id}: lane {lane} is still on disk: branch {branch} left alone",
                LEFT_WORK: f"{b.id}: lane {lane} holds work trunk lacks: set back to verifying in that lane",
                OTHER: f"{b.id}: its binding names branch {branch}, not this task's own branch: left alone",
                UNREADABLE: f"{b.id}: git could not read branch {branch}: left alone"}[kind]
        rows.append({"id": b.id, "kind": kind, "branch": branch, "text": text})
    return rows


def _drop_noop(p, main, row, expected, trunk):
    """Return a reason for retaining the branch, or an empty string after a safe delete.
    A matching tree alone does not justify throwing away the only copy of the commits."""
    from sampo import lanes
    binding, tip = expected
    branch = row["branch"]
    try:
        with c.lock(p.dir, timeout=0):
            try:
                b = c.find_brief(p, row["id"])
            except (c.CorruptState, UnicodeError, OSError):
                return "unreadable brief"
            if b is None or b.id != row["id"] or binding[1] is None or _binding(b) != binding:
                return "task changed since classification"
            ref = lanes._git(main, "rev-parse", "--verify", "-q", f"refs/heads/{branch}", fresh=True, timeout=2)
            if ref.returncode or ref.stdout.strip() != tip:
                return "branch changed since classification"
            rc = lanes._git(main, "merge-base", "--is-ancestor", tip, f"refs/heads/{trunk}", fresh=True, timeout=2).returncode
            if rc == 1:
                return "branch tip is outside trunk ancestry"
            if rc != 0:
                return "commit ancestry on trunk is unproven"
            # Keep Git's own checked-out branch and unmerged commit protections.
            got = lanes._git(main, "branch", "-d", "--", branch, timeout=2)
            return (got.stderr.strip()[:200] or "git refused deletion") if got.returncode else ""
    except c.LockTimeout:
        return "task lock busy"


def sweep_done(p, main, apply=True):
    """T-9679: the done_unlanded rows, acted on when apply: a no-op branch is deleted; an adds or conflict branch gets its
    lane again (the task is set to verifying, so the land takes it). apply=False changes nothing and says what it would do."""
    from sampo import cli, lanes
    if apply and c.caller_is_builder(p):  # the sweep moves trunk's branches and task states: never from a lane
        raise c.PolicyError("recover --done changes trunk's branches and task states: a builder's lane can't run it "
                            "(--dry reads only)")
    observed = {}
    rows = done_unlanded(p, main, observed=observed if apply else None)
    if not apply:
        return [dict(r, text=r["text"].replace(" is deleted", " would be deleted")
                     .replace(" re-attached", " would be re-attached")
                     .replace(": set back to verifying", ": would be set back to verifying")) for r in rows]
    # Only attach from the trunk checkout. Recovery never resets the kept branch.
    trunk = lanes._trunk(main)
    head = lanes._git(main, "rev-parse", "--verify", "-q", "HEAD^{commit}").stdout.strip()
    on_trunk = bool(head) and head == lanes._git(main, "rev-parse", "--verify", "-q", f"refs/heads/{trunk}^{{commit}}").stdout.strip()
    for r in rows:
        if r["kind"] == NOOP:
            reason = _drop_noop(p, main, r, observed[r["id"]], trunk)
            if reason:
                r["text"] = f"{r['id']}: branch {r['branch']} left alone: {reason}"
                r["kind"] = UNREADABLE
            else:
                r["text"] = r["text"].removesuffix(" if ancestry is confirmed")
        elif r["kind"] == LEFT_WORK:  # T-13909: the lane stays; the land takes its commits from it
            binding = observed[r["id"]][0]
            lane = binding[3]  # _binding: (path, revision, status, lane, lane_branch, kept_branch)
            try:
                if c.find_brief(p, r["id"]) is None:
                    raise FileNotFoundError(r["id"])
            except (c.CorruptState, UnicodeError, OSError):
                r["text"], r["kind"] = f"{r['id']}: unreadable brief: lane {lane} left alone", UNREADABLE
                continue
            moved = []

            def back(x):  # under the brief's lock: a brief that changed since the read keeps its own state
                if x.id != r["id"] or _binding(x) != binding:
                    moved.append(True)
                    return
                x.meta["status"] = "verifying"
                x.append_log(f"T-13909 sweep: done with unlanded work in lane {lane}; set back to verifying in it")
            try:
                c.change_brief(p, r["id"], back, by="recover")
            except (c.LockTimeout, c.CorruptState, UnicodeError, OSError) as e:
                r["text"], r["kind"] = f"{r['id']}: could not be set back ({e}): lane {lane} left alone", UNREADABLE
                continue
            if moved:
                r["text"], r["kind"] = f"{r['id']}: changed since the sweep read it: lane {lane} left alone", UNREADABLE
        elif r["kind"] in (ADDS, CONFLICT):
            if not on_trunk:
                r["text"], r["kind"] = f"{r['id']}: main checkout is not on {trunk}: branch {r['branch']} left alone", UNREADABLE
                continue
            try:
                b = c.find_brief(p, r["id"])
            except (c.CorruptState, UnicodeError, OSError):
                r["text"], r["kind"] = f"{r['id']}: unreadable brief: branch {r['branch']} left alone", UNREADABLE
                continue
            if b is None:  # the brief went away after the rows were read: named, never crashed on
                r["text"], r["kind"] = f"{r['id']}: its brief is gone: branch {r['branch']} left alone", UNREADABLE
                continue

            if b.id != r["id"]:
                r["text"], r["kind"] = f"{r['id']}: brief ID changed: branch {r['branch']} left alone", UNREADABLE
                continue
            binding, tip = observed[r["id"]]

            def reattach(x, path):
                # Also check before creating a worktree. A reopen and another close
                # can leave every visible field unchanged while replacing the brief.
                if x.id != r["id"] or binding[1] is None or _binding(x) != binding:
                    return False
                ref = f"refs/heads/{r['branch']}^{{commit}}"
                current = lanes._git(main, "rev-parse", "--verify", "-q", ref, fresh=True, timeout=2)
                if current.returncode or current.stdout.strip() != tip:
                    return False
                if path is None:
                    return True
                x.meta["status"] = "verifying"
                x.append_log(f"T-9679 sweep: done with its branch {r['branch']} off trunk; re-attached at {path}"
                             + ("; conflicts with trunk: a resolver merges it there" if r["kind"] == CONFLICT else ""))
                return True

            try:
                path, _ = lanes._new_lane(p, b, main, r["branch"], reattach=reattach)
            except (c.CorruptState, UnicodeError):
                # The locked re-read can fail after setup. Never remove a checkout that may contain new work.
                r["text"] = f"{r['id']}: unreadable state during setup: inspect the checkout of {r['branch']} before retrying"
                r["kind"] = UNREADABLE
                continue
            except (c.PolicyError, cli.UsageError) as e:
                r["text"], r["kind"] = f"{r['id']}: branch {r['branch']} could not be re-attached: {e}", UNREADABLE
                continue
            c.log_event(p, "lane_reattach", task=r["id"], data={"branch": r["branch"], "path": path})
            r["text"] = r["text"].replace(" re-attached as a lane", f" re-attached at {path}")
    return rows


def pilot_split(p, briefs, left, causes):
    """T-15594: (pilots, yours, unhanded, relaunch) out of the lanes `left` to offer. A no_report stop is the lane pilot's only
    once its return is stamped (lanes._builder_returned) and the pilot takes it (_pilot_takes_return); with the pilot off, in
    lead mode or once it gave the lane up, the return is the lead's to review. A stopped builder with no return stamp is named
    apart, neither left to the pilot nor offered as a relaunch (`lane recover --all` launches nothing for a no_report lane)."""
    from sampo import lanes
    by = {b.id: b for b in briefs}
    no_rep = [t for t in left if causes.get(t, ("",))[0] == "no_report"]
    back = [t for t in no_rep if t in by and lanes._builder_returned(by[t])]
    pilots = [t for t in back if lanes._pilot_takes_return(p, by[t])]
    return pilots, [t for t in back if t not in pilots], [t for t in no_rep if t not in back], [t for t in left if t not in no_rep]


def cmd_recover(args):
    from sampo import cli
    if getattr(args, "dry", False) and not getattr(args, "done", False):  # review (T-9679): --dry is --done's, never a live recover
        raise cli.UsageError("--dry goes with --done: it says what the sweep would do; alone it would run the recovery")
    p = cli.resolve(args)
    if getattr(args, "done", False):  # T-9679: the done tasks whose kept branch trunk lacks, classified and re-attached
        rows = sweep_done(p, _main_tree(p), apply=not getattr(args, "dry", False))
        return cli.out(args, {"done": rows}, "\n".join(r["text"] for r in rows)
                       or "no done task keeps a branch that trunk lacks")
    tid = getattr(args, "release", None)
    if tid:  # T-5903: the lead has read the lane's command and lifts its hold, and says why
        why = (getattr(args, "why", None) or "").strip()
        # like --unverified: a builder can't judge its own lane (and -p SLUG names the main project: ask the caller's folder)
        if c.caller_is_builder(p):
            raise c.PolicyError("--release is for the main thread: a builder can't lift its own lane's hold")
        if not why:
            raise c.PolicyError("--release needs --why \"what you read in its commands and what you changed\"")
        got = release(p, tid)
        if got:
            c.log_event(p, "loss_released", task=tid, data={"why": why[:500]})
        return cli.out(args, {"released": got, "id": tid},
                       f"{tid}: hold lifted" if got else f"{tid}: not held (no recorded loss names it)")
    rep = recover(p)
    todo = any(rep.get(k) for k in ("restarted", "merges", "reverts", "locks", "leases", "snapshots", "fsync"))
    lines = loss_lines(rep.get("loss"))
    if rep.get("remote_charges"):
        lines.append(f"settled {rep['remote_charges']} interrupted remote agent receipt(s)")
    if (hourly := rep.get("hourly")) and hourly.get("pid"):
        lines.append(f"hourly recovery started {hourly['command']} (pid {hourly['pid']}) at {hourly['at']}")
    lines += [f"restarted {x}" for x in rep["restarted"]] + [f"aborted the half-done merge in {t}" for t in rep["merges"]]
    lines += [f"undid the stuck revert in {t} (its other changes kept; a snapshot ref first)" for t in rep.get("reverts", [])]
    lines += ["set core.fsync on Sampo's repo, so a crash can't leave its git objects empty"] * bool(rep["fsync"])
    lines += [f"removed {len(rep['locks'])} stale index.lock file(s)"] * bool(rep["locks"])
    lines += [f"dropped {rep['leases']} lease(s) of the old boot"] * bool(rep["leases"])
    lines += [f"snapshot of {t}'s lane files saved (refs/foreman/snapshots; the files stay for the relaunch)" for t in rep["snapshots"]]
    lines += [f"left: {x}" for x in rep["left"]]
    # T-6387: the lanes this finishes itself, one line each: merged ones removed, committed ones to the pilot, stopped
    # builders relaunched headless (or held, with the reason)
    from sampo import lanes
    main = _main_tree(p)
    acts = [] if rep.get("damaged") else lanes.recover_apply(p, main)  # T-6387 review: a damaged repo relaunches nothing
    done = dict(acts)
    lines += [f"{t}: {what}" for t, what in acts]
    left = [t for t in rep["relaunch"] if t not in done]
    # T-15447: stopped() counts a returned builder, but one that committed and sent no report is the lane pilot's:
    # `lane recover --all` launches nothing for it, so it is named apart, never offered as a relaunch
    causes = lanes.stop_causes(p, fresh=True) if left and not rep.get("damaged") else {}
    briefs = c.load_briefs(p) if causes else []
    asked = [b.id for b in briefs if b.id in left and causes.get(b.id, ("",))[0] == "no_report" and lanes._asked_here(p, b)]
    if asked:  # T-15594: no review of that tip is to come, and a merge of it would be refused
        lines.append(f"lanes with no commit since the lane pilot asked for changes, they need a fix: {', '.join(asked)} "
                     f"(sampo lane fixes {asked[0]})")
    pilots, yours, unhanded, left = pilot_split(p, briefs, [t for t in left if t not in asked], causes)
    if pilots:
        lines.append(f"builders that returned, left to the lane pilot: {', '.join(pilots)} (sampo lane list)")
    if yours:
        lines.append(f"builders that returned with a commit and no report, and no lane pilot takes them: {', '.join(yours)} "
                     f"(review the branch, then sampo lane merge {yours[0]})")
    # a stop with a commit and no return stamp is nobody's yet. `lane recover` skips it, with --all too; only this verb hands it
    # over (lanes.recover_apply), and the run that says so here did not: another one was applying, or a builder called it
    if unhanded:
        lines.append(f"builders that stopped with a commit and no report, not yet handed over: {', '.join(unhanded)} "
                     "(sampo recover, from the main checkout, hands them over)")
    if left:
        lines.append(f"builders to relaunch: {', '.join(left)} (sampo lane recover --all)")
    todo = todo or bool(acts)
    rep = dict(rep, lanes=[{"id": t, "did": what} for t, what in acts])
    return cli.out(args, rep, "\n".join(lines) if lines else
                   ("Recovered." if todo else "Nothing to recover: no reboot interrupted anything."))
