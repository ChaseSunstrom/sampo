"""T-12175: commitments are kept, not captured. A turn-ending reply's promises (its closing Next: line and its first-person
future sentences: I'll, I will, I'm going to) become rows of commitments.jsonl, each bound to the task it names
(a T-id with acceptance criteria, or a job registered in sampo jobs and still running, T-12175). A job row is kept when
the job ends with exit 0 on or before its deadline. A row is kept when its task is done on or before its deadline, and
broken when the deadline passes otherwise. A broken or overdue row's task is the first thing `sampo next` and the runner take.
A FIX or PERF that names a metric (`metric`, `expect` on the task, write-once after the close) has its before value read by
Sampo when the metric is set (set_reading), or else on the task's base tree at the close (_base_reading); the close is read
again a day later by the steer meter's pass; a number that did not move the expected way reopens the task. Write-once rows, folded on read;
a read takes the file's last MB only. Nothing here calls a model, and the Stop hook path spawns no process."""
import bisect
import datetime
import hashlib
import json
import os
import re
import sys
import uuid

from sampo import core as c

LEDGER = "commitments.jsonl"
LEDGER_TAIL = 1 << 20      # a read takes the file's last MB (a fold is bounded, one tail read per hook)
DEFAULT_S = 2 * 3600       # the deadline of a commitment the text names no time for
MAX_S = 24 * 3600          # the longest a named time may reach
WINDOW_DAYS = 7            # the status line's window
FIX_S = 86400              # a fix is read again this long after it closed
PERF_TYPE = "PERFORMANCE"  # the task type a PERF tag is stored as (core.WORK_TAGS)
FIX_TYPES = ("FIX", PERF_TYPE)
EXPECT = ("lower", "higher", "zero")
RANK_SAID = 1000000        # a broken or overdue commitment ranks before every concern (concern_rank: most said first)
ASK_S = 3600               # T-12266: an ask's probe runs again this long after its last run (green or red)
PROBE_MAX = 5              # the most asks one pass probes: a pass is a bounded number of subprocesses
PROBES = "commitments.probes.json"  # the last probe pass's answer: the ledger's size and mtime, the next probe due
_ASK_LINE = re.compile(r"(?m)^\s*(?:FIX|FEATURE|CLEAN|PERF|SECURITY|RESEARCH)[!?]?:|^\s*PROBE:")  # an intake block or a PROBE line
_PROBE_LINE = re.compile(r"(?m)^\s*PROBE:\s*(\S.*?)\s*$")

_FUTURE = re.compile(r"(?i)\b(?:I(?:['’]ll| will)|I(?:['’]m| am) going to)\s+"
                     r"(?!(?:note|mention|say|ask|point out|add that)\b|be honest[ \t]*[:,])[^.\n!?]{4,160}")
_OFFER = re.compile(r"(?i)(?:if|want|would|could|happy|can|shall|like)\b")  # T-0908: "If you want, I'll also…" (at a sentence's start)
_CONDITIONAL = re.compile(r"(?i)\bif you\b|\bunless\b|\b(?:when|once) (?:the|all|this|that|it) (?:gates?|tests?|checks?|suite|"
                          r"build|ci|review|pass|passes|lands?)\b")  # a gate's claim still to come (T-2032)
_NOTHING = re.compile(r"(?i)^(?:none\b|nothing\b|n/a\b|-$|waiting\b)|\bwaiting (?:on|for)\b")  # no future action: an answer
_NEXT = re.compile(r"(?i)^[\s>*_#-]*next\b[\s*_]*[:：][\s*_]*(\S.*)$")
_TASK = re.compile(r"\bT-\d{3,6}\b")
_JOB = re.compile(r"(?i)\b(?:job|agent|bg)-(?=[0-9a-z]*\d)[0-9a-z]{3,}\b")
_IN = re.compile(r"(?i)\bin (\d{1,3})\s*(minutes?|mins?|m|hours?|hrs?|h)\b")
_BY = re.compile(r"\bby (\d{1,2}):(\d{2})\s*(?:UTC|Z)\b")
_NUM = re.compile(r"-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|-?\d+(?:\.\d+)?")  # 1,234 is one number (T-12175 round 5)


def _epoch(ts):
    t = c.parse_ts(ts) if isinstance(ts, str) else None
    return t.timestamp() if t else None


def _now(now=None):
    return now if now is not None else c.clock()


def _stamp(dt):
    return c.iso(dt.timestamp())  # an aware UTC time, in core's one format


def _whole_ids(text, source, start):
    """T-12810. A length bound must not turn part of a task ID into another task's ID."""
    end = start + len(text)
    if end < len(source) and (source[end].isalnum() or source[end] == "_"):
        return re.sub(r"\bT-\d{1,6}\Z", "", text)
    return text


def _fit_ids(text, width):
    return text if len(text) <= width else _whole_ids(text[:width - 1], text, 0) + "…"


def complete_promise(match):
    """Finish a task number cut by a bounded matcher before binding or recording the text."""
    text = match.group()
    tail = re.search(r"\bT(?:-\d{0,6})?\Z", text)
    if tail:
        task = _TASK.match(match.string, match.start() + tail.start())
        if task:
            text = match.string[match.start():task.end()]
        else:
            text = _whole_ids(text, match.string, match.start())
    return text


def clip(text):
    return _fit_ids(c.plain(c.redact(" ".join(str(text).split()))).strip(" *_`"), 160)


_STATUS_LINE = re.compile(r"^\s*(?:[✓✗⚑◆⚠]|Changed:)")  # the reply's status lines, which may follow its closing Next:
_NEXT_LINE = re.compile(r"^\s*Next:")  # the closing line that names the next task (T-12810)
_CLOSING_SCAN = 8  # the closing line is looked for among the reply's last lines


def _closing_line(said):
    """The line the closing Next: is read from: the reply's last line that is neither blank nor a status line (✓ ✗ ⚑ ◆
    ⚠, Changed:), within the last few lines (T-12175 round 3)."""
    lines = said.rstrip().split("\n")
    i = len(lines) - 1
    while i > 0 and len(lines) - i < _CLOSING_SCAN and (not lines[i].strip() or _STATUS_LINE.match(lines[i])):
        i -= 1
    return lines[i], sum(len(line) + 1 for line in lines[:i])


def paragraph_bindings(said, briefs=None, p=None):
    """T-12810. Only one unambiguous task with unchecked work can supply a missing reference.
    Blank lines and the status footer separate paragraphs. Inspect criteria only for named ids."""
    named = set(_TASK.findall(said))
    if not named:
        return lambda text, start: None
    if briefs is None:
        briefs = c.named_briefs(p, named) if p else ()
    eligible = {b.id for b in briefs if b.id in named and b.status not in c.CLOSED
                and any(not a.checked for a in b.acceptance())}
    return _paragraph_lookup(said, eligible)


