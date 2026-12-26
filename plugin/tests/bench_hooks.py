#!/usr/bin/env python3
"""Hook latency benchmark: runs every fixture payload through hooks/hook N times in a scratch project.

Usage: bench_hooks.py [--runs N] [--json]. Exits 1 if any hook's p95 exceeds its budget (BUILD_PROMPT §2.8).
Explicit --loaded mode times the short PreToolUse fixture under 16 synthetic competitors, failing above 1 s wall p99.
Also imported by `fm doctor`. A quiet run also refreshes the machine-local reference record (reference.json under the
cache home, see record_path): the calibration's baseline on a busy box, written atomically, never in the repo.
"""
import contextlib
import json
import math
import os
import resource
import shutil
import signal
import stat
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.dirname(HERE)
HOOK = os.path.join(PLUGIN, "hooks", "hook")
FM = os.path.join(PLUGIN, "bin", "fm")
THINK_LEAD = "Think it through. "  # the THINK line's start (sampo's thoughts.LEAD; a test pins them equal): no sampo import here


def script_budget():
    """T-3132: the guard's script box, read by a child (-I), so the tree's code never runs in this timing process
    (a branch's fmguard could patch resource.getrusage or statistics.median and fake its own timings)."""
    code = "import sys; sys.path.insert(0, sys.argv[1]); import fmguard; print(fmguard._script_budget())"
    try:
        r = subprocess.run([sys.executable, "-I", "-c", code, os.path.join(PLUGIN, "lib")],
                           capture_output=True, text=True, timeout=30)
        v = float(r.stdout.strip().splitlines()[-1])
        return min(v, 5 * 0.2) if 0 < v < float("inf") else 0.2  # clamped: a branch can't loosen its own limit (as the guard's: T-4824)
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return 0.2  # the guard's default box


# T-1777: the script case is a hook plus the guard's CPU time box for one cold script read (an upper bound: T-4758, the
# bench's script now finishes inside it), so its budget is a hook's plus the box (300 left ~85 ms for startup, which load ate)
BUDGET_MS = {"default": 150, "MessageDisplay": 100}
BUDGET_MS["PreToolUse:Bash:script"] = BUDGET_MS["default"] + round(script_budget() * 1000)
# T-1192: a real-shaped build script (functions, case, quoting, substitutions, a heredoc) the guard reads when a command
# runs it (T-0275), rewritten before every run, so each run is a cold read, not a cached one. T-4758: a script the guard
# cannot read to the end inside its budgets is refused (exit 2); its read costs ~40 ms CPU a block (0.6 KB; it was
# quadratic: 8 blocks 1.9 s, 64 blocks 44 s, now 0.3 s and 2.5 s), and the case's latency budget is a hook's plus the
# guard's first budget (script_budget(), 0.2 s), so the case is the 4 blocks that fit in it: a script the guard reads
# to the end and allows, which is what doctor's "hook exit codes" expects (exit 0)
SCRIPT_BLOCKS = 4
SCRIPT_BLOCK = r'''
build_{n}() {{
  local target="${{1:-all}}" out="$BUILD_DIR/{n}"
  case "$target" in
    all|"") echo "building {n} into $out" ;;
    clean) rm -rf "$out" ;;
    *) printf 'unknown target: %s\n' "$target" >&2; return 1 ;;
  esac
  mkdir -p "$out" && cp -r "src/mod{n}" "$out/" 2>/dev/null || true
  for f in $(ls "$out" 2>/dev/null); do [ -f "$out/$f" ] && sha256sum "$out/$f" >> "$out/SUMS"; done
  cat > "$out/meta.json" <<EOF
{{"name": "mod{n}", "built": "$(date -u +%FT%TZ)", "target": "$target"}}
EOF
  VERSION="$(git describe --tags 2>/dev/null || echo 0.0.{n})" && export VERSION
}}
'''


def load_per_core(cgroup="/proc/self/cgroup", root="/sys/fs/cgroup"):
    """The machine's load over the cores this process may use: T-4018, a cgroup capped at 4 of 16 cores runs
    throttled at a machine load of 0.46 a core, so its cpu.max (the tightest up the tree) is the divisor."""
    cores = os.cpu_count() or 1
    try:
        with open(cgroup, encoding="utf-8") as f:
            path = f.read().strip().partition("::")[2] or "/"  # cgroup v2's one line
    except OSError:
        path = None
    while path:
        try:
            with open(os.path.join(root, path.lstrip("/"), "cpu.max"), encoding="utf-8") as f:
                quota, period = f.read().split()
            cores = min(cores, int(quota) / int(period)) if quota != "max" else cores
        except (OSError, ValueError, ZeroDivisionError):
            pass
        path = None if path == "/" else os.path.dirname(path)
    try:
        return os.getloadavg()[0] / max(cores, 0.01)
    except OSError:
        return 0.0


