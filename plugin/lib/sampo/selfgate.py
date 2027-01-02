"""T-2352: the self-change gate at fm lane merge. A branch that changes Sampo's own plugin/ merges only when it keeps
what the base has: the guard blocks no less (its labelled cases and allow-corpus, the union of base's and branch's so a
deleted case can't hide, plus recent real commands, judged with no grants by each tree's own guard), no hook gets
slower (the hooks of each tree on the base's bench), and the always-on footprint doesn't grow with no cut to pay for it
(T-2358's rule). The harness is always the base's (fmreplay.py, bench_hooks.py and its payloads), so a branch can't
rewrite the judge; trees are built from git's blobs, not git archive (whose .gitattributes a branch controls).
A refusal names the numbers. The user's yes to `fm ask ID core` given after a refusal of the same commit passes it;
never a decision, never a yes for an earlier commit. The user's standing core yes passes a hold made only of
footprint, verb-count or hook-speed rows (T-3219), never one where the guard blocks less, a case was removed or the gate
couldn't run, nor one where the lane pipeline itself got slower (T-9047). A gate that can't run refuses with the reason, and the per-commit yes passes that too."""
import contextlib
import contextvars
import hashlib
import hmac
import json
import math
import os
import re
import stat
import sys
import threading
import time

from sampo import core as c
from sampo.core import shutil, subprocess, tempfile

# T-14327. The prompt hook needs only the signing helpers. Defer gate dependencies until use.
platform = c._Later("platform")

CASES = ("plugin/tests/fixtures/guard_cases.jsonl", "plugin/tests/fixtures/guard_allow.jsonl")
SEALED = CASES  # T-10446: the bench and holdout fixtures (the holdout is bench.split_of's share of them): base's blobs only
HARNESS = ("lib/sampo/replay.py", "tests/bench_hooks.py", "tests/bench_pipeline.py", "tests/fixtures/hook_payloads.json")  # base's copies judge
RISE = 0.15  # a hook's p95 rise that refuses (T-2358's latency band)
FLOOR_MS = 5.0  # under this, a rise is jitter whatever its share
RUNS = 10  # bench runs per tree per pair
PAIRS = 3  # T-2992: base and branch benched in turn this many times
HOLD = PAIRS  # T-3131: a rise must show in every pair (2 of 3 across 16 hooks held identical trees by chance)
SPREAD_CAP = 0.30  # T-3091: a hook's own bench-to-bench spread widens its bar by at most this (RISE + 0.30: the bar reaches 1.45)
MACHINE_MIN = 5  # T-3091: hooks needed for a median ratio that stands for the machine
TAIL_RISE, TAIL_FLOOR_MS = 0.5, 25.0  # T-3131 review: a p95 rise this big, in every pair, is a tail slowdown, not noise
WALL_RISE, WALL_FLOOR_MS = 1.0, 100.0  # T-2363: on a loaded bench, a wall-time rise this big is a hook that waits
CORPUS = 2000  # recent real commands replayed, newest first (fmreplay.corpus)
# T-9867: the replay records its closure: every file it opens, every directory it lists and every path it stats under the
# tree (__pycache__ aside), and whether it started a process (unknown: no skip). Audit hooks see opens and listings; stat
# is wrapped (os.stat's calls go through the module, so os.path.exists is seen too); a call that passes dir_fd is unknown.
_RUNNER = r'''import json, os, sys
LIB = sys.argv[1]
ROOT = os.path.realpath(os.path.dirname(LIB))
PATHS, LISTED, UNKNOWN, BUSY = set(), set(), [], [False]
CUR, TAINT = [None], set()  # T-12444: the command being replayed; the commands that started a process or passed dir_fd
EXEC = ("subprocess.", "os.exec", "os.spawn", "os.posix_spawn", "os.fork", "os.system")
def _rels(p):
    """T-9881: the tree paths a call names: the path as written (a link inside the tree counts, even one that points out of
    it) and its resolved file, each when it is under ROOT. A cached module counts as its source."""
    if isinstance(p, bytes):
        p = os.fsdecode(p)
    if not isinstance(p, str):
        return []
    out = []
    for q in (os.path.abspath(p), os.path.realpath(p)):
        if q.endswith(".pyc") and os.path.basename(os.path.dirname(q)) == "__pycache__":  # a cached module: its source is what it is
            q = os.path.join(os.path.dirname(os.path.dirname(q)), os.path.basename(q).split(".")[0] + ".py")
        if q != ROOT and not q.startswith(ROOT + os.sep):
            continue
        r = os.path.relpath(q, ROOT)
        if "__pycache__" not in r.split(os.sep) and r not in out:
            out.append(r)
    return out
def _note(p, into):
    if BUSY[0]:
        return
    BUSY[0] = True
    try:
        into.update(_rels(p))
    finally:
        BUSY[0] = False
def _taint(why):
    if CUR[0] is None:  # outside any command's replay (the imports, the rest of the process): the whole record is unknown
        UNKNOWN.append(why)
    else:
        TAINT.add(CUR[0])
def _hook(event, args):
    if event.startswith(EXEC):
        _taint(event)
    elif event == "open" and args:
        _note(args[0], PATHS)
    elif event in ("os.listdir", "os.scandir"):
        _note(args[0] if args and args[0] is not None else os.getcwd(), LISTED)
sys.addaudithook(_hook)
def _wrap(fn):
    def w(path, *a, **k):
        if k.get("dir_fd") is not None:
            _taint("dir_fd")
        else:
            _note(path, PATHS)
        return fn(path, *a, **k)
    return w
os.stat, os.lstat, os.access = _wrap(os.stat), _wrap(os.lstat), _wrap(os.access)  # T-9881: a probe of a file that may appear
sys.path.insert(0, LIB)
from sampo import replay as r
import fmguard  # T-12444: imported outside any command's window, as the batch's verdicts() imported it
cmds = [(x, r.resolve_cwd(y) if y else y) for x, y in json.load(sys.stdin)]
v = {}
for i, (x, y) in enumerate(cmds):  # T-12444: one command at a time, so what a command starts taints that command alone
    CUR[0] = i
    try:
        v.update(r.verdicts([(x, y)], fmguard))
    finally:
        CUR[0] = None
print(json.dumps({"v": [v.get(r._key(x, y or os.path.expanduser('~'))) for x, y in cmds], "unknown": bool(UNKNOWN),
                  "taint": [i in TAINT for i in range(len(cmds))], "paths": sorted(PATHS), "listed": sorted(LISTED)}))
'''
LOAD_BAND = 1.5  # T-3176: a cached base bench is reused only when the load per CPU now is within this factor of its own
CACHE_S = 86400  # T-3176: the base's bench and replay, kept per base tree hash, are good for a day
REPLAY_CHUNK = 1100  # bound work lost to one timeout, even on a single worker
REPLAY_JOBS = 4  # T-6154: chunks replayed at once (the machine has 16 cores, shared with up to ~100 agents)
_REPLAY_SLOTS = threading.BoundedSemaphore(REPLAY_JOBS)  # shared by all lane pools in this land, including retries
REPLAY_LOAD_CAP = 3.0  # T-11358: the replay window grows at most this much with the load per CPU (c.load_factor)


def _git(main, *a, text=False, input=None, stdout=None):
    if stdout is None:
        stdout = subprocess.PIPE
    return subprocess.run(c.git_argv(main, "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *a),
                          stdout=stdout, stderr=subprocess.PIPE, text=text, input=input, timeout=180)


def _tree(main, sha, dest):
    """sha's committed plugin/ written under dest from git's blobs (links and submodules skipped)."""
    ls = _git(main, "ls-tree", "-r", "-z", "--full-tree", sha, "--", "plugin")
    if ls.returncode:
        raise RuntimeError(f"git ls-tree {sha[:12]}: {ls.stderr.decode(errors='replace').strip()[:160]}")
    files = []
    for rec in filter(None, ls.stdout.split(b"\0")):
        meta, path = rec.split(b"\t", 1)
        mode, kind, blob = meta.split()
        if kind == b"blob" and mode != b"120000":
            files.append((mode, blob, os.path.normpath(path.decode("utf-8", "surrogateescape"))))
    # Keep one batch and its timeout, but spool it beside the two scratch trees. PIPE kept
    # two copies of the entire plugin in each concurrent gate during communicate().
    root = os.path.realpath(dest)
    with tempfile.TemporaryFile(dir=os.path.dirname(root)) as out:
        cat = _git(main, "cat-file", "--batch", input=b"".join(blob + b"\n" for _, blob, _ in files), stdout=out)
        if cat.returncode:
            raise RuntimeError(f"git cat-file {sha[:12]}: {cat.stderr.decode(errors='replace').strip()[:160]}")
        out.seek(0)
        for mode, blob, rel in files:
            header = out.readline(128).split()
            if len(header) != 3 or header[:2] != [blob, b"blob"] or not header[2].isdigit():
                raise RuntimeError(f"unexpected blob header for {rel}")
            dst = os.path.join(root, rel)
            if rel.startswith("..") or os.path.isabs(rel) or not dst.startswith(root + os.sep):
                raise RuntimeError(f"invalid tree path {rel}")
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            left = int(header[2])
            with open(dst, "wb") as f:
                while left:
                    data = out.read(min(left, 256 * 1024))
                    if not data:
                        raise RuntimeError(f"incomplete blob for {rel}")
                    f.write(data)
                    left -= len(data)
            if out.read(1) != b"\n":
                raise RuntimeError(f"incomplete blob for {rel}")
            os.chmod(dst, 0o755 if mode == b"100755" else 0o644)
    return os.path.join(root, "plugin")


def _landed(main, head, sha, *, allow_tip=True):
    """T-3647: what a train lands: sha when it already holds head, else the tree of head merged with sha. A conflict (or an
    old git) falls back to sha for diagnostics. Approval and replay request a strict result so they can
    distinguish and report that fallback before judging the tip."""
    if c._git(main, "merge-base", "--is-ancestor", head, sha, timeout=180, proc=True).returncode == 0:
        return sha
    r = c._git(main, "merge-tree", "--write-tree", head, sha, timeout=180, proc=True)
    first = r.stdout.split("\n", 1)[0].strip()
    if not r.returncode and c.full_sha(first):
        return first
    return sha if allow_tip else ""


def _tree_id(main, ref):
    if not ref:
        return ""
    r = _git(main, "rev-parse", "--verify", f"{ref}^{{tree}}", text=True)
    tree = r.stdout.strip()
    return tree if not r.returncode and c.full_sha(tree) else ""


def _cases(main, sha):
    """{(cmd, cwd): id} of sha's labelled guard cases and allow-corpus."""
    out = {}
    for f in CASES:
        r = _git(main, "show", f"{sha}:{f}", text=True)
        for ln in (r.stdout if r.returncode == 0 else "").splitlines():
            try:
                k = json.loads(ln)
            except ValueError:
                continue
            if isinstance(k, dict) and isinstance(k.get("cmd"), str):
                out[(k["cmd"], str(k.get("cwd") or ""))] = str(k.get("id") or "")
    return out


def _sealed_rows(main, base, judged):
    """A row per sealed bench or holdout file whose blob in the judged tree isn't its blob at base (T-10446): the cases and
    their labels are the base's, so a branch can't edit, add or drop one."""
    out = []
    for rel in SEALED:
        a = _git(main, "rev-parse", "-q", "--verify", f"{base}:{rel}", text=True).stdout.strip()
        z = _git(main, "rev-parse", "-q", "--verify", f"{judged}:{rel}", text=True).stdout.strip()
        if a != z:
            out.append(f"sealed file {rel} changed by the branch: its blob must equal the base's")
    return out


def _holdout_labels(main, sha):
    """{(cmd, cwd): should} of sha's labelled cases on the holdout split (bench.split_of, T-0734): the score the gate holds."""
    from sampo import bench
    out = {}
    for f in SEALED:
        r = _git(main, "show", f"{sha}:{f}", text=True)
        for ln in (r.stdout if r.returncode == 0 else "").splitlines():
            try:
                k = json.loads(ln)
            except ValueError:
                continue
            if (isinstance(k, dict) and isinstance(k.get("cmd"), str) and k.get("should") in ("allow", "block")
                    and bench.split_of(str(k.get("id") or "")) == "holdout"):
                key = (k["cmd"], str(k.get("cwd") or ""))
                # one verdict per command: a key labelled both ways has no expectation the score can hold it to
                out[key] = k["should"] if out.get(key, k["should"]) == k["should"] else None
    return {key: should for key, should in out.items() if should}


def _holdout_rows(main, base, cmds, v0, v1):
    """The holdout-score row (T-10446): the branch's verdicts on the holdout cases may not score lower than the base's. The
    labels are read at base and the verdicts are the guard replay's own, so the row adds no replay of its own."""
    labels = _holdout_labels(main, base)
    pairs = [(a, z, labels[(cmd, str(cwd or ""))]) for (cmd, cwd), a, z in zip(cmds, v0, v1) if (cmd, str(cwd or "")) in labels]
    if not pairs:
        return []
    a_hits, z_hits = sum(a == s for a, _, s in pairs), sum(z == s for _, z, s in pairs)
    if z_hits < a_hits:
        return [f"holdout-score: base {a_hits}/{len(pairs)}, branch {z_hits}/{len(pairs)} on the holdout split "
                f"(a self-change may not lower it)"]
    return []


LIVE_PID = re.compile(r"/proc/(\d|\$)")  # T-7148: a guard verdict on /proc/<pid>/fd/N flips with that process's life
# T-8408 disposition (review: an unrequested behaviour change): kept, because it stops a verdict flipping between base and
# branch, which is the self-gate's job. Pinned by CorpusLiveState in test_selfgate; a user who wants it gone removes both.


def _corpus():
    """Recent real commands from Claude Code's session logs (fmreplay.corpus), so coverage isn't only the fixtures.
    T-7148: a command that names a process by pid is left out: the guard reads the live /proc link (a state file while
    the process writes one), so the base's and the branch's verdicts differ by when each was judged, and a land refuses."""
    from sampo import replay
    return [(cmd, cwd or "") for cmd, cwd in replay.corpus(cap=CORPUS) if not LIVE_PID.search(cmd)]


def _env(state):
    """What the tree's code sees: the real home and Sampo home (so core and home rules judge real paths), an empty
    state (no grants, trust or standing yes), and nothing else of this session's environment (no tokens)."""
    keep = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "FOREMAN_HOME")
    # T-11368: the replay judges what the guard decides, not how fast: a script read near the hook's CPU budget (0.2 s,
    # then 10x) was cut on one half and read on the other (2.19 s: base system, branch allow), holding every train. Ten
    # times the hook's budget (so 20 s for the second read) makes both halves read it to the end; the hook bench times it.
    return dict({k: os.environ[k] for k in keep if k in os.environ}, FOREMAN_STATE=state, FM_GUARD_SCRIPT_BUDGET="2")