def _paragraph_lookup(said, eligible):
    """One explicit task or one in the same paragraph, with no guessing among multiple references."""
    starts, ids = [], []
    offset, paragraph = 0, None
    for line in said.splitlines(keepends=True):
        if not line.strip() or _STATUS_LINE.match(line):
            paragraph = None
            starts.append(offset)
            ids.append(set())
        else:
            if paragraph is None:
                paragraph = set()
                starts.append(offset)
                ids.append(paragraph)
            paragraph.update(_TASK.findall(line))
        offset += len(line)

    closing = next((set(_TASK.findall(line)) for line in reversed(said.splitlines()) if _NEXT_LINE.match(line)), set())

    def lookup(text, start):
        explicit = named_in_promise(text, said, start)  # T-14378: the promise's own words name the task
        # T-12810: a promise with no task in its own paragraph binds to the reply's Next: line, which a blank line may set apart
        choices = explicit or ids[bisect.bisect_right(starts, start) - 1] or closing
        return next(iter(choices)) if len(choices) == 1 and choices <= eligible else None
    return lookup


def named_in_promise(text, said, start):
    """T-14378: the task ids the promise's own words name, not the paragraph it sits in."""
    return set(_TASK.findall(_whole_ids(text, said, start)))


_FILLER = {"that", "this", "with", "from", "will", "also", "then", "they", "have", "been", "into", "there", "again", "later",
           "about", "make", "sure", "next", "tomorrow"}


def _stems(text):
    """T-14378: the content words of a promise or a criterion, each cut to four letters so a test and its tests match."""
    return {w[:4] for w in re.findall(r"[a-z0-9]+", str(text).lower()) if len(w) >= 4 and w not in _FILLER}


def covers(text, criteria):
    """T-14378: whether an unchecked criterion shares a content word with the promise."""
    said = _stems(text)
    return any(said & _stems(getattr(a, "text", "")) for a in criteria if not a.checked)


def extract(msg, briefs=None):
    """The commitments a reply makes: the closing Next: line first, then its future sentences (four in all). Code
    blocks, offers ("if you want, I'll…"), conditionals ("if you…") and narration (note, mention, say, ask) are none."""
    said = re.sub(r"```.*?```", " ", msg or "", flags=re.S)  # a closed fence only: an unclosed one hides no promise (round 5)
    out = []
    bound = paragraph_bindings(said, briefs)

    def promise(text, start):
        clipped = clip(_whole_ids(text, said, start))
        tid = bound(text, start)
        if tid and not _TASK.search(clipped):
            suffix = f" [{tid}]"  # keep the link in a deferred record too
            return _fit_ids(clipped, 160 - len(suffix)) + suffix
        return clipped

    last, start = _closing_line(said)
    nm = _NEXT.match(last[:2000])
    if nm and not re.search(r"(?i)\bif you\b", nm.group(1)) and not _NOTHING.match(nm.group(1).strip()):
        out.append(promise(nm.group(1), start + nm.start(1)))
    for m in _FUTURE.finditer(said):
        if _OFFER.match(re.split(r"[.!?\n]", said[:m.start()])[-1].lstrip()) or _CONDITIONAL.search(m.group(0)):
            continue
        out.append(promise(complete_promise(m), m.start()))
    seen = []
    for t in out:
        if len(t) >= 4 and t.lower() not in [s.lower() for s in seen] and not _NOTHING.match(t):
            seen.append(t)
    return seen[:4]


def bind(text, briefs):
    """The first T-id the text names that has acceptance criteria (a task without criteria binds nothing), or None."""
    by = {b.id: b for b in briefs}
    return next((t for t in _TASK.findall(text) if t in by and by[t].acceptance()), None)


def _jobs(p):
    """This project's manual jobs (jobsreg.rows: state running, ended or gone, with its result and end)."""
    from sampo import jobsreg
    return [r for r in jobsreg.rows(p) if r.get("source") == "manual"]


def bind_job(text, jobs):
    """The id of a registered job the text names (by its name or its id) that is still running, or None: a name that
    nothing registered binds nothing (T-12175)."""
    for m in _JOB.finditer(text or ""):
        word = m.group(0).lower()
        for j in jobs:
            names = (str(j.get("name") or "").lower(), str(j.get("id") or "").lower(), f"job-{j.get('id')}".lower())
            if j.get("state") == "running" and word in names:  # T-12175: a registered id is bare hex, so `job-` + id counts too
                return j["id"]
    return None


def _job_of(p, text):
    """The running job the text names, or None. The job journal is read only when the text names a job-like word."""
    return bind_job(text, _jobs(p)) if _JOB.search(text or "") else None


def _job_states(p, ids):
    """{job id: [state, result]} as jobsreg shows them now ('missing' when it is pruned): a memo of these says when a
    job's exit must settle its promise (T-12175)."""
    live = {j["id"]: j for j in _jobs(p)}
    return {i: [live[i]["state"], live[i].get("result")] if i in live else ["missing", None] for i in ids}


def deadline(text, created):
    """The deadline stamp: 'in N minutes/hours' or 'by HH:MM UTC' the text names (at most MAX_S ahead), else 2 h."""
    secs = DEFAULT_S
    m = _IN.search(text)
    if m:
        n, unit = int(m.group(1)), m.group(2).lower()
        secs = n * (60 if unit.startswith(("m", "min")) else 3600)
    else:
        b = _BY.search(text)
        if b:
            at = created.replace(hour=int(b.group(1)) % 24, minute=int(b.group(2)) % 60, second=0)
            if at <= created:
                at += datetime.timedelta(days=1)
            secs = (at - created).total_seconds()
    return _stamp(created + datetime.timedelta(seconds=min(max(secs, 60), MAX_S)))


def _path(p):
    return os.path.join(p.dir, LEDGER)


def _read(p):
    """The ledger's rows (the last LEDGER_TAIL bytes); a torn or foreign line is skipped."""
    path, rows = _path(p), []
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            start = max(0, size - LEDGER_TAIL)
            f.seek(max(0, start - 1))
            on_line = start == 0 or f.read(1) == b"\n"  # a cut right after a newline splits no row (round 5)
            f.seek(start)
            data = f.read().decode("utf-8", errors="replace")
    except OSError:
        return rows
    lines = data.split("\n")
    if not on_line:
        lines = lines[1:]  # the first line is cut
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and isinstance(e.get("event"), str):
            rows.append(e)
    return rows


def _append(p, row):
    os.makedirs(p.dir, exist_ok=True)
    c.append_line(_path(p), json.dumps(row, ensure_ascii=False))


def _cid(sid, text, com):
    """The commitment's id: 16 hex of sha1(session, text, k), the first k (0..7) whose slot is free or holds this same
    text. A collision with another text moves to the next k, so no promise is dropped (T-12175 review)."""
    for k in range(8):
        cid = "C-" + hashlib.sha1(f"{sid}\0{text}\0{k}".encode("utf-8")).hexdigest()[:16].upper()
        if cid not in com or com[cid].get("text") == text:
            return cid
    return None


def fold(rows):
    """({id: commitment} with each row's later status folded in, {fix id: fix}). A bind event sets its task or its job."""
    com, fixes = {}, {}
    for r in rows:
        ev = r["event"]
        if ev == "commitment" and isinstance(r.get("id"), str):
            com.setdefault(r["id"], dict(r, status="open"))
        elif ev == "status" and r.get("id") in com:
            com[r["id"]].update(status=r.get("status"), settled=r.get("ts"), why=r.get("why"))
        elif ev == "bind" and r.get("id") in com and (r.get("task") or r.get("job")):
            com[r["id"]].update({k: r[k] for k in ("task", "job") if r.get(k)})
        elif ev == "fix" and isinstance(r.get("id"), str):
            fixes.setdefault(r["id"], dict(r))
        elif ev == "remeasure" and r.get("id") in fixes:
            fixes[r["id"]]["remeasured"] = r
    return com, fixes


