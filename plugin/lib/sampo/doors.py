"""T-2342: Sampo stops only at an irreversible, ambiguous step. Each plan step and verify command is sorted by door
when the task is focused: a command the guard puts in a category (or can't read) is the guard's, with its run-time
stop and grant path untouched; a step naming a path git doesn't track is a local one-way step; the rest are two-way.
A local one-way step gets a verified snapshot and an Undo line, or runs only when the request asked for it and the
brief has one reading, or parks the task for the final report. Never changes fmguard: it only reads its categories."""
import glob
import hashlib
import json
import os
import re
import shlex
import stat
import subprocess
import tempfile

from sampo import core as c

CAP = 20 * 1024 * 1024  # bytes a snapshot may hold (FM_DOOR_CAP overrides); state grows by at most this per step
FILES = 2000  # entries a snapshot may hold: the copy and the hash stay bounded in time too
CONFIDENCE = 90  # the percent a verified snapshot's step is not reversed: the Undo line restores what it names
_TICK = re.compile(r"`([^`\n]+)`")
# ponytail: a verb gates which untracked paths a step "names" (reading /etc/hosts isn't a door); a step that changes a
# file with another word is read as two-way here and still met by the guard when its command runs
_DESTROY = re.compile(r"(?i)\b(delet\w*|remov\w*|rm|eras\w*|wip\w*|purg\w*|drop\w*|truncat\w*|overwr\w*|rewrit\w*|replac\w*|"
                      r"renam\w*|mv|mov(?:e|es|ed|ing)|clean\w*|reset|prun\w*|migrat\w*|convert\w*|regenerat\w*|clobber\w*|"
                      r"discard\w*|edit\w*|updat\w*|modif\w*|writ\w*|shred\w*|compress\w*|gzip|sed|tee)\b")
_NEGATE = re.compile(r"(?i)\b(?:don'?t|do not|dont|never|not|no|without|avoid|keep|leave|preserve|except|skip|stop|nothing|none|neither)\b")
# commands whose every non-flag word is a file they change; the others (cp, mv, redirects, ...) come from the guard's own
# write-target parse, fmguard.write_targets
_ALLARGS = {"rm", "rmdir", "unlink", "shred", "truncate", "gzip", "gunzip", "bzip2", "xz", "sed", "tee", "dd"}
_SYSTEM = ("/usr", "/bin", "/sbin", "/etc", "/lib", "/lib64", "/boot", "/dev", "/proc", "/sys",  # T-6118
           "/private/etc")  # T-6707 review: macOS's /etc is a link to /private/etc, which _expand's realpath reads
_REGEN = {"build", "dist", "node_modules", "__pycache__", ".venv", "target", ".cache"}  # ignored AND rebuilt by a command
_PLACE = {"from", "under", "in", "inside", "into", "to", "at", "on", "of", "below", "beneath", "within"}  # T-4370
_PATHS = 50  # paths one step may name: the snapshot, its copy and the hash stay bounded


def _cap():
    try:
        return int(os.environ.get("FM_DOOR_CAP", CAP))
    except ValueError:
        return CAP


def _ctx(p, b):
    import fmguard
    home = os.path.expanduser("~")
    return fmguard.Ctx(cwd=p.root, project_root=fmguard.project_root_for(p.root, home), home=home,
                       foreman_home=c.foreman_home(), state_dir=c.state_dir(), state_fallbacks=c.state_fallbacks(),
                       scratch=[x for x in ("/tmp", "/var/tmp", os.environ.get("TMPDIR")) if x],
                       task_id=b.id if b else None)


def _cats(cmds, ctx):
    """The guard's own category for each command, whichever it puts one on; a command it can't read counts too
    (fail closed: a stop the guard would make at run time is never Sampo's to decide)."""
    import fmguard
    out = []
    for cmd in cmds:
        try:
            out += [cat for cat, _ in fmguard.check_bash(cmd, ctx)]
        except Exception:  # noqa: BLE001 — any failure to classify is the guard's call
            out.append("unclassified")
    return sorted(set(out))


def _tokens(text):
    """Path-like words of a step: one with a '/' or a '.', no flag or URL. T-4370: a lone '/' between two words is
    prose ('Releasing / Decision', 'and / or'), not the filesystem root, unless the word before it is a destroy verb or
    a place word ('delete /', 'from / to'): a step that names the root as a place stays a door no copy covers."""
    words = [w.strip("\"'()[]{},;:").rstrip(".") for w in re.split(r"[\s`]+", text)]
    for i, w in enumerate(words):
        if w and "://" not in w and not w.startswith("-") and ("/" in w or "." in w) and w not in (".", ".."):
            if not w.strip("/") and 0 < i < len(words) - 1 and words[i - 1] and words[i + 1] \
                    and not _DESTROY.fullmatch(words[i - 1]) and words[i - 1].lower() not in _PLACE:
                continue
            yield w


def _full(root, tok):
    return os.path.join(root, os.path.expandvars(os.path.expanduser(tok)))


def _inside(path, root):
    return os.path.commonpath([path, root]) == root


def _expand(tok, root):
    """The existing paths a word names: $VAR and ~ expanded, a glob matched; each repo-relative when inside it, else absolute."""
    full = _full(root, tok)
    hits = sorted(glob.glob(full)) if any(ch in full for ch in "*?[") else [full] if os.path.lexists(full) else []
    rroot = os.path.realpath(root)
    out = []
    for h in hits[:_PATHS]:
        real = os.path.join(os.path.realpath(os.path.dirname(h)), os.path.basename(h))  # the leaf is never followed
        out.append(os.path.relpath(real, rroot) if _inside(real, rroot) or real == rroot else real)
    return out


