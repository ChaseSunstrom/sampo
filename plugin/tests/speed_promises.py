#!/usr/bin/env python3
"""T-3272 (Moon C-001150): one table of speed promises for the hot CLI verbs and the hook budgets, and the check that holds them.

A verb's promise is a max ratio of its child CPU time to bare python's, measured in the same run. CPU, not wall time: on a
busy box a 100-300 ms verb queues behind the runnable tasks while bare python barely does, so wall ratios flake; the CPU
a child burns moves with the work it does (more imports, more code) and barely with the load. The hook half is
bench_hooks' own budgets (BUDGET_MS), read at call time, never copied here.

Two windows decide. The first round of each check is warmup and is dropped. A row over its promise is measured again in
a window nine runs long, and fails only if it is still over there.

Usage: speed_promises.py [--runs N]. Exits 1 when a promise breaks in both windows, printing its numbers.
"""
import contextlib
import os
import resource
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench_hooks  # noqa: E402

BARE = "bare python"  # the key of the same-run baseline (a bare interpreter start)
BARE_ARGV = [sys.executable, "-c", "pass"]
SCRATCH_DROP = bench_hooks.SCRATCH_DROP
SECOND_RUNS = 9  # the second window, for the rows over their promise in the first

# argv follows `fm` in the scratch project bench_hooks builds (T-0001 is focused there). Each max_ratio is ~2x the worst
# CPU ratio of three measured runs on the loaded shared box (load 100-250): next 8.6-9.7x, task show 8.2-8.3x,
# state 8.9-9.6x, which 21.1-21.8x. T-5028 added the hot read verbs, measured the same way (three runs of five):
# status 9.6-10.0x, task list 6.5-7.2x, queue 6.8-7.4x, given the same ~2x room, not a tight 25%: the ratio moves
# with the box's bare-python start, and a promise that flakes is turned off, not kept.
PROMISES = {
    "sampo next": {"argv": ["next"], "max_ratio": 20},
    "sampo task show": {"argv": ["task", "show", "T-0001"], "max_ratio": 17},
    "sampo state": {"argv": ["state"], "max_ratio": 20},
    "sampo which": {"argv": ["which", "check"], "max_ratio": 44},
    "sampo status": {"argv": ["status"], "max_ratio": 20},
    "sampo task list": {"argv": ["task", "list"], "max_ratio": 15},
    "sampo queue": {"argv": ["queue"], "max_ratio": 15},
    # T-5110: the rest of cpu_budget.json's hot_verbs (a hot verb with no row fails test_verb_budgets, naming it)
    "sampo task set": {"argv": ["task", "set", "T-0001", "priority=normal"], "max_ratio": 14},
    "sampo task evidence": {"argv": ["task", "evidence", "T-0001", "--step", "1", "--run", "true"], "max_ratio": 15},
    "sampo lane list": {"argv": ["lane", "list"], "max_ratio": 18},
    "sampo lease take": {"argv": ["lease", "take", "src/build.sh"], "max_ratio": 12},
    "sampo outline": {"argv": ["outline", "src/mod.py"], "max_ratio": 11},
    "sampo sym": {"argv": ["sym", "src/mod.py:work"], "max_ratio": 12},
}


def missing_hot_verbs(hot, promises=None):
    """T-5110: the hot verbs (cpu_budget.json hot_verbs, each a list of argv words) that no promise row covers: a row
    covers a verb when its argv starts with the verb's words. Each is returned as the words a person types."""
    argvs = [p["argv"] for p in (PROMISES if promises is None else promises).values()]
    return [" ".join(v) for v in hot if not any(a[:len(v)] == list(v) for a in argvs)]
# path -> the bench_hooks fixture it times; "Stop" takes bench_hooks' default budget, "MessageDisplay" its own
HOOK_PROMISES = {"hook default": "Stop", "hook MessageDisplay": "MessageDisplay"}
HOOK_BUDGETS = ("default", "MessageDisplay")  # keys of bench_hooks.BUDGET_MS the hook promises read


def hook_budgets():
    """The hook half of the table: bench_hooks' budgets in ms, read now (a change there moves these)."""
    return {f"hook {k}": bench_hooks.BUDGET_MS[k] for k in HOOK_BUDGETS}