def _aid(text, *, legacy=False):
    """Ignore prose case and punctuation, but keep the exact command that selects the test."""
    words = " ".join(re.findall(r"\w+", (text or "").lower()))
    if not legacy and (m := _PROBE_LINE.search(text or "")):
        words += "\0" + m.group(1)
    return "A-" + hashlib.sha1(words.encode("utf-8")).hexdigest()[:16].upper()


def asks_fold(rows):
    """{ask id: ask} for the 'ask', 'repeat' and 'probe' rows (T-12266): each ask with its repeats counted and its last
    probe folded in (verdict green, red or unrun, the time it last ran, and when its verdict last changed)."""
    asks = {}
    for r in rows:
        ev, aid = r["event"], r.get("id")
        if ev == "ask" and isinstance(aid, str):
            asks.setdefault(aid, dict(r, repeats=0, verdict=None, since=r.get("created")))
        elif ev == "repeat" and aid in asks:
            asks[aid]["repeats"] += 1
        elif ev == "probe" and aid in asks:
            a = asks[aid]
            if a.get("verdict") != r.get("verdict"):
                a["since"] = r.get("ts")
            a.update(verdict=r.get("verdict"), why=r.get("why"), probed=r.get("ts"))
    return asks


def note_ask(p, sid, text, now=None):
    """The prompt hook's part (T-12266): a user message with an intake block or a PROBE line is an ask. The first time, its
    row is written with its fix (the task the text names that has criteria) and its probe (the PROBE line, else that task's
    verify commands, run by probe_run). The same ask again is a repeat: it is counted, and a broken commitment is logged
    against its fix, so sampo next takes that fix first. File writes only: no subprocess, no model. Returns the id or None."""
    if not _ASK_LINE.search(text or ""):
        return None
    aid, ts = _aid(text), _stamp(_now(now))
    m = _PROBE_LINE.search(text)
    prior = _aid(text, legacy=True) if m else None
    # The first named task with criteria is the only possible binding. Snapshot it before the lock.
    b = next((x for x in c.named_briefs(p, _TASK.findall(text)) if x.acceptance()), None)
    probes = _snapshot(m.group(1) if m else None, b)
    summary = _PROBE_LINE.sub(" PROBE: [withheld]", text) if m and probes == [""] else text
    with c.lock(p.dir):
        asks = asks_fold(_read(p))
        # Keep the original ledger ID only when its frozen command is identical.
        if m and aid not in asks and asks.get(prior, {}).get("probes") == [m.group(1)]:
            aid = prior
        if aid in asks:
            a = asks[aid]
            times = a["repeats"] + 2  # the times asked, this one included (the first repeat makes it 2x)
            _append(p, {"event": "repeat", "id": aid, "session": sid, "ts": ts})
            if a.get("task"):
                cid = "C-" + hashlib.sha1(f"repeat\0{aid}\0{times}".encode("utf-8")).hexdigest()[:16].upper()
                _append(p, {"event": "commitment", "id": cid, "text": f"the ask came again ({aid}): {a.get('text') or ''}",
                            "session": sid, "created": ts, "deadline": ts, "task": a["task"], "status": "open", "ts": ts})
                _append(p, {"event": "status", "id": cid, "status": "broken",
                            "why": f"the ask came again, {times}x: its fix did not hold", "ts": ts})
            return aid
        tid = b.id if b else None
        _append(p, {"event": "ask", "id": aid, "text": clip(summary), "session": sid, "created": ts, "task": tid,
                    "probes": probes, "ts": ts})
    return aid


def _probe_text(cmd):
    """No subprocess on intake. A secret, partial command or shell expression is an unrun probe.
    The tracked-file validator still decides whether a retained command can run."""
    from sampo import workset
    if not isinstance(cmd, str) or not cmd.strip() or len(cmd) > workset.TEST_CHARS:
        return ""
    if workset.META_CHARS.intersection(cmd) or c.redact(cmd) != cmd:
        return ""
    return cmd


def _snapshot(probe, b):
    """The commands an ask's probe runs, fixed when the ask is recorded (T-12266 review): the user's PROBE line, else the
    verify command of each criterion of the task it names as it stands then (a criterion with none is '', which is refused
    at the run). A task a lane holds gives none: its builder can edit its criteria, and check_set's rule is that the lead
    sets the checks. No probe and no criteria: None, which is unprobed. probe_run runs only this snapshot, never the brief."""
    if probe:
        return [_probe_text(probe)]
    if b is None or not b.acceptance() or b.meta.get("lane") or b.meta.get("lane_branch"):
        return None
    return [_probe_text(c.verify_of(x.text)) for x in b.acceptance()]


def _run_probe(p, cmds):
    """(verdict, why, cmd): green when every command exits 0 on the running system, red when one does not, unrun when one is
    refused or cannot run. Red wins over unrun; an unrun probe never closes an ask. Each command runs as argv in the repo
    root with the metric's validator and scrubbed environment, never through a shell."""
    import shlex
    from sampo import concerns as cn
    red = refused = None
    for cmd in cmds:
        if not _probe_text(cmd):  # Includes legacy rows. Never echo withheld input in a new ledger record.
            refused = refused or ("", "refused: missing or unsafe probe")
            continue
        why = metric_refusal(p, cmd)
        if why:
            refused = refused or (cmd, f"refused: {why}")
            continue
        try:
            argv = shlex.split(cmd)
        except ValueError:
            refused = refused or (cmd, "the probe does not parse")
            continue
        out, err = cn._run_capped(argv, p.root, env=_scrubbed_env())
        if out is None:
            red = red or (cmd, c.redact(err) or "the probe exited non-zero")
    if red:
        return "red", red[1], red[0]
    if refused:
        return "unrun", refused[1], refused[0]
    return "green", "", (cmds[-1] if cmds else None)


def _reopen_for_ask(p, a, why):
    """A red probe reopens the task its ask names when that task is closed: the same task, planned again, its Log says why."""
    b = c.find_brief(p, a["task"])
    if b is None or b.status not in c.CLOSED:
        return
    b.append_log(f"ask {a['id']} probe red: {why}; reopened for the ask (its probe reads the running system)")
    b.meta["status"] = "planned"
    b.meta.pop("done_in", None)
    c.save_brief(p, b)


def _schedule_key(st):
    # The due list describes the snapshot read BEFORE the probes. Work can
    # arrive while they run. Tagging it with a later stat would hide that work
    # until an unrelated write. Replacements and old, unkeyed memos miss too.
    return [st.st_ino, st.st_size, st.st_mtime_ns]