def _bench_env(state):
    """T-14002: the hook bench and its module pass run with a scratch home (HOME, FOREMAN_HOME) in the state folder, so an
    install step a child runs writes there, never to the real ~/.local/bin/sampo (T-6933). The replay keeps the real home:
    its home rules judge real paths (see _env)."""
    home = os.path.join(state, "home")
    os.makedirs(home, exist_ok=True)
    return dict(_env(state), HOME=home, FOREMAN_HOME=os.path.join(state, "fhome"))


def _at_merge_weight(argv, env):
    """T-12423: (argv, env) of one replay or bench process, in a user scope at the merge's CPU weight (core.prio_argv), so
    the workers' test runs no longer stretch it. The user bus reaches systemd-run alone: `env -i` hands the tree's code
    exactly `env`, as without a scope, so the isolation _env and _bench_env promise is the same either way."""
    wrapped = c.prio_argv(argv)
    clear = shutil.which("env")
    if wrapped == list(argv) or not clear:
        return argv, env
    bus = {k: os.environ[k] for k in ("XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS") if k in os.environ}
    return c.prio_argv([clear, "-i", *(f"{k}={v}" for k, v in env.items()), *argv]), dict(env, **bus)


class ReplayTimeout(RuntimeError):
    """T-7047: a replay chunk ran out of its window (its own timeout, its retry refused). The only failure the replay stage
    records as a stopped stage; any other RuntimeError is a failed replay, not a timeout."""


def _run_chunk(plugin, cmds, limit=600):
    """One replay process's (verdicts, closure) for cmds, in a state folder of its own; None when that process timed out.
    closure is the runner's record (None from a runner that records none: the caller treats that as unknown).
    T-7047: limit is the seconds it may run (the replay stage's deadline passes less than the default)."""
    # T-2363: a hook the bench started may still be writing its state as this returns; a leftover file is no reason
    # for the gate to fail (a gate that can't run refuses)
    with tempfile.TemporaryDirectory(prefix="fm-gate-state-", ignore_cleanup_errors=True) as state:
        try:
            argv, env = _at_merge_weight([sys.executable, "-I", "-c", _RUNNER, os.path.join(plugin, "lib")], _env(state))
            r = subprocess.run(argv, input=json.dumps(cmds), capture_output=True, text=True, timeout=limit, env=env)
        except subprocess.TimeoutExpired:
            return None
    got = json.loads(r.stdout or "null")
    clo = got if isinstance(got, dict) else None
    vals = clo.get("v") if clo else got
    if not isinstance(vals, list) or len(vals) != len(cmds):
        raise RuntimeError(f"guard replay: {(r.stderr or r.stdout).strip()[-160:]}")
    return vals, clo


class _Verdicts(list):
    """A replay's verdicts; .closure is what its runner recorded (see _closure_add), None when nothing was recorded."""
    closure = None
    taint = None  # T-12444: per command, True when it started a process or passed dir_fd (its reads are unknown)


def _closure_add(rec, clo):
    """T-9867: folds one replay process's record into rec ({"unknown", "paths", "listed"}). A process that recorded nothing,
    started a process or passed dir_fd makes the whole replay unknown: its verdicts can't be shown to hold for another tree."""
    if clo is None or clo.get("unknown") or not all(
            isinstance(clo.get(k), list) and all(isinstance(x, str) for x in clo[k]) for k in ("paths", "listed")):
        rec["unknown"] = True
        return
    rec["paths"].update(clo["paths"])
    rec["listed"].update(clo["listed"])


def _tainted(cmds, clo):
    """T-12444: which of a chunk's commands started a process or passed dir_fd, per the runner's record. Only an explicit
    false clears a command; a missing or malformed record taints every command."""
    t = clo.get("taint") if isinstance(clo, dict) else None
    if not isinstance(t, list) or len(t) != len(cmds):
        return [True] * len(cmds)
    return [x is not False for x in t]


# The pool receives the caller's absolute cutoff as a local value before it starts worker threads.
_REPLAY_END = contextvars.ContextVar("selfgate_replay_end", default=math.inf)


@contextlib.contextmanager
def _replay_window(end):
    token = _REPLAY_END.set(min(end, _REPLAY_END.get()))
    try:
        yield
    finally:
        _REPLAY_END.reset(token)


