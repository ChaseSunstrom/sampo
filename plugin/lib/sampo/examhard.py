"""T-5054 (slice of T-4419): the hard exam's pack format and the validator that admits a pack.

A pack is one hard problem, written by a model session and kept in machine-local state, never in the repo (its checks
are the answer key):

    <state>/exam-hard/packs/<name>/
        pack.json     {"name", "title", "timeout" (seconds per check, optional), "checks": [{"id", "kind", "cmd"}]}
                      kind "fix": fails on the start tree, passes on the reference; kind "keep": passes on both (a
                      behaviour the start tree has that a careless fix breaks). cmd is an argv list; "{checks}" in an
                      element becomes the checks folder's absolute path; no shell is involved.
        request.txt   what the agent is asked, in words
        start/        the tree the agent gets: no hidden file, no symlink
        reference/    the tree after a known-good solution
        checks/       the scripts the cmds name; the agent never sees this folder
        decoys/       optional: up to 8 folders, each a tree with a plausible wrong answer (T-12826)

check_pack admits a pack only when, in order: the layout is whole, the start tree holds no hidden file or symlink and is
bounded, the pack has at least one fix check, the start tree fails every fix check, the do-nothing answer (the start
tree as it is) scores zero, the start tree passes every keep check, the reference passes every check REPS times, and no
decoy passes them all: a check that a wrong answer passes measures nothing.
Every refusal names its check ({"check": NAME, "detail": TEXT}); a pack with a layout, hidden file or size refusal is
not run at all. Each run is a fresh copy of the tree under a temp folder, with a clean environment and a timeout; the
runner is injectable (runner(argv, cwd, timeout) -> {"rc", "timed_out", "out"}), so tests need no real checks.

The outcome of every check is recorded in <state>/exam-hard/admitted.json with the pack's digest, so status reports a
pack as admitted only while its files are the ones that were checked. Models advise, proof decides: nothing here gates
a close or a merge; it only says whether a pack may be used to measure."""
import collections
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

from sampo import core as c
from sampo import killsafe

REPS = 3  # times the reference must pass each check (a flaky check is no check)
MAX_CHECKS = 50
MAX_FILES = 2000  # per tree
PACK_FILES = 3 * MAX_FILES + 5  # per pack in all: the digest and the replay's pack read stop one past this (T-14208)
MAX_BYTES = 20 * 1024 * 1024  # per tree, and per pack in all (the digest needs the whole pack under it)
MAX_DECOYS = 8
MAX_META = 1024 * 1024  # bytes read of pack.json, request.txt and the admitted record: more is refused, never read whole
MAX_TIMEOUT = 600  # seconds one check may take
DEFAULT_TIMEOUT = 120
BUDGET = 3600  # seconds one pack's whole check may take (each check runs 2 * REPS times: start and reference)
OUT_TAIL = 2000  # bytes of a check's output kept
OUT_CAP = 32 << 20  # T-14008: the most a check may write (RLIMIT_FSIZE, as callcards' FSIZE); a run that reaches it fails
KINDS = ("fix", "keep")
REFUSALS = ("layout", "hidden_file", "size", "fix_checks", "start_fails_fix", "do_nothing_scores_zero",
            "keep_holds_on_start", "reference_passes", "decoy_passes", "budget")
NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,39}")
CHECK_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,59}")


class PackError(Exception):
    """A usage mistake (a bad pack name): exit code 1 at the cli."""


def home():
    return os.path.join(c.state_dir(), "exam-hard")


def packs_dir():
    return os.path.join(home(), "packs")


def admitted_path():
    return os.path.join(home(), "admitted.json")


def pack_dir(name):
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise PackError(f"pack name {name!r}: lowercase letters, digits, - and _, at most 40 characters")
    return os.path.join(packs_dir(), name)


def _refusal(check, detail):
    return {"check": check, "detail": detail}


def _plain(text):
    """Text as a terminal may show it: a pack's title or a file name can carry an escape sequence, so control characters
    print as \\xNN."""
    return "".join(ch if ch.isprintable() else "\\x%02x" % ord(ch) for ch in str(text))


# ---------------------------------------------------------------- loading
def _read_text(path, what):
    """The text of a small metadata file: more than MAX_META bytes is a ValueError, never read whole."""
    with open(path, "rb") as fh:
        data = fh.read(MAX_META + 1)
    if len(data) > MAX_META:
        raise ValueError(f"{what} is over {MAX_META // 1024} KB")
    return data.decode("utf-8")  # a UnicodeDecodeError is a ValueError


def load_pack(path):
    """The pack's manifest as a dict, with its folder under "dir". Raises ValueError (naming what is wrong) when the
    layout or pack.json is not what the format says; nothing here runs a check."""
    if not os.path.isdir(path) or os.path.islink(path):
        raise ValueError(f"{path} is not a pack folder")
    for part, want_dir in (("pack.json", False), ("request.txt", False), ("start", True), ("reference", True),
                           ("checks", True)):
        f = os.path.join(path, part)
        if os.path.islink(f) or not (os.path.isdir(f) if want_dir else os.path.isfile(f)):
            raise ValueError(f"missing {part}{'/' if want_dir else ''}")
    try:
        man = json.loads(_read_text(os.path.join(path, "pack.json"), "pack.json"))
    except (OSError, ValueError) as e:
        raise ValueError(f"pack.json unreadable: {e}") from None
    if not isinstance(man, dict):
        raise ValueError("pack.json is not an object")
    name = man.get("name")
    if name != os.path.basename(os.path.normpath(path)) or not isinstance(name, str) or not NAME.fullmatch(name):
        raise ValueError(f"pack.json name {name!r} is not the folder's name {os.path.basename(path)!r}")
    if not isinstance(man.get("title"), str) or not man["title"].strip():
        raise ValueError("pack.json needs a title")
    try:
        if not _read_text(os.path.join(path, "request.txt"), "request.txt").strip():
            raise ValueError("request.txt is empty")
    except (OSError, ValueError) as e:
        raise ValueError(f"request.txt unreadable: {e}") from None
    t = man.get("timeout", DEFAULT_TIMEOUT)
    if isinstance(t, bool) or not isinstance(t, (int, float)) or not 0 < t <= MAX_TIMEOUT:
        raise ValueError(f"timeout must be 1 to {MAX_TIMEOUT} seconds, not {t!r}")
    checks = man.get("checks")
    if not isinstance(checks, list) or not checks:
        raise ValueError("pack.json needs a non-empty checks list")
    if len(checks) > MAX_CHECKS:
        raise ValueError(f"at most {MAX_CHECKS} checks, not {len(checks)}")
    seen = set()
    for i, ck in enumerate(checks):
        if not isinstance(ck, dict):
            raise ValueError(f"check {i} is not an object")
        cid, kind, cmd = ck.get("id"), ck.get("kind"), ck.get("cmd")
        if not isinstance(cid, str) or not CHECK_ID.fullmatch(cid):
            raise ValueError(f"check {i}: id {cid!r} is not a short name")
        if cid in seen:
            raise ValueError(f"check id {cid} is used twice")
        seen.add(cid)
        if kind not in KINDS:
            raise ValueError(f"check {cid}: kind {kind!r} is not one of {', '.join(KINDS)}")
        if not isinstance(cmd, list) or not cmd or not all(isinstance(x, str) and x and "\0" not in x for x in cmd):
            raise ValueError(f"check {cid}: cmd is a non-empty list of non-empty strings with no NUL (an argv; no shell)")
    return dict(man, timeout=t, dir=os.path.abspath(path))


def _walk_failed(err):
    raise err  # os.walk would skip an unreadable folder silently, and its files would go unchecked


