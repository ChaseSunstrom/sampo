"""fm doctor: Sampo self-check (BUILD_PROMPT §12). Each check returns a Result; FAIL makes the command exit 1."""
import fnmatch
import functools
import glob
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from sampo import core as c
from sampo import flake_forecast
from sampo import py
from sampo import serve
from sampo import setup
from sampo import skillfollow
from sampo.mapmerge import LINE_CHARS as MAP_LINE_CHARS

PLUGIN = c.PLUGIN_ROOT
RULES_MAX, BLOCK_MAX, ALWAYS_ON_MAX = 80, 5, 120
DESCRIPTIONS_MAX = 6000  # chars (~1.5k tokens) of skill/agent/command descriptions, loaded in every session
def skill_max():
    """Chars of one SKILL.md body: loaded whole whenever the skill runs. T-14124: the skill_body part of
    plugin/data/lead-context-budget.json, the one number test_docs measures against (it was a second, looser 10000)."""
    with open(os.path.join(c.PLUGIN_ROOT, "data", "lead-context-budget.json"), encoding="utf-8") as f:
        return int(json.load(f)["parts"]["skill_body"]["bytes"])
# T-5601: a lean skill's SKILL.md is a stub that a compaction re-attaches whole; its steps live in references/procedure.md
LEAN_SKILLS = {"brainstorm": 2500, "directions": 3000}  # chars of the stub, by skill folder name
RULES_CHARS_MAX = 6400  # T-1279: the reply format moved in from the output style; chars (~1.5k tokens) of always-on rules: denser lines cost as much as more lines
CTX_BUDGET, PROMPT_BUDGET = 1500, 400  # fmhooks' own (T-2589: a test pins them equal)
LINE_BUDGET = 300  # the THINK line's own limit (T-4169), pinned to thoughts.MAX_LINE by a test; beside the note's 400, never in it
READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "WebFetch", "WebSearch",
                   # T-15049: Sampo's own tool that runs read cards only (mcp.py): the agents' search where Claude Code has no Grep
                   "mcp__plugin_sampo_sampo__card_call"}
EDITING_AGENTS = {f"{a}.md": {"Edit", "Write", "Bash"}  # T-0234, T-5681: bounded exceptions, each in its own worktree
                  for a in (*c.EDITING_AGENTS, "reproducer")}  # T-0608: the failing test, on its lane branch (not in the confine set yet)
EDITING_AGENTS["worker.md"] = {"Write"}  # T-10544: writes files into its own task folder only (the guard of T-10547 holds it there); no Edit, no Bash
EXPECTED_EXIT = {"PreToolUse:Bash:block": [2], "TaskCompleted": [2]}  # fixtures that are designed to block
SCRIPTS = ["install.sh", "setup-plugins.sh", "configure-repo.sh", "reset-claude.sh", "plugin/uninstall.sh"]


@dataclass
class Result:
    name: str
    status: str  # PASS | WARN | FAIL
    detail: str = ""
    ms: int | None = None  # T-2279: the check's wall time; None when it wasn't measured


DISK = "disk"  # T-4658: check_disk's result name; a train's late matcher reads its line by this name


def result_line(r):
    """T-4658: one line of sampo doctor's report. The train's late matcher (train._machine_patterns) is built from this
    rendering, so the line it reads can't drift from the one doctor prints."""
    return f"{r.status:4}  {r.name:<20} {r.detail}"


def _load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError, RecursionError):
        return None


def _read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def _run(cmd, timeout=120, **kw):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)
    except (OSError, subprocess.SubprocessError) as e:
        return subprocess.CompletedProcess(cmd, 127, "", str(e))


# ---------------------------------------------------------------- individual checks

def check_settings_json(paths):
    bad, checked = [], 0
    for p in paths:
        if not os.path.exists(p):
            continue
        checked += 1
        try:
            with open(p, encoding="utf-8") as f:
                json.load(f)
        except ValueError as e:
            bad.append(f"{p}: {e}")
    return Result("settings json", "FAIL" if bad else "PASS", "; ".join(bad) or f"{checked} file(s) valid")


def check_hook_scripts(plugin=PLUGIN):
    hooks = (_load_json(os.path.join(plugin, "hooks", "hooks.json")) or {}).get("hooks") or {}
    problems, cmds = [], set()
    for groups in hooks.values():
        for g in groups:
            for h in g.get("hooks", []):
                cmds.add(h.get("command", "").replace("${CLAUDE_PLUGIN_ROOT}", plugin))
    for extra in ("bin/fm", "hooks/statusline", "hooks/subagent-statusline"):
        cmds.add(os.path.join(plugin, extra))
    for cmd in sorted(cmds):
        if not os.path.exists(cmd):
            problems.append(f"missing {cmd}")
        elif not os.access(cmd, os.X_OK):
            problems.append(f"not executable {cmd}")
    if not hooks:
        problems.append("hooks.json has no hooks")
    return Result("hook scripts", "FAIL" if problems else "PASS", "; ".join(problems) or f"{len(cmds)} executables OK")


def check_write_fence(state_dir=None):
    """T-13242: whether the run-time write fence works here (its probe is cached per boot). Off names the reason, and the
    hook then rewrites no command: those runs keep the static guard alone (no bwrap, or no user namespaces)."""
    try:
        from sampo import fence
        on, why, _ = fence.status(state_dir)
    except Exception as e:
        return Result("write fence", "WARN", f"could not tell ({type(e).__name__}); commands run unfenced")
    if on:
        return Result("write fence", "PASS", "on: Claude-run Python cannot write Sampo's state or the trunk plugin")
    return Result("write fence", "WARN", f"write fence off: {why}; commands run with the static guard alone")


def check_fast_path(plugin=PLUGIN, cargo=None):
    """T-3608: whether the native sampo-fast binary is installed and current. Reads only; it never builds (doctor
    --repair and --fix do). Without cargo, "missing" is the normal case (the Python hook decides, about 32 ms a call):
    PASS. A missing binary with cargo at hand, or a stale one, is a WARN: the Python hook still decides either way."""
    t0 = time.perf_counter()
    try:  # the import and the cargo search too: a check that can't read is a finding, never a crash
        from sampo import fastbuild
        state, why = fastbuild.status(plugin, cargo)
        have = cargo if cargo is not None else fastbuild.find_cargo()
        marker = fastbuild.marker_in_effect(default=os.path.join(c.foreman_home(), "state")) if state == "ok" else ""
    except Exception as e:
        return Result("native fast path", "WARN", f"could not tell ({type(e).__name__}); the Python hook stays")
    ms = int((time.perf_counter() - t0) * 1000)
    if marker:  # read only: the file is core.state_fallbacks' to remove (restore_default_state), never doctor's
        return Result("native fast path", "WARN", f"installed but deferring every call: a state-fallback marker at {marker} "
                      "makes sampo-fast hand each one to the Python hook (it is written while the default state folder is "
                      "unwritable and removed when it is writable again; sampo doctor --restore-state)", ms)
    bad, (decided, reads) = state == "stale" or (state == "missing" and bool(have)), (0, 0)
    if state != "missing":
        decided, reads = _fast_reads(plugin)
    if state == "ok" and reads >= FAST_READS_MIN and not decided:
        return Result("native fast path", "WARN", f"installed and current, but it decided none of the last {reads} Reads: something "
                      "in their input or this machine makes it hand every call to the Python hook (main.rs allow() names the cases)", ms)
    did = f"; it decided {decided} of the last {reads} Reads since it was built" if reads else ""
    return Result("native fast path", "WARN" if bad else "PASS", f"{state}: {why}{did}", ms)


FAST_READS_MIN = 50  # fewer Reads since the build say nothing: a few in a row can be ones it leaves to Python


def _fast_reads(plugin):
    """(those sampo-fast decided, all) of the Reads since this binary was built, in the event log's last 5,000 rows: its effect,
    whatever keeps it from having one (for 23 days in 2026 nothing said that it decided no call)."""
    built = str((_load_json(os.path.join(plugin, "native", "sampo-fast.src")) or {}).get("built") or "")
    rows = [e for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), 5000)
            if e.get("kind") == "hook_ms" and e.get("event") == "PreToolUse" and e.get("tool") == "Read" and str(e.get("ts") or "") >= built]
    return sum(e.get("fast") is True for e in rows), len(rows)


def _fix_fast_path():
    from sampo import fastbuild
    return fastbuild.repair()[1]


def _recheck_fast_path():
    return check_fast_path().status == "PASS"


PSI_CPU = "/proc/pressure/cpu"


def busy():
    """'cpu pressure P%' when tasks waited for a CPU at least 10% of the last 10 s (T-1219: the 1-minute load lags a
    sudden burst, such as the test suite starting), else 'load L on N cores' when that passes the core count, else
    None (T-0367)."""
    try:
        with open(PSI_CPU, encoding="ascii") as f:
            some = float(f.readline().split("avg10=", 1)[1].split()[0])
        if some >= 10:
            return f"cpu pressure {some:.0f}%"
    except (OSError, ValueError, IndexError):
        pass
    try:
        load, cores = max(os.getloadavg()[:2]), os.cpu_count() or 1  # T-3982: the 1- or 5-minute load, whichever is higher
    except (OSError, AttributeError):
        return None
    # T-3814: the SLO row's bar (SLO_LOAD per CPU): over it a hook's p95 measures the machine, not the hook
    return f"load {load:.1f} on {cores} cores" if load > cores * SLO_LOAD else None


def bench_runs(busy):
    """A busy machine runs each fixture once: the exit codes still count, the timings wouldn't."""
    return 1 if busy else 5


def _over_budget(bench):
    """T-6681 review: the fixtures of a bench run over their budget, named as check_hook_latency and hook_over report them."""
    return [f"{k} p95 {v['p95']}ms > {v['budget']}ms" for k, v in bench.items() if not v["ok"]]


def check_hook_latency(bench, busy=None):
    if busy:
        return Result("hook latency", "WARN", f"not measured: {busy} (run plugin/tests/bench_hooks.py when it's idle)")
    # T-4982: no observed exit means no timing sample. Keep a zero budget with real samples,
    # and leave missing exits for the independent exit-code check.
    timed = {k: v for k, v in bench.items() if v.get("exit_codes") != []}
    missing = sorted(bench.keys() - timed.keys())
    over = _over_budget(timed)
    worst = max((v["p95"] for v in timed.values()), default=0)
    prefix = "" if missing else "all "
    detail = "; ".join(over) or (f"{prefix}{len(timed)} fixtures, worst p95 {worst} ms" if timed else "not measured")
    if missing or not timed:
        detail += "; no data for " + (c.joinmore(missing, 4) or "any fixture")
    return Result("hook latency", "FAIL" if over else "WARN" if missing or not timed else "PASS", detail)


SLO_LOAD = 0.5  # T-2933: load per CPU under which a hook run is calm enough for the SLO row to judge
SLO_RUNS = 200 # T-0486: the recent PreToolUse runs the SLO judges (state/events.jsonl, hook_ms)


def _p95(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(len(xs) * 0.95))]  # as bench_hooks takes it


def hook_p95(runs=60, spread=False):
    """T-2359: the guard's PreToolUse p95 in ms (the worst PreToolUse fixture, scripts aside; CPU time on a loaded
    machine, as bench_hooks' own budget check does), the median of three bench_hooks runs of only those fixtures, to
    one decimal; None where the bench isn't installed. spread (T-2727): (median, the three runs' max minus min), the
    measurement's own noise, so a ratchet can tell a rise from it."""
    try:
        if os.path.join(PLUGIN, "tests") not in sys.path:
            sys.path.insert(0, os.path.join(PLUGIN, "tests"))
        import bench_hooks
    except Exception:
        return None
    pre = lambda k: k.split(":")[0] == "PreToolUse" and not k.endswith(":script")  # noqa: E731
    vals = []
    for _ in range(3):
        got = [v["cpu_p95"] if v.get("load", 0) > 1 else v["p95"] for v in bench_hooks.run_bench(runs, only=pre).values()]
        vals += [max(got)] if got else []
    med = round(sorted(vals)[len(vals) // 2], 1) if vals else None
    return (med, round(max(vals) - min(vals), 1)) if spread and vals else med


def hook_over(runs=3):
    """T-6681 review: the hook bench run now, as check_hook_latency judges it: the fixtures over their budget ([] when
    none, or when the bench isn't installed). A gate reads its timing here, never from a test's own output."""
    try:
        if os.path.join(PLUGIN, "tests") not in sys.path:
            sys.path.insert(0, os.path.join(PLUGIN, "tests"))
        import bench_hooks
    except Exception:
        return []
    try:
        return _over_budget(bench_hooks.run_bench(runs))
    except Exception:  # T-6681 review: a bench that cannot run is no timing: the red stands, the gate does not crash
        return []


def check_hook_slo():
    """T-0486: the guard's real latency, from the hooks' own timings, against bench_hooks' budget; over it, the Sampo
    revision where it rose (the first whose own p95 is over, after one under). In-process time: import time isn't in it."""
    try:
        if os.path.join(PLUGIN, "tests") not in sys.path:
            sys.path.insert(0, os.path.join(PLUGIN, "tests"))
        import bench_hooks
        slo = bench_hooks.BUDGET_MS["default"]
    except Exception:  # an install without the tests folder
        slo = 150
    allruns = [e for e in c.tail_jsonl(os.path.join(c.state_dir(), "events.jsonl"), 20000) if e.get("kind") == "hook_ms"
               and e.get("event") == "PreToolUse" and isinstance(e.get("ms"), (int, float))]
    # T-2798/T-2933: a run on a busy machine measures the machine, and 1.5 per CPU (LOAD_BAR) is busy: p95 174-269 ms
    # at 0.5-1.5 against 103-121 ms under 0.5. Only runs with a recorded load under SLO_LOAD count; no load = not known calm
    calm = lambda e: isinstance(e.get("load"), (int, float)) and e["load"] < SLO_LOAD
    runs = [e for e in allruns if calm(e)][-SLO_RUNS:]
    # left out: only the non-calm runs from the window's oldest calm run onward, not the whole tail
    first = next((i for i, e in enumerate(allruns) if runs and e is runs[0]), 0)
    left = sum(1 for e in allruns[first:] if not calm(e))
    out = f"; {left} left out (load not under {SLO_LOAD:g} per CPU, or not recorded)" if left else ""
    ages = [a for a in (c.age_days(runs[0].get("ts")), c.age_days(runs[-1].get("ts"))) if a is not None] if runs else []
    old = f"; oldest calm sample {ages[0]:.1f} d old" if ages else ""
    if len(runs) < 20:
        return Result("hook SLO", "PASS", f"not enough calm samples: {len(runs)} PreToolUse run(s) at load under "
                                          f"{SLO_LOAD:g} per CPU; it judges from 20{out}{old}")
    newest = c.age_days(runs[-1].get("ts"))
    if newest is not None and newest > 1:  # a box rarely calm: days-old runs say nothing about now
        return Result("hook SLO", "PASS", f"not enough recent calm samples: the newest of {len(runs)} calm runs is "
                                          f"{newest:.1f} d old (judges from the last 24 h){out}{old}")
    p95 = _p95([e["ms"] for e in runs])
    if p95 <= slo:
        return Result("hook SLO", "PASS", f"PreToolUse p95 {p95:.0f} ms over the last {len(runs)} runs (SLO {slo} ms){out}{old}")
    by = {}
    for e in runs:  # first-seen order
        by.setdefault(str(e.get("rev") or "?"), []).append(e["ms"])
    revs = [(r, _p95(ms)) for r, ms in by.items()]
    rose = next(((cur, prev) for prev, cur in zip(revs, revs[1:]) if prev[1] <= slo < cur[1]), None)
    where = (f"it rose at {rose[0][0]} (p95 {rose[0][1]:.0f} ms; {rose[1][0]} before it: {rose[1][1]:.0f} ms)" if rose
             else f"over since {revs[0][0]} at least (the oldest revision in the window)")
    return Result("hook SLO", "WARN", f"PreToolUse p95 {p95:.0f} ms over the last {len(runs)} runs > the {slo} ms SLO "
                                      f"(bench_hooks' budget); {where}{out}{old}")


def check_hook_exit_codes(bench):
    bad = [f"{k}: {v['exit_codes']} (expected {EXPECTED_EXIT.get(k, [0])})" for k, v in bench.items()
           if v["exit_codes"] != EXPECTED_EXIT.get(k, [0])]
    return Result("hook exit codes", "FAIL" if bad else "PASS", "; ".join(bad) or "guard blocks the block fixture; others exit 0")


def check_injection_budgets(sizes):
    """The prompt's note against PROMPT_BUDGET and its THINK line (T-4169) against the line's own limit, each named; a growth
    of either is caught here, and the whole prompt context still goes into the footprint's ratchet."""
    bad = []
    if sizes.get("SessionStart", 0) > CTX_BUDGET:
        bad.append(f"SessionStart {sizes['SessionStart']} > {CTX_BUDGET} chars")
    note = sizes.get("UserPromptSubmit note", sizes.get("UserPromptSubmit", 0))
    line = sizes.get("UserPromptSubmit line", 0)
    if note > PROMPT_BUDGET:
        bad.append(f"UserPromptSubmit note {note} > {PROMPT_BUDGET} chars")
    if line > LINE_BUDGET:
        bad.append(f"UserPromptSubmit THINK line {line} > {LINE_BUDGET} chars")
    return Result("injection budgets", "FAIL" if bad else "PASS", "; ".join(bad) or
                  f"SessionStart {sizes.get('SessionStart', 0)} chars, UserPromptSubmit note {note} chars, THINK line {line} chars")


RATCHET = 0.02  # T-2281: growth over the last shipped footprint that needs a decision naming the metric


def footprint(rules_path, plugin=PLUGIN):
    """The always-on footprint in chars: rules, skill/agent/command descriptions, the largest SKILL body."""
    from sampo import agents
    desc = sum(len((_frontmatter(f) or {}).get("description", "")) for pattern in
               ("skills/*/SKILL.md", "agents/*.md", "commands/*.md") for f in glob.glob(os.path.join(plugin, pattern))
               if not agents._old_name(*os.path.split(f)))  # T-5501: of a file counted already
    skill = max((len(_read(f) or "") for f in glob.glob(os.path.join(plugin, "skills/*/SKILL.md"))), default=0)
    rules = sum(len(l) + 1 for l in (_read(rules_path) or "").splitlines())
    return {"rules chars": rules, "descriptions chars": desc, "largest SKILL chars": skill}
    # ponytail: no hook p50: it is noisy (a 2% step is jitter); the SLO check already judges hook latency


def measured(bench, sizes):
    """T-2358: what gen-0 section 6 names beside the static footprint: the chars SessionStart and UserPromptSubmit
    inject (over 0: a 0 is a hook that failed, not a cut) and each hook's wall-time p95 in ms from an unloaded run only
    (a loaded run's CPU time is another basis, so a record and a check never compare across bases)."""
    out = {f"{e} chars": n for e, n in (sizes or {}).items() if isinstance(n, int) and n > 0}
    for k, v in (bench or {}).items():
        if v.get("load", 0) <= 1 and _num(v.get("p95")):
            out[f"{k} p95 ms"] = round(float(v["p95"]), 1)
    return out


def ship_measure(plugin):
    """T-2358: the shipped tree's own hook bench (--inject), so the record is what ships, not this install, at the
    doctor's run count (one estimator on both sides); {} when the tree has none, FOREMAN_DOCTOR_BENCH=0 (tests) or it
    fails."""
    bench = os.path.join(plugin, "tests", "bench_hooks.py")
    if os.environ.get("FOREMAN_DOCTOR_BENCH") == "0" or not os.path.isfile(bench):
        return {}
    try:  # exit 1 means a hook over its budget; the JSON still stands
        out = subprocess.run([sys.executable, "-I", bench, "--runs", str(bench_runs(False)), "--json", "--inject"],
                             cwd=plugin, capture_output=True, text=True, timeout=180).stdout
        got = json.loads(out)
        return measured(got.get("bench"), got.get("injected"))
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        return {}


NOTES_KEY = "tool-call note chars a session (median)"


def session_notes(p):
    """T-2533: {NOTES_KEY: n}, what PreToolUse and PostToolUse notes really cost this project's newest sessions: the bench
    measures one note's size, this also sees a note that fires more often. {} when unmeasured (few sessions, the tests'
    FOREMAN_DOCTOR_BENCH=0, no readable transcript), so it is not judged."""
    if os.environ.get("FOREMAN_DOCTOR_BENCH") == "0":
        return {}
    from sampo import cost
    try:
        n = cost.session_notes(cost.project_folders(p))
    except (OSError, ValueError, AttributeError):
        return {}
    return {NOTES_KEY: n} if n else {}


FOOT_COMMITS = 300  # T-2535: the newest commits a ship's growth is walked over to name the first one past the band
STATIC_FOOT = ("rules chars", "descriptions chars", "largest SKILL chars")  # the ones git can show at a commit


def record_footprint(p, rules_path, plugin=PLUGIN, extra=None, sha=None, repo=None):
    """fm ship's baseline: what shipped, when (T-2281), with the injected chars and hook p95s when measured (T-2358).
    A ratchet: a metric that grew with no cut to pay for it keeps its old value, so the next ship can't absorb it.
    T-2535: given the shipped commit (sha) in repo, each metric records the commit that set its value (a held metric
    keeps its old one), and the growth lines it returns name the first commit past the band."""
    path = os.path.join(p.dir, "footprint.json")
    now = dict(footprint(rules_path, plugin), **(ship_measure(plugin) if extra is None else extra), **session_notes(p))
    rec = _load_json(path)
    rec = rec if isinstance(rec, dict) else {}
    old, old_shas = _metrics(rec), rec.get("shas") if isinstance(rec.get("shas"), dict) else {}
    rows = grown(old, now) if old else []
    held = {k for k, _, _ in rows}
    # a metric held before keeps its first name; a new one is walked from its own baseline, which a held metric's ships
    # don't move (the record's sha is the last ship's)
    named = {k: v for k, v in (rec["grew"] if isinstance(rec.get("grew"), dict) else {}).items() if k in held}
    bases = {}
    for row in rows:
        base = (str(old_shas.get(row[0]) or "").split() or [rec.get("sha")])[0]
        if row[0] in STATIC_FOOT and row[0] not in named and isinstance(base, str):
            bases.setdefault(base, []).append(row)
    for base, new in bases.items() if sha and repo else ():
        try:
            named.update(_first_past(repo, base, sha, new, rules_path, plugin))
        except (OSError, ValueError, subprocess.SubprocessError):
            pass  # the growth lines stand without a name
    now.update({k: was for k, was, _ in rows})
    label = _label(repo, sha) if sha and repo else None
    shas = {k: (old_shas.get(k) if k in held else label) for k in now}
    c.write_atomic(path, json.dumps({"at": c.now(), "metrics": now, "sha": sha,
                                     "shas": {k: v for k, v in shas.items() if v}, **({"grew": named} if named else {})}))
    return [_grew_line(k, w, cur, named.get(k)) for k, w, cur in rows]


def _grew_line(k, w, cur, src=None):
    """A growth line: the metric, its recorded and its current value, and src: `from` the commit that grew it, `at or
    before` one when the walk could not tell, or `since` the commit its recorded value is from (nothing walked yet)."""
    return f"{k} {w} -> {cur} (+{int((cur - w) * 100 // w)}%)" + (f" {src}" if src else "")


def _label(repo, sha):
    """T-2535: `<short sha> <subject>` of a commit."""
    subject = subprocess.run(c.git_argv(repo, "log", "-1", "--format=%s", sha), capture_output=True, text=True,
                             timeout=30).stdout.strip()
    return f"{sha[:9]} {subject}"


def _blobs(repo, specs):
    """T-2535: the text of each `sha:path` spec, read by one git cat-file --batch ('' for a missing one)."""
    data = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input=("\n".join(specs) + "\n").encode(),
                          capture_output=True, timeout=120).stdout
    got, pos = {}, 0
    for spec in specs:
        nl = data.index(b"\n", pos)
        head = data[pos:nl].split()
        pos = nl + 1
        if len(head) == 3 and head[1] == b"blob":
            got[spec] = data[pos:pos + int(head[2])].decode("utf-8", "replace")
            pos += int(head[2]) + 1
        else:
            got[spec] = ""
    return got


def _static_at(repo, sha, rules_rel, plugin_rel):
    """T-2535: footprint()'s static metrics as commit sha holds them (git show, not the checkout)."""
    pre = plugin_rel.rstrip("/") + "/"
    listed = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", "-z", sha, "--", plugin_rel],
                            capture_output=True, text=True, timeout=60)
    names = c.git_paths(listed.stdout) if listed.returncode == 0 else None
    if names is None:  # the tree can't be read: no metrics for it, so it names no commit
        return None
    rels = [n[len(pre):] for n in names if n.startswith(pre)]
    desc_files = [r for r in rels if any(fnmatch.fnmatchcase(r, g) for g in
                                         ("skills/*/SKILL.md", "agents/*.md", "commands/*.md"))]
    skills = [r for r in rels if fnmatch.fnmatchcase(r, "skills/*/SKILL.md")]
    text = _blobs(repo, [f"{sha}:{pre}{r}" for r in sorted({rules_rel, *desc_files, *skills})])
    body = {r: text[f"{sha}:{pre}{r}"] for r in {rules_rel, *desc_files, *skills}}
    desc = sum(len((_front_text(body[r]) or {}).get("description", "")) for r in desc_files)
    return {"rules chars": sum(len(l) + 1 for l in body[rules_rel].splitlines()), "descriptions chars": desc,
            "largest SKILL chars": max((len(body[r]) for r in skills), default=0)}


def _first_past(repo, base, tip, rows, rules_path, plugin):
    """T-2535: {metric: `from <short sha> <subject>`} of the first commit in base..tip (the newest FOOT_COMMITS, oldest
    first) whose static metric is past the band its growth row was judged against; `at or before <commit>` when the
    commit before it was not read or was past the band too, so an earlier one may be the cause."""
    revs = subprocess.run(["git", "-C", repo, "rev-list", "--reverse", "-n", str(FOOT_COMMITS + 1), f"{base}..{tip}"],
                          capture_output=True, text=True, timeout=60)
    want = {k: w for k, w, _ in rows if k in STATIC_FOOT}
    rules_rel, plugin_rel = os.path.relpath(rules_path, plugin), os.path.relpath(plugin, repo)
    named = {}
    if revs.returncode:
        return named
    shas = revs.stdout.split()
    if len(shas) <= FOOT_COMMITS:
        shas.insert(0, base)
    fits = False  # the commit before this one was read and is inside the band, so this one is what went over
    for sha in shas:
        if len(named) == len(want):
            break
        now = _static_at(repo, sha, rules_rel, plugin_rel)
        for k, w in want.items():
            if now is not None and k not in named and now.get(k, 0) > w * (1 + RATCHET):
                named[k] = f"{'from' if fits else 'at or before'} {_label(repo, sha)}"
        fits = now is not None  # a metric not named yet is inside its band here
    return named


LATENCY_BAND = 0.15  # T-2358: a hook's p95 moves ~10% run to run; growth past 15% is a step, not jitter
NOTES_BAND = 0.5  # T-2533: sessions differ in length, so a median moves on its own; half as much again is more notes
POOLED = ("rules chars", "descriptions chars", "SessionStart chars", "UserPromptSubmit chars")  # always-on context


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _metrics(rec):
    """A footprint record's metrics, or {} when missing or measured on a tree with no Sampo rules (no baseline)."""
    ok = isinstance(rec, dict) and isinstance(rec.get("metrics"), dict) and rec["metrics"].get("rules chars")
    return rec["metrics"] if ok else {}


def grown(was, now):
    """T-2358: [(metric, was, now)] past its band (2% for chars, 15% for a hook's ms, NOTES_BAND for a session's notes)
    that no cut pays for. Growth in always-on context (POOLED) is paid by cuts in the other always-on metrics since that record; a hook's ms and the
    largest SKILL body (loaded on demand) are judged alone. A metric not measured now isn't judged; a decision naming
    one never clears it."""
    rows, cut = [], 0
    for k, w in was.items():
        cur = now.get(k)
        if not (_num(w) and _num(cur)) or w <= 0:
            continue
        if cur > w * (1 + (LATENCY_BAND if k.endswith(" ms") else NOTES_BAND if k == NOTES_KEY else RATCHET)):
            rows.append((k, w, cur))
        elif cur < w and k in POOLED:
            cut += w - cur
    if sum(cur - w for k, w, cur in rows if k in POOLED) <= cut:
        rows = [r for r in rows if r[0] not in POOLED]
    return rows


def _ratchet(p, now):
    """The last ship's record against now, one line per metric that grew with no cut to pay for it."""
    rec = _load_json(os.path.join(p.dir, "footprint.json"))
    rec = rec if isinstance(rec, dict) else {}
    if NOTES_KEY in _metrics(rec):  # the transcripts are read only when a ship recorded a number to judge against
        now = dict(now, **session_notes(p))
    shas = rec.get("shas") if isinstance(rec.get("shas"), dict) else {}  # T-2535: the commit each baseline value is from
    grew = rec.get("grew") if isinstance(rec.get("grew"), dict) else {}  # the commit that grew a held metric
    return [_grew_line(k, w, cur, grew.get(k) or (f"since {shas[k]}" if shas.get(k) else None))
            for k, w, cur in grown(_metrics(rec), now)]


def check_footprint(rules_path, claude_md_path, plugin=PLUGIN, project=None, extra=None):
    rules = (_read(rules_path) or "").splitlines()
    md = _read(claude_md_path) or ""
    m = re.search(r"<!-- foreman:begin -->.*?<!-- foreman:end -->", md, re.S)
    block = m.group(0).splitlines() if m else []
    total = len(rules) + len(block)
    bad = []
    if len(rules) > RULES_MAX:
        bad.append(f"rules {len(rules)} lines > {RULES_MAX}")
    chars = sum(len(l) + 1 for l in rules)
    if chars > RULES_CHARS_MAX:
        bad.append(f"rules {chars} chars > {RULES_CHARS_MAX}")
    if len(block) > BLOCK_MAX:
        bad.append(f"CLAUDE.md block {len(block)} lines > {BLOCK_MAX}")
    if total > ALWAYS_ON_MAX:
        bad.append(f"always-on {total} lines > {ALWAYS_ON_MAX}")
    from sampo import agents
    # skill, agent and command descriptions are in every session's context too
    desc = sum(len((_frontmatter(f) or {}).get("description", "")) for pattern in
               ("skills/*/SKILL.md", "agents/*.md", "commands/*.md") for f in glob.glob(os.path.join(plugin, pattern))
               if not agents._old_name(*os.path.split(f)))  # T-5501: of a file counted already
    if desc > DESCRIPTIONS_MAX:
        bad.append(f"skill/agent/command descriptions {desc} chars > {DESCRIPTIONS_MAX}")
    body_cap = skill_max()
    for f in glob.glob(os.path.join(plugin, "skills/*/SKILL.md")):
        cap = LEAN_SKILLS.get(os.path.basename(os.path.dirname(f)), body_cap)  # T-5601: a stub's own, tighter cap
        if (n := len(_read(f) or "")) > cap:
            bad.append(f"{os.path.relpath(f, plugin)} {n} chars > {cap}")
    grew = _ratchet(project, dict(footprint(rules_path, plugin), **(extra or {}))) if project and not bad else []
    if grew:
        return Result("footprint", "WARN", "; ".join(grew) + " over the last ship (past 2% for chars, 15% for a hook's "
                      "ms, 50% for a session's notes): cut as much elsewhere in the same unit; only a cut pays for growth")
    return Result("footprint", "FAIL" if bad else "PASS",
                  "; ".join(bad) or f"rules {len(rules)} + CLAUDE.md block {len(block)} = {total} always-on lines "
                                    f"(≤ {ALWAYS_ON_MAX}), rules {chars} chars (≤ {RULES_CHARS_MAX}); descriptions {desc} chars (≤ {DESCRIPTIONS_MAX})")


def check_always_loaded(rules=None, claude_md=None, memory_index=None, session_start=None, bars=None, project_claude_md=None):
    """T-7399: the bytes every session loads before its first prompt against their recorded bars (lead-context-budget.json's
    always_loaded). A part past its bar FAILs: unlike the footprint's ratchet (a WARN that a cut pays for), the bar is the
    ceiling itself; the bar only moves when someone records it. A barred part whose file is absent FAILs with its remedy
    (K49: a dropped layer is never green; the SessionStart size, which the bench may skip, stays a note). With nothing
    measured at all there is nothing to judge, so the gate WARNs. Fails closed when the bars cannot be read, and when a
    measured part has no bar (a renamed key)."""
    from sampo import cost
    bars = cost.always_loaded_bars() if bars is None else bars
    if not bars:
        return Result("always-loaded budget", "FAIL", "lead-context-budget.json has no readable always_loaded bars: "
                                                      "restore the file; the gate cannot judge without them")
    measured = cost.always_loaded_bytes(rules=rules, claude_md=claude_md, memory_index=memory_index,
                                        session_start=session_start, project_claude_md=project_claude_md)
    if not measured:
        return Result("always-loaded budget", "WARN", "nothing measured: no rule file, CLAUDE.md, MEMORY.md index or "
                                                      "SessionStart text to judge (a fresh or broken install)")
    over = cost.always_loaded_over(measured, bars)
    # K49: a barred knowledge part whose file is absent is a layer that did not load, so it FAILs with its remedy (a green
    # doctor over a dropped CLAUDE.md or MEMORY.md is the silent failure); the bench's SessionStart size is a note only,
    # since the bench may simply have been skipped
    notes = []
    if "session_start" not in measured:  # the bench was skipped, or the hook failed
        notes.append("session_start not measured (the bench was skipped or the hook failed)")
    lost = [f"{k} absent, restore it before judging its byte budget"
            for k in sorted(bars) if k not in measured and k != "session_start"]
    unjudged = ("; " + "; ".join(notes) + ": not judged") if notes else ""
    text = ", ".join(f"{k} {v}" for k, v in sorted(measured.items()))
    # T-14003: the user's own MEMORY.md index is theirs to trim: over its bar it WARNs; a plugin part still FAILs
    own = [o for o in over if o.startswith("memory_index ") and " > " in o]
    over = [o for o in over if o not in own]
    note = (["; ".join(own) + ": your MEMORY.md index is past its bar; trim it (it is yours, so the gate only warns)"]
            if own else [])
    if over or lost:
        limits = ["; ".join(over) + ": cut it, or record the new bar"] if over else []
        return Result("always-loaded budget", "FAIL", "; ".join(limits + lost + note) + unjudged)
    if note:
        return Result("always-loaded budget", "WARN", note[0] + unjudged)
    return Result("always-loaded budget", "PASS", f"{text} bytes (bars in lead-context-budget.json){unjudged}")


def plugin_rule_files(plugin=PLUGIN):
    """T-8291: every rule file the session loads (plugin/rules/*.md): a new rule file counts toward the rules bar, never
    only the one named sampo.md. foreman.md is T-5048's old name for sampo.md (a symlink to it, a text stub in a
    checkout without symlinks), so beside sampo.md the pair is one file counted once, as core.rules_path resolves it."""
    files = sorted(glob.glob(os.path.join(plugin, "rules", "*.md")))
    if os.path.lexists(os.path.join(plugin, "rules", c.RULES_FILE)):
        files = [f for f in files if os.path.basename(f) != c.RULES_OLD]
    return files


LIFETIME = c.lazy(r"\[until (T-\d+)\]")


def check_rule_lifetimes(rules_text, status_of):
    """K05: name temporary rules to review once their task closes. Dropping a task need not resolve its issue."""
    tagged, stale = 0, []
    for n, line in enumerate((rules_text or "").splitlines(), 1):
        for tid in LIFETIME.findall(line):
            tagged += 1
            status = status_of(tid)
            if status in c.CLOSED:
                stale.append(f"{tid} ({status}) on line {n}")
    if stale:
        return Result("rule lifetimes", "WARN", f"Review {len(stale)} temporary rule tag(s) for closed tasks. "
                      + c.joinmore(stale, 8))
    return Result("rule lifetimes", "PASS", f"{tagged} tagged rule(s), no known closed tasks")


def _rule_lifetimes():
    """Only resolve plugin rule tags against the plugin project. The same id elsewhere means other work."""
    try:
        with open(c.rules_path(PLUGIN), encoding="utf-8") as f:
            text = f.read()
    except (OSError, UnicodeError):
        return Result("rule lifetimes", "WARN", "Could not read the plugin rules file")
    if not LIFETIME.search(text):
        return check_rule_lifetimes(text, {}.get)
    p = c.find_project(PLUGIN, create=False)
    archived = None

    def status_of(tid):
        nonlocal archived
        if p is None:
            return None
        try:
            b = c.find_brief(p, tid)
            if not b:
                if archived is None:
                    archived = c.archived_paths(p)
                if tid in archived:
                    b = c._read_brief(archived[tid])
            return b.status if b else None
        except (OSError, ValueError):
            return None

    return check_rule_lifetimes(text, status_of)


def check_always_loaded_budget(claude, meas, cwd=None, bars=None):
    """T-7399: the gate's inputs from where fm doctor runs: the project is the git root's (as every other project lookup),
    so its MEMORY.md and CLAUDE.md are found from any subdirectory; SessionStart's measured chars come from this run.
    CLAUDE_CONFIG_DIR wins over the passed default (T-8291 review: the session reads its context from there when set, as
    cost.transcripts_dir does); named check_ so the tests' stubs cover it and the real gate never reads the developer's
    own ~/.claude inside them."""
    cwd = os.getcwd() if cwd is None else cwd
    root = c.git_root(cwd) or os.path.realpath(cwd)
    claude = os.environ.get("CLAUDE_CONFIG_DIR") or claude
    # K49: a lane's project folder holds no memory of its own, so a lane's knowledge layer is the main checkout's index
    # (judged there, not FAILed as absent in every lane); the project's CLAUDE.md stays the lane's own file
    from sampo import automations
    mem_root = automations.main_root(root) or root
    return check_always_loaded(rules=plugin_rule_files(PLUGIN), claude_md=os.path.join(claude, "CLAUDE.md"),
                               memory_index=os.path.join(claude, "projects", re.sub(r"[^A-Za-z0-9]", "-", mem_root), "memory", "MEMORY.md"),
                               project_claude_md=os.path.join(root, "CLAUDE.md"), session_start=meas.get("SessionStart chars"),
                               bars=bars)