def within(wall_p95, cpu_p95, budget, load, cpu_p50=None, pressure=0.0, inflation=1.0):
    """T-0805: a quiet machine judges wall time (what the user waits); a busy one (load per core above 1) judges the
    hook's own CPU time, which a code regression (more imports, more work) raises. T-3821: by its median when given:
    load inflates CPU time's tail too (one commit at load 2.3 per core: SessionStart CPU p95 404, then 106 ms).
    T-4029: CPU pressure (the share of the last 10 s some task waited for a CPU) at PRESSURE_BUSY or more is busy too:
    the 1-minute load lags, and read under 1 a core at 51% pressure while the land stopped on a red base bench.
    T-12999 round 5: contention inflates CPU time as well, so a busy judgement divides the median by the inflation the
    reference loop measured (clamped to 1..INFLATION_MAX, so a busy machine loosens the budget at most 1.5x: a hook at
    2x its budget fails on any machine; see calibrate: the quiet record first, else the run's own minimum)."""
    busy = cpu_p50 if cpu_p50 is not None else cpu_p95
    if load > 1 or pressure >= PRESSURE_BUSY:
        return busy / clamp_inflation(inflation) <= budget
    return wall_p95 <= budget


PRESSURE_BUSY = 10.0  # percent; an idle desktop reads 0-2
INFLATION_MIN, INFLATION_MAX = 1.0, 1.5  # T-12999 round 5: the reference loop's inflation, clamped to this range. The cap
# bounds how far load can loosen a budget: at 1.5 a hook over budget by 2x or more fails on any box (review: at 2.0 a
# 300 ms hook on a 150 ms budget passed on a box whose reference loop read 2x slow)
RECORD_MS = (1.0, 1000.0)  # the reference loop is ~50 ms here; a record outside this range is not this machine's loop


def clamp_inflation(x):
    return min(INFLATION_MAX, max(INFLATION_MIN, float(x)))


def inflation_factor(reference_now, quiet):
    """T-12999 round 5: how much slower the reference loop runs now than on the quiet record (clamped); 1.0 without a
    record, so nothing is calibrated until a quiet run has measured one."""
    if quiet is None or not quiet > 0:
        return INFLATION_MIN
    return clamp_inflation(reference_now / quiet)


REFERENCE_MIN_SAMPLES = 16  # T-12999 round 6: fewer interleaved reference runs than this give no in-run minimum to trust


def calibrate(refs, quiet):
    """T-12999 round 6: (inflation, source) for a run. The quiet record is the first choice ("record": the run's
    reference median over it). A machine that never goes quiet never writes one, so without a record the run's own
    reference minimum is the baseline ("in-run min": median over minimum, with at least REFERENCE_MIN_SAMPLES runs and
    a nonzero minimum). Otherwise (1.0, "none"): the busy rule judges the hook's CPU time as it is."""
    if not refs:
        return INFLATION_MIN, "none"
    if quiet is not None and quiet > 0:
        return inflation_factor(statistics.median(refs), quiet), "record"
    low = min(refs)
    if len(refs) >= REFERENCE_MIN_SAMPLES and low > 0:
        return clamp_inflation(statistics.median(refs) / low), "in-run min"
    return INFLATION_MIN, "none"


def judge_row(budget, times, cpus, codes, refs, quiet, load, pressure):
    """One hook's row: the wall and CPU percentiles, the reference calibration, and whether it is within budget."""
    times, cpus = sorted(times), sorted(cpus)
    at = min(len(times) - 1, int(len(times) * 0.95))
    p95, cpu95, cpu50 = times[at], cpus[at], statistics.median(cpus)
    infl, source = calibrate(refs, quiet)
    return {"p50": round(statistics.median(times), 1), "p95": round(p95, 1), "cpu_p95": round(cpu95, 1),
            "cpu_p50": round(cpu50, 1),  # T-3131: the gate's steady basis
            "budget": budget, "load": round(load, 2), "pressure": pressure,
            "ok": within(p95, cpu95, budget, load, cpu50, pressure, inflation=infl),
            "inflation": round(infl, 2), "source": source,
            "reference": round(statistics.median(refs), 1) if refs else 0.0, "exit_codes": sorted(codes)}


def judged_with_retry(measure):
    """T-9449: measure() returns (row, refs). An over-budget row is measured once more and that second reading is its
    verdict, marked retried (first_p95 keeps the first): a busy box's one-off spike passes, a real regression is over
    budget both times and still fails."""
    row, refs = measure()
    if row["ok"]:
        return row, refs
    again, refs_again = measure()
    again.update(retried=True, first_p95=row["p95"])
    return again, refs_again


def record_path():
    """The machine-local quiet record: beside the bench's other state under the cache home, never in the repo (as
    core.py's scratch root: sampo-scratch-<uid>)."""
    base = os.environ.get("XDG_CACHE_HOME", "")
    if not os.path.isabs(base):  # the XDG spec: a relative XDG_CACHE_HOME is ignored (a record under the cwd is not ours)
        base = os.path.join(os.path.expanduser("~"), ".cache")
    return os.path.join(base, f"sampo-bench-{getattr(os, 'getuid', lambda: 0)()}", "reference.json")