def probe_run(p, now=None):
    """Runs the probe of each due ask on the running system (one not run within ASK_S, PROBE_MAX at most, oldest first),
    and writes a probe row per run. A red one reopens the task it names (_reopen_for_ask); due_links ranks that task first
    (_ask_late). Nothing is filed as a new task. Called by concerns.tick, the drive's pass; never on the Stop hook path.
    A pass with nothing due reads no ledger tail (PROBES memo). Returns [{id, task, verdict, why}] for the runs."""
    now_ts = _now(now).timestamp()
    st = _stat(p)
    if st is None:
        return []
    try:
        with open(os.path.join(p.dir, PROBES), encoding="utf-8") as f:
            memo = json.load(f)
    except (OSError, ValueError):
        memo = None
    if isinstance(memo, dict) and memo.get("ledger") == _schedule_key(st) \
            and (memo.get("next") is None or now_ts < memo["next"]):
        return []
    asks = asks_fold(_read(p))  # the snapshot each ask holds: the brief's criteria are never read here (T-12266 review)
    due = sorted((a for a in asks.values() if a.get("probes")
                  and now_ts >= (_epoch(a.get("probed")) or 0) + ASK_S), key=lambda a: _epoch(a.get("probed")) or 0)
    runs = []
    for a in due[:PROBE_MAX]:
        cmds = a["probes"]
        verdict, why, cmd = _run_probe(p, cmds)
        ts = _stamp(_now(now))
        with c.lock(p.dir):
            _append(p, {"event": "probe", "id": a["id"], "verdict": verdict, "why": why, "cmd": cmd, "ts": ts})
        a.update(verdict=verdict, probed=ts)
        if verdict == "red" and a.get("task"):
            _reopen_for_ask(p, a, why)
        runs.append({"id": a["id"], "task": a.get("task"), "verdict": verdict, "why": why})
    due_at = [(_epoch(a.get("probed")) or 0) + ASK_S for a in asks.values() if a.get("probes")]
    memo = {"ledger": _schedule_key(st), "next": min(due_at) if due_at else None}
    c.write_atomic(os.path.join(p.dir, PROBES), json.dumps(memo), durable=False)
    return runs


def scoreboard(p):
    """The asks on the ledger, oldest first (T-12266): {id, text, task, verdict (green, red, unrun, or unprobed when no probe
    ran), status (closed while green, else open), why, since (the verdict's last change), repeated (the times asked)}."""
    if not os.path.exists(_path(p)):
        return []
    out = []
    for a in sorted(asks_fold(_read(p)).values(), key=lambda a: a.get("created") or ""):
        verdict = a.get("verdict") or "unprobed"
        out.append({"id": a["id"], "text": a.get("text") or "", "task": a.get("task"), "verdict": verdict,
                    "why": a.get("why") or "", "status": "closed" if verdict == "green" else "open",
                    "since": a.get("since"), "repeated": a["repeats"] + 1})
    return out


def _ask_late(asks):
    """{task id: link} for each red ask that names a task: its task ranks first in due_links, as a broken promise does."""
    out = {}
    for a in sorted(asks.values(), key=lambda a: a.get("created") or ""):
        if a.get("verdict") == "red" and a.get("task") and a["task"] not in out:
            out[a["task"]] = {"id": a["id"], "said": RANK_SAID, "opened": a.get("created") or "", "via": "ask",
                              "text": a.get("text") or ""}
    return out


def record(p, sid, texts, briefs, now=None):
    """Writes a commitment row for each text this session has not made before (its id is the session and the text), and
    binds each open one that a task it names now has criteria for. Returns the new rows."""
    now = _now(now)
    if not texts:
        return []
    with c.lock(p.dir):
        com = _load_locked(p, briefs, now)
        return _write(p, com, sid, texts, briefs, now)


def _write(p, com, sid, texts, briefs, now):
    """The new commitment rows for texts (a text this session has recorded before, or one whose id is taken, is none)."""
    created, new = _stamp(now), []
    for t in texts:
        cid = _cid(sid, t, com)
        if cid is None or cid in com:
            continue
        row = {"event": "commitment", "id": cid, "text": t, "session": sid, "created": created,
               "deadline": deadline(t, now), "task": bind(t, briefs), "status": "open", "ts": created}
        if not row["task"] and (job := _job_of(p, t)):
            row["job"] = job
        _append(p, row)
        com[cid] = row
        new.append(row)
    return new


def _load_locked(p, briefs, now, asks=None):
    """Under the lock: the folded ledger after the promises the Stop hook deferred are written, and each open commitment
    that a task it names now has criteria for is bound (T-12175 review). asks (a dict, filled) takes the asks read too."""
    rows = _read(p)
    com, fixes = fold(rows)
    if asks is not None:
        asks.update(asks_fold(rows))
    for f in _deferred_files(p):
        try:
            with open(f, encoding="utf-8") as fh:
                e = json.load(fh)
        except OSError:
            continue  # unreadable pending work is still pending
        except ValueError:
            e = None
        if isinstance(e, dict) and isinstance(e.get("fix"), dict):
            # T-12481: only replay a measurement still owned by the closed brief. No new command
            # can be introduced by a pending file, and a crash after append cannot duplicate the row.
            row = e["fix"]
            tid = row.get("task")
            fid = f"F-{tid}"
            if fid not in fixes and isinstance(tid, str) and _TASK.fullmatch(tid):
                # The caller's snapshot can predate the close. Read the owner under this lock.
                b = c.find_brief(p, tid)
                if (b is not None and b.status == "done" and b.type in FIX_TYPES and b.meta.get("metric")
                        and row.get("metric") == b.meta["metric"] and b.meta.get("expect") in EXPECT
                        and row.get("expect") == b.meta["expect"] and row.get("event") == "fix"
                        and row.get("id") == fid and _epoch(row.get("ts")) is not None
                        and set(row) == {"id", "task", "event", "metric", "expect", "before", "before_at", "before_how", "ts"}):
                    _append(p, row)
                    fixes[fid] = row
        elif isinstance(e, dict) and isinstance(e.get("texts"), list):
            when = c.parse_ts(e["created"]) if isinstance(e.get("created"), str) else None
            _write(p, com, str(e.get("sid") or ""), [t for t in e["texts"] if isinstance(t, str)], briefs, when or now)
        try:
            os.remove(f)
        except OSError:
            pass
    _bind_open(p, com, briefs, _stamp(now))
    return com


def _bind_open(p, com, briefs, created):
    """An open commitment with no task is bound, once, to the first task its text names that has acceptance
    criteria: the Stop hold asks for exactly that, and nothing else would ever bind a recorded text (T-12175 review)."""
    for cid, r in com.items():
        if r["status"] == "open" and not r.get("task") and not r.get("job"):
            task = bind(r.get("text") or "", briefs)
            job = None if task else _job_of(p, r.get("text") or "")  # T-12175: a registered running job it names
            if task or job:
                _append(p, {"event": "bind", "id": cid, **({"task": task} if task else {"job": job}), "ts": created})
                r.update({"task": task} if task else {"job": job})


PENDING = "pending"  # the Stop hook's promises it could not record under a busy lock: one file each, drained under the lock


def _pending_dir(p):
    return os.path.join(p.dir, PENDING)


def _deferred_files(p):
    try:
        return sorted(os.path.join(_pending_dir(p), n) for n in os.listdir(_pending_dir(p)) if n.endswith(".json"))
    except OSError:
        return []


