"""T-11388: mine a finished session for what it teaches. A transcript is read whole, subagent sidechains included, and
each finding is a deterministic signal with its kind, session, time, sources and a quote copied byte-exact from the
JSONL. No model is called here: a signal is either in the transcript or it is not. Findings dedupe by key (kind and
detail), so a subagent that repeats its parent's friction adds a source. SessionEnd records evidence locally.
Explicit mining can still file it. A transcript that fails to parse is counted, never fatal."""
import collections
import glob
import json
import os
import re
import sys
import time

from sampo.core import hashlib, subprocess  # lazy (T-3577, T-2023): the SessionEnd hook imports this module

KINDS = ("guard", "retry", "steer", "card", "stuck")
TYPE = {"guard": "FIX", "retry": "FIX", "stuck": "FIX", "steer": "FEATURE", "card": "FEATURE"}  # the task each files as
SWEEP_DAYS = 1  # the nightly sweep reads the transcripts changed this recently
LEDGER = "mined.jsonl"  # automatic observations and explicit filings in the project's folder
MIN_RETRIES = 3  # the same failure of the same command this many times in one session
CARD_LEN = 4  # the shortest tool-call sequence that counts as a repeated routine
CARD_REPEATS = 2  # how often it must recur in one session
GUARD = re.compile(r"(?:Foreman guard|Ward): blocked ([a-z][a-z-]*):")  # T-11388: the guard writes Ward now, Foreman before
STUCK = re.compile(r"(T-\d+) STUCK:")
# Start at the beginning of a sentence. Retrying the greedy prefix at each character is quadratic.
STEER = re.compile(r"(?<![^.!?\n])[^.!?\n]*\b(never|don't|do not|always)\b[^.!?\n]*[.!?]?", re.IGNORECASE)
QUOTE_CAP = 400  # a quote is a sentence or a line of the failure, never a whole transcript


def _blocks(entry):
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []


def _user_texts(entry):
    """The text the user typed in one user entry (a plain string, or the text blocks of a list)."""
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return [content]
    return [b.get("text") or "" for b in content if isinstance(b, dict) and b.get("type") == "text"] \
        if isinstance(content, list) else []


def _text(block):
    if block.get("type") == "text":
        return block.get("text") or ""
    c = block.get("content")
    if isinstance(c, list):
        return " ".join(x.get("text", "") for x in c if isinstance(x, dict))
    return c if isinstance(c, str) else ""


def _sig(name, inp):
    """A tool call's shape: its name, and for Bash the first word of its command (the routine, not its arguments)."""
    if name == "Bash":
        cmd = (inp or {}).get("command") if isinstance(inp, dict) else None
        first = (cmd or "").split()[:1]
        return "Bash:" + (first[0] if first else "")
    return name or ""


def _regular(path):
    return not os.path.islink(path) and os.path.isfile(path)


def _source_files(path):
    """The main transcript and its subagent sidechains, from <stem>/subagents/*.jsonl beside it."""
    stem = path[:-len(".jsonl")] if path.endswith(".jsonl") else path
    pattern = os.path.join(glob.escape(stem), "subagents", "*.jsonl")
    return [(path, "main")] + [(p, "subagent") for p in sorted(glob.glob(pattern))
                                if _regular(p) and os.path.realpath(p).startswith(os.path.realpath(os.path.dirname(path)) + os.sep)]