def usable_reference(value):
    """True when value is a reference CPU p50 this machine's loop could take: a number in RECORD_MS."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and RECORD_MS[0] <= value <= RECORD_MS[1]


@contextlib.contextmanager
def _reference_dir(path, create=False):
    """Hold the reference directory throughout the operation, even if the cache path is replaced."""
    folder, name = os.path.split(path or record_path())
    if create:
        os.makedirs(folder, mode=0o700, exist_ok=True)
    directory = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(directory)
        if info.st_uid != os.getuid() or info.st_mode & 0o022:
            raise PermissionError("untrusted reference directory")
        yield directory, name
    finally:
        os.close(directory)


def read_record(path=None):
    """The quiet reference's CPU p50 in ms, or None when there is no usable record (missing, unreadable, not a number,
    or outside RECORD_MS: a planted 0.001 would clamp every busy run to the cap)."""
    try:
        with _reference_dir(path) as (directory, name):
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
            with os.fdopen(fd, "rb") as f:
                st = os.fstat(fd)
                if (not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o022
                        or st.st_nlink != 1 or st.st_size > 4096):
                    return None
                raw = f.read(4097)
                if len(raw) > 4096:
                    return None
                value = json.loads(raw)["reference_cpu_p50_ms"]
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        return None
    return float(value) if usable_reference(value) else None


def refresh_record(reference_p50, load, pressure, path=None):
    """Writes the quiet record, and only when the machine is quiet (load per core at most 1 and CPU pressure under
    PRESSURE_BUSY): True when written. A busy run leaves the record alone. The write goes through a temporary file in
    the record's own directory and os.replace, so a planted symlink at the record's path is replaced, never followed."""
    if load > 1 or pressure >= PRESSURE_BUSY or not usable_reference(reference_p50):
        return False
    try:
        with _reference_dir(path, create=True) as (directory, name):
            tmp = ".reference-" + os.urandom(12).hex() + ".tmp"
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    json.dump({"reference_cpu_p50_ms": round(float(reference_p50), 2)}, f)
                os.replace(tmp, name, src_dir_fd=directory, dst_dir_fd=directory)
            except BaseException:
                with contextlib.suppress(OSError):
                    os.unlink(tmp, dir_fd=directory)
                raise
        return True
    except OSError:
        return False


REFERENCE_CODE = "t = 0\nfor i in range(400000):\n    t += i * i % 7\n"  # T-12999 round 5: a fixed ~50 ms pure-Python loop


def reference_cpu_ms():
    """CPU ms the same interpreter spends starting and running REFERENCE_CODE (the children's CPU delta, so the startup
    counts too). Runs no external script: only sys.executable and a fixed code string."""
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    subprocess.run([sys.executable, "-c", REFERENCE_CODE], check=True, capture_output=True)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    return (r1.ru_utime - r0.ru_utime + r1.ru_stime - r0.ru_stime) * 1000


def _stage_error(res):
    if res.get("error"):
        return res["error"]
    if "runs" in res and (not res["runs"] or res.get("stage_rows") != res["runs"]):
        return "no measured calls or incomplete stage rows"
    return ""


def stage_ok(res, budget, sum_p50=None):
    """T-4950: (ok, why) for a stage_bench result. The stage clock is the hook's own wall time, so on a busy machine
    (within()'s rule: load per core over 1 or CPU pressure at PRESSURE_BUSY) it counts the waits for a CPU too: at load
    40-76 on 16 cores it turned lane checks red with no code cause. There the hook process's CPU p99 is judged instead,
    which a code regression still raises; a quiet machine judges the stage clock's total p99. `sum_p50` bounds state +
    parse + check at p50, judged only when quiet."""
    error = _stage_error(res)
    if error:
        return False, error
    busy = res["load"] > 1 or res["pressure"] >= PRESSURE_BUSY
    total, cpu = res["stages"]["total"]["p99"], res["cpu"]["p99"]
    if not within(total, cpu, budget, res["load"], pressure=res["pressure"]):
        return False, (f"hook CPU p99 {cpu} ms over {budget} ms (busy machine: load {res['load']}, pressure "
                       f"{res['pressure']}%)" if busy else f"stage clock total p99 {total} ms over {budget} ms")
    if sum_p50 is not None and not busy:
        got = sum(res["stages"][k]["p50"] for k in ("state", "parse", "check"))
        if got >= sum_p50:
            return False, f"state + parse + check stage p50 {got:.1f} ms, not under {sum_p50} ms"
    return True, ""


def cpu_pressure(cgroup="/proc/self/cgroup", root="/sys/fs/cgroup", system="/proc/pressure/cpu"):
    """T-4029: PSI's 'some avg10' for CPU, the higher of this process's cgroup and the machine's; 0 without PSI."""
    files = [system]
    try:
        with open(cgroup, encoding="utf-8") as f:
            files.append(os.path.join(root, (f.read().strip().partition("::")[2] or "/").lstrip("/"), "cpu.pressure"))
    except OSError:
        pass
    got = 0.0
    for path in files:
        try:
            with open(path, encoding="utf-8") as f:
                some = next(ln for ln in f if ln.startswith("some "))
            got = max(got, float(some.split("avg10=")[1].split()[0]))
        except (OSError, StopIteration, IndexError, ValueError):
            pass
    return got


# Drop both spellings before core normalizes the environment in any child.
# T-14694: nor the caller's terminal pane: a Stop records one, so the same benchmark took longer when started from tmux
SCRATCH_DROP = {"CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_BRIDGE_SESSION_ID", "SAMPO_HOME", "TMUX", "TMUX_PANE"} | {
    prefix + name for prefix in ("FOREMAN_", "SAMPO_")
    for name in ("PROJECT", "STATE", "SESSION_ID", "VERB_ID", "NO_BACKGROUND", "CALLS", "QUIET")
}


def _scratch_project(tmp):
    repo = os.path.join(tmp, "app")
    os.makedirs(os.path.join(repo, "src"))
    # T-4344: no background work, whatever the caller's environment: the measured UserPromptSubmit prompt is long
    # enough to start `fm exam steer expand` (a paid model call, recorded only in this scratch state, which is deleted)
    env = dict({k: v for k, v in os.environ.items() if k not in SCRATCH_DROP},
               HOME=tmp, FOREMAN_HOME=os.path.join(tmp, "fhome"), FOREMAN_NO_BACKGROUND="1")
    # an agent's shell has the write fence's python3 shim on PATH; Claude Code starts a hook without it, so its cost and
    # its mounts are no part of a measurement
    env["PATH"] = os.pathsep.join(d for d in env.get("PATH", os.defpath).split(os.pathsep)
                                  if not os.path.isfile(os.path.join(d, "fence.py")))
    if env.get("PYTHONPYCACHEPREFIX"):  # T-14694: the run's own folder, never the tree: a real hook is not compiled per call
        env.pop("PYTHONDONTWRITEBYTECODE", None)
    git_env = dict(env, GIT_AUTHOR_NAME="b", GIT_AUTHOR_EMAIL="b@x", GIT_COMMITTER_NAME="b", GIT_COMMITTER_EMAIL="b@x")
    for cmd in (["git", "init", "-q", "-b", "main", repo], ["git", "-C", repo, "commit", "-q", "--allow-empty", "-m", "i"]):
        subprocess.run(cmd, check=True, env=git_env)

    # T-4312: one interpreter for the 25 setup calls. Keep the measured commands cold and
    # the candidate CLI outside the timing process, even under a self-change comparison.
    seed = """
import sys
sys.path.insert(0, sys.argv[1])
from sampo import cli

def fm(*argv):
    result = cli.main(argv)
    if result:
        sys.exit(result)

fm("task", "new", "Benchmark task", "--type", "FIX", "--tier", "S", "--scope", "src/**")
fm("task", "step", "T-0001", "add", "reproduce")
fm("task", "step", "T-0001", "add", "fix")
fm("task", "ac", "T-0001", "add", "works")
fm("focus", "T-0001")
for i in range(10):
    fm("task", "new", f"queued {i}", "--type", "CLEAN", "--tier", "S")
    fm("capture", f"idea {i}")
"""
    subprocess.run([sys.executable, "-I", "-c", seed, os.path.join(PLUGIN, "lib")], cwd=repo, env=env,
                   check=True, capture_output=True, timeout=120)
    _write_script(repo, 0)
    return repo, env


def _write_script(repo, run):
    """The build script, new bytes each run (a comment carries the run number), so the guard reads it cold."""
    with open(os.path.join(repo, "src", "build.sh"), "w") as f:
        f.write(f"#!/bin/bash\n# run {run}\nset -euo pipefail\nBUILD_DIR=${{BUILD_DIR:-build}}\n"
                + "".join(SCRIPT_BLOCK.format(n=n) for n in range(SCRIPT_BLOCKS)) + 'build_0 "$@"\n')


def run_bench(runs=30, only=None):  # only: a predicate on fixture names (T-2359 times the guard's alone)
    if runs <= 0:  # T-4982: no samples and no project or hook setup
        return {}
    with open(os.path.join(HERE, "fixtures", "hook_payloads.json")) as f:
        fixtures = json.load(f)
    results = {}
    quiet = read_record()  # T-12999 round 5: the quiet reference as it stood before this run may refresh it
    refs_all, loads, psis = [], [], []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo, env = _scratch_project(tmp)
        env["CLAUDE_ENV_FILE"] = os.path.join(tmp, "envfile")
        for name, payload in fixtures.items():
            if only and not only(name):
                continue
            event = name.split(":")[0]
            body = json.dumps(dict({"session_id": "bench", "cwd": repo, "hook_event_name": event},
                                   **json.loads(json.dumps(payload).replace("{cwd}", repo))))
            budget = BUDGET_MS.get(name, BUDGET_MS.get(event, BUDGET_MS["default"]))

            def measure():
                times, cpus, codes, refs = [], [], set(), []
                for i in range(runs):
                    if name.endswith(":script"):
                        _write_script(repo, i)
                    refs.append(reference_cpu_ms())  # T-12999 round 5: interleaved, so both see the same load
                    t0, r0 = time.perf_counter(), resource.getrusage(resource.RUSAGE_CHILDREN)
                    p = subprocess.run([HOOK, event], input=body, capture_output=True, text=True, env=env, cwd=repo)
                    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
                    times.append((time.perf_counter() - t0) * 1000)
                    cpus.append((r1.ru_utime - r0.ru_utime + r1.ru_stime - r0.ru_stime) * 1000)
                    codes.add(p.returncode)
                load, pressure = load_per_core(), cpu_pressure()
                return judge_row(budget, times, cpus, codes, refs, quiet, load, pressure), refs

            row, refs = judged_with_retry(measure)
            results[name] = row
            refs_all.extend(refs)
            loads.append(row["load"])
            psis.append(row["pressure"])
    if refs_all:  # one write a run, and only when every fixture ran quiet (refresh_record checks the worst of them)
        refresh_record(statistics.median(refs_all), load=max(loads), pressure=max(psis))
    return results


ONE_LINE = "cd {repo} && df -h / | tail -n 1"  # T-4780: the short command whose PreToolUse hook the harness timed out


def _pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * q))] if xs else 0.0