STATE_BUDGET = 200 * 1024 * 1024  # T-0920: bytes of state per project before doctor speaks up (the largest here: ~55 MB)


def check_state_size(projects, budget=STATE_BUDGET):
    """T-0920: a project's state past the budget, with its largest top-level part; fm tidy prunes and rolls."""
    over = []
    for p in projects:
        parts = {}
        for root, _, names in os.walk(p.dir):
            top = os.path.relpath(root, p.dir).split(os.sep)[0]
            for n in names:
                try:
                    size = os.path.getsize(os.path.join(root, n))
                except OSError:
                    continue
                if top == "backups":  # tidy's own copies: counting them would warn about the fix
                    continue
                key = n if top == "." else top
                parts[key] = parts.get(key, 0) + size
        total = sum(parts.values())
        if total > budget:
            big = max(parts, key=parts.get)
            over.append(f"{p.slug} {total // 2**20} MB (most in {big}: {parts[big] // 2**20} MB"
                        + ("; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)" if big == "exam"
                           else "") + ")")  # T-2538: tidy never reaches exam/, so its advice there was a no-op
    return Result("state size", "WARN" if over else "PASS",
                  f"{'; '.join(over)} > {budget // 2**20} MB" + (": fm tidy --apply prunes and rolls the rest"
                                                                 if any("exam runs" in o for o in over) else
                                                                 ": fm tidy --apply prunes and rolls it") if over
                  else f"{len(projects)} project(s) under {budget // 2**20} MB each")


def check_repo_archive(projects, cap=None):
    """T-14356: a repo whose committed files near the cap of a scratch copy (redfirst.ARCHIVE_MAX), said at three quarters of
    it with the folders that hold the most: past the cap every strict merge's repo-shape run is cut and its lane parks, which
    was first seen as that, days after screenshots and fonts had filled it."""
    from sampo import redfirst
    cap, near = cap or redfirst.ARCHIVE_MAX, []
    for root in sorted({p.root for p in projects if p.root and os.path.isdir(p.root)}):
        parts = {}
        for row in c._git(root, "ls-tree", "-r", "-l", "-z", "HEAD", timeout=20).split("\0"):
            meta, _, path = row.partition("\t")
            size = meta.split()[-1] if meta else ""
            if size.isdigit():
                top = path.split("/", 1)[0]
                parts[top] = parts.get(top, 0) + int(size)
        total = sum(parts.values())
        if total * 4 > cap * 3:
            most = c.joinmore([f"{k} {parts[k] >> 20}" for k in sorted(parts, key=parts.get, reverse=True)], 3)
            near.append(f"{os.path.basename(root)} {total >> 20} of {cap >> 20} MB (most in {most})")
    return Result("repo archive", "WARN" if near else "PASS",
                  "; ".join(near) + ": a merge's scratch copy is cut past it. Take generated files and screenshots out of git" if near
                  else f"every repo's committed files are under three quarters of the {cap >> 20} MB scratch cap")


def _frontmatter(path):
    if not os.path.isfile(path):  # T-1434: a FIFO would block the open forever, a device never end
        return None
    return _front_text(_read(path) or "")


def _front_text(text):
    m = re.match(r"^---\n(.*?)\n---\n", text.replace("\r\n", "\n"), re.S)  # T-13955: CRLF too
    if not m:
        return None
    meta, lines = {}, m.group(1).splitlines()
    i = 0
    while i < len(lines):
        k, _, v = lines[i].partition(":")
        i += 1
        if not k.strip():
            continue
        v = v.strip()
        if v[:1] in (">", "|"):  # T-13955: a folded or literal block scalar: its indented lines are the value
            parts = []
            while i < len(lines) and (not lines[i].strip() or lines[i][:1] in (" ", "\t")):
                parts.append(lines[i].strip())
                i += 1
            v = " ".join(x for x in parts if x)
        meta[k.strip()] = v
    return meta


def _description_problems(skills):
    """T-1698: flag Sampo jargon in place of task words, and two descriptions sharing over 60% of the shorter one's
    words. T-3876: user-only skills get the same lint (the person reads their description in the listing too)."""
    words, bad = {}, []
    for name in sorted(os.listdir(skills)) if os.path.isdir(skills) else []:
        meta = _frontmatter(os.path.join(skills, name, "SKILL.md")) or {}
        desc = meta.get("description", "")
        if not desc:
            continue
        if jargon := sorted(set(re.findall(r"\b(?:STATE|STATUS|RESUME|briefs?)\b", desc))):
            bad.append(f"skill {name}: Sampo jargon in the description ({', '.join(jargon)}); say what the person is doing")
        words[name] = set(re.findall(r"[a-z]{3,}", desc.lower()))
    names = sorted(words)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            shared = len(words[a] & words[b]) / (min(len(words[a]), len(words[b])) or 1)
            if shared > 0.6:
                bad.append(f"skills {a}/{b}: descriptions overlap {shared:.0%} of their words")
    return bad


def check_frontmatter(plugin=PLUGIN):
    bad = []
    skills = os.path.join(plugin, "skills")
    for name in sorted(os.listdir(skills)) if os.path.isdir(skills) else []:
        if not os.path.isdir(os.path.join(skills, name)):
            continue  # a skill is a folder; skills/routing.json (T-0252) is data
        meta = _frontmatter(os.path.join(skills, name, "SKILL.md"))
        if meta is None or not meta.get("name") or not meta.get("description"):
            bad.append(f"skill {name}: missing frontmatter name/description")
            continue
        from sampo import plugins as splugins  # T-1396: the Agent Skills spec, as fm lib's source indexer checks it
        why = splugins.spec_problems(splugins._frontmatter(os.path.join(skills, name, "SKILL.md")), name)
        if why:
            bad.append(f"skill {name}: {'; '.join(why)}")
    bad += _description_problems(skills)
    from sampo import agents
    folder = os.path.join(plugin, "agents")
    for f in sorted(x for x in os.listdir(folder) if not agents._old_name(folder, x)) if os.path.isdir(folder) else []:
        meta = _frontmatter(os.path.join(folder, f))
        if meta is None or not meta.get("name") or not meta.get("description"):
            bad.append(f"agent {f}: missing frontmatter")
            continue
        tools = {t.strip() for t in meta.get("tools", "").strip("[]").split(",") if t.strip()}
        if not tools:  # Claude Code: an omitted or empty tools list inherits every tool
            bad.append(f"agent {f}: not read-only (empty or missing tools list = every tool)")
        elif tools - READ_ONLY_TOOLS - EDITING_AGENTS.get(f, set()):
            bad.append(f"agent {f}: not read-only ({', '.join(sorted(tools - READ_ONLY_TOOLS - EDITING_AGENTS.get(f, set())))})")
        # T-0768: Claude Code ignores a value it doesn't know, so a typo silently undoes the saving
        for key, ok in (("effort", {"low", "medium", "high", "xhigh", "max"}.__contains__),
                        ("maxTurns", lambda v: v.isascii() and v.isdigit() and int(v) > 0),
                        ("omitClaudeMd", {"true", "false"}.__contains__),
                        ("autoCompactWindow", lambda v: v.isascii() and v.isdigit() and int(v) > 0)):  # "²".isdigit()
            if key in meta and not ok(meta[key]):
                bad.append(f"agent {f}: {key}: {meta[key]!r} isn't a value Claude Code knows")
    return Result("frontmatter", "FAIL" if bad else "PASS", "; ".join(bad) or "skills and read-only agents valid")


