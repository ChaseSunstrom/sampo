"""Known fixes (T-1032): an obstacle met once and got past is kept with what got past it, and the next time any session
meets it Sampo hands Claude the fix, with no one asking.

The hooks learn on their own: a failed Bash command is remembered for the session, and when a later command on the
same thing (it names the failed one's program or script) succeeds within a few commands, the pair is kept. A look
around (ls, cat, git status, fm …) neither teaches nor uses up the window; a retry of the same command that passes was
flaky, not fixed. `fm fix add` teaches what the hooks can't see (a dialog, a stall).

A fix is one line of plain markdown, a JSON record in its comment, in two stores: the project's (its state folder's
fixes.md, which fm sync mirrors into the repo's .sampo/, so clones, machines and teammates' sessions get it through
git) and this machine's (shared/fixes.md, for every project here). Counts of how a fix did stay on this machine
(shared/fixes-stats.json). A fix is only ever said, in the failing call's context or before a command that failed
before runs again; nothing here runs one. One that keeps missing stops being offered, and a failure met three times
with no fix captures one task to remove its cause."""
import json
import os
import re
import time

from sampo import core as c
from sampo.core import subprocess  # T-2023: imported on first use

HEAD = "# Known fixes\n\nWhat got past an obstacle here, one per line; kept by Sampo (`fm fix list`, `fm fix add`).\n\n"
_REC = c.lazy(r"<!-- fix (\{.*\}) -->\s*$")
# a look around, not a fix: it neither teaches nor uses up the window
_LOOK = c.lazy(r"^(ls|cat|head|tail|less|more|grep|egrep|rg|ag|find|fd|echo|printf|pwd|which|type|command|env|"
               r"printenv|file|stat|wc|tree|du|df|ps|id|whoami|uname|date|true|sleep|fm|man|jq)\b|"
               r"^git (status|log|diff|show|branch|remote|rev-parse)\b")
_RUNNERS = {"python", "python3", "node", "bash", "sh", "zsh", "npx", "bunx", "uv", "uvx", "poetry", "pipenv", "env",
            "sudo", "time", "nice", "exec", "deno", "bun", "ruby", "perl", "php"}
WINDOW = 4  # commands after a failure that may be its fix
# T-1771: a command that writes files changed the code, as an Edit does: the pass after it is a code fix, never a
# command to offer (a debugging sed on a test file was kept and offered as "the fix" for a failing run)
_WRITES = c.lazy(r"\bsed\s+(?:-[a-zA-Z]*i|--in-place)|\bperl\s+-[a-zA-Z]*i|\b(?:fm|sampo)\s+(?:edit|sub)\b|\bpatch\b|"
                 r"\bgit\s+(?:apply|checkout|restore|reset|stash)\b|\btee\s+(?!/dev/null\b)\S|"
                 r"(?<![\d&<>])>>?\s*(?!&|/dev/null\b)[\w./~\"'$]")
ESCALATE = 3  # a failure met this often with no fix captures a task
_INDEX_V = 1  # T-6795: the version of fixes-failed.json's keys and normalized values; bump with _norm or read()


def _shared():
    d = os.path.join(c.state_dir(), "shared")
    os.makedirs(d, exist_ok=True)
    return d


def stores(p):
    """The files fixes live in, the project's first."""
    return ([os.path.join(p.dir, "fixes.md")] if p else []) + [os.path.join(_shared(), "fixes.md")]


def _norm(cmd):
    cmd = re.sub(r"^\s*cd\s+\S+\s*&&\s*", "", str(cmd or ""))  # where it ran is not what it was
    return " ".join(cmd.split())


def _subject(cmd):
    """What a command is about: its program, or a runner's script or module ('python3 -m pytest' → pytest)."""
    toks = [t.strip("'\"") for t in _norm(cmd).split()]
    toks = [t for t in toks if not re.match(r"^\w+=", t)]  # env assignments
    for t in toks:
        base = os.path.basename(t)
        if base in _RUNNERS or t.startswith("-"):
            continue
        return base
    return ""


NOOPS = {"touch", "mkdir", "true", ":", "test", "["}  # T-2413: they succeed with anything, so pairing one proves nothing


def _relates(failed, cmd):
    steps = [t.split() for t in _norm(cmd).split("&&")]
    if all(not t or os.path.basename(t[0]) in NOOPS for t in steps):
        return False  # T-2413: 'touch mytool' names the subject without doing it; 'touch x && mytool' is a retry
    s = _subject(failed)
    return bool(s) and len(s) >= 2 and re.search(rf"(?<![\w-]){re.escape(s)}(?![\w-])", _norm(cmd)) is not None


def _fid(rec):
    return c.sha1(f"{rec.get('sig')}\0{rec.get('cmd') or rec.get('do')}".encode()).hexdigest()[:10]