def _local(path, root):
    """'root' for the repo itself or a folder above it; 'local' for an existing path git doesn't track (outside the repo,
    untracked, or ignored but not a rebuilt folder: .env, *.db); else None (tracked, or regenerable)."""
    rroot = os.path.realpath(root)
    real = os.path.normpath(os.path.join(rroot, path))
    if os.path.commonpath([real, rroot]) == real:
        return "root"
    if not _inside(real, rroot):
        if _system(path, root):
            return None  # T-6118: a system path is never a snapshot or undo target (/bin/sh was copied to /usr/bin/sh)
        return "local"  # T-6707 review: a repo under /usr/src/app keeps its own .env local, so _SYSTEM only applies outside it
    if _REGEN & set(os.path.relpath(real, rroot).split(os.sep)):
        return None
    if not (stat.S_ISREG(m := os.lstat(real).st_mode) or stat.S_ISLNK(m) or stat.S_ISDIR(m)):
        return "local"  # a FIFO, socket or device: git never lists it, and nothing can copy it back
    try:
        ign = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", rroot, "check-ignore", "-q", "--", real], capture_output=True, timeout=10).returncode
        if ign != 1:
            return "local"  # ignored (0), or git can't say (128): untracked until it says otherwise
        r = subprocess.run(c.git_argv(rroot, "ls-files", "--others", "--exclude-standard", "-z", "--", real),
                           capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return "local"
    return "local" if r.returncode != 0 or r.stdout else None


def _system(path, root):
    """T-6118: a path outside the repo under a system folder (/usr, /bin, ...). Still a one-way door when destroyed, but
    never snapshot or undone: a copy of /bin/sh restored over /usr/bin/sh is the damage it guards against."""
    real = os.path.normpath(os.path.join(os.path.realpath(root), path))
    if os.path.islink(real):  # T-6707 review: a destroy of a link is a destroy of its target (link -> /usr/bin/sh)
        real = os.path.realpath(real)
    if _inside(real, os.path.realpath(root)):
        return False
    return _in_system(real)


def _in_system(p):
    """T-6118: whether a path is under a system folder (_SYSTEM): the one rule _system and _sysword share. Case-insensitive
    (T-6707 review: a case-insensitive disk, macOS, has /USR/bin/sh = /usr/bin/sh), with '/' or the OS separator."""
    low = p.replace(os.sep, "/").lower()
    return any(low == d or low.startswith(d + "/") for d in _SYSTEM)


def _bare(text):
    """Plain words of a step that could be a file or folder name (checked against the disk by _expand)."""
    for w in re.split(r"[\s`]+", text):
        w = w.strip("\"'()[]{},;:").rstrip(".")
        if re.fullmatch(r"\w[\w.-]*", w) and len(w) > 1 and not w.isdigit():  # a word with a '/' is _tokens' (and its parent isn't named)
            yield w


def _cmd_targets(cmd):
    """Words a shell command changes: the guard's own write targets, plus every file word of the destroying commands."""
    import fmguard
    out = []
    for seg in re.split(r"&&|\|\||[;|\n]", cmd):
        try:
            words = shlex.split(seg)
        except ValueError:
            out += list(fmguard.write_targets(seg))
            continue
        while words and (re.fullmatch(r"\w+=\S*", words[0]) or words[0] in ("then", "do", "else", "elif", "if", "!", "{",
                                                                             "(", "time", "while", "until")):
            words = words[1:]  # assignments and shell keywords: the program is the next word
        # T-2435: touch and mkdir write a path but destroy nothing in it (a redirect on the same segment still counts)
        if not (words and os.path.basename(words[0]) in ("touch", "mkdir") and not re.search(r"[<>]", seg)):
            out += list(fmguard.write_targets(seg))
        if words and os.path.basename(words[0]) in _ALLARGS:
            out += [w[3:] if w.startswith("of=") else w for w in words[1:] if not w.startswith("-") and not re.fullmatch(r"s/.*/.*/\w*|\d+", w)]
    return out


_CLAUSE = re.compile(r"(?i)(?<!\be\.g\.)(?<!\bi\.e\.)(?<!\beg\.)(?<!\bcf\.)(?<!\betc\.)(?<!\bvs\.)(?<=[.!?;])\s+|[\n;]+")
# T-4821: sentence and clause ends; an abbreviation (e.g., i.e., cf., etc., vs.) is not one
_REFER = re.compile(r"(?i)\b(they|them|it|its|these|those|the following|the above|each|both)\b")
_JOIN = {"and", "or", "plus", "also"}
_BULLET = re.compile(r"^\s*(?:[-*•+>]|\d+[.)])\s*")


def _continues(clause):
    """T-4821 review: a clause that carries on the destroy before it: a list of names or bullets, or one that refers back
    to the names ('They are in data/rows.csv'). Other prose is its own clause, so 'run test_x after' stays out.
    Known miss (fails open): a target in a following clause with no pronoun and no bare list ('Delete old rows. Target:
    data/rows.csv') is not read as acted on. Over-marking fails closed. No path-like rule is added for it: that would
    mark 'run test_x.py after' again."""
    if _REFER.search(clause):
        return True
    words = [w for w in _BULLET.sub("", clause).split() if w]
    return not words or len(words) == 1 or all(w.lower() in _JOIN or "/" in w or "." in w for w in words)


# T-5775: a write step names its source after 'from' ('Write tests red first from /proc/stat'); that path is read from,
# never changed, so the step's destroy word does not make it a door
_AUTHOR = re.compile(r"(?i)^\s*(?:[-*•+>]|\d+[.)])?\s*(?:then\s+|and\s+)?(?:write|writes|written|add|adds|create|creates|"
                     r"record|records|generate|make|makes|draft|save|log)\b")
_SOURCE = re.compile(r"(?i)\bfrom\s+\S+")
# T-6118: a destroy word is a command only where it leads its clause (after a bullet, or after run, execute, then, and,
# also) or sits in backticks; 'a test path, python -c, /bin/sh' in a prose list names no destroy
_LEAD = re.compile(r"(?i)(?:^|[-*•+>]|\d+[.)]|\b(?:run|execute|then|and|also))\s*$")
_RUN = re.compile(r"(?i)\b(?:run|execute)\s+")
# T-7844: a stated temp-dir destination ('in a temp dir', 'to /tmp/x'); a write there changes nothing the repo or home holds
_TEMP = re.compile(r"(?i)\b(?:in|into|inside|under|within|to|at|on)\s+(?:(?:a|an|the|my|its|some)\s+)?(?:temp(?:orary)?|tmp)\s+"
                   r"(?:dirs?|directory|folder)\b|\b(?:in|into|inside|under|within|to|at|on)\s+/(?:private/)?(?:var/folders|tmp)(?:/|\b)")


def _sysword(w):
    return _in_system(w)  # T-6707 review: the same rule as _system (case-insensitive, one copy)


def _run_args(clause):
    """T-6707 review: after 'run' or 'execute' a command ends at the first comma or parenthesis, so the list after it
    ('Run rm with a test path, python -c, /bin/sh') names other things, not the command's targets. Kept whole when the
    list names a destroy or a path of its own ('Run rm data/a.csv, data/b.csv'); a system path in it is no target."""
    m = _RUN.search(clause)
    if not m:
        return clause
    cut = re.search(r"[,(]", clause[m.end():])
    if not cut:
        return clause
    head = clause[:m.end() + cut.start()]
    rest = clause[m.end() + cut.start():]
    if not _command_destroy(clause[m.end():len(head)]):  # the destroy must be the command after 'run'
        return clause
    if _command_destroy(rest) or any(not _sysword(w) and ("/" in w or "." in w) for w in _tokens(rest)):
        return clause  # T-6707 review: the list is more targets, not only a list of test cases
    return head


_BARE_END = re.compile(r"(?i)\s*(?:it|them|those|these|that|this|everything)?\s*[.!?]?\s*$")


def _sources(clause):
    """T-5775 review: a 'from X' is a source, not a target, unless a destroy word in the clause may govern X ('Write the
    migration and delete the rows from data/rows.csv' keeps data/rows.csv). The clause's own authoring verb is not searched.
    T-6707 review: any destroy word keeps every 'from X' (fails closed): 'Record the counts from data/rows.csv, then truncate
    it' has its object after the 'from', so the position test alone read data/rows.csv as a source and missed the truncate."""
    pieces = clause.split(",")
    if any(_BARE_END.match(p, m.end()) for p in pieces for m in _destroys(p)):
        return clause  # a destroy with no object of its own, or a pronoun ('then truncate it'), governs the 'from X'
    # T-5775: a destroy with its own object ('then remove the stale marker file') governs only its own piece
    return ",".join(p if _destroys(p) else _SOURCE.sub(" ", p) for p in pieces)


def _destroys(piece):
    """T-5775: the destroy words of one comma piece, after its authoring verb ('Write' is not one)."""
    a = _AUTHOR.match(piece)
    return list(_DESTROY.finditer(piece, a.end() if a else 0))


_OBJECT = re.compile(r"(?i)\s+(?:(?:the|a|an|these|those|this|all|old)\s+)*[^\s,;]*[/.][^\s,;]*")
# T-6707 review: a destroy word with a path as its object ('Next, remove data/old.csv', 'Step 1: delete data/old.csv')
_REACH = re.compile(r"(?i)(?:\s+[^\s,;]+)*?\s+(?:[^\s,;]*/[^\s,;]*|[^\s,;]+\.\w+)")
# T-6707 review: a path anywhere later in the destroy word's comma piece ('delete the stale rows in data/rows.csv'); the
# chain stops at a comma or ; so a path in another list item is not reached. ponytail: linear scan per clause, no cap.


def _command_destroy(clause):
    for m in _DESTROY.finditer(clause):
        before = clause[:m.start()]
        if (before.count("`") % 2 == 1 or _LEAD.search(before) or _OBJECT.match(clause, m.end())
                or _REACH.match(clause, m.end())):
            return True
    return False


def _acted(head):
    """T-4821: the names a prose step acts on. A clause with a destroying word counts, as does a clause that continues
    it (_continues); other prose is left out, so a path another clause merely talks about (a platform fact, a test's
    name) is not a door. Over-marking fails closed. T-5775: a source after 'from' in a clause an authoring verb leads
    is not one of the names."""
    on = False
    for clause in _CLAUSE.split(head):
        if _command_destroy(clause):
            on = True
        elif not _continues(clause):
            on = False
        if on:
            run = _run_args(clause)  # T-6707 review: the list after 'run' is not the command's targets
            if _AUTHOR.match(run) and _TEMP.search(run) and not any(_destroys(p) for p in run.split(",")):
                continue  # T-7844: a write to a stated temp dir names no real path; a real destroy in it still counts
            prose = _sources(run) if _AUTHOR.match(run) else run  # T-6707 review: a 'from X' a destroy word governs stays
            yield from (*_tokens(prose), *_bare(prose))
            if run != clause:  # T-6707 review: a bare word of that list ('Run rm -rf old, config') still names a path to check
                yield from _bare(clause[len(run):])


def _one(where, text, shell, ctx_of, root, local_only=False):
    head = text.split("Undo:", 1)[0]
    cmds = [text] if shell else _TICK.findall(head)
    toks = [t for cmd in cmds for t in _cmd_targets(cmd)]
    if not shell:
        toks += list(_acted(head))
    # T-3677: a local door needs a path, so the gate skips the guard (~9 ms of its patterns compiled) when none is named
    cats = _cats(cmds, ctx_of()) if cmds and (toks or not local_only) else []
    paths, named, flag = [], [], None
    if not cats:
        for t in dict.fromkeys(toks):
            hits = [(h, "system" if _system(h, root) else _local(h, root)) for h in _expand(t, root)]
            hits = [(h, k) for h, k in hits if k]
            if hits:
                named.append(t)
                flag = flag or any(k == "root" for _, k in hits)
                paths += [h for h, k in hits if k != "system" and h not in paths]  # T-6118: a system path is named, never copied
    return {"where": where, "door": "guard" if cats else "local" if named else "two-way", "cats": cats, "paths": paths[:_PATHS],
            "named": named, "root": True if flag else None}


def classify(p, b, local_only=False):
    """[{where: 'step N' | 'verify N', door: guard | local | two-way, cats, paths}] for every step and verify command;
    local_only (the gate's) reads a guard's door that names no path as two-way, every local door unchanged."""
    box = []

    def ctx_of():
        if not box:
            box.append(_ctx(p, b))
        return box[0]
    rows = [_one(f"step {s.n}", s.text, False, ctx_of, p.root, local_only) for s in b.steps()]
    for a in b.acceptance():
        cmd = c.verify_of(a.text)
        if cmd:
            rows.append(_one(f"verify {a.n}", cmd, True, ctx_of, p.root, local_only))
    return rows


def brief_gaps(p, b):
    """T-4821: the door gaps a builder brief refuses on, read with no write (no snapshot, Undo line, decision or park).
    A step that names the repo itself or a folder above it gets no copy and parks at focus, so the brief refuses it too.
    T-7845: so does a local one-way step the gate can't copy (over the cap, a FIFO, a step with evidence) that the request
    doesn't name: focus parks it, so the brief refuses it with the reason.
    Paths inside the repo that git doesn't track are not refused here: a lane's checkout has none of them, so focus sees
    no door there either."""
    out = []
    raw = b.section("Raw request")
    acs = {str(a.n): c.verify_of(a.text) for a in b.acceptance() if not a.checked}
    undone = [str(x) for x in b.meta.get("door_undone") or []]
    for d in classify(p, b, local_only=True):
        kind, _, n = d["where"].partition(" ")
        if d["door"] != "local":
            continue
        if kind == "step":
            step = next((s for s in b.steps() if str(s.n) == n and not s.done), None)
            if step is None or c.undo_ok(step.text, c.earlier_steps(b, step.n), p.root):
                continue
            text = step.text
        elif kind == "verify" and acs.get(n):  # focus parks a verify door too (gate), so the brief refuses it
            text = acs[n]
            if c.undo_ok(text, (), p.root) or c.door_hash(text) in undone:
                continue
        else:
            continue
        if d["root"]:
            out.append(c.door_gap(f"{kind} {n}"))
            continue
        # T-7845: a local door the gate would park (no copy can be made, and the request doesn't name it) is refused here too
        why = _no_copy(p, b, kind, n, d)
        if why and not (all(_named(raw, t) for t in d["named"]) and not _ambiguous(b)):
            names = ", ".join(d["named"] or d["paths"])  # the reason sits before any " (": gap_line keeps a long gap's first clause
            out.append(f"{c.door_gap(f'{kind} {n}').split(' (', 1)[0]}: no copy of {names}, {why}; the request doesn't name it")
    return out


def _no_copy(p, b, kind, n, d):
    """T-7845: why the gate can't copy a non-root local door before its step or verify runs ('' when it can). The brief and
    gate share this rule, so a brief never passes a door that focus parks: a step with evidence is fixed, and a copy that
    _copy_plan refuses is no copy at all. Reads only (no copy, Undo line, decision or park)."""
    if not d["paths"]:  # only a system path is named: focus parks it too (no copy-able path), so the brief refuses it
        return "it names a system path, which a copy can't cover"
    if kind == "step" and b.has_evidence(step=int(n)):
        return "the step already has evidence, so its text is fixed"
    try:
        return _copy_plan(p, d["paths"], _cap())[4] or ""
    except OSError as e:
        return f"no snapshot ({type(e).__name__})"


_PROSE_OK = frozenset("run then and check list show read see confirm count find print with the a in of to for from that it each "
                      "all any no is are were step".split())  # T-5890: the only words a check-only step's prose may hold (an allow-list)


_ENV = re.compile(r"(?i)\bgit\b(?!\s+(?:status|rev-parse)\b)|\bconfig\b|fsmonitor|hookspath|\bexport\s|\b[A-Za-z_]\w*=\S")
# an earlier step that may set git's config or an environment variable: any git but status/rev-parse, config, a hook, export, NAME=v


_CONFIG = re.compile(r"(?:^|/)\.[^/]+$|(?:rc|\.cfg|\.ini|\.toml|\.conf)$|(?:^|/)\.git(?:/|$)")  # a dotfile, a config, anything under .git


def check_only(text, before, root):
    """T-5890: whether a step (its text before any 'Undo:') provably only reads, so 'Undo: nothing changes' is true of it.
    It needs a `command` in ticks and every segment of it (&&, ||, ;, |) must pass fmguard.read_only (no write flag,
    redirect, substitution, assignment or backgrounding) and write no target of its own. Of git only status and rev-parse
    qualify (diff, log, show, blame and grep run drivers the repo configures). A test run never qualifies: a
    conftest.py, a config, a plugin or the environment makes it run repo code. The prose around the commands must carry
    only words of _PROSE_OK (numbers and punctuation too) and no path at all (the commands name the places). No earlier step,
    done or open (before: their texts), may name a dotfile or config the readers would then read (.gitattributes, .git/config),
    run `git config` or set an environment variable.
    Fails closed on anything else."""
    import fmguard
    head = text.split("Undo:", 1)[0]
    cmds = _TICK.findall(head)
    prose = _TICK.sub(" ", head)
    if not cmds or any(w.lower() not in _PROSE_OK for w in re.findall(r"[^\W\d_][\w'-]*", prose)) or any(_tokens(prose)):
        return False
    if any(re.fullmatch(r"[/.]+", w) for w in (x.strip("\"'()[]{},;:").rstrip(".") for x in prose.split()) if w):
        return False  # '../', '/' and the like: _tokens reads a lone '/' as prose
    if any(_ENV.search(e) for e in before) or any(_CONFIG.search(t) for e in before for t in _tokens(e.split("Undo:", 1)[0])):
        return False  # an earlier step may write the config a reader here would read, or set what it reads
    for cmd in cmds:
        if "&" in cmd.replace("&&", "") or re.search(r"[<>`]|\$\(|\bsudo\b", cmd) or _cmd_targets(cmd):
            return False
        if re.search(r"[\"'\\]", cmd):
            return False  # a quoted or escaped word reads differently to a split on spaces than to the guard's tokenizer
        for seg in re.split(r"&&|\|\||[;|\n]", cmd):
            if seg.strip() and not fmguard.read_only(seg, root):
                return False
        for part in fmguard._split(fmguard._tokens(cmd)):  # the guard's own argv, so git is git however it is written
            if part.argv and part.argv[0] == "git" and part.argv[1:2] not in (["status"], ["rev-parse"]):
                return False  # git diff, log, show, blame, grep run drivers the repo sets (textconv, diff.external, core.pager)
    return True


def autofill_undo(p, b):
    """T-5890: 'Undo: nothing changes (check-only step)' written on each open step that reads as a local one-way door
    (brief_gaps' own test) and provably only reads (check_only). Returns one note per step; a step with
    evidence, a done step or a real Undo line is left alone."""
    notes = []
    rows = {d["where"]: d for d in classify(p, b, local_only=True)}
    for s in b.steps():
        d = rows.get(f"step {s.n}")
        before = c.earlier_steps(b, s.n)
        if s.done or not d or d["door"] != "local" or not d["root"] or c.undo_ok(s.text, before, p.root) or not check_only(s.text, before, p.root):
            continue
        try:
            b.edit_step(s.n, f"{s.text.split('Undo:', 1)[0].rstrip().rstrip('.')}. Undo: {c.CHECK_UNDO} (check-only step)")  # replace a bare "Undo: none", never stack a second
        except c.PolicyError:
            continue
        notes.append(f"step {s.n}: wrote 'Undo: {c.CHECK_UNDO}' (it only reads)")
    return notes


def overwritten(root, cmd):
    """T-4466: the existing paths git doesn't track that a verify command would write over or remove, as the gate reads
    them (classify's own targets and tests), so a refusal can be put to a planner with the paths named."""
    out = []
    for t in dict.fromkeys(_cmd_targets(cmd)):
        # T-6707 review: _system also counts (/bin/sh): _local gives it no snapshot or undo (T-6118), but a verify command
        # that writes over it is still an overwrite the planner must see
        out += [h for h in _expand(t, root) if (_local(h, root) in ("root", "local") or _system(h, root)) and h not in out]
    return out[:_PATHS]


def unmade(root, cmd):
    """T-4466: the plain paths a command writes that are not there now: what a run of it would make. A caller that
    runs a check before any work (sampo code's plan check) removes the ones it made, so the gate doesn't then meet the
    check's own output as somebody's data."""
    full = (_full(root, t) for t in dict.fromkeys(_cmd_targets(cmd)) if not any(ch in t for ch in "*?[$`"))
    return [f for f in full if not os.path.lexists(f)]


def reply_door(text, p):
    """'one-way' when a reply's question is about a command the guard stops (a backticked one it categorizes, or a word
    of its categories: fmcli's list), else 'two-way'."""
    text = text or ""
    if _cats(_TICK.findall(text), _ctx(p, None)) if _TICK.search(text) else False:
        return "one-way"
    from sampo import cli
    return "one-way" if cli._guard_named(text) else "two-way"


# ---------------------------------------------------------------- snapshot

def _digest(path):
    h = hashlib.sha256()
    if os.path.isdir(path) and not os.path.islink(path):
        walk = []
        for dp, dn, fn in os.walk(path):
            dn.sort()
            walk.append((dp, [*fn, *(d for d in dn if os.path.islink(os.path.join(dp, d)))]))
    else:
        walk = [(os.path.dirname(path), [os.path.basename(path)])]
    for dp, names in walk:
        for name in sorted(names):
            q = os.path.join(dp, name)
            h.update(os.path.relpath(q, path).encode("utf-8", "surrogateescape") + b"\0")
            if os.path.islink(q):
                h.update(os.readlink(q).encode("utf-8", "surrogateescape"))
                continue
            if not stat.S_ISREG(os.lstat(q).st_mode):  # a FIFO would block open() forever
                raise OSError(f"{q} is not a regular file")
            with open(q, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
    return h.hexdigest()


def _same(root, snap, rels):
    """The restore command run into a temp folder gives back what the repo holds now, byte for byte (by hash)."""
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run(["cp", "-a", "--", snap + "/.", tmp + "/"], capture_output=True, timeout=120)
        return r.returncode == 0 and all(os.path.lexists(os.path.join(tmp, rel)) and os.path.lexists(os.path.join(root, rel))
                                         and _digest(os.path.join(tmp, rel)) == _digest(os.path.join(root, rel))
                                         for rel in rels)


def _size(path, cap):
    """(bytes, entries, special): special is true when anything is a FIFO, socket or device (not copied: reading it can block)."""
    st = os.lstat(path)
    if not stat.S_ISDIR(st.st_mode):
        return st.st_size, 1, not (stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode))
    total, n = st.st_size, 0
    for dp, dn, fn in os.walk(path):
        for name in [*fn, *dn]:
            n += 1
            m = os.lstat(os.path.join(dp, name))
            total += m.st_size
            if not (stat.S_ISREG(m.st_mode) or stat.S_ISLNK(m.st_mode) or stat.S_ISDIR(m.st_mode)):
                return total, n, True
            if total > cap or n > FILES:
                return total, n, False
    return total, n, False


def _copy_plan(p, toks, cap):
    """T-7845: the read-only half of _snapshot, so the lane brief and the gate judge a door by one rule. Returns
    (rels, outs, total, count, why): rels the repo paths, outs the paths outside it, total bytes and count entries a copy
    would hold, and why (None when a copy can be made, else the reason). Writes nothing; an OSError (a path that is gone)
    is raised for the caller to report."""
    rroot, rels, outs = os.path.realpath(p.root), [], []
    for t in toks:
        full = _full(p.root, t)
        real = os.path.join(os.path.realpath(os.path.dirname(full)), os.path.basename(full))
        if _inside(real, rroot):
            rels.append(os.path.relpath(real, rroot))
        elif os.path.normpath(real) != real or not os.path.isabs(real):
            return rels, outs, 0, 0, f"{t} is not a plain path (a copy is kept by the path's own name)"
        else:
            outs.append(real)
    total = count = 0
    for name, path in [(rel, os.path.join(rroot, rel)) for rel in rels] + [(o, o) for o in outs]:
        s, k, special = _size(path, cap)
        if special:
            return rels, outs, total, count, "a FIFO, socket or device (a copy can't restore it)"
        total, count = total + s, count + k
    if total > cap or count > FILES:
        return rels, outs, total, count, f"over the snapshot cap ({total // 1024} KB+, {count}+ entries; FM_DOOR_CAP bytes)"
    return rels, outs, total, count, None


def _snapshot(p, tid, key, toks):
    """(Undo command, note) after a copy of the named paths that restores byte for byte, else (None, why not).
    key: 'step3' or 'verify1'. A sidecar <snapshot>.json keeps each path's digest for drift(). T-4377: a path outside
    the repo is copied as well (it was refused unread: a planner's verify that removes its own /tmp binary ended the run
    at the plan), under <snapshot>.out at its absolute place; the Undo command puts each one back in its own place with
    an exact copy, never a tree copied over '/' (that would set the modes of the folders above it). A copy that fails
    or does not verify leaves nothing behind."""
    import shutil
    rroot = os.path.realpath(p.root)
    snap = os.path.join(p.dir, "door-snapshots", f"{tid}-{key}")

    def drop():
        shutil.rmtree(snap, ignore_errors=True)
        shutil.rmtree(snap + ".out", ignore_errors=True)
    try:
        rels, outs, total, count, why = _copy_plan(p, toks, _cap())
        if why:
            return None, why
        drop()
        kept = [(o, os.path.join(snap + ".out", o.lstrip(os.sep))) for o in outs]
        for src, dst in [(os.path.join(rroot, rel), os.path.join(snap, rel)) for rel in rels] + kept:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            r = subprocess.run(["cp", "-a", "--", src, dst], capture_output=True, timeout=120)
            if r.returncode:
                raise OSError("cp failed")
        if not ((not rels or _same(rroot, snap, rels)) and all(_back(src, dst) for src, dst in kept)):
            drop()
            return None, "the snapshot did not verify (restored hashes differ)"
        with open(snap + ".json", "w") as f:  # drift() joins a key on the repo: an absolute one stays itself
            json.dump({"digests": {**{rel: _digest(os.path.join(rroot, rel)) for rel in rels},
                                   **{o: _digest(o) for o in outs}}}, f)
        undo = [f"cp -a {shlex.quote(snap + '/.')} {shlex.quote(rroot + '/')}"] if rels else []
        for src, dst in kept:
            undo += [shlex.join(a) for a in _put_back(dst, src)]
        where = snap if not outs else f"{snap}.out" if not rels else f"{snap} and {snap}.out"
        return " && ".join(undo), \
            f"{', '.join(toks)}: {total} bytes in {count} entries copied to {where} and restored into a temp folder with matching hashes"
    except (OSError, subprocess.SubprocessError) as e:
        drop()
        return None, f"no snapshot ({type(e).__name__})"


def _put_back(kept, place):
    """The commands (argv lists) that put the copy `kept` back at `place` as itself: a folder's contents into the folder
    (made first, `kept/.` never nests it into itself), anything else as one `cp -a`. No cp -T: BSD cp (macOS) has none."""
    if os.path.isdir(kept) and not os.path.islink(kept):
        return [["mkdir", "-p", place], ["cp", "-a", kept + "/.", place]]
    return [["cp", "-a", kept, place]]


def _back(src, dst):
    """T-4377: the exact copy an outside path's Undo runs (_put_back), made into a temp folder, gives back what the live
    path holds now, by hash."""
    with tempfile.TemporaryDirectory() as tmp:
        again = os.path.join(tmp, "x")
        for a in _put_back(dst, again):
            if subprocess.run(a, capture_output=True, timeout=120).returncode:
                return False
        return os.path.lexists(again) and _digest(again) == _digest(src)


def drift(p, tid, n):
    """Paths a step's snapshot covers whose live data exists and differs from the digest stored with the snapshot (a path
    the step removed, or left alone, is not drift). Step done warns on these: the Undo line restores the snapshot's copy."""
    try:
        with open(os.path.join(p.dir, "door-snapshots", f"{tid}-step{n}.json")) as f:
            digests = json.load(f)["digests"]
    except (OSError, ValueError, KeyError, TypeError):
        return []
    out = []
    for rel, was in digests.items():
        live = os.path.join(os.path.realpath(p.root), rel)
        try:
            if os.path.lexists(live) and _digest(live) != was:
                out.append(rel)
        except OSError:
            out.append(rel)
    return out


# ---------------------------------------------------------------- the gate

_h = c.door_hash  # what door_seen and door_undone store for a step or verify text


def _named(raw, tok):
    """The request asks for this path: its whole token (not a longer name or a word inside one), in a clause with a
    destroy verb and with no negation before it ('update the data model' doesn't name src/data; 'don't delete a' doesn't ask)."""
    want = re.escape(tok.lower().replace("\\", "/").removeprefix("./").rstrip("/"))
    pat = re.compile(r"(?<![\w/.~$-])(?:\./)?" + want + r"/?(?![\w/-]|\.\w)")
    for clause in re.split(r"(?<=[.!?;])\s+|[\n;]+", raw.lower()):
        m = pat.search(clause)
        if m and _DESTROY.search(clause) and not _NEGATE.search(clause[:m.start()]) and not _nothing_done(clause, m.start()):
            return True
    return False


def _nothing_done(clause, pos):
    """T-2444: the destroy word nearest the path is followed by 'nothing' ('data/a.csv: delete nothing'), so the path
    is kept. 'delete the table, nothing else' has the path after the verb, so it stays a deletion."""
    near = min(_DESTROY.finditer(clause), key=lambda d: abs(d.start() - pos), default=None)
    return bool(near) and bool(re.match(r"\s+(?:nothing|none|neither)\b", clause[near.end():]))


def _ambiguous(b):
    """M/L: the Interpretation holds two or more distinct readings (one ruled out with a reason doesn't count), or the
    cold rival read the request differently (rival_split, fmsecond; T-2424: T-2341's brief 8 reads it here)."""
    return c.at_least(b.tier, "M") and (bool(b.meta.get("rival_split"))
                                     or c._distinct(c._split_options(b.section("Interpretation"), bullets=False)) >= 2)


def _decide(p, tid, text, why, rejected, kind, confidence=None):
    from sampo import cli
    cli._write_decision(p, text, why, rejected, kind=kind, task=tid, confidence=confidence)
    if confidence is None:
        return
    try:  # a stated confidence is a bet in the calibration ledger, as fm decide --confidence makes it
        from sampo import outcomes
        tb = c.find_brief(p, tid)
        outcomes.bet(p, "decision", confidence, task=tid, key=text.lower(),
                       base=outcomes.base_rate(outcomes.outcomes(p), outcomes._first_finish(p), tb.type, tb.tier))
    except Exception:  # noqa: BLE001 — the ledger never loses the decision just written
        pass


def gate(p, tid):
    """Run when fm focus starts a task: each local one-way step gets a verified snapshot and its Undo line (a decision
    with a confidence), runs unsnapshotted only when the request names it and the brief has one reading (a costly
    decision), or parks the task (a marked step with no Undo line; c.waits_on_user reads it). Returns the park reason or None."""
    from sampo import cli
    b = c.find_brief(p, tid)
    if not b or b.status in c.CLOSED:
        return None
    todo, raw = {s.n: s for s in b.steps() if not s.done}, b.section("Raw request")
    acs = {a.n: c.verify_of(a.text) for a in b.acceptance() if not a.checked}
    old = {k: [str(x) for x in b.meta.get(k) or []] for k in ("door_seen", "door_undone")}
    seen, undone, edits, notes, doors, door_acs, park = list(old["door_seen"]), list(old["door_undone"]), {}, [], [], [], None
    for d in classify(p, b, local_only=True):
        kind, n = d["where"].split()[0], int(d["where"].split()[1])
        text = todo[n].text if kind == "step" and n in todo else acs.get(n) if kind == "verify" else None
        if d["door"] != "local" or not text:
            continue
        head = text.split("Undo:", 1)[0]
        (doors if kind == "step" else door_acs).append(n)
        if c.undo_ok(text, c.earlier_steps(b, n) if kind == "step" else (), p.root) or (kind == "verify" and _h(text) in undone):  # a real way back is there already
            continue
        if d["root"] or not d["paths"]:  # no copy-able path: the repo or a folder above it, or only a system path
            undo, why = None, "it names the repo itself, a folder above it or a system path, which a copy can't cover"
        elif b.has_evidence(step=n) if kind == "step" else False:
            undo, why = None, "the step already has evidence, so its text is fixed"
        else:
            undo, why = _snapshot(p, tid, f"{kind}{n}", d["paths"])
        if undo:
            if kind == "step":
                edits[n] = (text, f"{head.rstrip().rstrip('.')}. Undo: {undo}")
            else:
                undone.append(_h(text))
            notes.append(("snap", head, why, d["paths"]))
        elif not d["root"] and all(_named(raw, t) for t in d["named"]) and not _ambiguous(b):
            (doors if kind == "step" else door_acs).remove(n)
            if _h(text) not in seen:
                notes.append(("ran", head, why, d["paths"]))
        else:
            park = park or f"{kind} {n}"
            if _h(text) not in seen:
                notes.append(("park", head, why, d["paths"]))
        if not undo and _h(text) not in seen:
            seen.append(_h(text))
    doors, door_acs = sorted(set(doors)), sorted(set(door_acs))
    if (doors, door_acs, seen, undone) != (c.door_marked(b), c.door_marked(b, "door_acs"), old["door_seen"], old["door_undone"]) or edits:
        def apply(x):
            for n, (was, new) in edits.items():  # a step edited since it was read keeps its text; door_gaps says so
                cur = next((s for s in x.steps() if s.n == n), None)
                if cur is not None and cur.text == was:
                    x.edit_step(n, new)
            for key, val in (("doors", doors), ("door_acs", door_acs), ("door_seen", seen), ("door_undone", undone)):
                if val:
                    x.meta[key] = val
                else:
                    x.meta.pop(key, None)
        cli.mutate(p, tid, apply, "door_gate", {"doors": doors, "door_acs": door_acs, "park": park})
    for kind, text, why, paths in notes:  # after the brief is saved, and outside every lock (each writer takes its own)
        if kind == "snap":
            _decide(p, tid, f"Snapshot before a one-way step: {text}", f"{why}; the step's Undo line restores it",
                    "ran the step with no copy", "reversible", CONFIDENCE)
        elif kind == "ran":
            _decide(p, tid, f"Ran one-way step the request asked for, without a snapshot: {text}",
                    f"{why}; the request names {', '.join(paths)} and the brief has one reading", "parked it for the final report", "costly")
        else:
            _decide(p, tid, f"Parked {tid} at a one-way, ambiguous step: {text}",
                    f"{why}; the request doesn't name {', '.join(paths)} or the brief has two readings: "
                    f"{c.fit(' '.join(b.section('Interpretation').split()) or 'one reading, not named by the request', 300)}",
                    "ran the step without a copy", "costly")
            c.log_event(p, "door_park", task=tid, data={"door": "one-way", "step": text[:120]}, session=cli.session())
    return c.door_park(c.find_brief(p, tid), p.root) if park else None


def check(p, tid):
    """The gate for fm focus and for a step or criterion changed on an active task: an error in it is a PolicyError naming
    the cause (never a traceback), and a task left with a door that has no real Undo line is refused the way focus does."""
    b = c.find_brief(p, tid)
    if not b or b.status in c.CLOSED:
        return
    try:
        gate(p, tid)
    except c.PolicyError:
        raise
    except Exception as e:  # noqa: BLE001
        raise c.PolicyError(f"{tid}: the one-way door check failed ({type(e).__name__}: {e}); fix that, or write an "
                            f"'Undo: cp -a SNAPSHOT/. .' line on the step by hand")
    if b.status in ("active", "verifying") and (gaps := c.door_gaps(c.find_brief(p, tid), p.root)):
        raise c.PolicyError(f"{tid} has a one-way step on untracked data and needs {', '.join(gaps)}")


def tally(b, root):
    """T-2346: the finish receipt's one line on the plan's local one-way steps: each undone (its Undo line's restore)
    or parked (no way back, left for the final report); '' when the plan had none."""
    marked = c.door_marked(b)
    if not marked:
        return ""
    steps = {s.n: s.text for s in b.steps()}
    parts = [f"step {n} undone ({c.fit(steps[n].split('Undo:', 1)[1].strip(), 60)})" if c.undo_ok(steps.get(n, ""), (), root)
             else f"step {n} parked" for n in marked]
    return f"Doors: {len(marked)} one-way step{'' if len(marked) == 1 else 's'}: " + ", ".join(parts)
