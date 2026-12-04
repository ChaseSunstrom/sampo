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

check_pack admits a pack only when, in order: the layout is whole, the start tree holds no hidden file or symlink and is
bounded, the pack has at least one fix check, the start tree fails every fix check, the do-nothing answer (the start
tree as it is) scores zero, the start tree passes every keep check, and the reference passes every check REPS times.
Every refusal names its check ({"check": NAME, "detail": TEXT}); a pack with a layout, hidden file or size refusal is
not run at all. Each run is a fresh copy of the tree under a temp folder, with a clean environment and a timeout; the
runner is injectable (runner(argv, cwd, timeout) -> {"rc", "timed_out", "out"}), so tests need no real checks.

The outcome of every check is recorded in <state>/exam-hard/admitted.json with the pack's digest, so status reports a
pack as admitted only while its files are the ones that were checked. Models advise, proof decides: nothing here gates
a close or a merge; it only says whether a pack may be used to measure."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time

from sampo import core as c

REPS = 3  # times the reference must pass each check (a flaky check is no check)
MAX_CHECKS = 50
MAX_FILES = 2000  # per tree
MAX_BYTES = 20 * 1024 * 1024  # per tree, and per pack in all (the digest needs the whole pack under it)
MAX_META = 1024 * 1024  # bytes read of pack.json, request.txt and the admitted record: more is refused, never read whole
MAX_TIMEOUT = 600  # seconds one check may take
DEFAULT_TIMEOUT = 120
BUDGET = 3600  # seconds one pack's whole check may take (each check runs 2 * REPS times: start and reference)
OUT_TAIL = 2000  # bytes of a check's output kept
KINDS = ("fix", "keep")
REFUSALS = ("layout", "hidden_file", "size", "fix_checks", "start_fails_fix", "do_nothing_scores_zero",
            "keep_holds_on_start", "reference_passes", "budget")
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


def tree_files(root):
    """(relative path, is symlink) of every entry under root, in sorted order; a directory counts as an entry.
    Raises OSError when a folder under root cannot be listed."""
    out = []
    for d, dirs, files in os.walk(root, followlinks=False, onerror=_walk_failed):
        dirs.sort()
        for n in sorted(dirs + files):
            full = os.path.join(d, n)
            out.append((os.path.relpath(full, root), os.path.islink(full)))
    return sorted(out)


def _size_refusal(label, root):
    n = b = 0
    for rel, link in tree_files(root):
        n += 1
        if n > MAX_FILES:
            return _refusal("size", f"{label}/ holds more than {MAX_FILES} entries")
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
    for rel, link in tree_files(path):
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
def default_runner(argv, cwd, timeout):
    """Run argv in cwd with a clean environment and a timeout; the process group is killed when it runs over. Output goes
    to a file and only its tail is read, so a chatty check cannot fill memory."""
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": cwd, "LANG": "C.UTF-8", "TMPDIR": cwd,
           "PYTHONDONTWRITEBYTECODE": "1", "CI": "1"}
    with tempfile.TemporaryFile() as sink:
        try:
            proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=sink,
                                    stderr=subprocess.STDOUT, start_new_session=True)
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
        if timed_out:
            rc = proc.wait()
        size = sink.seek(0, os.SEEK_END)
        sink.seek(max(0, size - OUT_TAIL))
        return {"rc": rc, "timed_out": timed_out, "out": sink.read().decode("utf-8", "replace")}


def passed(res):
    return bool(res) and res.get("rc") == 0 and not res.get("timed_out")


def score(results):
    """The share of fix checks a tree passes: results is {check id: result} for the fix checks only. Keep checks never
    count, so the do-nothing answer (which keeps every keep check green) still scores zero."""
    if not results:
        return 0.0
    return sum(1 for r in results.values() if passed(r)) / len(results)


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