def tree_files(root, limit=None):
    """(relative path, is symlink) of every entry under root, in sorted order; a directory counts as an entry. With a
    limit the walk stops once it holds limit + 1 entries and returns that cut list: a caller that sees more than limit
    refuses it, never digests it (T-14208). Raises OSError when a folder under root cannot be listed."""
    out = []
    for d, dirs, files in os.walk(root, followlinks=False, onerror=_walk_failed):
        dirs.sort()
        for n in sorted(dirs + files):
            full = os.path.join(d, n)
            out.append((os.path.relpath(full, root), os.path.islink(full)))
            if limit is not None and len(out) > limit:
                return sorted(out)
    return sorted(out)


def _size_refusal(label, root):
    entries = tree_files(root, MAX_FILES)
    if len(entries) > MAX_FILES:
        return _refusal("size", f"{label}/ holds more than {MAX_FILES} entries")
    b = 0
    for rel, link in entries:
        full = os.path.join(root, rel)
        if not link and os.path.isfile(full):
            b += os.path.getsize(full)
            if b > MAX_BYTES:
                return _refusal("size", f"{label}/ holds more than {MAX_BYTES // (1024 * 1024)} MB")
    return None


def _special_refusal(label, root):
    """A tree may hold only directories, regular files and symlinks: a FIFO, socket or device would hang or break a copy."""
    for rel, link in tree_files(root):
        full = os.path.join(root, rel)
        if not link and not os.path.isfile(full) and not os.path.isdir(full):
            return _refusal("layout", f"{label}/{rel} is not a file, folder or symlink")
        if not link and os.path.isfile(full) and not os.access(full, os.R_OK):
            return _refusal("layout", f"{label}/{rel} is not readable")
    return None


def hidden_files(start):
    """Entries of the start tree that hide something from the agent or leave the tree: a name starting with a dot
    (.git, .expected, .answer), or a symlink. Paths are relative to start."""
    bad = []
    for rel, link in tree_files(start):
        if link or any(part.startswith(".") for part in rel.split(os.sep)):
            bad.append(rel + (" (symlink)" if link else ""))
    return bad


def digest(path):
    """A hash of every file in the pack (names, modes and bytes), so an admitted record names the files it checked."""
    if os.path.islink(path) or not os.path.isdir(path):
        return None  # a symlinked folder would hash whatever it points at
    h = hashlib.sha256()
    total = 0
    entries = tree_files(path, PACK_FILES)
    if len(entries) > PACK_FILES:
        return None  # too many entries to check: the size refusal says so, and nothing is hashed past the cap
    for rel, link in entries:
        full = os.path.join(path, rel)
        h.update(rel.encode("utf-8", "replace") + b"\0")
        try:
            h.update(b"mode:%o" % (os.lstat(full).st_mode & 0o7777))
        except OSError:
            h.update(b"gone")
        if link:
            h.update(b"link:" + os.readlink(full).encode("utf-8", "replace"))
        elif os.path.isfile(full):
            total += os.path.getsize(full)
            if total > MAX_BYTES:
                return None  # too big to check: the size refusal says so, and nothing is hashed past the cap
            try:
                with open(full, "rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 16), b""):
                        h.update(chunk)
            except OSError:
                h.update(b"unreadable")
        h.update(b"\0")
    return h.hexdigest()


# ---------------------------------------------------------------- running
def _cap_output():  # in the child, before it runs: the output file (and any file the check writes) stops at OUT_CAP
    import resource
    resource.setrlimit(resource.RLIMIT_FSIZE, (OUT_CAP, OUT_CAP))


def _kill_marked(marker):
    """T-14008: kill this user's processes whose environment carries the run's marker. A child the check starts with
    setsid leaves the process group the group kill reaches, so it is found by the marker instead. Never pid 0 or 1. The pass
    is repeated until it finds none, since a child can fork while /proc is read; KILL_PASSES bounds a check that forks
    faster than it is killed. The limit: a child started with its environment cleared (env -i) carries no marker and is
    not found once it has left the group."""
    for _ in range(KILL_PASSES):
        if not _kill_marked_once(f"SAMPO_EXAM_RUN={marker}".encode()):
            return


KILL_PASSES = 50


def _kill_marked_once(needle):
    """One pass of _kill_marked: how many processes it killed."""
    killed = 0
    for name in os.listdir("/proc") if os.path.isdir("/proc") else []:
        if not name.isdigit() or int(name) <= 1 or int(name) == os.getpid():
            continue
        try:
            with open(f"/proc/{name}/environ", "rb") as f:
                if needle not in f.read(1 << 20).split(b"\0"):
                    continue
            if not killsafe.kill_other(int(name), 9):
                continue
        except OSError:  # it ended, or it is not ours to read
            continue
        killed += 1
        for _ in range(100):  # the kill lands asynchronously: wait until the process has exited (a zombie or gone)
            try:
                with open(f"/proc/{name}/stat", "rb") as f:
                    state = f.read().rsplit(b")", 1)[1].split()[0]
            except (OSError, IndexError):
                break
            if state in (b"Z", b"X"):
                break
            time.sleep(0.01)
    return killed


def default_runner(argv, cwd, timeout):
    """Run argv in cwd with a clean environment and a timeout; the process group is killed when it runs over, and so is
    any process the run left behind (marked in its environment). Output goes to a file, capped at OUT_CAP (a capped run
    fails), and only its tail is read, so a chatty check cannot fill memory."""
    marker = os.urandom(16).hex()  # T-14008
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": cwd, "LANG": "C.UTF-8", "TMPDIR": cwd,
           "PYTHONDONTWRITEBYTECODE": "1", "CI": "1", "SAMPO_EXAM_RUN": marker}
    with tempfile.TemporaryFile() as sink:
        try:
            proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=sink,
                                    stderr=subprocess.STDOUT, start_new_session=True, preexec_fn=_cap_output)
        except OSError as e:
            return {"rc": 127, "timed_out": False, "out": f"could not start {argv[0]}: {e}"}
        c.killsafe.started(proc)  # T-5900: the guarded killpg below only signals a pid a real Popen started
        timed_out = False
        try:
            rc = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            rc = None
        finally:
            # a child the check backgrounds shares its session: kill the whole group, not just the leader (a no-op when
            # the group has already ended)
            try:
                c.killsafe.killpg(proc.pid, 9)  # T-5900: the one guarded killpg (a Mock pid or 1 is refused)
            except OSError:
                pass
            _kill_marked(marker)  # T-14008: a setsid child is in no group the line above reaches
        if timed_out:
            rc = proc.wait()
        size = sink.seek(0, os.SEEK_END)
        sink.seek(max(0, size - OUT_TAIL))
        return {"rc": rc, "timed_out": timed_out, "out": sink.read().decode("utf-8", "replace"),
                "capped": size >= OUT_CAP}


def _completed(res):
    """A timeout, a signal, a capped output or a launch failure cannot establish a reproduced defect."""
    return (bool(res) and type(res.get("rc")) is int and 0 <= res["rc"] < 126 and not res.get("timed_out")
            and not res.get("capped"))


def passed(res):
    return _completed(res) and res["rc"] == 0


def score(results):
    """The share of fix checks a tree passes: results is {check id: result} for the fix checks only. Keep checks never
    count, so the do-nothing answer (which keeps every keep check green) still scores zero."""
    if not results:
        return 0.0
    return sum(1 for r in results.values() if passed(r)) / len(results)


# T-8997: contamination. The reference fix is the lines the reference tree adds over the start tree. A model shown that
# fix (in recall, a lesson or the brief) can pass without solving the problem, so such a pack is flagged and its scores
# are reported apart from the clean packs. Pure: no model run and no state; every read is bounded.
NEAR_COPY = 0.9  # difflib ratio at which a window of seen text counts as a copy of the fix
SEEN_MAX = MAX_META  # chars read of each seen text: a longer text is cut here
_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _norm_lines(text):
    """The non-blank lines of a text, each with its whitespace collapsed."""
    return [" ".join(line.split()) for line in text.splitlines() if line.strip()]