def _defer(p, sid, texts, now):
    """Publish each new pending promise once without taking the busy project lock.
    A retry of the same stop must neither hold it again nor move its deadline."""
    folder = _pending_dir(p)
    os.makedirs(folder, exist_ok=True)
    recorded = {r["text"] for r in _read(p) if r["event"] == "commitment"
                and r.get("session") == sid and isinstance(r.get("text"), str)}
    created, new = _stamp(_now(now)), []
    for text in texts:
        if text in recorded:
            continue
        key = hashlib.sha256(json.dumps([sid, text]).encode()).hexdigest()
        target = os.path.join(folder, f"commitment-{key}.json")
        tmp = os.path.join(folder, f"{uuid.uuid4().hex}.pending")
        body = json.dumps({"sid": sid, "texts": [text], "created": created})
        c.write_atomic(tmp, body, durable=False, mode=0o600)
        try:
            # The drainer sees only complete .json files. The first writer wins.
            os.link(tmp, target)
        except FileExistsError:
            continue
        finally:
            os.remove(tmp)
        new.append(text)
    return new


def attach_check(p, sid, msg, briefs):
    """T-12810. Give one explicit promise a check before inbox capture and ledger binding.
    Only copy a preconfigured check or a literal whitespace check. Stop runs neither."""
    if not sid or p.lane or (" :: " not in msg and "— verify with `" not in msg):
        return
    # Never take a check from a code example. Keep the surrounding paragraphs distinct.
    msg = re.sub(r"```.*?(?:```|$)", "\n\n", msg, flags=re.S)
    _, closing = _closing_line(msg)
    candidates = []
    offset = 0
    for row in msg.splitlines(keepends=True):
        line = row.rstrip()
        if " :: " in line or "— verify with `" in line:
            if offset == closing and (m := _NEXT.match(line)) and not line.lstrip().startswith(">"):
                candidates.append((m[1], offset + m.start(1)))
            elif _FUTURE.match(line):
                candidates.append((line, offset))
        offset += len(row)
    if len({body for body, _ in candidates}) != 1:  # T-12810: the same check on two lines is one promise, not a doubt
        return
    body, start = candidates[0]
    if len(body) > 512:
        return
    text, cmd = c.split_verify(body)
    if (not cmd or body not in (f"{text} :: {cmd}", f"{text} — verify with `{cmd}`")
            or not _probe_text(cmd) or _TASK.search(cmd) or cmd.startswith("typed:")
            or _NOTHING.match(text) or _CONDITIONAL.search(text) or not text.strip()
            or "`" in text or " :: " in text or c.plain(c.redact(text)) != text):
        return
    # Reuse the ledger's paragraph boundaries but allow a task still missing its first criterion.
    tid = _paragraph_lookup(msg, set(_TASK.findall(msg)))(text, start)
    if not tid:
        return
    pos = next((i for i, b in enumerate(briefs) if b.id == tid), None)
    if pos is None or c.post_land_lint(text, tid, root=p.root) or c.post_land_lint(cmd, tid, root=p.root):
        return
    with c.lock(p.dir, timeout=0):
        b = c.find_brief(p, tid)  # another writer may have edited, closed or assigned the task
        assigned = ("lane", "lane_branch", "builder", "builder_proc", "batch", "batched_in", "batch_verify")
        if not b or b.status not in ("captured", "planned", "active") or any(b.meta.get(key) for key in assigned):
            return
        if any(verify and verify.split() == cmd.split() for _, verify in b.verify_cmds()):
            briefs[pos] = b
            return
        checks = c.read_meta(p).get("checks")
        if cmd not in ("git diff --check", "git diff --cached --check") and not (isinstance(checks, list) and cmd in checks):
            return
        b.add_ac(text, cmd)
        c.save_brief(p, b)
        briefs[pos] = b
        c.log_event(p, "ac_add", task=tid, session=sid, data={"source": "promise", "text": text})


def stop_hold(p, sid, msg, briefs, stop_active=False, block=True, now=None):
    """The Stop hook's part: records the reply's commitments, and returns the reason to hold the stop once when one of
    the new ones is bound to no task (never for a text already recorded, never when the stop hook is
    already active, never when another hold already keeps the turn: block=False)."""
    texts = extract(msg, briefs)
    try:
        new = record(p, sid, texts, briefs, now=now)
    except c.LockTimeout:  # T-12175 review: a busy lock defers the reply's promises (the next record writes them)
        new = [{"text": t, "task": bind(t, briefs), "job": _job_of(p, t)} for t in _defer(p, sid, texts, now)]
    loose = [r for r in new if not r.get("task") and not r.get("job")]
    if stop_active or not loose or not block:  # a reply after a block is still recorded, never held twice
        return None
    shown, left = c.more([f"\"{r['text']}\"" for r in loose], 3)
    said = "; ".join(shown + ([left] if left else []))
    named = any(_JOB.search(r["text"]) for r in loose)
    return (f"Sampo: the reply promised {said}, and nothing will check it. Bind each one: name the task that does it "
            "(a T-id) and give that task acceptance criteria (sampo task ac ID add \"<done when> :: <verify cmd>\", or "
            "sampo task new \"<title>\" --ac …); it binds at the next look (sampo commitments lists what is open)."
            + (" A job binds once it is registered and running: sampo jobs add NAME --why WHY (exit 0 keeps it)." if named else "")
            + " Then carry on.")


DUE = "commitments.due.json"  # the last settle's answer: what it left open, and the ledger and tasks it looked at
FIXES_DUE = "commitments.fixes.json"  # the last fix pass's answer: the ledger it read and the next fix due


def _fingerprint(b):
    """What a settle reads of a task: its status, its evidence and its criteria. None for no task."""
    if b is None:
        return None
    if b.status != "done":
        return [b.status, len(b.evidence()), len(b.acceptance())]
    # T-12481: matching line counts do not mean the same run passed, or the same criteria apply.
    proof = [b.meta.get("done_in"), _done_at(b), b.meta.get("verify_gaps"),
             [a.text for a in b.acceptance()], b.evidence()]
    return [b.status, hashlib.sha256(json.dumps(proof).encode()).hexdigest()]


def _quiet(p, briefs, now_ts):
    """The last settle's memo when it left nothing due and nothing it read has changed: the ledger's size and mtime are
    the same, no open deadline has passed, each task it read still has the fingerprint it had, no deferred promise waits,
    and no open promise without a task names one whose criteria have changed. Else None. Then the ledger's tail is not
    read (NUMBERS: a 1 MB read on every look at a ledger with nothing due)."""
    if _deferred_files(p):
        return None
    try:
        st = os.stat(_path(p))
        with open(os.path.join(p.dir, DUE), encoding="utf-8") as f:
            memo = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(memo, dict) or "late" not in memo:  # a memo from before the late list is no answer
        return None
    if memo.get("size") != st.st_size or memo.get("mtime") != st.st_mtime_ns:
        return None
    if memo.get("next") is not None and now_ts > memo["next"]:
        return None
    by = {b.id: b for b in briefs}
    if not all(_fingerprint(by.get(t)) == fp for t, fp in (memo.get("tasks") or {}).items()):
        return None
    if not all(bool(t in by and by[t].acceptance()) == v for t, v in (memo.get("named") or {}).items()):
        return None
    want = memo.get("jobs") or {}  # T-12175: a job's exit changes no ledger line, so its state is read here
    if want and _job_states(p, list(want)) != want:
        return None
    return memo