STAGES = ("start", "imports", "state", "parse", "check", "rules", "asks", "snapshot", "after", "total")


def stage_summary(rows):
    """T-4824: {stage: {p50, p99, max}} over the hook's stage rows (ms). A stage no row carries is "n/a", not 0: a 0.0
    reads as a measured time, and the stage was not measured at all."""
    stages = {}
    for k in STAGES:
        xs = [r[k] for r in rows if isinstance(r.get(k), (int, float))]
        if xs:
            stages[k] = {"p50": round(statistics.median(xs), 1), "p99": round(_pct(xs, 0.99), 1), "max": round(max(xs), 1)}
        else:
            stages[k] = {"p50": "n/a", "p99": "n/a", "max": "n/a"}
    return stages


def fixed_tmp_dir():
    """T-4780: a fresh folder under /tmp: the hook writes its bench files only under fixed temp roots (never TMPDIR)."""
    return tempfile.mkdtemp(prefix="sampo-bench-", dir="/tmp" if os.path.isdir("/tmp") else None)


def _stop_group(proc):
    """End a child started with start_new_session and everything it started (a run.py's class subprocesses)."""
    import killguard  # T-5900: a stubbed Popen's pid must never reach killpg(1)
    killguard.install()
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(proc.pid, sig)
        except OSError:
            break
        try:
            proc.wait(timeout=30 if sig == signal.SIGTERM else 10)
            break
        except subprocess.TimeoutExpired:
            continue