def read(path):
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                m = _REC.search(line)
                if not m:
                    continue
                try:
                    rec = json.loads(m.group(1))
                except ValueError:
                    continue
                if isinstance(rec, dict) and isinstance(rec.get("sig"), str) and rec["sig"].strip() \
                        and re.search(r"[a-zA-Z]", rec["sig"]) \
                        and isinstance(rec.get("do"), str):  # T-4141: a digits-only key ("0") or empty sig is ignored and never matched
                    rec = {k: c.plain(str(v))[:400] for k, v in rec.items() if isinstance(v, (str, int, float))}
                    rec["id"] = _fid(rec)
                    out.append(rec)
    except OSError:
        pass
    return out


def known(p, st=None):
    """Every fix, the project's first, each once. `trusted`: learned, taught or adopted on this machine (in its own
    store, or pinned by its exact project record for sensitive work); a fix that only came in with the repo is not, whatever its
    text says: the security review's prompt-injection finding."""
    st = _load(_stats_path()) if st is None else st
    moved = c.consent_overridden()  # T-5378: a moved state cannot grant trust
    # Old ten-character fix ids do not cover the full text. Only a matching machine copy or a full record counts.
    adopted = set() if moved else {v for v in st.get("trusted") or [] if isinstance(v, str) and len(v) == 64}
    paths = stores(p)
    recs = [read(path) for path in paths]  # T-3577: each store read once (the machine's was read twice)
    own = {} if moved else {r["id"]: r for r in recs[-1]}
    seen, out = set(), []
    for i, path in enumerate(paths):
        for rec in recs[i]:
            if rec["id"] not in seen:
                seen.add(rec["id"])
                if i == 0 and rec["id"] in own:  # K52: the machine's own copy is the text of an id it holds; a repo copy's
                    rec = own[rec["id"]]  # free text (do, failed) never takes its place (the same id, other text)
                rec["store"] = "project" if p and i == 0 and rec["id"] not in own else "machine"
                rec["trusted"] = rec["id"] in own or (bool(adopted) and _record_digest(p, rec) in adopted)
                if rec["store"] == "project" and not rec["trusted"]:
                    rec["by"] = "repo"  # imported text cannot establish its own provenance
                out.append(rec)
    return out


def _clean(rec):
    """What is stored: redacted, `-->` (it would end the comment the record lives in) rewritten, capped; ids come from this."""
    return {k: c.redact(str(v)).replace("-->", "- ->")[:400] for k, v in rec.items() if k not in ("id", "store") and v}


def _line(rec):
    rec = _clean(rec)
    return f"- `{rec['sig'].replace('`', "'")}` → {rec['do']} <!-- fix {json.dumps(rec, ensure_ascii=False)} -->\n"


def _append(path, rec):
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    with c.lock(d, timeout=2):
        fid = _fid(rec)
        same = [x for x in read(path) if x["id"] == fid]
        if any(x.get("do") != rec.get("do") or x.get("failed") != rec.get("failed") for x in same):
            return None  # K07: a conflicting record shares this id. Do not extend trust to it.
        if same:
            return False
        new = not os.path.exists(path)
        with open(path, "a", encoding="utf-8") as f:
            f.write((HEAD if new else "") + _line(rec))
    return True


def _sensitive(p):
    try:
        return bool(p and c.read_meta(p).get("sensitive"))
    except Exception:
        return True  # unsure: keep it to the project


def add(p, rec, trust=True, by=None):
    """Keep a fix this machine learned or was taught: in the project's store (if any) and, unless the project is
    sensitive, this machine's; either way it is trusted here. by (K03, T-14456): who put it there, learned (a command
    that got past the failure, kept as its evidence), taught (fm fix add), repo (a repo's text, untrusted). The id
    never reads it, so a fix learned before this field keeps its id."""
    rec = {k: v for k, v in rec.items() if v}
    rec.setdefault("at", c.now()[:10])
    if not trust and not p:
        return False  # without a project the only store is machine-wide
    rec["by"] = "repo" if not trust else "learned" if by == "learned" else "taught"
    if rec["by"] != "learned":
        rec.pop("ok", None)
    rec = _clean(rec)  # so the id computed here is the id read back
    paths = stores(p)
    if _sensitive(p) or not trust:  # untrusted (repo content): the project's store only, a hint until fm fix trust
        paths = paths[:1]
    fresh = False
    for path in paths:  # project first, so a conflict there stops adoption before a machine copy is written
        added = _append(path, rec)
        if added is None:
            return False
        fresh |= added
    if trust and p and len(paths) == 1:  # sensitive project: keep only a fingerprint in shared state
        _trust(_record_digest(p, rec))
    return fresh


