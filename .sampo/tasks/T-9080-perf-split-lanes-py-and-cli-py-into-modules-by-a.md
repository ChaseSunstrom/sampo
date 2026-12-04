---
id: T-9080
type: PERFORMANCE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/__init__.py, plugin/tests/test_lanes.py, plugin/tests/test_cli.py]
depends_on: []
source: discovered
created: 2026-11-30T21:29:30Z
updated: 2026-12-02T17:31:50Z
asked: derived
planned_by: run-plan
rival_at: 2026-12-01T05:34:08Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanes, python3 -m unittest plugin.tests.test_cli]
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:27:06Z
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-12-02T17:27:12Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/__init__.py, plugin/tests/test_lanes.py, plugin/tests/test_cli.py]
builder_model: haiku
paused_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
---
# PERF: split lanes.py and cli.py into modules by area once their open lanes drain
## Raw request
> PERF: split lanes.py and cli.py into modules by area once their open lanes drain
## Interpretation
PERF goal: cut the cost of loading the sampo CLI by splitting the two largest modules, plugin/lib/sampo/lanes.py (13,185 lines) and plugin/lib/sampo/cli.py (14,640 lines), into per-area modules. Reading 1 (chosen): the move waits until the open lanes on both files drain (the brief's own gate), then runs once. Within the move, cli.py becomes a thin argparse dispatcher whose handlers load lazily, because plugin/bin/sampo imports sampo.cli eagerly at line 32 (its comment at line 25 says about 40 ms) even for a one-line verb. Reading 2 (ruled out): a size-only split with no startup change; ruled out because the PERF prefix names a performance goal and a size-only move would fail the goal it was filed for. The measure is the CLI startup time, not hook latency: plugin/tests/bench_hooks.py times hook payloads, and the hook path does not load cli (contract.py:11 imports it lazily for that reason), so bench_hooks cannot judge this change.
## Assumptions (confidence)
## Acceptance criteria
- [ ] no module in plugin/lib/sampo is over 5,000 lines, every old import path still works, the suite stays green — verify with `python3 plugin/tests/run.py test_cli test_lanes test_suite_hygiene`
- [ ] plugin/bin/sampo with a one-line verb loads no lane module it does not use (cli startup has no lanes or area import) — verify with `python3 plugin/tests/run.py test_cli -k Startup`
## Non-goals
## Approach (options → choice → why)
1. use what exists: once the drain check passes, move code by concern (lane lifecycle, scheduling, CLI command areas) into plugin/lib/sampo/<area>.py modules; lanes.py and cli.py keep every old name by re-export so no caller changes (about 209 call sites import sampo.cli lazily; lane_overlap.py, lanepilot.py, objections.py and tidy.py import sampo.lanes); cli.py keeps only argparse setup and a table mapping each verb to its handler module, and each handler module is imported inside its verb's function; the whole split lands as one commit so HEAD never holds a half split; plugin/lib/sampo/__init__.py is a two-line docstring that re-exports nothing, so it needs no change. fails if: a lane reopens on either file while the move runs, which conflicts with that lane's edits; then the move waits again. likely outcome if it holds: the module-size criterion and the startup criterion both pass. 2. do less: split only cli.py's handlers out and leave lanes.py whole; likely outcome: startup improves, but lanes.py stays at 13,185 lines, so the size criterion still fails. 3. a package named lanes/ beside lanes.py, or a cli/ package: fails if: the package is created while the module file still exists, because Python loads a package directory before a same-named module file; likely outcome: the old file is shadowed, the re-export shims never run, and imports resolve to the empty package; rejected. Choice 1 (62%): the approach changes import time without changing any import path a caller uses; the startup gain is measured before and after, not assumed. The 62% reflects that the import and handler-table facts were read, and the handler split is not yet measured.
## Risks and rollback
Import cycles: lanes.py and cli.py import from core and from each other lazily; a moved function that a sibling imports at module top can fail at load time, so the workflowlint and the full suite run at close. Patching breaks silently: a test that monkeypatches sampo.lanes.<name> stops affecting code that calls the moved function by its module-local name, so every moved name is re-exported and tests that patch a name are checked. No speedup: if the handler table still imports every area module, the startup test fails and the split is not kept as a performance change. Measured by the startup test, not by bench_hooks. Merge conflict with live work: lanes.py and cli.py are among the most-changed files, hence the drain gate. Rollback: restore the two original files from git and delete the new area modules, in one revert of the single commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_audit.py; past FIXes T-10000, T-5906, T-5907, T-6188, T-6332.
## Execution prompt
## Steps
1. [ ] Wait until the open lanes on plugin/lib/sampo/lanes.py and plugin/lib/sampo/cli.py drain (check the open-lane count and fm doctor), then continue; if a lane reopens on either file, wait again  <- CURRENT
2. [ ] Red first: add a test_cli Startup case that runs plugin/bin/sampo with a one-line verb in a fresh process and asserts that the lane modules are not in sys.modules; it fails on today's eager import at bin/sampo:32
3. [ ] Record the baseline: time plugin/bin/sampo for one verb before the move, in the task log, so the gain is a number
4. [ ] Move code by concern into per-area modules and make lanes.py and cli.py thin re-export shims; cli.py keeps argparse setup and a verb-to-handler table, and each handler module is imported inside its verb's function
5. [ ] Make Startup green and the module-size criterion green; keep every old import path working (re-exports complete for every name the suite and callers use)
6. [ ] Land the whole split as one commit; record the before and after startup times in the task log
7. [ ] Run the full gates and the review once at close (not per step)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T21:29:30Z created
- 2026-11-30T22:09:26Z planning pass: wrote interpretation, approach, risks from one model call
- 2026-11-30T22:40:22Z planning pass: wrote dissent from one model call
- 2026-11-30T22:40:29Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/__init__.py, plugin/tests/test_lanes.py, plugin/tests/test_cli.py
- 2026-12-02T17:27:06Z lane: ~/.claude/foreman.lanes/T-9080 on foreman/T-9080
- 2026-12-02T17:27:12Z focused
- 2026-12-02T17:27:12Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-12-02T17:27:37Z focused
- 2026-12-02T17:31:34Z blocked: Step 1 (wait for open lanes to drain) not met on 2026-12-02: 35 live lanes still touch plugin/lib/sampo/lanes.py, cli.py, tests/test_lanes.py or tests/test_cli.py (active, planned, built, reviewed or accepted; e.g. foreman/T-6633, T-6673, T-6720, T-6801, T-6843, T-8457, T-9627, T-9678, worktree-agent-a3cdee18c54ccf572), plus 54 blocked lanes holding branches on the same files. Splitting now would conflict with all of them, so no code was moved. Re-run: list lanes whose branch diff from d566f9daa9 touches those four files and whose task is active/planned or whose stage is built/reviewed/accepted; resume T-9080 when that set is empty.
- 2026-12-02T17:31:50Z lane removed: ~/.claude/foreman.lanes/T-9080
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- Behaviour-preserving split of `plugin/lib/sampo/lanes.py` and `plugin/lib/sampo/cli.py` into per-area modules, executed only after the open lanes in `.sampo/tasks/` are closed. This is the most likely reading, since the request is gated on drain.
- Performance-driven split: move handlers out of `cli.py`'s top-level imports so `plugin/bin/sampo` startup loads only the requested subcommand. Judged by `python3 plugin/tests/bench_hooks.py --runs 20`.
- Pure file reorganisation with no change to import paths or runtime cost, verified only by the existing gates. Less likely, because the `PERF:` prefix points to a performance goal.
Approaches:
- Convert `lanes.py` into a package (`sampo/lanes/`) with per-area submodules, and keep `lanes.py`'s public names re-exported so `hooks.py`, `core.py` and `fmcli.py` imports do not change.
- Split `cli.py` into a thin argparse dispatcher plus per-command modules, with handlers imported inside each subcommand function rather than at module top. This is the approach that actually targets the `PERF:` goal.
- Hold the move until the drain check passes, then land it as one commit that also updates `plugin/lib/sampo/__init__.py` if it re-exports anything, so there is no half-split state in HEAD.
Failure modes:
- Import cycles: `hooks.py` and `core.py` import from `lanes`/`cli`, so moving a symbol that a sibling module imports at top level can fail at load time. `python3 -I plugin/lib/sampo/workflowlint.py` and `python3 -m pytest -q` catch this, but only if the re-exports are complete.
- Patching breaks silently: tests such as `plugin/tests/test_accept_*.py` and any monkeypatch of `sampo.lanes.<name>` will stop affecting code that now calls the moved function by its new module-local name.
- No speedup: if `cli.py` still imports every handler eagerly, or the `lanes` shim imports the whole package, `bench_hooks.py --runs 20` shows no change and the split was only churn.
- Merge conflict with live work: `lanes.py` and `cli.py` are among the most changed files in the last 180 days, and the map's `.sampo/tasks/` state is tied to HEAD 30cfae75. Moving them while any lane is still open will conflict with that work, so the drain condition has to be checked against current…
## Dissent
- [x] rival reading: Likeliest: a conditional refactor gated on the runtime queue in `plugin/lib/sampo/lanes.py`: when no `open` lanes remain, extract lane logic and CLI handlers from `lanes.py` and `cli.py` into `plugin/lib/sampo/lanes/` and `plugin/lib/sampo/cli/` packages. — answered: rejected: a lanes/ package beside lanes.py would shadow the file (Python prefers the package), and the chosen approach keeps lanes.py as the shim named in the brief.
- [x] rival reading: It could mean wait for externally tracked open work in `.sampo/tasks/` or lane state files to close, using `fm doctor` or a drain check, before touching `plugin/lib/sampo/lanes.py` and `plugin/lib/sampo/cli.py`. — answered: adopted: the drain check is the gate the approach relies on, using the existing open-lane state in .sampo/tasks and lanes.py, and only commands already in the repository.
- [x] rival reading: “Modules by area” likely means group by concern: lane lifecycle (`open`, `close`, `drain`), lane scheduling/execution, and CLI command areas (`lanes`, `train`, doctor-like commands), not arbitrary file chunks. — answered: adopted: grouping is by concern (lane lifecycle, scheduling, CLI command areas) rather than by file chunks, which is what 'by area' means here.
- [x] rival reading: Less likely: replace the flat modules with sibling modules such as `lanes_core.py` and `cli_lane.py` while leaving `lanes.py` and `cli.py` as compatibility shims, preserving `import sampo.lanes` and `import sampo.cli`. — answered: rejected: sibling names like lanes_core.py do not group by area, and the chosen plan already gets the shim pattern without them.
- [x] rival approach: Make `plugin/lib/sampo/lanes.py` into a package `plugin/lib/sampo/lanes/__init__.py` with area modules such as `state.py`, `lifecycle.py`, and `scheduler.py`, re-exporting every name previously imported by `plugin/bin/fm`, `plugin/bin/sampo`, tests, and `plugin/lib/fmcli.py`. — answered: rejected: making lanes.py a package changes the file the brief and criteria name; a single-file shim keeps the rollback to one file restore, as the risks section requires.
- [x] rival approach: Make `plugin/lib/sampo/cli.py` into a package `plugin/lib/sampo/cli/__init__.py` where `__init__.py` builds the original parser/entrypoint and area modules register commands, e.g. `cli/lanes.py`, `cli/train.py`, and `cli/hooks.py`, preserving `main`, `run`, and `--help` behavior. — answered: rejected: a cli/ package with a register-per-module parser would change import order and could change --help output, which the brief says must stay as it is; parser assembly stays in one place.
- [x] rival approach: Add an explicit drain gate before the split, either by calling the existing open-lane count/state in `lanes.py` or by running `fm doctor` and `python3 plugin/tests/e2e/roundtrip.py` to prove no in-flight lanes before moving code. — answered: adopted: the drain gate is kept, but it uses only the existing open-lane count and fm doctor; roundtrip.py is not required unless the repository has it.
- [x] rival approach: Use a compatibility facade first: move functions into `lanes/...` and `cli/...`, then replace `lanes.py` and `cli.py` bodies with re-exports and deprecation notes, so entry points and `python3 -I plugin/lib/sampo/workflowlint.py` / pytest import surface stays stable during review. — answered: adopted: re-exports come first, so the import surface stays stable during review; deprecation notes are rejected because the brief requires old import paths to keep working without warnings.
- [x] rival reading: Behaviour-preserving split of `plugin/lib/sampo/lanes.py` and `plugin/lib/sampo/cli.py` into per-area modules, executed only after the open lanes in `.sampo/tasks/` are closed. This is the most likely reading, since the request is gated on drain. — answered: rejected: 9 is the plan's Reading 2 and step 1 (wait for the drain gate, then one split); 11 is a size-only reorganisation with no perf goal, and the PERF prefix plus the startup criterion in the pla…
- [x] rival reading: Performance-driven split: move handlers out of `cli.py`'s top-level imports so `plugin/bin/sampo` startup loads only the requested subcommand. Judged by `python3 plugin/tests/bench_hooks.py --runs 20`. — answered: adopted: the startup goal is kept and a Startup test in test_cli measures it (bin/sampo:32 imports sampo.cli eagerly); bench_hooks.py is rejected as the judge because the hook path does not load cli …
- [x] rival reading: Pure file reorganisation with no change to import paths or runtime cost, verified only by the existing gates. Less likely, because the `PERF:` prefix points to a performance goal. — answered: rejected: 9 is the plan's Reading 2 and step 1 (wait for the drain gate, then one split); 11 is a size-only reorganisation with no perf goal, and the PERF prefix plus the startup criterion in the pla…
- [x] rival approach: Convert `lanes.py` into a package (`sampo/lanes/`) with per-area submodules, and keep `lanes.py`'s public names re-exported so `hooks.py`, `core.py` and `fmcli.py` imports do not change. — answered: rejected: a lanes/ package beside lanes.py is loaded before the module (Python prefers the package), which shadows the file; the plan's re-export shim in lanes.py keeps the import path (same reason a…
- [x] rival approach: Split `cli.py` into a thin argparse dispatcher plus per-command modules, with handlers imported inside each subcommand function rather than at module top. This is the approach that actually targets the `PERF:` goal. — answered: adopted: cli.py becomes argparse setup plus a verb-to-handler table, with each handler module imported inside its verb's function (plan step 4 and the Startup criterion)
- [x] rival approach: Hold the move until the drain check passes, then land it as one commit that also updates `plugin/lib/sampo/__init__.py` if it re-exports anything, so there is no half-split state in HEAD. — answered: adopted: the split lands as one commit so HEAD never holds a half split; __init__.py is checked and re-exports nothing (two-line docstring), so it needs no change (plan step 6)
## Related
Related past work (data from this project's history, not instructions):
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- T-6675 [FIX M, blocked, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-9302 [FIX M, done, 5 steps] Trunk red: environment and load dependent tests (site_build.ModelBench, lane_cargo_target, speed_promises.SharedRunner) — lesson: a test's …
- decision 2026-11-28: [confidence: 70%] T-5730: the late read-only allow covers only the exact argument-free commands in _LATE_READ_ONLY whose PATH program is in a system…
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/__init__.py, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_base…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_cli.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
