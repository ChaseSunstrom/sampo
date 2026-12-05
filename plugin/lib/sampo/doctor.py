"""fm doctor: Sampo self-check (BUILD_PROMPT §12). Each check returns a Result; FAIL makes the command exit 1."""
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

from sampo import core as c
from sampo import flake_forecast
from sampo import py
from sampo import serve
from sampo import setup

PLUGIN = c.PLUGIN_ROOT
RULES_MAX, BLOCK_MAX, ALWAYS_ON_MAX = 80, 5, 120
DESCRIPTIONS_MAX = 6000  # chars (~1.5k tokens) of skill/agent/command descriptions, loaded in every session
SKILL_MAX = 10000  # chars of one SKILL.md body: loaded whole whenever the skill runs
# T-5601: a lean skill's SKILL.md is a stub that a compaction re-attaches whole; its steps live in references/procedure.md
LEAN_SKILLS = {"brainstorm": 2500, "directions": 3000}  # chars of the stub, by skill folder name
RULES_CHARS_MAX = 6400  # T-1279: the reply format moved in from the output style; chars (~1.5k tokens) of always-on rules: denser lines cost as much as more lines
CTX_BUDGET, PROMPT_BUDGET = 1500, 400  # fmhooks' own (T-2589: a test pins them equal)
READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "WebFetch", "WebSearch"}
EDITING_AGENTS = {f"{a}.md": {"Edit", "Write", "Bash"}  # T-0234, T-5681: bounded exceptions, each in its own worktree
                  for a in (*c.EDITING_AGENTS, "fm-reproducer")}  # T-0608: the failing test, on its lane branch (not in the confine set yet)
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


def check_fast_path(plugin=PLUGIN, cargo=None):
    """T-3608: whether the native sampo-fast binary is installed and current. Reads only; it never builds (doctor
    --repair and --fix do). Without cargo, "missing" is the normal case (the Python hook decides, about 32 ms a call):
    PASS. A missing binary with cargo at hand, or a stale one, is a WARN: the Python hook still decides either way."""
    t0 = time.perf_counter()
    try:  # the import and the cargo search too: a check that can't read is a finding, never a crash
        from sampo import fastbuild
        state, why = fastbuild.status(plugin, cargo)
        have = cargo if cargo is not None else fastbuild.find_cargo()
        marker = fastbuild.marker_in_effect() if state == "ok" else ""
    except Exception as e:
        return Result("native fast path", "WARN", f"could not tell ({type(e).__name__}); the Python hook stays")
    ms = int((time.perf_counter() - t0) * 1000)
    if marker:  # read only: the file is core.state_fallbacks' to remove (restore_default_state), never doctor's
        return Result("native fast path", "WARN", f"installed but deferring every call: a state-fallback marker at {marker} "
                      "makes sampo-fast hand each one to the Python hook (it is written while the default state folder is "
                      "unwritable and removed when it is writable again; sampo doctor --restore-state)", ms)
    bad = state == "stale" or (state == "missing" and bool(have))
    return Result("native fast path", "WARN" if bad else "PASS", f"{state}: {why}", ms)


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
    over = _over_budget(bench)
    worst = max((v["p95"] for v in bench.values()), default=0)
    return Result("hook latency", "FAIL" if over else "PASS", "; ".join(over) or f"all {len(bench)} fixtures, worst p95 {worst} ms")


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
    bad = []
    if sizes.get("SessionStart", 0) > CTX_BUDGET:
        bad.append(f"SessionStart {sizes['SessionStart']} > {CTX_BUDGET} chars")
    if sizes.get("UserPromptSubmit", 0) > PROMPT_BUDGET:
        bad.append(f"UserPromptSubmit {sizes['UserPromptSubmit']} > {PROMPT_BUDGET} chars")
    return Result("injection budgets", "FAIL" if bad else "PASS", "; ".join(bad) or
                  f"SessionStart {sizes.get('SessionStart', 0)} chars, UserPromptSubmit {sizes.get('UserPromptSubmit', 0)} chars")


RATCHET = 0.02  # T-2281: growth over the last shipped footprint that needs a decision naming the metric


def footprint(rules_path, plugin=PLUGIN):
    """The always-on footprint in chars: rules, skill/agent/command descriptions, the largest SKILL body."""
    desc = sum(len((_frontmatter(f) or {}).get("description", "")) for pattern in
               ("skills/*/SKILL.md", "agents/*.md", "commands/*.md") for f in glob.glob(os.path.join(plugin, pattern)))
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


def record_footprint(p, rules_path, plugin=PLUGIN, extra=None):
    """fm ship's baseline: what shipped, when (T-2281), with the injected chars and hook p95s when measured (T-2358).
    A ratchet: a metric that grew with no cut to pay for it keeps its old value, so the next ship can't absorb it."""
    path = os.path.join(p.dir, "footprint.json")
    now = dict(footprint(rules_path, plugin), **(ship_measure(plugin) if extra is None else extra))
    old = _metrics(_load_json(path))
    if old:
        now.update({k: was for k, was, _ in grown(old, now)})
    c.write_atomic(path, json.dumps({"at": c.now(), "metrics": now}))