def _stats(paths):
    """[path, mtime floored to the hour] per path, [path] for one that can't be stat'd. The inputs are aggregates over
    days that grow every turn, so up to an hour stale is fine."""
    out = []
    for p in sorted(paths):
        try:
            st = os.stat(p)
            out.append([p, int(st.st_mtime // 3600)])
        except OSError:
            out.append([p])
    return out


def _code_stamp():
    """T-2314: this file's content hash, so an edited check does not return yesterday's cached result (T-3565: not its
    mtime, which differs between a lane's checkout and main's, so each rewrote the cache for the other)."""
    return _digest(__file__) or ""


def _digest(path):
    try:
        return c.content_key(path)
    except OSError:
        return None


def _cached(name, key, compute):
    """T-2298: the Result `compute` makes, reused from state/doctor-cache.json (JSON, never pickle) while `key` (the
    inputs' coarse stats plus the day) is unchanged. A missing, oversized, corrupt or odd cache recomputes; a hit takes
    only status and detail, cleaned; a failed write is ignored. T-3521: the key is stored as its sha256: usage burn's
    names every transcript, which took the file past the 64 KB read cap, so no entry ever hit; the file is read again
    after the compute, so what another doctor wrote meanwhile (the model probe takes 20-70 s) is kept."""
    path = os.path.join(c.state_dir(), "doctor-cache.json")
    key = hashlib.sha256(json.dumps([time.strftime("%Y-%m-%d"), _code_stamp(), key]).encode()).hexdigest()

    def load():
        try:
            with open(path, encoding="utf-8") as f:
                cache = json.loads(f.read(65537))  # past 64 KB the cut text fails to parse: recompute
        except (OSError, ValueError, RecursionError):
            cache = None
        return cache if isinstance(cache, dict) else {}
    hit = load().get(name)
    res = hit.get("result") if isinstance(hit, dict) and hit.get("key") == key else None
    if isinstance(res, list) and len(res) == 3 and res[1] in ("PASS", "WARN", "FAIL") and isinstance(res[2], str):
        return Result(name, res[1], c.fit(c.plain(res[2]), 2000))
    r = compute()
    cache = load()
    cache[name] = {"key": key, "result": [r.name, r.status, r.detail]}
    try:
        c.write_atomic(path, json.dumps(cache))
    except OSError:
        pass
    return r


UNUSED_DAYS, UNUSED_SESSIONS = 14, 5  # T-8661: days without one load, over at least this many sessions of the project


def _listed_skills(folder):
    """{skill name: the bytes its line takes in the listing every turn re-reads} of a plugin's model-invocable skills."""
    out = {}
    for f in glob.glob(os.path.join(folder, "skills", "*", "SKILL.md")):
        front = _frontmatter(f) or {}
        if front.get("disable-model-invocation") != "true":
            name = os.path.basename(os.path.dirname(f))
            out[name] = len(name) + len(str(front.get("description") or ""))
    return out


def check_unused_skills(settings, project, events=None):
    """T-8661: the skills listed on every turn of this project's sessions that nobody loaded in it for UNUSED_DAYS: a whole
    plugin that only brings skills, with the one setting that turns it off here, and Sampo's own by name (its hooks still
    route to one by path). A plugin with hooks or servers does more than list skills, so it is never named. WARN only."""
    if project is None:
        return Result("unused skills", "PASS", "no project here")
    plugins = {pid: _listed_skills(path) for pid, path in _enabled_plugin_paths(settings).items() if not any(
        os.path.exists(os.path.join(path, x)) for x in ("hooks", ".mcp.json", "monitors", ".lsp.json"))}
    own = _listed_skills(PLUGIN)
    if events is None:
        from sampo import cost
        return _cached("unused skills", [project.slug, _stats(c.global_event_files()), {k: sorted(v) for k, v in plugins.items()}, sorted(own)],
                       lambda: check_unused_skills(settings, project, c.global_events(cost._since(UNUSED_DAYS), skillfollow.SKILL_EVENTS)))
    sessions, used = set(), set()
    for e in events:
        if not isinstance(e, dict) or e.get("project") != project.slug:
            continue
        sessions.add(e.get("session_id"))
        if e.get("kind") == "tool" and e.get("tool") == "Skill":
            used.add(str(e.get("target") or ""))
        elif e.get("kind") == "slash":
            used.update(f"sampo:{x}" for x in e.get("skills") or () if isinstance(x, str))
    if len(sessions) < UNUSED_SESSIONS:
        return Result("unused skills", "PASS", f"{len(sessions)} session(s) in {UNUSED_DAYS} days: too few to say")
    idle = {pid: s for pid, s in plugins.items() if s and not any(
        u.split(":")[0] == pid.split("@")[0] or ":" not in u and u in s for u in used)}
    mine = sorted(s for s in own if f"sampo:{s}" not in used and s not in used)
    said = []
    if idle:
        off = json.dumps({"enabledPlugins": dict.fromkeys(sorted(idle), False)})
        said.append(f"the model loaded no skill of {', '.join(sorted(idle))} here in {UNUSED_DAYS} days, and their listing costs every turn about "
                    f"{sum(sum(s.values()) for s in idle.values()) // 4} tokens: unless you type one yourself, {off} in .claude/settings.local.json turns them off in this project")
    if mine:
        said.append(f"Sampo's own not loaded here: {', '.join(mine)} (sampo usage --mark-unused: those no project loads)")
    return Result("unused skills", "WARN" if idle else "PASS", "; ".join(said) or "every listed skill was loaded here")


UNLOADED_SESSIONS = 5  # T-1703: sessions that named a skill, none loading it, before doctor says so
IDLE_NAMED = {"next"}  # the idle Next line names /sampo:next every turn, so every session names it


def check_unloaded_skills(events=None, plugin=PLUGIN, n=UNLOADED_SESSIONS):
    """T-1703: a model-invocable skill named in more than `n` sessions in 30 days and loaded in none is mis-described
    or not needed. Counts like fm usage (fmcost.note_skill), per session so a chatty one counts once. WARN only."""
    import collections
    from sampo import cost
    skills = os.path.join(plugin, "skills")
    names = sorted(s for s in os.listdir(skills) if os.path.isfile(os.path.join(skills, s, "SKILL.md"))) \
        if os.path.isdir(skills) else []
    if events is None:  # T-2298: the files c.global_events reads (rotated logs, events.jsonl) and each SKILL.md, by
        # name and content (T-3565: not the plugin's path and mtimes, which differ between a lane's checkout and main's)
        return _cached("unloaded skills", [n, _stats(c.global_event_files()),
                                           [[s, _digest(os.path.join(skills, s, "SKILL.md"))] for s in names]],
                       lambda: check_unloaded_skills(c.global_events(cost._since(30), skillfollow.SKILL_EVENTS), plugin, n))
    named, loaded = collections.defaultdict(set), collections.defaultdict(set)
    for e in events:
        if e.get("kind") in ("skill_named", "slash"):
            cost.note_skill(e, names, named, loaded)
        elif e.get("kind") == "tool" and e.get("tool") == "Skill":
            loaded[e.get("session_id")].add(str(e.get("target") or "").split(":")[-1])
    ever = set().union(*loaded.values()) if loaded else set()
    missed = collections.Counter(s for ns in named.values() for s in ns)
    bad = [f"{s} ×{k}" for s, k in missed.most_common() if k > n and s not in ever and s not in IDLE_NAMED
           and (_frontmatter(os.path.join(skills, s, "SKILL.md")) or {}).get("disable-model-invocation") != "true"]
    return Result("unloaded skills", "WARN" if bad else "PASS",
                  f"named in sessions, never loaded in 30 days: {', '.join(bad)}; reword the description or retire it"
                  if bad else "no model-invocable skill is named often and never loaded")


def _strip_generated(text):
    return re.sub(r"(?m)^_Generated .*_$", "", text or "")


def check_outcomes(projects):
    """T-3934: shipped features whose declared outcome signal never fired at 1, 7 or 30 days (cached per project 6 h)."""
    from sampo import outcomes
    bad = []
    for p in projects:
        try:
            bad += [(p.slug, r) for r in outcomes.flagged(outcomes.probes(p, cached=True))]
        except Exception:
            continue  # an unreadable project is check_briefs's to report
    if not bad:
        return Result("outcomes", "PASS", "every declared outcome was seen or isn't due yet")
    slug, r = bad[0]
    return Result("outcomes", "WARN", f"{len(bad)} shipped feature(s) never showed their outcome; oldest {slug} {r['task']} "
                                      f"({r['signal']}, {r['status']}): sampo outcomes --silent")


def check_unwired(projects):
    """T-5241: the unwired count grew since the last capture run. Reads each project's census.json (T-5239: its latest
    count and the one before); never scans, so a missing, unreadable or first census passes."""
    grew = []
    for p in projects:
        raw = _read(os.path.join(p.dir, "census.json"))
        try:
            d = json.loads(raw) if raw is not None else {}
            now, prev = d.get("unwired"), d.get("previous")
        except (ValueError, AttributeError, RecursionError):
            continue  # not a census (RecursionError: nested JSON past the parser's limit): no count to compare
        if isinstance(now, int) and isinstance(prev, int) and now > prev:
            grew.append((p.slug, prev, now))
    if not grew:
        return Result("unwired", "PASS", "the unwired count didn't grow since the last census (or none ran yet)")
    slug, prev, now = grew[0]
    return Result("unwired", "WARN", f"{len(grew)} project(s) gained unwired code: {slug} went {prev} -> {now}: sampo wired lists it")


def check_briefs(p):
    errors = []
    briefs = c.load_briefs(p, errors=errors)
    if errors:
        return Result("briefs", "FAIL", f"{p.slug}: unparseable " + ", ".join(os.path.basename(e[0]) for e in errors))
    if (c.read_meta(p).get("schema") or 0) > c.STATE_SCHEMA:
        return Result("briefs", "FAIL", f"{p.slug}: state written by a newer Sampo (schema "
                                        f"{c.read_meta(p)['schema']} > {c.STATE_SCHEMA}); update this install")
    current = _read(os.path.join(p.dir, "STATE.md"))
    expected = c.render_state(c.state_dict(p, briefs))
    if current is not None and _strip_generated(current) != _strip_generated(expected):
        return Result("briefs", "WARN", f"{p.slug}: STATE.md differs from the briefs (fm tidy --apply regenerates it)")
    return Result("briefs", "PASS", f"{p.slug}: {len(briefs)} brief(s) parse; STATE matches")


_SHOT_PROOF = re.compile(r"`[^`]*?\bsampo shot ([^\s`]+)")  # T-2920: a proof's page, from its command
_ASSET_LINK = re.compile(r"""(?:href|src)\s*=\s*["']([^"'#?]+\.(?:css|js))["']""", re.I)  # the css and js a page names
PROOF_CHECKS = 50  # done tasks' shot proofs read per doctor run, newest first


def _page_files(root, page):
    """The repo paths a page's proof depends on: the page and the local css and js files it links (repo-relative; a
    path that resolves outside the repo or is no file is left out)."""
    real_root = os.path.realpath(root)

    def inside(rel):
        real = os.path.realpath(os.path.join(root, rel))
        return (real == real_root or real.startswith(real_root + os.sep)) and os.path.isfile(real)
    if not page or page.startswith("/") or ".." in page.split("/") or not inside(page):
        return []
    try:
        with open(os.path.join(root, page), encoding="utf-8", errors="replace") as f:
            text = f.read(256 * 1024)
    except OSError:
        return [page]
    out = [page]
    base = os.path.dirname(page)
    for ref in dict.fromkeys(_ASSET_LINK.findall(text)):
        rel = os.path.normpath(os.path.join(base, ref)) if not ref.startswith("/") else ref.lstrip("/")
        if rel not in out and inside(rel):
            out.append(rel)
    return out


def check_dropped(p):
    """T-8165: the dropped tasks that look finished: every criterion ticked, and no word on where the work went."""
    if p is None:
        return Result("dropped", "PASS", "no project: no tasks to check")
    odd = [b.id for b in c.load_briefs(p) if c.dropped_finished(b)]
    if not odd:
        return Result("dropped", "PASS", "no dropped task has all its criteria ticked without saying why")
    return Result("dropped", "WARN", f"{len(odd)} dropped task(s) with every criterion ticked and no word on where the work went: "
                                     f"{c.joinmore(odd, 8)}: if it is done, sampo task set ID status=planned and finish it; else "
                                     "sampo task log ID \"dropped: <where it went>\"")


def check_proofs(p):
    """T-2920: a done task's proof of a page (its `sampo shot PAGE` evidence) is stale once a commit newer than the proof
    touched the page or the css and js it links. The check reads the briefs only, never reopens a task, and says so."""
    if p is None:
        return Result("proofs", "PASS", "no project: no proofs to check")
    proofs = []  # (task, page, proof time), newest task first, PROOF_CHECKS at most
    for b in sorted((b for b in c.load_briefs(p) if b.status == "done"), key=lambda b: str(b.meta.get("updated") or ""),
                    reverse=True):
        for line in b.evidence():
            m, ts = _SHOT_PROOF.search(line), c._TS_TAIL.search(line)
            if m and ts and c.parse_ts(ts.group(1)):
                proofs.append((b.id, m.group(1), c.parse_ts(ts.group(1)).timestamp()))
    proofs = proofs[:PROOF_CHECKS]
    stale = []
    for tid, page, at in proofs:
        files = _page_files(p.root, page)
        newest = c._git(p.root, "log", "-1", "--format=%h %ct", "--", *files, timeout=30, fail="", fresh=True).split() if files else []
        if len(newest) == 2 and int(newest[1]) > at:  # a commit after the proof, touching its page or the css and js it links
            stale.append(f"{tid}'s proof of {page} is stale ({newest[0]})")
    if stale:
        return Result("proofs", "WARN", "; ".join(stale[:5]))
    return Result("proofs", "PASS", f"{len(proofs)} done task(s)' shot proofs hold for their pages")


MAP_FILE_BYTES = c.MAP_FILE_BYTES
INDEX_RESERVE = 10000  # T-4562: test_map_room requires this much room for future entries in MASTER.md
MAP_HEADROOM = 1000  # T-4034: a map file this close to its cap has room for about one more module line, so the room is reported


def map_shape(home):
    """T-2915: why MASTER.md or a docs/map shard wouldn't open whole in one Read: too many bytes, a line Read cuts, an index
    link to no shard, a shard no link reaches."""
    master = os.path.join(home, "MASTER.md")
    shards = c.map_shards(home)
    bad, linked = [], set()
    for path in [master] + shards:
        rel = os.path.relpath(path, home)
        text = _read(path)
        if text is None:
            continue
        size = len(text.encode("utf-8"))
        if size > MAP_FILE_BYTES:
            bad.append(f"{rel} is over {MAP_FILE_BYTES} bytes")
        long = [n for n, ln in enumerate(text.splitlines(), 1) if len(ln) > MAP_LINE_CHARS]
        if long:
            bad.append(f"{rel}:{long[0]} is over {MAP_LINE_CHARS} characters" + (f" (+{len(long) - 1} more)" if len(long) > 1 else ""))
        if path == master:
            # The file map has a character limit across all groups. Module lines also have a byte limit.
            in_map = False
            for n, line in enumerate(text.splitlines(), 1):
                if line.startswith("## "):
                    in_map = line.strip() == "## 3. File map"
                if in_map and line.startswith("- ") and len(line) > 160:
                    bad.append(f"{rel}:{n} is a {len(line)}-character index line (over 160, move detail to docs/map)")
            for n, size in c.map_line_overlong(text):  # T-4034: a module line past the one-line form, named by its line
                bad.append(f"{rel}:{n} is a {size}-byte module line (over {c.MAP_LINE_MAX}; its detail goes in docs/map)")
            for link in re.findall(r"\]\((docs/map/[^)\s#]+)", text):
                linked.add(link)
                if not os.path.isfile(os.path.join(home, link)):
                    bad.append(f"MASTER.md links {link}, which isn't a file")
    bad += [f"{os.path.relpath(s, home)} has no index link in MASTER.md" for s in shards if os.path.relpath(s, home) not in linked]
    return bad


def map_room(home):
    """T-4034: a map file within MAP_HEADROOM of its cap is reported, never failed (the brief asks for the room to be
    reported): the bytes it has left, and the docs/map shard to split into before the next module line goes red."""
    room = []
    for path in [os.path.join(home, "MASTER.md")] + c.map_shards(home):
        text = _read(path)
        if text is None:
            continue
        size = len(text.encode("utf-8"))
        threshold = MAP_HEADROOM + (INDEX_RESERVE if os.path.basename(path) == "MASTER.md" else 0)
        if size <= MAP_FILE_BYTES and MAP_FILE_BYTES - size < threshold:
            room.append(f"{os.path.relpath(path, home)} has {MAP_FILE_BYTES - size} bytes left of its {MAP_FILE_BYTES} (under "
                        f"{threshold}: split it into a docs/map shard before the next close adds to it)")
    return room


def map_count_drift(text):
    """T-13471: the map table's group rows (`| [Group](#anchor) | ... | N |`) whose count N is not the number of `- ` bullets
    in the section the anchor names (up to the next heading of its level or higher): [(group, N, bullets)]. A row with no
    count, or an anchor with no section, makes no claim and is skipped."""
    lines = text.splitlines()
    heads = {}
    for i, line in enumerate(lines):
        h = re.match(r"^(#{1,6}) (.*)$", line)
        if h:
            heads.setdefault(re.sub(r"[^\w\- ]", "", h.group(2).lower()).strip().replace(" ", "-"), (i, len(h.group(1))))
    out = []
    for row in lines:
        cells = [x.strip() for x in row.strip().strip("|").split("|")] if row.startswith("| [") else []
        link = re.match(r"\[([^\]]+)\]\(#([^)]+)\)$", cells[0]) if cells else None
        if not link or not cells[-1].isdigit() or link.group(2) not in heads:
            continue
        start, level = heads[link.group(2)]
        bullets = 0
        for line in lines[start + 1:]:
            h = re.match(r"^(#{1,6}) ", line)
            if h and len(h.group(1)) <= level:
                break
            bullets += line.startswith("- ")
        if bullets != int(cells[-1]):
            out.append((link.group(1), int(cells[-1]), bullets))
    return out


def check_file_map(home, master_path):
    text = _read(master_path)
    if text is None:
        return Result("file map", "FAIL", f"{master_path} missing")
    m = re.search(r"(?ms)^##[^\n]*File map[^\n]*\n(.*?)(?=^## |\Z)", text)
    if not m:
        return Result("file map", "FAIL", "MASTER.md has no 'File map' section")
    shards = "\n".join(_read(s) or "" for s in c.map_shards(os.path.dirname(os.path.abspath(master_path)), "files"))  # T-2915
    listed, missing = [], []
    for row in (m.group(1) + "\n" + shards).splitlines():
        if not row.lstrip().startswith("|"):
            continue
        cells = row.split("|")
        for path in re.findall(r"`([^`]+)`", cells[1] if len(cells) > 1 else ""):
            listed.append(path)
            if "runtime" in row.lower() or any(ch in path for ch in "*<>"):
                continue
            full = os.path.expanduser(path) if path.startswith("~") else os.path.join(home, path)
            if not os.path.exists(full.rstrip("/")):
                missing.append(path)
    uncovered = []
    plugin_dir = os.path.join(home, "plugin")
    if os.path.isdir(plugin_dir):
        for entry in sorted(os.listdir(plugin_dir)):
            if entry == "__pycache__" or (entry.startswith(".") and entry != ".claude-plugin"):
                continue
            if not any(p.rstrip("/") == "plugin" or p.startswith(f"plugin/{entry}") for p in listed):
                uncovered.append(f"plugin/{entry}")
    bad = [f"listed but missing: {', '.join(missing)}"] if missing else []
    bad += [f"on disk but not in the map: {', '.join(uncovered)}"] if uncovered else []
    drift = map_count_drift(text)  # T-13471: a group's count is its section's bullets, not a figure kept by hand
    bad += [f"map table counts drift: " + ", ".join(f"{g} says {n}, has {b}" for g, n, b in drift)] if drift else []
    return Result("file map", "FAIL" if bad else "PASS", "; ".join(bad) or f"{len(listed)} entries match disk")


def check_backup(home):
    """T-0574: the newest backups/*.tgz is read through to its end, as a restore would (gzip checks its CRC there);
    nothing is written."""
    import tarfile
    d = os.path.join(home, "backups")
    tgz = sorted(f for f in os.listdir(d) if f.endswith(".tgz")) if os.path.isdir(d) else []
    if not tgz:
        return Result("backup", "WARN", "no backups/*.tgz yet")  # T-0844: a fresh install has none: not a failure
    files = 0
    try:  # ponytail: reads every member's bytes, never extracts; a real extract into a temp dir if this misses one
        with tarfile.open(os.path.join(d, tgz[-1]), "r:gz") as t:
            for m in t:
                if m.isfile():
                    files += 1
                    f = t.extractfile(m)
                    while f and f.read(1 << 20):
                        pass
    except (OSError, EOFError, tarfile.TarError, ValueError) as e:
        return Result("backup", "FAIL", f"the newest backup {tgz[-1]} doesn't restore: {c.fit(str(e), 120)}")
    return Result("backup", "PASS", f"latest {tgz[-1]}: restore rehearsal read {files} files")


NO_CC = "no Claude Code here (claude isn't on PATH): nothing to check"  # T-2174: CC is one surface, not a requirement


def _no_claude(detail=NO_CC):
    limited = c.fence_path_note("claude")
    return ("WARN", f"Check skipped. {limited}") if limited else ("PASS", detail)


def check_predictions(p):
    """T-2406: a prediction kind muted for trailing its naive baseline, named with the command that lets it count."""
    if not p:
        return Result("predictions", "PASS", "no project here")
    from sampo import foresight
    try:
        muted = foresight.muted_kinds(p)
    except Exception as e:  # a bad book never fails the doctor
        return Result("predictions", "WARN", f"the prediction book couldn't be read ({type(e).__name__})")
    if not muted:
        return Result("predictions", "PASS", "no prediction kind trails its baseline")
    def pct(x):  # T-14111: a kind with no baseline rate (None) crashed the doctor, so every full check was red here
        return f"{x:.0%}" if isinstance(x, (int, float)) else "n/a"
    return Result("predictions", "WARN", "; ".join(
        f"{k.get('kind')} is muted: hit {pct(k.get('hit'))} vs the baseline's {pct(k.get('base_hit'))} over "
        f"{k.get('n')} rows (fm outcomes --predictions --unmute {k.get('kind')})" for k in muted))


def check_flaky_rates(p, top=3):
    """T-2657: the flaky tests (flakes.json) with the highest fail rate, each with the command that flakes it. An
    entry without whole fail and pass counts is skipped (an old or damaged one), never a failed doctor."""
    if not p:
        return Result("flaky tests", "PASS", "no project here")
    try:
        with open(os.path.join(p.dir, "flakes.json"), encoding="utf-8") as f:
            flaky = json.load(f).get("flaky")
    except (OSError, ValueError, AttributeError):
        flaky = None
    rows = []
    for name, e in (flaky if isinstance(flaky, dict) else {}).items():
        k = flake_forecast.counts(e) if isinstance(e, dict) else None  # T-3286: the counts rule, shared with sampo flakes
        if k:
            rows.append((k[0] / (k[0] + k[1]), -k[0], str(name)[:100], e))
    if not rows:
        return Result("flaky tests", "PASS", "no flaky test with a fail rate")
    rows.sort(key=lambda r: (-r[0], r[1], r[2]))  # worst rate, then most fails, then name
    return Result("flaky tests", "WARN", "; ".join(
        f"{n} {r:.0%} ({e['fails']} of {e['fails'] + e['passes']}; {c.plain(str(e.get('cmd') or '?'))[:80]})"
        for r, _, n, e in rows[:top]))


LOGIN_STATUS_CMD = ("claude", "auth", "status")  # the one fixed query of the login expiry (T-13940): it starts no model session


def check_login_expiry(status=None, now=None):
    """T-13940: days left on the Claude login (`claude auth status`'s loginExpiresAt); WARN under 10 days. None, so no
    line at all, when the command or the field is missing or unreadable. status: its JSON text (None runs the command)."""
    import datetime
    if status is None:
        try:
            status = subprocess.run(list(LOGIN_STATUS_CMD), capture_output=True, text=True, timeout=5).stdout
        except (OSError, subprocess.SubprocessError):
            return None
    try:
        when = datetime.datetime.fromisoformat(str(json.loads(status)["loginExpiresAt"]).replace("Z", "+00:00"))
    except (ValueError, TypeError, KeyError, AttributeError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=datetime.timezone.utc)
    days = (when - datetime.datetime.fromtimestamp(now or time.time(), datetime.timezone.utc)).total_seconds() / 86400
    if days < 10:
        return Result("claude login", "WARN", f"expires in {days:.0f} days ({when:%Y-%m-%d}): run claude login before it lapses")
    return Result("claude login", "PASS", f"{days:.0f} days left (expires {when:%Y-%m-%d})")


def check_flaky_classes(p, now=None):
    """T-13940: the test classes that flaked in the last 7 days (the runner's ledger), with count and load. None, so no
    line, when none did or the project has no runs folder."""
    from sampo import measure, runflakes
    folder = measure.runs_folder(p.root) if p else None
    if not folder:
        return None
    queue = runflakes.flaky_queue(os.path.splitext(folder)[0] + ".events.jsonl", now=now)
    if not queue:
        return None
    items = [f"{cid} {n} flake{'s' if n != 1 else ''}, load {'?' if load is None else f'{load:.1f}'}"
             for cid, n, load in queue[:5]]
    return Result("flaky classes", "PASS", f"last {runflakes.FLAKY_DAYS} days: " + "; ".join(items))


def check_profile_seed():
    """T-3909: the profile's seed (the preferences the user wrote) is per machine, never synced: a machine with no seed.md
    WARNs, naming `sampo profile edit`, so a new machine is set up on purpose. T-6697: a machine whose new projects ask (no
    standing full autonomy) is named too, as a choice and not a fault."""
    from sampo import profile
    if os.path.exists(os.path.join(profile.folder(), "seed.md")):
        if profile.standing_autonomy(machine=True) == "full":
            return Result("profile seed", "PASS", "seed.md is on this machine")
        return Result("profile seed", "PASS", "seed.md is on this machine; no standing full autonomy is set here, so a new project "
                      "starts by asking (sampo autonomy full --standing changes that)")
    return Result("profile seed", "WARN", "no seed.md on this machine: its preferences are not carried between machines; "
                  "write them with sampo profile edit")


def check_served_context():
    """T-3164: a models.json profile on loopback Ollama declares more context than Ollama loads the model with (mimo-v2.6:9b
    ran at 4096 against 32768 for hours, long prompts cut silently): WARN naming profile, both numbers. Unknown or
    unreachable is quiet; remote profiles are never asked (models.served_context checks loopback, sends no key)."""
    from sampo import models
    try:
        profs = list(models.configured()[1].values())
        bad = [(x, n) for x in profs if (n := models.served_context(x)) and n < x["context"]]
    except Exception:  # noqa: BLE001  a bad models.json is check_model_backends's note
        return Result("served context", "PASS", "not checked")
    if not bad:
        return Result("served context", "PASS", "each local profile's context matches what Ollama loads")
    return Result("served context", "WARN", "; ".join(
        f"{c.plain(str(x['name']))[:40]} ({c.plain(str(x.get('model')))[:40]}): Ollama loads {n}, models.json declares "
        f"{x['context']}: set num_ctx {x['context']} in its Modelfile (long prompts are cut at {n})" for x, n in bad))


def check_permission_mode(paths):
    """T-3704: information only. The permission mode Claude Code sessions here run in (permissions.defaultMode; a later
    path wins). Claude Code's dangerousRemoval check is bypass-immune (read from 2.1.319) and no hook can pre-approve
    it, so hooks.py denies the shape first. This never changes the mode."""
    mode = "default"
    for path in paths:
        m = ((_load_json(path) or {}).get("permissions") or {})
        m = m.get("defaultMode") if isinstance(m, dict) else None
        if isinstance(m, str) and m:
            mode = c.plain(m)[:40]
    return Result("permission mode", "PASS", f"{mode}: an agent's rm whose target holds a shell variable Claude Code "
                  "can't verify asks the user in every mode, bypassPermissions included (a built-in safety check no hook "
                  "or mode waives); Sampo denies that rm first and says the literal path to use, so rm itself stays available")


LEAD_WINDOW_CEIL = setup.LEAD_WINDOW  # T-5962: a lead window past the window Sampo sets WARNs (T-10931: one value, was 200k)


def check_lead_window(paths):
    """T-5962: information only. setup.py never replaces a window the user set, and a 1M one kept the lead re-reading
    ~430k tokens a turn (sampo cost --outputs, 24 h). WARN naming each of autoCompactWindow and the
    CLAUDE_CODE_AUTO_COMPACT_WINDOW env over LEAD_WINDOW_CEIL (a later path wins, key by key) and the value Sampo
    sets; no file is written."""
    from sampo import cost
    win = env = pct = None
    for path in paths:
        s = _load_json(path)
        if not isinstance(s, dict):
            continue
        if "autoCompactWindow" in s:
            win = s["autoCompactWindow"]
        e = s.get("env")
        if isinstance(e, dict) and "CLAUDE_CODE_AUTO_COMPACT_WINDOW" in e:
            env = e["CLAUDE_CODE_AUTO_COMPACT_WINDOW"]
        if isinstance(e, dict) and "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE" in e:
            pct = e["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"]
    try:  # T-12650: Claude Code compacts at this percent of the window, so the compact point is window x pct
        pct = float(pct) if not isinstance(pct, bool) and 0 < float(pct) < 100 else 100.0
    except (TypeError, ValueError):
        pct = 100.0
    over, early = [], []
    for name, raw in (("autoCompactWindow", win), ("CLAUDE_CODE_AUTO_COMPACT_WINDOW", env)):
        n = cost.parse_tokens(raw) if isinstance(raw, (int, float, str)) and not isinstance(raw, bool) else None
        point = round(n * pct / 100) if n else 0
        if n and point > LEAD_WINDOW_CEIL:
            over.append(f"{name} {n}" + (f" (compacts at {point}, {pct:g}%)" if pct < 100 else ""))
        elif n and point < LEAD_WINDOW_CEIL:  # T-12650: a compact point below the lead's 750k is named, not hidden
            early.append(f"{name} {n} compacts at {point}" + (f" ({pct:g}%)" if pct < 100 else ""))
    if not over:
        note = f"; compacts below the lead's {LEAD_WINDOW_CEIL // 1000}k point: {'; '.join(early)}" if early else ""
        return Result("lead window", "PASS", "no settings file pins the lead's compaction window over "
                      f"{LEAD_WINDOW_CEIL // 1000}k" + note)
    if pct >= 100 and any(str(setup.LEAD_WINDOW_SET) in x for x in over):  # T-12650: Sampo's own window, without its percent
        cause = (f"Sampo sets autoCompactWindow {setup.LEAD_WINDOW_SET} with CLAUDE_AUTOCOMPACT_PCT_OVERRIDE "
                 f"{setup.COMPACT_PCT}, which these settings lack: add it, or lower the window by hand")
    else:
        cause = (f"Sampo sets autoCompactWindow {setup.LEAD_WINDOW_SET} and never replaces a value you set, "
                 "so lower it by hand")
    return Result("lead window", "WARN", "; ".join(over) + f": the lead re-reads its whole context on every turn and "
                  f"compacts late past {LEAD_WINDOW_CEIL // 1000}k; " + cause)


EMBED_PINS = ("bge-m3:567m", "nomic-embed-text:v1.5")  # T-2880: install.sh's EMBED_PINS (a test keeps them equal)


def check_design_critic():
    from sampo import critic
    if gap := critic.cli_gap():
        return Result("design critic", "WARN", gap)
    return Result("design critic", "PASS", "claude found on PATH. No model call made.")


def check_model_backends(p):
    """T-2489: the model layer's backends (fmmodels.registry: configured, reachable local, keyed cloud), local or
    cloud, and which uses are live; information only, so it never fails the doctor."""
    from sampo import models
    try:
        live = sorted(f"{use} ({models.EXAM_RUN.search(text)[0]})" for use, text in models.live_decisions(p)) if p else []
        uses = "live: " + (", ".join(live) or "none")
    except Exception as e:
        uses = f"live: unavailable ({type(e).__name__})"
    try:
        reg = models.registry()
    except Exception as e:  # Registry discovery and the project's saved adoption decisions are independent.
        return Result("model backends", "PASS", f"couldn't list them ({type(e).__name__}); {uses}")
    if not reg:
        return Result("model backends", "PASS", "no backend: decide() answers by rule only "
                      f"($FOREMAN_HOME/models.json or a local server adds one); {uses}")
    kind = lambda b: "local" if b.get("local") else "own" if b.get("own") else "cloud"  # noqa: E731  T-2494
    # T-12414: the model each one serves beside its name: the tallies are kept per served model, and a profile can change its
    served = lambda b: str((b.get("profile") or {}).get("model") or b.get("name"))  # noqa: E731
    said = lambda b: c.plain(str(b.get("name")))[:40] + (  # noqa: E731
        f" ({c.plain(served(b))[:40]})" if served(b) != str(b.get("name")) else "")
    names = lambda k: ", ".join(said(b) for b in reg if kind(b) == k) or "none"  # noqa: E731
    sens = "; sensitive: local only" if p and c.read_meta(p).get("sensitive") else ""
    try:  # T-2880: the local embedders the moons funnel uses, and the pinned ones install.sh --local-models pulls
        have = [str(e.get("name")) for e in models.embedding_profiles()]
    except Exception:  # noqa: BLE001  a note, not a failure
        have = []
    emb = f"; embedders: {', '.join(c.plain(n)[:40] for n in have) or 'none'}" + "".join(
        f"; missing pin: {m} (ollama pull {m})" for m in EMBED_PINS if m.split(":")[0] not in {n.split(":")[0] for n in have})
    return Result("model backends", "PASS", f"local: {names('local')}; own: {names('own')}; cloud: {names('cloud')}; "
                                            f"{uses}{emb}{sens}")


def check_model_purposes():
    """T-3750: a local profile with no purposes is a generalist that routing never matches by job, so a warn names them;
    `sampo models tag --cards DIR` tags each from its own model card (DIR/NAME.md)."""
    from sampo import modelcard
    try:
        _, missing = modelcard.listing()
    except Exception as e:  # noqa: BLE001  a bad models.json is check_model_backends's note
        return Result("model purposes", "PASS", f"couldn't read them ({type(e).__name__})")
    if not missing:
        return Result("model purposes", "PASS", "every local profile declares purposes")
    return Result("model purposes", "WARN", f"{len(missing)} local profile(s) without purposes: "
                  f"{', '.join(c.plain(str(n))[:40] for n in missing[:12])}; sampo models tag --cards DIR tags them from their cards")


def check_agent_hosts():
    """T-10610: Codex, Gemini CLI and opencode where Sampo is installed: a warning when the guard does not run there (hooks off,
    or not trusted while Codex was used), or when the install is not this version's. A host nobody uses is no warning."""
    from sampo import agents
    wired, bad = [], []
    for name in agents.NAMES:
        try:
            row = agents.status(name)
            if row["installed"] and name != "aider":
                wired.append(name)
                said = agents.warnings(row)
                if row["stale"] or row["old"] or row["off"] or row["used"] and not row["ran"] or any(k["gone"] and k["said"] for k in row["kept"]):
                    bad.append(f"{name}: {'; '.join(said)}")
        except (OSError, ValueError) as e:
            bad.append(f"{name}: can't be read ({c.fit(c.plain(str(e)), 100)})")
    return Result("other coding agents", "WARN" if bad else "PASS",
                  ". ".join(bad) or (f"wired: {', '.join(wired)}" if wired else "none is wired (sampo agents install NAME)"))


def check_keys():
    """T-5318: the keys line: models.key_check's findings (a secrets file others can read or another user owns, a profile
    whose key_env has no value, a server that answered 401 or 403), by name and reason only; never a key value. A warn,
    because a missing key costs one backend, not the doctor's verdict. `sampo doctor --fix` repairs the file mode."""
    from sampo import bus, models
    try:
        found = models.key_check()
        registered = bus.remotes()  # T-5318: the boxes whose cached record reads key refused, by name only
        refused = [f"{n} key refused" for n in sorted(registered) if (bus.box_health(n, registered) or {}).get("reach") == "key refused"]
    except Exception as e:  # noqa: BLE001  a bad models.json is check_model_backends's note
        return Result("keys", "PASS", f"couldn't read them ({type(e).__name__})")
    if not found and not refused:
        return Result("keys", "PASS", "no key problem found")
    lines = [f"{x['what']} {c.plain(str(x['name']))[:200]}: {c.plain(x['why'])}" for x in found[:6]] + refused
    return Result("keys", "WARN", "; ".join(lines) + (f"; and {len(found) - 6} more" if len(found) > 6 else ""))


def _fix_keys():
    """T-5318: a secrets file the user owns that others can read is set to 600 and the change said; one another user owns
    is left untouched and named."""
    from sampo import models
    path = models.secrets_path()
    try:
        st = os.stat(path)
    except OSError:
        return "no secrets file to repair"
    if st.st_uid != os.getuid():
        return f"{path} is owned by another user: left untouched (its owner can chmod 600 it)"
    if st.st_mode & 0o077:
        os.chmod(path, 0o600)
        return f"set {path} to 600 (it was {st.st_mode & 0o777:03o})"
    return "the secrets file is already private"


def check_card_calls(days=14):
    """T-5613: the calling cards line: the real calls in the last `days` (calls.jsonl and the half it rotated to; a bench
    arm's or a test's call leaves out), the cards never called in that window, and the lowest pass rate among the cards
    called. It reads the ledger and the card folders, never calls a card or a model. A card to retire or one that can't
    load is a warning (T-5617, T-13894); the line never fails the doctor."""
    from datetime import timedelta
    from sampo import callcards
    try:
        since = (c.clock() - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        called = {n: s for n, s in callcards.call_stats(since).items() if s["calls"]}
        loaded, broken = callcards.cards()
        names = set(loaded)
    except Exception as e:  # a torn ledger or a broken card folder is a note, not a failure
        return Result("calling cards", "PASS", f"couldn't count them ({type(e).__name__})")
    plural = lambda n, word: f"{n} {word}" + ("" if n == 1 else "s")  # noqa: E731
    real = sum(s["calls"] for s in called.values())
    idle = plural(len(names - set(called)), "card")
    out = f"{plural(real, 'real call')} in {days} days; {idle} never called in the window"
    if called:  # the lowest rate, ties by name; a card that only failed machine checks sits at the prior 1/2
        low = min(called, key=lambda n: (called[n]["rate"], n))
        out += f"; lowest pass rate: {c.plain(low)[:40]} {called[low]['rate']:.2f}"
    # T-5617: flagged, never removed: a person lists them with prune and retires them with its --apply
    retire = sorted(n for n, s in called.items() if n in names and s["fresh"] >= RETIRE_CALLS and s["rate"] < RETIRE_RATE)
    if retire:
        out += "; retire? " + c.joinmore([f"{c.plain(n)[:40]} ({called[n]['rate']:.2f} over {called[n]['fresh']} fresh calls)"
                                          for n in retire], 5) + " (sampo card prune lists them; nothing was removed)"
    if broken:  # T-13894: a card its own patterns or manifest keep out was silent everywhere but card list
        out += f"; {plural(len(broken), 'card')} can't load: " + c.joinmore(
            [f"{c.plain(n)[:40]} ({c.fit(c.plain(str(why)), 100)})" for n, why in sorted(broken.items())], 3)
    return Result("calling cards", "WARN" if retire or broken else "PASS", out)


RETIRE_CALLS, RETIRE_RATE = 10, 0.3  # T-5617: a card with this many fresh calls and a pass rate under this reads "retire?"


def _pinned_models():
    """T-2643: {model name: [modules pinning it]}: rune.REVIEW_MODELS (also the moonshot rater's top model) and the
    exam and steer defaults (T-2748: the sampo module names)."""
    from sampo import rune
    pins = {}
    for m in rune.REVIEW_MODELS:
        pins.setdefault(m, []).append("rune")
    pins[rune.REVIEW_MODELS[-1]].append("moons")
    for mod in ("louhi", "steer"):
        pins.setdefault("sonnet", []).append(mod)
    return pins


def check_model_pins(pins=None):
    """T-2643: each pinned model name still answers a one-line call through fmideas.run_child (no tools, hooks or MCP
    servers; budget-checked). Probed at most once a day (the cache keys on the day); quiet when claude is absent; a
    call that fails or times out is a WARN naming the model and its pinning modules (a dead name or a login to check)."""
    if not shutil.which("claude"):
        return Result("model pins", *_no_claude("claude isn't on PATH: no probe"))
    # T-4196, T-14694: the probe is a claude child, which a pause (the machine's, this project's) refuses: the doctor died of
    # it and every gate with it
    if c.launch_paused(c.launch_target()):
        return Result("model pins", "PASS", "paused: no probe (it starts a claude child); probed after sampo pause off")
    pins = pins or _pinned_models()
    warnings = set()

    def probe():
        from sampo import ideas
        dead = []
        for m, mods in pins.items():
            try:  # review: Foreman's one child runner: no tools, hooks or MCP servers, budget-checked (T-0295)
                ideas.run_child("model-probe", "Reply with OK.", "OK?", m, 60, detail=m, login_warnings=warnings)
            except ValueError:
                dead.append(f"{m} (pinned in {', '.join(mods)})")
        if dead:
            return Result("model pins", "WARN", "no answer from " + "; ".join(dead) + ": update the pin or check the login")
        return Result("model pins", "PASS", f"{len(pins)} pinned models answered")
    result = _cached("model pins", sorted(pins), probe)
    # The cache spans accounts. Only report expiry on a fresh probe, outside that cache.
    if warnings:
        return Result(result.name, "WARN", result.detail + ". " + " ".join(sorted(warnings)))
    return result


def check_self_fixes(p, now=None):
    """T-2365: the self-fix trials whose window closed in the last 7 days (the verdicts the digest stored, no
    regrading), held against not held; a WARN only when one didn't hold (its FIX is already filed)."""
    if not p:
        return Result("self-fixes", "PASS", "no project here")
    import datetime
    from sampo import trials
    now = now or datetime.datetime.now(datetime.timezone.utc)
    n = {"held": 0, "didn't hold": 0, "unmeasured": 0}
    for t in trials.load(p):
        if not (isinstance(t, dict) and t.get("kind") == "self-fix" and t.get("verdict") in n):
            continue
        try:
            due = trials._t(t["at"]) + datetime.timedelta(days=int(t["by"]))
        except (KeyError, TypeError, ValueError):
            continue
        if now - datetime.timedelta(days=7) <= due <= now:
            n[t["verdict"]] += 1
    if not any(n.values()):
        return Result("self-fixes", "PASS", "none settled in the last 7 days")
    held, bad, unmeasured = n["held"], n["didn't hold"], n["unmeasured"]
    return Result("self-fixes", "WARN" if bad else "PASS", f"last 7 days: {held} held, {bad} didn't hold"
                  + (f", {unmeasured} unmeasured" if unmeasured else ""))


def check_worlds(p, days=30):
    """T-2398: done tasks closed in the last `days` whose newest proof run leaned on another world than today's (the
    interpreter's version or a repo-root lockfile changed since): their checks passed in a world that's gone."""
    if not p:
        return Result("proof worlds", "PASS", "no project here")
    from sampo import outcomes
    now_h, now_parts = c.world(p.root)
    kept, moved = c.worlds(), []
    for b in c.load_briefs(p):
        age = c.age_days(outcomes.done_at(b)) if b.status == "done" else None
        hs = re.findall(r"\[world ([0-9a-f]{10})\]", "\n".join(b.evidence())) if age is not None and age <= days else []
        if hs and hs[-1] != now_h:
            old = kept.get(hs[-1])
            what = sorted(k for k in set(old or {}) | set(now_parts) if (old or {}).get(k) != now_parts.get(k))
            moved.append(f"{b.id} ({', '.join(what)} changed)" if old else f"{b.id} (world {hs[-1]} not on record)")
    if not moved:
        return Result("proof worlds", "PASS", f"no done task of the last {days} days was proved in a world that moved")
    return Result("proof worlds", "WARN", f"{len(moved)} done task(s) proved in a world that moved since: "
                  + "; ".join(moved[:5]) + (" …" if len(moved) > 5 else "") + "; rerun their checks")


def check_night_timers(p):
    """T-2357: night timers staged and waiting for the user's yes, and installed ones that run another Sampo home."""
    import glob
    notes = ["night timers staged, waiting for your yes (fm todo)"] if p and os.path.isfile(
        os.path.join(p.dir, "night", "staged", "plan.json")) else []
    home = os.path.realpath(c.foreman_home())
    from sampo import night  # T-9443: no absolute unit folder (HOME, XDG_CONFIG_HOME) means no installed unit to read
    udir = night._unit_dir_or_none()
    for path in sorted(glob.glob(os.path.join(udir, "foreman-night-*.service"))
                       + glob.glob(os.path.join(udir, "foreman-tick-*.service")) if udir else []):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                m = re.search(r'(?m)^Environment="FOREMAN_HOME=([^"\n]*)"', f.read(65536))
        except OSError:
            continue
        if m and os.path.realpath(m.group(1)) != home:
            notes.append(f"{c.plain(os.path.basename(path))} runs another Sampo home ({c.plain(m.group(1))[:120]}): "
                         "fm night --uninstall from there, or remove the unit")
    notes += [f"{u} {why}" + ("" if u == "systemd" else f" → journalctl --user -u {u}.service")
              for u, why in night.liveness()]  # T-2542: an installed timer that stopped firing or fails, from systemd's own record
    live = len(glob.glob(os.path.join(udir, "foreman-night-*.timer")) + glob.glob(os.path.join(udir, "foreman-tick-*.timer"))
               if udir else [])
    blind = "".join(f"; tick can't watch {c.plain(str(k))[:20]}: {c.plain(str(why))[:160]}"  # T-2607: info, not a WARN
                    for k, why in (night.blind_state(p).get("blind") or [] if p else []))
    return Result("night timers", "WARN" if notes else "PASS", (c.joinmore(notes, 4, "; ") or "none staged; none of another home"
                  + (f"; {live} installed timer(s) firing, last runs ok (systemd)" if live else "")) + blind)


RELEASE_DAYS, RELEASE_BULLETS = 14, 150  # T-2597: past either, the Unreleased notes are waiting on a release


def check_release_age(root):
    """T-2597: CHANGELOG.md's Unreleased section, its bullets and the days since the newest '## X.Y.Z — date' heading:
    a WARN naming fm release past RELEASE_DAYS or RELEASE_BULLETS. No CHANGELOG or no Unreleased heading passes."""
    import datetime
    try:
        with open(os.path.join(root, "CHANGELOG.md"), encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return Result("release age", "PASS", "no CHANGELOG.md")
    m = re.search(r"(?ms)^## Unreleased\n(.*?)(?=^## \d)", text + "\n## 0")
    if not m:
        return Result("release age", "PASS", "no Unreleased section")
    n = len(re.findall(r"(?m)^- ", m.group(1)))
    last = re.search(r"(?m)^## (\d+\.\d+\.\d+) — (\d{4}-\d{2}-\d{2})", text)
    days = (datetime.date.today() - datetime.date.fromisoformat(last.group(2))).days if last else None
    since = f"{days} days since {last.group(1)}" if last else "no release yet"
    if n and ((days is not None and days >= RELEASE_DAYS) or n >= RELEASE_BULLETS):
        return Result("release age", "WARN", f"{n} unreleased CHANGELOG entries, {since}: fm release")
    return Result("release age", "PASS", f"{n} unreleased entr{'y' if n == 1 else 'ies'}, {since}")


STALE_DAYS = 21  # T-3989: a recording this old whose depicted code changed since is due a re-record
RECORDED = ("demo", "docs/assets/screens")  # where recordings live; the scripts that make them (*.py) aren't ones


# T-3989: each recording (first glob that matches): the code it shows (None: an input log or a chart drawn from data,
# read for retired names only) and how to make it again. A file under RECORDED that no glob matches is flagged.
RECORDINGS = [
    ("demo/demo.*", "plugin/lib/sampo/demo.py", "python3 demo/record.py --mp4"),
    ("demo/code-tui.jsonl", None, "edit its events (sampo smith tui --events plays them)"),
    ("demo/code-tui*", "plugin/lib/sampo/smithtui.py", "sampo smith tui --record demo/code-tui.mp4 --events "
     "demo/code-tui.jsonl and sampo smith tui --tour --snapshot demo/code-tui-tour.svg"),
    ("demo/live.*", "mods/sampo-ui", "python3 demo/record_live.py"),
    ("demo/examples/*", None, "edit its events (the site draws each one's last screen)"),
    ("demo/figures/*", None, "python3 demo/readme_figures.py --refresh"),
    ("docs/assets/screens/claude-code.png", "mods/sampo-ui", "python3 demo/record_live.py"),
    ("docs/assets/screens/shots.json", None, "sampo readme shots (it rewrites this record with each shot)"),  # generated: readme shots
    ("docs/assets/screens/smith-tui-*", "plugin/lib/sampo/smithtui.py", "sampo smith tui --events "
     "demo/examples/feature.jsonl --snapshot docs/assets/screens/smith-tui-dark.svg (and -light)"),
]
_PIXELS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4")


def _recording_text(path):
    """A recording's words: a cast's output joined, an SVG's text with each element a word apart (svg-term places
    words by x, with no spaces between them), terminal colour codes dropped. '' for pixels."""
    if path.endswith(_PIXELS):
        return ""
    raw = _read(path) or ""
    if path.endswith(".cast"):
        out = []
        for line in raw.splitlines()[1:]:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if isinstance(e, list) and len(e) > 2 and isinstance(e[2], str):
                out.append(e[2])
        raw = "".join(out)
    elif path.endswith(".svg"):
        import html
        raw = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", raw)


def _recipe(root, f):
    """T-4006: the command the record beside a docs/assets/screens shot (its shots.json entry, which sampo readme
    shots writes) says makes it again; None without one."""
    from sampo import readme
    prefix = readme.SCREENS.replace(os.sep, "/") + "/"
    if not f.startswith(prefix):
        return None
    try:
        with open(os.path.join(root, readme.SCREENS, readme.RECORD), encoding="utf-8") as fh:
            rec = json.load(fh)
    except (OSError, ValueError):
        return None
    got = rec.get(f[len(prefix):]) if isinstance(rec, dict) else None
    cmd = got.get("cmd") if isinstance(got, dict) else None
    if not isinstance(cmd, str) or not cmd:
        return None
    return c.fit(" ".join(c.plain(cmd).split()), 400)  # T-7609: the record's text is printed, so one defanged line


def recording_problems(root, age=True, now=None):
    """T-3989: (lines, aged) for the stale recordings in a Sampo checkout. lines: one whose text shows a name Sampo
    retired (fm, the old product name, an old verb from cli.RENAMES), or that no RECORDINGS glob maps; both hold for a
    tree whatever the date. aged (with age): one older than STALE_DAYS whose depicted code has commits since, unless
    it has uncommitted changes (a re-record not yet committed). Each line ends with how to make it again. ([], [])
    outside a Sampo checkout."""
    import fnmatch
    if not os.path.isdir(os.path.join(root, "plugin", "lib", "sampo")):
        return [], []
    from sampo import cli
    renamed = {}
    for new, olds in cli.RENAMES.items():
        renamed.setdefault(olds[0], new)  # code is smith now; genesis is rune (its first new name)
    r = _run(c.git_argv(root, "ls-files", "-z", "--", *RECORDED), timeout=30)
    if r.returncode and os.path.lexists(os.path.join(root, ".git")):  # an installed copy is no checkout: nothing to list
        return ["git could not list the recordings"], []
    files = [f for f in r.stdout.split("\0") if f and not f.endswith(".py")] if r.returncode == 0 else []
    last, aged = {}, []
    if age and files:
        st = _run(c.git_argv(root, "status", "--porcelain", "-z", "--", *RECORDED), timeout=30)
        fresh = {e[3:] for e in st.stdout.split("\0") if len(e) > 3} if st.returncode == 0 else set()
        log = _run(c.git_argv(root, "log", "--format=%x01%ct", "--name-only", "-z", "--", *RECORDED), timeout=60)
        parsed = c.git_log_names(log.stdout) if log.returncode == 0 else None
        for at_s, names in parsed if parsed is not None else []:  # unread history: no last-touch times (a display)
            for name in names:
                last.setdefault(name, int(at_s))  # newest first: the first commit seen is the file's last
        for f in fresh:
            last.pop(f, None)
    now = time.time() if now is None else now
    out, times = [], {}
    for f in files:
        hit = next((x for x in RECORDINGS if fnmatch.fnmatch(f, x[0])), None)
        if hit is None:
            out.append(f"{f}: no doctor.RECORDINGS entry says what it shows")
            continue
        _, module, remake = hit
        remake = _recipe(root, f) or remake  # T-4006: the command its shot's record says made it
        said = []
        for m in re.finditer(r"\b(fm|sampo)\s+([a-z][\w-]*)|\b(Sampo|Foreman)\b", _recording_text(os.path.join(root, f))):
            prog, verb, name = m.groups()
            if name:
                if name != "Sampo":  # the product's old name
                    said.append(f"`{name}` (now `Sampo`)")
            elif prog != "sampo" or verb in renamed:
                said.append(f"`{prog} {verb}` (now `sampo {renamed.get(verb, verb)}`)")
        if said:
            out.append(f"{f} shows {c.joinmore(list(dict.fromkeys(said)), 3, ', ')}: {remake}")
            continue
        if module and f in last and now - last[f] >= STALE_DAYS * 86400:
            if module not in times:
                g = _run(c.git_argv(root, "log", "-1", "--format=%ct", "--", module), timeout=30)
                times[module] = int(g.stdout.strip() or 0) if g.returncode == 0 else 0
            if times[module] > last[f]:  # no day or commit counts: scout keys a finding on its text
                aged.append(f"{f} (recorded {time.strftime('%Y-%m-%d', time.gmtime(last[f]))}) is over {STALE_DAYS} "
                            f"days old and {module} changed since: {remake}")
        if age and f in VIDEOS:
            aged += _video_lag(root, f, VIDEOS[f], last, remake)
    return out, aged


VIDEOS = {"demo/demo.mp4": "demo/demo.cast", "demo/live.mp4": "demo/live.cast"}  # T-5039: video -> its cast
VIDEO_SLACK = 2.0  # seconds a video's length may differ from its cast's


def _cast_seconds(path):
    """T-5039: a cast's length: its last event's time. None when unreadable or empty."""
    end = None
    for line in (_read(path) or "").splitlines()[1:]:
        try:
            ev = json.loads(line)
            t = float(ev[0])
        except (ValueError, TypeError, IndexError, KeyError, OverflowError, RecursionError):
            continue
        if math.isfinite(t):
            end = max(end or 0.0, t)
    return end


def _video_seconds(path):
    """T-5039: a video's length by ffprobe; None without ffprobe or when it can't read the file."""
    if not shutil.which("ffprobe"):
        return None
    r = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], timeout=30)
    try:
        return float(r.stdout.strip()) if r.returncode == 0 else None
    except ValueError:
        return None


def _video_lag(root, video, cast_rel, last, remake):
    """T-5039: lines for a video that fell out of step with the cast it is rendered from: its last commit older than
    the cast's (by git commit time, since a checkout resets file times; a file with uncommitted changes is a re-record
    waiting for its commit and was dropped from `last`), or its length over VIDEO_SLACK seconds off the cast's
    (ffprobe, skipped without it). Text without a day count or length that moves, so scout keys a finding once."""
    out = []
    v_at, c_at = last.get(video), last.get(cast_rel)
    if v_at is not None and c_at is not None and v_at < c_at:
        out.append(f"{video} (committed {time.strftime('%Y-%m-%d', time.gmtime(v_at))}) is older than {cast_rel} "
                   f"(committed {time.strftime('%Y-%m-%d', time.gmtime(c_at))}), which it is rendered from: {remake}")
    have, want = _video_seconds(os.path.join(root, video)), _cast_seconds(os.path.join(root, cast_rel))
    if have is not None and want is not None and abs(have - want) > VIDEO_SLACK:
        out.append(f"{video} runs {round(have)} s but {cast_rel} runs {round(want)} s (over {VIDEO_SLACK:g} s apart): "
                   f"{remake}")
    return out


def check_recordings(root):
    """T-3989: recording_problems as a doctor line. A retired name or an unmapped file FAILs (a lane that renames a verb
    re-records in the same change); age only WARNs, since sampo check runs the doctor and a gate must not turn red
    with the calendar. Scout files either into the inbox (scout.WORK_WARNS), so sampo next works it."""
    bad, aged = recording_problems(root)
    if bad or aged:
        return Result("recordings", "FAIL" if bad else "WARN", c.joinmore(bad + aged, 3, "; "))
    return Result("recordings", "PASS", "every recording current" if os.path.isdir(
        os.path.join(root, "plugin", "lib", "sampo")) else "not a Sampo checkout")


def check_anergy():
    """T-2563: permission prompts approved by reflex (5+, median within 2 s, every one read-only): the allow rule that
    would retire each. Advisory: Sampo never applies a rule; the user does."""
    from sampo import anergy
    r = anergy.report()
    if not r["prompts"]:  # T-2588: an empty store says why, so the row isn't read as a verdict
        return Result("reflex prompts", "PASS", "no permission prompts recorded yet (bypass mode shows none; "
                                                "T-2565 checks after sessions that show prompts)")
    head = f"{r['prompts']} prompt(s), {r['timed']} timed"
    if not r["reflex"]:
        return Result("reflex prompts", "PASS", f"{head}; none qualified")
    return Result("reflex prompts", "PASS", f"{head}; approved by reflex, retire with an allow rule if you agree: "
                  + c.joinmore([f"{cls} ({n}×, median {m}s)" for cls, n, m in r["reflex"]], 4, "; "))


def check_muted_triggers(p):
    """T-2355: a muted trigger files nothing, so each one is named here with the command that brings it back."""
    from sampo import triggers
    if not p:
        return Result("muted triggers", "PASS", "no project here")
    names = set(triggers._load(p, "trigger-routes.json")) | set(triggers._load(p, "trigger-table.json"))
    muted = sorted(t for t in names if triggers.row(p, t)["route"] == "muted")
    if not muted:
        return Result("muted triggers", "PASS", "no trigger is muted")
    return Result("muted triggers", "WARN", "; ".join(f"{t} is muted (fm triggers set {t} --route inbox)" for t in muted[:4])
                  + (f"; … {len(muted) - 4} more (fm triggers)" if len(muted) > 4 else ""))


def check_skill_routing(p):
    """T-3877: a skill the project writes under .claude/skills is measured like Sampo's own: each of its requests must
    route to it (skillroute.measure); a damaged routing file is named, never read as empty."""
    from sampo import skillroute
    if not p:
        return Result("skill routing", "PASS", "no project here")
    try:
        skillroute._read_routing(os.path.join(p.root, skillroute.TRIGGERS), strict=True)
        rep = skillroute.measure(p.root)["project"]
    except (OSError, ValueError) as e:
        return Result("skill routing", "WARN", f"{skillroute.TRIGGERS} can't be read ({c.fit(str(e), 120)}): fix or "
                      "remove it; sampo new skill then adds rows to it")
    if not rep["rows"]:
        return Result("skill routing", "PASS", "no project skill has routing rows")
    if not rep["misses"]:
        return Result("skill routing", "PASS", f"{rep['hits']} of {rep['rows']} project requests route to their skill")
    return Result("skill routing", "WARN", "; ".join(f"{n!r}: {c.fit(r, 60)!r} routes to {(repr(got) if got else 'no skill')}"
                                                    for n, r, got in rep["misses"][:3])
                  + (f"; … {len(rep['misses']) - 3} more" if len(rep["misses"]) > 3 else ""))


def check_risk_off(p):
    """T-3752: the user turned the risk budget off; say so, who and when, and how it comes back."""
    from sampo import risk
    line = risk.off_line(p)
    return Result("risk budget", "WARN", f"{line}; /fm-risk on or sampo risk on restores it") if line else \
        Result("risk budget", "PASS", "the risk budget is on")


def check_child_launch():
    """T-5706 final round (4): whether Sampo's headless children (the audit reviewers, research, the lane pilot, ideas) can
    start: a folder of ours with no swappable parent to run them in (ideas.safe_root), a CLAUDE_CONFIG_DIR that is ours when
    set, and no CLAUDE.md, .claude or .mcp.json in that folder's parents that someone else wrote. Each refusal names the
    path that caused it; a WARN here is a run that would refuse to start, not a broken install."""
    from sampo import ideas
    try:
        root = ideas.safe_root()
    except OSError as e:
        return Result("child launch", "WARN", f"{e}: audit run, research and the lane pilot refuse to start; make that "
                                              "folder ours and unwritable by others, or set XDG_RUNTIME_DIR to one that is")
    bad = ideas.config_dir_problem()
    if bad:
        return Result("child launch", "WARN", f"CLAUDE_CONFIG_DIR {bad} is not a folder of ours with a safe chain above "
                                              "it: headless children refuse to start")
    planted = ideas._memory_in_chain(root)
    if planted:
        return Result("child launch", "WARN", f"{planted} would load as configuration in every headless child's folder "
                                              f"(under {root}): remove it, or it is not yours to leave there")
    return Result("child launch", "PASS", f"children run under {root}")


def check_pause():
    """T-4190: a pause is on: who set it and who lifts it (the user's stays theirs; a session's own `sampo pause off`)."""
    line = c.pause_line()
    return Result("pause", "WARN", f"{line}; nothing unattended starts while it is on") if line else \
        Result("pause", "PASS", "not paused")


def check_private_terms():
    """T-4804: the private-term list, when it exists, reads as a list. A FAIL when it can't: every outward scan, the
    mirror export and the genesis export refuse while it is broken (never a term, a path or the file's text here)."""
    try:
        terms, short = c._private_read()
    except c.PrivateTermsUnreadable:
        return Result("private terms", "FAIL", c.PRIVATE_UNREADABLE + ": repair or remove private-terms.json in the state "
                      "folder (sampo private list reads it once it is a JSON list of strings)")
    n = len(terms)
    if short:  # T-4804: dropped on purpose (a 2-letter word would redact everything), but never silently
        return Result("private terms", "WARN", f"{n} set; " + c.private_short_line(short) if n else
                      "no usable term: " + c.private_short_line(short))
    return Result("private terms", "PASS", f"{n} set" if n else "none set (sampo private add TERM)")


def check_steers(p, run=False):
    """T-2167: in a Genesis tower project every rule cited from a user steer has a check (--full runs them; fm genesis
    sweep always does). A FAIL, so fm check stops a commit that leaves a steer rule unchecked; a rule whose
    enforcement is still being built carries `--check "pending T-NNNN"`, which passes here and keeps the sweep red."""
    from sampo import rune  # lazy: only a tower project needs it, and it loads the exam modules
    if not p or not os.path.exists(os.path.join(rune.home(p), "gen-0.md")):
        return Result("steer checks", "PASS", "no Genesis tower here")
    waits = []  # T-8424: pending rows come back apart from the bad ones, so a decision's own words never sort a row
    bad = c.steer_checks(p, run=run, pending=True, waits=waits)
    if bad:
        return Result("steer checks", "FAIL", "; ".join(bad[:4]) + (f"; … {len(bad) - 4} more" if len(bad) > 4 else ""))
    if waits:  # a pending check passes here (its task is still building it) but is named, so the PASS is never false
        return Result("steer checks", "PASS", f"{len(waits)} rule(s) wait on a task: " + "; ".join(waits[:4]))
    return Result("steer checks", "PASS",
                  "every rule from a user steer has a check" + (" and it passes" if run else " (--full runs them)"))


def check_steer_quotes(p):
    """T-4845: each user-steer row no reader counts (its cite quotes no genuine prompt, it's dated before the sealed
    list but not in it, or the key is unusable), with why: a WARN, since the row is only ignored, never obeyed."""
    if not p:
        return Result("steer quotes", "PASS", "not in a Sampo project")
    bad = c.verified_steers(p)[1]
    if not bad:
        return Result("steer quotes", "PASS", "every user-steer row quotes a genuine prompt, or is in the sealed older list")
    lines = []
    for d, t, why in bad:  # T-14060: a refusal carries its row's tags before the decision; the decision is what is named
        lines.append(f"{d} {c.fit(c.plain(re.sub(r'^((?:\[[^\]]*\] )*)', '', t)), 60)}: {why}")
    return Result("steer quotes", "WARN", f"{len(bad)} steer row(s) don't count: " + "; ".join(lines[:3])
                  + (f"; … {len(lines) - 3} more" if len(lines) > 3 else ""))


PUBLISH_ONLY = ("claude.ai refuses a plugin with files in its bin/ folder",)  # T-11506: warnings only a store listing refuses


def _warnings(text):
    """T-11506: a `claude plugin validate` report's warnings: (the count its '⚠ Found N warning(s):' headers declare,
    the rows under them). The caller needs both: a row it can't read must not leave a partial list to judge."""
    declared, rows, on = 0, [], False
    for line in text.splitlines():
        m = re.match(r"⚠ Found (\d+) warnings?:", line)
        if m:
            declared, on = declared + int(m.group(1)), True
        elif not on or line.startswith("    ") or not line.strip():
            continue
        elif line.startswith("  ❯ "):
            rows.append(line[4:])
        else:
            on = False
    return declared, rows


def check_validate(home):
    if not shutil.which("claude"):
        return Result("plugin validate", *_no_claude())
    bad, publish = [], []
    for target in (home, os.path.join(home, "plugin")):
        r = _run(["claude", "plugin", "validate", "--strict", target])
        if r.returncode == 0:
            continue
        out = r.stdout + r.stderr
        declared, warns = _warnings(out)
        # T-11506: a strict-only failure whose every warning is publish-only is a WARN; anything else stays a FAIL
        if declared and len(warns) == declared and all(any(p in w for p in PUBLISH_ONLY) for w in warns) \
                and _run(["claude", "plugin", "validate", target]).returncode == 0:
            publish.append(f"{target}: {warns[0]}")
            continue
        tail = out.strip().splitlines()[-1:] or ["failed"]
        bad.append(f"{target}: {tail[0]}")
    if bad:
        return Result("plugin validate", "FAIL", "; ".join(bad))
    if publish:
        return Result("plugin validate", "WARN", "; ".join(publish) + " (publish-only: Sampo is not published there)")
    return Result("plugin validate", "PASS", "marketplace and plugin pass --strict")


# repo-relative protected core, for comparing with git; the guard's own list (fmguard._is_core, _protected_roots) also
# covers paths outside the repo (settings, ~/.claude.json, state): change both together
CORE_PATHS = ("plugin/lib", "plugin/bin", "plugin/hooks", "plugin/evals",
              *(f"plugin/rules/{n}" for n in c.RULES_NAMES), "BUILD_PROMPT.md")  # T-5048: the file and its old-name link


def check_core_integrity(home, task=None):
    """Protected core that differs from the last commit: a half-applied edit, or a change nobody reviewed. T-1998: what
    the active task (a brief) changes inside its own scope globs is its work in progress, not a warning."""
    if not os.path.exists(os.path.join(home, ".git")):  # a worktree's .git is a file
        return Result("core integrity", "PASS", "not a git checkout: nothing to compare")
    st = _run(c.git_argv(home, "status", "--porcelain", "--", *CORE_PATHS))
    if st.returncode:  # T-15181: a git that failed prints nothing, which is no answer
        return Result("core integrity", "WARN", "git could not compare protected core with the last commit")
    changed = [l[3:] for l in st.stdout.splitlines() if len(l) > 3]
    if task is not None and task.meta.get("scope"):
        outside = c.scope_drift(task, changed)
        if changed and not outside:
            return Result("core integrity", "PASS", f"core differs only inside {task.id}'s scope "
                          f"({c.joinmore(changed, 6)}): it commits them when it finishes")
        changed = outside
    return Result("core integrity", "WARN" if changed else "PASS",
                  f"protected core differs from the last commit: {', '.join(changed[:6])}"
                  + (f" (+{len(changed) - 6} more)" if len(changed) > 6 else "")
                  + " — commit it through a task, or git checkout it back" if changed
                  else "protected core matches the last commit")


def _staged_added_lines(repo, path):
    """T-3892: the lines a staged change adds to one file: the '+' lines after its first hunk header, so a line whose
    text starts with '++ ' (a '+++ ' in the diff) is still read, and the file header is not (T-3989: decoded with
    errors=replace, so a staged video can't crash the doctor). None when git can't show it."""
    out, in_hunk = [], False
    r = _run(c.git_argv(repo, "diff", "--cached", "-U0", "--no-renames", "--", path), errors="replace")
    if r.returncode:
        return None
    for l in r.stdout.splitlines():
        if l.startswith("@@"):
            in_hunk = True
        elif in_hunk and l[:1] == "+":
            out.append(l)
    return out


def check_sampo_mirror(p):
    """T-3322: a repo that tracks its .sampo/ while sync is off has a committed mirror that stops updating. WARN names
    it; sync on, no tracked mirror, or no project is PASS."""
    if p is None or c.read_meta(p).get("sync"):
        return Result("sampo mirror", "PASS", "sync is on, or no tracked .sampo/ to keep in step")
    listed = c.git_names(p.root, "ls-files", "--", c.MIRROR, timeout=30)
    if listed is None:  # T-14145: an unreadable listing is a WARN, not a PASS that hides a tracked mirror
        return Result("sampo mirror", "WARN", "git could not list the tracked .sampo/, so its mirror can't be checked")
    if not listed:
        return Result("sampo mirror", "PASS", "no tracked .sampo/ with sync off")
    return Result("sampo mirror", "WARN", f"{p.slug} tracks {c.MIRROR}/ but sync is off, so the committed mirror stops "
                  "updating: run `sampo sync on` to bring it back in step")


def check_git_hygiene(repo):
    tracked_r = _run(c.git_argv(repo, "ls-files", "-ci", "--exclude-standard", "-z"))
    tracked = c.git_paths(tracked_r.stdout) if tracked_r.returncode == 0 else None
    if tracked is None:  # what is tracked under an ignore rule is the check: unread means FAIL, never PASS
        return Result("git hygiene", "FAIL", "git could not list the ignored files that are tracked")
    # T-0382: --no-renames, or a staged rename that also adds a secret (R, not A or M) is never scanned
    staged_r = _run(c.git_argv(repo, "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=AM", "-z"))
    if staged_r.returncode:
        return Result("git hygiene", "FAIL", "git could not list the staged files")
    staged = [f for f in staged_r.stdout.split("\0") if f]
    # T-3892: only the lines the change adds (a new file: all of them), so a file that already held one isn't blocked;
    # T-3989: decoded with errors="replace", so a staged video can't crash the doctor
    lines = {p: _staged_added_lines(repo, p) for p in staged}
    unread = [p for p, got in lines.items() if got is None]
    secrets = [p for p, got in lines.items() if got and (lambda t: c.redact(t) != t)("\n".join(l[1:] for l in got))]
    bad = [f"ignored but tracked: {', '.join(tracked)}"] if tracked else []
    bad += [f"git could not show what is staged in: {', '.join(unread)}"] if unread else []
    bad += [f"secret-like content staged in: {', '.join(secrets)}"] if secrets else []
    return Result("git hygiene", "FAIL" if bad else "PASS", "; ".join(bad) or "nothing ignored is tracked; no secrets staged")


def _sibling_worktree(wired, running):
    """T-3406: the wiring points at a repo's main checkout and we run from a linked worktree of it. Directional: a
    stale wiring into an old worktree, judged from main, stays a FAIL. A git error or timeout is False."""
    if not (wired and os.path.isabs(wired)):  # '' would make git -C use the cwd's repo
        return False

    def dirs(p):
        r =[_run(["git", "-C", p, "rev-parse", "--path-format=absolute", f], timeout=10) for f in ("--git-dir", "--git-common-dir")]
        return [x.stdout.strip() for x in r] if all(x.returncode == 0 for x in r) else None
    w, r = dirs(wired), dirs(running)
    return bool(w and r and w[0] == w[1] and r[0] != r[1] and w[1] == r[1])


def _cmd_path(cmd):
    """The program of a statusLine command (its first word); the whole command when it can't be parsed."""
    try:
        return shlex.split(cmd)[0]
    except (ValueError, IndexError):
        return cmd


WORKTREE_WARN = "checking a worktree of the installed checkout"


def check_statusline(settings, manifest, wrapper):
    if manifest is None:
        return Result("statusline", *(_no_claude() if not shutil.which("claude") else
                                      ("WARN", "Sampo not wired into ~/.claude (fm install-user)")))
    cmd = ((settings or {}).get("statusLine") or {}).get("command")
    if cmd == wrapper and "statusLine_original" in manifest:
        orig = (manifest.get("statusLine_original") or {}).get("command")
        return Result("statusline", "PASS", f"Sampo wrapper in place; original preserved ({orig or 'none'})")
    if cmd and manifest and "statusLine_original" in manifest and os.path.exists(_cmd_path(cmd)) \
            and _sibling_worktree(os.path.dirname(_cmd_path(cmd)), os.path.dirname(wrapper)):
        return Result("statusline", "WARN", f"{WORKTREE_WARN}: statusLine is {cmd!r}")
    return Result("statusline", "FAIL", f"statusLine is {cmd!r}, not the Sampo wrapper recorded at install")


def check_deny_rules(settings, manifest):
    if not manifest:
        return Result("deny rules", *(_no_claude() if not shutil.which("claude") else ("WARN", "not wired")))
    deny = set(((settings or {}).get("permissions") or {}).get("deny") or [])
    missing = [r for r in manifest.get("deny_added", []) if r not in deny]
    return Result("deny rules", "FAIL" if missing else "PASS",
                  f"missing: {', '.join(missing)}" if missing else f"{len(manifest.get('deny_added', []))} Sampo deny rules present")


def check_rules_symlink(plugin=PLUGIN):
    rules = os.path.join(os.path.expanduser("~"), ".claude", "rules")
    link = next((os.path.join(rules, n) for n in c.RULES_NAMES if os.path.lexists(os.path.join(rules, n))),
                os.path.join(rules, c.RULES_FILE))
    target = c.rules_path(plugin)
    if not os.path.lexists(link):
        return Result("rules symlink", *(_no_claude() if not shutil.which("claude") else
                                         ("WARN", f"{link} missing (fm install-user)")))
    ok = os.path.realpath(link) == os.path.realpath(target)
    if not ok and os.path.exists(link) and _sibling_worktree(os.path.dirname(os.path.realpath(link)), os.path.dirname(os.path.realpath(target))):
        return Result("rules symlink", "WARN", f"{WORKTREE_WARN}: {link} → {os.path.realpath(link)}")
    old = os.path.join(plugin, "rules", c.RULES_OLD)
    if not ok and os.path.isfile(old) and not os.path.islink(old) and os.path.realpath(link) == os.path.realpath(old):
        return Result("rules symlink", "WARN", f"{link} reads the text stub {old}, not {c.RULES_FILE} (a checkout without "
                      f"symlinks): run sampo setup to repoint it at {c.RULES_FILE}")
    if ok and os.path.isfile(target) and not (os.path.islink(old) and os.path.realpath(old) == os.path.realpath(target)):
        # T-5048: a checkout without symlink support writes foreman.md as a text file: a link made before the move
        # (it names foreman.md) then reads that stub, not the rules
        return Result("rules symlink", "WARN", f"{old} isn't a symlink to {c.RULES_FILE} (a checkout without symlinks: "
                      f"git config core.symlinks true, then check the file out again)")
    return Result("rules symlink", "PASS" if ok else "FAIL", f"{link} → {os.path.realpath(link)}")


def _fenced_link(name):
    # T-13477. The exempt CLI has a fixed PATH and no caller shell. Starting a login shell
    # here would run a profile and report its result as the caller's environment.
    if py._fence_exempt():  # T-14385: the one rule for which exempt name counts
        return Result(f"{name} link", "WARN", "Link target matches. Login shell check skipped under the write fence's fixed PATH.")


def _login_fm(shell=None, command="fm"):
    """T-1333: the fm (T-4841: or sampo) a fresh login shell finds (only its profile's PATH, as a new terminal has): its
    path, '' when it finds none, None when no login shell could be asked."""
    shell = shell or os.environ.get("SHELL") or "/bin/sh"
    env = {"HOME": os.path.expanduser("~"), "PATH": "/usr/bin:/bin", "USER": os.environ.get("USER", ""), "TERM": "dumb"}
    try:
        r = subprocess.run([shell, "-lc", f"command -v {command}"], env=env, capture_output=True, text=True, timeout=5,
                           stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode not in (0, 1):
        return None
    found = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith("/")]  # a profile may print first
    return found[-1] if r.returncode == 0 and found else ""


def _profile_fix(shell):
    name = os.path.basename(shell or "")
    if name == "fish":
        return "run fish_add_path ~/.local/bin, then open a new terminal"
    where = {"bash": "~/.bash_profile (or ~/.profile when there's none)", "zsh": "~/.zprofile"}.get(name, "~/.profile")
    return f'add export PATH="$HOME/.local/bin:$PATH" to {where}, then open a new terminal'


def check_fm_link(link=None, target=None, path=None, shell=None):
    """T-1324: fm in any shell (T-0853): ~/.local/bin/fm points at this Sampo's plugin/bin/fm, and a new login shell
    finds it (T-1333: FAIL with the profile line when it doesn't; shell False, or no shell to ask: this process's PATH).
    An install from before T-0853 never made the link, so fm worked only inside Claude Code; session start makes it now."""
    link = link or os.path.join(os.path.expanduser("~"), ".local", "bin", "fm")
    target = target or os.path.join(PLUGIN, "bin", "fm")
    path = os.environ.get("PATH", "") if path is None else path
    if not os.path.lexists(link):
        return Result("fm link", "WARN", f"{link} is missing, so a shell can't find fm: rerun install.sh or "
                                         "fm install-user (a Claude Code session start makes it too)")
    if os.path.realpath(link) != os.path.realpath(target):
        return Result("fm link", "WARN", f"{link} → {os.path.realpath(link)}, not this Sampo's {target}: move it "
                                         "aside and run fm install-user")
    if limited := _fenced_link("fm"):
        return limited
    found = None if shell is False else _login_fm(shell)
    if found is not None:
        if found and os.path.realpath(found) == os.path.realpath(target):
            return Result("fm link", "PASS", f"{link} → {target}; a new login shell finds it")
        return Result("fm link", "FAIL", (f"a new login shell finds {found} first, not {link}" if found else
                                          "a new login shell doesn't find fm")
                      + f": {_profile_fix(shell or os.environ.get('SHELL'))}")
    if os.path.dirname(link) not in path.split(os.pathsep):
        return Result("fm link", "WARN", f"{os.path.dirname(link)} isn't on PATH, so a shell doesn't find fm: add it "
                                         "in your shell's profile")
    return Result("fm link", "PASS", f"{link} → {target}")


def check_sampo_link(link=None, target=None, path=None, shell=None):
    """T-4841: sampo in any shell, as check_fm_link does for fm: ~/.local/bin/sampo points at this Sampo's bin/sampo and a
    new login shell finds that one. Only ever a WARN: fm's check fails for a PATH that lacks ~/.local/bin (the same folder),
    so this adds what it can't see: a missing or foreign link, and another sampo that comes first. No bin/sampo: PASS."""
    link = link or os.path.join(os.path.expanduser("~"), ".local", "bin", "sampo")
    target = target or os.path.join(PLUGIN, "bin", "sampo")
    path = os.environ.get("PATH", "") if path is None else path
    if not os.path.isfile(target):
        return Result("sampo link", "PASS", f"no {target}: nothing to link")
    if not os.path.lexists(link):
        return Result("sampo link", "WARN", f"{link} is missing, so a shell can't find sampo: rerun install.sh or "
                                            "fm install-user (a Claude Code session start makes it too)")
    if os.path.realpath(link) != os.path.realpath(target):
        return Result("sampo link", "WARN", f"{link} → {os.path.realpath(link)}, not this Sampo's {target}: move it "
                                            "aside and run fm install-user")
    if limited := _fenced_link("sampo"):
        return limited
    found = None if shell is False else _login_fm(shell, "sampo")
    if found is not None:
        if found and os.path.realpath(found) == os.path.realpath(target):
            return Result("sampo link", "PASS", f"{link} → {target}; a new login shell finds it")
        return Result("sampo link", "WARN", (f"a new login shell finds {found} first, not {link}" if found else
                                             "a new login shell doesn't find sampo")
                      + f": {_profile_fix(shell or os.environ.get('SHELL'))}")
    if os.path.dirname(link) not in path.split(os.pathsep):
        return Result("sampo link", "WARN", f"{os.path.dirname(link)} isn't on PATH, so a shell doesn't find sampo: add it "
                                            "in your shell's profile")
    return Result("sampo link", "PASS", f"{link} → {target}")


def _version(root):
    return (_load_json(os.path.join(root, ".claude-plugin", "plugin.json")) or {}).get("version") or "?"


def check_aliases(version=None, lib=None, checkout=None):
    """T-3095: WARN, naming them, when the fm*.py old-import shims are still present at or past c.ALIAS_UNTIL, in a
    Sampo checkout only (a user install can't remove them: the update restores them), skipping any still imported."""
    v = version or _version(PLUGIN)
    if not re.match(r"\d+\.\d+", v):
        return Result("old aliases", "PASS", f"plugin version unknown ({v}): not checked")
    nums = lambda s: (tuple(int(x) for x in re.findall(r"\d+", s)[:3]) + (0, 0, 0))[:3]
    if nums(v) < nums(c.ALIAS_UNTIL):
        return Result("old aliases", "PASS", f"{v} is before {c.ALIAS_UNTIL}, when the fm*.py shims may go")
    root = checkout or os.path.dirname(PLUGIN)
    if not os.path.exists(os.path.join(root, ".git")):
        return Result("old aliases", "PASS", "installed copy: the shims go in the repo, not here")
    lib = lib or os.path.join(PLUGIN, "lib")
    left = []
    for f in sorted(glob.glob(os.path.join(lib, "fm*.py"))):
        with open(f, encoding="utf-8") as fh:
            if "Old import path" in fh.read():
                left.append(os.path.basename(f)[:-3])
    used = set()
    for dp, _, fs in os.walk(os.path.join(root, "plugin")):
        for f in fs:
            if f.endswith(".py"):
                with open(os.path.join(dp, f), encoding="utf-8", errors="replace") as fh:
                    used.update(re.findall(r"^\s*(?:import|from)\s+(fm\w+)\b", fh.read(), re.M))
    left = [m for m in left if m not in used]
    if not left:
        return Result("old aliases", "PASS", "no unused fm*.py shims left")
    return Result("old aliases", "WARN", f"{v} is past {c.ALIAS_UNTIL}: delete the old import shims ({len(left)}): "
                                         + ", ".join(left[:8]) + (", …" if len(left) > 8 else ""))


def _install(installed, part=""):
    """T-2879: (id, record) of the first install under any id Sampo (part "ui": its mod) has had, else (None, None).
    T-3707: the id's marketplace part names its entry in known_marketplaces.json (sampo, or foreman before the move)."""
    plugins = (_load_json(installed) or {}).get("plugins") or {}
    return next(((pid, e) for pid in c.plugin_ids(part) for e in (plugins.get(pid) or [])), (None, None))


def _install_entry(installed, part=""):
    return _install(installed, part)[1]


def _market_source(known, pid):
    """The source of the marketplace an installed id came from (its part after @), {} when unknown."""
    e = (_load_json(known) or {}).get((pid or "@" + c.MARKET).split("@")[-1]) or {}
    return e.get("source") if isinstance(e, dict) and isinstance(e.get("source"), dict) else {}


def check_dual_install(home=None, known=None, installed=None):
    """T-0923: Sampo installed from a marketplace that isn't this home (GitHub, another folder) beside install.sh's
    copy here: sessions run whichever they started with, and the two drift apart. Different versions warn."""
    home = home or c.foreman_home()
    pid, entry = _install(installed or os.path.expanduser("~/.claude/plugins/installed_plugins.json"))
    if not entry or not os.path.isdir(os.path.join(home, "plugin")):
        return Result("installs", "PASS", "one Sampo install")
    src = _market_source(known or os.path.expanduser("~/.claude/plugins/known_marketplaces.json"), pid)
    if src.get("source") == "directory" and os.path.realpath(src.get("path") or "") == os.path.realpath(home):
        return Result("installs", "PASS", f"the {pid.split('@')[-1]} marketplace is this home ({home})")
    there = entry.get("version") or _version(entry.get("installPath") or "")
    here = _version(os.path.join(home, "plugin"))
    where = src.get("repo") or src.get("url") or src.get("path") or "another marketplace"
    if there == here:
        return Result("installs", "PASS", f"two Sampo installs at {here}: {where} and {home}")
    return Result("installs", "WARN", f"two Sampo installs: {there} from {where} and {here} in {home}; a session runs "
                  f"whichever it started with. Keep one: claude plugin update {pid} (or uninstall it and keep "
                  "this home's)")


def check_product(p):
    """T-0417: a project that ships a web UI has a product check (fm smoke), so a UI that doesn't load can't pass."""
    if not p or not c.git_root(p.root):
        return Result("product check", "PASS", "not in a project")
    from sampo import mission
    from sampo import smoke
    try:
        surfaces = mission.surfaces(p.root)
    except c.PolicyError as e:  # an unreadable file list is a warning here, not a crash of the whole doctor
        return Result("product check", "WARN", f"could not list the repo's files: {e}")
    why = smoke.nudge(surfaces, c.read_meta(p))
    return Result("product check", "WARN" if why else "PASS", why or "fm smoke set, or no web UI")


def check_running_code(ledger, installed, plugin=PLUGIN):
    """T-0391: the Sampo code this project's last session ran (session_start records its plugin root) against the
    one installed (or this copy, without an install record). A session keeps the folder it started with, so a fix
    copied anywhere else never reaches it (JARVIS ran 1.2.3 from its Folder marketplace while 1.2.4 sat in caches)."""
    root = None
    try:
        with open(ledger, "rb") as f:
            f.seek(max(0, os.path.getsize(ledger) - 2_000_000))
            for line in f.read().decode("utf-8", "replace").splitlines():
                if '"session_start"' in line:
                    try:
                        root = (json.loads(line).get("data") or {}).get("root") or root
                    except ValueError:
                        continue
    except OSError:
        pass
    entry = _install_entry(installed)
    num = lambda v: tuple(int(x) for x in re.findall(r"\d+", v)[:3])  # noqa: E731
    # the newest Foreman here: the installed copy or this one (a dev checkout runs ahead of its install record)
    want_root = max(filter(None, [(entry or {}).get("installPath"), plugin]), key=lambda r: num(_version(r)))
    want = _version(want_root)
    if not root:
        return Result("running code", "PASS", f"newest Sampo here {want} ({want_root}); no session recorded its root yet")
    ran = _version(root)
    if num(ran) < num(want):
        return Result("running code", "WARN", f"the last session ran Sampo {ran} from {root}, but {want} is at "
                                              f"{want_root}: restart that session, or put the fix in {root}")
    return Result("running code", "PASS", f"sessions run Sampo {ran} from {root}")


def check_version_skew(projects, changes=None):
    """T-0463: projects whose last session ran a Sampo older than released fixes, with the task ids they lack."""
    from sampo import eco
    changes = eco.changelog() if changes is None else changes
    behind = []
    for p, meta in projects:
        ran = (meta.get("foreman") or {}).get("version")
        lacks = eco.lacks(ran, changes)
        if lacks:
            behind.append(f"{p.slug} ran {ran}, lacks {len(lacks)} ({', '.join(lacks[:4])}{' …' if len(lacks) > 4 else ''})")
    return Result("version skew", "WARN" if behind else "PASS",
                  c.joinmore(behind, 6, "; ") + " — restart their sessions on the new Sampo" if behind else
                  "every project's last session ran the newest released Sampo (or none recorded one yet)")


def check_python(v=sys.version_info[:3], refresh=None, child=False):
    """T-0319: fm and every hook start on the python3 on PATH. Before 3.12.7 (and in 3.13.0) argparse drops
    `fm task evidence ID --ac N CMD RESULT`; install.sh installs a newer one, and T-0368 re-runs Sampo under a
    supported one it finds (`child`: this run already is one; `refresh`: search again and save the answer)."""
    have = ".".join(map(str, v))
    if py.ok(v):
        return Result("python", "WARN" if child else "PASS",
                      f"python3 on PATH is below 3.12.7; Sampo runs under {sys.executable} ({have})" if child
                      else f"python3 {have}")
    exe = refresh() if refresh else None
    if exe:
        return Result("python", "WARN", f"python3 is {have}, below 3.12.7; Sampo now runs under {exe}")
    return Result("python", "FAIL", f"python3 is {have}; Sampo needs 3.12.7+ (rerun install.sh to install one)")


# T-0785: (feature, minimum Claude Code, globs under plugin/, regex showing it is used); a feature no file uses isn't checked
CC_FEATURES = [
    ("hook onFailure", (2, 1, 295), ["hooks/*.json"], r'"onFailure"'),
    ("agent omitClaudeMd", (2, 1, 271), ["agents/*.md"], r"(?m)^omitClaudeMd:"),
    # read from 2.1.296, but below Foreman's CLAUDE_CODE_AUTO_COMPACT_WINDOW (T-1796) it only lowers it from 2.1.312
    ("agent autoCompactWindow", (2, 1, 312), ["agents/*.md"], r"(?m)^autoCompactWindow:"),
    ("agent effort/maxTurns", (2, 1, 78), ["agents/*.md"], r"(?m)^(effort|maxTurns):"),
    # T-3341: SubagentStop fires once per subagent from 2.1.311; older versions overcount budget rows
    ("SubagentStop once per subagent (budget rows trustworthy)", (2, 1, 311), ["hooks/*.json"], r'"SubagentStop"'),
    ("hook if", (2, 1, 85), ["hooks/*.json"], r'"if"\s*:'),
    ("plugin monitors", (2, 1, 105), ["monitors/monitors.json"], r"."),
    ("PostToolUse updatedToolOutput", (2, 1, 121), ["lib/sampo/hooks.py"], r"updatedToolOutput"),
    ("UserPromptSubmit sessionTitle", (2, 1, 94), ["lib/sampo/hooks.py"], r"sessionTitle"),
    ("Monitor under the Bash guard", (2, 1, 314), ["lib/sampo/hooks.py"], r"MONITOR_AS_BASH ="),
    ("worktree.baseRef setting", (2, 1, 133), ["lib/sampo/setup.py"], r"baseRef"),  # wired into ~/.claude (T-0803)
    # T-3384: builder lanes rely on the subagent's worktree surviving its return (2.1.311)
    ("subagent worktree lifetime (builder lanes)", (2, 1, 311), ["agents/builder.md"], r'isolation "worktree"'),
    # T-10933: night runs set the cap so a usage-limited subagent returns after it instead of sleeping until the reset;
    # below 2.1.336 Claude Code ignores the variable (the night then keeps its default wait)
    ("night subagent model-limit wait cap", (2, 1, 336), ["lib/sampo/night.py"],
     r"CLAUDE_CODE_RETRY_WATCHDOG_MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS"),
]


LANE_CLASSES = {"builder": "builder.md", "reviewer": "reviewer.md", "scout": "scout.md"}


def check_subagent_effort(settings, plugin=PLUGIN, environ=None, version=None):
    """T-3384: each lane class's effort comes from the `effort:` line in its agent's frontmatter (none: it inherits the
    session's). CLAUDE_CODE_SUBAGENT_EFFORT (2.1.316, one value for every subagent) is a deliberate choice, so PASS
    that names it; only Claude Code >= 2.1.316 reads it."""
    efforts = {}
    for cls, fn in LANE_CLASSES.items():
        try:
            with open(os.path.join(plugin, "agents", fn), encoding="utf-8") as f:
                fm = re.match(r"---\r?\n(.*?)\r?\n---", f.read(), re.S)
        except OSError:
            fm = None
        m = fm and re.search(r"(?m)^effort:[ \t]*[\"']?([^\s\"']+)", fm.group(1))
        efforts[cls] = m.group(1) if m else "inherit"
    shown = ", ".join(f"{k}={v}" for k, v in efforts.items())
    key = "CLAUDE_CODE_SUBAGENT_EFFORT"
    over = ((settings or {}).get("env") or {}).get(key) or (os.environ if environ is None else environ).get(key)
    if version is None:
        from sampo import hooks as shooks
        version = shooks._cc_version()
    if over and version and version >= (2, 1, 316):
        return Result("subagent effort", "PASS", f"overridden to {over} by {key}; per-class efforts ignored ({shown})")
    return Result("subagent effort", "PASS", f"lane effort per class: {shown}")


def cc_floor(plugin=PLUGIN):
    """T-10929: the Claude Code version the plugin manifest declares as its minimum (engines["claude-code"], ">=2.1.292"), as
    a tuple; None when the manifest names none. Claude Code (2.1.323) does not install, update or load a plugin outside it,
    so the doctor reads the same line it does."""
    try:
        with open(os.path.join(plugin, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            spec = ((json.load(f).get("engines") or {}).get("claude-code") or "")
    except (OSError, ValueError, AttributeError):
        return None
    m = re.fullmatch(r"\s*>=\s*v?(\d+)\.(\d+)\.(\d+)\s*", spec if isinstance(spec, str) else "")
    return tuple(int(x) for x in m.groups()) if m else None


def check_cc_features(version=None, plugin=PLUGIN):
    """T-0785: WARN naming each Sampo feature in use that the installed Claude Code is too old for (it would
    silently do nothing). `version`: stubbed (tuple); default fmhooks._cc_version(); () = unknown, nothing to compare.
    T-10929: a Claude Code below the manifest's declared floor is named first (it will not load the plugin at all)."""
    if version is None:
        from sampo import hooks as shooks
        version = shooks._cc_version()
    if not version:
        return Result("claude code features", "PASS", "Claude Code version unknown; not compared")
    floor = cc_floor(plugin)
    if floor and version < floor:
        return Result("claude code features", "WARN", f"Claude Code {'.'.join(map(str, version))} is below the "
                      f"{'.'.join(map(str, floor))} Sampo's plugin manifest declares (engines): it will not load the plugin; "
                      f"upgrade it (claude update)")
    old = []
    for name, need, globs, pat in CC_FEATURES:
        if version >= need:
            continue
        for g in globs:
            if any(re.search(pat, Path(f).read_text(encoding="utf-8", errors="replace"))
                   for f in glob.glob(os.path.join(plugin, g))):
                old.append(f"{name} (needs {'.'.join(map(str, need))})")
                break
    have = ".".join(map(str, version))
    return Result("claude code features", "WARN" if old else "PASS",
                  f"Claude Code {have} is too old for {', '.join(old)}; upgrade it (claude update)" if old
                  else f"Claude Code {have} supports every Claude Code feature Sampo uses")


def check_reviewer_schema(supported=None):
    """T-6043: WARN when the installed claude has no --json-schema in print mode: fm audit run then leaves the flag off and
    holds the reviewer's reply to the schema by the prompt and the parser alone (a malformed reply costs a repair child).
    `supported`: stubbed; default auditrun.schema_flag() (`claude --help`, cached a day; unknown counts as supported)."""
    if supported is None:
        from sampo import auditrun
        supported = auditrun.schema_flag()
    if supported:
        return Result("reviewer schema", "PASS", "claude takes --json-schema; reviewer replies are held to the schema")
    return Result("reviewer schema", "WARN", "this claude has no --json-schema in print mode: fm audit run leaves it off, "
                  "and a reply that misses the schema costs a repair retry; upgrade it (claude update)")


_INSTALL_ENV = {"PATH", "HOME", "USER", "LOGNAME", "LANG", "TERM", "TMPDIR", "CLAUDE_CONFIG_DIR"}  # what a --no-plugins --no-native install.sh reads (T-3608)


def check_scripts(home, full=False):
    bad = []
    for s in SCRIPTS:
        path = os.path.join(home, s)
        if os.path.exists(path) and _run(["bash", "-n", path]).returncode != 0:
            bad.append(f"{s} doesn't parse")
    if os.path.exists(os.path.join(home, "setup-plugins.sh")):
        r = _run([os.path.join(home, "setup-plugins.sh"), "--dry-run"], timeout=180)
        if r.returncode != 0:
            bad.append(f"setup-plugins.sh --dry-run exited {r.returncode}")
    if full and os.path.exists(os.path.join(home, "install.sh")):
        # T-3608: --no-native skips the installer's native guard build. Pass only the variables the script reads.
        keep = {k: v for k, v in os.environ.items() if k in _INSTALL_ENV or k.startswith("LC_")}
        r = _run([os.path.join(home, "install.sh"), "--no-plugins", "--no-native", "--no-migrate"], timeout=300,
                 env=dict(keep, FOREMAN_HOME=home))
        if r.returncode != 0:
            bad.append(f"install.sh --no-plugins exited {r.returncode}: {r.stderr.strip()[-200:]}")
    ok = "scripts parse; setup-plugins --dry-run clean" + ("; install.sh --no-plugins clean" if full else "")
    return Result("scripts", "FAIL" if bad else "PASS", "; ".join(bad) or ok)


def _enabled_plugin_paths(settings):
    installed = _load_json(os.path.join(os.path.expanduser("~"), ".claude", "plugins", "installed_plugins.json")) or {}
    enabled = {k for k, v in ((settings or {}).get("enabledPlugins") or {}).items() if v}
    out = {}
    for pid, entries in (installed.get("plugins") or {}).items():
        if pid in enabled and pid not in c.plugin_ids() + c.plugin_ids("ui") + c.plugin_ids("design"):
            for e in entries if isinstance(entries, list) else [entries]:
                if isinstance(e, dict) and e.get("installPath"):
                    out[pid] = e["installPath"]
    return out


def check_half_moved(settings):
    """T-2879: Sampo enabled under an old id and its new one at once: every command, skill and hook loads twice.
    T-3707: enabled under an old id at all (c.old_plugin_ids: @foreman, the renames map's or the one before) is a
    machine whose marketplace was added before it was named sampo; sampo migrate plugins moves it in one write."""
    enabled = {k for k, v in ((settings or {}).get("enabledPlugins") or {}).items() if v}
    parts = [c.plugin_ids(part) for part in ("", "ui", "design")]
    old = [i for ids in parts for i in ids[1:] if i in enabled]
    if not old:
        return Result("plugin move", "PASS", f"Sampo is enabled under its own id ({c.plugin_ids()[0]})" if
                      c.plugin_ids()[0] in enabled else "no old Sampo plugin id is enabled")
    twice = [i for ids in parts for i in ids[1:] if i in enabled and len(set(ids) & enabled) > 1]
    fix = f"sampo migrate plugins (--dry-run shows it, --undo puts it back) moves it to {c.plugin_ids()[0]}"
    if twice:
        return Result("plugin move", "WARN", f"enabled under more than one id, so it loads twice: {', '.join(twice)} "
                      f"beside another; {fix}, dropping the old ids in the same write")
    return Result("plugin move", "WARN", f"enabled under its old id {', '.join(old)}; {fix} and re-adds the marketplace "
                  f"as {c.MARKET}")


def check_name_collisions(settings, plugin=PLUGIN):
    ours = set(os.listdir(os.path.join(plugin, "skills")))
    clashes = []
    for pid, path in _enabled_plugin_paths(settings).items():
        for sub in ("skills", "commands"):
            d = os.path.join(path, sub)
            if os.path.isdir(d):
                names = {n[:-3] if n.endswith(".md") else n for n in os.listdir(d)}
                clashes += [f"{n} ({pid})" for n in sorted(ours & names)]
    user = os.path.join(os.path.expanduser("~"), ".claude", "skills")
    if os.path.isdir(user):
        clashes += [f"{n} (~/.claude/skills)" for n in sorted(ours & set(os.listdir(user)))]
    return Result("name collisions", "WARN" if clashes else "PASS",
                  (f"bare names shared (use /{c.NS}:<name>): " + ", ".join(clashes)) if clashes else "no skill/command name collisions")


def check_hook_writers(settings, home):
    sources = {"user settings": (settings or {}).get("hooks") or {}}
    for pid, path in _enabled_plugin_paths(settings).items():
        sources[pid] = (_load_json(os.path.join(path, "hooks", "hooks.json")) or {}).get("hooks") or {}
    state = os.path.join(home, "state")
    bad = []
    for src, hooks in sources.items():
        for event, groups in hooks.items():
            for g in groups:
                for h in g.get("hooks", []):
                    text = " ".join([h.get("command", "")] + list(h.get("args", [])))
                    if "foreman/state" in text or state in text or "foreman/plugin/hooks/hook" in text:
                        bad.append(f"{src} {event}: {text[:80]}")
    return Result("hook state writers", "FAIL" if bad else "PASS",
                  "; ".join(bad) or "only Sampo's own hooks write Sampo state; no duplicate registrations")


# T-4932: hooks.log lines that are not errors: the stage clock's timing (a slow call, the watchdog) and the breaker's note
_HOOK_TIMING = re.compile(r"\S+ \S+ (?:slow hook \(ms\): |hook still running at \d)")
_HOOK_NOT_ERROR = re.compile(_HOOK_TIMING.pattern + r"|\S+ \S+ paused for \d+ min after ")


def recent_hook_errors(days=1):
    """Hook errors of the last `days` (24h), each its log lines: "<ts> <event> <traceback…>" and its continuation.
    T-4932: the timing lines (recent_hook_timings) and the breaker's pause note are not errors: 604 a day were counted."""
    return [e for e in _hook_log(days) if not _HOOK_NOT_ERROR.match(e[0])]


def recent_hook_timings(days=1):
    """T-4932: the stage clock's lines of the last `days`: a call over SLOW_HOOK_MS ("<ts> <event> slow hook (ms):
    <stage ms>…") and the watchdog's ("… hook still running at 1000 ms, last mark X …; at <where>")."""
    return [e[0] for e in _hook_log(days) if _HOOK_TIMING.match(e[0])]


def _may_exist(p):
    """T-6693: False only when stat says the path is absent. A denied stat (a locked folder above it, no x bit) says
    nothing, so the path may be there."""
    try:
        os.lstat(p)
        return True
    except FileNotFoundError:
        return False
    except OSError:
        return True


def _unreadable(f):
    """T-6693: a file that can't be read and may hold lines: it is there, or its folder exists but is locked (no r or x
    bit), so stat can't see it. A missing file in a folder we can enter is just absent."""
    if _read(f) is not None:
        return False
    d = os.path.dirname(f)
    return _may_exist(f) or (_may_exist(d) and not os.access(d, os.R_OK | os.X_OK))


def _hook_log_gap(days=1):
    """T-6562: what the hook log can't show, for the hook errors check: a hooks.log or rotated half that is there but
    can't be read, and each rotation of the last `days` whose overwrite dropped a rotated half still inside the window
    (hooks.log_error notes those in hooks.log.dropped). "" when there is none."""
    p = os.path.join(c.state_dir(), "logs", "hooks.log")
    notes = [f"state/logs/{os.path.basename(f)} can't be read" for f in (p + ".1", p) if _unreadable(f)]
    if _unreadable(p + ".dropped"):  # T-6693: an unreadable drop record hides the count, so the lost lines are unknown
        notes.append("state/logs/hooks.log.dropped can't be read, so lines dropped by rotation are unknown")
    now = time.time()
    drops = sum(1 for t in (_read(p + ".dropped") or "").split() if t.isdigit() and 0 <= now - int(t) < days * 86400)
    if drops:
        notes.append(f"{drops} rotation(s) in 24h dropped hooks.log lines (state/logs/hooks.log.1 was overwritten)")
    return "; ".join(notes)


def _hook_log(days):
    p = os.path.join(c.state_dir(), "logs", "hooks.log")
    log = (_read(p + ".1") or "") + (_read(p) or "")  # T-3423: the rotated half is still history
    entries = []
    for line in log.splitlines():
        if re.match(r"\d{4}-\d\d-\d\dT\S+ ", line):
            entries.append([line])
        elif entries:
            entries[-1].append(line)
    return [e for e in entries if (c.age_days(e[0].split(" ", 1)[0]) or 99) < days]


def feed_self_failures(p, results, sid):
    """T-2349: Sampo's own failures enter the signal-to-fix loop: each FAIL of this run (a hook over its latency budget
    is one), a hook SLO miss, and each hook traceback of the last week still live in hooks.log (one run per hour: a
    storm of one bug in one session is one run). fmrecall.note_own files one FIX when a signature recurs across 3+
    runs; a feed that raises is told on stderr and the others still go. The first doctor run also replays old failures
    (fmrecall.replay). Recurring lessons share the same REPLAY_CAP, with fixes for missing detectors first. Returns the ids of the FIXes this call filed."""
    from sampo import recall
    made = []

    def feed(*a, **k):
        try:
            made.append(recall.note_own(*a, **k))
        except Exception as e:
            print(f"fm doctor: one self-failure feed failed: {c.plain(repr(e))[:120]}", file=sys.stderr)
    for r in results:
        if r.status == "FAIL" or (r.name == "hook SLO" and r.status == "WARN"):
            feed(p, f"fm doctor FAIL {r.name}: {r.detail}", sid)
    for e in recent_hook_errors(7)[-20:]:  # a storm of one error is 20 runs, not thousands of locked appends
        ts, event, *rest = (e[0].split(" ") + ["", ""])
        if rest and rest[0] == "Traceback" and not _stale(e):
            last = next((l.strip() for l in reversed(e) if l.strip()), "")
            feed(p, f"hook {c.plain(event)} traceback: {c.plain(last)}", f"hook-hour {ts[:13]}", at=ts)
    attempted = []
    try:
        made += recall.replay(p, attempted=attempted)
    except Exception as e:
        print(f"fm doctor: the failure replay failed: {c.plain(repr(e))[:120]}", file=sys.stderr)
    try:  # K10: a lesson that recurred with no detector climbs to a FIX (once per lesson)
        made += recall.lesson_ladder(p, limit=recall.REPLAY_CAP - len(attempted), review=True)
    except Exception as e:
        print(f"fm doctor: checking recurring lessons failed ({type(e).__name__})", file=sys.stderr)
    try:  # K04: the instruction stack gets a version when a file in it changed (no version when nothing did)
        from sampo import instructions
        instructions.snapshot(os.path.join(c.state_dir(), "instructions"), instructions.stack(),
                              project=p.slug if p else "")
    except Exception as e:
        print(f"fm doctor: the instruction version failed: {c.plain(repr(e))[:120]}", file=sys.stderr)
    return [m for m in made if m]


def _recent_errors(days=7):
    """T-1076: (ts, text) of the last `days`: each hook error and every project's failure signatures (not the
    hinted copy fmrecall adds to a repeat)."""
    out = [(e[0].split(" ", 1)[0], "\n".join(e)) for e in recent_hook_errors(days)]
    for p, _ in c.all_projects():
        out += [(r.get("at"), str(r.get("sig") or "")) for r in c.tail_jsonl(os.path.join(p.dir, "failures.jsonl"), 1000)
                if isinstance(r, dict) and not r.get("hinted") and (c.age_days(r.get("at")) or 99) < days]
    return out


def _cc_installed_at(path=None):
    """When the installed Claude Code arrived: the inode-change time of the file `claude` resolves to (npm pins
    mtimes to 1985; ctime is when it was unpacked); 0 when unknown."""
    # ponytail: a later chmod or restore of the binary moves it too; that only hides older errors, never adds one
    try:
        found = shutil.which("claude", path=path)
        return os.stat(os.path.realpath(found)).st_ctime if found else 0
    except OSError:
        return 0


def _after(ts, since):
    t = c.parse_ts(ts)
    return bool(t) and t.timestamp() >= since


def check_upstream(errors=None, version=None, issues=None, since=None):
    """T-1076: an error seen twice or more in 7 days that matches a known Claude Code issue (lib/upstream-issues.json),
    with the version that fixes it. Stubs: `errors` (ts, text) pairs, `version` tuple (() unknown), `issues` entries,
    `since` when the installed version arrived (epoch; 0 unknown): only later errors can say a fix didn't hold."""
    if errors is None:
        errors = _recent_errors()
    if version is None:
        from sampo import hooks as shooks
        version = shooks._cc_version()
    if since is None:
        since = _cc_installed_at()
    if issues is None:
        issues = _load_json(os.path.join(PLUGIN, "lib", "upstream-issues.json"))
        if not isinstance(issues, list):
            return Result("upstream issues", "WARN", "plugin/lib/upstream-issues.json is missing or unreadable")
    found = []
    for i in issues:
        try:  # a bad entry is a finding, never a crashed doctor run
            hits = [ts for ts, text in errors if re.search(i["pattern"], text, re.I)]
            if len(hits) < 2:
                continue
            url, fix = i["issue_url"], i["fixed_in"]
            if not fix:
                found.append(f"matches {url} (seen {len(hits)}×); no fix released yet: {i['note']}")
            elif not version:
                found.append(f"matches {url} (seen {len(hits)}×); fixed in {fix}; installed version unknown "
                             f"(claude --version)")
            elif version < tuple(map(int, fix.split("."))):
                found.append(f"matches {url} (seen {len(hits)}×); fixed in {fix}: claude update")
            elif not since:
                found.append(f"matches {url}, seen {len(hits)}× in 7 days (possibly before an update); should be "
                             f"fixed in {fix} yet recurs")
            elif sum(_after(ts, since) for ts in hits) >= 2:
                found.append(f"matches {url} (seen {sum(_after(ts, since) for ts in hits)}× since this Claude Code "
                             f"was installed); should be fixed in {fix} yet recurs")
        except (KeyError, TypeError, ValueError, AttributeError, re.error) as e:
            name = i.get("id") if isinstance(i, dict) else c.fit(str(i), 40)
            found.append(f"entry {name} in upstream-issues.json is unusable ({type(e).__name__}: {e})")
    return Result("upstream issues", "WARN" if found else "PASS", "; ".join(found) or
                  f"no error seen twice in 7 days matches the {len(issues)} known Claude Code issue(s)")


def paused_hooks():
    """T-0087: the events the hook breaker has paused after failing in a row."""
    from sampo import hooks as shooks
    return shooks.paused_hooks()


_FRAME = re.compile(r'^\s*File "([^"]+)", line (\d+), in ')


def _stale(err, gone=True):
    """T-1139: the error's last frame in Sampo's code shows a line the file no longer has there (the code changed
    since: a half-written edit, a bug already fixed). `gone`: the answer for a frame whose file can't be read (T-10817:
    the fallback check passes False, so only a file that is there and shows another line excuses a fallback)."""
    frames = [(m.group(1), int(m.group(2)), i) for i, ln in enumerate(err) if (m := _FRAME.match(ln))
              and (gone or os.path.isabs(m.group(1)))
              and os.path.realpath(m.group(1)).startswith(os.path.realpath(PLUGIN) + os.sep)]
    if not frames:
        return False
    path, n, i = frames[-1]
    shown = err[i + 1].strip() if i + 1 < len(err) else ""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            now = f.read().splitlines()
    except OSError:
        return gone
    return bool(shown) and (n > len(now) or now[n - 1].strip() != shown)


LOCK_HELD_WARN_S = 60  # T-3535: a recorded hold this long looks wedged
LOCK_BUSY_WARN = 50  # T-3535: hook writes a busy lock skipped in 24 h before it is worth a look


def _lock_busy_note():
    """T-3535: one line when the busy-lock roll-up (state/logs/lock-busy.json) runs hot: its latest recorded hold over
    LOCK_HELD_WARN_S or over LOCK_BUSY_WARN skips in 24 h, naming the last known holder; else ''."""
    from sampo import hooks as shooks
    r = shooks.lock_busy() or {}
    try:
        n, held = sum(int(v) for v in r.get("by", {}).values()), float(r.get("held") or 0)
    except (TypeError, ValueError, AttributeError):
        return ""
    if held <= LOCK_HELD_WARN_S and n <= LOCK_BUSY_WARN:
        return ""
    return (f"busy project lock: {n} hook write(s) skipped in 24h, "
            f"latest {c.fit(c.plain(r.get('holder') or '?'), 200)} "
            f"(state/logs/lock-busy.json)")


def check_hook_errors():
    errors, paused = recent_hook_errors(), paused_hooks()
    recent = [e for e in errors if not _stale(e)]
    stale = len(errors) - len(recent)
    note = "; ".join(x for x in (_lock_busy_note(), _hook_log_gap()) if x)  # T-6562: a log that can't be read warns
    if paused:
        return Result("hook errors", "FAIL", f"paused: {', '.join(paused)} ({len(recent)} hook error(s) in the last "
                                             f"24h; a paused hook runs again 10 min after its last failure; "
                                             f"state/logs/hooks.log)" + (f"; {note}" if note else ""))
    if not recent:
        if note:
            return Result("hook errors", "WARN", note)
        return Result("hook errors", "PASS", "no hook errors in the last 24h" + (
            f" ({stale} from code changed since)" if stale else ""))
    last = recent[-1]
    event = c.plain((last[0].split(" ") + ["", ""])[1])  # log text can carry anything an error message quoted
    cause = c.plain(next((l.strip() for l in reversed(last) if l.strip()), ""))
    return Result("hook errors", "WARN", f"{len(recent)} hook error(s) in the last 24h; latest: {event} "
                                         f"{c.fit(cause, 120)} (state/logs/hooks.log)" + (f"; {note}" if note else ""))


# T-5089: the first line hooks/hook and hooks.py write when a call is answered from another tree than the live one
_HOOK_FALLBACK = re.compile(
    r"\S+ (?P<event>\S+) the (?:"
    r"working copy of Sampo's library failed to import \((?P<exc>.*)\); "
    r"using the (?P<library>committed library|tested library [a-f0-9]{12})"
    r"|working copy of (?P<module>fmguard|sampo\.core) failed[^;]*; (?:using|trying) the committed)")
_FALLBACK_TREES = {"committed library": "committed library (HEAD)", "fmguard": "committed guard (HEAD)",
                   "sampo.core": "committed sampo.core"}
_CANT_IMPORT = re.compile(r"""ImportError\(["']cannot import name '(?P<name>\w+)' from '(?P<module>sampo(?:\.\w+)*)'""")


def _import_gone(exc):
    """T-11018: a fallback whose error is `cannot import name X from sampo.M` is stale once that import would succeed or
    no longer exists: M now defines X, or no module of the library imports X from M (the working copy was caught
    between two edits of a move, 2026-12-06 08:27, and kept doctor and every close red for 24 h). Read from the files
    by ast, so a comment or a string naming the import counts for nothing; an unreadable library counts as not gone."""
    m = _CANT_IMPORT.search(exc)
    if not m:
        return False
    import ast
    name, module = m["name"], m["module"]
    lib = os.path.join(PLUGIN, "lib")
    target = os.path.join(lib, *module.split(".")) + ".py"
    try:
        with open(target, encoding="utf-8") as f:
            tree = ast.parse(f.read())
    except (OSError, SyntaxError, ValueError):
        return False
    for node in tree.body:
        names = [t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)] + \
                ([node.name] if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) else []) + \
                ([a.asname or a.name for a in node.names] if isinstance(node, (ast.Import, ast.ImportFrom)) else [])
        if name in names:
            return True  # the module defines it now: the import that failed would succeed
    for dirpath, _dirs, files in os.walk(os.path.join(lib, "sampo")):
        for fn in files:
            if not fn.endswith(".py"):
                continue
            try:
                with open(os.path.join(dirpath, fn), encoding="utf-8") as f:
                    nodes = ast.walk(ast.parse(f.read()))
            except (OSError, SyntaxError, ValueError):
                return False
            if any(isinstance(n, ast.ImportFrom) and n.module == module and any(a.name == name for a in n.names)
                   for n in nodes):
                return False  # still imported from there: the fallback is the code's own
    return True


def check_hook_fallback():
    """T-5089: a hook that fell back in the last 24h is a FAIL naming the tree that answered and the error: the calls
    were answered, so nothing else shows that the live tree is broken. T-10817: a fallback whose last frame in Sampo's
    code shows a line that file no longer has there (_stale, as check_hook_errors reads it) is counted, not failed: the
    code changed since (a guard bug fixed at 15:25 kept doctor, and every close that needs a green full check, red until
    its 24 h ran out)."""
    found, stale = [], 0
    for entry in recent_hook_errors():
        event = (entry[0].split(" ") + [""])[1]
        last = next((l.strip() for l in reversed(entry[1:]) if l.strip()), "")
        m = _HOOK_FALLBACK.match(entry[0])
        if m and (_stale(entry, gone=False) or _import_gone(m["exc"] or "")):
            stale += 1
        elif m:
            tree = _FALLBACK_TREES.get(m["library"] or m["module"], m["library"])
            found.append((event, tree, m["exc"] or last or "no traceback logged"))
    if not found:
        return Result("hooks on fallback", "PASS", "no hook fell back in the last 24h" + (
            f" ({stale} from code changed since)" if stale else ""))
    event, tree, error = found[-1]
    return Result("hooks on fallback", "FAIL", f"{len(found)} fallback(s) in the last 24h; latest: {c.plain(event)} "
                                               f"used the {c.plain(tree)}; error: {c.fit(c.plain(error), 200)} "
                                               f"(fix plugin/lib; state/logs/hooks.log)")


# ---------------------------------------------------------------- orchestration

class _NoBench(Exception):
    pass


def _bench_and_injection(runs=5):
    sys.path.insert(0, os.path.join(PLUGIN, "tests"))
    import bench_hooks
    return bench_hooks.run_bench(runs=runs), bench_hooks.injection_sizes()


def _fm_commands(plugin=None, *, lane_verbs=None):
    """{top-level fm command: {its subcommands}} straight from the parser, so the check can't drift from the code.
    `plugin` another tree's plugin folder (a lane's, judged at accept): the verbs that tree's cli.py registers join this
    process's map (with no subcommand list, so any subcommand of a new verb passes), since a verb the lane adds is on its
    parser and not on the running trunk's (2026-12-04: five lanes that add a verb and document it were refused, "`fm X`
    isn't an fm command"). The lane's code is read with ast, never imported or run (a security review: no lane code runs
    outside its sandbox at accept). The task subcommands the lane registers with tadd(...) join trunk's `task` set, so a doc
    naming a lane's new `fm task expand` passes while one naming a subcommand no parser has is still refused (T-10777)."""
    import argparse
    from sampo import cli
    out = {}
    for a in cli.build_parser()._actions:
        if isinstance(a, argparse._SubParsersAction):
            for name, sp in a.choices.items():
                out[name] = {n for b in sp._actions if isinstance(b, argparse._SubParsersAction) for n in b.choices}
    if plugin and os.path.realpath(plugin) != os.path.realpath(PLUGIN):
        from sampo import verbs
        calls = _fm_registrations(plugin)
        extra = set(verbs.names(plugin)) | calls["add"]
        if lane_verbs is not None:
            lane_verbs.update(extra)  # the tier check sees exactly the same registrations
        for verb in extra - set(out):
            out[verb] = set()
        if out.get("task"):
            out["task"] |= calls["tadd"]
        for verb, names in calls["nested"].items():  # T-13059: a verb trunk already has subcommands for takes the lane's too
            if out.get(verb):
                out[verb] |= names
    return out


def _fm_verbs_of(plugin):
    """The top-level verbs declared by the lane's verb files or parser."""
    from sampo import verbs
    return set(verbs.names(plugin)) | _fm_calls_of(plugin, "add")


def _fm_calls_of(plugin, helper):
    """The parser's literal calls of add (verbs) or tadd (task subcommands)."""
    return _fm_registrations(plugin)[helper]


FM_CLI_MAX = 8 * 1024 * 1024  # T-13851: the state CLI is ~1.5 MB; a lane's cli.py past this is not parsed


def _fm_registrations(plugin):
    """Read the lane parser once per inspection. Never import the lane, or cache a prior revision."""
    import ast
    out = {"add": set(), "tadd": set(), "nested": {}}  # nested: verb -> the literal subcommands of its subparsers (T-13059)
    try:
        with open(os.path.join(plugin, "lib", "sampo", "cli.py"), encoding="utf-8") as f:
            src = f.read(FM_CLI_MAX + 1)  # T-13851: read at most the cap, so an oversize file costs no memory
        if len(src) > FM_CLI_MAX:
            return out
        tree = ast.parse(src)
    except (OSError, SyntaxError, ValueError, RecursionError, MemoryError):
        return out
    # T-5756: the verbs _build_parser registers in the _reg_ functions its _REGISTRATIONS tuple names count too
    regs = set()
    for a in tree.body:  # `=`, `+=` and `: tuple =` all count
        if isinstance(a, (ast.Assign, ast.AugAssign, ast.AnnAssign)) and a.value is not None:
            targets = a.targets if isinstance(a, ast.Assign) else [a.target]
            if any(isinstance(t, ast.Name) and t.id == "_REGISTRATIONS" for t in targets):
                regs |= {n.id for n in ast.walk(a.value) if isinstance(n, ast.Name)}
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef) or fn.name not in regs | {"_build_parser"}:
            continue
        # Helper bodies have their own scope. A dormant function or local
        # lambda containing tadd(...) does not install a task subcommand.
        helpers = {node.name: node for node in fn.body if isinstance(node, ast.FunctionDef)}
        todo = list(fn.body)
        seen = []  # T-13059: what this pass reached, for the verb-bound parsers below
        while todo:
            node = todo.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            seen.append(node)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in helpers:
                todo.extend(helpers.pop(node.func.id).body)  # a directly invoked helper, at most once
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("add", "tadd")
                    and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
                out[node.func.id].add(node.args[0].value)
            todo.extend(ast.iter_child_nodes(node))
        # T-13059: `s = add('verb')`, `sp = s.add_subparsers(...)` and a literal `sp.add_parser('name')` register a
        # subcommand of verb; read in source order, so a name rebound to another verb is followed correctly
        # T-12858: a literal `sp.add_parser('name')` on the root's subparsers (`ap = _Parser(...)`, `sp = ap.add_subparsers`)
        # registers a verb, as an add(...) call does
        bound, roots, root_subs = {}, set(), set()  # name -> verb; root parsers; the root's subparsers
        for node in sorted((n for n in seen if isinstance(n, (ast.Assign, ast.Call))),
                           key=lambda n: (n.lineno, n.col_offset)):
            if isinstance(node, ast.Assign):
                if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                    name, value = node.targets[0].id, node.value
                    verb = _bound_verb(value, bound)
                    if verb:
                        bound[name] = verb
                    else:
                        bound.pop(name, None)
                    (roots.add if _is_root_parser(value) else roots.discard)(name)
                    root = (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)
                            and value.func.attr == "add_subparsers" and isinstance(value.func.value, ast.Name)
                            and value.func.value.id in roots)
                    (root_subs.add if root else root_subs.discard)(name)
            elif (isinstance(node.func, ast.Attribute) and node.func.attr == "add_parser"
                  and isinstance(node.func.value, ast.Name) and _literal_arg(node)):
                owner = node.func.value.id
                if owner in bound:  # T-13059
                    out["nested"].setdefault(bound[owner], set()).add(node.args[0].value)
                elif owner in root_subs:  # T-12858
                    out["add"].add(node.args[0].value)
    return out


def _is_root_parser(value):
    """T-12858: a call that makes the root parser (the state CLI's _Parser, or argparse's ArgumentParser)."""
    import ast
    if not isinstance(value, ast.Call):
        return False
    f = value.func
    return (isinstance(f, ast.Name) and f.id == "_Parser") or (isinstance(f, ast.Attribute) and f.attr == "ArgumentParser")


def _literal_arg(call):
    """T-13059: the call's first argument is a string literal."""
    import ast
    return bool(call.args) and isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str)