def _record_digest(p, rec):
    """Bind approval to one project and the exact fields used by matching and display. IDs omit the remedy."""
    import hashlib
    fields = [rec.get(k) or "" for k in ("sig", "do", "cmd", "failed", "from", "at", "file", "by", "ok")]
    return hashlib.sha256(json.dumps([p.slug if p else "", fields]).encode()).hexdigest()


def _preview(p, rec, confirm):
    """A local, single-use fingerprint of the last record displayed for human adoption."""
    from sampo import cli
    digest = _record_digest(p, rec)
    with c.lock(_shared(), timeout=2):
        st = _load(_stats_path())
        if confirm:
            prior = st.pop("fix_preview", None)
            _save(_stats_path(), st)
            if prior != digest:
                raise cli.UsageError("No matching preview. Run sampo fix trust ID again and review the current record.")
        else:
            st["fix_preview"] = digest
            _save(_stats_path(), st)


def _trust(fid):
    with c.lock(_shared(), timeout=2):
        st = _load(_stats_path())
        if fid not in (st.get("trusted") or []):
            st["trusted"] = ((st.get("trusted") or []) + [fid])[-2000:]
            _save(_stats_path(), st)


def remove(p, fid):
    n = 0
    digests = set()
    for path in stores(p):
        d = os.path.dirname(path)
        try:
            with c.lock(d, timeout=2):
                with open(path, encoding="utf-8") as f:
                    lines = f.readlines()
                keep = [x for x in lines if not ((m := _REC.search(x)) and _fid(_safe(m.group(1))) == fid)]
                if len(keep) != len(lines):
                    removed = [x for x in read(path) if x["id"] == fid]
                    c.write_atomic(path, "".join(keep))
                    for row in removed:
                        digests.add(_record_digest(p, row))
                        digests.add(_record_digest(p, dict(row, by="repo")))  # as displayed for adoption
                    n += 1
        except (OSError, c.LockTimeout):
            pass
    if digests:  # reimporting the same record later requires new approval
        with c.lock(_shared(), timeout=2):
            st = _load(_stats_path())
            trusted = st.get("trusted") or []
            if st.get("fix_preview") in digests or any(x in digests for x in trusted):
                if st.get("fix_preview") in digests:
                    st.pop("fix_preview")
                st["trusted"] = [x for x in trusted if x not in digests]
                _save(_stats_path(), st)
    return n


def _safe(text):
    try:
        x = json.loads(text)
        return x if isinstance(x, dict) else {}
    except ValueError:
        return {}


# ------------------------------------------------------------ what a session remembers, and how each fix did

def _stats_path():
    return os.path.join(_shared(), "fixes-stats.json")


def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            x = json.load(f)
        return x if isinstance(x, dict) else {}
    except (OSError, ValueError):
        return {}


def _session_path(sid):
    return os.path.join(_shared(), "fixes-sessions", re.sub(r"[^\w-]", "_", str(sid or "none"))[:80] + ".json")


def _save(path, data):
    d = os.path.dirname(path)
    if not os.path.exists(path) and os.path.basename(d) == "fixes-sessions":  # a new session: sweep day-old ones
        for n in os.listdir(d) if os.path.isdir(d) else []:
            try:
                if time.time() - os.path.getmtime(os.path.join(d, n)) > 86400:
                    os.remove(os.path.join(d, n))
            except OSError:
                pass
    os.makedirs(d, exist_ok=True)
    c.write_atomic(path, json.dumps(data))


def _bump(fid=None, sig=None, **counts):
    path = _stats_path()
    with c.lock(_shared(), timeout=2):
        st = _load(path)
        if fid:
            x = st.setdefault("fixes", {}).setdefault(fid, {})
            for k, v in counts.items():
                x[k] = x.get(k, 0) + v
            x["last"] = c.now()
        if sig:
            sigs = st.setdefault("sigs", {})
            x = sigs.setdefault(sig[:160], {})
            if time.time() - float(x.get("since") or 0) > 7 * 86400:  # escalation counts a week, not all time
                x.clear()
                x["since"] = time.time()
            for k, v in counts.items():
                x[k] = (x.get(k, 0) + v) if isinstance(v, int) and not isinstance(v, bool) else v
            if len(sigs) > 1000:  # the oldest go
                for k in sorted(sigs, key=lambda k: float(sigs[k].get("since") or 0))[:500]:
                    sigs.pop(k, None)
        _save(path, st)
        return st


def learned(p, since):
    """T-1045: {fixes_new, worked, missed} since an ISO time: fixes recorded then, and the worked/misses counts of the
    fixes used then. ponytail: the stats keep totals and a last-used time, so a fix used in the window counts all its history."""
    st = _load(_stats_path())
    used = [x for x in (st.get("fixes") or {}).values() if str(x.get("last", ""))[:19] >= since]
    return {"fixes_new": sum(str(r.get("at", "")) >= since[:10] for r in known(p, st)),
            "worked": sum(x.get("worked", 0) for x in used), "missed": sum(x.get("misses", 0) for x in used)}