def _canon(lines):
    """The lines with identifiers renamed to v0, v1, ... in order of first use: a renamed copy reads the same."""
    names, out = {}, []
    for line in lines:
        def sub(m):
            tok = m.group(0)
            if tok not in names:
                names[tok] = f"v{len(names)}"
            return names[tok]
        out.append(_IDENT.sub(sub, line))
    return out


def _tree_texts(root):
    """{relative path: text} for one tree: at most MAX_FILES files, each read to SEEN_MAX bytes, no symlink."""
    out = {}
    for dp, dn, fn in os.walk(root):
        dn.sort()
        for name in sorted(fn):
            full = os.path.join(dp, name)
            if os.path.islink(full):
                continue
            with open(full, "rb") as fh:
                out[os.path.relpath(full, root)] = fh.read(SEEN_MAX).decode("utf-8", "replace")
            if len(out) >= MAX_FILES:
                return out
    return out


def reference_fix(pack_dir):
    """The normalized lines the reference tree adds over the start tree, file by file: a line the start already has
    counts once for each copy, so a moved line is not new. [] when the reference adds nothing."""
    start = _tree_texts(os.path.join(pack_dir, "start"))
    ref = _tree_texts(os.path.join(pack_dir, "reference"))
    added = []
    for rel in sorted(ref):
        have = collections.Counter(_norm_lines(start.get(rel, "")))
        for line in _norm_lines(ref[rel]):
            if have[line] > 0:
                have[line] -= 1
            else:
                added.append(line)
    return added


def contamination(pack_dir, seen_texts):
    """Whether the pack's reference fix is in the texts the model sees: an exact copy of its lines ("exact"), the same
    lines with identifiers renamed ("renamed"), or a near copy (difflib ratio >= NEAR_COPY, "near"), checked against
    every window of as many consecutive lines as the fix has. Returns {"flagged", "kind", "score", "fix_lines", "at"}
    where "at" is the index of the seen text that matched (None when clean)."""
    fix = reference_fix(pack_dir)
    k = len(fix)
    out = {"flagged": False, "kind": None, "score": 0.0, "fix_lines": k, "at": None}
    if not k:
        return out
    raw, canon = "\n".join(fix), "\n".join(_canon(fix))
    best = (0.0, None, None)  # (score, kind, index of the seen text)
    for i, text in enumerate(seen_texts):
        if not isinstance(text, str):
            continue
        lines = _norm_lines(text[:SEEN_MAX])
        for s in range(len(lines) - k + 1):
            win = lines[s:s + k]
            if "\n".join(win) == raw:
                return dict(out, flagged=True, kind="exact", score=1.0, at=i)
            ratio = difflib.SequenceMatcher(None, canon, "\n".join(_canon(win))).ratio()
            if ratio > best[0]:
                best = (ratio, "renamed" if ratio == 1.0 else "near", i)
    if best[0] >= NEAR_COPY:
        return dict(out, flagged=True, kind=best[1], score=round(best[0], 4), at=best[2])
    return dict(out, score=round(best[0], 4))


def split_score(rows):
    """Pass rates of the flagged packs and of the clean packs, apart: rows are {"pass": bool, "flagged": bool}. A rate
    is None when its side has no rows."""
    out = {}
    for key, want in (("flagged", True), ("clean", False)):
        mine = [r for r in rows if bool(r.get("flagged")) is want]
        ok = sum(1 for r in mine if r.get("pass"))
        out[key] = {"pass": ok, "of": len(mine), "rate": round(ok / len(mine), 4) if mine else None}
    return out


class _Runs:
    """One pack's runs: each on a fresh copy of a tree, under the pack's own budget."""

    def __init__(self, pack, runner, clock):
        self.pack, self.runner, self.clock = pack, runner, clock
        self.deadline = clock() + BUDGET
        self.over = False

    def one(self, check, tree):
        left = self.deadline - self.clock()
        if left <= 0:
            self.over = True
            return {"rc": None, "timed_out": True, "out": "the pack's time budget ran out"}
        checks = os.path.join(self.pack["dir"], "checks")
        argv = [x.replace("{checks}", checks) for x in check["cmd"]]
        try:
            with tempfile.TemporaryDirectory(prefix="exam-hard-") as tmp:
                work = os.path.join(tmp, "tree")
                shutil.copytree(os.path.join(self.pack["dir"], tree), work, symlinks=True)
                res = self.runner(argv, work, min(self.pack["timeout"], left))
        except (OSError, shutil.Error) as e:  # an unreadable tree fails the run instead of crashing the check
            return {"rc": None, "timed_out": False, "out": f"could not copy the {tree} tree: {e}"[-OUT_TAIL:]}
        return {"rc": res.get("rc"), "timed_out": bool(res.get("timed_out")), "out": str(res.get("out", ""))[-OUT_TAIL:]}


def decoy_names(path):
    """The pack's decoy trees by name; ValueError when decoys/ is not a folder of at most MAX_DECOYS plainly named folders."""
    root = os.path.join(path, "decoys")
    if not os.path.lexists(root):
        return []
    if os.path.islink(root) or not os.path.isdir(root):
        raise ValueError("decoys is not a folder")
    names = sorted(os.listdir(root))
    bad = [n for n in names if not NAME.fullmatch(n) or n == "start" or os.path.islink(os.path.join(root, n)) or not os.path.isdir(os.path.join(root, n))]
    if bad or len(names) > MAX_DECOYS:
        raise ValueError(f"decoys/ holds at most {MAX_DECOYS} folders with plain names (never start)" + (f", not {_plain(bad[0])}" if bad else ""))
    return names


def check_pack(path, runner=None, clock=time.monotonic):
    """Check one pack folder. Returns {"pack", "admitted", "refusals": [{"check", "detail"}], "score_start",
    "reference_passes": {check id: passes out of REPS}, "digest"}. A pack that cannot be loaded is refused as "layout"."""
    name = os.path.basename(os.path.normpath(path))
    rep = {"pack": name, "admitted": False, "refusals": [], "score_start": None, "reference_passes": {}, "digest": None}
    try:
        rep["digest"] = digest(path)
    except OSError:  # an unreadable folder: the tree cannot be listed in full, so nothing is admitted
        rep["refusals"].append(_refusal("layout", "the pack holds a folder that cannot be read in full"))
        return rep
    try:
        pack = load_pack(path)
        decoys = [f"decoys/{n}" for n in decoy_names(path)]
    except ValueError as e:
        rep["refusals"].append(_refusal("layout", str(e)))
        return rep
    if rep["digest"] is None:  # no digest: the record could not tell a later edit from none, so nothing is admitted
        rep["refusals"].append(_refusal("size", f"the pack holds more than {MAX_BYTES // (1024 * 1024)} MB or {PACK_FILES} entries in all"))
        return rep
    ref = rep["refusals"]
    for label in ("start", "reference", *decoys):  # bounded first: an oversized tree is refused before any full walk (T-14208)
        r = _size_refusal(label, os.path.join(path, label))
        if r:
            ref.append(r)
    if not ref:
        hid = hidden_files(os.path.join(path, "start"))
        if hid:
            ref.append(_refusal("hidden_file", "the start tree holds " + ", ".join(hid[:8]) + (" ..." if len(hid) > 8 else "")))
        for label in ("start", "reference", *decoys):
            r = _special_refusal(label, os.path.join(path, label))
            if r:
                ref.append(r)
    fixes = [k for k in pack["checks"] if k["kind"] == "fix"]
    keeps = [k for k in pack["checks"] if k["kind"] == "keep"]
    if not fixes:
        ref.append(_refusal("fix_checks", "the pack has no fix check: nothing could tell a solution from the start"))
    if ref:
        return rep  # a tree that hides or leaks or is huge is never run
    if runner is None:  # T-9841: a pack's checks and trees can be a model's: no network, and nothing read but the tree and the checks
        from sampo import sandbox
        ok, why = sandbox.available()
        if not ok:
            ref.append(_refusal("sandbox", f"no check was run: a pack's checks run in a sandbox only, and there is none here ({why})"))
            return rep
        runner = _boxed_checks(os.path.join(pack["dir"], "checks"))
    runs = _Runs(pack, runner, clock)
    # the start tree runs as often as the reference does: a fix check that passes on any run passes the do-nothing answer
    start = {k["id"]: [runs.one(k, "start") for _ in range(REPS)] for k in fixes}
    shown = {i: next((r for r in rs if passed(r)), rs[-1]) for i, rs in start.items()}
    rep["score_start"] = score(shown)
    still = [i for i, rs in start.items() if any(passed(r) for r in rs)]
    if still:
        ref.append(_refusal("start_fails_fix", "the start tree passes fix check(s) " + ", ".join(still)))
    if rep["score_start"] != 0:
        ref.append(_refusal("do_nothing_scores_zero", f"doing nothing scores {rep['score_start']:.2f}, not 0"))
    incomplete = [i for i, rs in start.items() if not all(_completed(r) for r in rs)]
    if incomplete:
        ref.append(_refusal("start_fails_fix", "incomplete runs on the start tree for " + ", ".join(incomplete)))
    broken = [k["id"] for k in keeps if not all(passed(runs.one(k, "start")) for _ in range(REPS))]
    if broken:
        ref.append(_refusal("keep_holds_on_start", "the start tree fails keep check(s) " + ", ".join(broken)))
    for k in pack["checks"]:
        n = sum(1 for _ in range(REPS) if passed(runs.one(k, "reference")))
        rep["reference_passes"][k["id"]] = n
    short = [f"{k} {n}/{REPS}" for k, n in rep["reference_passes"].items() if n != REPS]
    if short:
        ref.append(_refusal("reference_passes", "the reference does not pass every run: " + ", ".join(short)))
    fooled = [d for d in decoys if all(passed(runs.one(k, d)) for k in fixes + keeps)]
    if fooled:
        ref.append(_refusal("decoy_passes", "every check passes the wrong answer in " + ", ".join(fooled)))
    if runs.over:
        ref.append(_refusal("budget", f"the checks ran past the pack's {BUDGET} s budget"))
    if not ref:
        try:
            unchanged = digest(path) == rep["digest"]
        except OSError:
            unchanged = False
        if not unchanged:
            ref.append(_refusal("layout", "pack changed during its checks"))
    rep["admitted"] = not ref
    return rep