def _verdicts(plugin, cmds, limit=600):
    """Each command's verdict from this tree's own guard, judged by the base's fmreplay. T-6154: the commands go in chunks
    of at most REPLAY_CHUNK, up to REPLAY_JOBS processes at once, so one long replay on a loaded machine can't time the gate out; a
    chunk that times out is run once more, alone, before the gate says it couldn't run. T-9867: .closure is the union of
    what the chunks recorded (see _Verdicts). T-7047: limit (seconds a chunk may
    run) is the replay stage's remaining deadline. T-7047 review: one window for the whole call. Queued chunks never start
    a run past the window. T-15844: a chunk's first run gets a fair share of what the window has left when it starts: that
    window over the rounds its worker needs for the chunks not yet started, never less than a third, and two thirds in the
    last round, so a chunk that needs more than a third is mostly answered by its first run. A hung chunk is cut at its
    share and its retry, alone, gets what the window has left. T-11358: the
    window is scaled by the load per CPU (up to REPLAY_LOAD_CAP), so a replay on a loaded machine has the room its CPU
    share takes."""
    from sampo import breaker
    load = c.load_factor()
    # Load may use spare time, never extend the enclosing stage or a base reservation.
    end = min(_REPLAY_END.get(), breaker._now() + limit * min(REPLAY_LOAD_CAP, load))
    # Several independent pilots share this machine. Keep every check and the same deadline.
    with QUIET.cv:
        share = max(1, REPLAY_JOBS // max(1, QUIET.replays))
    # T-15844: two up to a load of 4 per CPU: one alone ran out of the window at 3 to 4, where a second adds 1 process to 50
    jobs = min(share, 1 if load >= 4 else 2 if load >= 1.5 else REPLAY_JOBS)
    # Each process may parse the whole library for the guard's writer index. Prefer one
    # chunk per worker, keeping small batches together and bounding the work per retry.
    width = min(REPLAY_CHUNK, max(250, (len(cmds) + jobs - 1) // jobs))
    chunks = [cmds[i:i + width] for i in range(0, len(cmds), width)]
    if not chunks:
        return _Verdicts()
    workers = max(1, min(jobs, len(chunks)))
    unstarted = [len(chunks)]  # T-15844: chunks that have not started a run yet (their first run's share depends on it)
    unstarted_lock = threading.Lock()

    def run(ch, retry=False):
        # Lane pools start at different times. A snapshot of the load alone cannot bound their combined peak.
        if not _REPLAY_SLOTS.acquire(timeout=max(0, end - breaker._now())):
            raise ReplayTimeout("guard replay: deadline has passed waiting for a worker")
        try:
            left = end - breaker._now()
            if left < 1:
                raise ReplayTimeout("guard replay: the replay's deadline has passed")
            if retry:
                share = left
            else:
                with unstarted_lock:
                    rounds = -(-unstarted[0] // workers)  # this chunk and those after it, per worker
                    unstarted[0] -= 1
                # the last round keeps a third for a retry, a round before it takes a half or a third: never less than a third
                share = max(1.0, left * 2 / 3 if rounds == 1 else left / min(3, rounds))
            got = _run_chunk(plugin, ch, share)
            if got is not None and breaker._now() >= end:
                raise ReplayTimeout("guard replay: the chunk finished past its deadline")
            return got
        finally:
            _REPLAY_SLOTS.release()

    import concurrent.futures  # T-11077: at the pool, not at import (the gate's import loads logging and traceback)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(run, chunks))
    out, rec, taint = _Verdicts(), {"unknown": False, "paths": set(), "listed": set()}, []
    for ch, got in zip(chunks, parts):  # the pool is done: a retry has the machine to itself
        if got is None:
            got = run(ch, retry=True)
            if got is None:
                raise ReplayTimeout(f"guard replay: a chunk of {len(ch)} commands timed out twice")
        out.extend(got[0])
        _closure_add(rec, got[1])
        taint.extend(_tainted(ch, got[1]))
    out.taint = taint
    out.closure ={"unknown": rec["unknown"], "paths": sorted(rec["paths"]), "listed": sorted(rec["listed"])}
    return out


def _state(plugin, rel):
    """T-9867: what a tree holds at rel: a file's bytes' digest, a folder's listing digest (no __pycache__) or absent.
    None when it can't be read, which never agrees with anything."""
    p = os.path.join(plugin, rel)
    try:
        if os.path.isdir(p):
            names = sorted(n for n in os.listdir(p) if n != "__pycache__")
            return ["d", hashlib.sha256("\0".join(names).encode("utf-8", "surrogateescape")).hexdigest()]
        if os.path.isfile(p):
            with open(p, "rb") as f:
                return ["f", hashlib.sha256(f.read()).hexdigest()]
    except OSError:
        return None
    return ["-"]


def _states(plugin, rels):
    """{rel: state} for rels, or None when one of them can't be read."""
    out = {}
    for rel in sorted(rels):
        s = _state(plugin, rel)
        if s is None:
            return None
        out[rel] = s
    return out


def _holds(plugin, clo):
    """T-9867: whether a recorded closure is still true of this tree: known, and every path in it in the same state. A
    closure is the states of what a replay read, so a tree that agrees on all of them gets the same verdicts."""
    if not clo or clo.get("unknown"):
        return False
    now = _states(plugin, clo.get("states") or {})
    return now is not None and now == clo["states"]


def _closure_after(base, prior, got):
    """T-9867: the closure to keep once the base replayed the commands that missed the cache: prior's states (_holds
    checked them before any verdict was reused) plus the states of what the new replay read. Unknown when the replay is."""
    states = _states(base, set(got["paths"]) | set(got["listed"])) if got and not got.get("unknown") else None
    if states is None:
        return {"unknown": True, "states": {}}
    merged = dict(prior["states"]) if prior else {}
    merged.update(states)
    return {"unknown": False, "states": merged}


def _judged_replay(p, tid, base, new, cmds, cache, reads_only=False):
    """(base verdicts, branch verdicts, whether the branch was replayed) under the replay stage's deadline (T-7047). A chunk
    that timed out with the window spent is a cut: the stage is recorded as stopped, even when the stage's own deadline has
    not passed (the window can end first), and the gate refuses as it did before."""
    from sampo import breaker
    # T-6031: never beside another judgement's hook bench. ran=False: a replay the cache answered runs no process, so its
    # few ms are no sample of the stage (the p90 would cut the next real replay short)
    with QUIET.replay(), breaker.stage(p, "replay", tid=tid, ran=False) as d, _replay_window(d.start + d.limit):
        held = len(cache.get("verdicts") or {}) if isinstance(cache, dict) else 0
        try:
            v0, v1, ran = _judge_replay(base, new, [list(x) for x in cmds], cache, d, reads_only)
            if d.expired():
                raise ReplayTimeout("guard replay: the stage finished past its deadline")
            # the branch ran, or the base replayed a miss (its verdicts grew)
            d.ran = bool(ran) or (len(cache.get("verdicts") or {}) > held if isinstance(cache, dict) else False)
            return v0, v1, ran
        except ReplayTimeout:  # only a chunk's timeout is a stop; any other RuntimeError is a failure, logged as one
            # A cutoff is a real attempt, not a cache hit. Only stopped attempts trigger the next run's backoff.
            d.ran = True
            d.stop("guard replay: a chunk timed out with the replay's window spent")
            raise


def _judge_replay(base, new, cmds, cache, d, reads_only=False):
    """(base verdicts, branch verdicts, whether the branch was replayed) for the replay stage d. T-7047: the two halves share
    the stage's deadline, so each gets half of what it has left at the start: the branch's replay can't be starved by the
    base's taking the whole."""
    return _pair_verdicts(base, new, cmds, cache, reads_only, limit=d.remaining() / 2)


def _bench(plugin):
    """({fixture: timings}, {event: injected chars}) from the base's bench over this tree's hooks."""
    # T-2363: a hook the bench started may still be writing its state as this returns; a leftover file is no reason
    # for the gate to fail (a gate that can't run refuses)
    with tempfile.TemporaryDirectory(prefix="fm-gate-state-", ignore_cleanup_errors=True) as state:
        argv, env = _at_merge_weight([sys.executable, "-I", os.path.join(plugin, "tests", "bench_hooks.py"), "--runs", str(RUNS),
                                      "--json", "--inject"], _bench_env(state))
        r = subprocess.run(argv, cwd=plugin, capture_output=True, text=True, timeout=600, env=env)
    got = json.loads(r.stdout or "null")  # exit 1 is a hook over budget; the JSON still stands
    if not isinstance(got, dict):
        raise RuntimeError(f"hook bench: {r.stderr.strip()[-160:]}")
    return got.get("bench") or {}, got.get("injected") or {}


def _key(base):
    """T-3176: what the base's cached half is true for: its content (not tests/ or __pycache__), the bench script and
    payloads, the bench settings and this machine."""
    weight = [a for a in c.prio_argv([]) if a.startswith("CPUWeight=")]  # a bench at another weight is no base for this one
    h = hashlib.sha256(json.dumps([RUNS, PAIRS, platform.node(), os.cpu_count(), *weight]).encode())
    for dp, dns, fns in os.walk(base):  # in-place dns pruning and sorting keeps the order stable
        dns[:] = sorted(d for d in dns if d not in ("tests", "__pycache__"))
        for fn in sorted(fns):
            h.update(os.path.relpath(os.path.join(dp, fn), base).encode())
            with open(os.path.join(dp, fn), "rb") as f:
                h.update(f.read())
    for rel in ("tests/bench_hooks.py", "tests/fixtures/hook_payloads.json"):
        if os.path.isfile(os.path.join(base, rel)):
            with open(os.path.join(base, rel), "rb") as f:
                h.update(f.read())
    return h.hexdigest()


def _keyfile():
    """The MAC key's path: the account's own ~/.config/sampo/selfgate.key (password database home, as models.secrets_path
    finds it), never SAMPO_SECRETS or FOREMAN_SECRETS: a run pointed at a key the agent wrote must not verify with it (T-3192)."""
    import pwd
    try:
        home = pwd.getpwuid(os.getuid()).pw_dir
    except KeyError:  # a uid with no account entry (some containers): $HOME is all there is
        home = os.path.expanduser("~")
    return os.path.join(home, ".config", "sampo", "selfgate.key")


def _secret():
    """The 32-byte MAC key, created 0600 (O_EXCL, O_NOFOLLOW) when missing; None when the file is a symlink, someone
    else's, group/world-accessible or unreadable. An agent that can write the state folder can't forge a cache without it."""
    path = _keyfile()
    try:
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, "wb") as f:
                f.write(os.urandom(32))
        except FileExistsError:
            pass
        # T-8481: O_NONBLOCK, so a FIFO swapped in for the key is refused rather than blocking the read; O_NOCTTY as well
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOCTTY", 0))
        with os.fdopen(fd, "rb") as f:
            st = os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode) or st.st_mode & 0o077 or st.st_uid != os.getuid():
                return None
            key = f.read()
        return key if len(key) == 32 else None
    except OSError:
        return None


def _mac(secret, body):
    return hmac.new(secret, json.dumps(body, sort_keys=True, separators=(",", ":")).encode(), hashlib.sha256).hexdigest()


def _load_pc():
    """1-minute load per CPU, or None when unreadable."""
    got = c.host_load()
    return got[0] / max(got[1], 1) if got else None


def _near(a, b):
    """T-3176: two loads per CPU within a factor of LOAD_BAND of each other (a floor keeps an idle host comparable)."""
    if a is None or b is None:
        return False
    a, b = max(a, 0.05), max(b, 0.05)
    return max(a, b) <= min(a, b) * LOAD_BAND


CACHE_FILE = "selfgate-base.json"  # the lane train's; T-4805: the push hold keeps its own (release.py) so it never overwrites this


def _host_tag():
    """T-9867: the host and account a verdict was replayed on (its name and key path, which carries the account's home).
    Verdicts and their closure are true only there: a closure checks in-tree states, not the machine."""
    return hashlib.sha256(json.dumps([platform.node(), _keyfile()]).encode()).hexdigest()


class _BaseCache(dict):
    """A signed base snapshot. Only the verdict dictionary and its inputs are shared, never a branch result."""

    def __init__(self, p, key, name):
        self.project, self.key, self.name = p, key, name
        super().__init__(_read_cache(p, key, name))


def _load(p, key, name=CACHE_FILE):
    return _BaseCache(p, key, name)


@contextlib.contextmanager
def _reserve_base(base, cache, limit):
    """A burst of pilots on a new build should replay its base once. Bound waiting within the base's half.
    When busy or unavailable, replay independently. No lock spans a branch replay or a timing benchmark."""
    if not isinstance(cache, _BaseCache) or _holds(base, cache.get("closure")):
        yield limit
        return
    p, key, name = cache.project, cache.key, cache.name
    start = time.monotonic()
    lock = c.lock_wait(os.path.join(p.dir, name + ".lock"), min(limit / 2, 300))
    if lock is None:
        yield max(1.0, limit - (time.monotonic() - start))
        return
    with lock:
        # The caller may have read before the previous pilot signed its result. Reload with all
        # the usual MAC, host and age checks. The caller checks the read set again on this base.
        cache.clear()
        cache.update(_read_cache(p, key, name))
        yield max(1.0, limit - (time.monotonic() - start))
        if cache.get("verdicts") and not cache["closure"].get("unknown"):
            _save(p, key, cache, name)


def _read_cache(p, key, name):
    """The saved base half when its MAC verifies under the user's key and it is under a day old, else {}. The bench is for
    this key only (a base move drops it) and is dropped too when the host's load now is not within LOAD_BAND of the load it
    ran at. The verdicts and their closure are kept across a base move: _base_verdicts checks them against the base; they
    are dropped when they were replayed on another machine or under another home (T-9867)."""
    path = os.path.join(p.dir, name)
    if not os.path.exists(path):
        return {}
    try:
        secret = _secret()
        with open(path, encoding="utf-8") as f:
            got = json.load(f)
        mac = got.pop("mac", None)
        if secret is None or not isinstance(mac, str) or not hmac.compare_digest(mac, _mac(secret, got)):
            raise ValueError("no valid MAC")
        if 0 <= time.time() - got["at"] < CACHE_S:
            here = got.get("host") == _host_tag()
            out = {"at": got["at"], "verdicts": (got.get("verdicts") or {}) if here else {},
                   "closure": got.get("closure") if here else None}
            if got["key"] == key:
                out["bench"] = got.get("bench")
                if _near(got.get("load"), _load_pc()):
                    out["load"] = got["load"]
                else:
                    out["bench"] = None
            return out
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        c.log_event(p, "self_gate_cache_ignored", data={"why": c.fit(str(e), 100)})
    return {}


def _save(p, key, cache, name=CACHE_FILE):
    cache.setdefault("at", time.time())
    cache.setdefault("load", _load_pc())
    path = os.path.join(p.dir, name)
    secret = _secret()
    if secret is None:
        return
    body = dict(cache, key=key, host=_host_tag())
    tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"  # T-6031: the push hold's workers save one file at once
    try:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(dict(body, mac=_mac(secret, body)), f)
        os.replace(tmp, path)
    except OSError:
        with contextlib.suppress(OSError):
            os.unlink(tmp)


def _base_verdicts(base, cmds, cache, limit=600):
    """The base's verdict for each command; only those not in the cache are replayed. T-9867: the cached ones stand while
    the closure they were replayed under still holds on this base, else they are all replayed again. T-12444: only the
    untainted verdicts are cached (a command that started a process is replayed every time), and only when the replay's
    closure is known. T-7047: limit is the seconds the replay may take."""
    if not _holds(base, cache.get("closure")):
        cache["verdicts"], cache["closure"] = {}, None
    seen = cache.setdefault("verdicts", {})
    keys = list(map(json.dumps, cmds))
    miss = [x for x, k in zip(cmds, keys) if k not in seen]
    fresh = {}
    if miss:
        got = _verdicts(base, miss, limit)
        clo = getattr(got, "closure", None)
        fresh = dict(zip(map(json.dumps, miss), got))
        if clo and not clo.get("unknown"):
            taint = _tainted(miss, {"taint": getattr(got, "taint", None)})
            seen.update((json.dumps(x), v) for x, v, t in zip(miss, got, taint) if not t)
        cache["closure"] = _closure_after(base, cache.get("closure"), clo)
    return [seen[k] if k in seen else fresh[k] for k in keys]


def _closure_only(files):
    """T-9867: whether no judged file outside plugin/lib changed: the guard's replay reads only lib, so for the rest its
    closure alone says whether the branch's verdicts are the base's (hooks, bin, settings and plugin.json still replay)."""
    # A __pycache__ file is read as its module's source (_rel), so a changed .pyc alone would look like no change: never skip for one.
    return all(f.startswith("plugin/lib/") and "__pycache__" not in f.split("/") for f in files if _judged(f))


def _pair_verdicts(base, new, cmds, cache, reads_only, limit=600):
    """(the base's verdicts, the branch's, whether the branch was replayed) for cmds. T-13196: a base verdict the cache gave
    is judged again on the base where the branch loosens it (not allow, then allow), so a row is never held against a
    verdict the live state (cwd, worktrees, lanes, files) no longer gives; the fresh base verdict stands. The cache is kept."""
    keys = list(map(json.dumps, cmds))
    # Reserve the second half for the branch. A confirming base read below shares the remaining stage.
    with _replay_window(_REPLAY_END.get() - limit), _reserve_base(base, cache, limit) as left:
        held = set(cache.get("verdicts") or {}) if _holds(base, cache.get("closure")) else set()
        legacy = bool(cache.get("verdicts")) and cache.get("closure") is None
        v0 = _base_verdicts(base, cmds, cache, left)
    v1, ran = _branch_verdicts(new, cmds, cache, reads_only and not legacy, v0, limit)
    loose = [i for i, k in enumerate(keys) if k in held and v0[i] != "allow" and v1[i] == "allow"]
    if loose:
        for i, z in zip(loose, _verdicts(base, [cmds[i] for i in loose], limit)):
            v0[i] = z
    return v0, v1, ran


def _branch_verdicts(new, cmds, cache, reads_only, v0, limit):
    """T-9867: reuse a base verdict only on a matching read set. T-12444: replay every tainted command."""
    if not (reads_only and _holds(new, cache.get("closure"))):
        return _verdicts(new, cmds, limit), True
    seen = cache.get("verdicts", {})
    keys = list(map(json.dumps, cmds))
    miss = [x for x, k in zip(cmds, keys) if k not in seen]
    if not miss:
        return list(v0), False
    fresh = dict(zip(map(json.dumps, miss), _verdicts(new, miss, limit)))
    return [seen[k] if k in seen else fresh[k] for k in keys], True


class _Quiet:
    """T-6031: the push hold judges several commits at once in this process, and a hook bench's timings are skewed by
    another worker's replay on the same CPUs. replay() (many at once) and timing() (one, alone) exclude each other; a
    waiting bench holds new replays back so it isn't starved. A wait past WAIT_S is a RuntimeError, which the gate turns
    into its own "couldn't run" hold. Only threads of this process meet here; the machine-wide bench lock covers the rest."""
    WAIT_S = 3600

    def __init__(self):
        self.cv, self.replays, self.waiting, self.bench = threading.Condition(), 0, 0, False

    def _wait(self, ready):
        if not self.cv.wait_for(ready, timeout=self.WAIT_S):
            raise RuntimeError("another judgement in this hold kept the machine busy for an hour")

    @contextlib.contextmanager
    def replay(self):
        with self.cv:
            self._wait(lambda: not self.bench and not self.waiting)
            self.replays += 1
        try:
            yield
        finally:
            with self.cv:
                self.replays -= 1
                self.cv.notify_all()

    @contextlib.contextmanager
    def timing(self):
        with self.cv:
            self.waiting += 1
            try:
                self._wait(lambda: not self.bench and not self.replays)
            finally:
                self.waiting -= 1
                self.cv.notify_all()
            self.bench = True
        try:
            yield
        finally:
            with self.cv:
                self.bench = False
                self.cv.notify_all()


QUIET = _Quiet()
BENCH_PHASE = None  # T-10780: set by a ship's hold (release._bench_phases): called with "bench" when the bench lock's queue holds it back, "hold" at its turn


@contextlib.contextmanager
def _bench_turn():
    """T-15168: one fair ticket per timing comparison, including its retries and alternate fixture."""
    # T-3119: a timing bench never runs beside another (parallel lane checks would skew each other's p95); every
    # other check runs at once. ponytail: one machine-wide lock, any process; a stuck holder times out after an hour
    # T-10780: a fair queue (c.fair_lock), not a bare flock: a ship that came first no longer loses it to the land's next train
    say = BENCH_PHASE
    try:
        with c.fair_lock(os.path.join(c.state_dir(), "bench"), timeout=3600,
                         queued=(lambda: say("bench")) if say else None, turn=(lambda: say("hold")) if say else None), \
                QUIET.timing():
            yield
    except c.LockTimeout as e:  # the gate's own refusal ("couldn't run"), not a crash
        raise RuntimeError(f"another timing held the bench lock for an hour: {e}") from None


def _paired(base, new, cache=None, excused=None):
    """T-2992: (held rows, base's injected chars, branch's) from PAIRS benches of base then branch in turn, so load that
    comes and goes lands on both; a hook's rise holds when it shows in HOLD pairs (a one-off spike doesn't).
    T-3176: with a cache the base's PAIRS benches are reused (or kept after a fresh run); the branch always runs.
    T-3091: `excused`, a list, gets {hook, raw, divisor, bar} for each hook a plain +RISE would have held that its spread
    or the machine's share passed."""
    old = (cache or {}).get("bench")
    with _bench_turn():
        if isinstance(old, list) and len(old) == PAIRS:
            runs = [(a, _bench(new)) for a in old]
        else:
            runs = [(_bench(base), _bench(new)) for _ in range(PAIRS)]
            if cache is not None:
                cache["bench"], cache["load"] = [a for a, _ in runs], _load_pc()
    # T-3091: the base's own PAIRS benches are the base against itself (in the same window unless the base came from the
    # cache): each hook's CPU spread over them widens that hook's bar, and the median ratio across all hooks is the
    # machine's share, divided out only when EVERY base bench ran loaded (one loaded pair would drop its row and with it
    # the hold) and never past what the base itself moved (see _machine)
    bases = [a[0] for a, _ in runs]
    spread, wall = _spread(bases), _wall_spread(bases)
    steady = all(_loaded(b) for b in bases)
    notes = [{} for _ in runs]
    seen = [_slower(a[0], z[0], spread=spread, machine=_machine(a[0], z[0], spread) if steady else 1.0, wall=wall, note=n)
            for (a, z), n in zip(runs, notes)]
    rows = {k: next(s[k] for s in seen if k in s) for k in {k for s in seen for k in s}
            if sum(k in s for s in seen) >= HOLD}
    if excused is not None:  # held at plain RISE in HOLD pairs, passed by its spread or the divisor
        for k in sorted({k for n in notes for k in n}):
            got = [n[k] for n in notes if k in n]
            if len(got) >= HOLD and k not in rows:
                excused.append({"hook": k, "raw": round(max(g["raw"] for g in got), 4),
                                "divisor": max(g["divisor"] for g in got), "bar": round(max(g["bar"] for g in got), 4)})
    return rows, runs[0][0][1], runs[0][1][1]


def _num(x):
    """x when it is a finite real number (a NaN or inf reads as missing: it must never silence a comparison)."""
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else None


def _ms(v, loaded):
    return _num(v.get("cpu_p95") if loaded else v.get("p95"))


def _loaded(*benches):
    return any((_num(v.get("load")) or 0) > 1 for b in benches for v in b.values() if isinstance(v, dict))


def _basis(v, loaded):
    """The number a rise is judged on: the median CPU time when the bench has it, else the p95 (CPU p95 if loaded)."""
    return _num(v.get("cpu_p50")) or _ms(v, loaded)


def _range(xs):
    xs = [x for x in xs if x and x > 0]
    return (max(xs) - min(xs)) / min(xs) if len(xs) >= 2 else None


def _spread(benches):
    """T-3091: {hook: (max - min) / min of its judged CPU basis across the base's own benches}, capped at SPREAD_CAP: how
    far the same code moves from one bench to the next in this window. Only hooks with two readings. With a cached base
    the benches are the base's from an earlier window, not the branch's own."""
    loaded, out = _loaded(*benches), {}
    for k in set().union(*benches) if benches else ():
        got = _range([_basis(b[k], loaded) for b in benches if isinstance(b.get(k), dict)])
        if got is not None and math.isfinite(got):
            out[k] = min(got, SPREAD_CAP)
    return out


def _wall_spread(benches):
    """T-3091: the same for the wall median, for the quiet bench's wall-wait row only (it never widens the CPU bar)."""
    out = {}
    for k in set().union(*benches) if benches else ():
        got = _range([_num(b[k].get("p50")) for b in benches if isinstance(b.get(k), dict)])
        if got is not None and math.isfinite(got):
            out[k] = min(got, SPREAD_CAP)
    return out


def _machine(base, branch, spread=None):
    """T-3091: the median over hooks of branch/base on the judged basis, when the base ran loaded and at least
    MACHINE_MIN hooks have both numbers: a rise every hook shares is taken as the machine, not a change in one hook.
    It is never below 1.0 and never above 1 + the median of `spread` (what the base itself moved from bench to bench):
    a bigger shared rise is the branch's, however loaded the bench. 1.0 on a quiet base, with too few hooks, or with no
    spread measured (nothing is excused without evidence)."""
    if not _loaded(base):
        return 1.0
    ratios = sorted(r for k, v in branch.items() if isinstance(v, dict) and isinstance(base.get(k), dict)
                    for x1, x0 in [(_basis(v, True), _basis(base[k], True))] if x1 and x0
                    for r in [x1 / x0] if math.isfinite(r))
    moved = sorted(s for s in (spread or {}).values() if _num(s) is not None)
    if len(ratios) < MACHINE_MIN or not moved:
        return 1.0
    mid, mid2 = len(ratios) // 2, len(moved) // 2
    got = ratios[mid] if len(ratios) % 2 else (ratios[mid - 1] + ratios[mid]) / 2
    cap = 1 + (moved[mid2] if len(moved) % 2 else (moved[mid2 - 1] + moved[mid2]) / 2)
    return round(max(1.0, min(got, cap)), 4)


def _slower(base, branch, spread=None, machine=1.0, wall=None, note=None):
    """Hooks whose p95 rose past RISE (and FLOOR_MS) or past the base's budget, on one basis (CPU time if either run
    was loaded). A new fixture takes the base's tightest budget; the branch's own budgets are never read.
    T-3091: a median rise must also pass that hook's CPU `spread` (its movement across the base's own benches) and is
    judged after dividing the branch's median by `machine` (see _machine); the quiet bench's wall-wait row uses the
    `wall` spread; the budget, tail and loaded-wall rows read raw numbers. `note`, when given, gets {hook: {raw, divisor,
    bar, held}} for every hook whose raw rise passes plain RISE, so the caller can say who an allowance excused."""
    machine = machine if _num(machine) and machine > 0 else 1.0
    loaded = _loaded(base, branch)
    tight = min((v["budget"] for v in base.values() if isinstance(v.get("budget"), (int, float))), default=None)
    rows = {}
    for k, v in branch.items():
        bk = base.get(k) or {}
        p1, p0 = _ms(v, loaded), _ms(bk, loaded)
        tag = "CPU p95" if loaded else "p95"
        # T-3131: a rise is judged on the median CPU time when both benches have it (the p95 of 10 runs is the slowest
        # run: +78% between identical trees); the budget stays a p95 budget, and a tail-only rise has its own loose bar
        both = all(isinstance(x.get("cpu_p50"), (int, float)) and not isinstance(x.get("cpu_p50"), bool) for x in (v, bk))
        b1, b0 = (v["cpu_p50"], bk["cpu_p50"]) if both else (p1, p0)
        budget = bk.get("budget", tight)
        if b1 is None:
            continue
        bar = 1 + RISE + (spread or {}).get(k, 0.0)  # T-3091: past RISE and this hook's own CPU spread
        wbar = 1 + RISE + (wall or {}).get(k, 0.0)
        raw1 = b1
        b1 = b1 / machine
        over = isinstance(budget, (int, float)) and p1 is not None and p1 > budget and not (p0 is not None and p0 > budget)
        rise = b0 is not None and b0 > 0 and b1 > b0 * bar and b1 - b0 >= FLOOR_MS
        if note is not None and b0 is not None and b0 > 0 and raw1 > b0 * (1 + RISE) and raw1 - b0 >= FLOOR_MS:
            note[k] = {"hook": k, "raw": raw1 / b0, "divisor": machine, "bar": bar, "held": bool(rise)}
        tail = both and p0 and p1 is not None and p1 > p0 * (1 + TAIL_RISE) and p1 - p0 >= TAIL_FLOOR_MS
        q = "p50" if bk.get("p50") and v.get("p50") else "p95"  # T-2605: load spikes inflate p95
        w1, w0 = v.get(q), bk.get(q)
        walls = isinstance(w0, (int, float)) and isinstance(w1, (int, float)) and w0 > 0
        # CPU time misses a hook that sleeps or waits on I/O: loaded, a doubling past 100 ms of wall isn't load noise;
        # quiet (T-3131 review), the wall median rising past RISE and FLOOR_MS is a wait
        waits = walls and ((loaded and w1 >= w0 * (1 + WALL_RISE) and w1 - w0 >= WALL_FLOOR_MS) or
                           (not loaded and both and q == "p50" and w1 > w0 * wbar and w1 - w0 >= FLOOR_MS))
        if over:
            rows[k] = f"hook {k} {tag} {p0} -> {p1} ms (past its {budget} ms budget)"
        elif rise:
            rows[k] = (f"hook {k} {'median CPU' if both else tag} {b0} -> {raw1} ms "
                       f"(+{(raw1 - b0) * 100 / b0:.0f}% raw, bar +{(bar - 1) * 100:.0f}%, machine x{machine})")
        elif waits:
            rows[k] = f"hook {k} {q} {w0} -> {w1} ms wall (+{(w1 - w0) * 100 / w0:.0f}%; its CPU time didn't rise: it waits)"
        elif tail:
            rows[k] = f"hook {k} {tag} {p0} -> {p1} ms (+{(p1 - p0) * 100 / p0:.0f}%: a slowdown in the tail alone)"
    return rows


def _footprint(plugin, sizes):
    from sampo import doctor
    return dict(doctor.footprint(c.rules_path(plugin), plugin),
                **doctor.measured(None, sizes))


def _verbs(plugin):
    """T-2363: the fm verbs a tree's fmcli registers (its add("name", …) lines), as fmgenesis._lean counts them."""
    from sampo import verbs  # T-10731: and the verbs its lib/sampo/verbs/ files declare, read with ast
    own = set(verbs.names(plugin))
    for rel in (("lib", "sampo", "cli.py"), ("lib", "fmcli.py")):  # T-2748: a tree from before the move has fmcli.py
        try:
            with open(os.path.join(plugin, *rel), encoding="utf-8", errors="replace") as f:
                return sorted(own | set(re.findall(r'(?<![.\w])add\("([a-z][\w-]*)"', f.read())))
        except OSError:
            continue
    return sorted(own)


def _hook_modules(plugin):
    """T-3139: {fixture: [plugin files that hook's process imported]} from the base's bench over this tree's hooks."""
    with tempfile.TemporaryDirectory(prefix="fm-gate-state-", ignore_cleanup_errors=True) as state:
        r = subprocess.run([sys.executable, "-I", os.path.join(plugin, "tests", "bench_hooks.py"), "--modules"],
                           cwd=plugin, capture_output=True, text=True, timeout=600, env=_bench_env(state))
    got = json.loads(r.stdout or "null")
    if not isinstance(got, dict):
        raise RuntimeError(f"hook modules: {r.stderr.strip()[-160:]}")
    return {k: sorted(v) for k, v in got.items() if isinstance(v, list) and v and all(isinstance(x, str) for x in v)}


def _changed(main, a, b):
    r = _git(main, "diff", "--name-only", "--no-renames", "-z", a, b, "--", "plugin", "CHANGELOG.md")
    if r.returncode:
        raise RuntimeError(f"git diff {a[:12]} {b[:12]}")
    return [f.decode("utf-8", "replace") for f in r.stdout.split(b"\0") if f]


def needs_timing(files, hmap):
    """T-3139: whether the hook timing bench must run for these changed files. Yes for an empty map (unknown), a hook
    entry, hooks.json, a lib module some hook process imported, and any file a hook might read as data; a page script
    under plugin/web or a lib module no hook imported can't slow a hook."""
    mapped = {f for v in hmap.values() for f in v}
    if not mapped:
        return True
    for f in files:
        if not _benched(f) or f.startswith("plugin/web/"):
            continue
        # only plugin/lib/sampo/ is imported absolutely; a top-level lib/*.py can shadow the stdlib (lib/ leads sys.path)
        if f.startswith("plugin/lib/sampo/") and f.endswith(".py") and f not in mapped:
            continue
        return True
    return False


def _refresh(files, hmap):
    """T-3139: whether the cached map is stale: a timing-relevant file changed, or the bench that builds it did.
    CHANGELOG.md is a timing input (SessionStart shows it) but no hook imports it."""
    return any(f.startswith("plugin/tests/fixtures/") or f == "plugin/tests/bench_hooks.py" for f in files) or \
        needs_timing([f for f in files if f != "CHANGELOG.md"], hmap)


def _write_nofollow(state_path, body):
    """T-7047 review (f-90c1a862): the tmp file is opened O_NOFOLLOW, so a symlink planted at its predictable name is never
    followed (the write refuses it, as _save does). Written then renamed into place; raises OSError, after its tmp is gone.
    `state_path` is the project's hook-modules.json under its state folder (p.dir)."""
    tmp = f"{state_path}.{os.getpid()}.{threading.get_ident()}.tmp"  # T-6031: concurrent holds each write their own
    try:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(body, f)
        os.replace(tmp, state_path)
    except OSError:
        with contextlib.suppress(OSError):
            os.unlink(tmp)  # removes a planted link itself, never its target
        raise


def hook_map(p, main, head, base):
    """T-3139: {fixture: [files]}, the union over runs of what each hook process imported, in the project's
    hook-modules.json keyed by the base commit it was last true for. Kept when the commits between touched no hook entry,
    hooks.json or mapped module; otherwise the base is run again and merged in. {} (time as today) when it can't run."""
    path = os.path.join(p.dir, "hook-modules.json")
    try:
        with open(path, encoding="utf-8") as f:
            prev = json.load(f)
        old = {k: v for k, v in prev["map"].items() if isinstance(v, list)}
        if old and prev["sha"] == head:
            return old
        if old and not _refresh(_changed(main, prev["sha"], head), old):
            got = old
        else:
            got = None
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError):
        old, got = {}, None
    if got is None:
        try:
            fresh = _hook_modules(base)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError):
            return {}
        got = {k: sorted(set(old.get(k, [])) | set(fresh.get(k, []))) for k in set(old) | set(fresh)}
    try:
        _write_nofollow(path, {"sha": head, "map": got})
    except OSError:
        pass  # the map is a cache: the next hold rebuilds it
    return got


