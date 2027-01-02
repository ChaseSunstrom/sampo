"""Shared test helpers: isolated FOREMAN_HOME, scratch git repos, running the CLI."""
import atexit
import contextlib
import copy
import fcntl
import functools
import hashlib
import inspect
import json
import os
import re
import pwd
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock

# T-3185: an inherited GIT_DIR (a git hook, a sentinel run) makes every `git -C <scratch repo>` act on the real repo
# instead: on 2026-11-05 a run wrote core.bare=true and the fixture identity into the project's own .git/config.
for _k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
           "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_PREFIX"):
    os.environ.pop(_k, None)

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(PLUGIN, "lib")
FM = os.path.join(PLUGIN, "bin", "fm")
HOOK = os.path.join(PLUGIN, "hooks", "hook")
FM_TRUSTING = os.path.join(PLUGIN, "tests", "fixtures", "fm_trusting.py")  # T-2282: bin/fm with a test home as the user's
HOOK_TRUSTING = os.path.join(PLUGIN, "tests", "fixtures", "hook_trusting.py")  # T-5378: hooks/hook, no consent reader failing closed
# T-15275: Kalevala and Genesis are switched off for users (sampo/rune.retired_off). Their own tests drive the verbs the switch
# refuses, so the suite sets the seam here, for every test and every sampo it starts; test_tree checks the switch itself
os.environ.setdefault("SAMPO_RETIRED_ENGINES_TESTED", "1")
RELAY = "import subprocess, sys; sys.exit(subprocess.run(sys.argv[1:4]).returncode)"
# T-5870: a lane worker of the runner closes nothing (cli.refuse_headless_landing). A stub worker that ends with a close stands in
# for the lead there too, so that one step runs without the marks of a lane worker (core.BUILDER_MARKS).
AS_LEAD = "env -u FOREMAN_PILOT_HEADLESS -u FOREMAN_PILOT_LANE -u FOREMAN_PILOT_MAIN "


@contextlib.contextmanager
def simulated_child_group(pid):
    """Exercise the real process guard with synthetic Linux identity and a disarmed signal."""
    import io
    from sampo import killsafe
    ticks = 517
    uid = str(os.geteuid())
    records = {
        f"/proc/{pid}/stat": f"{pid} (fixture child) S " + "0 " * 18 + str(ticks),
        f"/proc/{pid}/status": "Uid:\t" + "\t".join([uid] * 4) + "\n",
    }

    def read(path, mode):
        if mode != "rb" or path not in records:
            raise FileNotFoundError(path)
        return io.BytesIO(records[path].encode())

    with unittest.mock.patch.object(os, "killpg") as call, \
            unittest.mock.patch.object(killsafe, "open", read, create=True), \
            unittest.mock.patch.dict(killsafe._STARTED, {pid: ticks}):
        yield call


def harness_marker_text():
    """T-5378: what the fixtures' check (fixtures/harness_guard.py) reads beside a home the harness made.
    T-10002: the format lives in harness_guard alone (one writer, one reader, they cannot drift): this tree's helpers.py
    real path plus the writing process's identity -- its pid and that pid's /proc start time. The text is public; the
    binding is the file mark_harness holds open, which the guard verifies through /proc/<pid>/fd, so a file forged
    beside a planted home, a copy of a live marker, or a finished run's marker replayed, is not this."""
    fixtures = os.path.join(PLUGIN, "tests", "fixtures")
    if fixtures not in sys.path:
        sys.path.insert(0, fixtures)
    import harness_guard
    return harness_guard.marker_text(os.path.join(PLUGIN, "tests"))


# T-10002: realpath of every marker this process wrote -> its open file descriptor (a raw fd, so no file object warns
# at exit). The guard accepts a marker only while the process it names holds an open descriptor on that file
# (harness_guard.holds_open, read through /proc/<pid>/fd), so the held descriptor is the secret a forged, copied or
# replayed marker cannot carry. Entries whose file is gone (a test's tearDown removed it) are pruned on the next mark,
# so a long suite holds one descriptor per live home.
_HELD_MARKERS = {}
_MARKER_LOCK = threading.Lock()


def mark_harness(home, tmp=None):
    """T-5378: mark `home` as a scratch home this harness owns, so fm_trusting.py and hook_trusting.py will run against it:
    a file in its parent (a folder of the test's own, under tmp when given) that only this uid wrote. Never the user's own.
    T-10002: its text names this process (pid + /proc start time) and the file itself is held open by this process
    (_HELD_MARKERS), so the fixtures' guard accepts it only while this process lives and holds that file open; a
    repeated call in one process rewrites nothing.
    tmp is one folder or a tuple of them: a class that builds once (ScratchBuilt) keeps its home under OWN, not its test's tmp."""
    if not home:
        return
    parent = os.path.dirname(os.path.realpath(os.path.expanduser(home)))
    roots = () if tmp is None else ((tmp,) if isinstance(tmp, str) else tuple(tmp))
    if roots and not any(os.path.commonpath([os.path.realpath(r), parent]) == os.path.realpath(r) for r in roots):
        return
    os.makedirs(parent, exist_ok=True)
    path = os.path.join(parent, ".sampo-test-harness")
    real = os.path.realpath(path)
    # Concurrent checkout tests share this process. Bind and prune together,
    # so a peer cannot replace a descriptor or resize the map mid-scan.
    with _MARKER_LOCK:
        _bind_marker(path, real)


def _bind_marker(path, real):
    if real in _HELD_MARKERS:
        # BuiltOnce restores a pristine copy at the very same path. The old descriptor then holds
        # a deleted inode. Bind the restored file normally, including the shared lock.
        try:
            if os.path.samefile(_HELD_MARKERS[real], real):
                return
        except FileNotFoundError:
            pass
        os.close(_HELD_MARKERS.pop(real))
    text = harness_marker_text()
    try:
        with open(path, encoding="utf-8") as f:
            same = f.read(4096) == text
    except OSError:
        same = False
    if not same:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    # the open descriptor is the binding, held whether the text was new or already this process's (a copy of it, then,
    # becomes a marker this process holds -- and the guard accepts only the file it holds)
    fd = os.open(path, os.O_RDONLY)
    # T-13474: a shared flock too, which harness_guard.holds_lock reads from /proc/locks: a fixture run under Landlock
    # (fm code's confined verify) can't read /proc/<pid>/fd of this process, but the lock table is readable by all
    try:
        fcntl.flock(fd, fcntl.LOCK_SH)
    except OSError:
        os.close(fd)
        raise
    _HELD_MARKERS[real] = fd
    for gone in [p for p in _HELD_MARKERS if not os.path.exists(p)]:
        os.close(_HELD_MARKERS.pop(gone))
if LIB not in sys.path:
    sys.path.insert(0, LIB)

import forkcli  # noqa: E402  T-14719: the shim below holds its library_cache
import killguard  # noqa: E402  T-5900: no test signals pid 1, 0 or a stub's pid (kill(-1) killed every process of the user)
killguard.install()
# T-4845: setUp patches selfgate._keyfile (and T-12484 round 4: critic._keyfile) in this process and forkcli in its forks;
# a fresh interpreter any of them starts (night runs fm genesis steer) loads this sitecustomize from PYTHONPATH and uses
# FORKCLI_KEYFILES (key_files(): module -> its test key file) too, so no nested process opens the account's keys. Set on
# this process's own PYTHONPATH, once: forkcli runs a call whose interpreter settings differ from the caller's as a slow
# fresh process
_KEY_SHIM_CODE = f'''import json, os, sys
{inspect.getsource(forkcli.library_cache)}
if os.environ.get("RUNPY_PYC"):  # T-14719: the run's own folder for the library's compiled modules, as the fork server has
    library_cache(*os.environ["RUNPY_PYC"].splitlines()[:2])
''' + '''class _KeyShim:
    def find_spec(self, name, path=None, target=None):
        keys = json.loads(os.environ.get("FORKCLI_KEYFILES") or "{}")
        if name not in keys:
            return None
        key = keys[name]
        import importlib.util
        sys.meta_path.remove(self)
        try:
            spec = importlib.util.find_spec(name)
        finally:
            sys.meta_path.insert(0, self)
        if spec is not None and spec.loader is not None:
            run = spec.loader.exec_module
            def exec_module(module):
                run(module)
                module._keyfile = lambda: key
            spec.loader.exec_module = exec_module
        return spec
sys.meta_path.insert(0, _KeyShim())
'''


def key_files(tmp):
    """T-12484 round 4: each MAC-keyed Sampo module's test key file in tmp (selfgate's, critic's), as a JSON map's value."""
    return {"sampo.selfgate": os.path.join(tmp, "selfgate.key"), "sampo.critic": os.path.join(tmp, "critic.key")}


def _fixture_keys(env, tmp):
    """T-13599: forkcli._worker installs exactly this fixture's two key paths before running its script.
    Keep the shim in the request environment for child interpreters and check evidence. A custom
    PYTHONPATH, different keys or an altered startup module must still use a fresh interpreter."""
    if (not tmp or env.get("PYTHONPATH") != KEY_SHIM or env.get("FORKCLI_KEYSHIM") != KEY_SHIM
            or env.get("FORKCLI_KEYFILE") != os.path.join(tmp, "selfgate.key")
            or env.get("FORKCLI_KEYFILES") != json.dumps(key_files(tmp))):
        return False
    try:
        if os.path.realpath(KEY_SHIM) != os.path.abspath(KEY_SHIM) or set(os.listdir(KEY_SHIM)) - {"sitecustomize.py", "__pycache__"}:
            return False
        path = os.path.join(KEY_SHIM, "sitecustomize.py")
        if os.path.islink(path) or not os.path.isfile(path):
            return False
        with open(path, "rb") as f:
            return f.read(len(_KEY_SHIM_CODE) + 1) == _KEY_SHIM_CODE.encode()
    except OSError:
        return False