def stage_bench(runs=200, command=ONE_LINE, entry="guard", beside=None, competitors=()):
    """T-4780: per-stage wall time (ms) of the PreToolUse hook for one short command, `runs` calls one after the other
    through the entry Claude Code runs (hooks/guard for Bash), in a scratch project. The hook writes its own stage clock rows
    (SAMPO_HOOK_STAGES); wall is timed here around the process. `beside`: test module names; a real
    `python3 plugin/tests/run.py <those>` runs while the calls are made (started here, stopped here when the calls are
    done; only the calls made while it ran are counted, so the figures are the hook's beside a test run and nothing
    else: no load of our own is made up). Returns {"wall", "cpu": {p50, p99, max}, "stages": {name: {p50, p99, max}},
    "runs" (counted), "load", "pressure"}."""
    test, error = None, ""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, tempfile.TemporaryDirectory(
            prefix="sampo-bench-", dir="/tmp" if os.path.isdir("/tmp") else None, ignore_cleanup_errors=True) as sink_dir:
        repo, env = _scratch_project(tmp)
        sink = os.path.join(sink_dir, "stages.jsonl")
        env["SAMPO_HOOK_STAGES"] = sink
        body = json.dumps({"session_id": "bench", "cwd": repo, "hook_event_name": "PreToolUse", "tool_name": "Bash",
                           "tool_input": {"command": command.format(repo=repo)}})
        if beside:
            # its own session, so the whole group can be stopped; SAMPO_SLOT=1 makes it a nested run (run.py never
            # waits on, or takes, the machine's real test slots for it)
            test = subprocess.Popen([sys.executable, os.path.join(HERE, "run.py"), *beside], cwd=os.path.dirname(PLUGIN),
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                                    env=dict(os.environ, SAMPO_SLOT="1"))
        wall, cpu, counted, load, pressure = [], [], [], 0.0, 0.0
        try:
            for _ in range(runs):
                if competitors and any(p.poll() is not None for p in competitors):
                    error = "loaded bench lost a competitor"
                    break
                t0, r0 = time.perf_counter(), resource.getrusage(resource.RUSAGE_CHILDREN)
                try:
                    call = subprocess.run([os.path.join(PLUGIN, "hooks", entry), "PreToolUse"], input=body,
                                          capture_output=True, text=True, env=env, cwd=repo, timeout=20)
                except subprocess.TimeoutExpired:
                    error = "PreToolUse timeout after 20 s"
                    break
                if call.returncode:
                    error = f"PreToolUse exit {call.returncode}"
                    break
                r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
                wall.append((time.perf_counter() - t0) * 1000)
                cpu.append((r1.ru_utime - r0.ru_utime + r1.ru_stime - r0.ru_stime) * 1000)
                counted.append(test is None or test.poll() is None)
                if not counted[-1]:  # a completed companion cannot overlap any later calls
                    break
                if len(wall) % 20 == 0:
                    load, pressure = max(load, load_per_core()), max(pressure, cpu_pressure())
        finally:
            if test is not None:
                _stop_group(test)  # also when it had finished: its leftover children
        try:
            with open(sink, encoding="utf-8") as f:
                rows = [json.loads(ln) for ln in f if ln.strip()]
        except (OSError, ValueError):
            rows = []
    if len(rows) == len(counted):  # one row per call, in order
        rows = [r for r, c in zip(rows, counted) if c]
    elif not error:
        error = "incomplete stage rows"
    if any(not isinstance(r, dict) or type(r.get("total")) not in (int, float)
           or not 0 <= r["total"] < math.inf for r in rows):
        error, rows = error or "invalid stage total", []
    wall, cpu = [x for x, c in zip(wall, counted) if c], [x for x, c in zip(cpu, counted) if c]
    out = {"runs": len(wall), "stage_rows": len(rows), "load": round(max(load, load_per_core()), 2),
           "pressure": max(pressure, cpu_pressure()), "stages": stage_summary(rows)}
    if error:
        out["error"] = error
    for name, xs in (("wall", wall), ("cpu", cpu)):
        out[name] = {"p50": round(statistics.median(xs), 1) if xs else 0.0, "p99": round(_pct(xs, 0.99), 1),
                     "max": round(max(xs), 1) if xs else 0.0}
    return out