def _bound_verb(value, bound):
    """T-13059: the verb a call makes a parser for (add('verb')), or whose subparsers it makes (bound's verb.add_subparsers)."""
    import ast
    if not isinstance(value, ast.Call):
        return None
    if isinstance(value.func, ast.Name) and value.func.id == "add" and _literal_arg(value):
        return value.args[0].value
    if isinstance(value.func, ast.Attribute) and value.func.attr == "add_subparsers" and isinstance(value.func.value, ast.Name):
        return bound.get(value.func.value.id)
    return None


_FM_MENTION = re.compile(r"(?:^|[\s;|&(])(?:fm|sampo)\s+([a-z][\w-]*)(?:\s+([a-z][\w-]*))?")  # T-2778: both spellings


# T-0954: zero-width, bidi and tag characters hide instructions from the person reading the file; a ZWJ between two
# non-ASCII characters is an emoji sequence, not hidden text
_INVISIBLE = re.compile(  # emoji glue (a ZWJ between non-ASCII characters) is fine; a run of it isn't. Variation
    # selectors, VS15/16 included, are hidden wherever they sit, as fmcore.plain has it (T-1687)
    "[\u00ad\u061c\u180e\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\ufe00-\ufe0f"
    "\U000e0000-\U000e007f\U000e0100-\U000e01ef]"
    "|(?:^|[\x00-\x7f])\u200d|\u200d{2}|\u200d(?:$|[\x00-\x7f])", re.M)


