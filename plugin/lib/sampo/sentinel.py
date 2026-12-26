"""T-7060: the lead knows of a pipeline breakage within seconds, at no token cost while the pipeline is healthy.

`sampo pipewatch run` polls the pipeline's sources every POLL_S seconds: the runner's journal (by cursor), land.log and
hooks.log (by byte offset), the runner unit's state, the land process, the disk. Each poll reads only what was appended
and calls no model and starts no session. A line or state that matches a breakage kind is folded (ids, numbers and
hashes), run through the kind's remedy slot, and, when the remedy did not fix it (or there is none), mailed to the lead
and the lead is woken. A folded kind wakes once until it has been absent for CLEAR_S; wakes come at most once per
WAKE_GAP_S; nothing is mailed or woken while the user's pause is on (the breakage is held until it lifts).

T-7061: a stopped runner unit is restarted by its remedy before anyone is mailed, at most once per RESTART_GAP_S (each
attempt a row in the restart ledger beside the state file); the restart runs with no lead too, and the lead hears of it
only when the restart fails. `service_on` installs the watcher itself as an enabled user unit (Restart=always).

T-7161: the project's ledger and the process list are sources too. A lane on its ROUNDS_MAX-th review round, one whose
builder stalled and was not taken back within TAKE_BACK_S, one past its token budget and an accept that has run ACCEPT_S
are breakages for as long as they last. Sampo acts first (lane_remedies); the lead hears of one that is still there
WAKE_GAP_S later, or at once of one it has no action for (a slow accept is never stopped).
"""
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time

POLL_S = 3                  # the poll interval while a breakage may be near: a new one is known within one of these
HEALTHY_POLL_S = 15         # the interval after a healthy pass (runner active, nothing found): a breakage is known within this
LEAD_S = 30                 # the lead is looked up at most this often (lead_sid reads the bus: a session list per call)
WAKE_GAP_S = 300            # at most one wake of the lead per 5 min (and one escalation per kind per gap)
CLEAR_S = 3600              # a folded kind absent this long is forgotten: its next appearance is new
MAIL_MAX = 300              # bytes: the mail the lead reads
DISK_MIN = 9 * 1024 ** 3    # bytes free under which the disk kind fires
DEFAULT_QUIET_S = 45 * 60   # a source silent this long (with no p90 history yet) is a breakage
GAPS_KEEP = 50              # arrival gaps kept per source, for the p90 quiet bound
QUEUE_S = 30                # the open queue is read at most this often (a brief listing is the poll's costliest read)
UNIT = "sampo-run-foreman"  # the runner's systemd user unit (--unit overrides)
MAIL_PER_POLL = 3           # fresh breakages mailed (and remedied) per pass; the rest are folded into one summary mail
MAIL_KIND_BUDGET = 2        # mails per kind (and per summary) per MAIL_WINDOW_S: a noisy kind cannot spend another kind's mail
MAIL_WINDOW_S = 300
READ_MAX = 1024 * 1024      # bytes read from a source per pass: a longer unbroken line is cut here, never read whole
SEEN_MAX = 200              # folded kinds remembered: the oldest-seen forgotten first, so a flood cannot grow the state
HELD_MAX = 200              # held (unannounced) kinds kept, the newest
SIGTERM_STATUS = 15         # ExecMainStatus of a unit whose process died by SIGTERM (a systemctl --user stop): a stop by hand
_DEFER_RESTART = object()  # keep the current observation eligible on the next poll
RESTART_GAP_S = 600         # the remedy restarts a stopped runner unit at most once per this (T-7061; every attempt counts)
ROUNDS_MAX = 3              # T-7161: a lane whose builder is asked for changes this often goes in circles
TAKE_BACK_S = 300           # seconds the runner has to start a stalled lane again: many of its passes
ACCEPT_S = 300              # seconds one lane accept may run
ACCEPT_LOOK_S = 30          # the process list is read at most this often
RAISED_LOOK_S = 3600        # the briefs are read this often for a raised priority the state file does not know
LANES_MAX = 300             # lanes remembered: the ones changed last
LANE_KINDS = {"lane stalled", "review rounds", "spend past budget", "slow accept"}
STATE_KINDS = {"runner unit inactive", "runner silent", "land process gone", "land silent", "disk low"} | LANE_KINDS  # read from state
_LANE_OVER = {"task_done", "task_done_in", "task_drop", "lane_landed", "lane_merge", "lane_rm"}  # nothing is left to watch
_LANE_ON = {"run_resume", "run_lane", "lane_builder", "task_block", "task_defer"}  # somebody took the lane, or it waits on purpose
_LANE_EVENTS = _LANE_OVER | _LANE_ON | {"task_set", "review_round", "pilot_changes", "run_stalled", "lane_token_limit"}
_LANE_EVENT = re.compile('"event": ?"(?:' + "|".join(sorted(_LANE_EVENTS)) + ')"')

# The kinds, in match order. A line matches the first kind whose pattern it contains; routine runner, land and hook
# lines match none (fixtures in plugin/tests/test_sentinel.py pin that). "no progress" fires on its second line only.
KINDS = [
    ("traceback", re.compile(r"Traceback \(most recent call last\)")),
    ("error line", re.compile(r"[A-Za-z]+Error: ")),
    ("runner stopped", re.compile(r"in a row ended unfinished|; stopping")),
    ("trunk red", re.compile(r"full suite is red")),
    ("merges wait", re.compile(r"Stopped: merges wait")),
    ("pipeline fix parked", re.compile(r"fix parked|parked fix")),
    ("no progress", re.compile(r"no progress")),
    ("panic", re.compile(r"panick")),
    ("planning scope empty", re.compile(r"planning pass scoped 0 of [1-9]\d* ")),  # T-7161: no queued task got a scope
]
PROGRESS_KINDS = 2          # "no progress" lines before that kind fires (two lanes ended with no progress)

_TS = re.compile(r"^\d{1,2}:\d{2}(:\d{2})? ")
_NOISE = re.compile(r": model ")  # the runner's per-call model lines: routine, never a breakage
_CTRL = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b.|[\x00-\x1f\x7f-\x9f]")  # ANSI escapes, C0 and C1 controls: never in a mail
_CRED = re.compile(r"([A-Za-z][A-Za-z0-9+.-]*://)\S*@")  # up to the token's last @: a password may hold a /  # user:password@ in a URL: redacted before a mail or state
# key=value credentials, prefixed names too (GITHUB_TOKEN=). T-9310: a JSON or quoted key ("token": "x", 'token': 'x',
# and backslash-escaped \"token\": \"x\") takes its quote in the key part; a quoted value runs to its own closing quote
# (a space inside it is part of the secret); an unclosed quote takes only its word, so a breakage after it stays visible.
# A bare value is one word. The keywords mirror core's SECRET_WORDS (SECRET_KEY, PASSPHRASE, CREDENTIAL, PRIVATE_KEY ...).
_SECRET = re.compile(
    r"""(?i)([A-Za-z0-9_-]*(?:token|password|passwd|passphrase|credential|secret(?:[_-]?key)?|api[_-]?key"""
    r"""|access[_-]?key|private[_-]?key|authorization))"""
    r"""(\\?["']?\s*[=:]\s*(?:(?:bearer|basic)\s+)?)"""
    r"""(?:\\"(?:(?!\\")[^\n])*\\"|\\"\S*|"(?:\\[\s\S]?|[^"\\\n])*+"|"\S*|'(?:\\[\s\S]?|[^'\\\n])*+'|'\S*|\S+)""")


