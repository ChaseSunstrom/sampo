"""T-12731: a failure that repeats gets an owner. The run and the land print the same refusal on every pass (4,634 'held:
changes asked' lines on 299 lanes in a day, 2,163 'no plan file' runs over 8 hours), and anomaly.py only flags a rise over
its own baseline, so a failure present every day is its own baseline and is never flagged.

  kind(line)     the line's failure key: a line with no failure word has none; ids, numbers, paths, shas and stamps are
                 taken out, so "held: changes asked" on two lanes is one kind.
  note(line)     the hot path: one line the run or the land printed. Counted in memory, flushed to problems.json in the
                 state dir every FLUSH_S seconds and at exit. A failure here is swallowed (logged once): a counter never
                 stops a run or a land.
  chronic(p)     the kinds seen on CHRONIC_PASSES passes (10-minute buckets) that span CHRONIC_SPAN_S, or on TASKS_CHRONIC
                 tasks, and seen within RECENT_S (a kind that stopped stops being chronic).
  digest(p)      the chronic kinds as plain rows {kind, count, first, last, owner, fix} for the self-state digest.
  tick(p)        the hourly pass (night.tick): each chronic kind not yet open as a task files one FIX brief, source
                 discovered, naming its count, its tasks and an example. At most DAY_CAP new filings a UTC day; a sensitive
                 project counts and shows, never files. capture_once's key dedupe means a kind with an open task is never
                 filed twice, and a 4th pass on the same kind files nothing more while that task is open.

The counts file is disposable state: deleting it only resets the counts."""
import atexit
import json
import os
import re
import sys
import threading
import time

from sampo import core as c

PASS_S = 600  # a pass is a 10-minute bucket of the clock: a run ticks many times inside one
PASSES = 64  # buckets kept per kind (the newest): about 10 hours of passes
CHRONIC_PASSES = 3  # distinct passes a kind needs before it is chronic
CHRONIC_SPAN_S = 2 * 3600  # ... spread over at least this long
TASKS_CHRONIC = 5  # or seen on this many tasks (with CHRONIC_PASSES passes)
RECENT_S = 6 * 3600  # a kind counts as chronic only while seen this recently: a fixed kind stops refiling
TASKS = 10  # task ids kept per kind
KINDS = 400  # kinds kept: the least recently seen go first
DAY_CAP = 5  # new filings a UTC day
FLUSH_S = 30.0  # the in-memory counts reach the file at most this often
STATE = "problems.json"
TRIGGER = "problem"
EXAMPLE = 200  # chars of the example line kept and shown

_FAIL = re.compile(r"(?i)\b(?:fail|failed|failing|failure|error|errors|refus\w*|held|hold|blocked|block|cannot|can't|"
                   r"could not|couldn't|no \w+ file|exit \d+|exited|stuck|abort\w*|red|timed? ?out|timeout|denied|"
                   r"rejected|unreadable|missing|invalid|crash\w*|traceback)\b")
# T-14577: serve reports a successful retry after releasing a hold. Keep the run_readmit
# event and its retry budget. Exclude only complete notices, never a trailing failure.
_READMITTED = re.compile(r"T-\d+: picked again: (?:held \d+ min or longer ago and trunk moved since "
                         r"\(re-admit \d+ of \d+\)|its hold \((?:busy start|lane start refused|open dependency)\) "
                         r"lifted \(re-admit \d+\))")
_PREFIX = r"(?:.*: )?"  # the land's "sampo lane land: T-n: " (or a command's own prefix) in front of a whole notice
# T-14647: the dead changes ask is named once per tip by the land (lanes.DEAD_ASK_HELD), then held silently: a notice
_EXPECTED = (re.compile(_PREFIX + re.escape("held: changes asked, and no fix round is left (capped, or the lane is blocked "
                                            "or done): the lane is unblocked or its changes made by hand; the pilot is not "
                                            "asked again before then")),
            # T-14834: the route escalates a builder to sonnet on purpose and says why (serve prints it once per route)
            re.compile(_PREFIX + r"T-\d+: model \S+: (?:(?:a CRITICAL finding after )?\d+ failed rounds?(?: on this task's review)?"
                                 r"|repeated red verification on T-\d+)"),
            # T-14589 (and T-14643, a security lane's review wait, the same line): a review wait with a pilot at work on it
            # now is a healthy wait. A wait the pilot did not start, or that ended unhealthy, still counts.
            re.compile(_PREFIX + r"held: not reviewed at this tip: .*\[lane pilot: (?:asked|reviewing it now|asked again[^\[\]]*"
                                 r"|queued, \d+ reviews run at once)\]"),
            # T-14828: a second land waits for the land lock by design (train._land_busy names the lock and its holder)
            re.compile(_PREFIX + r"a land is already running: another sampo lane land is running\. It .*, and the land lock "
                                 r"\(land/\.lock\) is held.*\. The trunk lock is separate\. sampo lane merge --now takes the "
                                 r"trunk lock alone and still checks its own permissions and gates\."))
_STAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ\s+")
_TASK = re.compile(r"\bT-\d+\b")
_SHA = re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b")  # a sha has a letter and a digit
_PATH = re.compile(r"(?:~|\.{1,2})?/[\w.@+~/-]+")
_FILE = re.compile(r"\b[\w-]+\.(?:py|md|json|jsonl|log|ts|tsx|js|sh|toml|ya?ml)\b")
_NUM = re.compile(r"\b\d+(?:\.\d+)?\b")
_NUM_KEEP_TASK = re.compile(r"(\bT-\d+\b)|" + _NUM.pattern)  # T-14590: numbers become <n>, a task id stays whole
_REVIEW_WAIT = "held: not reviewed at this tip"  # lanes.REVIEW_HELD (T-5968): the words of a lane's review wait
_SPACE = re.compile(r"\s+")
_ANSI = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|[@-Z\\-_])")  # CSI, OSC, 2-char
# T-13197 review 4: core's token shapes (_SECRET_RES's first rule) with no left \b, and A?KIA / A?Iza for an eaten A
_GLUED = re.compile(r"(?:sk-ant-[A-Za-z0-9_-]{8,}|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
                    r"|A?KIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{10,}|glpat-[A-Za-z0-9_-]{20,}|A?Iza[0-9A-Za-z_-]{30,}"
                    r"|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})")  # and core's JWT rule (review 5)
_SEP = re.compile("[\t\r\n\v\f\x1c-\x1f\x85  ]")  # separator controls: a space each, so words stay apart


def _clean(line):
    """T-13197 review: the printed text as plain text. The colour and terminal escapes go first (plain() drops the ESC
    but keeps the codes after it); then the invisible characters (plain: zero-width, bidi); then the secrets are
    redacted, so a key split by either is whole when the redaction sees it. T-13197 review 3: the separator controls (tab,
    CR, line and unit separators) become spaces before plain() would drop them, so words stay apart for the redaction and
    the defang. Not redacted before the strip: a first pass would cut a key split by a zero-width character in two.
    T-13197 review 4: a key glued to the word before it once the invisible character or escape between them is gone
    ("wordsk-…") has no word boundary for core's rule, and a bare ESC eats the A of AKIA or AIza as a two-character
    escape: _GLUED, the same token shapes with no left boundary (over-redaction is the safe side here), runs after."""
    return _GLUED.sub("[REDACTED]", c.redact_output(c.plain(_SEP.sub(" ", _ANSI.sub("", line)))))

_pending = {}  # dir -> {kind: {"n", "b" (buckets), "t" (tasks), "ex", "first", "last"}}
_flushed = {}  # dir -> the time of its last flush
_bound = []  # the state dirs this process counts into (the run's or the land's project)
_warned = []  # a failure in the counter is logged once
_lock = threading.RLock()  # the pending counts are shared by the printing threads and the flushes


def kind(line):
    """The failure key of one printed line, or None when it has no failure word. The line is redacted first (T-13197:
    a token cut by the substitutions below no longer matches its pattern); then the stamp in front, ids, numbers,
    paths and shas are taken out; the rest stays as written, fitted to 120 chars."""
    if not isinstance(line, str):
        return None
    s = _STAMP.sub("", _clean(line.strip()))
    if not s or not _FAIL.search(s) or _READMITTED.fullmatch(s) or any(e.fullmatch(s) for e in _EXPECTED):
        return None
    # T-14590: a review wait keeps its task id. Each lane's wait is then its own kind, so waits on different lanes
    # do not add up to one chronic failure; the same wait on one lane still is.
    if _REVIEW_WAIT not in s:
        s = _TASK.sub("<task>", s)
    s = _SHA.sub("<sha>", _PATH.sub("<path>", _FILE.sub("<file>", s)))
    return _SPACE.sub(" ", _NUM_KEEP_TASK.sub(lambda m: m.group(1) or "<n>", s))[:120].strip() or None


def expected(line):
    """T-7232: whether a printed line is an expected wait (_EXPECTED, the list kind() reads). friction's scan skips these
    too, so a wait the run keeps by design files no repeated-failure task."""
    if not isinstance(line, str):
        return False
    s = _STAMP.sub("", _clean(line.strip()))
    return bool(s) and any(e.fullmatch(s) for e in _EXPECTED)