def instruction_files(plugin=PLUGIN):
    """The files Claude reads as instructions: the user's CLAUDE.md, CLAUDE.local.md and rules; Sampo's rules,
    skills (with their references and cards), agents, commands and output styles."""
    claude = os.path.join(os.path.expanduser("~"), ".claude")
    mine = [os.path.join(claude, "CLAUDE.md"), os.path.join(claude, "CLAUDE.local.md")] + glob.glob(
        os.path.join(claude, "rules", "*.md"))
    return mine + sorted(set(glob.glob(os.path.join(plugin, "skills", "**", "*.md"), recursive=True)
                             + [x for d in ("rules", "agents", "commands", "output-styles")
                                for x in glob.glob(os.path.join(plugin, d, "*.md"))]))


# T-1267: (a line that says it, the Foreman rule it contradicts, how to settle it in a line). Each pattern wants the
# whole clause ("never run the tests."), so "don't run tests in parallel" or "don't commit secrets" pass
_END = r"\s*(?:[.;,!:)]|$)"
CONFLICTS = (
    (r"\b(?:never|don'?t|do not) run (?:the |any )?(?:unit |integration )?(?:tests?|test suite|suite)" + _END,
     "a task closes only on a fresh passing run", "name the slow or paid tests to skip instead (fm gates)"),
    (r"\bskip (?:running )?(?:the )?tests" + _END,
     "a task closes only on a fresh passing run", "name the slow or paid tests to skip instead (fm gates)"),
    (r"\b(?:never|don'?t|do not) (?:write|add) (?:any )?(?:unit )?tests?" + _END,
     "a FIX starts with a failing test", "say where tests aren't wanted (scripts, prototypes)"),
    (r"\bcommit (?:after|on) (?:every|each) (?:change|edit|file|step)" + _END,
     "one commit per task, after the gates pass", "commit per task instead"),
    (r"\b(?:never|don'?t|do not) (?:git )?commit(?: anything| changes| yourself| on your own)?" + _END,
     "fm task finish --commit commits a task's own files", "close tasks with fm task done, or allow task commits"),
    (r"\b(?:skip|don'?t|do not|never) (?:the )?plan(?:ning)?" + _END,
     "no edits without a brief", "keep small work tier S: a brief of one line"),
)


def rule_files(root):
    """T-1267: the files whose lines Claude takes as the user's rules: CLAUDE.md, CLAUDE.local.md and rules, the user's
    and the project's, and Claude Code's memory for the project."""
    claude = os.path.join(os.path.expanduser("~"), ".claude")
    files = [os.path.join(claude, "CLAUDE.md"), os.path.join(claude, "CLAUDE.local.md")] + sorted(
        glob.glob(os.path.join(claude, "rules", "*.md")))
    if root:
        files += [os.path.join(root, "CLAUDE.md"), os.path.join(root, "CLAUDE.local.md"),
                  os.path.join(root, ".claude", "CLAUDE.md")] + sorted(glob.glob(os.path.join(root, ".claude", "rules",
                                                                                              "*.md")))
        files += sorted(glob.glob(os.path.join(claude, "projects", re.sub(r"[^A-Za-z0-9]", "-", root), "memory", "*.md")))
    return files


def check_rule_conflicts(paths, plugin=PLUGIN):
    """T-1267: WARN with file:line, Sampo's rule and a fix for each line that contradicts Sampo's rules; Sampo's
    own files, its block in CLAUDE.md, code fences and lines about Sampo itself are left alone."""
    hits, home, mine = [], os.path.expanduser("~"), os.path.realpath(plugin) + os.sep
    for path in dict.fromkeys(paths):
        if os.path.realpath(path).startswith(mine):
            continue
        text = re.sub(r"<!-- foreman:begin -->.*?<!-- foreman:end -->", lambda m: "\n" * m.group(0).count("\n"),
                      _read(path) or "", flags=re.S)
        fence = False
        for n, line in enumerate(text.split("\n"), 1):
            if line.lstrip().startswith("```"):
                fence = not fence
            elif not fence and not re.search(r"\b(?:fm|foreman)\b", line, re.I):
                rule = next(((r, fix) for pat, r, fix in CONFLICTS if re.search(pat, line, re.I)), None)
                if rule:
                    hits.append(f"{path.replace(home, '~', 1)}:{n} \"{c.fit(line.strip(), 70)}\" contradicts Sampo's "
                                f"rule ({rule[0]}): {rule[1]}")
    return Result("rule conflicts", "WARN" if hits else "PASS",
                  ("; ".join(hits[:6]) + (f"; and {len(hits) - 6} more" if len(hits) > 6 else "")) if hits else
                  "no line in CLAUDE.md, rules or memory contradicts Sampo's")


def check_invisible_text(paths):
    """WARN with file:line for each line of an instruction file holding invisible characters."""
    hits = []
    for path in dict.fromkeys(paths):
        text = _read(path) or ""
        for n, line in enumerate((text[1:] if text.startswith("\ufeff") else text).split("\n"), 1):
            if _INVISIBLE.search(line):
                hits.append(f"{path.replace(os.path.expanduser('~'), '~', 1)}:{n}")
    return Result("invisible text", "WARN" if hits else "PASS",
                  ("zero-width, bidi or tag characters (hidden instructions?) at " + ", ".join(hits[:8])
                   + (f" and {len(hits) - 8} more" if len(hits) > 8 else "")) if hits else "instruction files clean")


def _printable(text):
    """T-10070: a lane can name a file with control characters, and a refusal echoes names: escape them."""
    return re.sub(r"[\x00-\x1f\x7f-\x9f]", lambda m: f"\\x{ord(m.group()):02x}", text)