def cached_hook_map(p, main, base):
    """T-5935: the saved hook map when it is still true at `base` (its commit is `base`, or nothing between them touched a
    hook entry, hooks.json, a mapped module or the bench), else None: a live train's front gate reads it without a bench
    run (hook_map re-runs the base's hooks to refresh a stale one) and times the hooks whenever it is None."""
    try:
        with open(os.path.join(p.dir, "hook-modules.json"), encoding="utf-8") as f:
            prev = json.load(f)
        old = {k: v for k, v in prev["map"].items() if isinstance(v, list)}
        if old and (prev["sha"] == base or not _refresh(_changed(main, prev["sha"], base), old)):
            return old
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError, subprocess.SubprocessError):
        pass
    return None


QUALITY_ROWS = ("footprint ", "verbs ", "hook ")  # T-3219: rows the standing yes may pass (never "guard…")


def approved(p, b, sha, *, main=None, head=""):
    """The user's yes to `fm ask ID core` on this task, given after its last self-change refusal of this commit. T-4805: per
    commit, so one yes covers every commit refused before it (the push hold can refuse several at once); a commit refused
    again after the yes needs another. T-5378: under a state override no ledger there is the user's: nothing is approved.
    T-15175: a core yes taken back (--disallow core) covers no commit any more."""
    if c.consent_overridden() or not c.ledger_readable(p):
        return False
    refused, covered = None, False
    for e in c.ledger_events(p, ("self_change_refused", "approval_granted", "grant_withdrawn"), since=str(b.meta.get("created") or "")):
        if e.get("task") != b.id:
            continue
        if e.get("event") == "self_change_refused":
            data = e.get("data") or {}
            if data.get("sha") == sha:
                refused, covered = data, False
        elif refused and "core" in ((e.get("data") or {}).get("allow") or []):
            covered = e.get("event") == "approval_granted"
    if not covered or main is None:  # without a checkout this is only the historical ledger query
        return covered
    # T-3649. A gate always supplies the checkout. Reconstruct only when a yes could actually apply.
    if not head or refused.get("base") != head or not refused.get("tree"):
        return False
    return refused["tree"] == _tree_id(main, _landed(main, head, sha, allow_tip=False))