def _ran_criteria(bound, host):
    """T-12481: the host needs a current passing run for every criterion of the task it covers.
    Share the strict close parser so a failed rerun, empty test selection or quoted output cannot earn credit."""
    from sampo import cli
    cmds = [c.verify_of(a.text) for a in bound.acceptance()]
    if not cmds or not all(cmds):
        return False
    passed, _ = cli._recorded_checks(host)
    return all(cmd in passed and not bound._verify_gapped(cmd) for cmd in cmds)


_DONE_LOG = c.lazy(r"^- (\S+) done(?:$| in )")  # a close's Log line (T-13007: compiled on first use): 'done', or 'done in HOST' (task drop --done-in, a batch); typed text is '(typed) done' (core.CLOSE_DONE_TEXT)


def _done_at(b):
    """The time b was last closed: the Log's last done line, or None. Every close writes one (task done, finish, drop
    --done-in, a batch's members); the brief's 'updated' is the last save, which any later edit bumps, so it is no close
    time (T-12175 round 3)."""
    ts = None
    for line in b.section("Log").splitlines():
        m = _DONE_LOG.match(line)
        if m:
            ts = m.group(1)
    return _epoch(ts)


def _judge(r, by, now_ts, jobs=()):
    """(kept | broken | None, why) for an open commitment. Kept: the task it names was closed after the promise and by the
    deadline, and (closed --done-in) its host ran its criteria; or the job it names ended with exit 0 by the deadline.
    Broken: that task is dropped, or the job ended otherwise, or the deadline passes. None: still open."""
    dl = _epoch(r.get("deadline"))
    if r.get("job"):  # T-12175: a job row is judged by the job's own end, and only the deadline ends a running one
        job = next((j for j in jobs if j["id"] == r["job"]), None)
        if job is not None and job.get("state") == "ended":  # gone: no end record yet, so it waits for one or the deadline
            end, ok = float(job.get("end") or 0), (job.get("result") or "").strip().lower() == "exit 0"
            if ok and (dl is None or end <= dl):
                return "kept", f"job {job['name']} exited 0"
            if not ok:
                return "broken", f"job {job['name']} ended {job.get('result') or 'without an exit 0'}"
            return "broken", f"job {job['name']} exited 0 after the deadline"
    bound = by.get(r["task"]) if r.get("task") else None
    judge = by.get(_judged_by(by, r["task"])) if bound is not None else None
    if judge is not None:
        done_at = _done_at(bound)
        closed_in_time = done_at is not None and done_at >= (_epoch(r.get("created")) or 0) and (dl is None or done_at <= dl)
        if (bound.status == judge.status == "done" and closed_in_time
                and (not bound.meta.get("done_in") or (judge is not bound and _ran_criteria(bound, judge)))):
            return "kept", f"{bound.id} done" + ("" if judge is bound else f" in {judge.id} (its criteria ran there)")
        if judge.status == "dropped":
            return "broken", f"{judge.id} dropped"
    if dl is not None and now_ts > dl:
        return "broken", "deadline passed"
    return None, ""


def _judged_by(by, tid):
    """The task whose status settles a commitment bound to tid: tid itself, or the host a task closed --done-in names
    (its close ran none of its criteria: _judge keeps the promise only when the host ran them, T-12175 review)."""
    b = by.get(tid)
    if b is not None and b.meta.get("done_in"):
        return b.meta["done_in"]
    return tid


def _compact(p, now_ts):
    """A read takes the ledger's last MB, so an open promise older than that was never settled (T-12175 review). Past one
    tail, settle rewrites the ledger under the lock with only the rows the fold still needs: each commitment still open or
    settled inside the window, with its bind and status rows, and each fix not yet read again or read inside the window."""
    path = _path(p)
    try:
        if os.path.getsize(path) <= LEDGER_TAIL:
            return
        raw = []
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if isinstance(e, dict) and isinstance(e.get("event"), str):
                    raw.append((line if line.endswith("\n") else line + "\n", e))
    except OSError:
        return
    since = now_ts - WINDOW_DAYS * 86400
    com, fixes = fold([e for _, e in raw])
    keep_c = {cid for cid, r in com.items() if r["status"] == "open" or (_epoch(r.get("settled")) or 0) >= since}
    keep_f = {fid for fid, fx in fixes.items()
              if not fx.get("remeasured") or (_epoch(fx["remeasured"].get("ts")) or 0) >= since}
    latest = {}  # T-12266: an ask's asks and repeats are kept whole; of its probe runs, only the last
    for _, e in raw:
        if e["event"] == "probe" and isinstance(e.get("ts"), str):
            latest[e.get("id")] = max(latest.get(e.get("id"), ""), e["ts"])
    out = "".join(line for line, e in raw
                  if (e["event"] in ("commitment", "bind", "status") and e.get("id") in keep_c)
                  or (e["event"] in ("fix", "remeasure") and e.get("id") in keep_f)
                  or e["event"] in ("ask", "repeat")
                  or (e["event"] == "probe" and e.get("ts") == latest.get(e.get("id"))))
    c.write_atomic(path, out, durable=False)


def settle(p, briefs, now=None):
    """Marks each open commitment kept or broken (write-once status rows; _judge says when). Returns the rows."""
    return _settle(p, briefs, now)[0]


def _settle(p, briefs, now=None):
    """(the rows this pass wrote, the quiet memo when nothing was read: else None). A quiet pass reads no ledger."""
    now_ts = _now(now).timestamp()
    if not os.path.exists(_path(p)) and not _deferred_files(p):  # operator: no ledger means nothing to settle, no lock
        return [], None
    memo = _quiet(p, briefs, now_ts)
    if memo is not None:
        return [], memo
    by = {b.id: b for b in briefs}
    rows, asks = [], {}
    with c.lock(p.dir):
        _compact(p, now_ts)
        com = _load_locked(p, briefs, _now(now), asks)
        jobs = _jobs(p) if any(r.get("job") and r["status"] == "open" for r in com.values()) else []
        for cid, r in com.items():
            if r["status"] != "open":
                continue
            verdict, why = _judge(r, by, now_ts, jobs)
            if verdict:
                row = {"event": "status", "id": cid, "status": verdict, "why": why, "ts": _stamp(_now(now))}
                _append(p, row)
                r["status"] = verdict  # the pass's own answer, for _remember
                rows.append(dict(row, text=r.get("text")))
        _remember(p, com, by, now_ts, asks)
    return rows, None


def _late(com, now_ts):
    """{task id: concern-style link} for each task a broken or overdue commitment names, the earliest promise per task.
    Not filtered by whether the task is open: the caller does that (the memo keeps the links whatever the tasks do)."""
    out = {}
    for cid, r in sorted(com.items(), key=lambda kv: kv[1].get("created") or ""):
        late = r["status"] == "broken" or (r["status"] == "open" and (_epoch(r.get("deadline")) or now_ts + 1) < now_ts)
        if late and r.get("task") and r["task"] not in out:
            out[r["task"]] = {"id": cid, "said": RANK_SAID, "opened": r.get("created") or "", "via": "commitment",
                              "text": r.get("text") or ""}
    return out