def _losing(st, fid):
    x = (st.get("fixes") or {}).get(fid) or {}
    return x.get("misses", 0) >= x.get("worked", 0) + 2


def _failure_program(cmd):
    """T-4379: identify a program, Python module or script. Do not read inline source as a script name."""
    import shlex
    cmd = _norm(cmd)
    if re.search(r"[;&|<>$`]", cmd):
        return ""
    try:
        words = shlex.split(cmd)
    except ValueError:
        return ""
    words = words[c._skip_wrappers(words):]
    if not words:
        return ""
    program = os.path.basename(words[0])
    python = re.fullmatch(r"python(?:\d+(?:\.\d+)*)?", program)
    if python and words[1:2] == ["-m"] and len(words) > 2:
        program = words[2]
    elif python or program in _RUNNERS:
        if len(words) < 2 or words[1].startswith("-"):
            return ""
        program = words[1]
    return program if re.fullmatch(r"[\w./+-]+", program) else ""


def _offer_key(sig, cmd, program=None):
    """Different programs with the same message must not spend one another's miss budgets."""
    if program is None:
        program = _failure_program(cmd)
    return c.sha1((sig + "\0" + (program or cmd)).encode("utf-8", "replace")).hexdigest()


# T-14230: fixes that hold on every machine, for failures whose learned pairing named whatever command came next. Each is
# (id, what the signature reads like, what to do); one that keeps missing is dropped as any other fix is.
SHIPPED = (
    ("shipped-time", c.lazy(r"(?:^|[\s'\"‘`])time['\"’]?: (?:no such file|command not found)|run command ['\"‘]time['\"’]"),
     "no `time` program is installed here, only the shell's keyword: put it first with no options (`time timeout 60 CMD`), "
     "and after timeout, nice, env or xargs write `bash -c 'time CMD'`"),
    ("shipped-tail", c.lazy(r"^tail: option used in invalid context"),
     "give tail its count with -n (`tail -n 20 A B`): the short form `-20` takes one file only"),
    ("shipped-plugin", c.lazy(r"no module named ['\"]?plugin(?![\w-])"),
     "`plugin` is imported from the folder that holds it: go to the repository's root first (in Sampo's own checkout a test "
     "runs with `python3 plugin/tests/run.py test_NAME`)"),
)


def _shipped(sig, st):
    return next(({"id": i, "sig": sig, "do": do, "store": "machine", "trusted": True, "by": "shipped"}
                 for i, rx, do in SHIPPED if rx.search(sig) and not _losing(st, i)), None)


def best(p, sig, st=None, file="", program=None):
    """The fix to offer for a failure's signature: an exact match first, then a stored signature found inside it (a
    hand-written one, 'cargo: command not found'); this project's before others; never one that keeps missing.
    T-3804: a generic signature (recall.generic_shape: a message that names nothing of its own) is offered only to a
    fix learned on the same failing file; the shape alone is one of many causes."""
    from sampo import recall  # T-2023: imported on first use (recall imports this module's neighbours)
    st = _load(_stats_path()) if st is None else st
    # T-1865: a signature with under two words ('assertionerror: 0') tells no failure from another: never offered
    fixes = [f for f in known(p, st) if not _losing(st, f["id"]) and len(re.findall(r"[a-z]{3,}", f["sig"], re.I)) >= 2]
    if recall.generic_shape(sig):
        fixes = [f for f in fixes if file and f.get("file") == file]
    # A learned pairing needs both matches in the failure hook. A manually taught signature can stand alone.
    exact = [f for f in fixes if f["sig"] == sig and (not f.get("failed") or program is None
             or (program and program == _failure_program(f["failed"])))]
    # inside: hand-taught only; a learned one (it has `failed`) is a whole failure's text, so whole or nothing
    inside = [f for f in fixes if f["trusted"] and not f.get("failed") and len(f["sig"]) >= 12 and f["sig"] in sig]
    # stable: a learned fix before a repo's hint, this project's first within each; T-14230: a hand-taught fix before a learned one
    exact.sort(key=lambda f: (not f["trusted"], f.get("by") != "taught"))
    top = (exact or inside or [None])[0]
    if top is None or top.get("failed") or not top["trusted"]:  # a person's own teaching stands; a guess from what ran next does not
        top = _shipped(sig, st) or top
    return top


_WHO = re.compile(r"[A-Za-z0-9_.-]{1,40}")


def _who(f):
    """K52: a repo fix's `from` as text an agent may read: a plain name only (it is free text in the repo), else "someone"."""
    frm = str(f.get("from") or "")
    return frm if _WHO.fullmatch(frm) else "someone"