def hook_modules(only=None):
    """T-3139: {fixture: [plugin files the hook's process imported]}, one untimed run per fixture, the hook entry
    dumping its sys.modules into the file SAMPO_HOOK_MODULES names (the gate's map of which diffs can slow a hook)."""
    with open(os.path.join(HERE, "fixtures", "hook_payloads.json")) as f:
        fixtures = json.load(f)
    got = {}
    sink_dir = fixed_tmp_dir()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo, env = _scratch_project(tmp)
        env["CLAUDE_ENV_FILE"] = os.path.join(tmp, "envfile")
        env["FOREMAN_NO_BACKGROUND"] = "1"  # T-3241: imports only; a late background writer raced the cleanup
        for name, payload in fixtures.items():
            if only and not only(name):
                continue
            event = name.split(":")[0]
            body = json.dumps(dict({"session_id": "bench", "cwd": repo, "hook_event_name": event},
                                   **json.loads(json.dumps(payload).replace("{cwd}", repo))))
            out = os.path.join(sink_dir, "modules.jsonl")
            if name.endswith(":script"):
                _write_script(repo, 0)
            files = set()
            for _attempt in range(3):  # T-3187: a hook child cut short under load writes no dump; measure again
                for _ in range(2):  # state-gated lazy imports show on a later run
                    subprocess.run([HOOK, event], input=body, capture_output=True, text=True, cwd=repo, timeout=120,
                                   env=dict(env, SAMPO_HOOK_MODULES=out))
                if os.path.isfile(out):
                    with open(out, encoding="utf-8") as fh:
                        for ln in fh:
                            files.update(json.loads(ln))
                    os.remove(out)
                if files:
                    break
            got[name] = sorted(files)
    shutil.rmtree(sink_dir, ignore_errors=True)
    return got