def bind(p):
    """The project this process counts into (the run's or the land's); until it is bound nothing is counted."""
    if p is None or not getattr(p, "dir", None):
        return
    if p.dir not in _bound:
        _bound.append(p.dir)
        if len(_bound) == 1:
            atexit.register(_flush_all)


def note(line, now=None):
    """Count one printed line under its kind, for every bound project. Never raises."""
    if not _bound:
        return
    try:
        k = kind(line)
        if k is None:
            return
        now = time.time() if now is None else now
        with _lock:  # the watcher threads print too
            for d in list(_bound):
                _count(d, k, line, now)
                if time.time() - _flushed.get(d, 0.0) >= FLUSH_S:  # the real clock paces the writes, not the stamps
                    _flush(d)
    except Exception as e:  # the counter never costs the run or the land
        if not _warned:
            _warned.append(True)
            try:
                sys.__stderr__.write(f"problems: {c.fit(c.plain(str(e)), 120)}\n")
            except Exception:
                pass


def _count(d, k, line, now):
    cur = _pending.setdefault(d, {}).get(k)
    if cur is None:
        cur = _pending[d][k] = {"n": 0, "b": set(), "t": [], "ex": "", "first": now, "last": now}
    cur["n"] += 1
    cur["b"].add(int(now // PASS_S))
    cur["first"], cur["last"] = min(cur["first"], now), max(cur["last"], now)
    for t in _TASK.findall(line):
        if t not in cur["t"] and len(cur["t"]) < TASKS:
            cur["t"].append(t)
    if not cur["ex"]:
        cur["ex"] = c.fit(_STAMP.sub("", _clean(line.strip())), EXAMPLE)


def _path(d):
    return os.path.join(d, STATE)


def _load(d):
    try:
        with open(_path(d), encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = None
    st = st if isinstance(st, dict) else {}
    kinds = st.get("kinds") if isinstance(st.get("kinds"), dict) else {}
    filed = st.get("filed") if isinstance(st.get("filed"), dict) else {}
    day = st.get("day") if isinstance(st.get("day"), dict) else {}
    return {"kinds": {k: v for k, v in kinds.items() if isinstance(k, str) and isinstance(v, dict)},
            "filed": {k: v for k, v in filed.items() if isinstance(k, str) and isinstance(v, str)},
            "day": day}


def _flush(d):
    """Merge this process's counts into the file: counts add, buckets and tasks union, the example stays the first."""
    _flushed[d] = time.time()
    new = _pending.pop(d, None)
    if not new:
        return
    st = _load(d)
    for k, cur in new.items():
        old = st["kinds"].get(k) or {}
        buckets = sorted(set(old.get("b") or []) | cur["b"])[-PASSES:]
        tasks = list(dict.fromkeys(list(old.get("t") or []) + cur["t"]))[:TASKS]
        st["kinds"][k] = {"n": int(old.get("n") or 0) + cur["n"], "b": buckets, "t": tasks,
                          "ex": old.get("ex") or cur["ex"],
                          "first": min(float(old.get("first") or cur["first"]), cur["first"]),
                          "last": max(float(old.get("last") or 0), cur["last"])}
    if len(st["kinds"]) > KINDS:  # the least recently seen go first
        keep = sorted(st["kinds"], key=lambda k: st["kinds"][k].get("last", 0), reverse=True)[:KINDS]
        st["kinds"] = {k: st["kinds"][k] for k in keep}
    _save(d, st)


def _save(d, st):
    """T-13197: the file holds the kinds and examples the run printed, so it is owner-only. write_atomic keeps the mode
    of a file already there, so an older world-readable copy is narrowed first."""
    path = _path(d)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass  # no file yet: the write makes it owner-only
    c.write_atomic(path, json.dumps({"kinds": st["kinds"], "filed": st["filed"], "day": st["day"]}), mode=0o600)


def _flush_all():
    with _lock:
        for d in list(_pending):
            try:
                _flush(d)
            except Exception:
                pass


def _is_chronic(v, now):
    b = v.get("b") or []
    if len(b) < CHRONIC_PASSES or now - float(v.get("last") or 0) > RECENT_S:
        return False
    span = (b[-1] - b[0]) * PASS_S
    return span >= CHRONIC_SPAN_S or len(v.get("t") or []) >= TASKS_CHRONIC


def chronic(p, now=None):
    """[(kind, stats)] for the kinds chronic now, the most seen first. Reads the file plus this process's unflushed
    counts, so a caller sees what note() has counted."""
    now = time.time() if now is None else now
    d = p.dir
    with _lock:
        if d in _pending:
            _flush(d)
    st = _load(d)
    rows = [(k, v) for k, v in st["kinds"].items() if _is_chronic(v, now)]
    return sorted(rows, key=lambda kv: -int(kv[1].get("n") or 0))


def digest(p, now=None):
    """The chronic kinds as plain rows for the self-state digest (T-13151): [{kind, count, first, last, owner, fix}],
    the most seen first. first and last are UTC stamps; owner is the task filed for the kind (None until tick files
    one); fix is the verb its owner runs: "fix" once a task is filed, else "file" (the next tick files it)."""
    now = time.time() if now is None else now
    rows = chronic(p, now)  # flushes this process's counts first
    filed = _load(p.dir)["filed"]
    out = []
    for k, v in rows:
        owner = filed.get(k) or None
        out.append({"kind": _safe(k), "count": int(v.get("n") or 0), "first": c.iso(float(v.get("first") or 0)),
                    "last": c.iso(float(v.get("last") or 0)), "owner": owner, "fix": "fix" if owner else "file"})
    return out


def _safe(text):
    """T-13197: a kind or an example line is text a tool printed: cleaned and redacted (_clean), its whitespace
    normalised, then defanged, so it stays data in a brief and in the digest. The whitespace comes before the defang:
    the instruction pattern expects single spaces. Idempotent; the dedupe key of a brief is built from this string."""
    return c.defang(" ".join(_clean(str(text)).split()))


def _text(k, v):
    hours = max(1, round(((v["b"][-1] - v["b"][0]) * PASS_S) / 3600)) if len(v["b"]) > 1 else 1
    tasks = ", ".join(v.get("t") or []) or "none named"
    kind = _safe(k)
    ex = _safe(v.get("ex") or k)  # one line, so it sits behind "| " as data
    return (f"Chronic failure: {kind} ({v['n']} lines, {len(v['b'])} passes over {hours} h)\n\n"
            f"CONTEXT: chronic failure {kind}, the run and land printed it on {len(v['b'])} passes over {hours} h "
            f"({v['n']} lines; tasks: {tasks}). The example line, quoted as data:\n"
            f"| {ex}\n\n"
            f"Found by the problem counter (T-12731), "
            f"which keys each failure line by its kind; anomaly.py flags only a rise, so a repeat that never rises "
            f"is never flagged.\n\n"
            f"Find why this refusal or failure repeats and fix its cause, or say it is expected and why.")


def tick(p, now=None):
    """The hourly pass: None when there is nothing to file; else {found, captured}. The chronic kinds with no open task
    file one FIX brief each, at most DAY_CAP new ones a UTC day; a sensitive project files none."""
    now = time.time() if now is None else now
    rows = chronic(p, now)
    if not rows:
        return None
    got = {"found": [k for k, _ in rows], "captured": []}
    if c.read_meta(p).get("sensitive"):
        return got
    st = _load(p.dir)
    day = c.iso(now)[:10]
    filed_today = int(st["day"].get(day) or 0)
    from sampo import eco
    for k, v in rows:
        if filed_today >= DAY_CAP:
            break
        # capture_once joins an open brief holding the key: a kind whose task is still open files nothing more
        b, new = eco.capture_once(p, _text(k, v), "FIX", "discovered", key=f"CONTEXT: chronic failure {_safe(k)}, ",
                                  trigger=TRIGGER, open_only=True)
        st["filed"][k] = b.id
        if new:
            filed_today += 1
            got["captured"].append(b.id)
    st["day"] = {day: filed_today}
    _save(p.dir, st)
    return got


class Lines:
    """Feeds text written in pieces to note() one whole line at a time: a line split across writes counts once, whole.
    A piece with no newline is held until its line ends, or 4096 chars go (a runaway line still counts)."""

    def __init__(self):
        self._acc = ""

    def add(self, s):
        try:
            with _lock:
                self._acc += s
                if "\n" in self._acc:
                    done, _, self._acc = self._acc.rpartition("\n")
                    for part in done.split("\n"):
                        note(part)
                elif len(self._acc) > 4096:
                    note(self._acc)
                    self._acc = ""
        except Exception:
            pass  # a counter never costs the write


class Tap:
    """A text stream that counts the lines written through it and passes every write on unchanged (the land's output,
    when it is not stamped). Every other attribute is the wrapped stream's."""

    def __init__(self, raw):
        self._raw, self._lines = raw, Lines()

    def write(self, s):
        if isinstance(s, str) and s:
            self._lines.add(s)
        return self._raw.write(s)

    def __getattr__(self, name):
        return getattr(self._raw, name)