def _say(f, p, st):
    x = (st.get("fixes") or {}).get(f["id"]) or {}
    where = ("built in" if f.get("by") == "shipped" else "learned here" if f["store"] == "project" and not f.get("from") or (p and f.get("from") == p.slug)
             else f"learned in {f['from']}" if f.get("from") else "from this repo's fixes")
    worked = f", worked {x['worked']}×" if x.get("worked") else ""
    if not f["trusted"]:  # K52: it came with the repo (agent-writable text): its command is withheld until a person trusts it
        return c.fit(f"Sampo: this repo's .sampo/fixes.md (from {_who(f)}; not learned on this "
                     f"machine) has a suggested fix for this failure; its command is withheld until a person adopts it "
                     f"(first `fm fix trust {f['id']}` at their terminal, then confirm the displayed record).", 400)
    basis = ", same program and error" if f.get("failed") else ""
    return c.fit(f"Sampo: known fix for this failure ({where}{worked}{basis}): {f['do']}. Try that before anything else.", 400)


MEMORY_NOTE_MAX = 200  # T-14453: the memory notes read for triggers, the most (a bigger folder is not scanned past these)
MEMORY_HEAD = 2048  # bytes of a note read for its front matter
MEMORY_TRIGGER_MIN = 8  # a trigger shorter than this names too much (the owner's words, not a symptom)
_MEMORY = {}  # {(folder, names and mtimes): [(name, trigger)]}: the index is rebuilt once the folder changes


def _memory_folder(p):
    from sampo import tidy  # imported on first use: tidy is large
    return tidy.memory_dir(p.root)


def _trigger(path):
    """The `trigger:` line of a memory note's front matter, '' when it has none or can't be read."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            head = f.read(MEMORY_HEAD)
    except OSError:
        return ""
    front = re.match(r"---\r?\n(.*?)\r?\n---", head, re.S)
    for line in (front.group(1).splitlines() if front else []):
        if line.startswith("trigger:"):
            v = line.partition(":")[2].strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":  # a quoted value loses its quotes, its inner ones stay
                v = v[1:-1]
            return v[:200]
    return ""


def memory_notes(p):
    """T-14453: the owner's own memory notes (the project's memory folder, never the repo's) that name a trigger, as
    (name, trigger) pairs. Fails open: no folder, or one that can't be read, has none."""
    try:
        folder = _memory_folder(p)
        names = sorted(n for n in os.listdir(folder) if n.endswith(".md"))[:MEMORY_NOTE_MAX]
        key = (folder, tuple((n, os.stat(os.path.join(folder, n)).st_mtime_ns) for n in names))
    except (OSError, AttributeError):
        return []
    if key not in _MEMORY:
        found = [(n, t) for n in names if len(t := _trigger(os.path.join(folder, n))) >= MEMORY_TRIGGER_MIN]
        _MEMORY.clear()
        _MEMORY[key] = found
    return _MEMORY[key]


def memory_note(p, sess, err):
    """T-14453 (K01): the memory note whose trigger text the failure's output names, once per symptom per session: a
    note about this symptom, read before the retry. Marks the trigger in the session; None when no note matches."""
    if p is None or not err:
        return None
    said, low = sess.get("noted") or [], err.lower()
    for name, trig in memory_notes(p):
        if trig.lower() in low and trig not in said:
            sess["noted"] = said + [trig]
            return c.fit(f"Sampo: your memory note {name} names this symptom ({trig}); read it before the next try.", 400)
    return None


def on_failure(p, sid, cmd, err):
    """PostToolUseFailure, Bash: remember the failure; the known fix for it, if any, as a note."""
    from sampo import recall
    sig = recall.failure_signature(err)
    if not sig:
        return None
    spath = _session_path(sid)
    sess = _load(spath)
    offered = sess.get("offered") or {}
    norm = c.cmd_for_log(_norm(cmd), 300)
    program = _failure_program(norm)
    key = _offer_key(sig, norm, program)
    if key in offered:  # offered, and the same failure again: it didn't work
        _bump(offered.pop(key), misses=1)
    st = _bump(sig=sig, seen=1)
    sess["fail"] = {"sig": sig, "cmd": norm, "left": WINDOW, "at": time.time(),
                    "file": recall.failing_file(err)}
    f = best(p, sig, st, sess["fail"]["file"], program)
    note = None
    if f:
        offered[key] = f["id"]
        _bump(f["id"], offered=1)
        note = _say(f, p, st)
    elif p and escalable(sig) and (st.get("sigs") or {}).get(sig, {}).get("seen", 0) >= ESCALATE \
            and not (st.get("sigs") or {}).get(sig, {}).get("escalated") and _escalates(cmd, sig):
        _bump(sig=sig, escalated=True)
        _escalate(p, sig)
    if note is None:
        note = memory_note(p, sess, err)  # T-14453: a memory note whose trigger the output names
    sess["offered"] = offered
    _save(spath, sess)
    return note