def injection_sizes():
    """Chars SessionStart and UserPromptSubmit inject in a scratch project (fm doctor's budget; T-2358: fm ship's
    record measures the shipped tree's hooks through --inject). T-2533: and the per-call notes of fixed payloads, a
    PreToolUse on Bash and a PostToolUse on Read and on Bash; 0 when the hook fails or adds no note."""
    import tempfile
    sizes = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo, env = _scratch_project(tmp)
        env["CLAUDE_ENV_FILE"] = os.path.join(tmp, "envfile")
        bash = {"tool_name": "Bash", "tool_input": {"command": "git status --short"}}
        for key, event, extra in (("SessionStart", "SessionStart", {"source": "startup"}),
                                  ("UserPromptSubmit", "UserPromptSubmit",
                                   {"prompt": "FIX: a\nFEATURE!: b\nCLEAN?: c\nCONTEXT: d"}),
                                  ("PreToolUse:Bash", "PreToolUse", bash),
                                  ("PostToolUse:Read", "PostToolUse",
                                   {"tool_name": "Read", "tool_input": {"file_path": "src/mod.py"}}),
                                  ("PostToolUse:Bash", "PostToolUse", bash)):
            payload = json.dumps(dict({"session_id": "doctor", "cwd": repo, "hook_event_name": event}, **extra))
            try:  # a hook that can't start or hangs measures 0, as fm doctor's own run had it
                out = subprocess.run([HOOK, event], input=payload, env=env, cwd=repo, capture_output=True, text=True,
                                     timeout=120).stdout
                ctx = json.loads(out)["hookSpecificOutput"]["additionalContext"]
                sizes[key] = len(ctx)
                if key == "UserPromptSubmit":  # T-4169: the note and the THINK line have their own limits (doctor's check)
                    lines = ctx.split("\n")
                    sizes["UserPromptSubmit note"] = len("\n".join(x for x in lines if not x.startswith(THINK_LEAD)))
                    sizes["UserPromptSubmit line"] = len("\n".join(x for x in lines if x.startswith(THINK_LEAD)))
            except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
                sizes[key] = 0
    return sizes


# T-5114: at 73fd8c79de the scratch medians were 3.09x, 2.15x and 3.37x bare Python.
# Leave at least a factor of two for differing Python builds, then confirm a miss in a second window.
CPU_PATHS = {
    "PreToolUse:Bash": ("pre_tool_use", os.path.join(PLUGIN, "hooks", "guard"), 8, {"command": "git status --short"}),
    "PostToolUse:Read": ("post_tool_use", HOOK, 6, {"file_path": "src/mod.py"}),
    "PostToolUse:Bash": ("post_tool_use", HOOK, 8, {"command": "git status --short"}),
}


def cpu_command(name):
    return [CPU_PATHS[name][1], name.split(":")[0]]


def _measured(path, offset, event, tool):
    """A skipped async hook also exits zero. Require this invocation's own CPU row."""
    kind = "hook_ms" if event == "PreToolUse" else "hook_cpu"
    try:
        with open(path, "rb", opener=lambda p, flags: os.open(p, flags | os.O_NOFOLLOW | os.O_NONBLOCK)) as f:
            f.seek(offset)
            for line in f.read(65536).splitlines():
                row = json.loads(line)
                if (isinstance(row, dict) and row.get("kind") == kind and row.get("event") == event
                        and row.get("tool") == tool and type(row.get("cpu")) in (int, float) and 0 < row["cpu"] < float("inf")):
                    return True
    except (OSError, ValueError, RecursionError):
        pass
    return False


def cpu_timer(repo, env):
    import speed_promises as sp
    bodies = {}
    for name, (_, _, _, tool_input) in CPU_PATHS.items():
        event, tool = name.split(":")
        bodies[name] = json.dumps(dict(hook_event_name=event, session_id="bench", cwd=repo, tool_name=tool,
                                       tool_input=tool_input, tool_response={}))

    def timer(name):
        argv = sp.BARE_ARGV if name == sp.BARE else cpu_command(name)
        if name != sp.BARE:
            event, tool = name.split(":")
            filename = "events.jsonl" if event == "PreToolUse" else "cpu.jsonl"
            path = os.path.join(env["FOREMAN_HOME"], "state", filename)
            try:
                offset = os.lstat(path).st_size
            except FileNotFoundError:
                offset = 0
        ms, proc = sp.run_cpu(argv, repo, env, payload=bodies.get(name))
        timer.spent += ms
        if proc.returncode:
            raise RuntimeError(f"{name} returned {proc.returncode} in the scratch project")
        if name != sp.BARE and not _measured(path, offset, event, tool):
            raise RuntimeError(f"{name} produced no fresh CPU measurement in the scratch project")
        return ms
    timer.spent = 0
    return timer


def cpu_check(timer, runs=5, factor=1):
    import speed_promises as sp
    from sampo import cpubudget
    budget = cpubudget.load()

    def check(names, n):
        limits = {name: {"max_ratio": CPU_PATHS[name][2] * factor} for name in names}
        return sp.check(limits, n, timer)

    rows = sp.settle(check(CPU_PATHS, runs), check)
    for row in rows:
        row["allowance_ms"] = cpubudget.allowance(CPU_PATHS[row["path"]][0], budget)
    return rows