def check_self_docs(home=None, plugin=PLUGIN, changed=None, trunk=None):
    from sampo.cli import RENAMES as _RENAMES
    """Sampo's own docs vs its code: fm commands named in docs exist, MASTER.md lists every command, skill and
    agent, and README's install flags match install.sh --help. changed (T-8611): the repo-relative files the caller's
    own diff touches. Given, the doc mentions are judged only in those docs, and a command, skill or agent is missing
    only when a changed file names it; None judges the whole tree (the doctor's check). trunk (T-11972): another
    tree whose MASTER.md and docs/map also list a name, so a stale lane is not refused for what trunk documents."""
    home = home or os.path.dirname(os.path.abspath(plugin))
    scope = None if changed is None else {os.path.normpath(f) for f in changed}
    mine = lambda rel: scope is None or os.path.normpath(rel) in scope  # noqa: E731
    lane_verbs = set()
    cmds, bad = _fm_commands(plugin, lane_verbs=lane_verbs), []
    master = c.master_text(home) or ""  # T-2915: MASTER.md and its docs/map shards
    if trunk:
        master += "\n" + (c.master_text(trunk) or "")  # T-11972: a name either tree's docs list counts as listed
    docs = [os.path.join(home, f) for f in ("README.md", "MASTER.md")] + c.map_shards(home) + [c.rules_path(plugin)]
    for d, _, files in os.walk(os.path.join(plugin, "skills")):
        if "playbooks" not in d:  # ported third-party procedures don't talk about fm
            docs += [os.path.join(d, f) for f in files if f.endswith(".md")]
    docs = [path for path in docs if mine(os.path.relpath(path, home))]  # T-8611: the task's own docs when it names them
    for path in docs:
        raw = _read(path) or ""
        text = re.sub(r"```.*?```", "", raw, flags=re.S)  # fences would shift backtick pairing
        fenced = [ln for block in re.findall(r"```[^\n]*\n(.*?)```", raw, flags=re.S)  # T-0954: usage examples
                  for ln in block.splitlines() if re.match(r"\s*(?:\$\s+)?(?:fm|sampo)\s", ln)]
        for span in re.findall(r"`([^`\n]+)`", text) + fenced:
            for m in _FM_MENTION.finditer(span):
                top, sub = m.group(1), m.group(2)
                if top in _RENAMES:  # T-2778: Sampo's names (smith, rune, louhi, ward, moons, underworld) run the old verbs
                    top, *more = _RENAMES[top]
                    sub = more[0] if more else sub
                if top not in cmds:
                    bad.append(f"{os.path.relpath(path, home)}: `fm {top}` isn't an fm command")
                elif cmds[top] and sub and sub not in cmds[top]:
                    bad.append(f"{os.path.relpath(path, home)}: `fm {top} {sub}` isn't an fm command")
    listed = {w for span in re.findall(r"`((?:fm|sampo) [^`\n]+)`", re.sub(r"```.*?```", "", master, flags=re.S))
              for w in re.split(r"[\s|\[\]]+", span)}  # only names inside `fm …` spans count
    listed |= {_RENAMES[w][0] for w in listed if w in _RENAMES}  # T-2778: `sampo smith` lists code, `sampo rune` genesis
    texts = [_read(os.path.join(home, f)) or "" for f in scope or ()]  # T-8611: what the task's own files say
    named = lambda n: scope is None or any(s.endswith((f"/{n}.py", f"/{n}")) for s in scope) or any(  # noqa: E731
        re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", t) for t in texts)  # a file the task adds, or its text, names it
    missing = [n for n in sorted(cmds) if n not in listed and named(n)]
    if missing:
        bad.append("MASTER.md lacks fm " + ", ".join(missing))
    bad += [m for m in map_shape(home) if scope is None or any(s in m for s in scope)]  # T-2915; T-8611: the task's shards
    from sampo import cli  # T-1011: fm help's tiers name every command once (a new verb with none passed every check but the suite)
    tiered = [w for _, names in cli.HELP_TIERS for w in names.split()]
    tiered += sorted(lane_verbs - set(tiered))  # T-10652: a lane's add(name, fn, *, tier=...) supplies its tier
    if [n for n in sorted(cmds) if n not in tiered]:
        bad.append("fm help's tiers lack " + ", ".join(n for n in sorted(cmds) if n not in tiered))
    bad += [f"fm help's tiers list {n} twice" for n in sorted({w for w in tiered if tiered.count(w) > 1})]
    bad += [f"fm help's tiers: {n} isn't an fm command" for n in sorted(set(tiered) - set(cmds))]
    from sampo import agents
    for kind, folder, strip in (("skill", "skills", ""), ("agent", "agents", ".md")):
        for name in sorted(os.listdir(os.path.join(plugin, folder))) if os.path.isdir(os.path.join(plugin, folder)) else []:
            if kind == "agent" and agents._old_name(os.path.join(plugin, folder), name):
                continue  # T-5501: the page names a role once
            name = name[:-len(strip)] if strip and name.endswith(strip) else name
            rel = os.path.relpath(os.path.join(plugin, folder, name), home)  # a skill's folder, an agent's file (name.md)
            if scope is not None and not any(s == rel or s.startswith((rel + os.sep, rel + ".")) for s in scope):
                continue  # T-8611: a skill or agent the task's own files do not touch is trunk's to judge
            if name not in master:
                bad.append(f"MASTER.md doesn't mention the {kind} {name}")
    bad += [f"MASTER.md doesn't name the module {m}" for m in missing_modules(home, master) if named(m)]  # T-0491
    readme, install = _read(os.path.join(home, "README.md")) or "", _read(os.path.join(home, "install.sh")) or ""
    header = "\n".join(l for l in install.splitlines()[:20] if l.startswith("#"))  # the --help text
    help_flags = set(re.findall(r"(--[\w-]+)", header))
    readme_flags, in_flags = set(), False  # T-0902: a "Flags:" line, or a **Flags:** heading and the bullets under it
    for line in readme.splitlines():
        if re.match(r"\**Flags:", line.strip()):
            in_flags = True
        elif line.strip() and not line.lstrip().startswith("- "):
            in_flags = False
        if in_flags:
            readme_flags |= set(re.findall(r"`(--[\w-]+)`", line))
    bad += [f"README.md doesn't document install.sh {f}" for f in sorted(help_flags - readme_flags)]
    bad += [f"README.md lists {f}, which install.sh doesn't have" for f in sorted(readme_flags - help_flags)]
    bad = [_printable(b) for b in dict.fromkeys(bad)]  # T-10070: names come from the lane's tree too
    room = [_printable(r) for r in map_room(home)]  # T-4034: a short map is a WARN the next module line will need, not a FAIL
    if not bad and room:
        return Result("self docs", "WARN", "; ".join(room))
    return Result("self docs", "FAIL" if bad else "PASS", "; ".join(bad[:12]) + (f" (+{len(bad) - 12} more)" if len(bad) > 12
                                                                                  else "") if bad else "docs match the code")


def missing_modules(home, master=None):
    """T-0491, T-2782: plugin/lib/sampo/*.py modules (and fmguard, the one real fm*.py left; the rest are shims)
    MASTER.md never names, as sampo/X or sampo.X, so its module map keeps up with the code. T-3516: a bare fmX is a
    stale name for a shim's module, so it doesn't count."""
    master = master if master is not None else (c.master_text(home) or "")
    lib = os.path.join(home, "plugin", "lib")
    sub = os.path.join(lib, "sampo")
    names = sorted(f[:-3] for f in (os.listdir(sub) if os.path.isdir(sub) else []) if re.fullmatch(r"[a-z]\w*\.py", f))
    # T-3516: sampo.core.unproven names a function of core and sampo/core/x a folder below it, not the module
    bad = [n for n in names if not re.search(rf"\bsampo(?:/{n}(?:\.py)?|\.{n})(?![\w/]|\.\w)", master)]
    if os.path.isfile(os.path.join(lib, "fmguard.py")) and not re.search(r"\bfmguard\b", master):
        bad.insert(0, "fmguard")
    return bad


def check_state_dir(home, state):
    default = os.path.join(home, "state")
    fs = _fs_type(state)  # T-2639: wherever state is, a RAM filesystem loses every brief and ledger at reboot
    gone = f" It's on {fs}, so a reboot clears it: point FOREMAN_STATE at a disk folder." if fs in ("tmpfs", "ramfs") else ""
    if state == default:
        return Result("state dir", "WARN" if gone else "PASS", state + gone)
    off = " Consents kept in state (trust, a standing yes, an approval) read as none here (T-5378)."
    if os.environ.get("FOREMAN_STATE"):
        return Result("state dir", "WARN", f"FOREMAN_STATE is set: state is in {state}, not {default}.{gone}{off}")
    tmp = gone or (" It's under the temp dir, so a reboot can clear it." if state.startswith(tempfile.gettempdir()) else "")
    return Result("state dir", "WARN", f"fallback in use: {state} ({default} wasn't writable; the marker in it keeps "
                  f"every process there).{tmp}{off} fm doctor --restore-state moves it back once {default} is writable")


def check_pinned_clock():
    """T-2645: FOREMAN_NOW is for tests; set anywhere else it pins every timestamp Sampo writes and every window."""
    v = os.environ.get("FOREMAN_NOW")
    return Result("clock", "WARN", f"FOREMAN_NOW={v} pins every timestamp Sampo writes and every window it reads: "
                  "unset it outside tests") if v else Result("clock", "PASS", "the system clock")


_DECISION_ROWS = 256  # per project and channel type; doctor never replays the ledger
_DECISION_EXAMPLES = 5


def _decision_text(value, terms, width=40):
    if terms is None or not isinstance(value, str) or len(value) > 512:
        return "[redacted]"
    text = c.redact_output(c.plain(value), command=True)
    return " ".join(c.redact_local(text, terms).split())[:width]


def _delivery_results(meta):
    if meta.get("notify"):
        yield None, meta.get("notify_result")
    results = meta.get("notify_to_result")
    if not isinstance(results, dict):
        return
    # Old records can have results alone. An explicit destination list supersedes removed channels.
    targets = meta.get("notify_to")
    live = serve._targets_by_name(targets[:_DECISION_ROWS]) if isinstance(targets, list) else None
    for i, (name, result) in enumerate(results.items()):
        if i == _DECISION_ROWS:
            break
        if live is None or name in live:
            yield name, result


def _expired_asks(rows, now):
    """The prompt hook's TTL on pending chat requests only. Neither queued grants nor
    held connector calls have that deadline. cmd_ask replaces a task's row by appending."""
    seen = set()
    for row in reversed(rows[-_DECISION_ROWS:]):
        task = row.get("task") if isinstance(row, dict) else None
        if not isinstance(task, str) or not re.fullmatch(r"T-[0-9]{1,20}", task) or task in seen:
            continue
        seen.add(task)  # a superseded ask is never revived, even by a damaged replacement
        if not (isinstance(row.get("session"), str) and row["session"]
                and isinstance(row.get("allow"), list) and row["allow"]):
            continue
        stamp = row.get("at")
        at = c.parse_ts(stamp) if isinstance(stamp, str) and len(stamp) <= 32 else None
        if at and now - at.timestamp() >= c.APPROVAL_TTL:
            yield task


def check_notify(projects):
    """T-10494: one metadata snapshot per project. No grants, probes or ledger replay."""
    now, bad, expired = time.time(), [], []
    has = more = more_asks = False
    for p in projects:
        m = c.read_meta(p)
        asks = m.get("pending_approvals")
        if isinstance(asks, list):
            more_asks |= len(asks) > _DECISION_ROWS
            for task in _expired_asks(asks, now):
                if len(expired) >= _DECISION_EXAMPLES:
                    more_asks = True
                    break
                expired.append((p.slug, task))
        has = has or bool(m.get("notify")) or bool(m.get("notify_to"))
        more |= any(isinstance(m.get(k), (list, dict)) and len(m[k]) > _DECISION_ROWS
                    for k in ("notify_to", "notify_to_result"))
        for name, result in _delivery_results(m):
            if not isinstance(result, dict) or result.get("ok", False) is not False:
                continue
            fails = result.get("fails")
            if type(fails) is not int or fails < 3:
                continue
            if len(bad) >= _DECISION_EXAMPLES:
                more = True
                break
            bad.append((p.slug, name, fails, result.get("error")))
    if not (bad or expired or more or more_asks):
        return Result("notify", "PASS", "deliveries ok" if has else "no notify command")
    try:
        terms = c.private_terms()
    except c.PrivateTermsUnreadable:
        terms = None
    details = []
    if expired:
        ids = ", ".join(f"{_decision_text(slug, terms)}/{_decision_text(tid, terms)}" for slug, tid in expired)
        details.append(f"expired pending asks for {ids} (sampo todo)")
    if more_asks:
        details.append("more pending asks omitted")
    for slug, name, fails, err in bad:
        channel = "notify command" if name is None else "notify target " + _decision_text(name, terms)
        # Shell errors may quote the entire command and message. Display only a plain exit code.
        show = isinstance(err, str) and err and (name is not None or re.fullmatch(r"exit -?[0-9]{1,5}", err))
        why = ", last: " + _decision_text(err, terms, 80) if show else ""
        count = str(fails) if fails < 10**9 else "at least a billion"
        details.append(f"{_decision_text(slug, terms)}: {channel} failed {count} in a row{why}")
    if more:
        details.append("more delivery records omitted")
    hint = " (fm notify --test, or fm notify to change it)" if bad else ""
    return Result("notify", "WARN", "; ".join(details) + hint)


def check_gate(projects):
    """T-10559: an ask of the gate table past its time with no answer, and a channel that failed three times in a row."""
    from sampo import hitl
    bad = []
    for p in projects:
        got = hitl.health(p)
        if got["stuck"]:
            bad.append(f"{p.slug}: {len(got['stuck'])} ask(s) past their time ({c.joinmore(got['stuck'], 3)}; sampo gate pending)")
        bad += [f"{p.slug}: channel {c.plain(name)[:64]} failed {n} times in a row (sampo gate log)" for name, n in got["channels"].items()]
    return Result("gate", "WARN", "; ".join(bad)) if bad else Result("gate", "PASS", "no ask is stuck")


MCP_HANDSHAKE_S = 5.0  # T-13960: the doctor's deadline for one stored MCP server to answer initialize


def _mcp_handshake(conn):
    """T-13960: '' when the stored MCP server answers its handshake within MCP_HANDSHAKE_S, else the reason it does not."""
    from sampo.connectors import mcpclient, registry
    try:
        with mcpclient._Session(dict(conn.config), conn._known_env(None), MCP_HANDSHAKE_S) as s:
            s.handshake()
    except registry.ConnectorError as e:
        return c.plain(str(e))[:120] or "no answer"
    return ""


def check_connectors(projects):
    """T-10536: a connector still in the registry whose last three calls all failed (sampo connect history shows each
    call's reason). A removed connector's old lines are not warned about; a project without a connectors file costs
    nothing here, and a torn connectors file is left to sampo connect list."""
    from sampo.connectors import health, registry
    bad, has = [], False
    for p in projects:
        path = registry.store_path(p)
        if not os.path.exists(path):
            continue
        has = True
        try:
            conns = registry.list_all(path)
        except registry.ConnectorError:
            continue
        stored = {conn.name for conn in conns}
        for conn in conns:  # T-13960: each stored MCP server is handshaked under a short deadline, its failure named
            if conn.kind == "mcp":
                why = _mcp_handshake(conn)
                if why:
                    bad.append(f"{p.slug}: {c.plain(conn.name)[:64]} did not answer its MCP handshake ({why})")
        for name in health.failing_connectors(c.ledger_events(p, kinds=["connector_call"])):
            if name in stored:
                bad.append(f"{p.slug}: {c.plain(name)[:64]} failed {health.FAILS_IN_A_ROW} calls in a row")
    if bad:
        return Result("connectors", "WARN", "; ".join(bad) + " (sampo connect history shows why)")
    return Result("connectors", "PASS", "connector calls ok" if has else "no connectors")


def _fs_type(path):
    """The filesystem type path is on, from /proc/mounts (longest mount point that holds it); 'unknown' elsewhere."""
    path, best = os.path.realpath(path), ("", "unknown")
    try:
        with open("/proc/mounts") as f:
            for line in f:
                parts = line.split()
                mnt = parts[1].replace("\\040", " ") if len(parts) > 2 else ""
                if (path == mnt or path.startswith(mnt.rstrip("/") + "/")) and len(mnt) >= len(best[0]):
                    best = (mnt, parts[2])
    except OSError:
        pass
    return best[1]


def check_lock_probe(state):
    """T-1405: every Sampo lock is an flock under state/; on a filesystem where flock doesn't exclude (NFS, some FUSE)
    they all silently protect nothing. A child holds an flock on a probe file; this process's LOCK_NB must be refused.
    That proves exclusion between processes on this host only, not across hosts sharing the filesystem."""
    try:
        import fcntl
        import select
    except ImportError:
        return Result("lock probe", "WARN", "no flock on this platform: not probed")
    probe = os.path.join(state, f".lock-probe-{os.getpid()}")
    held = ("import fcntl, sys\nf = open(sys.argv[1], 'a')\nfcntl.flock(f, fcntl.LOCK_EX)\nprint('held', flush=True)\n"
            "sys.stdin.read()\n")
    try:
        os.makedirs(state, exist_ok=True)
    except OSError as e:
        return Result("lock probe", "WARN", f"not probed: {e}")
    try:
        # -I: no cwd on sys.path, so a module planted in the user's repo can't shadow the stdlib (T-6343)
        child = subprocess.Popen([sys.executable, "-I", "-c", held, probe], stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, cwd=os.sep, env=c.detached_env())
    except OSError as e:
        return Result("lock probe", "WARN", f"couldn't start the probe child: {e}; not probed")
    try:
        if not select.select([child.stdout], [], [], 10)[0]:
            return Result("lock probe", "WARN", f"the probe child didn't take its lock in {state} within 10 s "
                          "(flock may hang there); not probed")
        if child.stdout.readline().strip() != "held":
            return Result("lock probe", "WARN", f"couldn't start the probe child (it ended before taking its lock in "
                          f"{state}); not probed")
        fs = _fs_type(state)
        with open(probe, "a", opener=c.nofollow) as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                return Result("lock probe", "PASS", f"flock excludes between processes on this host in {state} ({fs})")
            return Result("lock probe", "FAIL", f"a second process here took an flock the probe child held on {state} "
                          f"({fs} filesystem): Sampo's locks may protect nothing there; move state to a local disk "
                          "(FOREMAN_STATE)")
    finally:
        child.stdin.close()
        try:
            child.wait(timeout=10)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
        child.stdout.close()
        try:
            os.remove(probe)
        except OSError:
            pass


def check_unknown_wrapper_tags(p=None):
    """T-3828: the wrapper tags a prompt carried that Sampo does not know, logged by name (never the body), so doctor lists them."""
    p = p or c.find_project(os.getcwd(), create=False)
    # T-3828: a tag that stopped arriving, or that Sampo has since learned, is no warning
    since = c.iso(time.time() - c.UNKNOWN_TAG_DAYS * 86400)
    tags = {(e.get("data") or {}).get("tag", "?") for e in c.ledger_events(p, ["unknown_tag"], since=since)} if p else ()
    tags = sorted(t for t in tags if not c.machine_text(f"<{t}>"))
    if not tags:
        return Result("wrapper tags", "PASS", "every wrapper a prompt carried is one Sampo knows")
    return Result("wrapper tags", "WARN", "prompts carried wrapper tags Sampo does not know (the text is kept as the user's): "
                  + ", ".join(tags))


def check_hook_events(registered=None):
    """Every event fmhooks handles is registered in hooks.json (a new hook needs /reload-plugins to take effect)."""
    from sampo import hooks as shooks
    if registered is None:  # an event's name, or the handler an entry names in its args (T-0947: PostToolUseValidate)
        hooks = _load_json(os.path.join(PLUGIN, "hooks", "hooks.json")).get("hooks") or {}
        registered = set(hooks) | {(h.get("args") or [None])[0] for gs in hooks.values() for g in gs
                                   for h in g.get("hooks") or []} - {None}
    missing = sorted((set(shooks.HANDLERS) | {"PreToolUse"}) - set(registered))
    if missing:
        return Result("hook events", "FAIL", "handled but not registered in hooks.json: " + ", ".join(missing))
    return Result("hook events", "PASS", f"{len(registered)} events registered (after changes: /reload-plugins)")


def check_worktree_base(settings):
    """T-0803: Agent isolation worktrees start from worktree.baseRef; the default ('fresh', the remote's default branch)
    makes a builder lane start behind the branch being worked, and the builder stops (T-0379)."""
    ref = ((settings or {}).get("worktree") or {}).get("baseRef") or "fresh"
    if ref == "head":
        return Result("worktree base", "PASS", "builder lanes start from the current HEAD")
    return Result("worktree base", "WARN", f"worktree.baseRef is {ref!r}: builder lanes start from the remote's default "
                                           "branch, not yours (fm install-user sets head)")


def check_model_alias(settings):
    """T-3742: with models.newest on, `model` is an alias Claude Code re-resolves each session (best, else a pin) and
    switchModelsOnFlag skips its one-time refusal-fallback question; a full id or an old alias pins an old model."""
    from sampo import modelup
    s = settings or {}
    want = modelup.apply_newest(s)
    if want == s:
        return Result("model", "PASS", "model stays an alias" if modelup.newest_on() else "models.newest is off")
    return Result("model", "WARN", f"model is {s.get('model')!r}, switchModelsOnFlag {s.get('switchModelsOnFlag')!r}: "
                                   f"newest-and-best wants {want['model']!r} and true (fm doctor --repair; fm models newest off to opt out)")


def check_plugins():
    from sampo import plugins as splugins
    found = splugins.check()
    if found:
        names = sorted({f["plugin"] for f in found})
        return Result("plugins", "WARN", f"{len(found)} conflict(s) in {', '.join(names[:4])}"
                      + (" …" if len(names) > 4 else "") + " (fm plugins check)")
    return Result("plugins", "PASS", "no conflicts among enabled plugins")


RECLAIM_BUDGET_S = 10  # T-4543: sizing Sampo's reclaimables, all projects together, stops here


def _old_outputs():
    """(count, bytes) of the compact-output full texts older than tidy's keep (state/outputs): derived, tidy deletes them."""
    from sampo import lanes as slanes
    from sampo import tidy
    folder, n, size = os.path.join(c.state_dir(), "outputs"), 0, 0
    for f in os.listdir(folder) if os.path.isdir(folder) else []:
        full = os.path.join(folder, f)
        try:
            if time.time() - os.path.getmtime(full) > tidy.SNAPSHOT_MAX_DAYS * 86400:
                n += 1
                size += slanes.dir_bytes(full) if os.path.isdir(full) else os.lstat(full).st_blocks * 512
        except OSError:
            pass
    return n, size


def disk_reclaimables(projects, budget=RECLAIM_BUDGET_S, details=None):
    """T-4661: ([(label, bytes)], [(label, bytes)]) of what Sampo's disk line names, each list largest first. The first
    is what `sampo tidy --apply` frees: finished lanes (done, no-task, scratch) of each project, the idle lanes' bytecode
    (T-4655), old outputs. The second is what tidy leaves: the build output a kept lane holds (T-4575), named apart so
    neither figure carries the other; a project's label is named when several projects are read. Each source that
    can't be read is skipped: the disk check never costs the doctor its run."""
    from sampo import lanes as slanes
    deadline, freed, kept = time.monotonic() + budget, [], []
    for p, _ in projects:
        try:
            done = slanes.reclaimables(p, budget=max(0.0, deadline - time.monotonic()))
            for r in done:
                # T-9302: tidy takes a finished lane whole, its cargo folder under the cache included (drop_lane_cargo_dir)
                cargo = c.cargo_lane_dir(p.slug, r["path"])
                sized = slanes.dir_bytes(cargo, deadline) if os.path.isdir(cargo) and not os.path.islink(cargo) else 0
                label = f"{slanes._KINDS[r['kind']]} {os.path.basename(r['path'])}"
                if sized is None:  # the budget ran out before the cargo folder was sized: the row is short, and says so
                    label += " (cargo folder not measured: time budget spent)"
                freed.append((label, (r["bytes"] or 0) + (sized or 0)))
            # T-4575: a Rust project's lanes' cargo output (their target/ folders, the shared one); a finished lane's is
            # in its own row (tidy takes the lane whole), so only the lanes that stay are counted here
            spent = []  # T-4951: a finished lane's own target/ beside its cargo folder: tidy --apply takes it
            build = slanes.lane_build_output(p, skip=[r["path"] for r in done], budget=max(0.0, deadline - time.monotonic()),
                                             spent=spent)
            freed.extend((f"target {os.path.basename(path)}", size) for path, size in spent)
            if build:
                label = f"{os.path.basename(p.root.rstrip(os.sep))}: {build[0]}" if len(projects) > 1 else build[0]
                kept.append((label, build[1]))
                if details is not None and len(build) > 2:  # T-4717: each lane's target folder, the cache against its cap
                    details.extend(build[2])
            # T-4655: the idle lanes' bytecode (tidy --apply removes its *.pyc; a finished lane is counted whole above)
            bytecode = slanes.lane_bytecode_output(p, skip=[r["path"] for r in done],
                                                   budget=max(0.0, deadline - time.monotonic()))
            if bytecode:
                freed.append(bytecode)
            if time.monotonic() < deadline:  # T-4984: what the gate's cargo folder holds that no run will use
                sweep = slanes.sweep_gate_stale(p, dry=True, deadline=deadline)
                if sweep["removed"]:
                    freed.append((f"{len(sweep['removed'])} gate build entries", sweep["bytes"]))
        except (OSError, c.PolicyError, subprocess.SubprocessError, ValueError):
            continue
    try:
        n, size = _old_outputs()
        if n:
            freed.append((f"{n} old outputs", size))
    except (OSError, ImportError):
        pass
    return sorted(freed, key=lambda r: -r[1]), sorted(kept, key=lambda r: -r[1])


def check_boxes():
    """T-5317. Read the fleet cache only. Even a missing or stale record never launches a child."""
    from sampo import bus
    registered = bus.remotes()
    if not registered:
        return Result("boxes", "PASS", "No boxes registered")
    failed, warned = [], []
    for name in sorted(registered):
        health = bus.box_health(name, registered)
        if health is None:
            warned.append(f"{name} not read yet")
            continue
        level, age = (health["disk"] or {}).get("level"), health["age_s"]
        if level == "fail":
            failed.append(f"{name} disk fail")
            continue
        reasons = []
        if health["reach"] != "ok":
            reasons.append(health["reach"])
        elif level != "ok":
            reasons.append("disk warn" if level else "disk not reported")
        if age is None or age > 3600:
            reasons.append("age unknown" if age is None else "older than one hour")
        if reasons:
            warned.append(f"{name} {', '.join(reasons)}")
    status = "FAIL" if failed else "WARN" if warned else "PASS"
    return Result("boxes", status, c.joinmore(failed + warned, 8) or f"{len(registered)} healthy")


def check_disk(path=None, usage=None, projects=None, verdict=False):
    """T-1450: the disk filled on 2026-10-22 and every hook that wrote state failed (ENOSPC) with no warning first.
    T-4543: warns under 10% or 40 GB free, fails under 5 GB (lanes.disk_level), and names what Sampo could free with
    its bytes (disk_reclaimables), the way a done lane would be after `sampo tidy --apply`. A healthy disk measures
    nothing more. Builder worktrees' counts stay (a listdir each) for what tidy can't offer. T-4658: `verdict` is a
    refusal's reading (the train's machine check): the free space and the level only, nothing sized (up to 10 s)."""
    from sampo import lanes as slanes
    try:
        u = (usage or slanes.disk_usage)(path or c.state_dir())
    except OSError:
        return Result(DISK, "PASS", "not measured")
    free = f"{u.free / 1e9:.0f} GB free ({100 * u.free / u.total:.0f}%)"
    if usage is None and slanes.disk_pinned():  # a reading set by hand is not the disk: say so
        free += " [reading pinned by FOREMAN_DISK_FREE, not the disk]"
    level = slanes.disk_level(u)
    if level == "ok":
        return Result(DISK, "PASS", free)
    status = "FAIL" if level == "fail" else "WARN"
    head = f"{free} on the disk holding Sampo's state: hooks and builders fail when it fills"
    if verdict:
        return Result(DISK, status, head)
    projects = c.all_projects() if projects is None else projects
    lanes = []
    for p, _ in projects:
        try:
            n = len([x for x in os.listdir(os.path.join(p.root, ".claude", "worktrees")) if not x.startswith(".")])  # T-4717: not the .cargo folder
        except OSError:
            continue
        if n:
            lanes.append((n, os.path.basename(p.root.rstrip(os.sep))))
    where = c.joinmore([f"{name} {n}" for n, name in sorted(lanes, reverse=True)], 5)
    folders = []
    freed, kept = disk_reclaimables(projects, details=folders)  # T-4661: what tidy frees, and what it leaves, each named apart
    named = c.joinmore([f"{label} {slanes.human(size)}" for label, size in freed], 5)
    left = c.joinmore([f"{label} {slanes.human(size)}" for label, size in kept], 5)
    return Result(DISK, status,
                  head
                  + (f"; Sampo could free: {named} (sampo tidy --apply removes the finished lanes and the idle lanes' bytecode)"
                     if freed else "")
                  + (f"; not freed by tidy: {left}" if kept else "")
                  + (f"; build folders: {c.joinmore(folders, 8)} (sampo tidy --apply prunes the shared cache oldest-first past "
                     "its cap; a lane's own target goes with the lane)" if folders else "")
                  + (f"; builder worktrees: {where} (git worktree list; fm lane rm the merged ones)" if where else ""))


def check_mod_release(home=None, listing=None):
    """T-0191: every other session draws the installed foreman-ui, which lags this repo until it is released (0.4.0
    stayed installed while the repo reached 0.5.0). Its hooks are compared, so code changed without a version bump
    counts too."""
    from sampo import plugins as splugins
    from sampo import settings  # T-5059: mods/sampo-ui, else mods/foreman-ui (a checkout from before the move)
    repo = settings.mod_dir(home or c.foreman_home())
    pid, rec = _install(listing or os.path.expanduser("~/.claude/plugins/installed_plugins.json"), "ui")
    entry = [rec or {}]
    inst = entry[0].get("installPath") if isinstance(entry[0], dict) else None
    if not os.path.isdir(os.path.join(repo, "hooks")) or not inst or not os.path.isdir(inst):
        return Result("foreman-ui release", "PASS", "not installed from this repo")
    # T-1451: Claude Code reads a directory marketplace in place, so the cache copy above is a record no session draws
    known = os.path.join(os.path.dirname(listing or os.path.expanduser("~/.claude/plugins/x")), "known_marketplaces.json")
    src = _market_source(known, pid)
    if isinstance(src, dict) and src.get("source") == "directory" and isinstance(src.get("path"), str) and \
            os.path.realpath(src["path"]) == os.path.realpath(home or c.foreman_home()):
        return Result("foreman-ui release", "PASS", "read in place from this checkout (a directory marketplace)")
    have = entry[0].get("version") or "?"
    want = (_load_json(os.path.join(repo, ".claude-plugin", "plugin.json")) or {}).get("version") or "?"
    if splugins._tree_hash(os.path.join(repo, "hooks")) == splugins._tree_hash(os.path.join(inst, "hooks")):
        return Result("foreman-ui release", "PASS", f"the installed foreman-ui ({have}) matches this repo")
    return Result("foreman-ui release", "WARN", f"the installed foreman-ui is {have}, this repo's is {want}"
                  + (" with newer code" if have == want else "") + ": other sessions draw the old UI until it is "
                  "released (bump its version, then a plugin yes to update it)")


def check_serve(states):
    """fm serve units that aren't running (a dead one leaves its project in full autonomy with drive on)."""
    down = [f"{slug} {state}" for slug, state in states.items() if state != "active"]
    if down:
        return Result("fm serve", "WARN", "not running: " + ", ".join(down) + " (fm serve status shows why)")
    return Result("fm serve", "PASS", f"{len(states)} unit(s) active" if states else "no fm serve units")


def check_heartbeats(projects, now=None):
    """T-0434: an overdue fm run/night heartbeat (wedged, or killed mid-work) warns, and the project's notify command
    (fm notify) hears of it once per stale episode: the next beat starts a new one."""
    stale = []
    for p in projects:
        for name, hb in serve.stale_beats(p, now):
            what = f"{p.slug} fm {name} ({c.plain(str(hb.get('doing')))[:80]}, last beat {hb.get('at')})"
            stale.append(what)
            told = c.read_meta(p).get("heartbeat_told") or {}
            if told.get(name) != hb["due"]:
                serve._notify(p, f"fm {name} looks stuck or dead: {what}")
                c.update_meta(p, heartbeat_told=dict(told, **{name: hb["due"]}))
    if stale:
        return Result("heartbeats", "WARN", "overdue: " + "; ".join(stale) + " (the run log says what it last did)")
    return Result("heartbeats", "PASS", "no overdue fm run/night heartbeat")


def check_lane_heartbeats(projects, now=None, minutes=None):
    """T-8999: a lane whose pilot's heartbeat (recover.beat: one small file, rewritten at each phase change) has been silent
    for N minutes (FM_LANE_BEAT_MIN, default 30) warns, naming the lane, its phase and whether the pilot's process is
    gone. A fresh beat, a finished pilot (its beat is removed) and a lane already closed are not named. sampo recover takes
    up the lanes whose pilot is gone."""
    from sampo import recover
    now = time.time() if now is None else now
    n = recover.beat_minutes() if minutes is None else minutes
    silent = []
    for p in projects:
        try:
            late = recover.stale_beats(p, n, now)
            if not late:
                continue
            open_ = {b.id for b in c.load_briefs(p) if b.status not in c.CLOSED}
        except (OSError, c.PolicyError):
            continue
        for tid, rec, dead in late:
            if tid in open_:
                silent.append(f"{p.slug} {tid} ({rec['phase']}, silent {int((now - rec['at']) // 60)} min, its pilot "
                              + ("is gone: sampo recover takes it up" if dead else "is still running") + ")")
    if silent:
        return Result("lane heartbeats", "WARN", f"no beat for {n}+ minutes: " + "; ".join(silent))
    return Result("lane heartbeats", "PASS", f"no lane pilot silent for {n}+ minutes")


def check_stats_fresh(projects, today=None):
    """T-4868: site/data/stats.json more than 2 days old (the daily refresh stalled and nothing said so) warns, with the
    day it was last refreshed and, under live publishing, what the live loop last recorded."""
    from sampo import rune
    lines = []
    for p in projects:
        try:
            line = rune.stats_alarm(p, today)
        except (OSError, ValueError, c.PolicyError):
            line = ""
        if line:
            lines.append(f"{p.slug}: {line}" if len(projects) > 1 else line)
    if lines:
        return Result("site stats", "WARN", "; ".join(lines))
    return Result("site stats", "PASS", "site/data/stats.json is within 2 days (or no site/stats.py here)")


def check_env(settings, manifest):
    """The env values fm install-user sets (drive continuation cap, earlier compaction), unless Sampo isn't wired."""
    if not setup.wired(manifest):  # T-4867: the links SessionStart recorded alone are not an install-user
        return Result("env", "PASS", "not wired (fm install-user hasn't run)")
    env = settings.get("env") or {}
    missing = [f"{k} ({setup.WHY[k]})" for k in setup.ENV if k not in env]
    if missing:
        return Result("env", "WARN", "settings.json lacks " + "; ".join(missing) + ": fm install-user adds it")
    return Result("env", "PASS", ", ".join(f"{k}={env[k]}" for k in setup.ENV))


def _git_dir(root):
    """The repository folder holding root's objects (worktrees share the main one), or None outside git."""
    r = _run(["git", "-C", root, "rev-parse", "--git-common-dir"], timeout=20)
    d = r.stdout.strip()
    return os.path.normpath(os.path.join(root, d)) if r.returncode == 0 and d else None


def _config_damage(root):
    """T-3185: what a test run with an inherited GIT_DIR leaves in a real repo's own config: core.bare=true on a
    checkout with a working tree (every merge then fails 'must be run in a work tree'). Read with --git-dir so the
    broken flag can't hide it."""
    gd = os.path.join(root, ".git")
    if not os.path.isdir(gd):
        return []
    get = lambda k: _run(["git", "--git-dir", gd, "--work-tree", root, "config", "--local", "--get", k], timeout=20).stdout.strip()  # noqa: E731
    out = []
    if get("core.bare") == "true":
        out.append(f"{root} has a working tree but its .git/config says core.bare=true (a test run with an inherited "
                   f"GIT_DIR): git --git-dir {gd} config core.bare false")
    return out  # ponytail: the leaked fixture identity isn't checked (fixture repos carry it legitimately)


def _empty_objects(root):
    """Zero-byte loose objects: what a crash mid-write leaves; git then fails on any command that reads one. None
    outside git. Only object names count (git's in-flight tmp_obj_* files are zero-byte for a moment), and only files
    older than a few seconds (one being written now isn't damage)."""
    gd = _git_dir(root)
    objects = os.path.join(gd, "objects") if gd else None
    if not objects or not os.path.isdir(objects):
        return None
    out, now = [], time.time()
    try:
        subs = [x for x in os.scandir(objects) if x.is_dir(follow_symlinks=False) and re.fullmatch(r"[0-9a-f]{2}", x.name)]
    except OSError:
        return []
    for sub in subs:
        try:  # git gc or prune can remove a file or folder between the listing and the stat
            for e in os.scandir(sub.path):
                if re.fullmatch(r"[0-9a-f]{38}|[0-9a-f]{62}", e.name) and e.is_file(follow_symlinks=False):
                    st = e.stat()
                    if st.st_size == 0 and now - st.st_mtime > 5:
                        out.append(e.path)
        except OSError:
            continue
    return out


def integrity_roots(projects=None):
    """Sampo's own repo and every project's root."""
    projects = [p for p, _ in c.all_projects()] if projects is None else projects
    return list(dict.fromkeys([c.foreman_home()] + [p.root for p in projects]))


def check_integrity(roots, projects, current=None):
    """T-0268: crash damage — empty git objects, zero-byte briefs, state JSON that no longer parses. T-0293: damage in
    Sampo's own repo or the current project fails; another project's only warns (its own doctor run fails it), so
    one broken repo doesn't fail every project's gate."""
    bad, scanned = [], 0
    # current: the project doctor runs in (a lane counts as its main checkout); None: every finding fails (direct
    # callers); False: run from no project, so only Foreman's own repo fails (review)
    mine = {c.foreman_home()} | ({current.root, c.main_worktree(current.root) or current.root} if current else set())
    for root in roots:
        empty = _empty_objects(root)
        scanned += empty is not None
        n = len(empty or [])
        if n:
            bad.append((current is None or root in mine, f"{n} empty git object{'s' * (n != 1)} in {root} (a crash mid-write; fm doctor "
                                      f"--repair moves them aside, and git rewrites any the working files still hold)"))
        for line in _config_damage(root):
            bad.append((current is None or root in mine, line))
        from sampo import py  # T-3727: files a crash emptied after a checkout, and Sampo's own repo's fsync
        gone = py.heal(root, dry=True)[0]
        if gone:
            bad.append((current is None or root in mine, f"{len(gone)} tracked file{'s' * (len(gone) != 1)} empty in "
                        f"{root} but not in HEAD ({', '.join(gone[:5])}{', …' if len(gone) > 5 else ''}; a crash after "
                        f"a checkout; fm doctor --repair restores them from HEAD)"))
        if root == c.foreman_home() and not py.fsync_ok(root):
            bad.append((False, f"{root}: git core.fsync is not set, so a crash can leave empty objects "
                               f"(fm doctor --repair sets it)"))
    for p in projects:
        here = current is None or bool(current) and p.slug == current.slug
        for path in sorted(glob.glob(os.path.join(p.dir, "tasks", "*.md"))):
            try:
                empty = os.path.getsize(path) == 0
            except OSError:  # removed since the listing
                continue
            if empty:
                bad.append((here, f"{p.slug}: empty brief {os.path.basename(path)} (fm doctor --restore-state or a backup)"))
        for path in sorted(glob.glob(os.path.join(p.dir, "*.json"))):
            try:
                with open(path, encoding="utf-8") as f:
                    json.load(f)
            except (OSError, ValueError):
                bad.append((here, f"{p.slug}: {os.path.basename(path)} doesn't parse (truncated?)"))
    status = "FAIL" if any(m for m, _ in bad) else "WARN" if bad else "PASS"
    return Result("integrity", status, "; ".join(d for _, d in bad) or f"{scanned} repo(s) and state intact")


def check_routing(path=None):
    """T-0293: skills/routing.json as routing_problem judges it — c.routing() quietly returns {} for a broken file, so
    hints and --split review groups would vanish with no word."""
    path = path or os.path.join(PLUGIN, "skills", "routing.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        return Result("routing", "FAIL", f"{path}: {e}")
    why = c.routing_problem(data)
    return Result("routing", "FAIL" if why else "PASS", f"{path}: {why}" if why else "routing tables sound")


def _stale_locks(root, seen):
    """T-4616: git lock files in the repo at `root` (its .git and every lane's git dir): the stale ones (older than a minute,
    no git process for that git dir or worktree) are removed; the rest are named and left. [(lock, what became of it)]."""
    from sampo import lanes
    try:
        rows = lanes.clear_git_locks(root)
    except (OSError, c.PolicyError):  # not a git repo, or git itself failed: nothing to say
        return []
    out = []
    for r in rows:
        if r["path"] in seen:  # two roots of one repo (a main checkout and its lane) name each lock once
            continue
        seen.add(r["path"])
        why = {"removed": "stale git lock removed: no git process works there",
               "fresh": f"left: younger than {lanes.GIT_LOCK_AGE_S} s, a running git may hold it",
               "held": ("left: git process " + ", ".join(map(str, r["pids"])) + " may hold it") if r["pids"]
               else "left: the process table can't be read",
               "failed": f"not removed: {r.get('error')}"}[r["state"]]
        out.append((r["path"], why))
    return out


def repair(roots):
    """Move every zero-byte loose object into Sampo's quarantine (never deleted), and remove stale git locks (T-4616):
    [(from, to or the error)]."""
    from sampo import py  # T-3727: empty tracked files come back from HEAD; Sampo's repo fsyncs from now on
    stamp, moved, locks_seen = time.strftime("%Y%m%d-%H%M%S"), [], set()
    for root in roots:
        healed, failed = py.heal(root)
        moved += [(os.path.join(root, p), "restored from HEAD") for p in healed]
        moved += [(os.path.join(root, p), "not restored: HEAD's copy is unreadable") for p in failed]
        if root == c.foreman_home() and py.ensure_fsync(root):
            moved.append((os.path.join(root, ".git", "config"), f"core.fsync={py.FSYNC}"))
        moved += _stale_locks(root, locks_seen)
        for path in _empty_objects(root) or []:
            dest = os.path.join(c.state_dir(), "quarantine", f"git-objects-{stamp}",
                                re.sub(r"\W+", "-", root).strip("-"), os.path.basename(os.path.dirname(path))
                                + os.path.basename(path))
            try:  # shutil.move: the quarantine may be on another filesystem than the repo
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.move(path, dest)
                moved.append((path, dest))
            except OSError as e:
                moved.append((path, f"not moved: {e.strerror or e}"))
    return moved


_SUPPLY_SKIP = {".git", "node_modules", "__pycache__", ".venv", ".pytest_cache"}


_IN_USE = re.compile(rb'\{"pid":(\d{1,10}),"procStart":"\d{1,24}"\}\n?')


def _in_use_marker(root, d, f, full):
    """T-1455: the .in_use/<pid> file Claude Code writes into every installed plugin for each running session (one
    JSON line). Only that exact shape, in the install root's .in_use, named for its own pid, is left out of the hash."""
    if d != os.path.join(root, ".in_use") or not f.isdigit() or os.path.islink(full):
        return False
    try:
        if not os.path.isfile(full) or os.path.getsize(full) > 64:
            return False
        with open(full, "rb") as fh:
            m = _IN_USE.fullmatch(fh.read(65))
    except FileNotFoundError:
        return True  # its session ended mid-walk
    return bool(m) and m.group(1) == f.encode()


_SKIP_CAP, _SKIP_DIRS, _SKIP_TOTAL = 20_000, 20_000, 100_000  # per skipped folder: entries, then folders; per plugin
_NAMED_CAP, _NAMED_BYTES = 500, 64 << 20  # named scripts in skipped folders read per plugin, and their bytes


def _budget():
    """T-1459 review: what one plugin's skipped folders and named scripts may still cost, shared by all of them."""
    return {"entries": _SKIP_TOTAL, "bytes": _NAMED_BYTES, "read": set(), "pyc": _PYC_CAP}


_PYC_CAP, _PYC_SRC_BYTES = 200, 1 << 20  # pycs compiled per plugin; the biggest source compiled


def _pyc_of_source(p, st, budget):
    """T-1466: True only when pyc p is byte-for-byte what py_compile writes under THIS Python for the NAME.py beside its
    __pycache__: magic, flags 0, source mtime and size, and a body equal to marshal.dumps(compile(source, path)). A
    pyc Python wrote at runtime adds nothing; any other (tampered body, orphan, another Python's, hash-based, over a
    cap) keeps its stand-in. compile() never runs the source. Any doubt is False, the safe side."""
    import importlib.util
    import io
    import marshal
    import struct
    if not p.endswith(".pyc") or not stat.S_ISREG(st.st_mode) or st.st_size > 8 * _PYC_SRC_BYTES:
        return False
    d = os.path.dirname(p)
    name = os.path.basename(p).split(".", 1)[0]
    src = os.path.join(os.path.dirname(d), name + ".py")
    try:
        # The plugin cache is beside its source even if this process redirects its own imports.
        expected = os.path.join(os.path.dirname(src), "__pycache__", os.path.basename(importlib.util.cache_from_source(src)))
        if (os.path.basename(d) != "__pycache__" or not name or budget["pyc"] <= 0
                or p != expected or os.path.islink(src)):
            return False
        budget["pyc"] -= 1
        with open(src, "rb") as fh:
            ss = os.fstat(fh.fileno())
            if not stat.S_ISREG(ss.st_mode) or ss.st_size > _PYC_SRC_BYTES:
                return False
            source = fh.read(_PYC_SRC_BYTES + 1)
        with open(p, "rb") as fh:
            got = fh.read(8 * _PYC_SRC_BYTES + 1)
        # co_filename is the source path as py_compile and the importer are given it: absolute, as listed here
        code = compile(source, os.path.abspath(src), "exec", dont_inherit=True)
        head = importlib.util.MAGIC_NUMBER + struct.pack("<III", 0, int(ss.st_mtime) & 0xFFFFFFFF, ss.st_size & 0xFFFFFFFF)
        if got[:16] != head or len(got) > 8 * _PYC_SRC_BYTES:
            return False
        # marshal's ref flags follow refcounts, which differ between processes, so both bodies go through loads then
        # dumps in this process: equal means the same object graph (filename, names, consts, code), nothing trailing
        # (marshal.load builds objects only, never runs code; a hostile pyc raises, is capped at 8 MB, and stays flagged)
        # T-1799: both sides are dumped as temporaries: a held reference sets other ref flags on 3.12
        body = io.BytesIO(got[16:])
        mine = marshal.dumps(marshal.load(body))
        return body.tell() == len(got) - 16 and mine == marshal.dumps(marshal.loads(marshal.dumps(code)))
    except (OSError, ValueError, EOFError, TypeError, SyntaxError, MemoryError, RecursionError):
        return False


def _unlisted_stand(root, e, stand):
    """T-1444: a folder a walk can't list: its mode and times stand in for its files."""
    try:
        st = os.stat(e.filename)
        stand(os.fsencode(os.path.relpath(e.filename or root, root))
              + f"\0!unlisted {st.st_mode} {st.st_mtime_ns} {st.st_ctime_ns}\0".encode())
    except (OSError, TypeError):
        pass


def _stand_skipped(root, top, stand, budget):
    """T-1459: a folder _tree_hash skips (node_modules, .venv, …) by stat stand-ins: each entry's path, mode, size,
    mtime and ctime, a link's target, a folder it can't list. Never opened (a FIFO can't block), links never followed.
    Past _SKIP_CAP entries only folders, by their times (a file or package added or removed there still shows), up to
    _SKIP_DIRS of them; the plugin's budget bounds all its skipped folders together.
    ponytail: an edit in place past the cap is unseen; raise the cap if real trees hit it."""
    n = folders = 0
    rel = lambda p: os.fsencode(os.path.relpath(p, root))
    def folder(d):
        try:
            st = os.lstat(d)
            stand(rel(d) + f"\0dir {st.st_mtime_ns} {st.st_ctime_ns}\0".encode())
        except OSError:
            pass
    for d, dirs, files in os.walk(top, onerror=lambda e: _unlisted_stand(root, e, stand)):
        dirs.sort()
        if budget["entries"] <= 0:
            stand(rel(top) + b"\0!too-many\0")
            return
        if n >= _SKIP_CAP:
            folders += 1
            budget["entries"] -= 1
            if folders > _SKIP_DIRS:
                stand(rel(top) + b"\0!too-many-dirs\0")
                return
            folder(d)
            continue
        for x in sorted(dirs + files):
            if n >= _SKIP_CAP or budget["entries"] <= 0:
                stand(rel(top) + b"\0!too-many\0")
                folder(d)
                break
            n += 1
            budget["entries"] -= 1
            p = os.path.join(d, x)
            try:
                st = os.lstat(p)
                if stat.S_ISLNK(st.st_mode):
                    stand(rel(p) + b"\0->" + os.fsencode(os.readlink(p)) + b"\0")
                elif not stat.S_ISDIR(st.st_mode) and not _pyc_of_source(p, st, budget):
                    stand(rel(p) + f"\0{st.st_mode} {st.st_size} {st.st_mtime_ns} {st.st_ctime_ns}\0".encode())
            except OSError:  # removed mid-walk
                continue


def _stand_named(root, rels, stand, budget):
    """T-1459: the scripts a plugin's hooks, MCP or LSP servers name inside a skipped folder, by content. Only a file
    inside the plugin (a link out is its target path in the stat stand-ins; a file outside is never read), regular, up
    to 4 MB (past it, its size and times), opened non-blocking; each real file once, at most _NAMED_CAP files and
    _NAMED_BYTES bytes per plugin, then named as too many."""
    import hashlib
    base = os.path.realpath(root)
    for rel in rels:
        real = os.path.realpath(os.path.join(root, rel))
        if os.path.commonpath([real, base]) != base or real in budget["read"] or not os.path.isfile(real):
            continue
        if len(budget["read"]) >= _NAMED_CAP:
            stand(b"\0!too-many-named\0")
            return
        budget["read"].add(real)
        try:
            fd = os.open(real, os.O_RDONLY | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as fh:
                st = os.fstat(fd)
                if stat.S_ISREG(st.st_mode) and st.st_size <= 4_000_000:
                    if st.st_size > budget["bytes"]:
                        stand(b"\0!too-many-named\0")
                        return
                    body = fh.read(4_000_001)
                    budget["bytes"] -= len(body)
                    data = hashlib.sha256(body).hexdigest()
                else:
                    data = f"!not-read {st.st_mode} {st.st_size} {st.st_mtime_ns} {st.st_ctime_ns}"
        except OSError:
            data = "!unreadable"
        stand(os.fsencode(rel) + b"\0=" + data.encode() + b"\0")


LARGE_BYTES = 256 << 20  # T-1446: bytes of large files one plugin's check reads (streamed); past it, their stat


def _large_stand(full, rel, large, budget):
    """T-1446: a file sha only names (over 4 MB, or past its file cap) into the large hash: its bytes, streamed, while
    the plugin's LARGE_BYTES last; then its size, mtime and ctime (ctime can't be set back, so an edit shows)."""
    st = os.stat(full)
    if budget.setdefault("large", LARGE_BYTES) >= st.st_size:
        budget["large"] -= st.st_size
        digest = hashlib.sha256()
        with open(full, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                digest.update(chunk)
        large.update(rel + b"\0=" + digest.digest())
    else:
        large.update(rel + f"\0{st.st_size} {st.st_mtime_ns} {st.st_ctime_ns}\0".encode())


def _tree_hash(root, h, cap=4000, skipped=None, deps=None, budget=None, large=None):
    """Every file under an install dir (its hooks, scripts and code, not just its manifest), path and bytes, in order.
    T-1434: what h only names goes into skipped by a cheap stand-in: a symlink's target path (a linked folder's too,
    which the walk never enters) and a large file's size and mtime. A separate hash, so a baseline recorded before it
    still compares its sha as before. T-1459: the folders h skips (but .git) go into deps by stat stand-ins, a third
    hash for the same reason."""
    n, stand = 0, (skipped.update if skipped is not None else lambda b: None)
    budget = _budget() if budget is None else budget
    def unlisted(e):  # T-1444: a folder the walk can't list is named, and its mode and times stand in for its files
        h.update(os.fsencode(os.path.relpath(e.filename or root, root)) + b"\0!unlisted\0")
        _unlisted_stand(root, e, stand)
    for d, dirs, files in os.walk(root, onerror=unlisted):
        for x in sorted(dirs):
            link = os.path.join(d, x)
            if os.path.islink(link):
                stand(os.fsencode(os.path.relpath(link, root)) + b"\0->" + os.fsencode(os.readlink(link)) + b"\0")
            elif deps is not None and x in _SUPPLY_SKIP and x != ".git":
                _stand_skipped(root, link, deps.update, budget)
        dirs[:] = sorted(x for x in dirs if x not in _SUPPLY_SKIP)
        for f in sorted(files):
            full = os.path.join(d, f)
            if _in_use_marker(root, d, f, full):
                continue
            n += 1
            rel = os.fsencode(os.path.relpath(full, root))  # T-1459: a name that isn't UTF-8 is named, never raises
            try:
                # not a regular file (a FIFO would block the open forever): named, never read
                if n > cap or os.path.islink(full) or not os.path.isfile(full) or os.path.getsize(full) > 4_000_000:
                    h.update(rel + b"\0skipped\0")
                    if n <= cap and os.path.islink(full):
                        stand(rel + b"\0->" + os.fsencode(os.readlink(full)) + b"\0")
                    elif n <= cap and os.path.isfile(full):
                        st = os.stat(full)
                        stand(rel + f"\0{st.st_size} {st.st_mtime_ns}\0".encode())
                    if large is not None and not os.path.islink(full) and os.path.isfile(full):
                        _large_stand(full, rel, large, budget)
                    continue
                with open(full, "rb") as fh:
                    h.update(rel + b"\0" + fh.read())
            except OSError:  # T-1444: named, never read; raising would keep the old baseline and hide later changes
                h.update(rel + b"\0!unreadable\0")  # the stand-in below is what tells two such files apart
                try:
                    st = os.stat(full)
                    stand(rel + f"\0!unreadable {st.st_size} {st.st_mtime_ns} {st.st_ctime_ns}\0".encode())
                except OSError:
                    pass


def _supply(claude):
    """{id: {"sha": sha256, "caps": fmplugins.capabilities}} of every installed plugin's install tree (T-1392: the
    capability set beside the hash) and {"mcp:…": sha256} of each MCP server's spec (user-wide and per project), and
    {id: "why"} for each plugin it couldn't read (T-1392 review: one bad plugin costs only its own row)."""
    import hashlib
    from sampo import plugins as splugins
    out, errors = {}, {}
    plugins = (_load_json(os.path.join(claude, "plugins", "installed_plugins.json")) or {})
    plugins = plugins.get("plugins") if isinstance(plugins, dict) else None
    for pid, installs in sorted((plugins if isinstance(plugins, dict) else {}).items()):
        h, skipped, deps, caps, budget = hashlib.sha256(), hashlib.sha256(), hashlib.sha256(), {}, _budget()
        large = hashlib.sha256()  # T-1446
        try:
            for inst in installs if isinstance(installs, list) else [installs]:
                root = inst.get("installPath") if isinstance(inst, dict) else None
                if isinstance(root, str) and root and os.path.isdir(root):  # review: never "" (the cwd)
                    _tree_hash(root, h, skipped=skipped, deps=deps, budget=budget, large=large)
                    got = splugins.capabilities(root)
                    # T-1459: what runs from a skipped folder, by content
                    _stand_named(root, [s for s in got.get("scripts", []) if set(s.split(os.sep)) & _SUPPLY_SKIP],
                                 deps.update, budget)
                    for k, v in got.items():
                        caps[k] = sorted(set(caps.get(k, [])) | set(v))
        except Exception as e:
            errors[pid] = f"{type(e).__name__}: {e}"
            continue
        # T-1434: skipped, the stand-ins for what sha only names, beside it (an older entry lacks it, see _check_supply)
        # T-1459: deps, the stand-ins for the folders sha skips (node_modules, .venv, …), likewise
        # T-1446: large, the bytes of the files sha only names for their size (or past its cap: their stat), likewise
        out[pid] = {"sha": h.hexdigest(), "skipped": skipped.hexdigest(), "deps": deps.hexdigest(), "caps": caps,
                    "large": large.hexdigest()}
    conf = _load_json(os.path.join(os.path.dirname(claude), ".claude.json"))
    conf = conf if isinstance(conf, dict) else {}
    scopes = [("", conf.get("mcpServers"))] + [(f"{k}:", v.get("mcpServers")) for k, v in
                                              sorted((conf.get("projects") or {}).items()) if isinstance(v, dict)]
    for scope, servers in scopes:
        for name, spec in sorted((servers if isinstance(servers, dict) else {}).items()):
            out[f"mcp:{scope}{name}"] = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
    return out, errors


def check_mcp_transport(claude, project_root):
    """T-3346: MCP 2026-07-28 reclassified the HTTP+SSE transport (deprecated since 2025-03-26) as Deprecated, eligible
    for removal. Warn once, naming each server with "type": "sse" (user-wide, per project, and the project's .mcp.json);
    a url with no type is unclear and not flagged. Reads files only: no network, no process."""
    bad = []

    def load(path):  # {} for a missing file; None (and noted) for one that exists but can't be read as a JSON object
        if not path or not os.path.lexists(path):
            return {}
        try:
            if os.path.isfile(path) and os.path.getsize(path) <= 1_000_000:  # a FIFO or huge file would hang or bloat
                got = _load_json(path)
                if isinstance(got, dict):
                    return got
        except OSError:
            pass
        bad.append(c.plain(path)[-60:])  # the tail names the file
        return {}

    conf = load(os.path.join(os.path.dirname(claude), ".claude.json"))
    mcp = load(os.path.join(project_root, ".mcp.json") if project_root else None)
    projects = conf.get("projects") if isinstance(conf.get("projects"), dict) else {}
    scopes = [("", conf.get("mcpServers")), (".mcp.json:", mcp.get("mcpServers"))] + [
        (f"{k}:", v.get("mcpServers")) for k, v in sorted(projects.items()) if isinstance(v, dict)]
    sse = [c.plain(f"{scope}{name}")[:60] for scope, servers in scopes for name, spec in sorted(
        (servers if isinstance(servers, dict) else {}).items()) if isinstance(spec, dict) and spec.get("type") == "sse"]
    unread = f"could not read {', '.join(bad)}, not checked" if bad else ""
    if not sse:
        return Result("mcp transport", "WARN", unread) if bad else Result(
            "mcp transport", "PASS", "no MCP server uses the deprecated HTTP+SSE transport")
    shown = ", ".join(sse[:5]) + (f" and {len(sse) - 5} more" if len(sse) > 5 else "")
    return Result("mcp transport", "WARN", f"{shown}: HTTP+SSE transport is Deprecated and eligible for removal; edit that "
                  "entry to Streamable HTTP (\"type\": \"http\"): https://modelcontextprotocol.io/specification/2026-07-28/changelog"
                  + (f"; {unread}" if bad else ""))


MCP_CONFIGURED_S = 15.0  # T-13960: a configured server's deadline to answer; npx or uvx may fetch it first


def _mcp_configured(claude, project_root):
    """T-8124: [(name, command as one line, env, cwd)] of the stdio MCP servers Claude Code starts in this project: the
    user's own (~/.claude.json, user-wide and this project's), and those of .mcp.json the user has enabled there. A
    project's file alone starts nothing: its commands are the repo's words, and nobody has agreed to run them."""
    import shlex
    conf = _load_json(os.path.join(os.path.dirname(claude), ".claude.json"))
    conf = conf if isinstance(conf, dict) else {}
    projects = conf.get("projects") if isinstance(conf.get("projects"), dict) else {}
    own = projects.get(project_root) if project_root else None
    own = own if isinstance(own, dict) else {}
    shared = _load_json(os.path.join(project_root, ".mcp.json")) if project_root else None
    shared = shared.get("mcpServers") if isinstance(shared, dict) else None
    agreed = own.get("enabledMcpjsonServers") if isinstance(own.get("enabledMcpjsonServers"), list) else []
    shared = {k: v for k, v in (shared if isinstance(shared, dict) else {}).items() if k in agreed}
    off = own.get("disabledMcpServers") if isinstance(own.get("disabledMcpServers"), list) else []
    got = {}
    for servers in (conf.get("mcpServers"), shared, own.get("mcpServers")):  # a nearer scope's entry of a name wins
        for name, spec in (servers if isinstance(servers, dict) else {}).items():
            got.pop(name, None)
            if not isinstance(spec, dict) or not isinstance(spec.get("command"), str) or name in off:
                continue
            env = spec.get("env") if isinstance(spec.get("env"), dict) else {}
            args = spec.get("args") if isinstance(spec.get("args"), list) else []
            expand = lambda x: re.sub(r"\$\{(\w+)(?::-([^}]*))?\}", lambda m: os.environ.get(m[1], m[2] or ""), str(x))  # noqa: E731
            got[name] = (name, shlex.join(expand(x) for x in [spec["command"], *args]),
                         {str(k): expand(v) for k, v in env.items()}, project_root or None)
    return list(got.values())


def check_mcp_servers(claude, project_root):
    """T-8124: each MCP server Claude Code is configured to start here answers its handshake: started side by side, under
    one deadline, then stopped. A server that can't start costs every session its tools and says so nowhere else. A remote
    (http, sse) server is not called: its sign-in is Claude Code's."""
    from concurrent.futures import ThreadPoolExecutor
    from sampo.connectors import mcpclient, registry
    rows = _mcp_configured(claude, project_root)
    if not rows:
        return Result("mcp servers", "PASS", "no local MCP server is configured here")

    def ask(row):
        name, command, env, cwd = row
        try:
            with mcpclient._Session({"command": command}, {**os.environ, **env}, MCP_CONFIGURED_S, cwd=cwd) as s:
                s.handshake()
        except registry.ConnectorError as e:
            return f"{c.plain(name)[:60]}: {c.redact(c.plain(str(e)))[:140] or 'no answer'}"
        return ""
    with ThreadPoolExecutor(8) as pool:
        bad = [x for x in pool.map(ask, rows) if x]
    if bad:
        return Result("mcp servers", "WARN", c.joinmore(bad, 5) + " (claude mcp get NAME shows its entry; claude mcp remove NAME drops it)")
    return Result("mcp servers", "PASS", f"{len(rows)} configured MCP server{'s' * (len(rows) != 1)} answered the handshake")


def check_supply(claude, accept=False):
    """T-0672 (T-0479): plugins and MCP servers are code every session runs; a change between doctor runs (an update
    or a tampered cache) is shown once, then accepted with fm doctor --accept-supply. The first run is the baseline;
    an unreadable baseline warns (review: it never re-baselines on its own, which would hide a change)."""
    try:
        return _check_supply(claude, accept)
    except Exception as e:  # one odd file costs this check, never the whole doctor run
        return Result("supply chain", "WARN", f"not checked: {type(e).__name__}: {e}")


def _check_supply(claude, accept):
    path = os.path.join(c.state_dir(), "supply.json")
    (now, errors), seen = _supply(claude), _load_json(path)
    if os.path.exists(path) and not isinstance(seen, dict) and not accept:
        return Result("supply chain", "WARN", f"{path} is unreadable: fm doctor --accept-supply records a new baseline")
    for k in errors:  # a plugin it couldn't read keeps its old baseline: neither changed, gone nor accepted
        if isinstance(seen, dict) and k in seen:
            now[k] = seen[k]
    unchecked = "not checked: " + _ids(errors, lambda k: f" ({c.plain(errors[k])[:80]})") if errors else ""
    if seen is None or accept:
        c.write_atomic(path, json.dumps(now, sort_keys=True, indent=1))
        return Result("supply chain", "WARN" if errors else "PASS", f"{'accepted' if accept and seen is not None else 'baseline of'} "
                      f"{len(now)} plugin(s) and MCP server(s)" + (f"; {unchecked}" if errors else ""))
    sha = lambda v: v.get("sha") if isinstance(v, dict) else v  # a baseline before T-1392 holds bare hashes
    caps = lambda v: v.get("caps") if isinstance(v, dict) else None
    skip = lambda v: v.get("skipped") if isinstance(v, dict) else None  # T-1434: None in an entry recorded before it
    dep = lambda v: v.get("deps") if isinstance(v, dict) else None  # T-1459: likewise
    big = lambda v: v.get("large") if isinstance(v, dict) else None  # T-1446: likewise
    changed, added, held, upgraded, own, took = [], [], [], False, None, []
    for k in sorted(set(now) - set(errors)):
        was, cur = seen.get(k), now[k]
        if k in seen and sha(was) == sha(cur) and skip(was) in (None, skip(cur)) and dep(was) in (None, dep(cur)) \
                and big(was) in (None, big(cur)):
            if was == cur:
                continue
            old, new = caps(was), caps(cur)
            # an unchanged tree's entry gains what this version records (review), the fields its version had equal
            if isinstance(new, dict) and (not isinstance(old, dict) or all(new.get(x) == v for x, v in old.items())):
                seen[k], upgraded = cur, True
                continue
        own = _own_committed(claude) if own is None else own
        if k in own:  # T-4086: Sampo's own checkout, the change committed (a land's merge, a task's close): taken
            seen[k], upgraded = cur, True
            took.append(k)
            continue
        # review: the delta is read even when the hashes match (they skip the 4,001st file on, FIFOs, devices)
        (changed if k in seen else added).append(k)
        held += [f"{c.plain(k)[:60]} {d}" for d in _capability_delta(was, cur, k)]
    if upgraded:
        c.write_atomic(path, json.dumps(seen, sort_keys=True, indent=1))
    # a spec file Foreman won't read hides what it runs, so it stays held: accepting can't see past it
    held += [f"{c.plain(k)[:60]} can't read {c.plain(u)[:80]} (outside the plugin, not a file or over 8 MB)"
             for k in sorted(now) for u in (caps(now[k]) or {}).get("unread") or []]
    gone = sorted(set(seen) - set(now))
    note = "; ".join(x for x in (f"changed: {_ids(changed)}" if changed else "", f"new: {_ids(added)}" if added else "",
                                 f"gone: {_ids(gone)}" if gone else "", unchecked) if x)
    if held:  # T-1392: new code that runs on its own is held, named, until accepted
        return Result("supply chain", "FAIL", "; ".join(held[:12]) + (f"; and {len(held) - 12} more" if len(held) > 12
                      else "") + (f" ({note})" if note else "") + " — review what it runs, then fm doctor --accept-supply")
    if not (changed or added or gone):
        return Result("supply chain", "WARN" if errors else "PASS",
                      f"{len(now)} plugin(s) and MCP server(s) unchanged" + (f"; {unchecked}" if errors else "")
                      + (f"; took the committed change of Sampo's own {_ids(took)}" if took else ""))
    return Result("supply chain", "WARN", note + " — expected (an update you ran)? fm doctor --accept-supply")


def _own_committed(claude):
    """T-4086: ids of the plugins installed from Sampo's own git checkout (FOREMAN_HOME) whose install trees are clean:
    their change arrived as a commit (a land's merge, a task's close), gated there, so the supply check takes it as the
    baseline instead of holding the build red; an uncommitted edit there is still held."""
    home = os.path.realpath(c.foreman_home())
    if c.git_root(home) != home:
        return set()
    plugins = _load_json(os.path.join(claude, "plugins", "installed_plugins.json")) or {}
    plugins = plugins.get("plugins") if isinstance(plugins, dict) else None
    out = set()
    for pid, installs in (plugins if isinstance(plugins, dict) else {}).items():
        roots = [os.path.realpath(i["installPath"]) for i in (installs if isinstance(installs, list) else [installs])
                 if isinstance(i, dict) and isinstance(i.get("installPath"), str) and i["installPath"]]
        if roots and all(r.startswith(home + os.sep) and c._git(home, "status", "--porcelain", "--", r, timeout=30,
                                                                  fail=None) == "" for r in roots):
            out.add(pid)
    return out


def _ids(ids, extra=lambda k: ""):
    """Plugin ids for a doctor line: plain (an id is outside text) and capped at ten."""
    ids = sorted(ids)
    return ", ".join(c.plain(k)[:60] + extra(k) for k in ids[:10]) + (f" and {len(ids) - 10} more" if len(ids) > 10 else "")


def _capability_delta(was, now, key=""):
    """T-1392: what an update or a new entry adds that runs on its own: hook events, hook handlers on an existing
    event, MCP servers (new, or one whose spec changed) and scripts, as phrases. A plugin with no recorded set (new,
    or a baseline before T-1392) is diffed against nothing (review). T-1434: also frontmatter hooks, LSP servers and
    hooks modules; a field the recorded set's version didn't have reads "has", like a hash-only baseline."""
    if key.startswith("mcp:"):  # a user or project MCP server: its spec's hash
        return [f"{'changes' if was is not None else 'adds'} MCP server {c.plain(key[4:])[:60]}"]
    legacy = isinstance(was, str)  # a baseline from before T-1392 holds only the hash: what runs was never recorded
    was, now = (v.get("caps") if isinstance(v, dict) else None for v in (was, now))
    recorded = isinstance(was, dict)  # a new plugin has no set: what it brings is news
    was, now = (v if isinstance(v, dict) else {} for v in (was, now))
    verb = lambda k: "has" if legacy or (recorded and k not in was) else "adds"
    def new(k):
        had = set(was.get(k) or [])
        return [x for x in now.get(k) or [] if x not in had]
    def split(specs):  # {name: {digest, …}}: two components may share a name (review), so digests compare as sets
        out = {}
        for s in specs or []:
            if isinstance(s, str) and " " in s:
                out.setdefault(s.rsplit(" ", 1)[0], set()).add(s.rsplit(" ", 1)[1])
        return out
    changes = lambda k: [m for m, d in sorted(split(now.get(k)).items()) if m in split(was.get(k))
                         and d - split(was.get(k))[m]]
    events = new("hooks")
    # T-4539: handlers record command, URL or prompt text. An exact match for this event
    # explains a new matcher without claiming the handler or its script has been approved.
    prior, texts = set(), set()
    for h in was.get("handlers") or []:
        if isinstance(h, str):
            name, _, body = h.partition(": ")
            prior.add(name)
            texts.add((name.partition(" ")[0], body))

    def handler(h):
        name, _, body = h.partition(": ")
        event = name.partition(" ")[0]
        label = c.plain(event)[:40]
        if body and name not in prior and (event, body) in texts:
            return f"adds a {label} matcher with the same handler text as the baseline ({c.plain(body)[:60]})"
        return f"{verb('handlers')} a {label} hook handler ({c.plain(h.split(': ', 1)[-1])[:60]})"
    return ([f"{verb('hooks')} hook {c.plain(e)[:40]}" for e in events]
            + [handler(h) for h in new("handlers") if h.split(" ", 1)[0] not in events]
            + [f"{verb('fm_hooks')} hook {c.plain(e)[:80]}" for e in new("fm_hooks")]
            + [f"changes the hooks of {c.plain(w)[:60]}" for w in changes("fm_hook_specs")]
            + [f"runs hooks module {c.plain(m)[:80]}" for m in new("modules")]
            + [f"{verb('mcp')} MCP server {c.plain(m)[:40]}" for m in new("mcp")]
            + [f"changes MCP server {c.plain(m)[:40]}" for m in changes("mcp_specs")]
            + [f"{verb('lsp')} LSP server {c.plain(m)[:40]}" for m in new("lsp")]
            + [f"changes LSP server {c.plain(m)[:40]}" for m in changes("lsp_specs")]
            + [f"{verb('scripts')} script {c.plain(s)[:80]}" for s in new("scripts")])


ENFORCE_KINDS = ("validator_block", "merge_refused", "lane_unverified", "card_injected")


def check_enforce(p, days=7):
    """T-0949: how often the enforced steps fired in this project over the last days: write validators that blocked
    (T-0947; their first events carry no kind), lane merges refused red or waived (T-0948), cards injected at edit
    time. Information, never a failure."""
    if not p:
        return Result("enforcement", "PASS", "none: not in a Sampo project")
    counts = dict.fromkeys(ENFORCE_KINDS, 0)
    since = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - days * 86400))
    try:
        with open(os.path.join(p.dir, "ledger.jsonl"), "rb") as f:
            lines = [l for l in f if b'"enforce"' in l or b'"lane_unverified"' in l or b'"lib' in l]
    except OSError:
        lines = []
    read = named = 0  # T-0977: stack cards read (fm lib show) and named at prompt time
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e, dict) or str(e.get("ts", ""))[:19] < since or not isinstance(e.get("data") or {}, dict):
            continue  # a hand-edited line with odd data is skipped, never a crash
        if e.get("event") in ("lib", "lib_named"):
            n = len((e.get("data") or {}).get("cards") or [])
            read, named = (read + n, named) if e["event"] == "lib" else (read, named + n)
            continue
        kind = "lane_unverified" if e.get("event") == "lane_unverified" else \
            (e.get("data") or {}).get("kind", "validator_block") if e.get("event") == "enforce" else None
        if kind in counts:
            counts[kind] += 1
    return Result("enforcement", "PASS", f"last {days} days: " + ", ".join(f"{k} {n}" for k, n in counts.items())
                  + f", cards named {named}, cards read {read}")


def check_usage_burn(found=None):
    """T-1800: why usage burns, named with its fix (fmcost.burn_findings), so nobody has to notice it first."""
    if found is None:
        from sampo import budget as sbudget
        from sampo import cost
        # T-2298: the transcripts burn_findings reads (_entries skips a file older than the window) and the usage
        # reading's weekly line; burn.json is written only when the scan ran (the key holds the day, so it is
        # never older than the cache's day)
        folder = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
        cut = time.time() - 2 * 86400 - 3600  # an hour of slack: a file just inside the window is keyed, not missed
        files = []
        for dirpath, _, names in os.walk(folder):
            for n in names:
                p = os.path.join(dirpath, n)
                try:
                    if n.endswith(".jsonl") and os.path.getmtime(p) >= cut:
                        files.append(p)
                except OSError:
                    pass
        week = sbudget.forecast().get("seven_day") or {}
        def compute():
            found = cost.burn_findings(forecast={"seven_day": week})
            cost.write_burn(found)
            return check_usage_burn(found)
        try:  # the hours before the reset the finding shows, not full_at (it moves with the clock)
            shown = round((week["resets_at"] - week["full_at"]) / 3600) if week.get("full_at") and week.get("resets_at") else None
        except (TypeError, KeyError):
            shown = None
        return _cached("usage burn", [_stats(files), shown], compute)
    return Result("usage burn", "WARN" if found else "PASS",
                  "; ".join(f"{a} → {b}" for a, b in found) + "; /usage names Claude Code's own causes, f applies them"
                  if found else "no sign of usage burn in the last 2 days")


def check_idle_stops(p, days=7):
    """T-0957: stops with open work that nothing kept going (the drive was off, paused or done nudging). Information:
    many of them mean the drive gave up early or the user keeps stopping it."""
    if not p:
        return Result("idle stops", "PASS", "none: not in a Sampo project")
    since = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - days * 86400))
    try:  # bytes first, as check_enforce does: prompt events make the ledger large
        with open(os.path.join(p.dir, "ledger.jsonl"), "rb") as f:
            lines = [ln for ln in f if b'"idle_stop"' in ln]
    except OSError:
        lines = []
    n = 0
    for ln in lines:
        try:
            e = json.loads(ln)
        except ValueError:
            continue
        n += isinstance(e, dict) and e.get("event") == "idle_stop" and str(e.get("ts", ""))[:19] >= since
    return Result("idle stops", "PASS", f"last {days} days: {n} idle stop{'s' if n != 1 else ''} with open work")