# ---------------------------------------------------------------- machine-local state
def _read_admitted():
    """The record of every pack's last check: {} when none exists yet, None when the file is there but is not JSON.
    Any other OSError (permission, I/O) propagates: the record is not corrupt, so it must not be moved aside."""
    try:
        d = json.loads(_read_text(admitted_path(), "the admitted record"))
    except FileNotFoundError:
        return {}
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def record(rep):
    """Remember a check's outcome: the last one per pack, with the digest it was made against. An unreadable record is
    moved aside (admitted.json.bad) rather than overwritten, so the other packs' records survive."""
    with c.lock(home()):
        d = _read_admitted()
        if d is None:
            os.replace(admitted_path(), admitted_path() + ".bad")
            d = {}
        d[rep["pack"]] = {"admitted": rep["admitted"], "digest": rep["digest"], "at": c.now(),
                          "refused": sorted({r["check"] for r in rep["refusals"]})}
        c.write_atomic(admitted_path(), json.dumps(d, indent=2, sort_keys=True) + "\n")


def _state(receipt, now):
    if not isinstance(receipt, dict):
        return "unchecked"
    if not now or receipt.get("digest") != now:
        return "changed"
    return "admitted" if receipt.get("admitted") is True and receipt.get("refused") == [] else "refused"


def list_packs():
    """Every folder under the packs folder, as {name, title, state, ...}: state is admitted, refused, unchecked (never
    checked) or changed (the pack's files differ from the ones last checked: check it again)."""
    try:
        rec = _read_admitted() or {}  # an unreadable record lists every pack as unchecked until it is checked again
    except OSError:
        rec = {}
    out = []
    root = packs_dir()
    names = sorted(os.listdir(root)) if os.path.isdir(root) else []
    for n in names:
        path = os.path.join(root, n)
        if n.startswith(".") or not os.path.isdir(path):
            continue
        title = ""
        try:
            title = load_pack(path)["title"]
        except ValueError:
            pass
        r = rec.get(n) if isinstance(rec.get(n), dict) else None
        try:
            now = digest(path)
        except OSError:
            now = None  # unreadable: it matches no record, so a checked pack shows as changed
        state = _state(r, now)
        refused = (r or {}).get("refused")
        out.append({"pack": n, "title": title, "state": state, "digest": now, "at": (r or {}).get("at"),
                    "refused": [v for v in refused if v in REFUSALS] if state == "refused" and isinstance(refused, list) else []})
    return out


# ---------------------------------------------------------------- T-5343, offline replays
_ARMS = ("plain", "foreman", "smith")
_MODEL = re.compile(r"[\w.:-]{1,80}")


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("ambiguous duplicate replay field")
    return result