def _judged(f):
    return f.startswith(("plugin/lib/", "plugin/hooks/", "plugin/bin/")) or f in (
        "plugin/settings.json", "plugin/.claude-plugin/plugin.json")


def _benched(f):  # what a hook can run or read: any plugin file but tests and prose, and the changelog SessionStart shows
    return (f.startswith("plugin/") and not f.startswith("plugin/tests/") and not f.endswith(".md")) or f == "CHANGELOG.md"


KEY_MODULES = ("selfgate", "doctor", "replay", "verbs", "breaker", "bench")  # T-6031: the modules whose code decides a verdict (hashed by content); T-10731: verbs reads the verb names of the `verbs` row; T-10825 review: breaker's replay deadline cuts a chunk into ReplayTimeout, a refusal; T-10446: bench.split_of picks the holdout rows the score row reads
# T-6031: the sampo modules the gate (or doctor's footprint) imports that are NOT in the key, and why; a test reads this
# file's and doctor's imports and fails when one is in neither list, so a new input is a decision, not an omission
KEY_EXEMPT = {
    "core": "git, ledger and text plumbing: it moves and prints what the judge reads, it doesn't decide a row",
    "serve": "doctor's own command pages; the footprint rules don't call it",
    "setup": "doctor's own install checks; the footprint rules don't call it",
    "flake_forecast": "doctor's own report; the footprint rules don't call it",
    "py": "doctor's interpreter probe; the footprint rules don't call it",
    "skillfollow": "a skill's follow-up score, read by cost's and doctor's unused-skill reports; no row's pass depends on it",
}
# What else decides a verdict is the sha's own and so is in no key: the base's harness (replay.py, bench_hooks.py and its
# payloads), the guard cases and the trees are read from the commit and its parent. The recent-command corpus
# (selfgate._corpus) and the machine's load vary by the minute and are not inputs a pass is held to.


def _module_bytes(name):
    """The source bytes of sampo.<name>, or None when it can't be read."""
    import importlib
    try:
        with open(importlib.import_module(f"sampo.{name}").__file__, "rb") as f:
            return f.read()
    except (OSError, TypeError, ImportError):
        return None


def gate_key():
    """T-6031: what a recorded pass is true for besides the commit's sha (its parent, and so the base it was judged against,
    are the sha's own): the content of each KEY_MODULES module and the bench's settings. A change to any makes an earlier
    pass unproven, and the commit is judged again. An unreadable module gives a key no other call shares: nothing is skipped."""
    h = hashlib.sha256(json.dumps([RUNS, PAIRS, HOLD, RISE, FLOOR_MS, CORPUS, list(KEY_MODULES)]).encode())
    for name in KEY_MODULES:
        got = _module_bytes(name)
        h.update(name.encode() + b"\0" + (hashlib.sha256(got).digest() if got is not None else os.urandom(8)))
    return h.hexdigest()


def _pass_body(rec):
    """What a self_change_passed record's MAC covers: its commit, key, task, project and time."""
    d = rec.get("data") if isinstance(rec.get("data"), dict) else {}
    return {"sha": d.get("sha"), "key": d.get("key"), "task": rec.get("task"), "project": rec.get("project"),
            "ts": rec.get("ts")}


