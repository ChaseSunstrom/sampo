"""T-11931: a session whose last turn ended in an API error (a timeout, a refused connection, an overload) sits idle with
drive on. The Stop hook never runs for that stop, so nothing wakes it. sweep() reads each of the project's sessions'
transcript tail and, when the last turn is a transient API error that is older than BACKOFF_S and the file has been
quiet as long, types one short continue into the session's tmux pane (the channel bus.wake uses: only when the pane is
the session's live Claude Code with an empty input box and no later session's snapshot holds that pane).

Guards: one continue per error (the error's key); the gap after each continue doubles (BACKOFF_S, 2x, 4x ...), so an
outage gets a few spaced tries; at most MAX_NUDGES in a day per session; an assistant reply that is no error, written
after the last continue, starts the count again; a permanent error (a prompt too long, an auth failure) is never retried.

The caller is the watchdog's tick, hourly, for a project with drive on and not paused. State is the caller's dict:
sid -> [[error key, epoch of the continue], ...]; a session not read this pass keeps its entries until they age out."""
import glob
import json
import os
import re
import time
from calendar import timegm

from sampo import core as c

BACKOFF_S = 600  # an error this old, and a transcript this quiet, before a continue; doubles after each continue
MAX_NUDGES = 6  # continues per session in a day (the spaced tries of one outage, and a few more)
DAY_S = 86400
TEXT = "continue"  # one line, typed into the pane
TAIL = 200  # records read from a transcript's end (the answer check looks this far back)
RECENT_S = DAY_S  # sessions whose snapshot was written within this long are the ones looked at
_SID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
# What a transient API failure says (the timeout, the refused connection, the overload); any other error is permanent here
_TRANSIENT = re.compile(r"timed out|timeout|ECONN|ETIMEDOUT|ENOTFOUND|EAI_AGAIN|socket hang up|unable to connect|"
                        r"connection|overload|\b(?:500|502|503|504|529)\b", re.I)


def _epoch(ts):
    try:
        return float(timegm(time.strptime(str(ts)[:19], "%Y-%m-%dT%H:%M:%S")))
    except (TypeError, ValueError):
        return None


def _turns(records):
    return [r for r in records if isinstance(r, dict) and r.get("type") in ("user", "assistant")]


def _text(e):
    content = (e.get("message") or {}).get("content") if isinstance(e.get("message"), dict) else None
    if isinstance(content, str):
        return content
    return " ".join(str(b.get("text") or "") for b in content or [] if isinstance(b, dict))


def last_error(records):
    """(key, epoch) when the transcript's last turn is a transient API error, else None. The key names that error (its
    uuid, else its timestamp), so one error is answered once."""
    turns = _turns(records)
    if not turns or not turns[-1].get("isApiErrorMessage"):
        return None
    last = turns[-1]
    ts = _epoch(last.get("timestamp"))
    if ts is None or not _TRANSIENT.search(_text(last)):
        return None
    return str(last.get("uuid") or last.get("timestamp")), ts


def answered_since(records, since):
    """True when an assistant reply that is no error was written after `since` (an epoch): the API answered again."""
    return any(r.get("type") == "assistant" and not r.get("isApiErrorMessage") and (_epoch(r.get("timestamp")) or 0) > since
               for r in _turns(records))


def _due(sent, key, ts, mtime, now):
    """True when a continue goes now for this error: none sent for it, under the day's ceiling, the error and the transcript
    quiet for BACKOFF_S, and the gap since the last continue doubled for each one already sent in the window."""
    if any(k == key for k, _ in sent) or len(sent) >= MAX_NUDGES:
        return False
    if now - ts < BACKOFF_S or now - mtime < BACKOFF_S:
        return False  # too soon after the error, or the session is busy
    return not sent or now - sent[-1][1] >= BACKOFF_S * 2 ** (len(sent) - 1)


def _keep(state, sid, sent):
    if sent:
        state[sid] = sent
    else:
        state.pop(sid, None)


def sweep(now, state, sessions, nudge):
    """One pass over (sid, transcript path) pairs. nudge(sid) types the continue and returns True when it was sent; each
    send is recorded in state as it happens. Returns the sids nudged this pass. An unreadable transcript skips that
    session only (its entries are kept), and so does a nudge that raises."""
    nudged, seen = [], set()
    for sid, path in sessions:
        seen.add(sid)
        sent = [x for x in state.get(sid, []) if now - x[1] < DAY_S]
        try:
            records = c.tail_jsonl(path, TAIL)
            mtime = os.path.getmtime(path)
        except OSError:
            _keep(state, sid, sent)
            continue
        if sent and answered_since(records, sent[-1][1]):
            sent = []  # the API answered after the last continue: the count starts again
        err = last_error(records)
        if err is not None and _due(sent, err[0], err[1], mtime, now):
            try:
                ok = bool(nudge(sid))
            except (OSError, ValueError):  # a send that fails skips this session, not the others
                ok = False
            if ok:
                sent.append([err[0], now])
                nudged.append(sid)
        _keep(state, sid, sent)
    for sid in [s for s in state if s not in seen]:  # not read this pass: aged out, not dropped early
        _keep(state, sid, [x for x in state[sid] if now - x[1] < DAY_S])
    return nudged


def _pane_claimed_elsewhere(sid, pane, ts):
    """True when another session's snapshot, written after this one's, names the same tmux pane: the pane has moved on (a
    /resume or a /clear in it), so a continue typed there would reach that session, not this one."""
    for path in glob.glob(os.path.join(c.state_dir(), "sessions", "*.json")):
        try:
            with open(path, encoding="utf-8") as f:
                s = json.load(f)
        except (OSError, ValueError):
            continue
        if (isinstance(s, dict) and s.get("tmux_pane") == pane and s.get("session_id") not in (None, sid)
                and str(s.get("ts") or "") > str(ts or "")):
            return True
    return False


def _pane_nudge(sid):
    """Types the continue into the session's tmux pane when the pane is its live Claude Code with an empty input box and
    no later session holds the pane."""
    from sampo import bus, tmuxpane
    snap = bus._snapshot(sid)
    pane = (snap or {}).get("tmux_pane")
    if not tmuxpane.valid(pane) or not tmuxpane.ready(pane, snap)[0]:
        return False
    if _pane_claimed_elsewhere(sid, pane, (snap or {}).get("ts")):
        return False
    return tmuxpane.send(pane, TEXT)


def _candidates(p, now):
    """(sid, transcript) for each session of project p: its snapshot (the statusline's beat) names the project and was
    written recently. A session Sampo does not know, or one of another project, is never typed into."""
    from sampo import claude
    out = []
    for snap in glob.glob(os.path.join(c.state_dir(), "sessions", "*.json")):
        sid = os.path.basename(snap)[:-5]
        try:
            if now - os.path.getmtime(snap) > RECENT_S or not _SID.fullmatch(sid):
                continue  # not a session's own snapshot (sid.outlined-<agent>.json and the like), or long gone
            with open(snap, encoding="utf-8") as f:
                s = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(s, dict) or s.get("project") != p.slug:
            continue
        hits = glob.glob(os.path.join(claude.config_dir(), "projects", "*", f"{sid}.jsonl"))
        if hits:
            out.append((sid, hits[0]))
    return out


def tick(p, now, state, nudge=_pane_nudge):
    """The watchdog's pass for project p: the sids nudged. Nothing is sent while the project's drive is off or paused."""
    meta = c.read_meta(p) or {}
    if not meta.get("drive", True) or meta.get("paused"):
        state.clear()
        return []
    return sweep(now, state, _candidates(p, now), nudge)