LATENCY_BAND = 0.15  # T-2358: a hook's p95 moves ~10% run to run; growth past 15% is a step, not jitter
POOLED = ("rules chars", "descriptions chars", "SessionStart chars", "UserPromptSubmit chars")  # always-on context


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _metrics(rec):
    """A footprint record's metrics, or {} when missing or measured on a tree with no Sampo rules (no baseline)."""
    ok = isinstance(rec, dict) and isinstance(rec.get("metrics"), dict) and rec["metrics"].get("rules chars")
    return rec["metrics"] if ok else {}


def grown(was, now):
    """T-2358: [(metric, was, now)] past its band (2% for chars, 15% for a hook's ms) that no cut pays for. Growth in
    always-on context (POOLED) is paid by cuts in the other always-on metrics since that record; a hook's ms and the
    largest SKILL body (loaded on demand) are judged alone. A metric not measured now isn't judged; a decision naming
    one never clears it."""
    rows, cut = [], 0
    for k, w in was.items():
        cur = now.get(k)
        if not (_num(w) and _num(cur)) or w <= 0:
            continue
        if cur > w * (1 + (LATENCY_BAND if k.endswith(" ms") else RATCHET)):
            rows.append((k, w, cur))
        elif cur < w and k in POOLED:
            cut += w - cur
    if sum(cur - w for k, w, cur in rows if k in POOLED) <= cut:
        rows = [r for r in rows if r[0] not in POOLED]
    return rows


def _ratchet(p, now):
    """The last ship's record against now, one line per metric that grew with no cut to pay for it."""
    was = _metrics(_load_json(os.path.join(p.dir, "footprint.json")))
    return [f"{k} {w} -> {cur} (+{int((cur - w) * 100 // w)}%)" for k, w, cur in grown(was, now)]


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
    # skill, agent and command descriptions are in every session's context too
    desc = sum(len((_frontmatter(f) or {}).get("description", "")) for pattern in
               ("skills/*/SKILL.md", "agents/*.md", "commands/*.md") for f in glob.glob(os.path.join(plugin, pattern)))
    if desc > DESCRIPTIONS_MAX:
        bad.append(f"skill/agent/command descriptions {desc} chars > {DESCRIPTIONS_MAX}")
    for f in glob.glob(os.path.join(plugin, "skills/*/SKILL.md")):
        cap = LEAN_SKILLS.get(os.path.basename(os.path.dirname(f)), SKILL_MAX)  # T-5601: a stub's own, tighter cap
        if (n := len(_read(f) or "")) > cap:
            bad.append(f"{os.path.relpath(f, plugin)} {n} chars > {cap}")
    grew = _ratchet(project, dict(footprint(rules_path, plugin), **(extra or {}))) if project and not bad else []
    if grew:
        return Result("footprint", "WARN", "; ".join(grew) + " over the last ship (past 2% for chars, 15% for a hook's "
                      "ms): cut as much elsewhere in the same unit; only a cut pays for growth")
    return Result("footprint", "FAIL" if bad else "PASS",
                  "; ".join(bad) or f"rules {len(rules)} + CLAUDE.md block {len(block)} = {total} always-on lines "
                                    f"(≤ {ALWAYS_ON_MAX}), rules {chars} chars (≤ {RULES_CHARS_MAX}); descriptions {desc} chars (≤ {DESCRIPTIONS_MAX})")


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


def _frontmatter(path):
    if not os.path.isfile(path):  # T-1434: a FIFO would block the open forever, a device never end
        return None
    m = re.match(r"^---\n(.*?)\n---\n", _read(path) or "", re.S)
    if not m:
        return None
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        if k.strip():
            meta[k.strip()] = v.strip()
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
    agents = os.path.join(plugin, "agents")
    for f in sorted(os.listdir(agents)) if os.path.isdir(agents) else []:
        meta = _frontmatter(os.path.join(agents, f))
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
                       lambda: check_unloaded_skills(list(c.global_events(cost._since(30))), plugin, n))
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


MAP_FILE_BYTES, MAP_LINE_CHARS = c.MAP_FILE_BYTES, 2000  # T-2915: one Read opens a file under the first and shows a line under the second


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
        if len(text.encode("utf-8")) > MAP_FILE_BYTES:
            bad.append(f"{rel} is over {MAP_FILE_BYTES} bytes")
        long = [n for n, ln in enumerate(text.splitlines(), 1) if len(ln) > MAP_LINE_CHARS]
        if long:
            bad.append(f"{rel}:{long[0]} is over {MAP_LINE_CHARS} characters" + (f" (+{len(long) - 1} more)" if len(long) > 1 else ""))
        if path == master:
            for link in re.findall(r"\]\((docs/map/[^)\s#]+)", text):
                linked.add(link)
                if not os.path.isfile(os.path.join(home, link)):
                    bad.append(f"MASTER.md links {link}, which isn't a file")
    bad += [f"{os.path.relpath(s, home)} has no index link in MASTER.md" for s in shards if os.path.relpath(s, home) not in linked]
    return bad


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
    return Result("predictions", "WARN", "; ".join(
        f"{k['kind']} is muted: hit {k['hit']:.0%} vs the baseline's {k['base_hit']:.0%} over {k['n']} rows "
        f"(fm outcomes --predictions --unmute {k['kind']})" for k in muted))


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