# T-0283: tests never reach the real claude. A stub dir a test puts first on PATH still wins; a stub that can't run (no
# shebang: ENOEXEC) makes the PATH lookup move on — to this lockout, not to the paid binary further along.
# T-4728: every folder this process makes in the temp root lives in ONE folder named for it (run.py's fmtest-<pid>- shape)
# whose lock a live process holds: a bare /tmp name (fm-test-repo-x, fm-test-lockout-x) belonged to no run, so a run killed
# before its atexit left it for ever and a sweep of the shared root could not tell a live run's from a dead one's.
OWN = tempfile.mkdtemp(prefix=f"fmtest-{os.getpid()}-")
_OWNER = os.getpid()
try:
    import fcntl as _fcntl
    _OWN_LOCK = open(os.path.join(OWN, ".runlock"), "w")
    _fcntl.flock(_OWN_LOCK, _fcntl.LOCK_EX)  # what run.py's hold() takes: a sweep (even from another pid namespace) keeps OWN
except (ImportError, OSError):  # no flock (Windows): the pid alone says it is alive
    _OWN_LOCK = None


def _drop_own():
    if os.getpid() != _OWNER:  # a forked child that exits normally must not take its parent's folder with it
        return
    if _OWN_LOCK:
        _OWN_LOCK.close()
    shutil.rmtree(OWN, ignore_errors=True)


atexit.register(_drop_own)
# T-6762: the key shim sits in OWN like every other name helpers makes: a bare sampo-keyshim-* in the shared temp root
# broke T-4728's rule (a killed run leaves it for ever, and the sweep cannot tell whose it is)
KEY_SHIM = tempfile.mkdtemp(prefix="keyshim-", dir=OWN)
with open(os.path.join(KEY_SHIM, "sitecustomize.py"), "w", encoding="utf-8") as _f:
    _f.write(_KEY_SHIM_CODE)
os.environ["PYTHONPATH"] = os.pathsep.join(x for x in (KEY_SHIM, os.environ.get("PYTHONPATH")) if x)


def unfenced_path():
    """PATH without the write fence's shims (fence, and its at and cli), as fence.exempt_env gives it to the real CLI. A fenced test
    process stays in its fence all the same: a child can't undo its mounts."""
    return os.pathsep.join(d for d in os.environ.get("PATH", os.defpath).split(os.pathsep)
                           if not any(os.path.isfile(os.path.join(x, "fence.py")) for x in (d, os.path.dirname(d.rstrip(os.sep)))))


_LOCKOUT = tempfile.mkdtemp(prefix="lockout-", dir=OWN)
with open(os.path.join(_LOCKOUT, "claude"), "w") as _f:
    _f.write("#!/bin/sh\necho 'fm tests: the real claude is locked out (a stub on PATH is missing or could not run)' >&2"
             "\nexit 97\n")
os.chmod(os.path.join(_LOCKOUT, "claude"), 0o755)
# Nor does a test change the user's systemd or login: a unit is stopped and started by its name, whoever's it is. What only asks goes
# through; the rest is refused, as by a systemd that cannot be reached. Before the verb only options that take no word of their own count
# (-p show stop a: "show" is no verb there). A stand-in a test puts first on PATH wins here too
for _name, _asks in (("systemctl", "show|show-environment|status|cat|is-*|list-*|get-default"), ("loginctl", "show-*|list-*|*-status")):
    _real = shutil.which(_name, path=unfenced_path())
    if _real:
        with open(os.path.join(_LOCKOUT, _name), "w") as _f:
            _f.write(f'#!/bin/sh\nfor a in "$@"; do case $a in --user|--system|--no-pager|--version|--*=*) ;; {_asks}) break ;; '
                     f"*) echo 'fm tests: the real {_name} is asked, never told to change anything' >&2; exit 1 ;; esac; done\n"
                     f'exec {shlex.quote(_real)} "$@"\n')
        os.chmod(os.path.join(_LOCKOUT, _name), 0o755)
# No fence for what a test starts by name: the hook puts it on PATH only where a session's line names python, so a stand-in's python3
# that writes under the test's HOME was refused in one run and not in the next. A test of the fence names it by its path
os.environ["PATH"] = _LOCKOUT + os.pathsep + unfenced_path()
os.environ["FOREMAN_NATIVE_BIN"] = os.path.join(_LOCKOUT, "none")  # T-0992: nor fmcore's ~/.local/bin fallback
os.environ["FOREMAN_NO_CPU_IDLE"] = "1"  # T-4988: no test's session start changes the real scope's CPU priority
os.environ["SAMPO_SUPERVISE"] = "0"  # T-11389: no test's session start installs the real user's supervisor timer
os.environ["SAMPO_WORKER_SCOPE"] = "off"  # T-9736: no test's worker is wrapped in a real user scope (the argv stubs read stay as written)
os.environ.setdefault("FOREMAN_NO_LOCAL_MODELS", "1")  # as run.py sets it: a server on this box is no model in a test (T-6634)
atexit.register(shutil.rmtree, _LOCKOUT, True)
# T-2166: fm genesis put files a tower doc only after a cold read says CLEAN; a test that files one puts this first
CLEAN_READER = tempfile.mkdtemp(prefix="reader-", dir=OWN)
with open(os.path.join(CLEAN_READER, "claude"), "w") as _f:
    _f.write("#!/bin/sh\ncat >/dev/null\n"
             "echo '{\"type\": \"result\", \"is_error\": false, \"total_cost_usd\": 0, \"result\": \"CLEAN\"}'\n")
os.chmod(os.path.join(CLEAN_READER, "claude"), 0o755)
atexit.register(shutil.rmtree, CLEAN_READER, True)
# T-0744: every test sees a calm host unless it says otherwise; the machine's real load (a full run beside other work)
# turned lanes and ambient runs off and failed tests only then
CALM_HOST = "load=0.1,cpus=8,mem_mb=8192"
os.environ.setdefault("FOREMAN_HOST", CALM_HOST)
# T-9085: the memory gate never trips for a test unless the test sets its own floor or bar: the real machine's memory
# must not stall a slot test (a run.py waits while MemAvailable is under the floor). 0 is no off switch (it is the
# default), so the floor is 1 MB free and the pressure bar 100 (a full avg10 never exceeds 100)
os.environ.setdefault("SAMPO_MEM_FLOOR_MB", "1")
os.environ.setdefault("SAMPO_MEM_PSI_BAR", "100")
# K37 (T-14453): the subagent launch bars never trip for a test unless the test sets its own (the admission reads the real
# host's MemAvailable and load, so a loaded machine would refuse every Agent call a hook test makes). 0 is no off switch,
# so the bars are a floor of 0.001 GB and a load of 1000 per CPU
os.environ.setdefault("SAMPO_SPAWN_MEM_GB", "0.001")
os.environ.setdefault("SAMPO_SPAWN_LOAD_PER_CPU", "1000")
# T-1791: the Claude Code env fm install-user sets (T-1796's 200k compact window) belongs to the running session, not a
# test: the bench stub read an inherited window as a soak and 10 tests failed in every installed session
from sampo import setup  # noqa: E402
for _k in setup.ENV:
    os.environ.pop(_k, None)
for _k in ("SAMPO_CALLS", "FOREMAN_CALLS"):  # T-3014: a test run under sampo check never logs into the live page's calls
    os.environ.pop(_k, None)  # T-3448: core (imported above) has moved an inherited SAMPO_CALLS to FOREMAN_CALLS
from sampo import core as _core  # noqa: E402
# T-3529: the user's own private terms (sampo private add), read before a test points FOREMAN_HOME at its own folder
# (and from the state path itself: state_dir() could move state to a fallback); none (CI): a made-up one
try:  # T-4804: an unreadable real list raises: the tests then use the made-up one, as for none
    PRIVATE_TERMS = _core.private_terms(os.environ.get("FOREMAN_STATE")
                                        or os.path.join(_core.foreman_home(), "state")) \
        or ["*.home.example-private.test"]
except _core.PrivateTermsUnreadable:
    PRIVATE_TERMS = ["*.home.example-private.test"]
PRIVATE_TERMS_REAL = PRIVATE_TERMS != ["*.home.example-private.test"]  # T-4100: the tests themselves use the made-up one


def valid_m_plan():
    """T-2335: (interpretation, approach) texts the M/L plan gate accepts: two readings, three options each with an
    outcome (one use-what-exists, one do-less) and a choice. Use it where a test only needs a plannable M brief."""
    return ("Reading 1: a. Reading 2: b.",
            "1) a; fails if: x 2) use what exists: b; fails if: y 3) do less: c; fails if: z Choice 1 (80%): a")


def shape_modules(repo):
    """T-8612: a stand-in for each repo-shape class under repo's plugin/tests, so a criterion that names the classes names
    tests the repo holds. The caller commits them; returns the names of the files."""
    mods = {}
    for name in _core.repo_shape_classes():
        mod, _, cls = name.partition(".")
        mods.setdefault(f"plugin/tests/{mod}.py", []).append(
            f"class {cls or 'Case'}(unittest.TestCase):\n    def test_it(self):\n        pass\n")
    os.makedirs(os.path.join(repo, "plugin", "tests"), exist_ok=True)
    for rel, classes in mods.items():
        with open(os.path.join(repo, rel), "w") as f:
            f.write("\n\n".join(["import unittest", *classes]))
    return sorted(mods)


def stub_claude(tmp, reply, code=0, name="claude-stub"):
    """T-2338: a `claude` that prints `reply` and exits `code`, in its own folder under `tmp`: the env a test passes to
    fm (env=) so a cold child answers without reaching the real one."""
    d = os.path.join(tmp, name)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "claude")
    with open(path, "w") as f:
        f.write(f"#!/usr/bin/env python3\nimport sys\nsys.stdin.read()\nprint({reply!r})\nsys.exit({code})\n")
    os.chmod(path, 0o755)
    return {"PATH": d + os.pathsep + os.environ["PATH"]}