def _remember(p, com, by, now_ts, asks=None):
    """Writes DUE: the ledger's size and mtime after this pass, the nearest deadline still open, the fingerprint of each
    task a judged open commitment waits on (and of its host), each task an unbound open promise names with whether it has
    criteria, and the late links (_late). The next settle answers from it while none of those has changed (see _quiet)."""
    open_rows = [r for r in com.values() if r["status"] == "open"]
    dls = [d for d in (_epoch(r.get("deadline")) for r in open_rows) if d is not None]
    tasks, named = {}, {}
    for r in open_rows:
        if r.get("task"):
            for t in {r["task"], _judged_by(by, r["task"])}:
                tasks[t] = _fingerprint(by.get(t))
        else:
            for t in _TASK.findall(r.get("text") or ""):
                named[t] = bool(t in by and by[t].acceptance())
    try:
        st = os.stat(_path(p))
    except OSError:
        return
    job_ids = sorted({r["job"] for r in open_rows if r.get("job")})
    memo = {"size": st.st_size, "mtime": st.st_mtime_ns, "next": min(dls) if dls else None, "tasks": tasks,
            "named": named, "late": {**_late(com, now_ts), **_ask_late(asks or {})},
            "jobs": _job_states(p, job_ids) if job_ids else {}}
    c.write_atomic(os.path.join(p.dir, DUE), json.dumps(memo), durable=False)


def due_links(p, briefs, now=None):
    """{task id: concern-style link} for each open task a broken or overdue commitment names: sampo next and the runner
    order these first (order_queue reads the link like a concern, and the largest 'said' ranks first, oldest first). A
    quiet pass answers from the memo: no ledger tail is read (NUMBERS: every pick and every sampo next)."""
    try:
        _rows, memo = _settle(p, briefs, now=now)
        open_ = {b.id for b in briefs if b.status not in c.CLOSED}
        if memo is not None:
            late = memo.get("late") or {}
        else:
            rows = _read(p)
            late = {**_late(fold(rows)[0], _now(now).timestamp()), **_ask_late(asks_fold(rows))}
        return {t: link for t, link in late.items() if t in open_}
    except Exception:  # a ledger that can't be read never costs the next pick
        return {}


def summary(p, briefs=None, now=None):
    """{kept, broken, open, days} over the window, or None when the ledger holds no commitment yet. No ledger file, no
    read: a status line on a project that never made a promise costs two stats."""
    if not os.path.exists(_path(p)) and not _deferred_files(p):
        return None
    settle(p, briefs if briefs is not None else c.load_briefs(p), now=now)
    com = fold(_read(p))[0]
    if not com:
        return None
    since = _now(now).timestamp() - WINDOW_DAYS * 86400
    out = {"kept": 0, "broken": 0, "open": 0, "days": WINDOW_DAYS}
    for r in com.values():
        if r["status"] == "open":
            out["open"] += 1
        elif (_epoch(r.get("settled")) or 0) >= since:
            out[r["status"]] += 1
    return out


def set_reading(p, b, cmd, now=None):
    """The changes that store a FIX or PERF metric's before value when `task set metric=` names it on an open task: Sampo
    measures the number now, before the fix, never a typed value. A set of the same command keeps a number it has; an
    unmeasured before (None, the metric printed nothing) is measured again."""
    if str(b.meta.get("metric")) == str(cmd) and _float(b.meta.get("metric_before")) is not None:
        return {}
    before, _why = _reading(p, cmd)
    return {"metric_before": before, "metric_before_at": _stamp(_now(now))}  # None clears a stale reading (apply pops it)


def _base_reading(p, b, cmd):
    """(before, how, why) when no set-time reading exists: the metric on the task's base tree (core.lane_base, where its own
    changes start), read from a git archive of that commit so the lane's uncommitted or later work is not in it."""
    import io
    import subprocess
    import tarfile
    import tempfile
    base = c.lane_base(p.root, b)
    if not base:
        return None, "base", "no base commit to read the metric from"
    if str(base).startswith("-"):  # adversary lead 3: a base is a commit, never an option
        return None, "base", "refused: a base that starts with '-' is not a commit"
    arc = subprocess.run(c.git_argv(str(p.root), "archive", "--format=tar", "--end-of-options", str(base)),
                         capture_output=True, timeout=120)
    if arc.returncode:
        return None, "base", "the base tree did not archive"
    with tempfile.TemporaryDirectory(prefix="fm-base-") as tmp:
        with tarfile.open(fileobj=io.BytesIO(arc.stdout)) as tf:
            tf.extractall(tmp, filter="data")
        before, why = _reading(p, cmd, root=tmp)
    return before, "base", why


def record_fix(p, b, now=None):
    """A FIX or PERF close that names a metric: the before value is the reading Sampo took when the metric was set on the
    task (set_reading), or else the metric on the task's base tree; written as a fix row with how it was taken, read again
    FIX_S later. Returns the row or None."""
    m = b.meta
    if b.type not in FIX_TYPES or not m.get("metric") or m.get("expect") not in EXPECT:
        return None
    if metric_refusal(p, m["metric"]):  # the set-time rule again: a command that would not be allowed is never run
        return None
    if m.get("metric_before_at"):
        before, how, at = _float(m.get("metric_before")), "set", m["metric_before_at"]  # task set stores scalars as text
    else:
        before, how, _why = _base_reading(p, b, m["metric"])
        at = _stamp(_now(now))
    row = {"event": "fix", "id": f"F-{b.id}", "task": b.id, "metric": str(m["metric"]), "expect": m["expect"],
           "before": before, "before_how": how, "before_at": at, "ts": _stamp(_now(now))}
    try:
        with c.lock(p.dir):
            if row["id"] not in fold(_read(p))[1]:
                _append(p, row)
                return row
        return None
    except c.LockTimeout:
        # T-12481: preserve the original reading and its timestamp. The existing spool wakes a
        # quiet settle even when this is the first row and the ledger does not exist yet.
        os.makedirs(_pending_dir(p), exist_ok=True)
        c.write_atomic(os.path.join(_pending_dir(p), f"{uuid.uuid4().hex}.json"), json.dumps({"fix": row}))
        return row


def _float(v):
    try:
        return float(str(v).replace(",", ""))
    except ValueError:
        return None


ENV_KEYS = ("PATH", "LANG", "LC_ALL", "LC_CTYPE", "TMPDIR")  # the metric's environment: these only (no secrets, no proxies)


def metric_refusal(p, cmd):
    """"" when cmd may be a metric, else why not. The validator is the one a lane's test command passes (workset._test_cmd):
    an allowlisted runner (python, pytest, cargo, go, npm family) in an allowed form over tracked test files, no shell
    operator, no program path, no -c or -e, no network fetch. The tracked files are read from HEAD."""
    from sampo import workset
    return workset._test_cmd(str(cmd or ""), workset._tracked(p.root, "HEAD"))