def scratch_env(env, home):
    """The env a verb runs in: the developer's session and project pointers dropped, detached writers off (they outlive
    the temp dir), HOME at the scratch so `which` reads no ~/.claude.json and no skills."""
    return dict({k: v for k, v in env.items() if k not in SCRATCH_DROP}, HOME=home, FOREMAN_NO_BACKGROUND="1")


@contextlib.contextmanager
def scrubbed_environ(home):
    """os.environ replaced by scratch_env for the block; bench_hooks' children inherit it."""
    saved = dict(os.environ)
    os.environ.clear()
    os.environ.update(scratch_env(saved, home))
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(saved)


def scratch_project(tmp):
    """The scratch project the verbs run in. Its setup runs scrubbed too, so the developer's project is never touched."""
    with scrubbed_environ(tmp):
        repo, env = bench_hooks._scratch_project(tmp)
    with open(os.path.join(repo, "src", "mod.py"), "w") as f:  # T-5110: what `sampo outline` and `sampo sym` read
        f.write("def work(n):\n    return n + 1\n\n\nclass Box:\n    def open(self):\n        return work(1)\n")
    return repo, scratch_env(env, tmp)


def run_cpu(argv, cwd, env, timeout=120, *, payload=None):
    """Run argv to the end; return (the child's CPU ms, CompletedProcess). RUSAGE_CHILDREN counts only the children this
    process has waited for, so a detached writer that outlives the call is not charged to the verb."""
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    p = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout, input=payload)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return (after.ru_utime - before.ru_utime + after.ru_stime - before.ru_stime) * 1000, p


RUNNER_MIN, RUNNER_MAX = 1.0, 3.0  # the runner factor's bounds: never tighter than the dev box, never more than 3x slack
CALIB_N = 2_000_000  # the calibration loop: pure python, the same work every run
CALIB_REF_MS = 80.0  # ponytail: the loop's CPU ms on the dev box is an unmeasured estimate; set SAMPO_CALIB_REF_MS to the measured value


def calibrate_ms(loops=3):
    """CPU ms of the fixed calibration loop, the best of `loops` short runs: noise only ever makes a run read slow."""
    best = None
    for _ in range(loops):
        t = time.process_time()
        x = 0
        for i in range(CALIB_N):
            x += i
        ms = (time.process_time() - t) * 1000
        best = ms if best is None else min(best, ms)
    return best


def runner_factor(env, calib=None):
    """T-4137: how much slower this box is than the dev box, from the calibration loop, bounded to [1, 3]. Off CI it is 1:
    the budget stays the promise. On a hosted runner the hook budgets scale by it, so runner noise does not fail them, and
    a real regression of more than 3x the budget still fails there. Only GITHUB_ACTIONS exactly "true" counts as a hosted
    runner (T-7370): a developer's shell that sets any other value keeps the promise. The loop is looked up at call time
    (T-9302): a default bound at import would ignore a replaced calibrate_ms."""
    if env.get("GITHUB_ACTIONS") != "true":
        return 1.0
    calib = calibrate_ms if calib is None else calib
    try:  # the measured reference loop, read here so a dev box can set it without a code edit
        ref = float(env.get("SAMPO_CALIB_REF_MS") or CALIB_REF_MS)
    except ValueError:
        ref = CALIB_REF_MS
    if ref <= 0:  # a zero or negative value would divide by zero: keep the estimate
        ref = CALIB_REF_MS
    return min(RUNNER_MAX, max(RUNNER_MIN, calib() / ref))


def check(promises, runs, timer):
    """One row per promise. Each round times bare python, then every verb, so a load swing reaches them all alike. The
    first round is warmup and is dropped; the median of the `runs` measured calls is taken per path, and the ratio is the
    verb's median over the same run's bare median. timer(key) -> CPU ms for key BARE or a promise name."""
    samples = {key: [] for key in (BARE, *promises)}
    for rnd in range(runs + 1):
        for key in samples:
            ms = timer(key)
            if rnd:
                samples[key].append(ms)
    bare = statistics.median(samples[BARE])
    rows = []
    for name, p in promises.items():
        med = statistics.median(samples[name])
        ratio = med / bare if bare > 0 else float("inf")
        rows.append({"path": name, "median_cpu_ms": round(med, 1), "bare_cpu_ms": round(bare, 1), "ratio": ratio,
                     "max_ratio": p["max_ratio"], "ok": ratio <= p["max_ratio"], "window": 1})
    return rows


