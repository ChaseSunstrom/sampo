"""T-3330: focus takes a task's fleet claim (sampo.claims); the edit hook reads a local cache of the last claim state and
refuses once another machine holds it. The cache is fleet-claims.json in the project's state folder:
{task: {by: the holder's claim body or null, session: ours, checked: epoch}}. Only focus, release and refresh() touch
the network; the hook never does: it reads the file and, when an entry is over 15 minutes old (or was written as
unknown, checked 0), starts refresh() detached. Fleet is opt-in: FOREMAN_CLAIMS_REMOTE names the remote (an origin alone
never turns it on), and it stays off for a sensitive project or under FOREMAN_NO_NET."""
import json
import os
import re
import subprocess
import sys
import time

try:
    import fcntl
except ImportError:  # Windows: no flock, so the cache's read-modify-writes are unlocked, as they were
    fcntl = None

from sampo import claims, core as c

SAFE = re.compile(r"[^A-Za-z0-9._:+-]")  # what a remote claim's field may show the model: no spaces, no sentences


def on(p):
    return bool(os.environ.get("FOREMAN_CLAIMS_REMOTE")) and not os.environ.get("FOREMAN_NO_NET") \
        and not c.read_meta(p).get("sensitive")


def _path(p):
    return os.path.join(p.dir, "fleet-claims.json")