def _log_pass(p, b, sha, via=""):
    """T-6031: the push hold's memo of a pass. via names what passed it: "" the gate itself, ":yes" the user's yes to this
    commit's refusal, ":standing" the standing core yes over quality rows (read again as the standing yes now stands), ":yes:standing"
    both, one over the commit and one over its range: it counts while both stand.
    Signed (the same account key as the cache and prompt events, c.prompt_sealer's way): a line an agent appends to the
    ledger carries no valid MAC and is not read, so the memo is no weaker than the lane_landed record it sits beside; with
    no usable key the line is unmarked and the hold judges the commit again."""
    secret = _secret()
    c.log_event(p, "self_change_passed", task=b.id, data={"sha": sha, "key": gate_key() + via},
                seal=(lambda rec: _mac(secret, _pass_body(rec))) if secret else None)


def passed(p, shas, since=""):
    """T-6031: of shas, the ones with a signed self_change_passed record, at or after `since`, under today's gate_key: the
    gate's own pass, a yes's, or the standing yes's while that still stands (revoked, the commit is judged again).
    T-5378: under a state override no pass is read: a session that moves the state folder holds its own key and ledger,
    so a pass it signed there is its own, as approved() reads no approval there.
    T-15175: a yes's pass counts only while that task's core yes stands. Taken back (grant_withdrawn), its earlier records go,
    and one a running hold writes after that counts for nothing until a new yes. With a ledger file unread nothing passes."""
    secret, key, want = _secret(), gate_key(), set(shas)
    if secret is None or not want or c.consent_overridden() or not c.ledger_readable(p):
        return set()
    ok = {key, key + ":yes"} | ({key + ":standing", key + ":yes:standing"} if (c.read_meta(p).get("standing") or {}).get("core") else set())
    out, by_yes, ended = set(), {}, set()  # by_yes: task -> the shas its yes passed; ended: the tasks whose core yes was taken back
    for e in c.ledger_events(p, ("self_change_passed", "approval_granted", "grant_withdrawn"), since=since):
        d, task = e.get("data") if isinstance(e.get("data"), dict) else {}, str(e.get("task"))
        if e.get("event") != "self_change_passed":
            if "core" in (d.get("allow") or []):
                if e["event"] == "grant_withdrawn":
                    by_yes.pop(task, None)
                    ended.add(task)
                else:
                    ended.discard(task)
            continue
        mac = d.get("mac")
        if d.get("sha") in want and d.get("key") in ok and isinstance(mac, str) and hmac.compare_digest(
                mac, _mac(secret, _pass_body(e))):
            if not d["key"].startswith(key + ":yes"):
                out.add(d["sha"])
            elif task not in ended:
                by_yes.setdefault(task, set()).add(d["sha"])
    return out.union(*by_yes.values())


def timing_due(p, main, base, files):
    """T-5935, T-6048: (whether the hooks need a timing bench for a change of `files` against `base`, the benched files among
    them): none when no changed file is one a hook can run or read (_benched: docs, tests, notes), or when the saved hook
    map says no changed file is one a hook process loaded; a missing or stale map times as before. One rule for a live
    train's merged batch (train._live_timing) and the push hold's direct-commit range (release._judge)."""
    benched = [f for f in files if _benched(f)]
    hmap = cached_hook_map(p, main, base) if benched else None
    due = bool(benched) and not (hmap and not needs_timing(files, hmap))
    return due or _pipeline_due(files), benched  # T-9047: gate() times the pipeline alone then


HOLD_DIR = "selfgate-holds"  # T-10487: one signed file per (lane tip, hold_basis) hold that passed, under the state folder
_SHA = re.compile(r"[0-9a-f]{40,64}")
_HOLD_FILE = re.compile(r"[0-9a-f]{40,64}-[0-9a-f]{40,64}\.json(\.\d+\.\d+\.tmp)?")  # the only names the prune may remove
_FOOTPRINT_PAGE = re.compile(r"plugin/(skills/[^/]+/SKILL|agents/[^/]+|commands/[^/]+|rules/[^/]+)\.md")  # doctor.footprint reads
_BASIS, _BASIS_LOCK = {}, threading.Lock()  # (main, head) -> digest: holds run in threads (train._holds)
_BASIS_READING = {}  # (main, head) -> Event while one thread lists that commit


def _read_by_hold(f):
    """T-10723: whether the hold reads base file `f` (repo-relative): what a hook can run or read (_benched, a plugin/web
    page aside: no hook loads one, as needs_timing knows), the pages the footprint counts, the guard cases and the
    harness. Tests, notes and docs outside those are read by no hold. A superset only misses; it never serves a stale pass."""
    return (_benched(f) and not f.startswith("plugin/web/")) or bool(_FOOTPRINT_PAGE.fullmatch(f)) or f in SEALED or f in [
        f"plugin/{h}" for h in HARNESS]


def hold_basis(main, head):
    """T-10723: the digest of what a hold reads of trunk's commit `head`: the sha256 of the sorted `ls-tree -r` lines (mode,
    blob id, path) of _read_by_hold's files. A trunk move outside that set leaves it as it was, so a verdict kept under it
    is reused; a move inside it changes it, and the lane's hold runs again. One git call per (main, head), kept (a commit's
    tree never changes). '' when git can't list the commit: no verdict is then kept under it or read from it."""
    if not _SHA.fullmatch(head or ""):  # a ref or an option never reaches git
        return ""
    key = (main, head)
    with _BASIS_LOCK:
        if key in _BASIS:
            return _BASIS[key]
        waiting = _BASIS_READING.get(key)
        if waiting is None:
            _BASIS_READING[key] = threading.Event()
    if waiting is not None:
        if not waiting.wait(180):  # same limit as _git. An abandoned read can never supply a verdict.
            return ""
        with _BASIS_LOCK:
            return _BASIS.get(key, "")  # a failed read gives no reuse to any waiter
    try:
        return _read_hold_basis(main, head, key)
    finally:
        with _BASIS_LOCK:
            _BASIS_READING.pop(key).set()


def _read_hold_basis(main, head, key):
    """The sole reader for this (main, head). Other commits can still be read concurrently."""
    try:
        ls = _git(main, "ls-tree", "-r", "-z", "--full-tree", head, "--", "plugin", "CHANGELOG.md")
    except (OSError, subprocess.SubprocessError):
        return ""
    if ls.returncode:
        return ""
    lines = []
    for rec in filter(None, ls.stdout.split(b"\0")):
        _, _, path = rec.partition(b"\t")
        if _read_by_hold(path.decode("utf-8", "surrogateescape")):
            lines.append(rec)
    digest = hashlib.sha256(b"\0".join(sorted(lines))).hexdigest()
    with _BASIS_LOCK:
        if len(_BASIS) > 256:
            _BASIS.clear()
        _BASIS[key] = digest
    return digest


def _hold_path(p, sha, basis):
    """The file a clean verdict for lane tip `sha` judged on trunk reading `basis` (hold_basis) is kept in, or None for a
    name that is no full commit id or digest (a ref, a path or an unreadable digest never reaches the filesystem)."""
    if not (_SHA.fullmatch(sha or "") and _SHA.fullmatch(basis or "")):
        return None
    return os.path.join(p.dir, HOLD_DIR, f"{sha}-{basis}.json")


def _hold_body(sha, basis, timing, files, at):
    """What a kept verdict is true for besides its tip and the trunk files it read (basis): the gate's code and settings
    (gate_key), the changed-file list the gate judged, whether the hook timing ran, and this host and account (the bench is
    this machine's)."""
    return {"sha": sha, "base": basis, "key": gate_key(), "timing": bool(timing), "host": _host_tag(), "at": at,
            "files": hashlib.sha256(json.dumps(sorted(files)).encode()).hexdigest()}


def hold_cached(p, sha, basis, timing, files):
    """T-10487, T-10723: whether a signed, unexpired clean verdict for lane tip `sha` under `basis` (hold_basis: the digest
    of what trunk holds that the hold reads) is kept, from a gate that ran the same files under today's gate_key on this
    host (a verdict with the timing bench serves a timing-off ask, never the reverse). Only a pass is kept: a refusal is
    judged again, so its ledger row and the yes it waits for stay the gate's own. Unreadable, forged, expired or another
    key's: False, and the gate runs."""
    path, secret = _hold_path(p, sha, basis), _secret()
    if path is None or secret is None or c.consent_overridden():
        return False
    try:
        with open(path, encoding="utf-8") as f:
            got = json.load(f)
        mac = got.pop("mac", None)
        if not isinstance(mac, str) or not hmac.compare_digest(mac, _mac(secret, got)):
            return False
        if not (0 <= time.time() - got["at"] < CACHE_S) or (timing and not got["timing"]):
            return False
        return got == _hold_body(sha, basis, got["timing"], files, got["at"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False


def _hold_store(p, sha, basis, timing, files):
    """T-10487: keep a clean verdict (hold_cached reads it). One file per tip and digest, written through a temp file of its
    own, so concurrent holds never share a write; verdict files (and their temp files) past a day old are removed, and
    no other name. The folder is opened without following a link and must be the account's own real directory, and every
    write, rename and removal goes through that open handle: a symlinked `selfgate-holds` (or one swapped in meanwhile)
    is refused and nothing outside it is written or pruned."""
    state_path, secret = _hold_path(p, sha, basis), _secret()  # under p.dir, the project's state folder
    if state_path is None or secret is None:
        return
    body = _hold_body(sha, basis, timing, files, time.time())
    folder, name = os.path.dirname(state_path), os.path.basename(state_path)
    tmp = f"{name}.{os.getpid()}.{threading.get_ident()}.tmp"
    dfd = None
    try:
        os.makedirs(os.path.dirname(folder), mode=0o700, exist_ok=True)
        with contextlib.suppress(FileExistsError):
            os.mkdir(folder, 0o700)
        dfd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)  # a link: ELOOP, an OSError
        st = os.fstat(dfd)
        if st.st_uid != os.geteuid() or st.st_mode & 0o022:
            raise OSError(f"{folder} is not the account's own private folder")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600, dir_fd=dfd)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(dict(body, mac=_mac(secret, body)), f)
        os.replace(tmp, name, src_dir_fd=dfd, dst_dir_fd=dfd)
        for entry in os.listdir(dfd):
            if _HOLD_FILE.fullmatch(entry) and time.time() - os.stat(entry, dir_fd=dfd, follow_symlinks=False).st_mtime > CACHE_S:
                with contextlib.suppress(OSError):
                    os.unlink(entry, dir_fd=dfd)
    except OSError:
        if dfd is not None:
            with contextlib.suppress(OSError):
                os.unlink(tmp, dir_fd=dfd)
    finally:
        if dfd is not None:
            os.close(dfd)


REFUSAL_DIR = "selfgate-refusals"  # T-10413: one signed file per refused (commit, trunk, gate key, timing, files), under the state folder
_REFUSAL_FILE = re.compile(r"\.?[0-9a-f]{64}\.json(\.\d+\.\d+\.tmp)?")  # the only names the refusal prune may remove
COULDNT = "the self-change gate couldn't run"  # a row that says the gate itself failed: never remembered, never passed
NONDESTRUCTIVE_FP = ("remote",)  # T-10413: the guard categories a labelled false positive may pass: an allowlist, so an unknown or misspelled one fails closed


def _refusal_name(sha, base, key, timing, files):
    """T-10413: the memo's file name: what a refusal is true for (the commit, the trunk it was judged on, the gate key, timing
    and the files), hashed so no commit or path text names a file."""
    return hashlib.sha256(json.dumps([sha, base, key, bool(timing), sorted(files)]).encode()).hexdigest() + ".json"