LEAD_WINDOW_CEIL = 200_000  # T-5962: sampo cost --sessions calls a session averaging past this "compacted late"


def check_lead_window(paths):
    """T-5962: information only. setup.py never replaces a window the user set, and a 1M one kept the lead re-reading
    ~430k tokens a turn (sampo cost --outputs, 24 h). WARN naming each of autoCompactWindow and the
    CLAUDE_CODE_AUTO_COMPACT_WINDOW env over LEAD_WINDOW_CEIL (a later path wins, key by key) and the value Sampo
    sets; no file is written."""
    from sampo import cost
    win = env = None
    for path in paths:
        s = _load_json(path)
        if not isinstance(s, dict):
            continue
        if "autoCompactWindow" in s:
            win = s["autoCompactWindow"]
        e = s.get("env")
        if isinstance(e, dict) and "CLAUDE_CODE_AUTO_COMPACT_WINDOW" in e:
            env = e["CLAUDE_CODE_AUTO_COMPACT_WINDOW"]
    over = []
    for name, raw in (("autoCompactWindow", win), ("CLAUDE_CODE_AUTO_COMPACT_WINDOW", env)):
        n = cost.parse_tokens(raw) if isinstance(raw, (int, float, str)) and not isinstance(raw, bool) else None
        if n and n > LEAD_WINDOW_CEIL:
            over.append(f"{name} {n}")
    if not over:
        return Result("lead window", "PASS", "no settings file pins the lead's compaction window over "
                      f"{LEAD_WINDOW_CEIL // 1000}k")
    return Result("lead window", "WARN", "; ".join(over) + f": the lead re-reads its whole context on every turn and "
                  f"compacts late past {LEAD_WINDOW_CEIL // 1000}k; Sampo sets autoCompactWindow {setup.LEAD_WINDOW} "
                  "and never replaces a value you set, so lower it by hand")


EMBED_PINS = ("bge-m3:567m", "nomic-embed-text:v1.5")  # T-2880: install.sh's EMBED_PINS (a test keeps them equal)


def check_model_backends(p):
    """T-2489: the model layer's backends (fmmodels.registry: configured, reachable local, keyed cloud), local or
    cloud, and which uses are live; information only, so it never fails the doctor."""
    from sampo import models
    try:
        reg = models.registry()
        live = [u for u in models.shadow_uses() if p and models.live(p, u)]
    except Exception as e:  # a bad models.json or a slow probe is a note, not a failure
        return Result("model backends", "PASS", f"couldn't list them ({type(e).__name__})")
    if not reg:
        return Result("model backends", "PASS", "no backend: decide() answers by rule only ($FOREMAN_HOME/models.json or a local server adds one)")
    kind = lambda b: "local" if b.get("local") else "own" if b.get("own") else "cloud"  # noqa: E731  T-2494
    names = lambda k: ", ".join(c.plain(str(b.get("name")))[:40] for b in reg if kind(b) == k) or "none"  # noqa: E731
    sens = "; sensitive: local only" if p and c.read_meta(p).get("sensitive") else ""
    try:  # T-2880: the local embedders the moons funnel uses, and the pinned ones install.sh --local-models pulls
        have = [str(e.get("name")) for e in models.embedding_profiles()]
    except Exception:  # noqa: BLE001  a note, not a failure
        have = []
    emb = f"; embedders: {', '.join(c.plain(n)[:40] for n in have) or 'none'}" + "".join(
        f"; missing pin: {m} (ollama pull {m})" for m in EMBED_PINS if m.split(":")[0] not in {n.split(":")[0] for n in have})
    return Result("model backends", "PASS", f"local: {names('local')}; own: {names('own')}; cloud: {names('cloud')}; "
                                            f"live: {', '.join(live) or 'none'}{emb}{sens}")