def _entries(path, sink):
    """(entry, line) for each parseable line; a broken line is counted in sink, not raised."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.rstrip("\n")
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                except ValueError:
                    sink["skipped_lines"] += 1
                    continue
                if isinstance(obj, dict):
                    yield obj, line
                else:
                    sink["skipped_lines"] += 1
    except OSError:
        sink["skipped_lines"] += 1


def _key(kind, detail):
    return f"{kind}:{detail}"


def _cut(text):
    return text.strip()[:QUOTE_CAP]


def mine_transcript(path):
    """{'session', 'findings', 'skipped_lines', 'files'}: the findings of one session file and its subagents. Each
    finding is {kind, key, session, ts, quote, source, sources, count}; the first sighting sets its quote and time."""
    session = os.path.basename(path)[:-len(".jsonl")] if path.endswith(".jsonl") else os.path.basename(path)
    sink = {"skipped_lines": 0}
    found = {}
    order = []

    def file_(kind, detail, quote, ts, source, count=1):
        k = _key(kind, detail)
        if k in found:
            f = found[k]
            if source not in f["sources"]:
                f["sources"].append(source)
            return
        found[k] = {"kind": kind, "key": k, "session": session, "ts": ts or "", "quote": quote, "source": source,
                    "sources": [source], "count": count}
        order.append(k)

    files = _source_files(path) if os.path.exists(path) else []
    for fpath, source in files:
        calls = []  # (sig, ts, bounded quote) in order for the routine and its quote
        commands = {}  # a result answers the first call with that id in this file
        failures = collections.Counter()  # (command, error) -> count
        first_failure = {}
        for entry, line in _entries(fpath, sink):
            ts = entry.get("timestamp") or ""
            if entry.get("type") == "user" and source == "main" and not entry.get("isSidechain"):
                # the user's own words only: a subagent's prompt is written by the agent that spawned it
                for text in _user_texts(entry):
                    m = next(STEER.finditer(text), None)
                    q = _cut(m.group(0)) if m else ""
                    if q:
                        file_("steer", "user:" + hashlib.sha1(q.encode()).hexdigest()[:12], q, ts, source)
            quote = None
            for b in _blocks(entry):
                kind = b.get("type")
                if kind == "tool_use":
                    sig = _sig(b.get("name"), b.get("input"))
                    commands.setdefault(_call_id(b.get("id")), sig)
                    if quote is None:  # retain one short excerpt even if this line contains several calls
                        quote = _cut(line)
                    calls.append((sig, ts, quote))
                elif kind == "tool_result":
                    text = _text(b)
                    g = GUARD.search(text)
                    if g:
                        file_("guard", "rule:" + g.group(1), _cut(text), ts, source)
                    s = STUCK.search(text)
                    if s:
                        file_("stuck", "lane:" + s.group(1), _cut(text), ts, source)
                    if b.get("is_error") and text.strip():
                        cmd = commands.get(_call_id(b.get("tool_use_id")), "")
                        err = _cut(text)
                        failures[(cmd, err)] += 1
                        first_failure.setdefault((cmd, err), (ts, err))
        for (cmd, err), n in failures.items():
            if n >= MIN_RETRIES and cmd:
                ts, quote = first_failure[(cmd, err)]
                file_("retry", "cmd:" + hashlib.sha1(f"{cmd}|{err}".encode()).hexdigest()[:12], quote, ts, source, n)
        card = _routine([c[0] for c in calls])
        if card:
            seq, n, first = card
            _, ts, quote = calls[first]
            file_("card", "seq:" + "+".join(seq), quote, ts, source, n)
    return {"session": session, "findings": [found[k] for k in order], "skipped_lines": sink["skipped_lines"],
            "files": len(files)}


def _call_id(value):
    """Tool ids are normally strings. Preserve equality for malformed JSON arrays and objects too."""
    if isinstance(value, list):
        return tuple(_call_id(x) for x in value)
    if isinstance(value, dict):
        return frozenset((k, _call_id(v)) for k, v in value.items())
    return value


def _routine(sigs):
    """The longest tool-call sequence (at least CARD_LEN) that recurs CARD_REPEATS times in one session, earliest
    first, as (seq, n, index of its first call). A recurring routine is a card candidate; one call repeated is not."""
    n = len(sigs)
    limit = n // CARD_REPEATS
    if limit < CARD_LEN:
        return None
    # Prefix counts identify uniform runs in constant time.
    changes = [0] * n
    for i in range(1, n):
        changes[i] = changes[i - 1] + (sigs[i] != sigs[i - 1])

    # Each label identifies an exact block of width calls. For width <= size <= 2*width,
    # the first and last blocks cover the whole window, even if they overlap.
    width, labels = 1, sigs

    def keys(size):
        offset = size - width
        for i in range(n - size + 1):
            yield labels[i], labels[i + offset]

    def hit(size):
        counts = {}
        for i, key in enumerate(keys(size)):
            if changes[i] != changes[i + size - 1]:
                counts.setdefault(key, [i, 0])[1] += 1
        # Insertion order breaks ties by first appearance, regardless of which key repeated first.
        return next((row for row in counts.values() if row[1] >= CARD_REPEATS), None)

    # A nonuniform repeat contains a nonuniform repeat of every shorter size down to two.
    # Double the block width while it qualifies, then binary search the last interval.
    # Only the current labels and a single window table are needed at each step.
    while 2 * width <= limit and hit(2 * width):
        groups = {}
        labels = [groups.setdefault(key, len(groups)) for key in keys(2 * width)]
        width *= 2
    low, high = max(width, CARD_LEN), min(2 * width - 1, limit)
    best = None
    while low <= high:
        size = (low + high) // 2
        match = hit(size)
        if match:
            first, count = match
            best = (size, count, first)
            low = size + 1
        else:
            high = size - 1
    if best is None:
        return None
    size, count, first = best
    return list(sigs[first:first + size]), count, first


def digest(results):
    """{'sessions', 'findings', 'by_kind'}: what was mined, and the findings counted by kind (a finding is counted
    once per session it was seen in)."""
    by_kind = collections.Counter()
    total = 0
    for r in results:
        for f in r.get("findings", []):
            by_kind[f["kind"]] += 1
            total += 1
    return {"sessions": len(results), "findings": total, "by_kind": dict(by_kind)}


def file_findings(p, found):
    """Files each finding as a discovered task (eco.capture_once). The finding's key sits in the request text, so a
    key that is already open joins that task: a second mine of the same session files nothing. {'filed', 'joined'}."""
    from sampo import core as c, eco
    out = collections.Counter()
    for f in found:
        text = f"{TYPE[f['kind']]}: mined {f['kind']} from session {f['session']} [{f['key']}]: {f['quote']}"
        _brief, new = eco.capture_once(p, c.cmd_for_log(text, 480), TYPE[f["kind"]], "discovered", key=f["key"])
        out["filed" if new else "joined"] += 1
    return dict(out)


def mined_sessions(p, *, filed_only=False):
    """The project ledger's session ids. Older rows always went through filing, even when all findings joined."""
    out = set()
    try:
        with open(os.path.join(p.dir, LEDGER), encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                    if isinstance(row, dict) and not (filed_only and row.get("record_only")):
                        out.add(row["session"])
                except (ValueError, KeyError, TypeError):
                    continue
    except OSError:
        pass
    return out


def mine_session(p, path, *, file_tasks=True):
    """Explicit calls file findings. An automatic observation returns None if another worker recorded it first."""
    from sampo import core as c
    r = mine_transcript(path)
    r["filed"] = file_findings(p, r["findings"]) if file_tasks else {}
    row = {"session": r["session"], "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "kinds": digest([r])["by_kind"], "filed": r["filed"].get("filed", 0),
           "joined": r["filed"].get("joined", 0), "skipped_lines": r["skipped_lines"]}
    if not file_tasks:
        # Cite the original observation without copying prompts, output or command fragments into project state.
        observations = []
        for f in r["findings"]:
            obs = {key: f[key] for key in ("kind", "sources", "count", "ts")}
            obs["key"] = f["kind"] + ":" + hashlib.sha256(f["key"].encode()).hexdigest()[:24]
            observations.append(obs)
        row.update(record_only=True, findings=observations)
    line = json.dumps(row)
    with c.lock(p.dir):
        # A detached worker may have finished while we were reading the transcript outside the lock.
        if not file_tasks and r["session"] in mined_sessions(p):
            return None
        c.append_line(os.path.join(p.dir, LEDGER), line)
    return r


def sweep(p, base=None, days=SWEEP_DAYS, now=None, quiet=0):
    """Explicitly file sessions under the projects folder, including those previously only observed at SessionEnd.
    The default base is the Claude config folder's projects. Returns the digest of what it read,
    with the filing counts (filed, joined) summed over those sessions. quiet (seconds): a transcript written more
    recently than that is still a live session and is left for a later sweep."""
    if base is None:
        root = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
        base = os.path.join(root, "projects")
    pattern = os.path.join(glob.escape(os.fspath(base)), "*", "*.jsonl")
    return _sweep(p, pattern, days, now, quiet, file_tasks=True)


def _sweep(p, pattern, days, now, quiet, *, file_tasks):
    now = time.time() if now is None else now
    done = mined_sessions(p, filed_only=file_tasks)
    results, filed = [], collections.Counter()
    for path in sorted(glob.glob(pattern)):
        sid = os.path.basename(path)[:-len(".jsonl")]
        if sid in done or not _regular(path):
            continue
        try:
            age = now - os.path.getmtime(path)
        except OSError:  # a transcript rotated while the sweep was listing it
            continue
        if age > days * 86400 or age < quiet:
            continue
        r = mine_session(p, path, file_tasks=file_tasks)
        done.add(sid)
        if r is None:
            continue
        results.append(r)
        filed.update(r["filed"])
    out = digest(results)
    out["filed"] = dict(filed)
    return out


QUIET_S = 1800  # T-11388: a transcript written within this many seconds belongs to a live session


def run(p, transcript):
    """Record the ended session and catch up quiet siblings in the same transcript folder without filing tasks."""
    sid = os.path.basename(transcript)[:-len(".jsonl")]
    if not _regular(transcript):
        return digest([]) | {"filed": {}}
    if sid not in mined_sessions(p):
        mine_session(p, transcript, file_tasks=False)
    folder = os.path.dirname(os.path.abspath(transcript))
    pattern = os.path.join(glob.escape(folder), "*.jsonl")
    return _sweep(p, pattern, SWEEP_DAYS, None, QUIET_S, file_tasks=False)


def start(p, transcript):
    """T-11388: session_end starts the miner in its own session, so the hook returns without reading a transcript.
    Nothing starts without a transcript or under FOREMAN_NO_BACKGROUND. Returns the process, or None."""
    if not transcript or os.environ.get("FOREMAN_NO_BACKGROUND"):
        return None
    from sampo import core as c
    # T-11388: off unless switched on. T-11138: through env_get, since core moves a SAMPO_ name to FOREMAN_ as it loads
    if (c.env_get("SAMPO_MINE") or "").strip().lower() not in c.ON_WORDS:
        return None
    # -I: no cwd on sys.path, so a module planted in the user's repo can't shadow the stdlib or sampo (T-6343, T-11388)
    code = ("import sys; sys.path.insert(0, sys.argv[1])\nfrom sampo import core, mine\n"
            "p = core.find_project(sys.argv[2])\n"
            "if p: mine.run(p, sys.argv[3])\n")
    try:
        return subprocess.Popen([sys.executable, "-I", "-c", code, os.path.join(c.PLUGIN_ROOT, "lib"), p.root, transcript],
                                cwd=os.sep, env=c.detached_env(),
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                start_new_session=True)
    except OSError:  # the hook must still end: a missed session is mined by the next sweep
        return None