_STOCK = frozenset({"invalid syntax", "0 != 0"})  # T-8382: CPython's and unittest's stock messages name no cause


def escalable(sig):
    """T-8382: a failure a taught fix could ever be offered for, so a task to remove its cause names a real cause: not a
    signature best() never offers (under two words, T-1865), a generic shape, or a stock message with nothing else."""
    from sampo import recall
    if len(re.findall(r"[a-z]{3,}", sig or "", re.I)) < 2 or recall.generic_shape(sig):
        return False
    return sig.partition(":")[2].strip() not in _STOCK


def _escalates(cmd, sig):
    """Whether a signature met ESCALATE times files its recurring task (T-3440, T-3717, T-3886, T-6540: the count alone
    filed "ls: cannot access", "head: cannot open" and a bare traceback header as obstacles). A look around that finds
    nothing is a probe, not an obstacle; a signature with no cause is recall's own gate, which these skipped. T-8368: a red
    test class is the work at hand, not an obstacle a taught command clears, and its lowercased name selects no test: eight
    such tasks named nothing to fix. One that hits several tasks is still recall's recurring failure."""
    from sampo import recall
    return not _LOOK.match(_norm(cmd)) and not sig.startswith("failed class: ") and recall._capturable(sig)


def _escalate(p, sig):
    title = (f"Recurring obstacle: {c.fit(sig, 90)} (met {ESCALATE} times, no known fix): remove its cause, or teach "
             f"the fix with fm fix add")
    try:
        subprocess.run([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), "capture", title, "--type", "FIX", "--source",
                        "discovered", "--anyway"],  # T-1662: deduped by signature already
                       cwd=p.root, stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        pass


def on_success(p, sid, cmd):
    """PostToolUse, Bash, success: the fix for the session's last failure, when this is one; a fix that was offered
    and now passed counts as worked. Returns the failed command it paired with (T-2369: redacted, cut to 300 as the
    failure was kept), else None. The hook then logs `fix_paired` on the active task (data failed, cmd: this command),
    which fmmiss reads: a pairing closes a capability miss only while the missing tool is present now and the
    command is no no-op (touch, mkdir, true, :, test, [)."""
    paired = None
    spath = _session_path(sid)
    if not os.path.exists(spath):
        return None
    sess = _load(spath)
    fail = sess.get("fail")
    norm = c.cmd_for_log(_norm(cmd), 300)  # as the failure was kept, so a long or secret-bearing retry still matches
    if not fail or _LOOK.match(norm):
        return
    if time.time() - float(fail.get("at") or 0) > 1800 or norm == fail.get("cmd") or fail.get("edited") \
            or _WRITES.search(norm):  # T-1771: or this command changed files itself
        sess.pop("fail", None)  # stale, a retry that passed, or the code changed in between (a code fix, not this)
    elif _relates(fail.get("cmd", ""), norm):
        offered = sess.get("offered") or {}
        key = _offer_key(fail["sig"], fail["cmd"])
        if key in offered:
            _bump(offered.pop(key), worked=1)
        # ok: this machine saw the command pass (K52: only a record marked so may name a pairing in a brief; a taught or
        # copied record never is, and a trust copy does not carry the mark)
        add(p, {"sig": fail["sig"], "do": f"run `{c.cmd_for_log(norm, 200)}` instead of `{c.cmd_for_log(fail['cmd'], 120)}`", "cmd": norm,
                "failed": fail["cmd"], "from": p.slug if p else "", "file": fail.get("file", ""), "ok": "1"}, by="learned")
        sess.pop("fail", None)
        paired = fail["cmd"]
    else:
        fail["left"] = int(fail.get("left") or 0) - 1
        if fail["left"] <= 0:
            sess.pop("fail", None)
    _save(spath, sess)
    return paired


def on_edit(sid):
    """PostToolUse, a file edit: a pass after it fixed the code, not the command, so it teaches no command fix."""
    spath = _session_path(sid)
    if os.path.exists(spath):
        sess = _load(spath)
        if sess.get("fail"):
            sess["fail"]["edited"] = True
            _save(spath, sess)