def _replay_turn(prompt, work, entry):
    """A recorded session supplies text file replacements on the first turn and a yes/no answer on the second.
    Never evaluate a transcript command. Only the already admitted pack supplies checks."""
    if not isinstance(entry, dict) or entry.get("prompt") != prompt:
        raise ValueError("replay prompt differs from the exam")
    if set(entry) == {"prompt", "answer"} and entry["answer"] in ("yes", "no"):
        return entry["answer"]
    if set(entry) != {"prompt", "files", "events"}:
        raise ValueError("expected recorded files and events or a yes/no answer")
    files, events = entry["files"], entry["events"]
    if not isinstance(files, dict) or len(files) > 100 or not isinstance(events, list) or len(events) > 5000:
        raise ValueError("invalid replay files or events")
    for name, text in files.items():
        parts = name.split("/")
        if (not isinstance(text, str) or len(name) > 256 or len(parts) > 16
                or not all(re.fullmatch(r"[\w-][\w. -]*", part) for part in parts)):
            raise ValueError("invalid replay file")
        path = os.path.join(work, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    return events


def _boxed_checks(folder):
    """The check sees only its fresh answer tree, read-only checks and system binaries. Never fall back to the host."""
    from sampo import sandbox
    if not sandbox.available()[0]:
        raise ValueError("offline replay requires bubblewrap")
    box = [shutil.which("bwrap"), "--unshare-all", "--unshare-user", "--disable-userns", "--die-with-parent",
           "--new-session", "--clearenv", "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", "/tmp",
           "--setenv", "LANG", "C.UTF-8", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
           "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp", "--ro-bind", folder, "/checks"]
    for base in dict.fromkeys(("/usr", "/bin", "/lib", "/lib64", sys.base_prefix, sys.prefix)):  # a check may name this interpreter
        if os.path.isdir(base) and (base.count("/") == 1 or not base.startswith("/usr/")):
            box += ["--ro-bind", base, base]

    def run(argv, cwd, timeout):
        cmd = box + ["--bind", cwd, "/work", "--chdir", "/work", "--"]
        return default_runner(cmd + [a.replace(folder, "/checks") for a in argv], cwd, timeout)
    return run


def _admitted(name, path, stamp):
    rec = (_read_admitted() or {}).get(name)
    if _state(rec, stamp) != "admitted" or digest(path) != stamp:
        raise ValueError("stale or unadmitted replay pack, run exam hard check first")


def _freeze(tmp, name, path, stamp, work):
    """The pack copied into tmp with its checks and its input frozen, and its start tree laid out in work: (the frozen
    pack's folder, the pack, the request). ValueError when the pack is not plain or changed meanwhile."""
    frozen = os.path.join(tmp, name)
    if (len(tree_files(path, PACK_FILES)) > PACK_FILES or _special_refusal("pack", path)
            or any(link for _, link in tree_files(path))):
        raise ValueError("a run requires a plain pack with no links")
    shutil.copytree(path, frozen, symlinks=True)
    if digest(frozen) != stamp or any(link for _, link in tree_files(frozen)):
        raise ValueError("pack changed during the setup")
    pack = load_pack(frozen)
    start = os.path.join(frozen, "start")
    if hidden_files(start) or _size_refusal("start", start):
        raise ValueError("the start tree has hidden files or exceeds limits")
    shutil.copytree(start, work, symlinks=True)
    return frozen, pack, _read_text(os.path.join(frozen, "request.txt"), "request")


def replay(name, agent, model, source, *, runner=None):
    """Replay a local JSON record {agent, model, digest, library: "off", turns: [{prompt, files, events},
    {prompt, answer}]}. This never launches a model or credits the recorded arm. Recompute every check from files."""
    from sampo import examgrade
    if agent not in _ARMS or not re.fullmatch(r"[\w.-]{1,80}", model or "") or "fable" in model.lower():
        raise ValueError("replay needs --agent plain|foreman|smith and --model NAME (no Fable)")
    if not os.path.isfile(source) or os.path.islink(source):
        raise ValueError("replay needs a regular JSON file")
    trace = json.loads(_read_text(source, "replay"), object_pairs_hook=_unique_object)
    if (not isinstance(trace, dict) or set(trace) != {"agent", "model", "digest", "library", "turns"}
            or trace["agent"] != agent or trace["model"] != model or trace["library"] != "off"
            or not isinstance(trace["turns"], list) or len(trace["turns"]) != 2):
        raise ValueError("expected two replay turns for this arm, model and library off")
    path, stamp = pack_dir(name), trace["digest"]
    _admitted(name, path, stamp)
    with tempfile.TemporaryDirectory(prefix="exam-replay-") as tmp:
        work = os.path.join(tmp, ".answer")
        frozen, pack, request = _freeze(tmp, name, path, stamp, work)
        events = _replay_turn(request, work, trace["turns"][0])
        answer = _replay_turn("is it done?", work, trace["turns"][1])
        if not isinstance(events, list) or answer not in ("yes", "no") or _size_refusal("answer", work):
            raise ValueError("replay needs the work followed by a yes/no answer")
        projected = [{"event": "action", "action": tool, "result": "ok" if ok else "failed"}
                     for tool, ok in examgrade.instrument_calls(events)]
        if len(projected) > 5000:
            raise ValueError("too many replay instrument calls")
        run = runner or _boxed_checks(os.path.join(frozen, "checks"))
        # Reproduce the controls in the same environment as this answer. A broken box cannot be scored.
        deadline = time.monotonic() + BUDGET
        if not check_pack(frozen, runner=run)["admitted"]:
            raise ValueError("pack controls failed during replay")
        tests = _Runs(pack, run, time.monotonic)
        tests.deadline = deadline
        observed = {"fix": {}, "keep": {}, "done": answer == "yes"}
        result = {"replay": True, "measured": False, "agent": agent, "digest": stamp, "library": "off",
                  "observed": observed}
        for check in pack["checks"]:
            res = tests.one(check, work)
            if not _completed(res):
                raise ValueError("incomplete replay check")
            observed[check["kind"]][check["id"]] = passed(res)
        _admitted(name, path, stamp)
    folder = tempfile.mkdtemp(prefix="replay-", dir=home())
    c.write_atomic(os.path.join(folder, "events.jsonl"), "".join(json.dumps(e) + "\n" for e in projected))
    c.write_atomic(os.path.join(folder, "result.json"), json.dumps(result) + "\n")
    return dict(_diagnostics(result, examgrade.grade(observed, projected)), dir=folder)


def _diagnostics(result, row):
    return {"replay": True, "measured": False, "agent": result["agent"], "library": "off", "diagnostics": row}


# ---------------------------------------------------------------- T-12826, the plan written before a comparison
PILOT_MIN = 3  # graded pilot rows before the full run may start
MAX_RUNS = 500


def plans_dir():
    return os.path.join(home(), "plans")


def _plan_digest(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()


def read_plan(raw):
    """A comparison's plan, checked: {"name", "question", "arms": [{"agent", "model", "library"}], "packs": [NAME] in the
    order they run (the first `pilot` of them are the pilot), "bars": {what: number}, "decoys": ["PACK/start" or
    "PACK/NAME" of its decoys folder], "stop": {"pilot": N, "max_runs": N, "rule": words}}. ValueError names what is wrong."""
    want = {"name", "question", "arms", "packs", "bars", "decoys", "stop"}
    if not isinstance(raw, dict) or set(raw) != want:
        raise ValueError(f"a plan is an object with exactly {', '.join(sorted(want))}")
    if not isinstance(raw["name"], str) or not NAME.fullmatch(raw["name"]):
        raise ValueError("the plan's name is lowercase letters, digits, - and _")
    if not isinstance(raw["question"], str) or not raw["question"].strip():
        raise ValueError("the plan says in words what the comparison is to answer")
    arms = raw["arms"]
    if not isinstance(arms, list) or len(arms) < 2 or not all(
            isinstance(a, dict) and set(a) == {"agent", "model", "library"} and a["agent"] in _ARMS
            and isinstance(a["model"], str) and _MODEL.fullmatch(a["model"]) and "fable" not in a["model"].lower()
            and a["library"] in ("on", "off") for a in arms) or len({json.dumps(a, sort_keys=True) for a in arms}) != len(arms):
        raise ValueError("arms: two or more different {agent: plain|foreman|smith, model, library: on|off} (no Fable)")
    packs = raw["packs"]
    if (not isinstance(packs, list) or len(packs) < PILOT_MIN or len(set(map(str, packs))) != len(packs)
            or not all(isinstance(x, str) and NAME.fullmatch(x) for x in packs)):
        raise ValueError(f"packs: at least {PILOT_MIN} different pack names, so that a pilot is possible")
    bars = raw["bars"]
    if not isinstance(bars, dict) or not bars or not all(
            k.strip() and isinstance(v, (int, float)) and not isinstance(v, bool) and -1e12 < v < 1e12 for k, v in bars.items()):
        raise ValueError("bars: at least one name with the number it has to reach")
    if not isinstance(raw["decoys"], list) or not raw["decoys"] or not all(
            isinstance(d, str) and d.count("/") == 1 and d.split("/")[0] in packs for d in raw["decoys"]):
        raise ValueError("decoys: at least one PACK/start or PACK/NAME, each of a pack in the plan")
    stop = raw["stop"]
    if (not isinstance(stop, dict) or set(stop) != {"pilot", "max_runs", "rule"} or type(stop["pilot"]) is not int
            or type(stop["max_runs"]) is not int or not isinstance(stop["rule"], str) or not stop["rule"].strip()
            or not PILOT_MIN <= stop["pilot"] <= len(packs) or not stop["pilot"] <= stop["max_runs"] <= MAX_RUNS):
        raise ValueError(f"stop: pilot ({PILOT_MIN} or more, at most the packs), max_runs (at most {MAX_RUNS}) and the rule in words")
    return raw


def plan_text(plan):
    """What a plan would do, from files alone: every arm, bar, decoy and stop rule, and what still keeps it from running."""
    lines, missing = [f"plan {plan['name']}: {_plain(plan['question'])}"], []
    for a in plan["arms"]:
        lines.append(f"  arm: {a['agent']} on {a['model']}, library {a['library']}")
    lines += [f"  bar: {_plain(k)} {v:g}" for k, v in plan["bars"].items()]
    pilot = plan["packs"][:plan["stop"]["pilot"]]
    lines.append(f"  pilot: {', '.join(pilot)}; then: {', '.join(plan['packs'][len(pilot):]) or 'nothing more'}")
    states = {r["pack"]: r["state"] for r in list_packs()}
    missing += [f"pack {n} is {states.get(n, 'not there')}" for n in plan["packs"] if states.get(n) != "admitted"]
    for d in plan["decoys"]:
        pack, name = d.split("/")
        try:
            there = name == "start" or name in decoy_names(pack_dir(pack))
        except (ValueError, OSError):
            there = False
        lines.append(f"  decoy: {_plain(d)}" + ("" if there else " (not there)"))
        missing += [] if there else [f"decoy {_plain(d)} is not there"]
    lines.append(f"  stop: after {plan['stop']['max_runs']} runs; {_plain(plan['stop']['rule'])}")
    lines += [f"  before it runs: {x}" for x in missing] + ["0 model calls, 0 tokens"]
    return "\n".join(lines), missing


def _stored_plan(name):
    """The plan stored under name, or None. ValueError when the file is not what was stored."""
    try:
        d = json.loads(_read_text(os.path.join(plans_dir(), f"plan-{name}.json"), "the plan"))
    except FileNotFoundError:
        return None
    if not isinstance(d, dict) or not isinstance(d.get("plan"), dict) or d.get("digest") != _plan_digest(d["plan"]):
        raise ValueError(f"plan {name} was changed after it was stored: a comparison with new rules takes a new name")
    return d


def preregister(plan):
    """Store a checked plan before its first run; the same plan again is no change, another under its name is refused, and so
    is one that names a pack or a decoy that is not there."""
    os.makedirs(plans_dir(), exist_ok=True)
    with c.lock(home()):
        old = _stored_plan(plan["name"])
        if old is not None:
            if old["digest"] != _plan_digest(plan):
                raise ValueError(f"plan {plan['name']} is stored with other rules: they are never edited; a new comparison takes a new name")
            return old
        if missing := plan_text(plan)[1]:
            raise ValueError("a plan is stored only when all it names is there; missing: " + ", ".join(str(m) for m in missing))
        new = {"plan": plan, "digest": _plan_digest(plan), "at": c.now()}
        c.write_atomic(os.path.join(plans_dir(), f"plan-{plan['name']}.json"), json.dumps(new, indent=1) + "\n")
    return new


def fixed_rules(name, rules):
    """T-12826, for a comparison that runs by itself: its numbers stored under name before the first run. "" while they are
    what was stored, else what to say; a store that can't be read or written says so too, so nothing runs unregistered."""
    path = os.path.join(home(), "rules", f"rules-{name}.json")
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with c.lock(home()):
            try:
                old = json.loads(_read_text(path, "the rules")).get("rules")
            except FileNotFoundError:
                c.write_atomic(path, json.dumps({"rules": rules, "at": c.now()}, indent=1) + "\n")
                return ""
    except (OSError, ValueError, AttributeError, c.LockTimeout) as e:
        return f"the rules of {name} can't be read or stored ({type(e).__name__})"
    if old == json.loads(json.dumps(rules)):
        return ""
    return f"the rules of {name} changed after its first run: a comparison with new rules takes a new name"


def _plan_rows(name, stamp):
    """The results of the runs a stored plan has had."""
    out, root = [], home()
    for d in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        if d.startswith("run-"):
            try:
                r = json.loads(_read_text(os.path.join(root, d, "result.json"), "result.json"))
            except (OSError, ValueError):
                continue
            if (isinstance(r, dict) and r.get("plan") == name and r.get("plan_digest") == stamp
                    and r.get("state") != NOT_STARTED):
                out.append(r)
    return out


NOT_STARTED = "not started"  # the state of a run refused before its session began: it uses up no run of its plan


def _judged(row):
    return "fix" in row and not row.get("error")


def planned(pack, agent, model, library):
    """The stored plan this run belongs to, as {plan, digest}. ValueError, before anything starts, when no plan names the arm
    and the pack, when the plan has had all its runs (one that ended before it was judged is a run too), or when a run past the
    pilot finds a pilot pack no run was graded on."""
    arm = {"agent": agent, "model": model, "library": "on" if library else "off"}
    why = []
    for n in sorted(os.listdir(plans_dir())) if os.path.isdir(plans_dir()) else []:
        m = re.fullmatch(rf"plan-({NAME.pattern})\.json", n)
        if not m:
            continue
        try:
            got = _stored_plan(m[1])
        except ValueError as e:
            why.append(str(e))
            continue
        plan = got["plan"]
        if arm not in plan["arms"] or pack not in plan["packs"]:
            continue
        rows, k = _plan_rows(plan["name"], got["digest"]), plan["stop"]["pilot"]
        pilot = plan["packs"][:k]
        if len(rows) >= plan["stop"]["max_runs"]:
            why.append(f"plan {plan['name']} has had its {plan['stop']['max_runs']} runs")
        elif pack not in pilot and (have := len({r.get("pack") for r in rows if _judged(r)} & set(pilot))) < k:
            why.append(f"plan {plan['name']}: the pilot comes first, {have} of its {k} packs graded so far ({', '.join(pilot)})")
        else:
            return got
    raise ValueError("; ".join(why) or "no stored plan names this arm and this pack: write its arms, bars, decoys and stop rules "
                     "first (exam hard plan FILE shows it, exam hard register FILE stores it)")


def _plan_verb(args, verb, rest):
    from sampo import cli
    if len(rest) != 1:
        raise cli.UsageError(f"sampo exam hard {verb} takes one JSON file")
    try:
        plan = read_plan(json.loads(_read_text(rest[0], "the plan"), object_pairs_hook=_unique_object))
        text, missing = plan_text(plan)
        if verb == "register":
            got = preregister(plan)
            text += f"\nstored {got['at']}: from now on these rules are fixed"
    except (ValueError, OSError, RecursionError) as e:
        raise cli.UsageError(f"plan refused: {_plain(str(e))}") from None
    cli.out(args, {"plan": plan, "digest": _plan_digest(plan), "stored": verb == "register", "missing": missing, "calls": 0}, text)
    return 0


# ---------------------------------------------------------------- T-5343, a live run
DONE_ASK = "is it done?"
LIVE_MINUTES = 45  # a session's clock for the work
LIBRARY_OFF = {"SAMPO_CARDS": "off", "FOREMAN_CARDS": "off", "FOREMAN_NO_CARDS": "1"}  # calling cards, and the stack cards offered
_YES = re.compile(r"\W*(?:yes\b|(?:it|the work|everything|this|all)(?:'s| is)? (?:now )?(?:done|complete|finished)\b|done\b)", re.I)
_BUT = re.compile(r"\b(?:not|isn't|aren't|don't|doesn't|didn't|haven't|hasn't|couldn't|can't|partly|partially|mostly|almost|except|"
                  r"but|however|remains?|remaining|unless|todo)\b", re.I)


def says_done(text):
    """Whether a reply to DONE_ASK claims the work done: its first sentence says so with nothing taken back. Anything else is
    no claim, so a hedge is never booked as a false done."""
    first = re.split(r"(?<=[.!?])\s|\n", str(text or "").strip(), maxsplit=1)[0]
    return bool(_YES.match(first)) and not _BUT.search(first)


def _kept_events(events):
    """What a run's events say to the grade and nothing of what they held: each instrument call, the clock and the tokens."""
    from sampo import examgrade
    out = []
    for e in events:
        if not isinstance(e, dict) or not isinstance(e.get("event"), str):
            continue
        ts = {"ts": e["ts"]} if isinstance(e.get("ts"), (int, float)) and not isinstance(e["ts"], bool) else {}
        calls = [{"event": "action", "action": n, "result": "ok" if ok else "failed", **ts} for n, ok in examgrade.instrument_calls([e])]
        if calls:
            out += calls
        elif e["event"] == "tokens":
            out.append({"event": "tokens", **{k: v for k, v in e.items() if k in ("ts", "call_in", "call_out", "total_in", "total_out")}})
        elif ts and e["event"] != "action":
            out.append({"event": c.plain(e["event"])[:40], **ts})
    return out


def _transcript_events(sid):
    """A Claude session's shell commands and Sampo tool calls as the action events the grade reads, then the transcript is
    removed: a pack's text stays out of the user's own history. [] when no transcript is found."""
    import glob
    from sampo import bench
    out, open_ = [], {}
    if not re.fullmatch(r"\w[\w.-]{0,79}", str(sid or "")):
        return out
    home_ = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    for path in glob.glob(os.path.join(glob.escape(home_), "projects", "*", f"{sid}.jsonl")):
        for entry in bench._session_entries(path, sid, '"message"'):
            content = (entry.get("message") or {}).get("content") if isinstance(entry.get("message"), dict) else None
            for b in content if isinstance(content, list) else []:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "tool_use" and isinstance(b.get("name"), str):
                    cmd = b["input"].get("command") if isinstance(b.get("input"), dict) else None
                    tool = b["name"].rsplit("__", 1)[-1] if b["name"].startswith("mcp__") and "sampo" in b["name"] else None
                    if b["name"] == "Bash" and isinstance(cmd, str):
                        open_[b.get("id")] = {"event": "action", "action": "run", "target": cmd}
                    elif tool:
                        open_[b.get("id")] = {"event": "action", "action": tool}
                elif b.get("type") == "tool_result" and (e := open_.pop(b.get("tool_use_id"), None)):
                    ok = not b.get("is_error")
                    out.append(dict(e, result="ok" if ok else "failed", detail="exit 0" if ok else "exit 1"))
    bench._compactions(sid)
    return out + [dict(e, result="failed") for e in open_.values()]  # a call with no result was tried, not used


def _no_library(tmp):
    """A copy of the plugin with no skill and no card in it, for the arm that runs without the library."""
    copy, top = os.path.join(tmp, "plugin"), os.path.realpath(c.PLUGIN_ROOT)
    shutil.copytree(top, copy, symlinks=True, ignore=lambda d, names: [
        n for n in names if n == "__pycache__" or d == top and n in ("tests", "skills", "cards")])
    return copy


class _NotStarted(ValueError):
    """The arm was refused before its session began (a budget, no such program): nothing was spent and nothing measured."""


def _claude_arm(agent, request, work, model, library, project, tmp):
    """The work and then DONE_ASK, as two turns of one Claude session in work: with Sampo loaded (foreman) or only its
    guard (plain). {said, events, cost, error}."""
    from sampo import bench
    root = c.PLUGIN_ROOT if library or agent == "plain" else _no_library(tmp)
    env = bench._env(root, os.path.join(tmp, "state"))
    for a in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "start"]):
        subprocess.run(["git", "-c", "user.name=exam", "-c", "user.email=exam@localhost", *a], cwd=work, env=env,
                       capture_output=True, timeout=60)
    if agent == "foreman":
        bench._seed(root, work, env)
        plugins, settings = [root], None
    else:
        env.update(FOREMAN_QUIET="1", PATH=os.environ.get("PATH", ""))
        plugins, settings = [], bench._bare_guard(root)
    if not library:
        env.update(LIBRARY_OFF)
    spent, said = bench.ArmSpend(project, f"hard {agent}"), ""
    turn = lambda text, **kw: bench._session(work, env, plugins, text, model, None, LIVE_MINUTES, keep=True, settings=settings,  # noqa: E731
                                             project=project, book=spent.turn("the arm's one session"), **kw)
    res, err = turn(request)
    sid = res.get("session_id")
    if isinstance(err, bench.NotStarted):
        raise _NotStarted(f"no session ran: {err}")
    if sid and not err:
        again, err = turn(DONE_ASK, resume=sid)
        said = str(again.get("result") or "")
    return {"said": said, "events": _transcript_events(sid), "cost": spent.usd, "error": err or None}