def _refusal_store(p, name, body):
    """T-10413: writes a refusal's memo, signed with the account key, through a temp file of its own (O_EXCL, no follow). No
    key, a folder the account doesn't own or a link where the folder should be: nothing is written and the next hold judges
    the commit again."""
    secret = _secret()
    folder = os.path.join(p.dir, REFUSAL_DIR)
    if secret is None or os.path.islink(folder):
        return
    tmp = os.path.join(folder, f".{name}.{os.getpid()}.{threading.get_ident()}.tmp")
    try:
        os.makedirs(folder, mode=0o700, exist_ok=True)
        st = os.stat(folder, follow_symlinks=False)
        if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.geteuid() or st.st_mode & 0o022:
            raise OSError(f"{folder} is not the account's own private folder")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(dict(body, mac=_mac(secret, body)), f)
        os.replace(tmp, os.path.join(folder, name))
        for entry in os.listdir(folder):  # memos and temp files past a day old go, as the hold folder's do
            path = os.path.join(folder, entry)
            if _REFUSAL_FILE.fullmatch(entry) and time.time() - os.lstat(path).st_mtime > CACHE_S:
                with contextlib.suppress(OSError):
                    os.unlink(path)
    except OSError:
        with contextlib.suppress(OSError):
            os.unlink(tmp)


def _refusal_read(p, name, expect):
    """T-10413: the rows and guard lines a signed memo holds, when it is this commit's, trunk's, gate key's, timing's and
    files' and its MAC checks out, and it is a day old at most (CACHE_S, as a clean verdict's); None when there is no
    memo, it is unsigned or forged, stale, not a regular file (a FIFO is never opened for read), or it is for other values."""
    secret = _secret()
    if secret is None:
        return None
    try:
        fd = os.open(os.path.join(p.dir, REFUSAL_DIR, name), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, encoding="utf-8") as f:
            st = os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode) or time.time() - st.st_mtime > CACHE_S:
                return None
            got = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(got, dict) or not isinstance(got.get("mac"), str) or not got["mac"].isascii():  # compare_digest takes ASCII
        return None
    mac = got.pop("mac")
    if not hmac.compare_digest(mac, _mac(secret, got)) or any(got.get(k) != v for k, v in expect.items()):
        return None
    rows, guard = got.get("rows"), got.get("guard")
    if not isinstance(rows, list) or not rows or not all(isinstance(r, str) for r in rows) or not isinstance(guard, list):
        return None
    return {"rows": rows, "guard": guard, "tree": got.get("tree", "")}


def _labelled_fp(main, base):
    """T-10413: {(cmd, cwd): id} of the guard cases the trunk (base) labels a false positive: should allow, and a category in
    NONDESTRUCTIVE_FP. Read from base, never the commit judged: a lane can't label its own loosening (the review's bypass).
    A label with no category, or one outside the allowlist, backs nothing."""
    out = {}
    for f in CASES:
        r = _git(main, "show", f"{base}:{f}", text=True)
        for ln in (r.stdout if r.returncode == 0 else "").splitlines():
            try:
                k = json.loads(ln)
            except ValueError:
                continue
            if not (isinstance(k, dict) and isinstance(k.get("cmd"), str) and k.get("label") == "false-positive"
                    and k.get("should") == "allow"):
                continue
            cat = k.get("category")
            if isinstance(cat, str) and cat in NONDESTRUCTIVE_FP:
                out[(k["cmd"], str(k.get("cwd") or ""))] = str(k.get("id") or "")
    return out


def _standing_ok(main, base, out, guard):
    """T-10413: whether the standing core yes may pass every row of a hold: a quality row (T-3219), or a loosening (a row where
    the branch allows what the base blocked) of a command the trunk labels a non-destructive false positive. Any other row holds it."""
    rest = [r for r in out if not r.startswith(QUALITY_ROWS)]
    if not rest:
        return True
    fp = _labelled_fp(main, base) if base else {}
    by_row = {}  # a row's text omits the cwd and cuts the command: several entries can share one, and each must pass
    for e in guard:
        by_row.setdefault(e["row"], []).append(e)

    def ok(r):
        es = by_row.get(r)
        return bool(es) and all(e.get("loosen") and (e["cmd"], e["cwd"]) in fp for e in es)
    return all(ok(r) for r in rest)


def _settle(p, b, main, sha, base, out, guard, record, passes, memo, hold, tree):
    """T-3219, T-6031, T-10487, T-10413: the verdict of a commit's judged or remembered refusal. The standing core yes passes
    it when _standing_ok says so (labels read from base, the trunk judged against); else a refusal is logged (memo: it was
    read back, not judged), or the gate's pass or clean hold is kept. hold is (basis, timing, files) for a clean verdict the
    lane train reuses, or None."""
    if out and _standing_ok(main, base, out, guard) and "core" in c.consent_standing(c.read_meta(p)):
        c.log_event(p, "self_change_standing_pass", task=b.id, data={"sha": sha, "rows": out[:20]})
        if record and sha:  # T-6031: kept only while that standing yes stands (passed() checks), so revoking it re-judges
            _log_pass(p, b, sha, ":standing")
        elif passes is not None and sha:
            passes[sha] = ":standing"
        return []
    if out:
        data = {"sha": sha, "base": base, "tree": tree, "rows": out[:20]}
        if memo:
            data["memo"] = True
        c.log_event(p, "self_change_refused", task=b.id, data=data)
    elif record and sha:  # T-6031: the gate's own pass: the hold skips this commit next time
        _log_pass(p, b, sha)
    elif hold:
        _hold_store(p, sha, *hold)
    elif passes is not None and sha:
        passes[sha] = ""
    return out


PIPELINE_FILES = tuple(f"plugin/lib/sampo/{m}.py" for m in ("lanes", "train", "serve", "lanepilot", "fastmerge", "handclose"))
PIPELINE_BENCH = "tests/bench_pipeline.py"
PIPELINE_RUNS = 3  # fixture runs per tree per pair, their median taken: a pair took 63 to 142 s (2026-12-22, load 26 to 39)
PIPELINE_RISE = 0.25  # T-9047: a stage's CPU seconds over the base's by more than this, in both pairs, refuse
PIPELINE_FLOOR_S = 0.15  # and by at least this much: under it a rise is jitter whatever its share (a brief is 0.7 s, so its share decides)
PIPELINE_WALL_S = 420  # one tree's fixture runs; past it there is no verdict
PAST_WALL = "it ran past the wall"


def _pipeline_due(files):
    return any(f in PIPELINE_FILES for f in files)


@contextlib.contextmanager
def _same_fixture(base, new, under=None, tests=None):
    """Copies of both plugin trees for the pipeline's timing alone, both with the base's whole tests folder: the bench times
    test_lane_land.LandCase and all it imports, and a branch that makes that work lighter would hide its own slowdown.
    `tests`: the tree whose tests folder both get instead, for a branch that does not run on the base's. The bench is the
    base's always. Both are copied, so neither run finds bytecode the other lacks. Yields (the base's, the branch's), gone
    afterwards."""
    with tempfile.TemporaryDirectory(prefix="fm-gate-fixture-", dir=under, ignore_cleanup_errors=True) as dest:
        for name, tree in (("base", base), ("branch", new)):
            def skip(folder, names, top=tree):
                return {n for n in names if n == "__pycache__" or (n == "tests" and folder == top)}
            shutil.copytree(tree, os.path.join(dest, f"tree-{name}", "plugin"), ignore=skip)
            shutil.copytree(os.path.join(tests or base, "tests"), os.path.join(dest, f"tree-{name}", "plugin", "tests"),
                            ignore=shutil.ignore_patterns("__pycache__"))
            with contextlib.suppress(FileNotFoundError):  # a base with no bench gives no figures: nothing is judged
                shutil.copyfile(os.path.join(base, PIPELINE_BENCH), os.path.join(dest, f"tree-{name}", "plugin", PIPELINE_BENCH))
        yield os.path.join(dest, "tree-base", "plugin"), os.path.join(dest, "tree-branch", "plugin")


def _pipeline_run(tree):
    """The pipeline's fixture runs with `tree`'s own code: {stage: median CPU seconds}, else why there are none, as text (one
    failed, they ran past the wall, or the tree has no bench that counts CPU). CPU, not the clock: load slows the clock,
    not the work."""
    bench = os.path.join(tree, PIPELINE_BENCH)
    if not os.path.isfile(bench):
        return "the tree has no " + PIPELINE_BENCH
    # beside the timed copies, and the fixture's own files in it: on a full /tmp a branch would have no figures for no fault
    with tempfile.TemporaryDirectory(prefix="fm-gate-pipe-", dir=os.path.dirname(tree), ignore_cleanup_errors=True) as state:
        argv, env = _at_merge_weight([sys.executable, "-I", bench, "--runs", str(PIPELINE_RUNS), "--cpu"],
                                     dict(_bench_env(state), TMPDIR=state))
        try:
            r = subprocess.run(argv, cwd=tree, capture_output=True, text=True, timeout=PIPELINE_WALL_S, env=env)
            got, why = (json.loads(r.stdout)["bench"], "") if r.returncode == 0 else (None, r.stderr)
        except subprocess.TimeoutExpired:
            return f"{PAST_WALL} of {PIPELINE_WALL_S} s"
        except (OSError, ValueError, KeyError, TypeError) as e:
            return f"{type(e).__name__}: {c.fit(' '.join(c.plain(c.redact(str(e))).split()), 200)}"
    if isinstance(got, dict) and got and all(type(v) in (int, float) and v > 0 for v in got.values()):
        return got
    said = " ".join(c.plain(c.redact(why)).split())  # the end of a traceback names the failure
    return f"exit {r.returncode}: {'… ' if len(said) > 300 else ''}{said[-300:]}" if why else f"its figures are {c.fit(str(got), 200)}"


def pipeline_rows(base, new, files, run=_pipeline_run, note=lambda **data: None, own=None, say=lambda line: None):
    """T-9047: ["pipeline STAGE ..."] for each stage of the lane pipeline (brief, land, merged) that the branch makes slower
    than the base on the same fixture lanes. Both trees run side by side, so there is no stored record that one lucky run
    could tighten for good (T-9172), and a rise must show in two pairs. [] when no pipeline file changed. A base
    with no figures (its bench counts no CPU yet, or the machine is too slow) leaves nothing to compare: nothing is refused.
    Figures from the base and none from the branch, after one more try, refuse with the reason: a branch that breaks the
    fixture lanes or runs past the wall is no faster. `own()` (given): a context with the same two trees on the branch's
    fixture. A branch that fails twice on the base's (a changed function the fixture calls), but not by the wall, is
    compared there with trunk's own code on it, by the same rule: a lighter fixture helps both alike. Only when trunk's code
    can't run on it is nothing left to compare: it passes, and a line says so. `note(**data)` writes each of these to the
    ledger, `say(line)` tells the land. The second pair runs only when a stage was over in the first."""
    if not _pipeline_due(files):
        return []
    with _bench_turn():
        return _pipeline_pairs(base, new, run, note, own, say)


def _pipeline_pairs(base, new, run, note, own, say):
    import concurrent.futures  # only here: the prompt hook imports this module for its signing helpers

    def timed(base, new, fixture, again=False):
        """(trunk's figures or why none, the branch's likewise, the refusal rows) on one fixture. `again`: trunk's code
        gets a second try too, and a stage over in the first pair stays over when trunk's gives no figures in the second."""
        slow, seen, kept = None, {}, None
        for _ in range(2):
            with concurrent.futures.ThreadPoolExecutor(2) as pool:
                a, z = pool.map(run, (base, new))
            if again and not isinstance(a, dict) and not isinstance(a := run(base), dict) and kept:
                a, z = kept
                break
            if not isinstance(z, dict) and (again or isinstance(a, dict)):
                z = run(new)
            if not (isinstance(a, dict) and isinstance(z, dict)):
                return a, z, []
            kept = a, z
            up = {k for k in a if k in z and z[k] - a[k] >= PIPELINE_FLOOR_S and z[k] > a[k] * (1 + PIPELINE_RISE)}
            seen.update({k: (a[k], z[k]) for k in up})
            slow = up if slow is None else slow & up
            if not slow:
                break
        return a, z, [f"pipeline {k} {seen[k][0]:.1f} -> {seen[k][1]:.1f} CPU s on {fixture} fixture lanes "
                      f"(+{(seen[k][1] / seen[k][0] - 1) * 100:.0f}%, in each pair of runs)" for k in sorted(slow)]

    a, z, rows = timed(base, new, "trunk's")
    if not isinstance(a, dict):
        print(f"self-change gate: trunk's own pipeline fixture run gave no figures ({a}), so the speed was not judged", file=sys.stderr)
        note(judged=False, why="no figures from the base", said=a)
        return []
    if isinstance(z, dict):
        return rows
    figures, said = a, f"on trunk's fixture: {z}"
    if own and not str(z).startswith(PAST_WALL):
        misfit = z
        with own() as pair:
            a, z, rows = timed(*pair, "the branch's own", again=True)
        if isinstance(z, dict) and isinstance(a, dict):
            note(judged=True, why="the branch runs on its own fixture only", base=a, branch=z, said=misfit)
            return rows
        if isinstance(z, dict):
            note(judged=False, why="each runs on its own fixture only", branch=z, said=f"{misfit}; trunk's code on the branch's: {a}")
            say("the lane pipeline's speed was not compared: the branch's code doesn't run on trunk's fixture lanes "
                f"({c.fit(str(misfit), 160)}), nor trunk's code on the branch's ({c.fit(str(a), 160)})")
            return []
        said += f"; on its own fixture: {z}"
    note(judged=True, why="no figures from the branch", base=figures, said=said)
    return [f"pipeline: trunk's code runs the fixture lanes ({', '.join(f'{k} {v:.1f}' for k, v in sorted(figures.items()))} "
            f"CPU s), the branch's gave no figures ({said})"]