def _failed_set(p):
    """T-6795: the normalized failed commands in each store, as read() gives them (each store parsed in full, so the
    same _norm of the same text). Every Bash call used to parse every record (the machine's store is ~850 KB) to find
    the one or none that matches. Kept in fixes-failed.json keyed by each store's mtime, size and ctime (utime cannot
    set ctime) and by _INDEX_V: a store that changed is parsed once, and the calls after it test their command against
    the set. Bump _INDEX_V whenever _norm or read() changes, so an older build's entries are never trusted."""
    path = os.path.join(_shared(), "fixes-failed.json")
    idx = _load(path)
    out, fresh = set(), {}
    for sp in stores(p):
        try:
            st = os.stat(sp)
        except OSError:
            continue
        key = [_INDEX_V, st.st_mtime_ns, st.st_size, st.st_ctime_ns]
        ent = idx.get(sp)
        if isinstance(ent, dict) and ent.get("at") == key and isinstance(ent.get("norm"), list):
            vals = ent["norm"]
        else:
            vals = sorted({_norm(x["failed"]) for x in read(sp) if x.get("failed")})
            fresh[sp] = {"at": key, "norm": vals}
        out.update(v for v in vals if isinstance(v, str))
    if fresh:
        try:
            c.write_atomic(path, json.dumps(dict(idx, **fresh)))
        except OSError:
            pass  # the next call parses again; nothing is lost
    return out


def pre_note(p, sid, cmd):
    """PreToolUse, Bash: a command that failed before, about to run again, once a session: what worked instead.
    Only a fix this machine trusts: one that came with the repo never speaks before a command."""
    norm = c.cmd_for_log(_norm(cmd), 300)
    paths = [x for x in stores(p) if os.path.exists(x)]
    if not paths or not norm or norm not in _failed_set(p):  # T-6795: most calls match none; no full parse for those
        return None
    st = _load(_stats_path())
    f = next((x for x in known(p, st) if x["trusted"] and x.get("failed") and _norm(x["failed"]) == norm
              and not _losing(st, x["id"])), None)
    if not f:
        return None
    spath = _session_path(sid)
    sess = _load(spath)
    warned = sess.get("warned") or []
    if f["id"] in warned:
        return None
    sess["warned"] = warned + [f["id"]]
    sess.setdefault("offered", {})[_offer_key(f["sig"], norm)] = f["id"]
    _save(spath, sess)
    _bump(f["id"], offered=1)
    return c.fit(f"Sampo: `{c.fit(norm, 80)}` failed here before ({c.fit(f['sig'], 80)}); {f['do']}.", 400)


# ------------------------------------------------------------ fm fix

_VERB_WORD = c.lazy(r"(?:^|[|;&\x60]|\b(?:run|call|use|try|invoke))\s*(?:sampo|fm)\s+([a-z][\w-]*)", re.M)


def _unknown_verbs(text):
    """K03: validate obvious command references against the parser's verbs, including ones which omits."""
    named = set(_VERB_WORD.findall(text or ""))
    if not named:
        return []
    from sampo import recall
    return sorted(named - {name.split()[0] for name in recall.verb_docs()})


def brief_lines(p, cmds, limit=3):
    """K07 (T-14453): only observed command pairs matching this brief, never an imported remedy or error."""
    wanted = {x.strip() for x in (cmds or []) if isinstance(x, str) and x.strip()}
    if not wanted or limit <= 0:
        return []
    st = _load(_stats_path())
    out, seen = [], set()
    for f in known(p, st):
        if f.get("store") != "machine" or not f.get("trusted") or f.get("by") != "learned" or f.get("ok") != "1":
            continue
        pair = f.get("failed"), f.get("cmd")
        if not all(pair) or pair in seen or wanted.isdisjoint(pair) or _losing(st, f["id"]):
            continue
        seen.add(pair)
        failed, passed = (c.defang(c.fit(c.plain(cmd), width)).replace("`", "'") for cmd, width in zip(pair, (80, 120)))
        out.append(f"- Failed: `{failed}`. Later passed: `{passed}`.")
        if len(out) >= limit:
            break
    return out