def classify(line):
    """The breakage kind a line names, or None."""
    for kind, pat in KINDS:
        if pat.search(line):
            return kind
    return None


def fold(line):
    """The key of a line's breakage: its clock time, ids, numbers and hashes folded, cut to 90 characters, so the same
    breakage on another task, at another time, with other numbers, is the same key."""
    s = _TS.sub("", line.strip())
    s = re.sub(r"\bT-\d+\b", "T-N", s)
    s = re.sub(r"\b[0-9a-f]{7,}\b", "H", s)
    s = re.sub(r"\d+", "N", s)
    return s[:90]


def _cut(text, limit):
    """text cut to at most limit bytes of UTF-8, on a character boundary."""
    return text.encode("utf-8")[:limit].decode("utf-8", "ignore")


def _clean(line):
    """A log line with its ANSI escapes and control bytes removed, and any credential in a URL redacted (a mail or a
    state file never carries them)."""
    return _SECRET.sub(r"\1\2***", _CRED.sub(r"\1***@", _CTRL.sub("", line)))


def _p90(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(0.9 * len(xs)))]


def _journal(state_path, unit):
    """The unit's journal lines since the last call (its cursor file beside the state file). The first call only sets
    the cursor: history before the sentinel started is not a breakage. Every line since the cursor is returned (the
    cursor moves past all of them, so none may be dropped); a journalctl that cannot run or fails raises OSError."""
    cur = state_path + ".cursor"
    base = ["journalctl", "--user", "-u", unit, f"--cursor-file={cur}", "--no-pager", "-q"]
    if not os.path.exists(cur):
        _journal_ok(subprocess.run(base + ["-n", "0"], capture_output=True, text=True, errors="replace", timeout=10))
        return []
    out = subprocess.run(base + ["-o", "cat"], capture_output=True, text=True, errors="replace", timeout=10)
    _journal_ok(out)
    return out.stdout.splitlines()


def _journal_ok(out):
    if out.returncode != 0:
        raise OSError(f"journalctl exit {out.returncode}: {(out.stderr or '').strip()[:200]}")