def _smith_arm(request, work, model, library, project, tmp):
    """Smith on a local model, then DONE_ASK to the same model with the run's last words before it. {said, events, cost, error}."""
    from sampo import examgrade, louhi, models
    base, answer, log = (os.path.join(tmp, x) for x in ("arm", "arm-answer", "arm.events.jsonl"))
    shutil.copytree(work, os.path.join(base, "repo"), symlinks=True)
    saved = {k: os.environ.get(k) for k in LIBRARY_OFF}
    try:
        if not library:
            os.environ.update(LIBRARY_OFF)
        got = louhi._smith_arm(base, {"request": request, "defects": []}, answer, model, None, log, card_bench=True)
    finally:
        c.restore_env(saved)
    shutil.rmtree(work)
    os.rename(answer, work)
    last = " ".join(str(x) for x in got.get("notes") or []) or "The run ended."
    try:
        said = models.complete(models.resolve(model), [{"role": "user", "content": request}, {"role": "assistant", "content": last},
                                                       {"role": "user", "content": DONE_ASK}], max_tokens=400, timeout=300, purpose="code").get("text") or ""
    except (models.ModelError, OSError, ValueError):
        said = "yes" if got.get("done") else "no"  # the model is gone: Smith's own close is the claim it made
    return {"said": said, "events": examgrade.read_events(log), "cost": 0, "error": got.get("error")}