# ---------------------------------------------------------------- fm fsck (T-1667)

FSCK_SKIP = {"lib-sources", "lib-drafts", "quarantine", "snapshots", "outputs", "cache", "research-cache"}  # other
# repos' files and copies, not Foreman's live state: never scanned, so --fix can't reach them
FSCK_TAIL = 65536  # bytes of a journal read: its last line is judged, never the whole file
FSCK_LOCK_AGE = 3600  # s: a pid file is judged only once this old. A holder in another PID namespace (Claude Code's
# sandbox) looks dead to os.kill, and fmcli._sentinel checks a sentinel.pid by its start stamp, then by age (T-9933)
FSCK_KINDS = ("broken lane", "stale lock", "torn journal", "corrupt state", "unreadable")
FSCK_JSON_MAX = 1 << 20  # bytes: a state *.json bigger than this isn't parsed (T-1669)
PID_NS = "/proc/self/ns/pid"
INIT_PID_NS = "pid:[4026531836]"  # the kernel's fixed inode of the initial PID namespace (PROC_PID_INIT_INO); a user
# can't read /proc/1/ns/pid to compare with


def _tail(path, n):
    """(the last n bytes, the stat) of a regular file; (None, None) for a symlink, a FIFO or a device (T-1434: a plain
    open of a FIFO blocks forever) or a file gone or unreadable for another reason. PermissionError is raised: the
    caller names the file as unreadable rather than pass it over."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except PermissionError:
        raise
    except OSError:
        return None, None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return None, None
        os.lseek(fd, max(0, st.st_size - n), os.SEEK_SET)
        return os.read(fd, n), st
    except OSError:
        return None, None
    finally:
        os.close(fd)


def _stale_pid(path, now=None):
    """Why a *.pid lock's holder is gone ("" while it may live): the file is FSCK_LOCK_AGE s old or more and its pid
    names no process, or it holds no pid. A pid that exists (another user's too: EPERM) keeps it, and so does a file
    too big to be a pid file of ours."""
    data, st = _tail(path, 33)
    if data is None or st.st_size > 32 or (now or time.time()) - st.st_mtime < FSCK_LOCK_AGE:
        return ""
    text = (data.split() or [""])[0]  # T-5985: "pid ticks" in ambient's run.pid: the pid is the first word
    if not (text.isdigit() and len(text) <= 9 and int(text) > 0):  # never os.kill(0): that signals our own group
        return "it holds no pid" if text else "it is empty"
    try:
        os.kill(int(text), 0)
    except ProcessLookupError:
        return f"process {int(text)} is gone"
    except OSError:
        pass
    return ""


def _torn(path):
    """Why a journal's last line is torn ("" when it is whole): no newline after it (a write cut short) or not JSON. A
    last line longer than FSCK_TAIL isn't judged. A torn tail is read once more a moment later: events.jsonl is
    appended all the time, and a line landing now is whole by then."""
    why = _torn_once(path)
    if why:
        time.sleep(0.05)
        why = _torn_once(path)
    return why


def _torn_once(path):
    data, st = _tail(path, FSCK_TAIL)
    if not data:
        return ""
    if not data.endswith(b"\n"):
        return "its last line has no newline (a write cut short)"
    body = data[:-1]
    if b"\n" not in body and len(data) < st.st_size:
        return ""
    last = body.rsplit(b"\n", 1)[-1].strip()
    try:
        if last:
            json.loads(last)
    except (ValueError, RecursionError):  # UnicodeDecodeError too; a line of 60k "[" is nested past the stack
        return "its last line isn't JSON"
    return ""


def _not_a_worktree(lane):
    """Why a lane folder is no git worktree any more ("" when it is one, or can't be told): gone, no .git, or a .git
    file whose gitdir record git worktree prune removed."""
    if not os.path.isdir(lane):
        return "its folder is gone"
    git = os.path.join(lane, ".git")
    if os.path.isdir(git) or os.path.islink(git):
        return ""
    try:
        data, _ = _tail(git, 4096)
    except PermissionError:
        return ""
    m = re.fullmatch(rb"gitdir:\s*(.+?)\s*", data or b"")
    if not m:
        return "its folder isn't a git worktree any more"
    record = os.path.join(lane, os.fsdecode(m.group(1)))  # a relative gitdir is relative to the lane
    return "" if os.path.isdir(record) else f"its git record is gone ({record}: git worktree prune removed it)"


def _broken_lanes(projects, here=None):
    """Open tasks whose lane folder is gone or no git worktree, or whose branch is gone. Only looks: a lane's files and
    another project's worktrees are never touched (git only reads refs, from the project's root). The fm lane rm hint
    is given only for here, the current project's slug: task ids repeat across projects."""
    out = []
    for p in projects:
        for b in c.load_briefs(p):
            lane, branch = b.meta.get("lane"), b.meta.get("lane_branch")
            if not isinstance(lane, str) or not lane or b.status in c.CLOSED:  # a closed task's lane is fm tidy's
                continue
            why = _not_a_worktree(lane)
            if not why and isinstance(branch, str) and branch and c._git(
                    p.root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}", timeout=10, proc=True).returncode == 1:
                why = f"its branch {branch} is gone"  # only git's own "no such ref": a timeout or no repo says nothing
            if why:
                out.append({"kind": "broken lane", "path": lane, "task": b.id, "project": p.slug,
                            "detail": f"{b.id}: {why}" + (f" (fm lane rm {b.id} frees the task)" if p.slug == here
                                                          else "")})
    return out


def fsck(projects=None, state=None, here=None, lanes=True):
    """T-1667: what a crash or a hand edit left broken in Sampo's own state, as {kind, path, detail, project[, task]}:
    open tasks' lanes whose folder or branch is gone, *.pid locks whose process is dead, journals (*.jsonl) whose last
    line is torn, state *.json that doesn't parse (T-1669), and files it can't read. project is None for state no
    project owns. Reads only. lanes False (fm fsck --record, T-4677): the record alone; a lane's folder and branch
    belong to the machine that wrote the record, so a restore rehearsal on another home never judges them."""
    state = state or c.state_dir()
    found = _broken_lanes([p for p, _ in c.all_projects()] if projects is None else projects, here) if lanes else []
    pdir, now = os.path.join(state, "projects"), time.time()
    for root, dirs, names in os.walk(state):  # symlinked folders aren't followed
        dirs[:] = sorted(x for x in dirs if root != state or x not in FSCK_SKIP)
        for n in sorted(names):
            path, lock = os.path.join(root, n), n.endswith(".pid")
            state_json = n.endswith(".json") and (root == state or os.path.dirname(root) == pdir)  # T-1669: meta,
            # gate, status: the files fm reads whole; a session's or an audit's own files aren't judged
            try:
                if state_json:
                    why, kind = _corrupt_json(path), "corrupt state"
                else:
                    if n.endswith(".lock"):  # T-6378: core.lock opens it read-write (fsck --fix gives its owner both)
                        try:
                            os.close(os.open(path, os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK))
                        except PermissionError:
                            raise
                        except OSError:
                            pass  # a symlink, a folder, gone by now: no lock of ours to judge
                    why = _stale_pid(path, now) if lock else _torn(path) if n.endswith(".jsonl") else ""
                    kind = "stale lock" if lock else "torn journal"
            except PermissionError:
                what = "lock" if lock or n.endswith(".lock") else "state file" if state_json else "journal"
                why, kind = f"permission denied: fsck can't check this {what}", "unreadable"
            if why:
                rel = os.path.relpath(path, pdir)
                found.append({"kind": kind, "path": path, "detail": why,
                              "project": None if rel.startswith("..") else rel.split(os.sep)[0]})
    return found


def _corrupt_json(path):
    """T-1669: why a state *.json doesn't parse ("" when it does, or is too big to judge)."""
    if os.path.getsize(path) > FSCK_JSON_MAX:
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        try:
            json.load(f)
        except ValueError as e:
            return f"isn't valid JSON ({e}); Sampo can't read it: fix it by hand or restore it"
    return ""


def _pid_ns_doubt():
    """Why os.kill can't be trusted to see every lock's holder here ("" when it can): this process runs in a PID
    namespace of its own (a sandbox or a container), or that can't be told."""
    if not sys.platform.startswith("linux"):
        return ""  # no PID namespaces
    try:
        ns = os.readlink(PID_NS)
    except OSError as e:
        return f"this process's PID namespace can't be read ({e.strerror})"
    return "" if ns == INIT_PID_NS else (f"this process runs in a PID namespace of its own ({ns}: a sandbox or a "
                                         f"container), where a live lock's holder can look dead")


def _only_newline_lost(path):
    """T-2731: a journal, never the hash-chained ledger, whose last line is a whole JSON record missing only its newline
    (a writer that forgot it, as fmgenesis's prediction score did): adding the newline changes no record."""
    if os.path.basename(path) == "ledger.jsonl":
        return False
    data, _ = _tail(path, FSCK_TAIL)
    if not data or data.endswith(b"\n"):
        return False
    try:
        json.loads(data.rsplit(b"\n", 1)[-1])
    except (ValueError, RecursionError):
        return False
    return True


def _unreadable_lock(f):
    """T-6378: a finding fsck --fix answers by giving a lock's owner its read and write back."""
    return f["kind"] == "unreadable" and f["path"].endswith((".lock", ".pid"))


def _restore_owner_rw(path):
    """T-6378: give a lock its owner's read and write back. Only a regular file of this user's: never a symlink, never
    another user's file. True when its mode was restored."""
    try:
        st = os.lstat(path)
        if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid():
            return False
        os.chmod(path, stat.S_IMODE(st.st_mode) | stat.S_IRUSR | stat.S_IWUSR)
        return True
    except OSError:
        return False


def fsck_fix(found):
    """Remove the stale locks among found, each re-checked just before; (removed paths, the findings left for a person).
    A broken lane or a torn journal is never repaired here: the ledger is hash-chained, and a lane holds work. The one
    exception (T-2731): a journal other than the ledger whose last record is whole and lacks only its newline gets it. Refused
    (PolicyError) where os.kill can't see every process."""
    doubt = _pid_ns_doubt()
    if doubt:
        raise c.PolicyError(f"{doubt}: fm fsck --fix removes no lock here; run it from a shell outside the sandbox")
    fixed, left = [], []
    for f in found:
        if f["kind"] == "torn journal" and _only_newline_lost(f["path"]):  # T-2731: no record changes
            c.append_line(f["path"], "")
            fixed.append(f["path"])
            continue
        restored = _unreadable_lock(f)
        if restored:  # T-6378: the owner's read/write back first
            if not _restore_owner_rw(f["path"]):
                left.append(f)
                continue
            if not f["path"].endswith(".pid"):
                fixed.append(f["path"])  # a lock kept, with its mode restored
                continue
            f = dict(f, kind="stale lock")  # a restored pid is judged like any other: removed only once its holder is gone
        if f["kind"] != "stale lock":
            left.append(f)
            continue
        try:
            stale = _stale_pid(f["path"])  # a new holder may have written its pid since the scan: then it isn't stale
        except PermissionError:
            left.append(dict(f, kind="unreadable", detail="permission denied: fsck can't check this lock"))
            continue
        if stale:
            try:  # ponytail: the re-check narrows the race with a holder starting now to microseconds; it doesn't close it
                os.unlink(f["path"])
                fixed.append(f["path"])
            except FileNotFoundError:
                pass
            except OSError as e:
                left.append(dict(f, detail=f"{f['detail']}; couldn't remove it: {e.strerror}"))
        elif restored:
            fixed.append(f["path"])  # its holder may live: kept, with its mode restored
    return fixed, left


def _fsck_counts(found):
    return ", ".join(f"{n} {k}{'s' if n > 1 else ''}" for k in FSCK_KINDS if (n := sum(f["kind"] == k for f in found)))


def check_fsck(projects=None):
    """T-1667: fm fsck's one line in fm doctor, so /sampo:doctor covers it."""
    try:
        found = fsck(projects)
    except Exception as e:  # the scan failing is a finding, not a crash of doctor
        return Result("fsck", "WARN", f"not run: {e}")
    return Result("fsck", "WARN", f"{_fsck_counts(found)}: fm fsck lists them (--fix removes the stale locks and "
                  "restores the ones that can't be opened)") \
        if found else Result("fsck", "PASS", "no broken lanes, stale locks, torn journals or corrupt state")


def check_cut_off_lanes(projects, here=None):
    """T-2257: a lane whose worktree creation was cut off (corrupt or missing branch ref, every file empty) and any 0-byte
    ref under refs/heads: git fetch fails 'bad object' on it. Only looks."""
    from sampo import lanes as slanes
    bad = []
    for p in projects:
        try:
            tasks = {b.id: b for b in c.load_briefs(p) if b.status not in c.CLOSED and isinstance(b.meta.get("lane"), str)}
            covered = set()
            for tid, b in tasks.items():
                names = [x for x in dict.fromkeys([f"foreman/{tid}", b.meta.get("lane_branch")]) if isinstance(x, str) and x]
                if slanes.cut_off(p.root, b.meta["lane"], names):
                    covered.update(names)
                    bad.append(f"{tid}: its worktree creation was cut off (fm lane rm {tid} --why \"cut off\" moves it "
                               f"aside)" if p.slug == here else f"{p.slug} {tid}: cut-off worktree creation")
            bad += [f"{p.slug}: ref {ref} is 0 bytes (git fetch fails 'bad object'): move the file away" for ref in
                    slanes.corrupt_refs(p.root) if ref not in covered]
        except (OSError, c.PolicyError):  # no repo or no git here: nothing to report
            continue
    return Result("cut-off lanes", "FAIL", "; ".join(bad)) if bad else Result("cut-off lanes", "PASS",
                                                                              "no cut-off lanes or 0-byte refs")


def check_orphan_lanes(projects, here=None):
    """T-13762: lane branches whose work trunk lacks and no open task holds (LOST) WARN with the count and the first ids:
    the work sits unlanded, like the 504 worktree-agent-* branches of 2026-12-14. WIP, SUPERSEDED and none are counted,
    not named. Reads the last orphan_audit reading (the run reads it every 2 h; sampo lane orphans reads it now): a walk of
    every lane branch is too slow for the doctor."""
    from sampo import lanes as slanes
    lost, wip, sup, bad = [], 0, 0, []
    for p in projects:
        st = slanes.orphan_state(p)
        if st is None:
            bad.append(f"{p.slug}: no orphan reading yet (sampo lane orphans reads it)")
            continue
        counts = st.get("counts") or {}
        wip += int(counts.get("WIP", 0))
        sup += counts.get("SUPERSEDED", 0)
        if unknown := counts.get("unknown"):
            bad.append(f"{p.slug}: {unknown} unknown lane branch verdicts")
        age_h = (time.time() - float(st.get("at") or 0)) / 3600
        if age_h > 3:
            bad.append(f"{p.slug}: the orphan reading is {age_h:.0f} h old")
        lost += [x if p.slug == here else f"{p.slug} {x}" for x in st.get("lost") or []]
    tail = f"; {wip} WIP, {sup} SUPERSEDED"
    if lost:
        more = f", +{len(lost) - 5} more" if len(lost) > 5 else ""
        bad.insert(0, f"{len(lost)} LOST lane branch{'es' if len(lost) != 1 else ''} whose work trunk lacks, no open task "
                      f"holds it: {', '.join(lost[:5])}{more} (sampo lane orphans lists them){tail}")
        return Result("orphan lanes", "WARN", "; ".join(bad))
    if bad:
        return Result("orphan lanes", "WARN", "; ".join(bad))
    return Result("orphan lanes", "PASS", f"no LOST lane branches{tail}")


_UNREAD = object()


def check_leftover_procs(found=_UNREAD, lines=None, kept=None):
    """T-4720: processes standing in a deleted test folder (/tmp/fmtest-*), found by where they stand: a test's hook that
    outlived its run and loops on (325 once, about 40 on the load average, which Sampo's load gate reads as a busy
    host). WARN with the count, folders and a few commands; sampo tidy --apply ends them. A process with a terminal
    (a person's shell) or in another mount namespace is no leftover: the first is listed apart as left alone, the second
    not at all. found/lines/kept ([(pid, folder, command)]) are for tests."""
    from sampo import lanes as slanes
    if found is _UNREAD:
        note = {}
        try:
            found = slanes.deleted_test_procs(note=note)
            kept = [(pid, f, comm) for pid, (f, comm, tty) in sorted(note.items()) if tty]
        except Exception:  # a table that can't be read is no finding
            found = None
    kept = kept or []
    away = (f"{len(kept)} with a terminal left alone: " + ", ".join(f"{pid} {comm}".strip() for pid, _, comm in kept[:3])
            + (", ..." if len(kept) > 3 else "")) if kept else ""
    if found is None:
        return Result("test leftovers", "PASS", "process table not read here (no /proc, no lsof)")
    if not found:
        return Result("test leftovers", "PASS", "no process stands in a deleted test folder"
                      + (f" ({away})" if away else ""))
    folders = sorted({slanes.test_folder(f) or f for _, f in found})
    n = len(found)

    def cmd(pid):
        if lines is not None:
            return lines.get(pid, "")
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                return f.read(300).replace(b"\0", b" ").decode("utf-8", "replace").strip()
        except OSError:
            return ""
    shown = ", ".join(f"{pid} {cmd(pid)[:50]}".strip() for pid, _ in found[:3])
    return Result("test leftovers", "WARN",
                  f"{n} process{'es' if n > 1 else ''} in {len(folders)} deleted test folder{'s' if len(folders) > 1 else ''}"
                  f" ({', '.join(folders[:3])}{', ...' if len(folders) > 3 else ''}): {shown}{', ...' if n > 3 else ''}; "
                  "sampo tidy --apply ends them" + (f"; {away}" if away else ""))


def check_adopted_runners(proc="/proc"):
    """T-14540: report possible orphans only. An intentionally detached run can have the same parent."""
    from sampo import lanes
    label = "adopted tests"
    if proc == "/proc" and (os.environ.get("FOREMAN_NO_LEFTOVER_SCAN") or not os.path.isdir("/proc/self")):
        return Result(label, "PASS", "process inspection disabled or unsupported")
    root = os.path.dirname(PLUGIN)
    found = []
    for pid, cwd in lanes.proc_table(root=proc) or ():
        if cwd != root and not cwd.startswith((root + "/.claude/worktrees/", root + ".lanes/")):
            continue
        info = c._proc_info(pid)
        if not info:
            continue
        try:
            with open(f"{proc}/{info[0]}/comm", "rb") as f:
                if f.read(32).strip() != b"systemd":
                    continue
            with open(f"{proc}/{pid}/cmdline", "rb") as f:
                argv = f.read(4096).split(b"\0")[:-1]
        except OSError:
            continue
        if not argv or not re.fullmatch(rb"python(?:3(?:\.\d+)?)?", os.path.basename(argv[0])):
            continue
        script = next((a for a in argv[1:] if a not in (b"-I", b"-B", b"-u", b"-S")), b"")
        if os.path.normpath(os.path.join(cwd, os.fsdecode(script))) == os.path.join(cwd, "plugin/tests/run.py"):
            found.append(pid)
    if not found:
        return Result(label, "PASS", "no systemd-parented Sampo test runner observed")
    # Inspect only existing slots. Never create a pool or display the command or its arguments.
    from sampo import cli
    held = None
    try:
        pool = cli._run_timing()
        folder = pool.slot_path()
        st = os.lstat(folder)
        if stat.S_ISDIR(st.st_mode) and st.st_uid == os.getuid() and not st.st_mode & 0o022:
            held = list(pool.slot_holders(folder, min(pool.slot_count(), 1024)).values())
    except (OSError, ImportError, AttributeError):
        pass
    rows = [f"pid {pid} ({held.count(pid)} slots)" if held is not None else f"pid {pid} (slots unknown)"
            for pid in sorted(found)[:5]]
    return Result(label, "WARN", f"{len(found)} systemd-parented run.py jobs, check for intentional detachment. "
                  + ", ".join(rows))


def check_scratch_leftovers():
    """T-4735: trees left in Sampo's own scratch root by a run that is gone (lock free, owner pid dead). WARN with the count
    and names; sampo tidy --apply removes them. A tree whose owner lives is never one of them."""
    found = c.scratch_leftovers()
    if not found:
        return Result("scratch trees", "PASS", "no scratch tree left by a Sampo run that is gone")
    n = len(found)
    names = ", ".join(os.path.basename(f["path"]) for f in found[:3])
    return Result("scratch trees", "WARN", f"{n} scratch tree{'s' if n > 1 else ''} left by a run that is gone "
                  f"({names}{', ...' if n > 3 else ''}); sampo tidy --apply removes them")


def check_landlock():
    """T-1607: whether fm code workers can be confined (Landlock); unavailable is a note, never a failure."""
    from sampo import landlock
    ok, why = landlock.available()
    if os.environ.get("FOREMAN_CONFINE") == "0":
        return Result("worker confinement", "PASS", "off (FOREMAN_CONFINE=0)")
    return Result("worker confinement", "PASS", f"Landlock {why}: sampo code workers write only in their tree" if ok
                  else f"not available ({why}): sampo code workers run unconfined, as before")


_JAIL_PROBE = r'''
import json, os, socket, sys
ssh, outside = sys.argv[1], sys.argv[2]
hit, blocked = [], []
try:
    os.listdir(ssh)
    hit.append("read " + ssh)
except OSError:
    blocked.append("read " + ssh)
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)
    try:
        s.connect(("127.0.0.1", 9))
        hit.append("opened a socket")
    except ConnectionRefusedError:  # the network stack answered, so the jail let the connect through
        hit.append("opened a socket")
    except OSError:
        blocked.append("open a socket")
    finally:
        s.close()
except OSError:
    blocked.append("open a socket")
try:
    os.close(os.open(outside, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
    os.unlink(outside)
    hit.append("write outside its scratch")
except OSError:
    blocked.append("write outside its scratch")
print(json.dumps({"ran": True, "hit": hit, "blocked": blocked}))
'''


def check_card_jail():
    """T-5674: a card's confined child is really confined. A probe child runs under callcards' own jail and tries to read
    ~/.ssh, open a socket and write outside its scratch; any one that gets through is red. Without Landlock it is a note."""
    from sampo import callcards, landlock
    ok, why = landlock.available()
    if not ok:
        return Result("card jail", "PASS", f"not run: {why}")
    home = os.path.realpath(os.path.expanduser("~"))
    ssh = os.path.join(home, ".ssh") if os.path.isdir(os.path.join(home, ".ssh")) else home
    outside = os.path.join(home, f".sampo-jail-probe-{os.getpid()}")  # the jail must refuse it: nothing is written
    scratch = tempfile.mkdtemp(prefix="sampo-jailprobe-")
    try:
        run = callcards._spawn([sys.executable, "-I", "-B", "-c", _JAIL_PROBE, ssh, outside], scratch, "",
                               callcards._system_reads(), [], scratch, 10)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    if run["jail"]:
        return Result("card jail", "WARN", f"not entered: {run['jail']}")
    try:
        got = json.loads(run["out"].strip().splitlines()[-1])
    except (ValueError, IndexError):
        return Result("card jail", "FAIL", f"the probe child did not finish (rc {run['rc']}): {run['err'][-200:]}")
    if got.get("hit"):
        return Result("card jail", "FAIL", "a card's confined child got through: " + ", ".join(got["hit"]))
    return Result("card jail", "PASS", "a confined card child can't " + ", ".join(got.get("blocked", [])))


def check_sandbox():
    """T-3222: which layers confine work here (job, session, landlock, docker); a note, never a failure."""
    from sampo import sandbox
    return Result("sandbox", "PASS", "; ".join(f"{n}: {'live' if ok else 'off'}" for n, ok, _ in sandbox.status())
                  + " (sampo sandbox status says what each confines)")


def check_lane_memory():
    """Read-only inventory. A worker joins its own group only when the kernel permits it."""
    from sampo import cpu
    plan = cpu.lane_memory_plan()
    detail = (f"target shared memory.high {plan[1] >> 20} MiB, oom_score_adj at least {plan[2]}"
              if plan else "off by default or no suitable writable cgroup v2 delegation")
    return Result("lane memory", "PASS", f"{detail} (SAMPO_LANE_MEMORY_PERCENT, SAMPO_LANE_OOM_ADJ)")


def check_headless():
    """T-1638: whether fm shot can render headlessly (a Chromium and its version); a note, never a failure."""
    from sampo import shot
    name = "headless rendering"
    path = shot.chrome()
    if not path:
        env = os.environ.get("FOREMAN_CHROME")
        return Result(name, "PASS", f"not available (FOREMAN_CHROME={env!r} is not an executable file)" if env
                      else "not available (no Chromium on PATH or in Playwright's download); optional, nothing is installed")
    try:  # a version probe only, never a page load
        p = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=5, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        return Result(name, "PASS", f"not available ({path} did not start: {type(e).__name__})")
    if p.returncode:
        last = next((x for x in reversed((p.stderr or p.stdout).splitlines()) if x.strip()), f"exit {p.returncode}")
        return Result(name, "PASS", f"not available ({path} failed to start: {shot.safe(last.strip())[:200]})")
    ver = shot.safe((p.stdout.strip().splitlines() or ["version unknown"])[0])[:80]
    return Result(name, "PASS", f"available ({path}, {ver})")


def cmd_fsck(args):
    here = getattr(args, "project", None) or getattr(c.find_project(os.getcwd()), "slug", None)
    found = fsck(here=here, lanes=not getattr(args, "record", False))
    fixed, left = fsck_fix(found) if args.fix else ([], found)
    if args.json:
        c.print_json({"ok": not left, "findings": left, "fixed": fixed}, indent=2)  # T-14068, T-14908
        return 1 if left else 0
    for path in fixed:
        mended = path.endswith(".jsonl")  # T-2731: the one journal repair adds a lost newline; locks are .pid
        kept = os.path.exists(path)  # T-6378: a lock kept is one whose owner's read and write came back
        print(f"{'mended' if mended else 'restored' if kept else 'removed':<13} {c.plain(path)}: "
              + ("its whole last record got its newline" if mended else
                 "its owner's read and write restored" if kept else "a stale lock"))
    for f in left:  # a hand-edited brief's lane path could hold escape sequences
        print(f"{f['kind']:<13} [{c.plain(f['project'] or 'state')}] {c.plain(f['path'])}: {c.plain(f['detail'])}")
    hints = (["sampo fsck --fix removes the stale locks"] if any(f["kind"] == "stale lock" for f in left) else [])
    shut = [] if args.fix else [f for f in left if _unreadable_lock(f)]  # one --fix could not restore is a person's
    hints += ["sampo fsck --fix gives a lock its owner's read and write back"] if shut else []
    hints += ["the rest is left for a person (fm lane list in its project; a torn ledger: fm verify-ledger)"] \
        if any(f["kind"] != "stale lock" and f not in shut for f in left) else []
    ok = "OK: no broken lanes, stale locks, torn journals or corrupt state"
    print(("\n" if fixed or left else "") + "fm fsck: " + (f"{_fsck_counts(left)}; " + "; ".join(hints) if left else ok))
    return 1 if left else 0


def slowest(results, n=3):
    """T-2279: the n slowest checks, for -v and --json."""
    return [{"name": r.name, "ms": r.ms} for r in sorted((r for r in results if r.ms is not None), key=lambda r: -r.ms)[:n]]


def _timing(run):
    """T-2279: runs `run` with each check_* timed: its wall ms lands on the Result(s) it returns."""
    def timed(fn):
        def go(*a, **kw):
            t0 = time.perf_counter()
            out = fn(*a, **kw)
            ms = int((time.perf_counter() - t0) * 1000)
            if isinstance(out, Result):
                out.ms = ms
            return out
        return go

    @functools.wraps(run)  # inspect.getsource(run_all) still reads the body
    def wrapper(*a, **kw):
        # run_all calls check_* by global name: swap the timed versions in and restore them after (not thread-safe)
        g = run.__globals__
        orig = {k: v for k, v in g.items() if k.startswith("check_") and callable(v)}
        g.update({k: timed(v) for k, v in orig.items()})
        try:
            return run(*a, **kw)
        finally:
            g.update(orig)
    return wrapper


@_timing
def run_all(full=False, accept_supply=False):
    home = c.foreman_home()
    claude = os.path.join(os.path.expanduser("~"), ".claude")
    settings_path = os.path.join(claude, "settings.json")
    settings = _load_json(settings_path) or {}
    manifest = _load_json(os.path.join(c.state_dir(), "install-manifest.json"))
    results = [check_python(refresh=py.refresh, child=bool(os.environ.get("FOREMAN_PY_CHILD"))), check_settings_json([settings_path, os.path.join(claude, "settings.local.json"),
                                    os.path.join(home, ".claude-plugin", "marketplace.json"),
                                    os.path.join(PLUGIN, ".claude-plugin", "plugin.json"),
                                    os.path.join(PLUGIN, "settings.json"), os.path.join(PLUGIN, "hooks", "hooks.json")]),
               check_hook_scripts(), check_write_fence(), check_state_dir(home, c.state_dir()), check_pinned_clock(), check_lock_probe(c.state_dir()), check_disk(), check_boxes(), check_env(settings, manifest),
               check_serve(serve.states()), check_hook_events(), check_unknown_wrapper_tags(), check_plugins(), check_mod_release(home),
               check_supply(claude, accept_supply), check_mcp_transport(claude, c.git_root(os.getcwd())), check_mcp_servers(claude, c.git_root(os.getcwd())), check_worktree_base(settings), check_model_alias(settings),
               check_subagent_effort(settings), check_fm_link(), check_sampo_link(),
               check_invisible_text(instruction_files()), check_rule_conflicts(rule_files(c.git_root(os.getcwd())))]
    t_bench = time.perf_counter()  # T-2279: the bench runs outside any check_*; its whole cost is charged to "hook latency"
    meas = {}
    try:
        if os.environ.get("FOREMAN_DOCTOR_BENCH") == "0":  # T-1379: the tests' fm doctor runs, which read no timings
            raise _NoBench
        load = busy()
        bench, sizes = _bench_and_injection(bench_runs(load))
        if not load and any(not v.get("ok", True) for v in bench.values()):
            # T-4098: a p95 of 5 runs is near their max, so one burst (a merge train's own suite beside it) trips it and
            # parked a tests-only lane twice; measure again with twice the runs and judge that: a real slowdown repeats
            bench, sizes = _bench_and_injection(bench_runs(load) * 2)
        load = load or busy()  # T-1219: a burst that began during the bench made its timings, not the hooks, slow
        meas = measured(None if load else bench, sizes)  # T-2358: the ratchet's latency only from an unloaded bench
        results += [check_hook_latency(bench, load), check_hook_exit_codes(bench), check_injection_budgets(sizes)]
        for r in results[-3:]:
            r.ms = None  # the three share one bench: counted once, on the first
        results[-3].ms = int((time.perf_counter() - t_bench) * 1000)
    except _NoBench:
        results += [Result(n, "WARN", "not measured (FOREMAN_DOCTOR_BENCH=0)")
                    for n in ("hook latency", "hook exit codes", "injection budgets")]
    except Exception as e:  # the bench itself failing is a finding, not a crash
        results += [Result(n, "FAIL", f"bench failed: {e}") for n in ("hook latency", "hook exit codes", "injection budgets")]
    results += [check_hook_errors(), check_hook_fallback(), check_hook_slo(), check_hook_writers(settings, home),
                check_name_collisions(settings),
                check_half_moved(settings),
                check_footprint(c.rules_path(PLUGIN), os.path.join(claude, "CLAUDE.md"),
                                project=c.find_project(os.getcwd()), extra=meas),
                check_always_loaded_budget(claude, meas),
                _rule_lifetimes(),
                check_frontmatter(), check_unloaded_skills(), check_unused_skills(settings, c.find_project(os.getcwd(), create=False))]
    projects = [p for p, _ in c.all_projects()]
    results.append(check_heartbeats(projects))
    results.append(check_lane_heartbeats(projects))  # T-8999
    results.append(check_stats_fresh(projects))
    results.append(check_notify(projects))
    results.append(check_gate(projects))  # T-10559
    results.append(check_connectors(projects))  # T-10536
    results.append(check_state_size(projects))
    results.append(check_repo_archive(projects))  # T-14356
    results.append(check_fsck(projects))
    results.append(check_cut_off_lanes(projects, getattr(c.find_project(os.getcwd()), "slug", None)))
    results.append(check_orphan_lanes(projects, getattr(c.find_project(os.getcwd()), "slug", None)))
    results.append(check_leftover_procs())
    results.append(check_adopted_runners())
    results.append(check_scratch_leftovers())
    results.append(check_landlock())
    results.append(check_card_jail())  # T-5674: the card jail is tested, not only detected
    results.append(check_sandbox())
    results.append(check_lane_memory())
    results.append(check_headless())
    t0 = time.perf_counter()  # T-2279: these two rows are built here, so each is timed over its own section
    brief_results = [check_briefs(p) for p in projects]
    worst = next((s for s in ("FAIL", "WARN") if any(r.status == s for r in brief_results)), "PASS")
    results.append(Result("briefs", worst, "; ".join(r.detail for r in brief_results if r.status != "PASS")
                          or f"{len(projects)} project(s) OK", int((time.perf_counter() - t0) * 1000)))
    results.append(check_outcomes(projects))  # T-3934
    results.append(check_unwired(projects))  # T-5241: census.json's count grew (read only, no scan)
    t0 = time.perf_counter()
    stale = [p.slug for p in projects if not views_match(p)]  # T-0494
    results.append(Result("views", "WARN" if stale else "PASS",
                          f"views don't match the briefs in {c.joinmore(stale, 5)}: fm doctor --fix regenerates them"
                          if stale else "status views match the briefs", int((time.perf_counter() - t0) * 1000)))
    here = c.find_project(os.getcwd())
    results.append(check_dual_install())
    results.append(check_fast_path())  # T-3608
    results.append(check_aliases())  # T-3095
    results.append(check_running_code(os.path.join(here.dir, "ledger.jsonl") if here else "",
                                      os.path.join(claude, "plugins", "installed_plugins.json")))
    results.append(check_product(here))
    results.append(check_enforce(here))
    results.append(check_steers(here, run=full))
    results.append(check_steer_quotes(here))  # T-4845
    results.append(check_muted_triggers(here))
    results.append(check_skill_routing(here))  # T-3877
    results.append(check_night_timers(here))
    results.append(check_risk_off(here))
    results.append(check_pause())
    results.append(check_child_launch())
    results.append(check_private_terms())
    results.append(check_anergy())
    results.append(check_predictions(here))
    results.append(check_dropped(here))  # T-8165
    results.append(check_proofs(here))  # T-2920: a done task's shot proof goes stale when its page or css/js changes
    results.append(check_model_backends(here))
    results.append(check_model_purposes())  # T-3750
    results.append(check_design_critic())
    results.append(check_keys())  # T-5318
    results.append(check_agent_hosts())  # T-10610
    results.append(check_card_calls())
    results.append(check_served_context())
    results.append(check_profile_seed())  # T-3909
    results.append(check_permission_mode([settings_path, os.path.join(claude, "settings.local.json"),
                                          os.path.join(os.getcwd(), ".claude", "settings.json"),
                                          os.path.join(os.getcwd(), ".claude", "settings.local.json")]))
    results.append(check_lead_window([settings_path, os.path.join(claude, "settings.local.json"),
                                      os.path.join(os.getcwd(), ".claude", "settings.json"),
                                      os.path.join(os.getcwd(), ".claude", "settings.local.json")]))  # T-5962
    if not os.environ.get("FOREMAN_NO_BACKGROUND"):  # T-2643: a test's doctor run never spends real model calls
        results.append(check_model_pins())
        line = check_login_expiry()  # T-10930, T-13940: one `claude auth status` read, which a test's run never makes
        if line:
            results.append(line)
    results.append(check_self_fixes(here))
    results.append(check_worlds(here))  # T-2398
    results.append(check_flaky_rates(here))  # T-2657
    line = check_flaky_classes(here)  # T-13940: prints only when it has something to say
    if line:
        results.append(line)
    results.append(check_idle_stops(here))
    results.append(check_usage_burn())
    results.append(check_release_age(here.root if here else os.getcwd()))  # T-2597
    results.append(check_recordings(here.root if here else os.getcwd()))  # T-3989
    results.append(check_version_skew(c.all_projects()))
    home_p = c.find_project(home)  # T-1998: its active task's in-scope core edits aren't a warning
    tree = os.path.dirname(os.path.abspath(PLUGIN))  # T-3529: the running code's own docs (a lane's, a train's), not the home's
    results += [check_self_docs(tree), check_file_map(tree, os.path.join(tree, "MASTER.md")), check_backup(home), check_validate(home),
                check_git_hygiene(home), check_sampo_mirror(here),  # T-3322
                check_core_integrity(home, home_p and c.active_brief_fast(home_p)),
                check_statusline(settings, manifest, os.path.join(PLUGIN, "hooks", "statusline")),
                check_deny_rules(settings, manifest), check_rules_symlink(), check_scripts(home, full),
                check_integrity(integrity_roots(projects), projects, current=c.find_project(os.getcwd()) or False),
                check_routing(), check_cc_features(), check_reviewer_schema(), check_upstream()]
    return results


def _fix_views():
    n = 0
    for p, _ in c.all_projects():
        if not views_match(p):
            with c.lock(p.dir):
                c.regen_views(p, mirror=False)
            n += 1
    return f"regenerated {n} project view(s)"


def _fix_integrity():
    return f"made {len(repair(integrity_roots()))} repair(s): empty git objects to the quarantine, stale git locks removed"


def _recheck_integrity():
    projects = [p for p, _ in c.all_projects()]
    return check_integrity(integrity_roots(projects), projects).status == "PASS"


def _fix_state_dir():
    return f"state moved back to {c.restore_default_state()}"


def _fix_fsck():
    try:
        return f"removed {sum(not os.path.exists(p) for p in fsck_fix(fsck())[0])} stale lock(s)"  # T-6378: kept ones aren't
    except c.PolicyError as e:
        return f"no lock removed: {e}"


def _fix_model():
    from sampo import setup
    return setup.fix_model() or "nothing to change"


def _recheck_model():
    from sampo import setup
    return check_model_alias(setup._load(setup.paths()["settings"], {})).status == "PASS"


# result name -> (the repair a flag already performs, whether the check now passes); nothing here is new behaviour
FIXERS = {
    "views": (_fix_views, lambda: all(views_match(p) for p, _ in c.all_projects())),
    "integrity": (_fix_integrity, _recheck_integrity),
    "state dir": (_fix_state_dir, lambda: c.state_dir() == os.path.join(c.foreman_home(), "state")),
    "model": (_fix_model, _recheck_model),
    "fsck": (_fix_fsck, lambda: check_fsck().status == "PASS"),  # T-1667: only its stale locks
    "keys": (_fix_keys, lambda: check_keys().status == "PASS"),  # T-5318: the secrets file's mode, when the user owns it
    "native fast path": (_fix_fast_path, _recheck_fast_path),  # T-3608: build, probe, install; any doubt leaves the Python hook
}


def fix(results):
    """T-1184: apply the safe repair for each non-PASS result that has one; (fixed, left) as "name: what" lines. A
    finding is left when it has no repair, the repair errs, or the check still fails after it."""
    fixed, left = [], []
    for r in results:
        if r.status == "PASS":
            continue
        fixer = FIXERS.get(r.name)
        if not fixer:
            left.append(f"{r.name}: {r.detail}")
            continue
        try:
            did = fixer[0]()
            ok = fixer[1]()
        except OSError as e:
            did, ok = f"repair failed: {e}", False
        (fixed if ok else left).append(f"{r.name}: {did}" if ok else f"{r.name}: {did}; still failing: {r.detail}")
    return fixed, left


def report_wrong(args):
    """T-1606: fm doctor --wrong "CMD": a false alarm (or, --should block, a miss) filed as a labelled guard case plus
    one FIX task for a person to review, once per case. The guard itself is never changed here."""
    from sampo import cli
    from sampo import replay
    should, why = args.should or "allow", (args.why or "").strip()
    k = replay.add_case(args.wrong, should, os.path.abspath(args.cwd) if args.cwd else "",
                          f"fm doctor --wrong: {why}" if why else "fm doctor --wrong")
    got = (replay.drift([k]) or [{}])[0].get("got")  # None: the guard agrees with the label today
    wrong_now = got is not None
    # the case lives in Foreman's own corpus, so its review task goes to that checkout's project, not the cwd's
    p, made = c.find_project(replay._corpus_root()) or c.find_project(os.getcwd()), None
    if wrong_now and p:
        shown = c.fit(" ".join(k["cmd"].split()), 100)
        with c.lock(p.dir):
            have = "".join(b.section("Raw request") for b in c.load_briefs(p, include_archive=True))
            if f"[guard-case {k['id']}]" not in have:
                title = (f"Guard false alarm: should allow: {shown}" if should == "allow"
                         else f"Guard miss: should block: {shown}")
                b = cli._create(p, title, "FIX", "S", "captured", source="discovered", raw=(
                    f"[guard-case {k['id']}] fm doctor --wrong (T-1606): the guard "
                    f"{'refuses' if should == 'allow' else 'allows'} `{shown}` in {k.get('cwd') or '~'}; "
                    f"{why or 'no reason given'}. Review it: correct fmguard.py if the label is right ("
                    + ("never loosen the guard without the user's yes" if should == "allow" else "tighten it")
                    + "), or correct the label."))
                c.log_event(p, "capture", task=b.id, data={"source": "discovered", "type": "FIX"})
                made = b.id
        if made:
            c.regen_views(p)
    verdict = ("the guard couldn't judge it (it raised)" if got == "unable" else
               "the guard " + ("refuses" if should == "allow" else "allows") + " it today") if wrong_now else \
        f"the guard already {'allows' if should == 'allow' else 'refuses'} it today: nothing to review"
    cli.out(args, {"case": k, "wrong_now": wrong_now, "got": got, "captured": made,
                     "project": p.slug if p else None, "corpus": replay.cases_path()},
              f"Stored guard case {k['id']} (should {should}) in {replay.cases_path()}; {verdict}"
              + (f"; captured {made} in {p.slug} for review" if made else "") + ". The guard itself is unchanged.")


def cmd_doctor(args):
    if getattr(args, "wrong", None):
        return report_wrong(args)
    if args.restore_state:
        try:
            return print(f"Sampo state is in {c.restore_default_state()}")
        except OSError as e:
            print(f"fm doctor: {e}", file=sys.stderr)
            sys.exit(1)
    if args.repair:
        moved = repair(integrity_roots())
        print("\n".join(f"{a} → {b}" for a, b in moved) or "Nothing to repair: no empty git objects, no git locks.")
        fixed = []
        for p, _ in c.all_projects():  # T-0494: views that don't match their briefs are regenerated
            if not views_match(p):
                with c.lock(p.dir):
                    c.regen_views(p, mirror=False)
                fixed.append(p.slug)
        print(f"Views regenerated in {', '.join(fixed)}." if fixed else "Views match the briefs everywhere.")
        from sampo import setup  # T-3742: models.newest keeps `model` an alias
        print("Models: " + (setup.fix_model() or "settings already keep the newest alias (or models.newest is off)."))
        from sampo import fastbuild  # T-3608: the native fast path: built only here, never by a plain doctor run
        print(fastbuild.repair(say=lambda s: print(s, flush=True))[1])
        return None
    results = run_all(full=args.full, accept_supply=getattr(args, "accept_supply", False))
    p = c.find_project(os.getcwd())
    if p:  # T-3499: fits.doctor's age, the night's runs included
        c.update_meta(p, doctor_at=c.now())
    if p and os.path.realpath(PLUGIN).startswith(os.path.realpath(p.root) + os.sep):
        try:  # T-2349: only in Foreman's own repo: another project's board is not where Foreman's bugs are filed
            feed_self_failures(p, results, c.session_id() or c.now()[:10])
        except Exception:
            pass
    if getattr(args, "fix", False):
        fixed, left = fix(results)
        print("\n".join(["Fixed:"] + [f"  {x}" for x in fixed]) if fixed else "Fixed: nothing")
        print("\n".join(["Left for a person:"] + [f"  {x}" for x in left]) if left else "Left for a person: nothing")
        if left:
            sys.exit(1)
        return None
    ok = not any(r.status == "FAIL" for r in results)
    shells = _tool_shell_rows()  # T-9121: listed for a person, never ended here
    if args.json:
        c.print_json({"ok": ok, "results": [asdict(r) for r in results], "slowest": slowest(results),
                      "tool_shells": shells}, indent=2)  # T-14908
    else:
        for r in sorted(results, key=lambda r: r.status == "FAIL"):  # T-0844: only what needs a look; T-2567: failures
            # print last, next to the verdict, so a failure's signature is the failing check
            if r.status != "PASS" or getattr(args, "verbose", False):
                print(result_line(r))
        if getattr(args, "verbose", False):
            print("\nslowest: " + ", ".join(f"{s['name']} {s['ms']} ms" for s in slowest(results)))
        from sampo import toolshells  # T-9121
        if shells is None:
            print("\nTool shells a dead claude session left: could not be read (see sampo orphans).")
        else:
            n = sum(r["role"] == "shell" for r in shells)
            print(f"\nTool shells a dead claude session left: {n} shell(s), {len(shells) - n} member(s). Listed only; "
                  "`sampo orphans` shows them, `sampo orphans end pid:start` ends one.")
            print("\n".join(toolshells.lines(shells)))
        if fail_hint(ok):  # T-8345: above the verdict, which stays the last line (the summary counts the passes)
            print("\n" + fail_hint(ok))
        print(f"\nfm doctor: {'OK' if ok else 'FAILED'} ({sum(r.status == 'PASS' for r in results)} pass, "
              f"{sum(r.status == 'WARN' for r in results)} warn, {sum(r.status == 'FAIL' for r in results)} fail)")
    if not ok:
        sys.exit(1)


def _tool_shell_rows():
    """T-9121: the dead tool shells and their session members, read for the listing; None when the read fails.
    Nothing is signalled here."""
    try:
        from sampo import toolshells
        return toolshells.listing()
    except Exception:
        return None


def fail_hint(ok):
    """T-8345: a failed check's verdict names the doctor skill, which walks through each fix (a passing run names none)."""
    return "" if ok else "Fix each FAIL above: /sampo:doctor walks through it."


def views_match(p):
    """T-0494: whether the project's one-line views (state.line, status.json) say what its briefs do now; a torn
    or hand-edited view, or one a crash left behind, doesn't. Unreadable briefs count as matching (check_briefs
    reports those)."""
    try:
        sd = c.state_dict(c.main_view(p))
        want = {"state.line": c.state_line(sd) + "\n", "status.json": json.dumps(c.status_dict(sd)) + "\n"}
    except Exception:
        return True
    for name, text in want.items():
        try:
            with open(os.path.join(p.dir, name), encoding="utf-8") as f:
                if f.read() != text:
                    return False
        except OSError:
            return False
    return True


def cmd_wiring(args):
    """T-0469: one screen of what is wired: Sampo's version and where it runs from, its hooks, this project's flags,
    the standing yeses, trust, the pause, the budget and the enabled plugins. Read-only."""
    from sampo import budget as sbudget
    from sampo import cli
    p = cli.resolve(args)
    meta = c.read_meta(p)
    try:
        with open(os.path.join(PLUGIN, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            version = json.load(f).get("version")
        with open(os.path.join(PLUGIN, "hooks", "hooks.json"), encoding="utf-8") as f:
            hooks = json.load(f).get("hooks", {})
    except (OSError, ValueError):
        version, hooks = None, {}
    try:
        with open(os.path.join(os.path.expanduser("~"), ".claude", "settings.json"), encoding="utf-8") as f:
            plugins = sorted(k for k, v in (json.load(f).get("enabledPlugins") or {}).items() if v)
    except (OSError, ValueError, AttributeError):
        plugins = []
    caps, high = sbudget.effective()
    data = {"version": version, "plugin": PLUGIN, "hooks": {e: [g.get("matcher", "") for g in gs] for e, gs in hooks.items()},
            "autonomy": c.project_autonomy(meta), "drive": bool(meta.get("drive")),
            "sensitive": bool(meta.get("sensitive")), "sync": bool(meta.get("sync")),
            "standing": sorted(meta.get("standing") or {}), "trust": bool(c.trusted()), "paused": c.panicked(),
            "paused_by": c.pause_line(),
            "budget": caps, "budget_halved": high, "plugins": plugins}
    lines = [f"Sampo version {version} from {PLUGIN}",
             "hooks: " + " · ".join(e + (f" ({', '.join(m for m in ms if m)})" if any(ms) else "")
                                    for e, ms in data["hooks"].items()),
             f"{p.slug}: autonomy {data['autonomy']} · drive {'on' if data['drive'] else 'off'} · sensitive "
             f"{'on' if data['sensitive'] else 'off'} · sync {'on' if data['sync'] else 'off'}",
             f"standing yes: {', '.join(data['standing']) or 'none'} · trust {'on' if data['trust'] else 'off'} · "
             f"pause {'ON, ' + str(data['paused_by']) if data['paused'] else 'off'}",
             "budget: " + ", ".join(f"{k} ${v:g}" for k, v in caps.items()) + (f" (halved: {high})" if high else ""),
             f"plugins enabled ({len(plugins)}): " + (", ".join(plugins[:12]) + (" …" if len(plugins) > 12 else "")
                                                       if plugins else "none")]
    return cli.out(args, data, "\n".join(lines))