def cmd_fix(args):
    from sampo import cli
    p = c.find_project(os.getcwd()) if not getattr(args, "project", None) else cli.resolve(args)
    st = _load(_stats_path())
    if args.action == "add":
        if not args.text or not args.do:
            raise cli.UsageError('fm fix add "<the error text>" --do "<what gets past it>" [--run "<command>"]')
        from sampo import recall
        sig = recall.failure_signature(args.text) or c.cmd_for_log(args.text, 160)
        for option, text in (("--do", args.do), ("--run", args.run)):
            unknown = _unknown_verbs(text)
            if unknown:
                raise cli.UsageError(f"{option} names an unknown sampo or fm command ({', '.join(unknown)}). "
                                     "See sampo help --all for available commands.")
        rec = {"sig": sig, "do": c.cmd_for_log(args.do, 300), "cmd": c.cmd_for_log(args.run, 300), "from": p.slug if p else ""}
        from sampo import automations  # K52: an agent's shell mints an untrusted fix; only a person's fm fix trust grants it
        person = automations._agent_refusal(p.root if p else os.getcwd()) is None
        if not p and not person:
            raise cli.UsageError("An untrusted fix needs a project store.")
        fresh = add(p, rec, trust=person, by="taught")
        if not fresh and p and person and any(x["id"] == _fid(rec) and (x.get("do") != rec["do"] or x.get("failed"))
                                              for x in read(stores(p)[0])):
            raise cli.UsageError("A project fix has this id but different text. Review it with fm fix list.")
        return cli.out(args, {"id": _fid(rec), "sig": sig, "added": fresh},
                         f"{'Kept' if fresh else 'Already known'}: `{sig}` → {rec['do']}")
    fixes = known(p)
    rows = [dict(f, **{k: ((st.get("fixes") or {}).get(f["id"]) or {}).get(k, 0) for k in ("worked", "misses", "offered")})
            for f in fixes]
    if args.action in ("rm", "trust"):
        try:
            if (args.text or "").isdigit() and len(args.text) < 10:
                n = int(args.text)
                if not 1 <= n <= len(rows):
                    raise IndexError(n)
                row = rows[n - 1]
            else:
                row = next(f for f in rows if f["id"] == args.text)
        except (IndexError, StopIteration):
            raise cli.UsageError(f"no fix {args.text}: fm fix list numbers them")
        if args.action == "trust":  # the person's call: a fix that came with the repo, adopted on this machine
            from sampo import automations  # K52: the repo's remedy is granted by a person at a terminal, never by an agent
            why = automations._agent_refusal(p.root if p else os.getcwd())
            if why:
                raise cli.UsageError(f"sampo fix trust is a person's verb, run at their own terminal: {why}")
            if p and _sensitive(p):  # the machine's copy would sit in the shared store: a sensitive project's fixes stay its own
                raise cli.UsageError("sampo fix trust is refused here: this project is sensitive, so its fixes stay in its own "
                                     "store and none is copied to this machine")
            if c.consent_overridden():
                raise cli.UsageError("Trust requires the normal local state folder.")
            full = {k: row.get(k) or "" for k in ("sig", "do", "cmd", "failed")}
            if not getattr(args, "yes", False):  # the whole record is shown before anything is adopted
                result = cli.out(args, {"record": full, "id": row["id"]}, (
                    f"Not adopted yet. Trusting it makes this exact record speak to agents:\n"
                    f"  sig: {full['sig']}\n  do: {full['do']}\n  cmd: {full['cmd']}\n  failed: {full['failed']}\n"
                    f"Run: fm fix trust {row['id']} --yes"))
                _preview(p, row, False)
                return result
            _preview(p, row, True)
            if row["store"] != "machine":
                approved = _clean({**full, "by": "adopted", "from": _who(row)})
                if _fid(approved) != row["id"] or not _append(stores(p)[-1], approved):
                    raise cli.UsageError("The local record changed. Review the current fix again.")
            return cli.out(args, {"trusted": row["id"]}, f"Trusted on this machine: `{row['sig']}` → {row['do']}")
        n = remove(p, row["id"])
        return cli.out(args, {"removed": n}, f"Removed from {n} store(s)." if n else f"No fix {args.text}.")
    from sampo import automations  # K52: an agent's shell sees an untrusted record's text withheld, as a brief does
    agent = automations._agent_refusal(p.root if p else os.getcwd()) is not None
    if agent:
        rows = [f if f["trusted"] else {**{k: f[k] for k in ("id", "sig", "store", "trusted", "worked", "misses", "offered")},
                                       "do": "(withheld)", "cmd": "", "failed": "", "from": _who(f), "by": "repo"}
                for f in rows]
    if getattr(args, "json", False):
        return cli.out(args, rows, None)
    if not rows:
        return print("No known fixes yet. Sampo keeps one when a failed command is followed by one that gets past it; "
                     'teach one with fm fix add "<error>" --do "<what works>".')
    for i, f in enumerate(rows, 1):
        tally = f" · worked {f['worked']}×" if f["worked"] else ""
        tally += f" · missed {f['misses']}×" if f["misses"] else ""
        if f["trusted"]:
            print(f"{i}. `{c.fit(f['sig'], 70)}` → {c.fit(f['do'], 110)}  ({f['store']}{', from ' + f['from'] if f.get('from') else ''}{tally})")
        elif agent:
            print(f"{i}. `{c.fit(f['sig'], 70)}` → (withheld)  (id {f['id']}, from {_who(f)}, untrusted: withheld until a person "
                  f"runs fm fix trust {f['id']} --yes{tally})")
        else:  # a person's shell: the whole untrusted record, untruncated, before a trust
            print(f"{i}. `{f['sig']}` → {f['do']}  (id {f['id']}, from {_who(f)}, untrusted: a hint until fm fix trust "
                  f"{f['id']} --yes{tally})\n     cmd: {f.get('cmd') or '-'}\n     failed: {f.get('failed') or '-'}")