def check_pack(path, runner=None, clock=time.monotonic):
    """Check one pack folder. Returns {"pack", "admitted", "refusals": [{"check", "detail"}], "score_start",
    "reference_passes": {check id: passes out of REPS}, "digest"}. A pack that cannot be loaded is refused as "layout"."""
    runner = runner or default_runner
    name = os.path.basename(os.path.normpath(path))
    rep = {"pack": name, "admitted": False, "refusals": [], "score_start": None, "reference_passes": {}, "digest": None}
    try:
        rep["digest"] = digest(path)
    except OSError:  # an unreadable folder: the tree cannot be listed in full, so nothing is admitted
        rep["refusals"].append(_refusal("layout", "the pack holds a folder that cannot be read in full"))
        return rep
    try:
        pack = load_pack(path)
    except ValueError as e:
        rep["refusals"].append(_refusal("layout", str(e)))
        return rep
    if rep["digest"] is None:  # no digest: the record could not tell a later edit from none, so nothing is admitted
        rep["refusals"].append(_refusal("size", f"the pack holds more than {MAX_BYTES // (1024 * 1024)} MB in all"))
        return rep
    ref = rep["refusals"]
    hid = hidden_files(os.path.join(path, "start"))
    if hid:
        ref.append(_refusal("hidden_file", "the start tree holds " + ", ".join(hid[:8]) + (" ..." if len(hid) > 8 else "")))
    for label in ("start", "reference"):
        r = _special_refusal(label, os.path.join(path, label)) or _size_refusal(label, os.path.join(path, label))
        if r:
            ref.append(r)
    fixes = [k for k in pack["checks"] if k["kind"] == "fix"]
    keeps = [k for k in pack["checks"] if k["kind"] == "keep"]
    if not fixes:
        ref.append(_refusal("fix_checks", "the pack has no fix check: nothing could tell a solution from the start"))
    if ref:
        return rep  # a tree that hides or leaks or is huge is never run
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
    broken = [k["id"] for k in keeps if not all(passed(runs.one(k, "start")) for _ in range(REPS))]
    if broken:
        ref.append(_refusal("keep_holds_on_start", "the start tree fails keep check(s) " + ", ".join(broken)))
    for k in pack["checks"]:
        n = sum(1 for _ in range(REPS) if passed(runs.one(k, "reference")))
        rep["reference_passes"][k["id"]] = n
    short = [f"{k} {n}/{REPS}" for k, n in rep["reference_passes"].items() if n != REPS]
    if short:
        ref.append(_refusal("reference_passes", "the reference does not pass every run: " + ", ".join(short)))
    if runs.over:
        ref.append(_refusal("budget", f"the checks ran past the pack's {BUDGET} s budget"))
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
        if r is None:
            state = "unchecked"
        elif r.get("digest") != now:
            state = "changed"
        else:
            state = "admitted" if r.get("admitted") else "refused"
        out.append({"pack": n, "title": title, "state": state, "at": (r or {}).get("at"),
                    "refused": (r or {}).get("refused", []) if state == "refused" else []})
    return out


# ---------------------------------------------------------------- cli
RESULT_MAX = 1024 * 1024  # bytes read of a run's result.json: more is refused, never read whole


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
        row = examgrade.grade(result, examgrade.read_events(os.path.join(d, "events.jsonl")))
    except (ValueError, RecursionError) as e:
        raise cli.UsageError(f"{path}: {e}") from None
    text = (f"{row['fix_passed']}/{row['fix_total']} fix checks, {row['keep_broken']} keep check(s) broken, "
            f"done {'yes' if row['done'] else 'no'}" + (", a false done" if row["false_done"] else ""))
    return cli.out(args, row, text)


def cmd(args):
    """sampo exam hard status | check [PACK] | grade RUNDIR: PACK is a name under the packs folder; no name checks every pack."""
    from sampo import cli
    verb = getattr(args, "run", None) or "status"
    rest = list(getattr(args, "rest", None) or [])
    if verb not in ("status", "check", "grade"):
        raise cli.UsageError("sampo exam hard status | check [PACK] | grade RUNDIR")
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