def recorded_exam(p, *runs):
    """T-13961: a live model row counts only when the run it cites is recorded: each run as one line of the project's bench."""
    from sampo import core
    path = core.bench_path(p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.writelines(json.dumps({"run": run}) + "\n" for run in runs)


def future_revisit():
    """A future local date within the seven-day deferral window, including across midnight."""
    import datetime
    return (datetime.date.today() + datetime.timedelta(days=2)).isoformat()


def recorded_run(p, run):
    """One line for `run` in the project's model bench: a model-live row counts only when it cites a recorded run (T-13961)."""
    path = os.path.join(p.dir, "research", "models", "bench.jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"run": run}) + "\n")


def after(seconds):
    """The clock `seconds` from now, as data: a lease's term, a stamp that lies ahead. A wait's bound is no data: it takes
    busy_factor()."""
    return time.time() + seconds


_REAL_SLEEP = time.sleep  # captured before any test patches the module's sleep


def sleep_of(modname, message):
    """(side_effect, calls) for a patched time.sleep: a call made from module `modname` is recorded and raises `message`; any
    other caller (a child's own wait, a subprocess's poll) sleeps for real. A test that gives the global sleep a raising mock
    must not make a process it starts fail on its own wait."""
    calls = []

    def sleep(secs):
        f = sys._getframe(1)
        while f is not None and f.f_globals.get("__name__", "").startswith("unittest.mock"):
            f = f.f_back
        if f is not None and f.f_globals.get("__name__") == modname:
            calls.append(secs)
            raise AssertionError(message)
        _REAL_SLEEP(secs)
    return sleep, calls


def busy_factor(cap=8.0):
    """T-1730: how many times slower than a quiet machine a child runs now: runnable tasks (the 1-min load, or the
    count runnable this instant, which a fresh burst shows before the average catches up) per core, at least 1 and at
    most `cap`. A test's hang guard (a subprocess timeout) is multiplied by it; what a test times on purpose is not."""
    from sampo import core  # T-3391: the one signal gates use too; the calm default stand-in (line 46) reads the real host
    host = os.environ.get("FOREMAN_HOST")
    return core.load_factor(cap, "" if host == CALM_HOST else host)


QUIET_LOOP_CPU = 0.021  # CPU seconds the loop in cpu_scale takes on a quiet developer box (measured: 0.021 to 0.0225)


def cpu_scale(cap=12.0):
    """T-4758: how many times slower this runner's CPU is than a quiet box, measured now by a fixed pure-Python loop in
    this process (the median of three, in CPU seconds like the bounds it scales), at least 1 and at most `cap`. A test
    that bounds in-process CPU work takes `nominal * cpu_scale()`: a hosted runner at 2-4x gets 2-4x the room and a
    real regression (a loop gone quadratic, 50x) still fails. The wall-clock load factor (busy_factor) is for a hang
    guard; this is for a bound on work done, which a slow CPU inflates and a busy queue does not."""
    runs = []
    for _ in range(3):
        t = time.process_time()
        x = 0
        for i in range(300000):
            x += i * i % 7
        runs.append(time.process_time() - t)
    return min(cap, max(1.0, sorted(runs)[1] / QUIET_LOOP_CPU))


def cpu_contention(cap=2.0):
    """T-4993: how much a crowded machine inflates the CPU seconds of memory-heavy work: past one runnable task per
    physical core (half the logical ones), hyperthread siblings share a core's caches and units. The guard's read of a
    3566-line script took 2.0-2.2 s of CPU at load 32 on 16 logical cores against about 1 s idle, while cpu_scale's
    arithmetic loop barely moved. `cap` when the 1-minute load is over half the logical cores, else 1."""
    try:
        load = os.getloadavg()[0]
    except (AttributeError, OSError):
        return 1.0
    return cap if load > (os.cpu_count() or 2) / 2 else 1.0


def scrub_python_env():
    """T-7857, T-5379: the guard reads the runner's PYTHON* variables (an inherited PYTHONPATH makes a python reader or a
    run.py command read as a state move; run.py's own children carry PYTHONPYCACHEPREFIX, T-9578), so each test judges
    them scrubbed. Returns the patch.dict that restores the caller's environment: the caller stops it (addCleanup, or
    addClassCleanup before its setUpClass), and a test that sets one of them does so after this."""
    import fmguard  # plugin/lib is on the path: the guard's own names
    from unittest import mock as _env_mock
    penv = _env_mock.patch.dict(os.environ)
    penv.start()
    for k in [k for k in os.environ if fmguard._py_loads(k)] + ["PYTHONINSPECT", *fmguard._PY_PATH_VARS]:
        os.environ.pop(k, None)
    return penv


def read_text(path, encoding="utf-8", limit=-1):
    with open(path, encoding=encoding) as f:
        return f.read(limit)


_SITE_MARKS = {}


def site_marks(tag):
    """T-10739: {(file, function): reason} for each function of lib/sampo whose def line ends `# <tag>: reason`: a registry of
    reviewed sites reads its reasons from where the site is, so two lanes that add one never edit the same table."""
    if tag not in _SITE_MARKS:
        out, row = {}, re.compile(rf"^\s*(?:async )?def (\w+)\(.*#\s*{re.escape(tag)}:\s*(\S.*)$", re.M)
        root = os.path.join(LIB, "sampo")
        for name in sorted(os.listdir(root)):
            if name.endswith(".py"):
                for m in row.finditer(read_text(os.path.join(root, name))):
                    out[(name, m[1])] = m[2].strip()
        _SITE_MARKS[tag] = out
    return dict(_SITE_MARKS[tag])


def readable_lane(path):
    """A repository with one commit at path: a lane whose HEAD git can read, which a recorded return needs (T-14444)."""
    subprocess.run(["git", "init", "-q", path], check=True)
    subprocess.run(["git", "-C", path, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "work"], check=True)


def guard_from_history(commit, folder):
    """The guard's own file as it was at a commit, loaded beside this tree's (a rule that keeps every answer of the live guard is
    tested against it). None where this clone does not hold the commit."""
    import importlib.machinery
    import importlib.util
    got = subprocess.run(["git", "-C", os.path.dirname(PLUGIN), "show", f"{commit}:plugin/lib/fmguard.py"],
                         capture_output=True, text=True)
    if got.returncode:
        return None
    path = os.path.join(folder, "live_guard.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(got.stdout)
    loader = importlib.machinery.SourceFileLoader("live_guard", path)
    live = importlib.util.module_from_spec(importlib.util.spec_from_loader("live_guard", loader))
    loader.exec_module(live)
    return live


def lib_trees():
    """Stream one file at a time. The reviewed inventory needs no cross-module AST references."""
    import ast
    for root, dirs, files in os.walk(LIB):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in files:
            if name.endswith(".py"):
                path = os.path.join(root, name)
                with open(path, encoding="utf-8") as fh:
                    yield os.path.relpath(path, LIB).replace(os.sep, "/"), ast.parse(fh.read(), path)


def read_doc(path):
    """T-2915: a doc's text; MASTER.md comes with its docs/map shards (the File map and Operations entries live there)."""
    if os.path.basename(path) == "MASTER.md":
        from sampo import core
        return core.master_text(os.path.dirname(path))
    return read_text(path)


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def render_chrome():
    """Skip optional local renders. A host assigned the browser checks must actually run them."""
    browser = headless_chrome()
    if not browser and os.environ.get("FOREMAN_REQUIRE_CHROME") == "1":
        raise RuntimeError("FOREMAN_REQUIRE_CHROME=1 requires a working Chromium for the render checks")
    return browser


def headless_chrome():
    """A headless Chromium (T-1499, T-1610): FOREMAN_CHROME, one on PATH, or Playwright's newest download; None if
    absent. FOREMAN_CHROME=none: no browser (CI: a runner's snap chromium starts, then crashes under load; T-1806)."""
    from sampo import shot
    return shot.chrome(probe=_starts)


@functools.lru_cache(None)
def _starts(browser):
    """T-1799: a browser that is there may still not start (a CI runner's snap chromium dies at Target.createTarget,
    and fm then rightly says "not run"): browser tests skip unless one answers here."""
    try:
        with tempfile.TemporaryDirectory() as profile:
            return devtools(browser, "about:blank", profile, "", (), [0], "1+1", timeout=20) == [2]
    except Exception:
        return False


# Before any page script: count requestAnimationFrame calls and the context types asked for (T-1610; shared, T-1653);
# T-1728: each frame's timestamp (the page's own clock, the first 5000) and how many frames are asked for and not yet run
# (waiting: 0 means the page rests until an event wakes it).
SPY = """(() => {
  const raf = window.requestAnimationFrame.bind(window), cancel = window.cancelAnimationFrame.bind(window);
  const get = HTMLCanvasElement.prototype.getContext, ids = new Set();
  const seen = window.__spy = { raf: 0, contexts: [], stamps: [] };
  Object.defineProperty(seen, "waiting", { get: () => ids.size, enumerable: true });
  window.requestAnimationFrame = fn => {
    seen.raf++;
    const id = raf(t => { ids.delete(id); if (seen.stamps.length < 5000) seen.stamps.push(t); fn(t); });
    ids.add(id); return id; };
  window.cancelAnimationFrame = id => { ids.delete(id); cancel(id); };
  HTMLCanvasElement.prototype.getContext = function (type, ...rest) { seen.contexts.push(type); return get.call(this, type, ...rest); };
})();"""


def pty_reader(master):
    """T-1828: a thread reading a pty's master until its other end closes (EIO on Linux, b'' on macOS): .join(), then
    .out. macOS drops what was written once the writer closes, and stalls the writer (and tcdrain) while the master
    goes unread, so a test keeps this reading from before the writer starts."""
    import threading
    out = bytearray()

    def run():
        while True:
            try:
                chunk = os.read(master, 65536)
            except OSError:
                return
            if not chunk:
                return
            out.extend(chunk)
    t = threading.Thread(target=run, daemon=True)
    t.out = out
    t.start()
    return t


def polls(upto=30, every=0.5):
    """T-1728: the seconds to sample a page at until `until` holds: every `every` s for `upto` s of a quiet machine,
    stretched by busy_factor."""
    return [i * every for i in range(1, int(upto * busy_factor() / every) + 1)]


def at_rest(got, quiet=3):
    """T-1728: the page drew frames and its last `quiet` samples show none asked for and none drawn between them: it
    rests (no wall-clock window to guess). A sample that failed (the page not parsed yet) is None."""
    tail = got[-quiet:]
    return (len(tail) == quiet and all(tail) and tail[0]["raf"] > 0
            and all(s["waiting"] == 0 and s["raf"] == tail[0]["raf"] for s in tail))


def anim_time(stamps, since=None, cap=0.1):
    """T-1728: seconds of animation time across frame timestamps (ms), as the pages advance their clock: each frame's
    step capped at `cap` s, so a loaded machine's slow frames don't count as more animation. Since `since` (ms): only
    the steps that end at or after it."""
    return sum(min((b - a) / 1000, cap) for a, b in zip(stamps, stamps[1:]) if since is None or b >= since)


def devtools(browser, url, profile, init, media, at, expr, timeout=60, until=None):
    """Open `url` in a headless Chromium driven over --remote-debugging-pipe (it reads fd 3 and writes fd 4,
    NUL-separated JSON: no websocket, stdlib only), `init` run before any page script and `media` emulated; `expr`
    evaluated at each of `at` seconds of real time (each at least its gap after the answer before it), stopping early once
    `until(values so far)` holds (T-1728). The values, in order (None where expr threw); the browser is killed either way.
    `timeout` is past the last of `at`."""
    import fcntl
    import select
    import signal
    import time
    child_in, feed = os.pipe()
    out, child_out = os.pipe()
    high = [fcntl.fcntl(fd, fcntl.F_DUPFD_CLOEXEC, 10) for fd in (child_in, child_out)]  # dup2 to 3 and 4 is safe
    try:
        pid = os.posix_spawn(browser, [browser, "--headless", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                                       "--window-size=1280,1100", "--remote-debugging-pipe", "--user-data-dir=" + profile,
                                       "about:blank"], os.environ, setsid=True,
                             file_actions=[(os.POSIX_SPAWN_DUP2, high[0], 3), (os.POSIX_SPAWN_DUP2, high[1], 4),
                                           (os.POSIX_SPAWN_OPEN, 1, os.devnull, os.O_WRONLY, 0),
                                           (os.POSIX_SPAWN_OPEN, 2, os.devnull, os.O_WRONLY, 0)])
    except OSError:
        os.close(feed)
        os.close(out)
        raise
    finally:
        for fd in (child_in, child_out, *high):
            os.close(fd)
    at = list(at)
    buf, n, end = b"", 0, time.monotonic() + timeout + max(at, default=0)

    def call(method, session=None, **params):
        nonlocal buf, n
        if "url" in params:  # T-3691: run.py's recorder judges each page whether it may load the repo's files
            sys.audit("sampo.page", params["url"])
        n += 1
        os.write(feed, json.dumps({"id": n, "method": method, "params": params,
                                   **({"sessionId": session} if session else {})}).encode() + b"\0")
        while True:
            while b"\0" not in buf:
                if not select.select([out], [], [], max(0.0, end - time.monotonic()))[0]:
                    raise TimeoutError(f"no answer to {method} in {timeout} s")
                chunk = os.read(out, 1 << 16)
                if not chunk:
                    raise EOFError(f"the browser closed during {method}")
                buf += chunk
            line, buf = buf.split(b"\0", 1)
            got = json.loads(line)
            if got.get("id") == n:
                if "error" in got:
                    raise RuntimeError(f"{method}: {got['error']}")
                return got.get("result", {})

    try:
        sid = call("Target.attachToTarget", targetId=call("Target.createTarget", url="about:blank")["targetId"],
                   flatten=True)["sessionId"]
        call("Page.enable", sid)
        call("Page.addScriptToEvaluateOnNewDocument", sid, source=init)
        call("Emulation.setEmulatedMedia", sid, features=[{"name": k, "value": v} for k, v in media])
        call("Page.navigate", sid, url=url)
        got, last, prev = [], time.monotonic(), 0
        for s in at:
            # counted from the last answer: a browser that starts late on a loaded machine would otherwise answer two looks at once
            time.sleep(max(0.0, s - prev - (time.monotonic() - last)))
            got.append(call("Runtime.evaluate", sid, expression=expr, returnByValue=True)["result"].get("value"))
            last, prev = time.monotonic(), s
            if until and until(got):
                break
        return got
    finally:
        try:
            os.killpg(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        os.waitpid(pid, 0)
        os.close(feed)
        os.close(out)


def stub_corpus_replay(repo, drifted=0, days=0, cases=3):
    """T-1401: the ledger record fm replay --cases leaves, without running the replay: red when drifted, days old."""
    import time
    from unittest import mock
    from sampo import core as c
    p = c.find_project(repo, create=True)
    with mock.patch.object(c, "now", return_value=c.iso(time.time() - days * 86400)):
        c.log_event(p, "guard_corpus", data={"cases": cases, "drifted": drifted, "broken": 0})
    return p


@functools.cache
def _repo_template(seed=None):
    """T-3581: the scratch repo up to its commit (init, identity, README added), made once a process. T-3678: with a
    seed (message, ((path, text), ...)), init is committed here and the seed's files are added for git_repo's commit."""
    base = tempfile.mkdtemp(prefix="fm-test-repo-", dir=OWN)  # T-4728: inside this process's own folder, never bare in /tmp
    atexit.register(shutil.rmtree, base, True)
    root = os.path.join(base, "app")
    subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
    with open(os.path.join(root, ".git", "config"), "a") as f:  # what `git config user.*` writes, minus 2 processes
        # T-3678: and no detached `git maintenance run --auto` after each commit (a process each; one raced copytree)
        f.write("[user]\n\temail = t@example.com\n\tname = t\n[maintenance]\n\tauto = false\n")
    with open(os.path.join(root, "README.md"), "w") as f:
        f.write("# app\n")
    subprocess.run(["git", "-C", root, "add", "."], check=True)
    if seed:  # the init commit is the process's (its time and hash shared); each test's seed commit is its own, made now
        subprocess.run(["git", "-C", root, "commit", "-qm", "init"], check=True)
        for rel, text in seed[1]:
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            with open(os.path.join(root, rel), "w") as f:
                f.write(text)
        subprocess.run(["git", "-C", root, "add", "."], check=True)
    return root


def module_state():
    """For a module's setUpModule: a state folder of its own for the classes that set none (a plain TestCase). Outside the
    runner core.state_dir() is the user's real folder otherwise, and Sampo's code under test wrote there (a worktree's git
    anchor, a fix window's key). ForemanTestCase and a class with its own folder keep theirs."""
    folder = tempfile.mkdtemp(prefix="fm-module-state-")
    unittest.addModuleCleanup(shutil.rmtree, folder, True)
    env = unittest.mock.patch.dict(os.environ, {"FOREMAN_STATE": folder})
    env.start()
    unittest.addModuleCleanup(env.stop)


def worker_temp():
    """For a module's setUpModule: a temp folder a confined worker may write. Its grant is the tree, /tmp and /var/tmp
    (landlock.writable_for), whatever TMPDIR says, so under another TMPDIR a stand-in CLI could leave no trace for its test."""
    here = os.path.realpath(tempfile.gettempdir())
    if any(here == d or here.startswith(d + os.sep) for d in map(os.path.realpath, ("/tmp", "/var/tmp"))) or not os.path.isdir("/var/tmp"):
        return
    folder = tempfile.mkdtemp(prefix="fm-worker-", dir="/var/tmp")
    unittest.addModuleCleanup(shutil.rmtree, folder, True)
    where = unittest.mock.patch.object(tempfile, "tempdir", folder)
    where.start()
    unittest.addModuleCleanup(where.stop)


def git_repo(parent, name="app", seed=None):
    """A copy of the template, then its own init commit made now: 1 git process instead of 5 (T-3581). The commit
    also refreshes the copied index, whose stat data would otherwise read dirty to diff-files/diff-index. T-3678: a
    seed's commit, on the template's init, is that one process (a class's own files and commit cost 2 more)."""
    root = os.path.join(parent, name)
    shutil.copytree(_repo_template(seed), root, copy_function=shutil.copy, ignore=shutil.ignore_patterns("*.sample"))
    subprocess.run(["git", "-C", root, "commit", "-qm", seed[0] if seed else "init"], check=True)
    return root


def _set_path(value):
    """Restore PATH after a test (the pytest stand-in's folder goes first while the test runs)."""
    if value is None:
        os.environ.pop("PATH", None)
    else:
        os.environ["PATH"] = value


class SampoTestCase(unittest.TestCase):
    """Each test gets its own FOREMAN_HOME and a scratch git repo."""

    repo_seed = None  # T-3678: (message, ((path, text), ...)), committed on init in each test's repo (git_repo)

    def pilot_like(self):
        """Publish a test pilot only after exec. Before that, /proc can show the launcher instead."""
        import selectors
        program = "import os, time; os.write(1, b'+'); time.sleep(120)"
        proc = subprocess.Popen([sys.executable, "-I", "-S", "-c", program, "sampo.pilotsig"], stdout=subprocess.PIPE)
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        with proc.stdout, selectors.DefaultSelector() as ready:
            ready.register(proc.stdout, selectors.EVENT_READ)
            self.assertTrue(ready.select(10), "pilot fixture readiness timed out")
            self.assertEqual(proc.stdout.read(1), b"+", "pilot fixture failed before readiness")
        return proc

    def _pytest_stand_in(self):
        """A machine with no pytest on PATH (a worker pod) gets a stand-in named pytest, first on this test's PATH, in the
        test's own folder. It runs `python3 -m pytest` when that imports, and otherwise says so and exits 127, so a verify
        that names pytest is accepted as the tests need, and a run of pytest itself still needs the real one. A machine with
        pytest is untouched, and a test that checks the refusal of a missing pytest mocks shutil.which (T-11332)."""
        if shutil.which("pytest"):
            return
        bin_dir = os.path.join(self.tmp, "stand-in-bin")
        os.makedirs(bin_dir, exist_ok=True)
        exe = os.path.join(bin_dir, "pytest")
        with open(exe, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n"
                     "if python3 -c 'import pytest' 2>/dev/null; then exec python3 -m pytest \"$@\"; fi\n"
                     "echo 'pytest: not installed on this machine (a test stand-in)' >&2\n"
                     "exit 127\n")
        os.chmod(exe, 0o755)
        os.environ["PATH"] = bin_dir + os.pathsep + os.environ.get("PATH", "")

    def own_commands_on_path(self):
        """This tree's bin/ first on PATH for the test: a stored verify then names the command as a user does (`fm check`).
        A path into a checkout is a draft to the guard wherever that is not the install (a worktree, a worker pod)."""
        self.addCleanup(_set_path, os.environ.get("PATH"))
        os.environ["PATH"] = os.path.dirname(FM) + os.pathsep + os.environ.get("PATH", "")

    def setUp(self):
        again = hasattr(self, "_env")  # a test that runs setUp a second time (tearDown, setUp) keeps the first capture
        if again:
            self._remove_tmp()
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = os.path.realpath(self._tmp.name)
        self.home = os.path.join(self.tmp, "fhome")
        os.makedirs(self.home)
        # T-7857: the guard judges a python reader and the runner's own command under the caller's PYTHON* variables
        # (an inherited PYTHONPATH makes them a run of Sampo's code), so a run with one set judged these rows red: scrub
        # them for each test, a test that sets one does so after this
        if not again:
            self.addCleanup(scrub_python_env().stop)
        env = {k: os.environ.get(k) for k in ("HOME", "CODEX_HOME", "FOREMAN_HOME", "FOREMAN_SESSION_ID", "FOREMAN_PROJECT",
                                                     "FOREMAN_STATE", "XDG_STATE_HOME", "FOREMAN_NO_BACKGROUND",
                                                     "FOREMAN_ONEOFF", "CLAUDE_CODE_ENTRYPOINT", "FOREMAN_DRIVE_TASK",
                                                     "FOREMAN_GUARD_CASES", "FOREMAN_NO_LINK", "FOREMAN_NO_RIVAL", "FOREMAN_AUTO_RANK",
                                                     "FOREMAN_UI_CACHE_S", "FOREMAN_IGNORED_CACHE_S", "FOREMAN_DISK_FREE",
                                                     "FOREMAN_LAND_RED_SKIP_S", "FOREMAN_BURN_SCAN_S", "FOREMAN_FOLD_EVERY_S",
                                                     "FOREMAN_DEFER_AS_TASK", "FOREMAN_SECFIND_AS_TASK",
                                                     "FOREMAN_NO_LEFTOVER_SCAN", "FOREMAN_NO_COVERED", "FOREMAN_NO_BOOK_CARDS",
                                                     "FOREMAN_PROCESS_TIER", "FOREMAN_BRIEF_VERIFY",
                                                     "FOREMAN_BRIEF_VERIFY_S", "FOREMAN_BRIEF_SWEEP_S",
                                                     "FOREMAN_WORKSET", "FOREMAN_PILOT_HEADLESS", "SAMPO_LANE_CHILD",
                                                     "FOREMAN_LANE_CHILD", "FORKCLI_KEYFILE",
                                                     "FORKCLI_KEYFILES")}
        os.environ["FORKCLI_KEYFILE"] = os.path.join(self.tmp, "selfgate.key")  # T-4845: KEY_SHIM's key, for any Python
        os.environ["FORKCLI_KEYFILES"] = json.dumps(key_files(self.tmp))  # T-12484 round 4: every MAC key's, as the shim reads
        if not again:
            self._env = env
            self.addCleanup(_set_path, os.environ.get("PATH"))
        # a machine with no pytest (a worker pod) gets one, in this test's own folder: in each setUp, since a second one
        # has just removed the first's folder (test_audit_prep.ConflictGuest found no pytest after it)
        self._pytest_stand_in()
        # T-4198: registered first, so it runs last: unittest runs tearDown, then the addCleanup functions last added
        # first, and a test's own cleanup (c.set_panic(False), any state write) must still see this test's home
        if not again:
            self.addCleanup(self._restore_env)
            self.addCleanup(self._remove_tmp)  # runs before the restore and after the test's own cleanups (T-4198)
        # T-4543: no test reads the machine's free disk: on 2026-11-12 a 97%-full disk turned trunk red. 500 of 1000 GB
        # free is roomy; a test of low space pins its own reading (test_disk_pressure)
        os.environ["FOREMAN_DISK_FREE"] = "500e9/1000e9"
        os.environ["FOREMAN_AUTO_RANK"] = "off"  # direct unittest runs have the same isolation as run.py
        os.environ["FOREMAN_NO_RIVAL"] = "1"  # T-2341: no plan waits on a cold rival read (the Rival tests turn it on)
        # T-5714: the plan gate, the rival bar and the builder model read the process tier; the older tests mean today's
        # S, M and L gate, so they run with it off (test_ptier_plan_gate turns it on)
        os.environ["FOREMAN_PROCESS_TIER"] = "off"
        # T-6063: a brief runs each criterion's verify on HEAD first and closes a task that is already true; the older tests
        # make tasks whose verify is a bare `print(1)` and mean to brief a builder, so it is off (test_lane_brief turns it on)
        os.environ["FOREMAN_BRIEF_VERIFY"] = "off"
        os.environ.pop("FOREMAN_BRIEF_VERIFY_S", None)
        os.environ.pop("FOREMAN_BRIEF_SWEEP_S", None)
        # T-6062: a brief asks the local model for a working-set note: the older tests mean a brief with no explorer in it,
        # so it is off (test_lane_brief.WorkingSet and test_lanes.WsRig turn it on, with both clients stubbed)
        os.environ["FOREMAN_WORKSET"] = "off"
        # T-6155: a plan spawns a detached red-test job: off in every test, RedFirst turns it on with the writer stubbed
        os.environ["FOREMAN_REDFIRST"] = "off"
        # T-4288: no "Already covered?" note on task new and capture (test_nudges.Covered turns it on): its cache check
        # stats every file of the package, so 630 classes that only made a task depended on all 168 and re-ran on any edit
        os.environ["FOREMAN_NO_COVERED"] = "1"
        # T-5094: no focus reads the playbooks (recall._books, every playbook file and recall.py as its kept index): a
        # class that focuses a task depended on all 113 playbooks. The switch gates the playbooks only; a focus reads no
        # card, and test_focus_reads fails if one ever is read. The book tests turn the switch back on: test_focus_reads,
        # test_recall, test_memory, the playbook modules
        os.environ["FOREMAN_NO_BOOK_CARDS"] = "1"
        # T-14595: the tool locations are the real home's (rustup's toolchain, cargo's home, Playwright's browsers). The HOME
        # move below hid them, so every cargo-building and browser class went red (134 on 2026-12-16); pinned here, once
        # per test (patch.dict restores them), and only where the caller set none; the HOME itself stays the test's own
        try:
            _real = pwd.getpwuid(os.getuid()).pw_dir
        except KeyError:  # a uid with no passwd entry (a container, say): the HOME the process was started with
            _real = os.path.expanduser("~")
        self.tool_home = _real if os.path.isabs(_real) else None
        if self.tool_home:  # no HOME and no passwd entry: expanduser gives the literal "~", and a path under it is no tool home
            os.environ.setdefault("RUSTUP_HOME", os.path.join(_real, ".rustup"))
            os.environ.setdefault("CARGO_HOME", os.path.join(_real, ".cargo"))
            os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", os.path.join(_real, ".cache", "ms-playwright"))
        # Even a supplied runtime may have lost its proof while the suite ran
        # (T-14631, a new entry in /run). Resolve the ordinary fallback while
        # HOME is still private. Never promote the shared /tmp fixture.
        from sampo import ideas
        try:
            parent = ideas.safe_root()
            supplied = os.environ.get("XDG_RUNTIME_DIR", "")
            if not os.path.isabs(supplied) or os.path.realpath(supplied) != parent:
                runtime = tempfile.mkdtemp(prefix="rt-", dir=parent)
                self.addCleanup(shutil.rmtree, runtime, ignore_errors=True)
                os.environ["XDG_RUNTIME_DIR"] = runtime
        except OSError:
            pass  # no trusted parent available, keep the normal refusal
        # T-4333: setup and model repair also target settings under ~. Isolate those
        # for direct calls and child processes, including before the first git call.
        os.environ["HOME"] = os.path.join(self.tmp, "account-home")
        os.mkdir(os.environ["HOME"], 0o700)
        os.environ.pop("CODEX_HOME", None)  # T-3741: it names Codex's real folder wherever HOME points
        os.environ["FOREMAN_HOME"] = self.home
        # T-2282: a test's own home is no user state, so prove would never trust a tree there; the in-process tests that
        # remember a tree read the file as the user's (test_prove.TrustUnderAnOverride runs the real check)
        from unittest import mock
        from sampo import prove as _prove
        patch = mock.patch.object(_prove, "_state_is_real", return_value=True)
        patch.start()
        self.addCleanup(patch.stop)
        # T-5378: and no consent is read as a session's override of the state: a test's home is the user's, as far as the
        # readers of trust, standing yes, approvals, risk_off, the profile and plugin trust go (test_state_override runs the check)
        from sampo import core as _core
        patch = mock.patch.object(_core, "consent_overridden", return_value=False)
        patch.start()
        self.addCleanup(patch.stop)
        # T-7895: and nothing this process starts gets a scope of the machine's systemd: whether one works is asked once per
        # process, so the answer hung on which test asked first, some of them under a Popen of their own (test_cpu asks it)
        patch = mock.patch.dict(_core._DETACH_CACHE, {"scope": None})
        patch.start()
        self.addCleanup(patch.stop)
        # T-11019: and no restriction is read from the user's real state either: a machine-wide or project PANIC, a veto.
        # The machine's own pause must not reach a test (a test that wants a pause sets its own, in its home)
        patch = mock.patch.object(_core, "real_state_dirs", new=lambda: [])
        patch.start()
        self.addCleanup(patch.stop)
        # T-11019: a child this process starts for the test (a sweep's pilot, lanepilot._spawn_child) is the fixture too:
        # the harness's own home is marked, so the fixture runs against it (fm() marks it for its own calls)
        fixtures = os.path.join(PLUGIN, "tests", "fixtures")
        if fixtures not in sys.path:
            sys.path.insert(0, fixtures)
        # Load the child registry on the real Popen before each case swaps in its own subclass.
        # Otherwise a lazy import wraps just the first case's subclass and later launches go unrecorded.
        from sampo import killsafe  # noqa: F401
        import trusting_children
        patch = mock.patch.object(subprocess, "Popen", trusting_children.pilot_popen())
        patch.start()
        self.addCleanup(patch.stop)
        self.mark_harness()
        os.environ["FOREMAN_NO_BACKGROUND"] = "1"  # a detached child writing into a test's folder races its cleanup
        os.environ["FOREMAN_NO_LINK"] = "1"  # T-1333: a test's session start never makes ~/.local/bin/fm
        os.environ["FOREMAN_NO_LEFTOVER_SCAN"] = "1"  # T-4720: no tidy or doctor test reads the machine's leftover processes
        os.environ["FOREMAN_UI_CACHE_S"] = "0"  # T-3542: each fm ui builds its view (test_ui_cache turns it on)
        os.environ["FOREMAN_IGNORED_CACHE_S"] = "0"  # T-13806: each _ignored asks git (test_lanes turns the cache on)
        os.environ["FOREMAN_LAND_RED_SKIP_S"] = "0"  # T-13806: each land runs its trunk check (test_land_merged turns the skip on)
        os.environ["FOREMAN_DEFER_AS_TASK"] = "1"  # T-13850: the suite's review-leftover tests file tasks (test_followups checks the record)
        os.environ["FOREMAN_SECFIND_AS_TASK"] = "1"  # T-13858: the suite's secfind tests file one task per finding (test_secfind checks the record)
        os.environ["FOREMAN_BURN_SCAN_S"] = "0"  # T-13806: each burn_findings scans its fixture transcripts
        os.environ["FOREMAN_FOLD_EVERY_S"] = "0"  # T-13806: each command folds the trunk-red duplicates (the T-9975 tests)
        # T-1004: a suite run from a one-off or headless session (the UI harness) sees what a working session sees
        for k in ("FOREMAN_SESSION_ID", "FOREMAN_PROJECT", "FOREMAN_STATE", "FOREMAN_ONEOFF", "CLAUDE_CODE_ENTRYPOINT",
                  "FOREMAN_DRIVE_TASK", "FOREMAN_PILOT_HEADLESS",  # T-6342: a pilot's headless shell is not the test's
                  "SAMPO_LANE_CHILD", "FOREMAN_LANE_CHILD"):  # T-14713: nor is the fence a close runs its tests in
            os.environ.pop(k, None)
        os.environ["XDG_STATE_HOME"] = os.path.join(self.tmp, "xdg")  # a state fallback never reaches the real one
        # T-9185: a test's scratch trees (the default is the cache home's sampo-scratch-<uid>) live in its own folder, never
        # the real cache; a test that tests the default sets its own cache home
        os.environ["FOREMAN_SCRATCH_ROOT"] = os.path.join(self.tmp, "scratch")
        os.environ["XDG_CACHE_HOME"] = os.path.join(self.tmp, "cache")
        try:  # T-2871: one test is one command: a spend recorded in an earlier test is not this one's
            from sampo import budget as _budget
            _budget.RUN["usd"] = 0.0
        except (ImportError, AttributeError):
            pass
        # T-1197: a temp repo has no plugin/, so fm guard wrong fell back to the real checkout's corpus
        os.environ["FOREMAN_GUARD_CASES"] = os.path.join(self.tmp, "guard_cases.jsonl")
        try:  # T-3195: an in-process gate signs its base cache with this test's own key, never the user's
            from unittest import mock as _mock
            from sampo import selfgate as _selfgate
            key = _mock.patch.object(_selfgate, "_keyfile", lambda: os.path.join(self.tmp, "selfgate.key"))
            key.start()
            self.addCleanup(key.stop)
            from sampo import critic as _critic  # T-12484 round 4: the verdict key is this test's too, as selfgate's is
            ckey = _mock.patch.object(_critic, "_keyfile", lambda: os.path.join(self.tmp, "critic.key"))
            ckey.start()
            self.addCleanup(ckey.stop)
        except (ImportError, AttributeError):
            pass
        self.repo = git_repo(self.tmp, seed=self.repo_seed)

    def _restore_env(self):
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _remove_tmp(self):
        until = time.monotonic() + 5 * busy_factor()
        while True:  # T-1901: a detached child a test started on purpose may still be writing into state/
            try:
                return self._tmp.cleanup()
            except OSError:  # Errno 39: it wrote between rmtree's listing and its rmdir
                if time.monotonic() > until:
                    raise
                time.sleep(0.1)

    def mark_harness(self, home=None):
        mark_harness(home or self.home, (self.tmp, OWN))  # OWN: this process's scratch root (a built fixture's home)

    def safe_config_dir(self):
        """T-6017: a fresh CLAUDE_CONFIG_DIR a headless child will accept. The launcher (T-5706) refuses one under a folder
        others can write, which /tmp is, so a stub claude never ran with one under self.tmp; this one is made under the
        launcher's own safe root and removed after the test. Skips the test when this machine has no such root."""
        from sampo import ideas
        try:
            d = tempfile.mkdtemp(prefix="fm-test-cc-", dir=ideas.safe_root())
        except OSError:
            self.skipTest("this machine has no folder of ours with a safe chain to keep a Claude config in")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        return d

    def _isolate_state(self, e):
        """T-3914: a process this test starts gets an XDG_STATE_HOME under the test's own folder. A test that runs Sampo
        with FOREMAN_HOME faked but no setUp (its XDG the machine's own) had a read-only fake home fall back into the real
        ~/.local/state/foreman. A value already under the test's folder stands (a test that set its own)."""
        xdg = str(e.get("XDG_STATE_HOME") or "")
        if not xdg.startswith(self.tmp + os.sep):
            e["XDG_STATE_HOME"] = os.path.join(self.tmp, "xdg")

    def teach(self, text, *args):
        """A fix a person taught at their own terminal, as `fm fix add TEXT --do D [--run R]` makes it there: both stores,
        trusted on this machine. Done in-process: a test's subprocess shell is an agent's (K52: its add is untrusted)."""
        from sampo import core as c, fixes, recall
        p = c.find_project(self.repo)
        do = args[args.index("--do") + 1]
        run = args[args.index("--run") + 1] if "--run" in args else None
        rec = {"sig": recall.failure_signature(text) or c.cmd_for_log(text, 160), "do": c.cmd_for_log(do, 300),
               "cmd": c.cmd_for_log(run, 300) if run else "", "from": p.slug}
        fixes.add(p, rec)

    def fm(self, *args, cwd=None, check=True, env=None, input=None, timeout=30, real_state=False):
        # T-2282: real_state=True runs bin/fm itself: its prove trust file is read only from the user's own state
        # (fixtures/fm_trusting.py, the default, makes a test's home count as that)
        # fm run never takes a real inhibitor lock; T-1379: fm doctor skips its hook bench (no test reads its timings)
        # T-4935: nor builds the native fast path of the tree under test (minutes under load, the live hooks' binary)
        if args[:2] in (("lane", "merge"), ("lane", "pick")) and getattr(self, "merge_reviewed", True):
            self._review_merging(args[2:], cwd)
            if getattr(self, "merge_checked", True) and "--unverified" not in args:
                self._check_merging(args[2:], cwd)
        e = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_INHIBITED="1", FOREMAN_DOCTOR_BENCH="0", FOREMAN_DOCTOR_BUILD="0")
        if hasattr(self, "tmp"):  # T-4845: the key setUp's patch gives; a bare case (no setUp) keeps the env's
            e["FORKCLI_KEYFILE"] = os.path.join(self.tmp, "selfgate.key")
            e["FORKCLI_KEYFILES"] = json.dumps(key_files(self.tmp))  # T-12484 round 4: critic's key too
            e["FORKCLI_KEYSHIM"] = KEY_SHIM  # T-10999: the folder fm_trusting.py gives each fm child it starts (setUp scrubs PYTHONPATH)
            # T-11020, T-11028, T-11056: every fm call carries the shim on PYTHONPATH, as its fm children do (fm_trusting): a
            # gate pass is keyed by the env it ran in (check_run's env_id), so a train, a land, a check and a close must all
            # run in one env, or a pass one records is a pass the next cannot reuse (giving it to land and train only broke
            # the closes after a train: AffectedGate, HandClose, SideTrees)
            e["PYTHONPATH"] = KEY_SHIM
        for k in ("FOREMAN_SHIP_AT", "SAMPO_SHIP_AT"):  # a ship's own test run: its pin names a commit a scratch repo lacks
            e.pop(k, None)
        e.pop("CLAUDE_CODE_SESSION_ID", None)  # tests may run inside a live Claude Code session
        e.pop("CLAUDE_CODE_BRIDGE_SESSION_ID", None)  # T-2443: its commits would carry this session's link
        self._isolate_state(e)  # T-3914: a state fallback marker never lands in the real home
        if args[:1] == ("which",):  # T-2371: fm which reads ~/.claude.json and bin folders: never this machine's
            e.update(HOME=os.path.join(self.tmp, "nohome"), CLAUDE_CONFIG_DIR=os.path.join(self.tmp, "nocc"))
        if args[:1] == ("doctor",) and {"--repair", "--fix"} & set(args):  # T-4935: its model fix writes ~/.claude, ~/.codex
            e.update(HOME=os.path.join(self.tmp, "nohome"))
        e.update(env or {})
        if not real_state:
            self.mark_harness(e.get("FOREMAN_HOME"))  # T-5378: the fixture runs only against a home this harness marked
        import forkcli  # T-3252: a fork of a warm Sampo, not a fresh interpreter; the same result
        p = forkcli.run(FM if real_state else FM_TRUSTING, args, cwd=cwd or self.repo, env=e, input=input,
                        timeout=timeout * busy_factor(), fixture_tmp=None if real_state else getattr(self, "tmp", None))
        if check and p.returncode != 0:
            raise AssertionError(f"fm {' '.join(args)} exited {p.returncode}\nstdout:{p.stdout}\nstderr:{p.stderr}")
        return p

    def _review_merging(self, ids, cwd):
        """T-5968: a lane merge holds a lane with no review at its tip (lanes.review_hold). A test of something else that
        merges a lane it never accepted gets the stamp `sampo lane accept` would have left, at the lane's tip now, unless
        the brief already carries a review stamp; a class that tests the hold sets `merge_reviewed = False`."""
        try:
            p = _core.find_project(cwd or self.repo)
            for tid in ids:
                b = _core.find_brief(p, tid) if tid.startswith("T-") else None
                if b and not (b.meta.get("accepted_tip") or b.meta.get("reviewed_tip")):
                    self.stamp_review(tid, cwd)
        except Exception as e:  # a fixture that is no project yet: the merge itself says so
            print(f"helpers._review_merging: no review stamped for {list(ids)}: {type(e).__name__}: {e}", file=sys.stderr)

    def _check_merging(self, ids, cwd):
        """T-4963: a merge or a pick by hand holds a lane with no green check at its tip (train.hand_hold). A test of something
        else that never ran the lane's check gets the record `sampo check --affected --hold` would have left at the tip now,
        unless the brief has a check of its own; a test of the hold sets `merge_checked = False`."""
        p = _core.find_project(cwd or self.repo)
        for tid in ids:
            b = _core.find_brief(p, tid) if p and tid.startswith("T-") else None
            if b and not b.meta.get("check_state") and (tip := self._lane_tip(p, b)):
                b.meta.update(check_state="green", check_tip=tip)
                _core.save_brief(p, b)

    @staticmethod
    def _lane_tip(p, b):
        return subprocess.run(["git", "-C", p.root, "rev-parse", "--verify", "-q",
                               f"{b.meta.get('lane_branch') or 'foreman/' + b.id}^{{commit}}"],
                              capture_output=True, text=True).stdout.strip()

    def stamp_review(self, tid, cwd=None):
        """T-5968: tid's accepted_tip stamped at its lane branch's tip now (what a merge reads), as `sampo lane accept`
        leaves it; nothing when the branch is not there."""
        p = _core.find_project(cwd or self.repo)
        b = _core.find_brief(p, tid)
        tip = self._lane_tip(p, b)
        if tip:
            b.meta["accepted_tip"] = tip
            _core.save_brief(p, b)
        return tip

    def stamp_check(self, tid):
        """T-4767: tid's own check recorded green at its lane branch's tip now, as `sampo lane accept` leaves it."""
        p = _core.find_project(self.repo)
        b = _core.find_brief(p, tid)
        b.meta.update(check_state="green", check_tip=self._lane_tip(p, b))
        _core.save_brief(p, b)

    def fm_ask(self, tid, *cats, session="sess-1", why="needs it", env=None, check=True, pin=None, flags=None):
        """fm ask the way a session runs it: PreToolUse sees the Bash command (trusted session id), then fm runs."""
        extra = ["--pin", pin] if pin else []
        cmd = f"fm ask {tid} {' '.join(cats + tuple(extra))} --why '{why}'"
        self.hook("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": cmd}, "session_id": session}, flags=flags)
        return self.fm("ask", tid, *cats, *extra, "--why", why, env=env, check=check)

    def fm_json(self, *args, **kw):
        return json.loads(self.fm(*args, "--json", **kw).stdout)

    def user_steer(self, words, date="2026-10-30"):
        """T-4845: a --cites that counts as the user's steer: `words` (20+ characters) recorded as the user's genuine
        prompt, signed with this test's key as the UserPromptSubmit hook signs one, and quoted by the cite."""
        from sampo import core as _c
        p = _c.find_project(self.repo) or _c.init_project(self.repo)
        _c.log_event(p, "prompt", data={"text": words, "mode": "default"}, seal=_c.prompt_sealer()[0])
        return f"user steer {date}: {words}"

    def typed(self, text, sid="sess-1", env=None):
        """T-4979: the UserPromptSubmit hook as a person at claude runs it, so the prompt is signed with this test's
        key and reads as genuine (core.genuine_prompts); hook() alone records it unsigned, as a program's."""
        # T-5938: a person's prompt inherits no unattended driver's markers (a worker's FOREMAN_DRIVE_TASK or the SDK's
        # entrypoint reads as headless, and a headless prompt is never a quote of the user's); test_hooks' prompt() drops them too
        return self.hook("UserPromptSubmit", {"prompt": text, "session_id": sid},
                         env=dict(env or {}, FOREMAN_NO_PROMPT_MAC="", FOREMAN_DRIVE_TASK="", FOREMAN_WORKER_OF="",
                                  CLAUDE_CODE_ENTRYPOINT=""), flags=[])

    def hook(self, event, payload, env=None, timeout=30, flags=None, nested=False):  # T-15213: a hang guard; 10 s was passed on a hosted runner
        e = dict(os.environ, FOREMAN_HOME=self.home, FOREMAN_HOOK_SLACK=str(busy_factor()),  # T-3366
                 FOREMAN_NO_PROMPT_MAC="1")  # T-4844: a hook process in a test never opens the account's real MAC key
        if hasattr(self, "tmp"):  # T-4845: it checks steers with the test's key; a bare case (no setUp) keeps the env's
            e["FORKCLI_KEYFILE"] = os.path.join(self.tmp, "selfgate.key")
            e["FORKCLI_KEYFILES"] = json.dumps(key_files(self.tmp))  # T-12484 round 4: critic's key too
            # T-11715: the hook runs in the env the fm calls run in: a gate pass is keyed by env_id (PYTHONPATH included),
            # so a hook-seen pass that the close's fm call (which carries the shim) cannot reuse was never reused
            e["FORKCLI_KEYSHIM"] = KEY_SHIM
            e["PYTHONPATH"] = KEY_SHIM
        e.pop("SAMPO_HOOK_SLACK", None)  # core.mirror_env would let it win over the value above
        self._isolate_state(e)  # T-3914: a hook's state fallback never lands in the real home either
        if hasattr(self, "tmp") and not str(e.get("HOME") or "").startswith(self.tmp + os.sep):
            e["HOME"] = os.path.join(self.tmp, "nohome")  # T-11019: the guard reads the account's state under HOME (~), as fm's which does
        e.pop("CLAUDECODE", None)  # T-4747: Claude Code's marker in a child's environment: a suite run under it is no nest
        e.pop("CLAUDE_CODE_SESSION_ID", None)  # T-9803: the suite's own session is not the one the payload names
        if hasattr(self, "tmp"):  # T-11333: the hook's env_id must match the fm call that reuses its pass (fm() gives the shim)
            e["PYTHONPATH"] = KEY_SHIM
        e.update(env or {})
        self.mark_harness(e.get("FOREMAN_HOME"))  # T-5378: the fixture runs only against a home this harness marked
        payload = dict({"session_id": "sess-1", "cwd": self.repo, "hook_event_name": event}, **payload)
        # T-1226: the hook asks which Claude Code runs it and how it was started; by default this test's process (a
        # fork of the warm server, as fm() calls are, whose parent reads as this test: T-3572), else a new stand-in
        if flags is None:
            import forkcli
            return forkcli.run(HOOK_TRUSTING, [event], cwd=payload["cwd"], env=e, input=json.dumps(payload),
                               fixture_tmp=getattr(self, "tmp", None),
                               timeout=timeout * busy_factor())  # T-1730: a hang guard, not a bench
        argv = [self.claude_stand_in(), "-c", RELAY, sys.executable, HOOK_TRUSTING, event, *flags]
        if nested:  # T-4747: that claude run by a python that another claude ran: a claude inside a claude (unbuffer claude …)
            argv = [self.claude_stand_in(), "-c", "import subprocess, sys; sys.exit(subprocess.run(sys.argv[1:]).returncode)", *argv]
        else:  # T-4747: the stand-in is the topmost claude the hook sees (a suite run from a Claude Code session has a real one above)
            e["PYTHONPATH"] = os.pathsep.join([self.chain_cut()] + ([e["PYTHONPATH"]] if e.get("PYTHONPATH") else []))
        return subprocess.run(argv,
                              input=json.dumps(payload), env=e, capture_output=True, text=True,
                              timeout=timeout * busy_factor(), cwd=payload["cwd"])

    def chain_cut(self):
        """T-4747: a folder with a sitecustomize that ends the hook's view of its process chain at the outermost stand-in
        claude. The hook counts a claude above its own Claude Code as a nested one, and a suite run from a Claude Code
        session (a builder's, the check's) has a real claude above every child, which no reparenting escapes (run.py's
        workers are subreapers). The hook's own code is untouched: only this test's child process loads the cut."""
        cut = os.path.join(self.tmp, "chain-cut")
        if not os.path.exists(os.path.join(cut, "sitecustomize.py")):
            os.makedirs(cut, exist_ok=True)
            with open(os.path.join(cut, "sitecustomize.py"), "w") as f:
                f.write(
                    "import subprocess, sys\n"
                    "def stand_in(pid):\n"
                    "    try:\n"
                    "        with open(f'/proc/{pid}/cmdline', 'rb') as f:\n"
                    "            return b'/stand-in/claude' in f.read()\n"
                    "    except OSError:\n"
                    "        r = subprocess.run(['ps', '-o', 'args=', '-p', str(pid)], capture_output=True, text=True)\n"
                    "        return '/stand-in/claude' in r.stdout\n"
                    "class Cut:\n"
                    "    def find_spec(self, name, path=None, target=None):\n"
                    "        if name != 'sampo.bus':\n"
                    "            return None\n"
                    "        sys.meta_path.remove(self)\n"
                    "        import importlib.util\n"
                    "        spec = importlib.util.find_spec(name)\n"
                    "        real = spec.loader.exec_module\n"
                    "        def run(mod):\n"
                    "            real(mod)\n"
                    "            orig = mod._chain\n"
                    "            def chain(pid, depth):\n"
                    "                out = orig(pid, depth)\n"
                    "                top = [i for i, (q, _) in enumerate(out) if stand_in(q)]\n"
                    "                return out[:top[-1] + 1] if top else out\n"
                    "            mod._chain = chain\n"
                    "        spec.loader.exec_module = run\n"
                    "        return spec\n"
                    "sys.meta_path.insert(0, Cut())\n"
                    # T-4845: python loads ONE sitecustomize, the first on PYTHONPATH (this cut, ahead of KEY_SHIM):
                    # the key shim rides along, or a hook process signs prompts with the account's key
                    + _KEY_SHIM_CODE)
        return cut

    def slow_start(self, delay=0.4):
        """T-1280: env for CI's slow interpreter start: every new Python process waits `delay` s (a sitecustomize)."""
        slow = os.path.join(self.tmp, "slow")
        os.makedirs(slow, exist_ok=True)
        with open(os.path.join(slow, "sitecustomize.py"), "w") as f:
            f.write(f"import time\ntime.sleep({delay})\n")
        return {"PYTHONPATH": slow}

    def claude_stand_in(self):
        """A process named claude that runs this python with its arguments: a shell script, whose shell stays the
        parent as npm's claude does (a link named claude to python reads as Python on macOS, whose framework
        python re-runs itself as Python.app's)."""
        path = os.path.join(self.tmp, "stand-in", "claude")
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write("#!/bin/sh\n'" + sys.executable.replace("'", "'\\''") + "' \"$@\"\n")
            os.chmod(path, 0o755)
        return path


ForemanTestCase = SampoTestCase  # T-2748: the old name, which most test files still import


class BuiltOnce:
    """T-4607: a mixin (put it before ForemanTestCase) for a class whose setUp ran fm init, exam gen and exam run in each
    of its tests (about 20 s apiece on a CI runner, 20 tests: the class hit run.py's 480 s kill). The class defines
    build(): it runs once, in the first test's setUp, in a fixed folder; its return value is `self.fixture` in every test.
    Each later test starts from a copy of that folder, put back at the same path, so absolute paths inside the built state
    (the exam's run folder, the repo path in the grades) stay true. self.home and self.repo are those fixed paths.
    The class runs as one job (run_whole, T-3166), as any class that shares a fixture does; tearDownClass removes it."""

    run_whole = True
    _built = None  # (root, fixture), per class

    def setUp(self):
        super().setUp()
        cls = type(self)
        work = None
        built = cls.__dict__.get("_built")
        if built is None:
            root = os.path.realpath(tempfile.mkdtemp(prefix="fm-built-", dir=OWN))  # T-4728
            atexit.register(shutil.rmtree, root, True)
            work = os.path.join(root, "work")
            os.makedirs(os.path.join(work, "fhome"))
        else:
            root = built[0]
            work = os.path.join(root, "work")
            shutil.rmtree(work, ignore_errors=True)
            shutil.copytree(os.path.join(root, "pristine"), work, symlinks=True)
        self.home, self.repo = os.path.join(work, "fhome"), os.path.join(work, "app")
        os.environ["FOREMAN_HOME"] = self.home  # the cleanup SampoTestCase.setUp registered puts the saved value back (T-4198)
        if built is None:
            git_repo(work)
            fixture = self.build()
            shutil.copytree(work, os.path.join(root, "pristine"), symlinks=True)
            cls._built = built = (root, fixture)
        self.fixture = copy.deepcopy(built[1])

    def build(self):
        raise NotImplementedError

    def restore(self, *paths):
        """Put each folder under the work root back to what the build left, in place (the same absolute path): what a
        rerun of the build's command would write there, without running it."""
        work = os.path.dirname(self.home)
        pristine = os.path.join(type(self).__dict__["_built"][0], "pristine")
        for path in paths:
            rel = os.path.relpath(path, work)
            if rel.startswith(os.pardir):
                raise ValueError(f"{path} is not under {work}")
            shutil.rmtree(path, ignore_errors=True)
            shutil.copytree(os.path.join(pristine, rel), path, symlinks=True)

    @classmethod
    def tearDownClass(cls):
        built = cls.__dict__.get("_built")
        if built:
            shutil.rmtree(built[0], ignore_errors=True)
            cls._built = None
        super().tearDownClass()


_SITE_BUILT = {}


def built_site():
    """T-14897: the site built once per test process, into a folder removed at exit, for the site tests that only read
    the output (each class built its own, one build a class). A test that changes the build keeps its own build."""
    if "out" not in _SITE_BUILT:
        root = tempfile.mkdtemp(prefix="site-built-", dir=OWN)
        atexit.register(shutil.rmtree, root, True)
        out = os.path.join(root, "o")
        p = subprocess.run([sys.executable, os.path.join(os.path.dirname(PLUGIN), "site", "build.py"), out],
                           capture_output=True, text=True, timeout=300)
        if p.returncode != 0:  # not an assert: python -O would strip it and let a failed build pass
            raise AssertionError(p.stderr)
        _SITE_BUILT["out"] = out
    return _SITE_BUILT["out"]


_EXAM_RUNS = {}  # T-6567: the verdicts of the exam's runs in this test process, by what was run and every byte it ran on


def shared_exam_checks(case, slow_t=2.0):
    """T-6567: for a test that calls the exam's functions in this process (not the fm CLI): a slow defect's check
    times out (5 s in production). A fixed slow check runs in about 0.05 s, so a 2 s limit gives the same verdict, and
    an identical work tree gets the verdict it got before, so each tree runs once per test process. Ends with the test."""
    from sampo import louhi
    orig = louhi._run

    def run(key, target, test_file, slow=False):
        h = hashlib.sha256(repr((sorted(key["commands"].items()), key.get("exec_t"), test_file, slow)).encode())
        for d, dirs, files in os.walk(target):
            dirs.sort()
            for f in sorted(files):
                h.update(os.path.relpath(os.path.join(d, f), target).encode())
                try:
                    with open(os.path.join(d, f), "rb") as fh:
                        h.update(fh.read())
                except OSError:
                    h.update(b"?")
        k = h.hexdigest()
        if k not in _EXAM_RUNS:
            _EXAM_RUNS[k] = orig(key, target, test_file, slow=slow)
        return _EXAM_RUNS[k]

    for name, value in (("_run", run), ("SLOW_T", slow_t)):
        patch = unittest.mock.patch.object(louhi, name, value)
        patch.start()
        case.addCleanup(patch.stop)


# T-1361: misbehaving fake runner CLIs. One small sh script per failure mode; each ends by itself in seconds even if
# nothing stops it, so a test that goes wrong fails instead of hanging.
FAKE_MODES = {
    "ok": "echo done\n",
    "hang": "exec sleep {secs}\n",  # no output at all
    "silent": "echo starting\nexec sleep {secs}\n",  # talks, then goes quiet mid-stream
    "tty-prompt": "printf 'Overwrite settings? (y/n) '\nexec sleep {secs}\n",  # asks and waits; no TTY is there to answer
    "garbage-json": "echo '{{\"type\": \"result\", \"result\": '\necho 'not json at all {{{{'\nexit 0\n",
    "usage-limit": "echo 'Claude usage limit reached. Your limit will reset at 5pm.'\nexec sleep {secs}\n",
    "fork-exit": "sleep {secs} &\nexit 0\n",  # a child outlives the parent, still holding the pipe
}


def fake_cli(dir_, name, mode, secs=20):
    """Write an executable fake `name` in dir_ that misbehaves as `mode` (FAKE_MODES); returns its path."""
    os.makedirs(dir_, exist_ok=True)
    path = os.path.join(dir_, name)
    with open(path, "w") as f:
        f.write("#!/bin/sh\n" + FAKE_MODES[mode].format(secs=secs))
    os.chmod(path, 0o755)
    return path