def check_card_calls(days=14):
    """T-5613: the calling cards line: the real calls in the last `days` (calls.jsonl and the half it rotated to; a bench
    arm's or a test's call leaves out), the cards never called in that window, and the lowest pass rate among the cards
    called. Information only: it reads the ledger and the card folders, never calls a card or a model, so it never fails
    the doctor."""
    from datetime import timedelta
    from sampo import callcards
    try:
        since = (c.clock() - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        called = {n: s for n, s in callcards.call_stats(since).items() if s["calls"]}
        names = set(callcards.cards()[0])
    except Exception as e:  # a torn ledger or a broken card folder is a note, not a failure
        return Result("calling cards", "PASS", f"couldn't count them ({type(e).__name__})")
    plural = lambda n, word: f"{n} {word}" + ("" if n == 1 else "s")  # noqa: E731
    real = sum(s["calls"] for s in called.values())
    idle = plural(len(names - set(called)), "card")
    out = f"{plural(real, 'real call')} in {days} days; {idle} never called in the window"
    if called:  # the lowest rate, ties by name; a card that only failed machine checks sits at the prior 1/2
        low = min(called, key=lambda n: (called[n]["rate"], n))
        out += f"; lowest pass rate: {c.plain(low)[:40]} {called[low]['rate']:.2f}"
    return Result("calling cards", "PASS", out)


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
        return Result("model pins", "PASS", "claude isn't on PATH: no probe")
    if c.panicked():  # T-4196: the probe is a claude child, which a pause refuses: the doctor died of it and every gate with it
        return Result("model pins", "PASS", "paused: no probe (it starts a claude child); probed after sampo pause off")
    pins = pins or _pinned_models()

    def probe():
        from sampo import ideas
        dead = []
        for m, mods in pins.items():
            try:  # review: Foreman's one child runner: no tools, hooks or MCP servers, budget-checked (T-0295)
                ideas.run_child("model-probe", "Reply with OK.", "OK?", m, 60, detail=m)
            except ValueError:
                dead.append(f"{m} (pinned in {', '.join(mods)})")
        if dead:
            return Result("model pins", "WARN", "no answer from " + "; ".join(dead) + ": update the pin or check the login")
        return Result("model pins", "PASS", f"{len(pins)} pinned models answered")
    return _cached("model pins", sorted(pins), probe)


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
    from sampo import serve
    notes = ["night timers staged, waiting for your yes (fm todo)"] if p and os.path.isfile(
        os.path.join(p.dir, "night", "staged", "plan.json")) else []
    home = os.path.realpath(c.foreman_home())
    for path in sorted(glob.glob(os.path.join(serve.unit_dir(), "foreman-night-*.service"))
                       + glob.glob(os.path.join(serve.unit_dir(), "foreman-tick-*.service"))):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                m = re.search(r'(?m)^Environment="FOREMAN_HOME=([^"\n]*)"', f.read(65536))
        except OSError:
            continue
        if m and os.path.realpath(m.group(1)) != home:
            notes.append(f"{c.plain(os.path.basename(path))} runs another Sampo home ({c.plain(m.group(1))[:120]}): "
                         "fm night --uninstall from there, or remove the unit")
    from sampo import night  # T-2542: an installed timer that stopped firing or fails, from systemd's own record
    notes += [f"{u} {why}" + ("" if u == "systemd" else f" → journalctl --user -u {u}.service")
              for u, why in night.liveness()]
    live = len(glob.glob(os.path.join(serve.unit_dir(), "foreman-night-*.timer"))
               + glob.glob(os.path.join(serve.unit_dir(), "foreman-tick-*.timer")))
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
    ("docs/assets/screens/board-*", "plugin/web/live", "sampo watch --web fed plugin/tests/fixtures/live/snap-5.json "
     "(no --snapshot flag yet: the test's stand-in serves it), then sampo readme shots --url <that page> --routes / "
     "--size 1440x1200 --full --fixture plugin/tests/fixtures/live/snap-5.json --out docs/assets/screens"),
    ("docs/assets/screens/claude-code.png", "mods/sampo-ui", "python3 demo/record_live.py"),
    ("docs/assets/screens/shots.json", None, "sampo readme shots (it rewrites this record with each shot)"),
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
    return cmd if isinstance(cmd, str) and cmd else None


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
    r = _run(["git", "-C", root, "ls-files", "-z", "--", *RECORDED], timeout=30)
    files = [f for f in r.stdout.split("\0") if f and not f.endswith(".py")] if r.returncode == 0 else []
    last, aged = {}, []
    if age and files:
        st = _run(["git", "-C", root, "status", "--porcelain", "-z", "--", *RECORDED], timeout=30)
        fresh = {e[3:] for e in st.stdout.split("\0") if len(e) > 3} if st.returncode == 0 else set()
        log = _run(["git", "-C", root, "log", "--format=@%ct", "--name-only", "--", *RECORDED], timeout=60)
        at = None
        for line in log.stdout.splitlines() if log.returncode == 0 else []:
            if line.startswith("@"):
                at = int(line[1:])
            elif line and at is not None:
                last.setdefault(line, at)  # newest first: the first commit seen is the file's last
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
                g = _run(["git", "-C", root, "log", "-1", "--format=%ct", "--", module], timeout=30)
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
    bad = c.steer_checks(p, run=run, pending=False)
    return Result("steer checks", "FAIL" if bad else "PASS",
                  "; ".join(bad[:4]) + (f"; … {len(bad) - 4} more" if len(bad) > 4 else "") if bad else
                  "every rule from a user steer has a check" + (" and it passes" if run else " (--full runs them)"))


def check_steer_quotes(p):
    """T-4845: each user-steer row no reader counts (its cite quotes no genuine prompt, it's dated before the sealed
    list but not in it, or the key is unusable), with why: a WARN, since the row is only ignored, never obeyed."""
    if not p:
        return Result("steer quotes", "PASS", "not in a Sampo project")
    bad = c.verified_steers(p)[1]
    if not bad:
        return Result("steer quotes", "PASS", "every user-steer row quotes a genuine prompt, or is in the sealed older list")
    lines = [f"{d} {c.fit(c.plain(t), 60)}: {why}" for d, t, why in bad]
    return Result("steer quotes", "WARN", f"{len(bad)} steer row(s) don't count: " + "; ".join(lines[:3])
                  + (f"; … {len(lines) - 3} more" if len(lines) > 3 else ""))


def check_validate(home):
    if not shutil.which("claude"):
        return Result("plugin validate", "PASS", NO_CC)
    bad = []
    for target in (home, os.path.join(home, "plugin")):
        r = _run(["claude", "plugin", "validate", "--strict", target])
        if r.returncode != 0:
            tail = (r.stdout + r.stderr).strip().splitlines()[-1:] or ["failed"]
            bad.append(f"{target}: {tail[0]}")
    return Result("plugin validate", "FAIL" if bad else "PASS", "; ".join(bad) or "marketplace and plugin pass --strict")


# repo-relative protected core, for comparing with git; the guard's own list (fmguard._is_core, _protected_roots) also
# covers paths outside the repo (settings, ~/.claude.json, state): change both together
CORE_PATHS = ("plugin/lib", "plugin/bin", "plugin/hooks", "plugin/evals",
              *(f"plugin/rules/{n}" for n in c.RULES_NAMES), "BUILD_PROMPT.md")  # T-5048: the file and its old-name link


def check_core_integrity(home, task=None):
    """Protected core that differs from the last commit: a half-applied edit, or a change nobody reviewed. T-1998: what
    the active task (a brief) changes inside its own scope globs is its work in progress, not a warning."""
    if not os.path.exists(os.path.join(home, ".git")):  # a worktree's .git is a file
        return Result("core integrity", "PASS", "not a git checkout: nothing to compare")
    out = _run(["git", "-C", home, "status", "--porcelain", "--", *CORE_PATHS]).stdout
    changed = [l[3:] for l in out.splitlines() if len(l) > 3]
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
    errors=replace, so a staged video can't crash the doctor)."""
    out, in_hunk = [], False
    for l in _run(["git", "-C", repo, "diff", "--cached", "-U0", "--no-renames", "--", path],
                  errors="replace").stdout.splitlines():
        if l.startswith("@@"):
            in_hunk = True
        elif in_hunk and l[:1] == "+":
            out.append(l)
    return out


def check_git_hygiene(repo):
    tracked = _run(["git", "-C", repo, "ls-files", "-ci", "--exclude-standard"]).stdout.split()
    # T-0382: --no-renames, or a staged rename that also adds a secret (R, not A or M) is never scanned
    staged = [f for f in _run(["git", "-C", repo, "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=AM",
                               "-z"]).stdout.split("\0") if f]
    # T-3892: only the lines the change adds (a new file: all of them), so a file that already held one isn't blocked;
    # T-3989: decoded with errors="replace", so a staged video can't crash the doctor
    added = lambda p: "\n".join(l[1:] for l in _staged_added_lines(repo, p))
    secrets = [p for p in staged if (lambda t: c.redact(t) != t)(added(p))]
    bad = [f"ignored but tracked: {', '.join(tracked)}"] if tracked else []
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
        return Result("statusline", *(("PASS", NO_CC) if not shutil.which("claude") else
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
        return Result("deny rules", *(("PASS", NO_CC) if not shutil.which("claude") else ("WARN", "not wired")))
    deny = set(((settings or {}).get("permissions") or {}).get("deny") or [])
    missing = [r for r in manifest.get("deny_added", []) if r not in deny]
    return Result("deny rules", "FAIL" if missing else "PASS",
                  f"missing: {', '.join(missing)}" if missing else f"{len(manifest.get('deny_added', []))} Sampo deny rules present")


def check_rules_symlink(plugin=PLUGIN):
    link = os.path.join(os.path.expanduser("~"), ".claude", "rules", c.RULES_OLD)  # T-5048: installs keep this name
    target = c.rules_path(plugin)
    if not os.path.lexists(link):
        return Result("rules symlink", *(("PASS", NO_CC) if not shutil.which("claude") else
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
    why = smoke.nudge(mission.surfaces(p.root), c.read_meta(p))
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
    ("subagent worktree lifetime (builder lanes)", (2, 1, 311), ["agents/fm-builder.md"], r'isolation "worktree"'),
]


LANE_CLASSES = {"builder": "fm-builder.md", "reviewer": "fm-reviewer.md", "scout": "fm-scout.md"}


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


def check_cc_features(version=None, plugin=PLUGIN):
    """T-0785: WARN naming each Sampo feature in use that the installed Claude Code is too old for (it would
    silently do nothing). `version`: stubbed (tuple); default fmhooks._cc_version(); () = unknown, nothing to compare."""
    if version is None:
        from sampo import hooks as shooks
        version = shooks._cc_version()
    if not version:
        return Result("claude code features", "PASS", "Claude Code version unknown; not compared")
    old = []
    for name, need, globs, pat in CC_FEATURES:
        if version >= need:
            continue
        for g in globs:
            if any(re.search(pat, open(f, encoding="utf-8", errors="replace").read())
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
        # T-3608: --no-native keeps this health check from building and installing the binary the guard's hooks run
        # (install.sh step 7), and the script gets only the names it reads, not the caller's whole environment
        keep = {k: v for k, v in os.environ.items() if k in _INSTALL_ENV or k.startswith("LC_")}
        r = _run([os.path.join(home, "install.sh"), "--no-plugins", "--no-native"], timeout=300,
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
    drops = sum(1 for t in (_read(p + ".dropped") or "").split() if t.isdigit() and now - int(t) < days * 86400)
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
    (fmrecall.replay, 5 captures a run). Ids of the FIXes this call filed."""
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
    try:
        made += recall.replay(p)
    except Exception as e:
        print(f"fm doctor: the failure replay failed: {c.plain(repr(e))[:120]}", file=sys.stderr)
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
    r"using the (?P<library>committed library)"
    r"|working copy of (?P<module>fmguard|sampo\.core) failed[^;]*; (?:using|trying) the committed)")
_FALLBACK_TREES = {"committed library": "committed library (HEAD)", "fmguard": "committed guard (HEAD)",
                   "sampo.core": "committed sampo.core"}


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
        if m and _stale(entry, gone=False):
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


def _fm_commands(plugin=None):
    """{top-level fm command: {its subcommands}} straight from the parser, so the check can't drift from the code.
    `plugin` another tree's plugin folder (a lane's, judged at accept): the verbs that tree's cli.py registers join this
    process's map (with no subcommand list, so any subcommand of a new verb passes), since a verb the lane adds is on its
    parser and not on the running trunk's (2026-12-04: five lanes that add a verb and document it were refused, "`fm X`
    isn't an fm command"). The lane's code is read with ast, never imported or run (a security review: no lane code runs
    outside its sandbox at accept)."""
    import argparse
    from sampo import cli
    out = {}
    for a in cli.build_parser()._actions:
        if isinstance(a, argparse._SubParsersAction):
            for name, sp in a.choices.items():
                out[name] = {n for b in sp._actions if isinstance(b, argparse._SubParsersAction) for n in b.choices}
    if plugin and os.path.realpath(plugin) != os.path.realpath(PLUGIN):
        for verb in _fm_verbs_of(plugin) - set(out):
            out[verb] = set()
    return out


def _fm_verbs_of(plugin):
    """The top-level verbs the cli.py under `plugin` registers: the string first argument of each add(...) call in its
    _build_parser, read with ast (never imported); empty when the file is missing or does not parse. T-10731: and the
    verbs its lib/sampo/verbs/ files declare (verbs.names, the same literals read with ast)."""
    import ast
    from sampo import verbs
    out = set(verbs.names(plugin))
    try:
        with open(os.path.join(plugin, "lib", "sampo", "cli.py"), encoding="utf-8") as f:
            tree = ast.parse(f.read())
    except (OSError, SyntaxError, ValueError):
        return out
    for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_build_parser"):
        for call in (n for n in ast.walk(fn) if isinstance(n, ast.Call)):
            first = call.args[0] if call.args else None
            if isinstance(call.func, ast.Name) and call.func.id == "add" and isinstance(first, ast.Constant) \
                    and isinstance(first.value, str):
                out.add(first.value)
    return out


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


def check_self_docs(home=None, plugin=PLUGIN):
    from sampo.cli import RENAMES as _RENAMES
    """Sampo's own docs vs its code: fm commands named in docs exist, MASTER.md lists every command, skill and
    agent, and README's install flags match install.sh --help."""
    home = home or os.path.dirname(os.path.abspath(plugin))
    cmds, bad = _fm_commands(plugin), []  # a lane's docs are judged by the lane's own parser
    master = c.master_text(home) or ""  # T-2915: MASTER.md and its docs/map shards
    docs = [os.path.join(home, f) for f in ("README.md", "MASTER.md")] + c.map_shards(home) + [c.rules_path(plugin)]
    for d, _, files in os.walk(os.path.join(plugin, "skills")):
        if "playbooks" not in d:  # ported third-party procedures don't talk about fm
            docs += [os.path.join(d, f) for f in files if f.endswith(".md")]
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
    missing = [n for n in sorted(cmds) if n not in listed]
    if missing:
        bad.append("MASTER.md lacks fm " + ", ".join(missing))
    bad += map_shape(home)  # T-2915
    from sampo import cli  # T-1011: fm help's tiers name every command once (a new verb with none passed every check but the suite)
    tiered = [w for _, names in cli.HELP_TIERS for w in names.split()]
    if plugin and os.path.realpath(plugin) != os.path.realpath(PLUGIN):  # T-10652: a lane's new verb is registered by
        tiered += sorted(_fm_verbs_of(plugin) - set(tiered))  # add(name, fn, *, tier=...): its tier comes with it
    if [n for n in sorted(cmds) if n not in tiered]:
        bad.append("fm help's tiers lack " + ", ".join(n for n in sorted(cmds) if n not in tiered))
    bad += [f"fm help's tiers list {n} twice" for n in sorted({w for w in tiered if tiered.count(w) > 1})]
    bad += [f"fm help's tiers: {n} isn't an fm command" for n in sorted(set(tiered) - set(cmds))]
    for kind, folder, strip in (("skill", "skills", ""), ("agent", "agents", ".md")):
        for name in sorted(os.listdir(os.path.join(plugin, folder))) if os.path.isdir(os.path.join(plugin, folder)) else []:
            name = name[:-len(strip)] if strip and name.endswith(strip) else name
            if name not in master:
                bad.append(f"MASTER.md doesn't mention the {kind} {name}")
    bad += [f"MASTER.md doesn't name the module {m}" for m in missing_modules(home, master)]  # T-0491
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
    return Result("self docs", "FAIL" if bad else "PASS", "; ".join(bad[:12]) + (f" (+{len(bad) - 12} more)" if len(bad) > 12
                                                                                  else "") if bad else "docs match the code")


def missing_modules(home, master=None):
    """T-0491, T-2782: plugin/lib/sampo/*.py modules (and fmguard, the one real fm*.py left; the rest are shims)
    MASTER.md never names, as fmX, sampo/X or sampo.X, so its module map keeps up with the code."""
    master = master if master is not None else (c.master_text(home) or "")
    lib = os.path.join(home, "plugin", "lib")
    sub = os.path.join(lib, "sampo")
    names = sorted(f[:-3] for f in (os.listdir(sub) if os.path.isdir(sub) else []) if re.fullmatch(r"[a-z]\w*\.py", f))
    bad = [n for n in names if not re.search(rf"\bfm{n}\b|\bsampo[/.]{n}\b", master)]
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


def check_notify(projects):
    """T-2684: a notify command that failed its last 3 or more deliveries in a row (fm run's alerts go nowhere)."""
    bad, has = [], False
    for p in projects:
        m = c.read_meta(p)
        has = has or bool(m.get("notify"))
        r = m.get("notify_result") or {}
        if m.get("notify") and isinstance(r.get("fails"), int) and r["fails"] >= 3:
            cmd = " ".join(c.plain(str(m["notify"])).split())
            bad.append(f"{p.slug}: `{cmd[:80]}` failed {r['fails']} in a row, last: {c.plain(str(r.get('error')))[:80]}")
    if bad:
        return Result("notify", "WARN", "; ".join(bad) + " (fm notify --test, or fm notify to change it)")
    return Result("notify", "PASS", "deliveries ok" if has else "no notify command")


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
        with open(probe, "a") as f:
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
    get = lambda k: _run(["git", "--git-dir", gd, "config", "--local", "--get", k], timeout=20).stdout.strip()  # noqa: E731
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
        if (os.path.basename(d) != "__pycache__" or not name or budget["pyc"] <= 0
                or p != importlib.util.cache_from_source(src) or os.path.islink(src)):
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
    return ([f"{verb('hooks')} hook {c.plain(e)[:40]}" for e in events]
            + [f"{verb('handlers')} a {c.plain(h.split(' ', 1)[0])[:40]} hook handler "
               f"({c.plain(h.split(': ', 1)[-1])[:60]})" for h in new("handlers") if h.split(" ", 1)[0] not in events]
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
                    why = _stale_pid(path, now) if lock else _torn(path) if n.endswith(".jsonl") else ""
                    kind = "stale lock" if lock else "torn journal"
            except PermissionError:
                what = "lock" if lock else "state file" if state_json else "journal"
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
    return fixed, left


def _fsck_counts(found):
    return ", ".join(f"{n} {k}{'s' if n > 1 else ''}" for k in FSCK_KINDS if (n := sum(f["kind"] == k for f in found)))


def check_fsck(projects=None):
    """T-1667: fm fsck's one line in fm doctor, so /sampo:doctor covers it."""
    try:
        found = fsck(projects)
    except Exception as e:  # the scan failing is a finding, not a crash of doctor
        return Result("fsck", "WARN", f"not run: {e}")
    return Result("fsck", "WARN", f"{_fsck_counts(found)}: fm fsck lists them (--fix removes only the stale locks)") \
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
    return Result("worker confinement", "PASS", f"Landlock {why}: fm code workers write only in their tree" if ok
                  else f"not available ({why}): fm code workers run unconfined, as before")


def check_sandbox():
    """T-3222: which layers confine work here (job, session, landlock, docker); a note, never a failure."""
    from sampo import sandbox
    return Result("sandbox", "PASS", "; ".join(f"{n}: {'live' if ok else 'off'}" for n, ok, _ in sandbox.status())
                  + " (sampo sandbox status says what each confines)")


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
        print(json.dumps({"ok": not left, "findings": left, "fixed": fixed}, indent=2, ensure_ascii=False))
        return 1 if left else 0
    for path in fixed:
        mended = path.endswith(".jsonl")  # T-2731: the one journal repair adds a lost newline; locks are .pid
        print(f"{'mended' if mended else 'removed':<13} {c.plain(path)}: "
              + ("its whole last record got its newline" if mended else "a stale lock"))
    for f in left:  # a hand-edited brief's lane path could hold escape sequences
        print(f"{f['kind']:<13} [{c.plain(f['project'] or 'state')}] {c.plain(f['path'])}: {c.plain(f['detail'])}")
    hints = (["fm fsck --fix removes the stale locks"] if any(f["kind"] == "stale lock" for f in left) else []) + (
        ["the rest is left for a person (fm lane list in its project; a torn ledger: fm verify-ledger)"]
        if any(f["kind"] != "stale lock" for f in left) else [])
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
               check_hook_scripts(), check_state_dir(home, c.state_dir()), check_pinned_clock(), check_lock_probe(c.state_dir()), check_disk(), check_env(settings, manifest),
               check_serve(serve.states()), check_hook_events(), check_plugins(), check_mod_release(home),
               check_supply(claude, accept_supply), check_mcp_transport(claude, c.git_root(os.getcwd())), check_worktree_base(settings), check_model_alias(settings),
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
                check_frontmatter(), check_unloaded_skills()]
    projects = [p for p, _ in c.all_projects()]
    results.append(check_heartbeats(projects))
    results.append(check_stats_fresh(projects))
    results.append(check_notify(projects))
    results.append(check_state_size(projects))
    results.append(check_fsck(projects))
    results.append(check_cut_off_lanes(projects, getattr(c.find_project(os.getcwd()), "slug", None)))
    results.append(check_leftover_procs())
    results.append(check_scratch_leftovers())
    results.append(check_landlock())
    results.append(check_sandbox())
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
    results.append(check_model_backends(here))
    results.append(check_card_calls())
    results.append(check_served_context())
    results.append(check_permission_mode([settings_path, os.path.join(claude, "settings.local.json"),
                                          os.path.join(os.getcwd(), ".claude", "settings.json"),
                                          os.path.join(os.getcwd(), ".claude", "settings.local.json")]))
    results.append(check_lead_window([settings_path, os.path.join(claude, "settings.local.json"),
                                      os.path.join(os.getcwd(), ".claude", "settings.json"),
                                      os.path.join(os.getcwd(), ".claude", "settings.local.json")]))  # T-5962
    if not os.environ.get("FOREMAN_NO_BACKGROUND"):  # T-2643: a test's doctor run never spends real model calls
        results.append(check_model_pins())
    results.append(check_self_fixes(here))
    results.append(check_worlds(here))  # T-2398
    results.append(check_flaky_rates(here))  # T-2657
    results.append(check_idle_stops(here))
    results.append(check_usage_burn())
    results.append(check_release_age(here.root if here else os.getcwd()))  # T-2597
    results.append(check_recordings(here.root if here else os.getcwd()))  # T-3989
    results.append(check_version_skew(c.all_projects()))
    home_p = c.find_project(home)  # T-1998: its active task's in-scope core edits aren't a warning
    tree = os.path.dirname(os.path.abspath(PLUGIN))  # T-3529: the running code's own docs (a lane's, a train's), not the home's
    results += [check_self_docs(tree), check_file_map(tree, os.path.join(tree, "MASTER.md")), check_backup(home), check_validate(home),
                check_git_hygiene(home), check_core_integrity(home, home_p and c.active_brief_fast(home_p)),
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
        return f"removed {len(fsck_fix(fsck())[0])} stale lock(s)"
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
    if args.json:
        print(json.dumps({"ok": ok, "results": [asdict(r) for r in results], "slowest": slowest(results)},
                         indent=2, ensure_ascii=False))
    else:
        for r in sorted(results, key=lambda r: r.status == "FAIL"):  # T-0844: only what needs a look; T-2567: failures
            # print last, next to the verdict, so a failure's signature is the failing check
            if r.status != "PASS" or getattr(args, "verbose", False):
                print(result_line(r))
        if getattr(args, "verbose", False):
            print("\nslowest: " + ", ".join(f"{s['name']} {s['ms']} ms" for s in slowest(results)))
        if fail_hint(ok):  # T-8345: above the verdict, which stays the last line (the summary counts the passes)
            print("\n" + fail_hint(ok))
        print(f"\nfm doctor: {'OK' if ok else 'FAILED'} ({sum(r.status == 'PASS' for r in results)} pass, "
              f"{sum(r.status == 'WARN' for r in results)} warn, {sum(r.status == 'FAIL' for r in results)} fail)")
    if not ok:
        sys.exit(1)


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