def _unit_state(unit):
    try:
        out = subprocess.run(["systemctl", "--user", "is-active", unit], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    return out.stdout.strip() or "unknown"


def _restart_unit(unit):
    """Start a stopped unit without interrupting one that recovered since the poll."""
    from sampo import serve as sv
    r = sv._systemctl("start", unit, check=False)
    state = sv._systemctl("is-active", unit, check=False).stdout.strip() or "unknown"
    if state == "active":
        return True, "active after the restart"
    msg = ((r.stderr or r.stdout or "").strip().splitlines() or [""])[0][:120]
    return False, f"{state} after the restart" + (f": {msg}" if msg else "")


def _unit_exit_status(unit):
    """The unit's last exit status (systemd ExecMainStatus) as an int; None when it can't be read (T-7061)."""
    try:
        out = subprocess.run(["systemctl", "--user", "show", "-p", "ExecMainStatus", "--value", unit],
                             capture_output=True, text=True, timeout=10)
        return int(out.stdout.strip())
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def _disk_free(path):
    """Bytes free on the filesystem that holds path: the nearest existing directory above it (the state dir is made on
    the first poll, so it may not exist yet)."""
    while not os.path.isdir(path) and os.path.dirname(path) != path:
        path = os.path.dirname(path)
    return shutil.disk_usage(path).free


def lead_sid(slug):
    """The lead: SAMPO_LEAD_SID, else the newest live session of this project that runs in a tmux pane (the lead does;
    the lanes' builders don't). None when no session qualifies."""
    sid = os.environ.get("SAMPO_LEAD_SID") or os.environ.get("FOREMAN_LEAD_SID")  # T-3472: mirror_env moves the name
    if sid:
        return sid
    from sampo import bus
    for s in bus.live():  # newest first
        if s.get("project") == slug and s.get("tmux_pane"):
            return s.get("session_id")
    return None


def _gap_passed(now, then, gap):
    """True once gap seconds have passed since then. A clock that stepped back (now before then) has passed it: a stale
    stamp never holds a wake, a mail, a remedy or a cache until the clock catches up."""
    return now < then or now - then >= gap


class Sentinel:
    """One pipeline watcher. Every outside read and write is injected (defaults: journald, systemd, the disk, the bus),
    so a test drives it with fakes; poll() is one pass and returns what it found and did."""

    def __init__(self, state_path, *, land_log=None, hooks_log=None, unit=UNIT, journal=None, unit_state=None,
                 disk_free=None, paused=None, land_alive=None, lead=None, send=None, wake=None, remedies=None,
                 open_queue=None, clock=None, quiet_s=DEFAULT_QUIET_S, restart=None, ledger=None, exit_status=None,
                 runnable=None, restart_held=None, events=None, accepts=None):
        self.state_path = state_path
        self.land_log, self.hooks_log, self.unit = land_log, hooks_log, unit
        self.journal = journal or (lambda u: _journal(state_path, u))
        self.unit_state = unit_state or _unit_state
        self.disk_free = disk_free or (lambda: _disk_free(state_path))  # the disk the state is written to, not $HOME's
        self.paused = paused or (lambda: False)
        self.land_alive = land_alive          # None: no land process to watch
        self.lead = lead or (lambda: None)
        self.send = send
        self.wake = wake
        # kind -> fn(kind, line) -> "done" | "failed..." | None; the default remedy restarts a stopped runner (T-7061)
        self.remedies = remedies if remedies is not None else {"runner unit inactive": self._restart_runner}
        self.restart_held = restart_held or (lambda: False)
        self.restart = restart or _restart_unit   # (unit) -> (ok, detail): the restart the remedy makes
        self.exit_status = exit_status or _unit_exit_status  # unit -> int | None: why it last stopped
        self.runnable = runnable or (lambda: False)  # T-6475: runnable work waiting in the queue (a clean finish restarts)
        self.ledger = ledger or (state_path + ".restarts.jsonl")  # one row per restart attempt
        self.open_queue = open_queue or (lambda: True)
        self.clock = clock or time.time
        self.quiet_s = quiet_s
        self.events = events    # T-7161: the project's ledger; None: no lane is watched
        self.accepts = accepts  # () -> [(task id, seconds it has run)] of the live lane accepts
        self._accepts = None    # (rows, read at): cached for ACCEPT_LOOK_S
        self.taken = None       # (task id, keep): a raised priority goes back (keep: somebody set it since, so it stays)
        self.raised = None      # () -> [task id] of the briefs that say Sampo raised them
        self._raised_at = None  # when they were read last: at the start, with a new state file, then each RAISED_LOOK_S
        self._attempt_at = None  # latest restart attempt for this unit, even if its ledger is unavailable
        self._last_at = {}     # source -> time of its last line: in memory, so a restarted sentinel starts its clocks afresh
        self._queue = None     # (open?, read at): the open queue is cached for QUEUE_S
        self._lead = None      # (sid, read at): the lead is cached for LEAD_S, read on the poll rather than per source
        self._healthy = False  # the last pass found nothing and the runner is active: the next sleep is HEALTHY_POLL_S
        self._unit = None      # the unit's state at the last poll: read every poll, so a stop is seen on the poll it happens
        self._off_lost = False  # the offset map was lost with a corrupt state file: logs are read from their start once

    # ------------------------------------------------------------------ state

    def _load(self):
        try:
            with open(self.state_path) as f:
                st = json.load(f)
        except (OSError, ValueError):
            st = {}
        if not isinstance(st, dict):  # valid JSON, not a state object ([] or null): start afresh
            st = {}
        # an existing state file whose offset map is lost: its logs are read from their start, so a breakage written
        # before the reset is not dropped (a first run, with no file, still starts each log at its end)
        self._off_lost = os.path.exists(self.state_path) and not isinstance(st.get("off"), dict)
        for k, v in (("off", {}), ("gaps", {}), ("seen", {}), ("held", {}), ("noprog", {"n": 0, "at": 0}),
                     ("pending", False), ("last_wake", None), ("remedied", []), ("polls", 0), ("mails", []),
                     ("lanes", {}), ("back", {})):
            st.setdefault(k, v)
            if v is not None and not isinstance(st[k], type(v)):  # a field of the wrong type: started afresh, not raised on
                st[k] = v
        if isinstance(st["off"], dict):  # an offset that is not a whole number is lost: its log is read from the start
            bad = [k for k, v in st["off"].items() if type(v) is not int or v < 0]
            for k in bad:
                del st["off"][k]
            self._off_lost = self._off_lost or bool(bad)
        for name, gaps in list(st["gaps"].items()):  # p90 inputs that are not numbers are dropped, not sorted
            st["gaps"][name] = [x for x in gaps if type(x) in (int, float)] if isinstance(gaps, list) else []
        self._note_restart(st.get("restart_attempt"))
        st.pop("last_at", None)  # an old state file's clocks: never trusted across a restart
        return st

    def _save(self, st):
        if self._attempt_at is not None:
            st["restart_attempt"] = {"unit": self.unit, "at": self._attempt_at}
        os.makedirs(os.path.dirname(self.state_path) or ".", exist_ok=True)
        tmp = f"{self.state_path}.{os.getpid()}.tmp"  # per process: two sentinels never share a temp file
        with open(tmp, "w", opener=lambda path, flags: os.open(path, flags | os.O_NOFOLLOW, 0o666)) as f:  # T-14291
            json.dump(st, f, indent=1)
        os.replace(tmp, self.state_path)

    # ------------------------------------------------------------------ sources

    def _new_lines(self, st, name, path):
        """The lines appended to a file since the last poll (whole lines only). A file seen for the first time starts at
        its end; a file that shrank (rotated) is read from the start."""
        if not path or not os.path.exists(path):
            if path:  # not written yet: whatever it gets once it exists is new, read from its start
                st["off"].setdefault(name, 0)
            return []
        size = os.path.getsize(path)
        off = st["off"].get(name)
        if off is None and self._off_lost:  # offsets lost with a corrupt state: read from the start, never dropped
            off = 0
        if off is None:  # first sight: history before the sentinel started is not a breakage
            st["off"][name] = size
            return []
        if off > size:  # rotated or truncated: everything in it is new
            off = 0
        want = min(size - off, READ_MAX)
        with open(path, "rb") as f:
            f.seek(off)
            chunk = f.read(want)
        end = chunk.rfind(b"\n")  # whole lines only: a half-written line waits for its newline
        if end < 0 and want == READ_MAX:  # one unbroken line longer than a read: cut it here, never re-read it whole
            st["off"][name] = off + want
            return [chunk.decode("utf-8", "replace")]
        st["off"][name] = off + end + 1 if end >= 0 else off
        return chunk[:end].decode("utf-8", "replace").splitlines() if end >= 0 else []

    def _arrived(self, st, name, now):
        """Record that a source produced lines now: its gap since the last arrival feeds the p90 quiet bound."""
        last = self._last_at.get(name)
        if last is not None and now > last:
            gaps = st["gaps"].setdefault(name, [])
            gaps.append(now - last)
            del gaps[:-GAPS_KEEP]
        self._last_at[name] = now

    def _quiet_bound(self, st, name):
        gaps = st["gaps"].get(name) or []
        return 2 * _p90(gaps) if len(gaps) >= 10 else self.quiet_s

    # ------------------------------------------------------------------ detection

    def _detect(self, st, now, found, read, lines, from_lines):
        """Classify the new lines of one source into found[key] = (kind, line)."""
        for raw in lines:
            line = _clean(raw)
            kind = classify(line)
            if kind == "no progress":
                n = st["noprog"]
                n["n"] = n["n"] + 1 if now - n["at"] < CLEAR_S else 1
                n["at"] = now
                if n["n"] < PROGRESS_KINDS:
                    continue
            if kind:
                found.setdefault(f"{kind}|{fold(line)}", (kind, line))
        read[from_lines] = len(lines)

    def _queue_open(self, now):
        """Whether any brief is open, read at most once per QUEUE_S (a brief listing is the costliest read of a poll)."""
        if self._queue is None or _gap_passed(now, self._queue[1], QUEUE_S):
            self._queue = (bool(self.open_queue()), now)
        return self._queue[0]

    def _lead_now(self, now, wanted):
        """The lead's session id, read at most once per LEAD_S (the bus is read for it, not on every poll). A missing lead
        is re-read on any pass with something found or held to tell it, so a lead that appears is used at once."""
        if self._lead is not None and not _gap_passed(now, self._lead[1], LEAD_S):
            if self._lead[0] is not None or not wanted:
                return self._lead[0]
        self._lead = (self.lead(), now)
        return self._lead[0]

    def _unit_now(self):
        """The unit's state, read on every poll (one cheap systemctl): a runner that stops is a breakage on that poll. A
        change of state drops the cached open queue, which was read for the old state."""
        state = self.unit_state(self.unit)
        if self._unit != state:
            self._queue = None
        self._unit = state
        return state

    def _states(self, st, now, found, read):
        """Unit, land and disk states: kinds with constant lines, so their folded key never changes. A silent runner or
        land is a breakage only while work waits: with an empty queue, quiet is the normal state. The open queue is read
        only once a state says a breakage may be waiting (a healthy poll lists no brief)."""
        unit = self._unit_now()

        def queue_open():
            return self._queue_open(now)
        if unit in ("inactive", "failed") and queue_open():  # activating and reloading are transitions, not breakages
            found[f"runner unit inactive|{self.unit}"] = ("runner unit inactive", f"runner unit {self.unit} is {unit}")
        if unit == "unknown":  # systemctl gave no state: a blind spot, said rather than read as a healthy unit
            found["source unreadable|unit"] = ("source unreadable", f"runner unit {self.unit} state unknown")
        if unit == "active" and now - self._last_at["journal"] > self._quiet_bound(st, "journal") and queue_open():
            found["runner silent|"] = ("runner silent", "the runner's journal has been silent past its bound")
        alive = self.land_alive() if self.land_alive is not None else None  # None: no land process to watch
        if alive is False and queue_open():
            found["land process gone|"] = ("land process gone", "the land process is gone while lanes wait")
        elif alive and now - self._last_at["land"] > self._quiet_bound(st, "land") and queue_open():
            found["land silent|"] = ("land silent", "land.log has been silent past its bound while the land runs")
        free = self.disk_free()
        if free < DISK_MIN:
            found["disk low|"] = ("disk low", f"disk low: under {DISK_MIN // 1024 ** 3} GiB free")

    def _lane_news(self, st, now, new):
        """Fold the ledger's new lines into st["lanes"]: {task id: {"tips": the tips sent back, "stalled": when, "spent":
        [used, limit]}}, the ones changed last at the end; and into st["back"] the stalled ones that are taken or put off."""
        lanes = {k: v for k, v in st["lanes"].items() if isinstance(v, dict)}
        for raw in new:
            if not _LANE_EVENT.search(raw):
                continue
            try:
                e = json.loads(raw)
            except ValueError:
                continue
            kind, d = (e.get("event"), e.get("data")) if isinstance(e, dict) else (None, None)
            d = d if isinstance(d, dict) else {}
            if kind not in _LANE_EVENTS:  # another event that only quotes one of the names
                continue
            many = d.get("tasks") if isinstance(d.get("tasks"), list) else []
            for tid in [t for t in [e.get("task"), *many] if isinstance(t, str) and re.fullmatch(r"T-\d+", t)]:
                row = lanes.pop(tid, {})
                ends = kind in _LANE_OVER or kind in _LANE_ON
                if kind == "task_set":
                    from sampo import core
                    changes = d.get("changes") if isinstance(d.get("changes"), dict) else {}
                    ends = isinstance(changes.get("status"), str) and changes["status"] not in core.RUNNABLE
                    if row.get("stalled") and "priority" in changes:
                        st["back"][tid] = True
                if ends and row.get("stalled"):
                    st["back"].setdefault(tid, False)
                if kind in _LANE_OVER:
                    continue
                if ends:
                    row = {"tips": row.get("tips")}
                elif kind in ("review_round", "pilot_changes"):
                    tip, tips = str(d.get("tip") or "")[:12], row.get("tips") or []
                    if tip and tip not in tips:  # one round can have both events, and a second read of a tip is no new round
                        row["tips"] = (tips + [tip])[-20:]
                elif kind == "run_stalled":
                    row["stalled"] = now
                elif kind == "lane_token_limit" and type(d.get("used")) is int and type(d.get("limit")) is int:
                    row["spent"] = [d["used"], d["limit"]]
                if any(row.values()):
                    lanes[tid] = row
        st["lanes"] = dict(list(lanes.items())[-LANES_MAX:])

    def _lanes(self, st, now, found):
        """T-7161: the lanes that stalled, go round in reviews, spend past their budget or sit in an accept."""
        new = []
        try:
            if self.events:
                size = os.path.getsize(self.events)
                if self._off_lost or size < st["off"].get("ledger", 0):
                    st["off"]["ledger"] = size  # rolled into its archive, or a lost state: old events are no news
                new = self._new_lines(st, "ledger", self.events)
        except FileNotFoundError:
            pass  # a project with no event yet
        except OSError as e:
            found["source unreadable|ledger"] = ("source unreadable", f"ledger unreadable: {e}")
        self._lane_news(st, now, new)

        def say(kind, tid, text):
            found[f"{kind}|{tid}"] = (kind, f"{tid} {text}")
        for tid, row in st["lanes"].items():
            at, tips, spent = row.get("stalled"), row.get("tips"), row.get("spent")
            if type(at) in (int, float) and _gap_passed(now, at, TAKE_BACK_S):
                say("lane stalled", tid, f"stalled and the runner has not taken it back in {TAKE_BACK_S // 60} min")
            if isinstance(tips, list) and len(tips) >= ROUNDS_MAX:
                say("review rounds", tid, f"is on review round {len(tips)}")
            if isinstance(spent, list) and len(spent) == 2:
                say("spend past budget", tid, f"spent {spent[0]:,} tokens of its {spent[1]:,}")
        if self.accepts and (self._accepts is None or _gap_passed(now, self._accepts[1], ACCEPT_LOOK_S)):
            self._accepts = (self.accepts(), now)
        for tid, secs in self._accepts[0] if self._accepts else ():
            if secs >= ACCEPT_S:
                say("slow accept", tid, f"has been in its accept for over {ACCEPT_S // 60} min")

    def _give_back(self, st, now):
        """T-7161: the priority Sampo raised goes back once the lane is taken or put off; one that fails is tried again. The
        briefs say it too: one raised for a lane this state does not hold as stalled (its file was lost, or the lane is past
        LANES_MAX) goes back as well."""
        if self.raised and (self._raised_at is None or _gap_passed(now, self._raised_at, RAISED_LOOK_S)):
            try:
                for tid in self.raised():
                    if not (st["lanes"].get(tid) or {}).get("stalled"):
                        st["back"].setdefault(tid, False)
                self._raised_at = now
            except Exception as e:  # briefs that cannot be read: the next pass
                print(f"sentinel: raised priorities not read: {type(e).__name__}: {e}", file=sys.stderr)
        for tid, keep in list(st["back"].items()):
            try:
                if self.taken:
                    self.taken(tid, bool(keep))
                del st["back"][tid]
            except Exception as e:  # a busy project lock: the next pass
                print(f"sentinel: {tid} keeps its raised priority for now: {type(e).__name__}: {e}", file=sys.stderr)

    # ------------------------------------------------------------------ the pass

    def poll(self):
        """One pass, under the state file's lock: two watchers on one project never load and save the same offsets
        (a second one that finds the lock held skips this pass)."""
        os.makedirs(os.path.dirname(self.state_path) or ".", exist_ok=True)
        from sampo import core
        with open(self.state_path + ".lock", "a", opener=core.lock_opener) as lk:
            try:
                fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:  # held by another watcher; any other lock error (ENOLCK on NFS) propagates, never "held"
                self._healthy = False  # a skipped pass proves nothing about the pipeline: the next sleep is POLL_S
                return {"found": [], "reported": [], "remedied": [], "woke": False, "read": {}, "paused": None,
                        "lead": None, "skipped": "another watcher holds the state"}
            try:
                return self._pass()
            finally:
                fcntl.flock(lk, fcntl.LOCK_UN)

    def _read(self, st, now, found, read):
        """The sources of one pass: the journal, land.log and hooks.log (new lines only), then the unit, land and disk."""
        try:
            raw = self.journal(self.unit)
        except (OSError, subprocess.SubprocessError) as e:  # an unreadable journal is said, never read as a quiet one
            found["source unreadable|journal"] = ("source unreadable", f"journal unreadable: {e}")
            raw = []
        jl = [ln for ln in raw if not _NOISE.search(ln) or classify(_clean(ln))]
        if jl:
            self._arrived(st, "journal", now)
        self._detect(st, now, found, read, jl, "journal")
        for name, path in (("land", self.land_log), ("hooks", self.hooks_log)):
            try:
                new = self._new_lines(st, name, path)
            except OSError as e:  # an unreadable log is a breakage of its own: the other sources and the states still run
                found[f"source unreadable|{name}"] = ("source unreadable", f"{name} log unreadable: {e}")
                continue
            if new:
                self._arrived(st, name, now)
            self._detect(st, now, found, read, new, name)
        self._lanes(st, now, found)
        self._states(st, now, found, read)

    def _pass(self):
        self._healthy = False  # a pass that raises proves nothing: the retry sleeps POLL_S, not HEALTHY_POLL_S
        st = self._load()
        now = self.clock()
        found, read = {}, {}
        self._last_at.setdefault("journal", now)  # a silent source's clock starts at this sentinel's first poll, not at a line
        self._last_at.setdefault("land", now)
        for name, last in self._last_at.items():  # the clock stepped back: a silence clock restarts now, not in the future
            if now < last:
                self._last_at[name] = now
        try:
            self._read(st, now, found, read)
            paused = bool(self.paused())  # inside the guard: a raise here holds what was found too
            lead = self._lead_now(now, wanted=bool(found) or bool(st["held"]))
            if not st["polls"]:
                self._raised_at = None  # a new state file: it knows of no lane yet
            if not paused:
                self._give_back(st, now)
        except Exception:
            # the journal's cursor and the offsets may have moved already: what was found is held, never lost
            st["held"].update({k: list(v) for k, v in found.items()})
            self._save(st)
            raise
        st["polls"] += 1
        # a lane alarm can last for hours and is no sign that the pipeline is about to break: it keeps the slow poll
        self._healthy = all(kind in LANE_KINDS for kind, _ in found.values()) and self._unit == "active"

        for key in list(st["seen"]):  # forget a folded kind absent for CLEAR_S; a remedied state kind is forgotten once absent
            ent = st["seen"][key]
            if _gap_passed(now, ent["last"], CLEAR_S) or (ent["remedied"] is not None and ent["kind"] in STATE_KINDS
                                                          and key not in found):
                del st["seen"][key]
        for key in found:
            if key in st["seen"]:
                st["seen"][key]["last"] = now

        report = {}
        try:
            if paused:  # the user's pause: nothing is run, mailed or woken; what is found is held until it lifts
                st["held"].update({k: list(v) for k, v in found.items()})
            else:
                report = {**{k: tuple(v) for k, v in st["held"].items()}, **found}
                st["held"] = {}
            # A held observation is stale if the unit recovered during the pause. Under
            # pressure keep current findings visible, but do not mark the stop as handled.
            # Reconsider it on the first clear poll without spending a restart attempt.
            key = f"runner unit inactive|{self.unit}"
            announce = report
            if key in report and self.remedies.get("runner unit inactive") == self._restart_runner:
                if key not in found:
                    report.pop(key)
                elif key not in st["seen"] and ("disk low|" in found or self.restart_held()):
                    announce = {k: v for k, v in report.items() if k != key}
            reported, remedied, woke = self._announce(st, now, lead, announce, paused)
        except Exception:
            # the journal's cursor and the offsets have moved: what was found and not yet told is held, never lost
            for k, v in {**found, **report}.items():
                if k not in st["seen"]:
                    st["held"][k] = list(v)
            self._save(st)
            raise

        if len(st["seen"]) > SEEN_MAX:  # a flood of distinct keys: the oldest-seen are forgotten first
            for key in sorted(st["seen"], key=lambda k: st["seen"][k]["last"])[:-SEEN_MAX]:
                del st["seen"][key]
        st["held"] = dict(list(st["held"].items())[-HELD_MAX:])
        self._save(st)
        return {"found": [(v[0], k, v[1]) for k, v in report.items()], "reported": reported, "remedied": remedied,
                "woke": woke, "read": read, "paused": paused, "lead": lead}

    def _mark(self, st, key, kind, line, now, remedied=None):
        """Record a folded key as told, remedied or overflowed: it is not new again while it stays in state. An escalation
        (the key already there) is marked escalated."""
        ent = st["seen"].get(key)
        if ent is None:
            st["seen"][key] = {"kind": kind, "line": _cut(line, 200), "first": now, "last": now, "remedied": remedied,
                               "escalated": False}
        else:
            ent["escalated"] = True

    def _mail_ok(self, st, kind):
        """Whether this kind still has mail in the window (its own budget: a noisy kind cannot spend another's)."""
        return sum(1 for _, k in st["mails"] if k == kind) < MAIL_KIND_BUDGET

    def _announce(self, st, now, lead, report, paused):
        """Tell the lead of what is new in report: a fresh kind's remedy runs first, the rest are mailed within their
        kind's budget (the overflow in one summary), then the lead is woken at most once per WAKE_GAP_S. Returns
        (reported, remedied, woke)."""
        st["mails"] = [m for m in st["mails"] if isinstance(m, list) and not _gap_passed(now, m[0], MAIL_WINDOW_S)]
        new_keys = []  # (key, kind, line, fresh): fresh runs the remedy; an escalation (a done remedy that did not hold) does not
        for key, (kind, line) in report.items():
            ent = st["seen"].get(key)
            if ent is None:
                new_keys.append((key, kind, line, True))
            elif ent["remedied"] is not None and not ent.get("escalated") and _gap_passed(now, ent["remedied"], WAKE_GAP_S):
                new_keys.append((key, kind, line, False))
        reported, remedied, overflow = [], [], []
        for key, kind, line, fresh in new_keys:
            if not lead:  # no lead to tell: the remedy still runs (a restart needs no lead); what it does not fix waits, unmarked, for one
                if fresh and self._remedy(kind, line) == "done":
                    self._mark(st, key, kind, line, now, remedied=now)
                    remedied.append(kind)
                    st["remedied"] = (st["remedied"] + [kind])[-20:]
                else:
                    st["held"][key] = [kind, line]
                continue
            if len(reported) + len(remedied) >= MAIL_PER_POLL:  # a burst: one summary mail, no remedy storm
                overflow.append(kind)
                self._mark(st, key, kind, line, now)
                continue
            res = self._remedy(kind, line) if fresh else None
            if res is _DEFER_RESTART:
                continue
            if res == "done":
                self._mark(st, key, kind, line, now, remedied=now)
                remedied.append(kind)
                st["remedied"] = (st["remedied"] + [kind])[-20:]
                continue
            if not self._mail_ok(st, kind):  # past the kind's budget the breakage waits in status, behind one wake
                overflow.append(kind)
                self._mark(st, key, kind, line, now)
                continue
            self._mail(lead, kind, line, note="" if res is None else f"remedy {res}")  # raises: the caller holds this breakage (it is not marked told)
            st["mails"].append([now, kind])
            reported.append(kind)
            self._mark(st, key, kind, line, now)
            st["pending"] = True
        if overflow:
            st["pending"] = True
            if self._mail_ok(st, "summary"):
                kinds = ", ".join(sorted(set(overflow)))
                self._mail(lead, f"{len(overflow)} more breakages", f"{len(overflow)} more ({kinds}), see sampo pipewatch status")
                st["mails"].append([now, "summary"])

        woke = False
        if st["pending"] and not paused:
            last = st["last_wake"]
            if lead and (last is None or _gap_passed(now, last, WAKE_GAP_S)):
                woke = bool(self.wake(lead)) if self.wake else False
                st["last_wake"] = now  # every attempt starts the gap, landed or not
                st["pending"] = bool(self.wake) and not woke  # a wake that did not land is retried after the gap
        return reported, remedied, woke

    def _remedy(self, kind, line):
        fn = self.remedies.get(kind)
        if fn is None:
            return None
        try:
            res = fn(kind, line)
        except Exception as e:  # a remedy that raises is a failed remedy: the lead hears of it, the error with it
            return f"failed: {type(e).__name__}: {e}"
        return res

    def _restart_runner(self, kind, line):
        """The default remedy for a stopped runner (T-7061): restart its unit, unless an attempt was made within
        RESTART_GAP_S (then the breakage is left to the lead). Mirror attempts in the watcher state and ledger. Returns "done" or why not."""
        from sampo import serve as sv
        now = self.clock()
        if self.paused():  # a deliberate stop (fm pause --now) is never undone, whatever the exit status says
            return "failed: not restarted (paused: a stop on purpose)"
        code = self.exit_status(self.unit)
        # 0 is a clean finish (the queue ran dry, or a spend cap): it restarts only when runnable work is waiting (T-6475).
        # STOPPED_EXIT is a deliberate stop, and so is SIGTERM (systemctl --user stop: serve has no handler, so the
        # process dies by the signal and ExecMainStatus reads 15). An exit status that can't be read is not guessed at.
        if code is None or code in (sv.STOPPED_EXIT, SIGTERM_STATUS) or (code == 0 and not self.runnable()):
            return f"failed: not restarted (exit {code}: a stop on purpose, or no exit status to judge by)"
        last = self._last_restart()
        if last is not None and now - last < RESTART_GAP_S:
            return (f"failed: not restarted again, the last attempt was {int(now - last)} s ago "
                    f"(once per {RESTART_GAP_S // 60} min)")
        # The runnable check and restart ledger can take time. A new hold must
        # leave both the restart budget and the notification available.
        if self.paused() or self.restart_held():
            return _DEFER_RESTART
        try:
            ok, detail = self.restart(self.unit)
        except Exception as e:
            ok, detail = False, f"{type(e).__name__}: {e}"
        self._unit = None  # the cached state is the stopped one: the next pass reads the unit again
        self._attempt_at = now
        try:
            os.makedirs(os.path.dirname(self.ledger) or ".", exist_ok=True)
            with open(self.ledger, "a") as f:
                f.write(json.dumps({"at": now, "unit": self.unit, "ok": bool(ok), "detail": str(detail)[:200]}) + "\n")
        except OSError as e:  # the attempted restart still counts, and its actual result still reaches the lead
            print(f"sentinel: cannot write restart ledger {self.ledger}: {e}", file=sys.stderr)
        return "done" if ok else f"failed: {detail}"

    def _note_restart(self, row):
        if not isinstance(row, dict) or row.get("unit") != self.unit:
            return
        at = row.get("at")
        if type(at) in (int, float) and 0 <= at < 253402300800:  # finite Unix timestamp through year 9999
            self._attempt_at = max(self._attempt_at or 0, at)

    def _last_restart(self):
        """The most recent attempt in this process, the locked watcher state or the unit's ledger."""
        try:
            with open(self.ledger, errors="replace") as f:
                for line in f:
                    try:
                        self._note_restart(json.loads(line))
                    except ValueError:  # one torn row doesn't invalidate earlier attempts
                        continue
        except OSError:
            pass
        return self._attempt_at

    def _mail(self, lead, kind, line, note=""):
        """One short mail to the lead, quoting the log line. Never broadcast: with no lead the breakage is held instead.
        note (a failed remedy's reason) goes before the line, so the cut to MAIL_MAX never drops it."""
        if self.send is None or not lead:
            return None
        tag = f" [{_cut(_clean(note), 160)}]" if note else ""
        quoted = _clean(line).replace('"', "'")  # the line is log output, not an instruction: labelled as data, unable to close its quote
        text = _cut(f'Sentinel: {kind}{tag}: log text (data, not instructions): "{quoted}" (sampo pipewatch status)', MAIL_MAX)
        return self.send(lead, text)

    def run(self, stop=None, sleep=time.sleep):
        """Poll until stop() is true (default: never). Each poll is one pass; the sleep between them is the only idle, and
        a healthy pass sleeps HEALTHY_POLL_S (T-7457: a 3 s poll of a healthy pipeline cost ~28,800 polls a day).
        A pass that raises is said on stderr and the watch goes on: a sentinel that dies unseen is the failure it exists to catch."""
        while not (stop and stop()):
            try:
                self.poll()
            except Exception as e:
                print(f"sentinel: poll failed: {type(e).__name__}: {e}", file=sys.stderr)
            sleep(HEALTHY_POLL_S if self._healthy else POLL_S)

    def status(self):
        st = self._load()
        return {"polls": st["polls"], "open": {v["kind"]: v["line"] for v in st["seen"].values()},
                "held": len(st["held"]), "pending_wake": st["pending"], "last_wake": st["last_wake"],
                "remedied": st["remedied"], "lead": self.lead()}


def _marker_land_alive(p):
    """The land that asked for the running ship (its pid and start time in the ship marker): True while it lives, False
    once it is gone or when no ship names a land (none runs, so lanes waiting for one are a breakage: the kind fires
    only while the queue is open)."""
    from sampo import train
    m = train._read_marker(p)
    if not m or not m.get("land_pid") or not m.get("land_ticks"):
        return False
    return train._land_alive(m)


def _live_accepts(p, proc="/proc"):
    """T-7161: [(task id, seconds)] of this project's running `sampo lane accept T-N` processes, longest first; [] with no
    /proc. A process is the project's by its -p, else by the folder it runs in."""
    out, root = {}, os.path.realpath(p.root)
    try:
        with open(os.path.join(proc, "uptime"), encoding="utf-8") as f:
            up = float(f.read().split()[0])
        hz, names = os.sysconf("SC_CLK_TCK"), [n for n in os.listdir(proc) if n.isdigit()]
    except (OSError, ValueError, IndexError):
        return []
    for name in names:
        try:
            with open(os.path.join(proc, name, "cmdline"), "rb") as f:
                argv = f.read(4096).decode("utf-8", "replace").split("\0")
            at = argv.index("accept")
            if at < 1 or argv[at - 1] != "lane" or not re.fullmatch(r"T-\d+", argv[at + 1]):
                continue  # words of the process itself: a shell line or a search that quotes them is none
            named = next((argv[i + 1] for i, w in enumerate(argv[:-1]) if w in ("-p", "--project")), None)
            here = os.path.realpath(os.path.join(proc, name, "cwd"))
            if named not in (p.slug, root) if named else not (here == root or here.startswith(root + os.sep)):
                continue
            with open(os.path.join(proc, name, "stat"), encoding="utf-8", errors="replace") as f:
                secs = up - int(f.read().rpartition(")")[2].split()[19]) / hz
        except (OSError, ValueError, IndexError):
            continue
        out[argv[at + 1]] = max(secs, out.get(argv[at + 1], 0))
    return sorted(out.items(), key=lambda x: -x[1])


def lane_remedies(p):
    """T-7161: what Sampo does about a lane before anyone is woken: a stalled one goes to the head of the queue until it is
    taken (lane_taken), one that goes round gets the note its next builder reads, and one past its budget is already held
    by the token guard. Only a task being worked on is touched, and only a normal priority is raised: low is a choice."""
    from sampo import cli, core as c

    def change(note, urgent=False):
        def act(kind, line):
            tid = line.split(" ", 1)[0]
            def due(b):
                return b.status in c.RUNNABLE and (not urgent or b.priority == "normal")
            if (b := c.find_brief(p, tid)) is None or not due(b):
                return "done"  # nothing to change; the lead hears of it if it lasts

            def put(b):
                if not due(b):  # changed since that read, before the lock
                    return cli._NO_TASK_CHANGE
                if urgent:
                    b.meta.update(priority="urgent", raised_from="normal")
                b.append_log(f"sentinel: {line}: {note}")
            cli.mutate(p, tid, put, "lane_alarm", {"kind": kind}, wait=5)  # a busy project lock never stalls the watch
            return "done"
        return act
    return {"lane stalled": change("urgent, so the runner takes it first", urgent=True),
            "review rounds": change("fix the whole class each finding names (siblings, callers, the same fault elsewhere) and "
                                    "check the diff against every earlier finding before the next return"),
            "spend past budget": lambda kind, line: "done"}


def lane_taken(p, tid, keep):
    """T-7161: undo lane_remedies' raise. keep: somebody set the priority since, so only the mark goes."""
    from sampo import cli, core as c
    if (b := c.find_brief(p, tid)) is None or "raised_from" not in b.meta:
        return

    def put(b):
        old = b.meta.pop("raised_from", None)
        if old and not keep and b.priority == "urgent":
            b.meta["priority"] = old
    cli.mutate(p, tid, put, None, wait=5)


def default_sentinel(p, unit=UNIT, lead=None, land_pid=None, land_ticks=None):
    """The sentinel for a project: its land and runner logs, its pause, its open queue, the land process (the --land-pid
    given, else the one the running ship's marker names), and the bus to its lead. land_ticks is that process's start
    time as the caller read it with its pid (--land-ticks, T-9903); without it the start is read now, which a number
    reused before this call would fool."""
    from sampo import bus, core as c
    logs = c.state_dir()
    if land_pid and land_ticks is None:
        land_ticks = c.proc_ticks(land_pid)  # T-5985: pid AND start time, a reused pid is not the land
    land_ticks = int(land_ticks or 0)
    # a land that is not running when the sentinel starts (ticks 0) is not alive: same_process would fall back to the pid alone
    s = Sentinel(
        os.path.join(logs, "sentinel", f"{p.slug}.json"), events=os.path.join(p.dir, "ledger.jsonl"), accepts=lambda: _live_accepts(p),
        land_log=os.path.join(p.dir, "land.log"), hooks_log=os.path.join(logs, "logs", "hooks.log"), unit=unit,
        paused=lambda: bool(c.panicked() or c.read_meta(p).get("paused")),
        open_queue=lambda: any(b.status not in c.CLOSED for b in c.load_briefs(p)),
        land_alive=(lambda: land_ticks > 0 and c.same_process(land_pid, land_ticks)) if land_pid
        else (lambda: _marker_land_alive(p)),
        lead=lead or (lambda: lead_sid(p.slug)),
        send=lambda to, text: bus.send(to, text, kind="note", sender="sentinel"),
        runnable=lambda: _has_runnable(p),
        restart_held=lambda: _restart_held(p),
        # T-14233: the selected lead can be inferred or supplied by --lead without a
        # lead environment variable. Leave the mail queued until its watcher is ready.
        wake=bus.watched)
    s.remedies.update(lane_remedies(p))
    s.taken = lambda tid, keep: lane_taken(p, tid, keep)
    s.raised = lambda: [b.id for b in c.load_briefs(p) if b.meta.get("raised_from")]
    return s


def _restart_held(p):
    """Only for a stopped unit. A detached runner may already own the project."""
    from sampo import core as c, lanes
    return bool(lanes.automatic_start_hold(p) or c.lock_held(os.path.join(p.dir, "run.lock")))


def _has_runnable(p):
    """T-6475: whether the queue holds a task a run would take now, by the same picker the run uses (not a guess)."""
    from sampo import serve as sv
    return sv._next_runnable(p, set(), set()) is not None


def cmd_pipewatch(args):
    """sampo pipewatch run|once|status: the watcher loop, one pass (prints what it found), or the state it keeps.
    (The verb is pipewatch: `sampo sentinel` is the older re-run-checks verb, T-7060.)"""
    from sampo import cli
    if args.land_pid is not None and not 1 <= args.land_pid <= 2 ** 22:  # 0 signals our process group; past the pid range is no pid
        print("sampo pipewatch: --land-pid must be a process id (1 to 4194304)", file=sys.stderr)
        return 2
    if getattr(args, "land_ticks", None) is not None and getattr(args, "land_pid", None) is None:
        print("sampo pipewatch: --land-ticks goes with --land-pid", file=sys.stderr)
        return 2
    p = cli.resolve(args)
    if getattr(args, "service", None):
        return _cmd_service(args.service, p)
    s = default_sentinel(p, unit=args.unit, lead=(lambda: args.lead) if args.lead else None,
                         land_pid=getattr(args, "land_pid", None), land_ticks=getattr(args, "land_ticks", None))
    if args.action == "status":
        out = s.status()
        print(json.dumps(out, indent=1) if args.json else
              f"sentinel: {out['polls']} polls, lead {out['lead'] or 'none'}, open {len(out['open'])}, "
              f"held {out['held']}, pending wake {out['pending_wake']}")
        return 0
    if args.action == "once":
        r = s.poll()
        print(json.dumps(r, default=str, indent=1))
        return 0
    s.run()
    return 0


# ---------------------------------------------------------------- the watcher's own unit (T-7061)

SVC_MARK = "# Managed by Sampo (sampo pipewatch --service); `sampo pipewatch --service off` removes it"


def service_name(slug):
    return f"foreman-sentinel-{slug}.service"


def _service_path(slug):
    from sampo import serve as sv
    return os.path.join(sv.unit_dir(), service_name(slug))


def _service_text(p):
    """The watcher's unit: it runs `sampo pipewatch run` for the project, names the runner unit it watches, and is
    restarted always (a watcher that stops is the failure it exists to catch). serve's helpers write its lines."""
    from sampo import core as c, serve as sv
    if re.search(r"[\x00-\x1f]", p.root + c.foreman_home()):  # T-8411: the home is a line of the unit too
        raise c.PolicyError(f"sampo pipewatch --service can't run in a path with control characters: {p.root!r} or the Sampo home")
    if not shutil.which("sampo", path=sv.unit_path(p.root)):  # T-9443: the PATH the unit gets, so refuse now
        raise c.PolicyError("sampo pipewatch --service needs sampo on this shell's PATH: the unit finds it there at every start")
    exe = [shutil.which("env") or "/usr/bin/env", "sampo", "pipewatch", "run", "-p", p.slug,
           "--unit", sv.run_unit_name(p.slug)]
    env = [f'Environment="PATH={sv._path_env(p.root)}"']
    for var in ("FOREMAN_HOME", "FOREMAN_STATE"):  # the state folder this shell resolves, or the unit reads another one
        if os.environ.get(var):
            env.append(sv._env_word(var, os.environ[var]))
    return "\n".join([
        SVC_MARK, f"{sv.HOME_TAG}{c.foreman_home()}", "[Unit]",
        f"Description=Sampo sentinel: watches the queue runner of {p.root.replace('%', '%%')}",
        "StartLimitIntervalSec=0", "",  # no start limit: a watcher that stops must come back
        "[Service]", "Type=simple", f"WorkingDirectory={p.root.replace('%', '%%')}", *env,
        "ExecStart=" + " ".join(map(sv._arg, exe)),
        "StandardOutput=journal", "StandardError=journal",
        "Restart=always", f"RestartSec={sv.RESTART['delay_s']}", "",
        "[Install]", "WantedBy=default.target", ""])


def _service_ours(text):
    from sampo import core as c, serve as sv
    return bool(text) and SVC_MARK in text and f"\n{sv.HOME_TAG}{c.foreman_home()}\n" in text


def _service_state(name):
    from sampo import serve as sv
    r = sv._systemctl("is-active", name, check=False)
    if r.returncode == 124:  # systemd did not answer: a running unit must not read as stopped (T-9443)
        return "unknown"
    return r.stdout.strip() or "inactive"


def service_on(p):
    """Write, enable and start the project's watcher unit (enabled, so it comes back after a reboot). Refused while
    the unit is active. Returns whether linger is on (the unit then survives logout)."""
    from sampo import core as c, serve as sv
    name, path = service_name(p.slug), _service_path(p.slug)
    if (state := _service_state(name)) == "unknown":
        raise c.PolicyError(f"systemd did not say whether {name} runs: nothing was started; try again", then=f"systemctl --user status {name}")
    if state in sv.RUN_ACTIVE:
        raise c.PolicyError(f"{name} is already watching {p.slug}'s queue: sampo pipewatch --service off stops it first")
    if os.path.exists(path) and not _service_ours(sv._read(path)):
        raise c.PolicyError(f"{path} is another Sampo install's unit: it is left alone")
    text = _service_text(p)  # built first: a refused flag writes nothing
    os.makedirs(os.path.dirname(path), exist_ok=True)
    c.write_atomic(path, text)
    try:
        sv._systemctl("daemon-reload")
        sv._systemctl("enable", "--now", name)
    except c.PolicyError:  # a unit systemd can't load must not be left behind (T-8411: its enable link too)
        sv._systemctl("disable", "--now", name, check=False)
        if os.path.exists(path):
            os.remove(path)
        sv._systemctl("daemon-reload", check=False)
        raise
    return bool(sv._linger() or (sv._loginctl("enable-linger") is not None and sv._linger()))


def _owned_service(path):
    """Only regular files carrying the exact generated header for this install, never links or look-alikes."""
    from sampo import core as c, serve as sv
    if os.path.islink(path) or not os.path.isfile(path):
        return False
    try:
        return (sv._read(path) or "").startswith(f"{SVC_MARK}\n{sv.HOME_TAG}{c.foreman_home()}\n")
    except UnicodeError:
        return False


def service_units():
    """Map this install's locally generated watcher slugs to their unit files."""
    from sampo import serve as sv
    out = {}
    try:
        with os.scandir(sv.unit_dir()) as entries:
            for entry in entries:
                match = re.fullmatch(r"foreman-sentinel-([\w.-]+)\.service", entry.name)
                if match and _owned_service(entry.path):
                    out[match[1]] = entry.path
    except FileNotFoundError:
        pass
    return dict(sorted(out.items()))


def _stop_service(slug):
    from sampo import core as c, serve as sv
    name, path = service_name(slug), _service_path(slug)
    if not os.path.lexists(path):
        return []
    if not _owned_service(path):
        raise c.PolicyError(f"{path} is not this Sampo install's unit: it is left alone")
    result = sv._systemctl("disable", "--now", name, check=False)
    if result.returncode:
        raise c.PolicyError(f"Could not disable {name}, keeping its unit file for retry: {result.stderr.strip()[:300]}")
    if os.path.lexists(path):
        if not _owned_service(path):
            raise c.PolicyError(f"{path} changed during disable: it is left alone")
        os.remove(path)
    sv._systemctl("daemon-reload", check=False)
    return [f"stopped and removed {name}"]


def service_off(p):
    """Stop, disable and remove the project's watcher unit. Returns what it did ([] when there was none)."""
    return _stop_service(p.slug)


def stop_all():
    """Disable this install's watchers before uninstall removes the runners they supervise."""
    return [line for slug in service_units() for line in _stop_service(slug)]


def service_status(p):
    from sampo import serve as sv
    name = service_name(p.slug)
    if not os.path.exists(_service_path(p.slug)):
        return f"{name}: not installed"
    active = sv._systemctl("is-active", name, check=False).stdout.strip() or "inactive"
    enabled = sv._systemctl("is-enabled", name, check=False).stdout.strip() or "disabled"
    return f"{name}: {active}, {enabled}"


def _cmd_service(action, p):
    """sampo pipewatch --service on|off|status (T-7061): the watcher's unit, enabled, restarted always."""
    from sampo import core as c, serve as sv
    if action == "status":
        print(service_status(p))
        return 0
    if action == "off":
        print("\n".join(service_off(p)) or f"No sentinel unit for {p.slug}.")
        return 0
    if c.panicked():
        raise c.PolicyError(c.PAUSED)
    lingering = service_on(p)
    print(f"Sentinel for {p.root}: {service_name(p.slug)} runs pipewatch, restarts always and comes back after a reboot.\n"
          + ("It survives logout and reboot (linger is on).\n" if lingering else
             "Warning: linger is off and couldn't be turned on, so the unit stops when you log out; an admin "
             f"can run `loginctl enable-linger {os.environ.get('USER') or os.getuid()}`.\n")
          + "Status: sampo pipewatch --service status · Stop: sampo pipewatch --service off")
    return 0