def check_set(p, b, cmd, lane=None):
    """"" when `task set metric=` may store cmd, else why not. A lane builder sets no metric at all: its brief is its own
    text, so naming the command there would authorize it (adversary, T-12175 review); the lead sets it."""
    why = metric_refusal(p, cmd)
    if why:
        return why
    if lane:
        return "a lane builder sets no metric: the lead sets it (sampo task set ID metric=... from the lead's checkout)"
    planned = b.meta.get("plan_verify")
    if not isinstance(planned, list) or not isinstance(cmd, str) or cmd not in planned:
        return "the exact metric command must be in the approved plan (plan_verify) before it is set"
    return ""


def check_expect(lane=None):
    """"" when `task set expect=` may store a value here, else why not. A lane builder sets no expect either: the direction
    is the lead's with the metric, or a builder could flip it and pass its own remeasure (adversary, T-12175 round 5)."""
    if lane:
        return "a lane builder sets no expect: the lead sets it with the metric (sampo task set ID metric=... expect=...)"
    return ""


def who(p):
    """Who set a metric: the lane whose checkout holds the write, or the lead's main checkout."""
    return f"lane {p.lane}" if getattr(p, "lane", None) else "lead"


def _scrubbed_env():
    return {k: os.environ[k] for k in ENV_KEYS if k in os.environ}


def _reading(p, cmd, root=None):
    """(the last number the metric command prints on exit 0 or None, why or ""). The command is validated again here, runs
    as argv in the repo root (or root, a checkout of another commit) with a scrubbed environment, and never through a shell."""
    import shlex
    from sampo import concerns as cn
    why = metric_refusal(p, cmd)
    if why:
        return None, f"refused at run time: {why}"
    try:
        argv = shlex.split(str(cmd))
    except ValueError:
        return None, "the metric does not parse"
    out, err = cn._run_capped(argv, root or p.root, env=_scrubbed_env())
    return _last_number(out), ("" if out is not None else (err or "the metric did not run"))


def _last_number(out):
    """The last number a metric prints (thousands separators included: 'total 1,234 ms' is 1234), or None."""
    nums = _NUM.findall(out or "")
    return float(nums[-1].replace(",", "")) if nums else None


def _took(expect, before, after):
    """True when the number moved the expected way, False when it did not, None when there is no before value to compare
    with (unverified). expect=zero needs no before value: the after value alone decides."""
    if after is None:
        return False
    if expect == "zero":
        return after == 0
    if before is None:
        return None
    if expect == "lower":
        return after < before
    return after > before


def _stat(p):
    try:
        return os.stat(_path(p))
    except OSError:
        return None


def remeasure_fixes(p, now=None):
    """Fixes that closed FIX_S or more ago are read again once: a number that did not move the expected way reopens its
    task with 'fix did not take: before X, after Y'. Called by the steer meter's pass (concerns.tick). The pass's answer
    (the ledger's size and mtime, the next fix due) is kept in FIXES_DUE: a pass with nothing due reads no ledger."""
    now_ts = _now(now).timestamp()
    st = _stat(p)
    try:
        with open(os.path.join(p.dir, FIXES_DUE), encoding="utf-8") as f:
            memo = json.load(f)
    except (OSError, ValueError):
        memo = None
    if st and isinstance(memo, dict) and memo.get("ledger") == _schedule_key(st) \
            and (memo.get("next") is None or now_ts < memo["next"]):
        return []
    out = []
    fixes = fold(_read(p))[1]
    for fid, f in fixes.items():
        if f.get("remeasured") or now_ts < (_epoch(f.get("ts")) or now_ts) + FIX_S:
            continue
        try:
            after, why = _reading(p, f["metric"])  # always read, even with no before value (fail closed)
            took = _took(f["expect"], f.get("before"), after)
            # kept: the number moved the expected way; reopened: it did not (a zero metric is judged by its after value
            # alone); unverified: no before value to compare with, so no verdict either way and no reopen; unrun: refused
            # or unrunnable.
            verdict = "unrun" if why else "unverified" if took is None else "kept" if took else "reopened"
            if verdict == "reopened":  # the reopen first: a read is marked only once its reopen is written (T-12175 review)
                _reopen(p, f, after)
            row = {"event": "remeasure", "id": fid, "after": after, "took": took, "why": why,
                   "verdict": verdict, "ts": _stamp(_now(now))}
            with c.lock(p.dir):
                _append(p, row)
            f["remeasured"] = row
        except Exception as e:  # one fix that can't be read or reopened is read again next pass; the others still are
            sys.stderr.write(f"sampo: fix {fid} not read again this pass ({e})\n")
            continue
        out.append({"id": f["task"], "before": f.get("before"), "after": after, "took": took, "verdict": verdict})
    if st:
        due = [(_epoch(f.get("ts")) or now_ts) + FIX_S for f in fixes.values() if not f.get("remeasured")]
        memo = {"ledger": _schedule_key(st), "next": min(due) if due else None}
        c.write_atomic(os.path.join(p.dir, FIXES_DUE), json.dumps(memo), durable=False)
    return out


def _reopen(p, f, after):
    b = c.find_brief(p, f["task"])
    if b is None:
        return
    b.append_log(f"fix did not take: before {_fmt(f.get('before'))}, after {_fmt(after)} ({f['metric']}); "
                 f"re-measured a day after the close, the number did not move {f['expect']}")
    if b.status in c.CLOSED:
        b.meta["status"] = "planned"
        b.meta.pop("done_in", None)
    c.save_brief(p, b)


def _fmt(v):
    return "none" if v is None else f"{v:g}"


def cmd_commitments(args):
    """sampo commitments [--json]: the ledger's kept, broken and open rows, settled at each look (no self-report verb)."""
    from sampo import cli
    p = cli.resolve(args)
    briefs = c.load_briefs(p)
    settle(p, briefs)
    com = fold(_read(p))[0]
    rows = [{k: r.get(k) for k in ("id", "text", "status", "task", "created", "deadline", "why")}
            for r in sorted(com.values(), key=lambda r: r.get("created") or "")]
    counts = {s: sum(1 for r in rows if r["status"] == s) for s in ("open", "kept", "broken")}
    fixes = [{"task": f["task"], "metric": f["metric"], "before": f.get("before"), "verdict": f["remeasured"].get("verdict"),
              "after": f["remeasured"].get("after")}
             for f in sorted(fold(_read(p))[1].values(), key=lambda f: f.get("ts") or "") if f.get("remeasured")]
    text = "\n".join(f"{r['status']:<7} {r['id']}  due {r['deadline']}  {r['task'] or 'unbound'}{c.fit(c.plain(r['text']), 70)}"
                     for r in rows) or "no commitments yet"
    text += "".join(f"\n{f['verdict']:<10} fix {f['task']}  {f['metric']}  before {_fmt(f['before'])}, after {_fmt(f['after'])}"
                    for f in fixes)  # the fixes read again: unverified means no before value, nothing reopened
    asks = scoreboard(p)  # T-12266: each user ask, its probe's verdict and how often it was asked
    text += "".join(f"\n{a['verdict']:<9}{a['status']:<7}{a['id']}  repeated {a['repeated']}x  {a['task'] or 'no task'}  "
                    f"{c.fit(c.plain(a['text']), 60)}" for a in asks)
    cli.out(args, {"commitments": rows, "counts": counts, "fixes": fixes, "asks": asks}, text)