def hook_check(runs=5, labels=None, factor=1.0):
    """Hook rows: bench_hooks.run_bench times each fixture in its own scratch project, and each row is judged against its
    budget here (bench_hooks.within: wall p95, or the CPU median on a busy box). labels: the paths to time (default all).
    factor: the runner factor (runner_factor), which scales each budget."""
    want = [p for p in HOOK_PROMISES if labels is None or p in labels]
    fixtures = {HOOK_PROMISES[p] for p in want}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as home, scrubbed_environ(home):
        res = bench_hooks.run_bench(runs, only=lambda name: name in fixtures)
    budgets = hook_budgets()
    rows = []
    for p in want:
        r = res[HOOK_PROMISES[p]]
        budget = budgets[p] * factor
        rows.append({"path": p, "p95_ms": r["p95"], "cpu_p95_ms": r["cpu_p95"], "budget_ms": budget, "load": r["load"],
                     "factor": factor,
                     "ok": bench_hooks.within(r["p95"], r["cpu_p95"], budget, r["load"], r.get("cpu_p50"),
                                              r.get("pressure", 0.0)),  # T-4056: as run_bench judged it (T-4029)
                     "window": 1})
    return rows


def settle(rows, measure):
    """The two-window decision: the rows over their promise are measured again, SECOND_RUNS long, and fail only if they
    are still over. measure(names, runs) returns fresh rows for those paths; the rest keep the first window's."""
    failing = [r["path"] for r in rows if not r["ok"]]
    if not failing:
        return rows
    first = {r["path"]: r for r in rows}
    again = {r["path"]: dict(r, window=2, first=first[r["path"]]) for r in measure(failing, SECOND_RUNS)}
    return [again.get(r["path"], r) for r in rows]


def report(rows):
    """The paths over their promise, each with its numbers; empty when every promise holds."""
    out = []
    for r in rows:
        if r["ok"]:
            continue
        if "budget_ms" in r:
            line = f"{r['path']}: p95 {r['p95_ms']:g} ms over its {r['budget_ms']:g} ms budget"
            if r.get("factor", 1.0) != 1.0:
                line += f" (runner factor {r['factor']:g}, unscaled {r['budget_ms'] / r['factor']:g} ms)"
            if "first" in r:
                line += f"; both windows: {r['first']['p95_ms']:g} ms, then {r['p95_ms']:g} ms"
            out.append(line)
        else:
            out.append(f"{r['path']}: {r['ratio']:.1f}x bare python (promise {r['max_ratio']:g}x; "
                       f"median {r['median_cpu_ms']:g} ms CPU vs bare {r['bare_cpu_ms']:g} ms)")
    return "\n".join(out)


def live_timer(repo, env, promises):
    """A timer that runs the real verb in the scratch project. A verb that fails is an error, not a fast pass."""
    def timer(key):
        argv = BARE_ARGV if key == BARE else [sys.executable, bench_hooks.FM, *promises[key]["argv"]]
        cpu, p = run_cpu(argv, repo, env)
        if p.returncode:
            raise RuntimeError(f"{key} exited {p.returncode} in the scratch project: {p.stderr[-300:]}")
        return cpu
    return timer


def main():
    runs = max(1, int(sys.argv[sys.argv.index("--runs") + 1])) if "--runs" in sys.argv else 5
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo, env = scratch_project(tmp)
        timer = live_timer(repo, env, PROMISES)
        rows = settle(check(PROMISES, runs, timer), lambda names, n: check({k: PROMISES[k] for k in names}, n, timer))
    factor = runner_factor(os.environ)
    rows += settle(hook_check(runs, factor=factor), lambda labels, n: hook_check(n, labels, factor=factor))
    for r in rows:
        mark = "ok" if r["ok"] else "OVER"
        if "budget_ms" in r:
            print(f"{r['path']:<24}p95 {r['p95_ms']:>8.1f} ms  budget {r['budget_ms']:g} ms  {mark}  window {r['window']}")
        else:
            print(f"{r['path']:<24}{r['ratio']:>8.1f}x  promise {r['max_ratio']:g}x  {mark}  window {r['window']}")
    bad = report(rows)
    if bad:
        print(bad)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