def cpu_line(row):
    allowance = row["allowance_ms"]  # T-5114: None while the surface has no measured rate; the line still prints
    shown = "unmeasured (its surface has no measured rate)" if allowance is None else f"{allowance:.1f} ms"
    return (f'{row["path"]} p50 {row["median_cpu_ms"]:g} ms CPU, {row["ratio"]:.2f}x bare Python, '
            f'limit {row["max_ratio"]:g}x, allowance {shown}')


LOADED_LOOPS = 16
LOADED_BUDGET_MS = 1000
# A lost parent must not leave a busy process behind. These fixed jobs have no children.
_LOAD = "import time\nend = time.monotonic() + 30\nwhile time.monotonic() < end: pass"


def loaded_ok(res):
    """An explicit wall-time experiment, separate from the contention-adjusted stage_ok gate."""
    error = _stage_error(res)
    if error or not res.get("runs"):
        return False, error or "no measured calls"
    p50, p99 = res["wall"]["p50"], res["wall"]["p99"]
    if not 0 < p50 <= p99 < math.inf:
        return False, "invalid wall p50/p99"
    return p99 <= LOADED_BUDGET_MS, f"wall p50 {p50} ms, p99 {p99} ms (budget {LOADED_BUDGET_MS} ms)"


def loaded_bench(runs=60, loops=LOADED_LOOPS):
    """T-5730: opt-in only. Return no passing result if any competitor exited early."""
    if type(runs) is not int or not 1 <= runs <= 200 or type(loops) is not int or not 1 <= loops <= LOADED_LOOPS:
        raise ValueError("loaded bench requires 1..200 calls and 1..16 competitors")
    jobs = []
    try:
        for _ in range(loops):
            jobs.append(subprocess.Popen([sys.executable, "-I", "-S", "-c", _LOAD],
                                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        res = stage_bench(runs=runs, competitors=jobs)
        if any(job.poll() is not None for job in jobs) or res["runs"] != runs:
            res.setdefault("error", "incomplete loaded run")
    finally:
        for job in jobs:
            if job.poll() is None:
                job.terminate()
        for job in jobs:
            try:
                job.wait(timeout=2)
            except subprocess.TimeoutExpired:
                job.kill()
                job.wait()
    res.update(loops=loops, budget=LOADED_BUDGET_MS)
    res["ok"], res["why"] = loaded_ok(res)
    return res


def main():
    if "--loaded" in sys.argv:
        try:
            res = loaded_bench(int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 60)
        except (IndexError, ValueError, OSError) as e:
            print(f"loaded bench: {e}", file=sys.stderr)
            return 2
        print(json.dumps(res) if "--json" in sys.argv else
              f"PreToolUse beside {res['loops']} busy loops: {res['why']}, load {res['load']}, pressure {res['pressure']}%")
        return 0 if res["ok"] else 1
    if "--modules" in sys.argv:  # T-3139
        print(json.dumps(hook_modules()))
        return 0
    if "--stages" in sys.argv:  # T-4780: the one-line command's per-stage wall time
        mods = sys.argv[sys.argv.index("--beside") + 1:] if "--beside" in sys.argv else None  # modules to run beside
        res = stage_bench(int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 200, beside=mods)
        print(json.dumps(res))
        return int(bool(_stage_error(res)))
    runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 30
    if runs <= 0:
        print("--runs must be positive", file=sys.stderr)
        return 2
    res = run_bench(runs)
    if "--inject" in sys.argv:  # T-2358: fm ship's footprint record, both in one JSON
        print(json.dumps({"bench": res, "injected": injection_sizes()}))
    elif "--json" in sys.argv:
        print(json.dumps(res, indent=2))
    else:
        print(f"{'hook':<24}{'p50 ms':>8}{'p95 ms':>8}{'budget':>8}  exit")
        for k, v in res.items():
            retried = f"  retried (first p95 {v['first_p95']})" if v.get("retried") else ""  # T-9449
            print(f"{k:<24}{v['p50']:>8}{v['p95']:>8}{v['budget']:>8}  {v['exit_codes']}{'' if v['ok'] else '  OVER BUDGET'}{retried}")
        busy = max((v["load"] for v in res.values()), default=0)
        psi = max((v["pressure"] for v in res.values()), default=0)
        if busy > 1 or psi >= PRESSURE_BUSY:
            infl = max((v.get("inflation", 1.0) for v in res.values()), default=1.0)  # T-12999 rounds 5-6
            sources = sorted({str(v.get("source", "none")) for v in res.values()})  # "record" or "in-run min"
            print(f"machine busy (load {busy:.1f} per core, CPU pressure {psi:.0f}%): inflation {infl:.1f} "
                  f"(source {', '.join(sources)}) against the reference loop; judged by each hook's CPU time over "
                  "that, not wall time (T-0805, T-4029)")
    return 0 if all(v["ok"] for v in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