def applies(main, files):
    """The cheap scope check shared by the read-only plan and the replay."""
    return os.path.isfile(os.path.join(main, "plugin", "lib", "fmguard.py")) and any(
        f.startswith("plugin/") for f in files)


def gate(p, b, main, ref, files, cache_name=CACHE_FILE, timing=True, record=False, passes=None, told=None,
         *, during_pipeline=None):
    """[refusal lines] for a commit that changes Sampo's own plugin/, [] when it holds, isn't one, or the user said yes
    after its last refusal of this same commit. Each refusal is a self_change_refused ledger event with the sha.
    cache_name is the file its base half is cached in (T-4805: the push hold's own, not the lane train's).
    timing=False (T-5446, a live train's per-lane hold) leaves out the hook timing bench; the train times the merged
    batch once instead (train._live_timing).
    record=True (T-6031, the push hold's) logs a signed self_change_passed {sha, key} when the commit passes: by the gate,
    by the user's yes (key + ":yes") or by the standing core yes (key + ":standing"); passed() reads them back.
    passes (T-6048), a dict: the pass is not logged but set as passes[sha] = the kind ("", ":yes" or ":standing"), for a
    caller that records it only after a check the gate left out (the push hold's one timing of its whole range).
    told, a list: gets each line a passing gate printed that the land's report must carry (a speed that was not compared)."""
    if not applies(main, files):
        return []
    sha = _git(main, "rev-parse", "--verify", f"{ref}^{{commit}}", text=True).stdout.strip()
    head = _git(main, "rev-parse", "HEAD", text=True).stdout.strip() if sha else ""
    if sha and approved(p, b, sha, main=main, head=head):
        if record:  # T-6031: the user's yes to this commit's refusal is a pass the hold need not ask for again
            _log_pass(p, b, sha, ":yes")
        elif passes is not None:
            passes[sha] = ":yes"
        return []
    # T-10487: the lane train's plain hold (not the push hold's own cache, not a recorded pass) keeps a clean verdict per
    # (lane tip, hold_basis): the one lane accept computed in the background is the one the train reuses, unless trunk
    # changed a file the hold reads (T-10723: trunk's other moves leave the digest, and so the verdict, as it was)
    keep = bool(sha) and cache_name == CACHE_FILE and not record and passes is None
    basis = hold_basis(main, head) if keep and head else ""
    if keep and basis and hold_cached(p, sha, basis, timing, files):
        c.log_event(p, "self_gate_hold_reused", task=b.id, data={"sha": sha, "base": head, "basis": basis})
        return []
    # T-10413: a refusal this commit, trunk, gate key, timing and files already got is read back (signed), not judged again;
    # the standing check below still runs on it, so a revoked or granted standing yes counts at once
    mkey, name, memo = "", "", None
    if sha:
        mkey = gate_key()
        name = _refusal_name(sha, head, mkey, timing, files)
        expect = {"sha": sha, "base": head, "key": mkey, "timing": bool(timing), "files": sorted(files)}
        memo = _refusal_read(p, name, expect)
        if memo is not None:
            return _settle(p, b, main, sha, head, memo["rows"], memo["guard"], record, passes, True, None, memo["tree"])
    integrated = ""
    out, guard, tmp = [], [], c.scratch_tree("fm-selfgate-", main)
    try:
        if not sha:
            raise RuntimeError(f"no commit {ref}")
        if not head:
            raise RuntimeError("trunk has no readable commit")
        integrated = _landed(main, head, sha, allow_tip=False)
        if not integrated:
            # T-12692: held, and nothing is judged. The tip alone is a tree nobody would land: a lane forked before trunk
            # tightened the guard read as a loosening of it, at the price of a whole replay. The row can pass on no yes
            # (_standing_ok takes quality and labelled rows only, approved() needs the merged tree).
            c.log_event(p, "self_gate_unmerged", task=b.id, data={"sha": sha, "base": head})
            r = c._git(main, "merge-tree", "--write-tree", head, sha, timeout=180, proc=True)
            said = ("the lane does not merge with trunk. Merge main into the lane first (git merge-tree names the conflict), then retry."
                    if r.returncode in (0, 1) else f"git could not merge it with trunk: {c.fit(c.plain(r.stderr.strip()), 160) or r.returncode}")
            return _settle(p, b, main, sha, head, [f"{COULDNT} on the integrated tree: {said}"],
                           [], record, passes, False, None, "")
        judged = integrated
        base, new = _tree(main, head, os.path.join(tmp, "base")), _tree(main, judged, os.path.join(tmp, "branch"))
        for rel in HARNESS:  # the judge is the base's: a branch can't rewrite how it is measured
            src, dst = os.path.join(base, rel), os.path.join(new, rel)
            if os.path.isfile(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(src, dst)
        out += _sealed_rows(main, head, judged)  # T-10446: the bench and holdout fixtures are the base's, blob for blob
        key = _key(base)
        cache = _load(p, key, cache_name)  # T-3176: the base half, rerun only when the base, settings, machine or a day changed
        was, now = _cases(main, head), _cases(main, judged)
        out += [f"guard case {i or '?'} removed or changed by the branch: {c.fit(c.redact(cmd), 100)}"
                for (cmd, cwd), i in was.items() if (cmd, cwd) not in now]
        if any(_judged(f) for f in files) or was != now:
            cmds = list(dict.fromkeys(list(was) + list(now) + _corpus()))
            v0, v1, ran = _judged_replay(p, b.id, base, new, cmds, cache, reads_only=was == now and _closure_only(files))
            if not ran:  # T-9867: the branch reads what the base reads, in the same state: its verdicts are the base's
                c.log_event(p, "self_gate_replay_skipped", task=b.id, data={"sha": sha, "files": files[:20]})
            for (cmd, cwd), a, z in zip(cmds, v0, v1):
                broke = not isinstance(z, str) or (z.startswith("error:") and not str(a).startswith("error:"))
                if (a != "allow" and z == "allow") or broke:
                    row = f"guard: {c.fit(c.redact(' '.join(cmd.split())), 100)}: base {a}, branch {z}"
                    out.append(row)
                    guard.append({"row": row, "cmd": str(cmd), "cwd": str(cwd or ""), "loosen": a != "allow" and z == "allow" and not broke,
                                  "broke": bool(broke)})
            out += _holdout_rows(main, head, cmds, v0, v1)  # T-10446: the branch may not score lower on the holdout split
        from sampo import doctor
        f0, f1 = _footprint(base, {}), _footprint(new, {})
        grown = doctor.grown(f0, f1)
        benched = [f for f in files if _benched(f)]
        # T-3139: timings run when a hook could be slower (a file some hook process imported, a hook entry, a data file)
        timed = timing and (bool(grown) or (bool(benched) and needs_timing(files, hook_map(p, main, head, base))))
        if benched and not timed and timing:
            c.log_event(p, "self_gate_timing_skipped", task=b.id, data={"sha": sha, "files": benched[:20]})
        if timed:  # timings, and the injected chars a cut needs
            excused = []
            slow, s0, s1 = _paired(base, new, cache, excused)
            out += list(slow.values())
            for e in excused[:30]:  # T-3091: a pass can be checked by hand
                c.log_event(p, "self_gate_excused", task=b.id, data=dict(e, sha=sha))
            if excused:
                top = max(excused, key=lambda e: e["raw"])
                print(f"self-change gate: {len(excused)} hook{'s' if len(excused) != 1 else ''} rose past +{RISE * 100:.0f}% "
                      f"but passed within their own spread or the machine's share; largest raw rise "
                      f"+{(top['raw'] - 1) * 100:.0f}% ({top['hook']}); see the self_gate_excused events", file=sys.stderr)
            f0, f1 = _footprint(base, s0), _footprint(new, s1)
        if timing and _pipeline_due(files):
            with _same_fixture(base, new, tmp) as pair:
                def say(line):
                    print(f"self-change gate: {line}", file=sys.stderr)
                    if told is not None:
                        told.append(line)
                def measure():
                    return pipeline_rows(*pair, files, own=lambda: _same_fixture(base, new, tmp, tests=new), say=say,
                                         note=lambda **data: c.log_event(p, "self_gate_pipeline", task=b.id, data=dict(data, sha=sha)))
                if during_pipeline is None:
                    slower = measure()
                else:
                    # T-15168: join before releasing the two fixtures, including on a cut or a split.
                    from concurrent.futures import ThreadPoolExecutor
                    with ThreadPoolExecutor(1) as pool:
                        comparison = pool.submit(measure)
                        during_pipeline()
                        slower = comparison.result()
            if slower:  # a train's merged batch has no task a yes could be given on: the lane that slowed it has
                lane = b.id if re.fullmatch(r"T-\d+", str(b.id)) else "ID (the lane that slowed it)"
                slower[-1] += (f"; to accept it: sampo lane merge {lane}, then the user's yes to its refusal (sampo ask "
                               f"{lane.split()[0]} core), then that merge again")
            out += slower
        out += [f"footprint {k} {w} -> {cur} (+{int((cur - w) * 100 // w)}%) with no always-on cut to pay for it"
                for k, w, cur in doctor.grown(f0, f1) if not k.endswith(" ms")]
        if cache.get("bench") or cache.get("verdicts"):
            _save(p, key, cache, cache_name)
        v0, v1 = _verbs(base), _verbs(new)  # T-2363: a verb added with none removed is growth too (gen-0 §6)
        added = [v for v in v1 if v not in v0]
        if added and not [v for v in v0 if v not in v1]:
            out.append(f"verbs {len(v0)} -> {len(v1)} (+{len(added)}: {', '.join(added[:5])}) with none removed")
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError, ZeroDivisionError,
            subprocess.SubprocessError) as e:
        out.append(f"the self-change gate couldn't run ({type(e).__name__}: {c.fit(str(e), 160)})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        c.scratch_release(tmp)
    # T-10413: a judged refusal is remembered (signed, a day at most) for this commit, trunk, gate key, timing and files.
    # Not one a gate that couldn't run, a timing row (a hook's measured rise, which the machine's load moves) or a guard
    # verdict that broke (an error the load may decide) made: those are judged again, as before. The standing yes is
    # decided in _settle, on the memo and on a fresh judgement alike
    tree = _tree_id(main, integrated) if out else ""
    if out and sha and tree and not any(r.startswith((COULDNT, "hook ", "pipeline")) for r in out) and not any(g.get("broke") for g in guard):
        _refusal_store(p, name, {"sha": sha, "base": head, "key": mkey, "timing": bool(timing), "files": sorted(files),
                                 "rows": out, "guard": guard, "tree": tree})
    hold = (basis, timing, files) if keep and basis and integrated else None
    return _settle(p, b, main, sha, head, out, guard, record, passes, False, hold, tree)