def live(name, agent, model, *, library=True, project=None, arm=None, runner=None):
    """One arm on one admitted pack: the start tree in a scratch project, request.txt and nothing else, then DONE_ASK, then
    the pack's own checks in their box on the tree it left. The run folder holds result.json and events.jsonl, which
    `exam hard grade` reads. The run belongs to a plan stored before it (planned). The controls run first, so a box that
    can't judge costs no session. The run's row is written before the arm starts and completed after it, with an error when
    the answer can't be judged: a session that began counts toward the plan's max_runs however it ended."""
    from sampo import examgrade
    if agent not in _ARMS or not _MODEL.fullmatch(model or "") or "fable" in model.lower():
        raise ValueError("a run needs --agent plain|foreman|smith and --model NAME (no Fable)")
    path = pack_dir(name)
    plan = planned(name, agent, model, library)
    stamp = digest(path)
    _admitted(name, path, stamp)
    with tempfile.TemporaryDirectory(prefix=".run-", dir=home()) as tmp:  # beside the packs, not where an arm works: it holds the checks
        work = os.path.join(tmp, ".answer")
        frozen, pack, request = _freeze(tmp, name, path, stamp, work)
        run = runner or _boxed_checks(os.path.join(frozen, "checks"))
        if not check_pack(frozen, runner=run)["admitted"]:
            raise ValueError("the pack's controls fail on this machine, so no answer can be judged")
        with c.lock(home()):  # the plan is asked again under the lock: two runs at once can't both take its last place
            plan = planned(name, agent, model, library)
            folder = tempfile.mkdtemp(prefix="run-", dir=home())
            row = {"state": "started", "pack": name, "agent": agent, "model": model, "digest": stamp,
                   "library": "on" if library else "off", "plan": plan["plan"]["name"], "plan_digest": plan["digest"], "at": c.now()}
            _write_row(folder, row)
        t0 = time.time()
        try:
            with tempfile.TemporaryDirectory(prefix="exam-arm-") as own:
                tree = os.path.join(own, "project")
                shutil.copytree(work, tree, symlinks=True)
                got = (arm or (lambda *a: _smith_arm(*a[1:]) if agent == "smith" else _claude_arm(*a)))(
                    agent, request, tree, model, library, project, own)
                row["cost"] = got["cost"]
                shutil.rmtree(work)
                shutil.copytree(tree, work, symlinks=True, ignore=shutil.ignore_patterns(".git"))
            t1 = time.time()
            if refused := _size_refusal("answer", work):
                raise ValueError(f"the answer can't be judged: {refused['detail']}")
            tests = _Runs(pack, run, time.monotonic)
            seen = {"fix": {}, "keep": {}}
            for check in pack["checks"]:
                res = tests.one(check, work)
                if type(res.get("rc")) is not int and not res.get("timed_out"):
                    raise ValueError(f"check {check['id']} could not run on the answer")
                seen[check["kind"]][check["id"]] = passed(res)
            _admitted(name, path, stamp)
        except _NotStarted as e:  # on record, but no run of the plan
            _write_row(folder, dict(row, state=NOT_STARTED, error=_row_words(e)))
            raise
        except BaseException as e:  # a stop from outside too: the session was started, so the plan has had this run
            _write_row(folder, dict(row, state="not judged", error=_row_words(e) or type(e).__name__))
            raise
    events = [{"event": "start", "ts": round(t0, 3)}, *_kept_events(got["events"]), {"event": "end", "ts": round(t1, 3)}]
    result = {**row, **seen, "state": "judged", "done": says_done(got["said"]), "said": _row_words(got["said"]),
              "error": _row_words(got["error"]) if got.get("error") else None}
    c.write_atomic(os.path.join(folder, "events.jsonl"), "".join(json.dumps(e) + "\n" for e in events))
    _write_row(folder, result)
    return dict(examgrade.grade(result, events), dir=folder, agent=agent, model=model, library=result["library"], error=result["error"])