def _read(p):
    try:
        with open(_path(p), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _update(p, fn):
    """fn(d) edits the cache dict under its own flock (focus, the hook and a detached refresh all write it), then the
    dict is written back atomically. Raises OSError when the folder can't be written."""
    with open(os.path.join(p.dir, "fleet-claims.lock"), "a+", opener=c.lock_opener) as lk:
        if fcntl:
            fcntl.flock(lk, fcntl.LOCK_EX)
        d = _read(p)
        out = fn(d)
        c.write_atomic(_path(p), json.dumps(d))
    return out


def _write(p, tid, by, now, session=None):
    """True when the entry landed. A cache: a failed write only loses the early refusal."""
    def put(d):
        prev = d.get(tid)
        s = session if session is not None else (prev.get("session") if isinstance(prev, dict) else None)
        d[tid] = {"by": by, "checked": now, "session": s}
    try:
        _update(p, put)
        return True
    except OSError:
        return False


def _unknown(p, tid, session=None):
    """Focus could not take the claim (offline, drift, an error): the entry says the state is unknown (checked 0), so
    the edit hook starts a refresh on its next edit instead of waiting out the ten minutes."""
    _write(p, tid, None, 0, session)


def _clean(v, n):
    """A remote claim's field, as text the model reads: only letters, digits and . _ : + -, at most n of them."""
    return SAFE.sub("", str(v if v is not None else ""))[:n]


def message(tid, by):
    name = _clean(by.get("name"), 40)
    who = f"machine {name}" if name else (
        f"machine {_clean(by.get('machine'), 8) or 'another'} (unnamed; its owner can name it with fm machine --name NAME)")
    return (f"{tid} is claimed by {who} until {_clean(by.get('until'), 20)} (fleet claim); take another task, "
            f"or wait for its lease to lapse.")


def take(p, tid, remote=None, now=None):
    """Focus's call: (refusal or None, note or None). Never raises: a broken claims layer must not stop a focus."""
    if not (remote or on(p)):
        return None, None
    now = time.time() if now is None else now
    cl = None
    try:
        cl = claims.Claims(p.root, remote=remote)
        r = cl.take(tid, now=now, same_machine=True)
        if r.get("result") == "lost":  # the race was lost: look once more (the winner may be us, or held)
            r = cl.take(tid, now=now, same_machine=True)
    except Exception:
        _unknown(p, tid, cl.session if cl else None)
        return None, None
    res = r.get("result")
    if res == "held":
        by = r.get("by") or {}
        _write(p, tid, by, now, cl.session)  # claims.take says held only for a live claim
        return message(tid, by), None
    if res == "taken":
        _write(p, tid, None, now, cl.session)
        return None, None
    if res == "lost":
        return f"{tid}: another machine won the claim race just now; run sampo focus {tid} again.", None
    if res == "refused":  # T-14052: a shallow clone takes no claim (its root commit can differ from the other clones')
        return f"{tid}: this is a shallow clone, which takes no fleet claim; fetch the full history to claim it.", None
    _unknown(p, tid, cl.session)
    if res == "offline":
        return None, "claims remote unreachable: focusing without a fleet claim"
    return None, f"fleet claim not taken ({res}): focusing anyway"


def refresh(p, tid, remote=None, now=None):
    """Renew (or find lost) this task's claim and rewrite the cache. Offline leaves the cache as it was. Uses the
    session the claim was taken with (this process, started detached, has no session env)."""
    if remote is None and not on(p):  # sensitive or no-net since the claim was cached: nothing leaves this machine
        return None
    now = time.time() if now is None else now
    e = _read(p).get(tid)
    session = e.get("session") if isinstance(e, dict) else None
    try:
        cl = claims.Claims(p.root, remote=remote, session=session)
        r = cl.take(tid, now=now)
    except Exception:
        return None
    if r.get("result") == "taken":
        _write(p, tid, None, now, cl.session)
    elif r.get("result") == "held":
        _write(p, tid, r.get("by") or {}, now, cl.session)
    return r.get("result")


def release(p, tid):
    """A task that stops being worked (done, blocked, dropped, deferred) frees its claim. Only if fleet took one."""
    try:
        e = _read(p).get(tid)
        if not isinstance(e, dict):
            return
        if not e.get("by") and on(p):
            if claims.Claims(p.root, session=e.get("session")).release(tid).get("result") == "offline":
                return  # kept: the next release retries
        _update(p, lambda d: d.pop(tid, None))
    except Exception:
        pass


def refusal(p, tid, now=None):
    """The hook's call: a message when the cached state says another machine holds tid, else None. No network;
    an entry over 15 minutes old (or unknown) starts a detached refresh (stamped first, so one per interval). An
    entry that is missing says nothing: focus is the only taker, and a refresh without its session would take the
    claim under a session no focus owns."""
    now = time.time() if now is None else now
    e = _read(p).get(tid)
    if not isinstance(e, dict):
        return None
    if not on(p):  # sensitive or no-net since it was cached: no refresh. Decision (T-3330): a live hold cached while fleet
        # was on still refuses until its lease lapses, since the remote is the only other source of truth; with fleet
        # never on, nothing is cached and nothing changes.
        by = e.get("by")
        if isinstance(by, dict) and by and not claims.expired(by, now):
            return message(tid, by)
        try:  # the stale entry goes
            _update(p, lambda d: d.pop(tid, None))
        except OSError:
            pass
        return None
    by = e.get("by")
    try:
        checked = float(e.get("checked") or 0)
    except (TypeError, ValueError):
        checked = 0.0
    # the stamp must land first: unwritable, it would start a refresh on every edit
    if not 0 <= now - checked < claims.TTL // 2 and not os.environ.get("FOREMAN_NO_BACKGROUND") \
            and _write(p, tid, by, now):  # a stamp in the future (the clock stepped back) refreshes too, not never
        lib = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        code = ("import sys; sys.path.insert(0, sys.argv[1]); from sampo import fleet, core as c; "
                "fleet.refresh(c.find_project(sys.argv[2]), sys.argv[3])")
        try:  # -I: no cwd or PYTHON* env on sys.path, so a planted json.py in the session's repo never loads
            subprocess.Popen([sys.executable, "-I", "-c", code, lib, p.root, tid], cwd=os.sep, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError:
            pass
    if isinstance(by, dict) and by and not claims.expired(by, now):
        return message(tid, by)
    return None