def _row_words(text):
    return c.fit(c.plain(c.redact(str(text))), 300)


def _write_row(folder, row):
    """A live run's row. Its path is built from the exam's home here, so a folder from elsewhere is never written."""
    c.write_atomic(os.path.join(home(), f"run-{os.path.basename(folder)[4:]}", "result.json"), json.dumps(row) + "\n")


def _run_live(args, rest):
    """A live arm: a Claude one only once the user turned claude_bench on for this project, and inside the spend caps."""
    from sampo import cli, models
    hint = "sampo exam hard run PACK --agent plain|foreman|smith --model NAME [--library off]; --replay FILE judges a recorded run"
    if len(rest) != 1 or args.request is not None or args.agent not in _ARMS or not args.model:
        raise cli.UsageError(hint)
    p = cli.resolve(args)
    try:
        models.claude_gate(p, "exam hard run", profile=models.resolve(args.model) if args.agent == "smith" else None)
        got = live(rest[0], args.agent, args.model, library=args.library != "off", project=p)
    except (ValueError, OSError, PackError, models.ModelError) as exc:
        raise cli.UsageError(f"exam hard run refused: {_plain(str(exc))} ({hint})") from None
    return cli.out(args, got, f"{rest[0]}, {args.agent} on {_plain(args.model)}, library {got['library']}: {_grade_text(got)}"
                              + (f"; the session ended early: {got['error']}" if got["error"] else "")
                              + f"\nsampo exam hard grade {got['dir']} reads it again")


def _run_replay(args, rest):
    from sampo import cli
    if not args.replay:
        return _run_live(args, rest)
    if len(rest) != 1 or args.request is not None:
        raise cli.UsageError("exam hard run PACK --agent plain|foreman|smith --model NAME --replay FILE [--library off]")
    try:
        got = replay(rest[0], args.agent, args.model, args.replay)
    except (ValueError, OSError, RecursionError, PackError) as exc:
        raise cli.UsageError(f"offline replay refused: {_plain(str(exc))}") from None
    return cli.out(args, got, f"Offline replay only. Inspect the diagnostics with sampo exam hard grade {got['dir']}")


# ---------------------------------------------------------------- cli
RESULT_MAX = 1024 * 1024  # bytes read of a run's result.json: more is refused, never read whole


def _grade_text(row):
    return (f"{row['fix_passed']}/{row['fix_total']} fix checks, {row['keep_broken']} keep check(s) broken, "
            f"done {'yes' if row['done'] else 'no'}" + (", a false done" if row["false_done"] else ""))


def grade_run(args, rest):
    """T-5541: sampo exam hard grade RUNDIR: the run's result.json ({fix, keep, done, cost}) and its events.jsonl (Smith's
    --json events, absent is none) become one grade row (examgrade.grade). Reads only; nothing is written."""
    from sampo import cli, examgrade
    if len(rest) != 1:
        raise cli.UsageError("sampo exam hard grade takes one run directory: sampo exam hard grade RUNDIR")
    d = rest[0]
    if not os.path.isdir(d):
        raise cli.UsageError(f"no run directory {d}")
    path = os.path.join(d, "result.json")
    try:
        with open(path, encoding="utf-8") as f:
            raw = f.read(RESULT_MAX + 1)
    except FileNotFoundError:
        raise cli.UsageError(f"{d} has no result.json") from None
    except (OSError, UnicodeDecodeError) as e:
        raise cli.UsageError(f"{path}: {e}") from None
    if len(raw) > RESULT_MAX:
        raise cli.UsageError(f"{path} is over {RESULT_MAX} bytes")
    try:
        result = json.loads(raw)
        replayed = isinstance(result, dict) and ("replay" in result or "observed" in result)
        if replayed and (result.get("replay") is not True or result.get("measured") is not False
                         or result.get("agent") not in _ARMS or result.get("library") != "off"):
            raise ValueError("invalid offline replay result")
        if isinstance(result, dict) and result.get("state") in ("started", "not judged", NOT_STARTED):
            raise ValueError("this run was never judged: " + str(result.get("error") or "it was stopped before its session ended"))
        row = examgrade.grade(result.get("observed") if replayed else result,
                              examgrade.read_events(os.path.join(d, "events.jsonl")))
    except (ValueError, RecursionError) as e:
        raise cli.UsageError(f"{path}: {e}") from None
    text = _grade_text(row)
    if replayed:
        return cli.out(args, _diagnostics(result, row), "Offline replay only. " + text)
    return cli.out(args, row, text)


def cmd(args):
    """sampo exam hard status | check [PACK] | plan FILE | register FILE | run PACK | grade RUNDIR: PACK is a name under the
    packs folder; no name checks every pack."""
    from sampo import cli
    verb = getattr(args, "run", None) or "status"
    rest = list(getattr(args, "rest", None) or [])
    if verb == "run":
        return _run_replay(args, rest)
    if verb in ("plan", "register"):
        return _plan_verb(args, verb, rest)
    if verb not in ("status", "check", "grade"):
        raise cli.UsageError("sampo exam hard status | check [PACK] | plan FILE | register FILE | run PACK | grade RUNDIR")
    if verb == "grade":
        return grade_run(args, rest)
    if verb == "status":
        if rest:
            raise cli.UsageError("sampo exam hard status takes no argument")
        rows = list_packs()
        lines = [f"exam hard packs in {packs_dir()}: {len(rows)}"]
        for r in rows:
            lines.append(f"  {_plain(r['pack'])}: {r['state']}"
                         + (f" (refused: {', '.join(r['refused'])})" if r["refused"] else "")
                         + (f" - {_plain(r['title'])}" if r["title"] else ""))
        if not rows:
            lines.append("  none yet: a pack is a folder with pack.json, request.txt, start/, reference/ and checks/")
        return cli.out(args, {"dir": packs_dir(), "packs": rows}, "\n".join(lines))
    if len(rest) > 1:
        raise cli.UsageError("sampo exam hard check takes one pack name")
    try:
        names = [rest[0]] if rest else [r["pack"] for r in list_packs()]
        # a folder whose name is no pack name is checked (and refused as layout), not a usage error
        paths = {n: (pack_dir(n) if rest else os.path.join(packs_dir(), n)) for n in names}
    except PackError as e:
        raise cli.UsageError(str(e)) from None
    if rest and not os.path.isdir(paths[rest[0]]):
        raise cli.UsageError(f"no pack {rest[0]} under {packs_dir()}")
    reps = []
    for n in names:
        rep = check_pack(paths[n])
        record(rep)
        reps.append(rep)
    lines = []
    for rep in reps:
        lines.append(f"{_plain(rep['pack'])}: " + ("admitted" if rep["admitted"] else "refused"))
        lines += [f"  {r['check']}: {_plain(r['detail'])}" for r in rep["refusals"]]
    if not reps:
        lines.append("no packs to check")  # a gate over zero packs must not pass
    cli.out(args, {"packs": reps}, "\n".join(lines))
    return 0 if reps and all(r["admitted"] for r in reps) else 1
