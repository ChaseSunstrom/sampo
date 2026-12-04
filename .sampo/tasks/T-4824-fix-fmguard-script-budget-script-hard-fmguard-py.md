---
id: T-4824
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T18:36:37Z
updated: 2026-11-16T23:16:32Z
builder_model: haiku
base: 78ac8292f94f34b850fd5579a70b2402708af5b8
base_tree: dd6838088069e1587f4dea4d09bceaea14f1f1b8
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-16T22:00:32Z
plan0_scope: []
builder_returned: 2026-11-16T22:08:16Z
lane_stop: merged 2026-11-16T23:07:33Z
verified: strong
lane_verified: 0153400e76d6eb51781b384f1b1e187a0569b654
---
# FIX: fmguard._script_budget/_script_hard (fmguard.py:7201-7217) take…
## Raw request
> FIX: fmguard._script_budget/_script_hard (fmguard.py:7201-7217) take FM_GUARD_SCRIPT_BUDGET/HARD unclamped: '-1' raises ItimerError out of the guard and 'nan' leaves the SIGPROF handler installed with the read untimed (found by T-4820's reviewer): clamp to a positive finite value or fall back to the default; also tighten ScriptReadSpeed's slowdown bound to what the 120-step floor tolerates (about 8 s, test_guard_exec_vectors.py:1115) and have bench_hooks print n/a for a stage with no rows
## Interpretation
fmguard._script_budget and _script_hard read FM_GUARD_SCRIPT_BUDGET and FM_GUARD_SCRIPT_HARD with float() and no bounds: '-1' makes setitimer raise ItimerError out of the guard, 'nan' or 'inf' leave the SIGPROF handler installed with the read untimed. Reading 1: any value that is not a positive finite number falls back to the default (and a huge one is capped), so the guard never raises on its own env and every script read stays timed; plus the two test-side nits the reviewer named: ScriptReadSpeed's slowdown bound tightened to what the 120-step floor tolerates (about 8 s, test_guard_exec_vectors.py ~1115) and bench_hooks printing n/a for a stage with no rows. Chosen. Reading 2: refuse to run with a bad value; ruled out: a guard that raises on its own env fails the hook, which is worse than the default.
## Assumptions (confidence)
## Acceptance criteria
- [x] a budget or hard value of -1, 0, nan, inf or text falls back to the default, so the guard never raises and every script read is timed — verify with `python3 plugin/tests/run.py test_guard_exec_vectors -k script_budget_env`
- [x] ScriptReadSpeed's slowdown bound is what the 120-step floor tolerates, and bench_hooks prints n/a for a stage with no rows — verify with `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed`
## Non-goals
## Approach (options → choice → why)
1) One helper _env_seconds(name, default, cap) used by both: float, then finite and > 0 and ≤ cap, else default. Outcome: one rule, both readers. Fails if a caller relies on 0 meaning 'off' (grep: none does; 0 fell back already through 'or').
2) do less: catch ItimerError at the setitimer call. Fails because nan and inf still leave the read untimed.
Choice 1 (90%): the 10% is a cap too low for a slow runner; cap at 60 s CPU, far above the 2 s default hard read.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test: bad env values raise or leave the read untimed
2. [x] _env_seconds clamps both readers; tighten the bound; n/a in bench_hooks
## Resume here
<!-- auto -->
- 2026-11-16T22:03:24Z step 2/2: _env_seconds clamps both readers; tighten the bound; n/a in bench_hooks
- git: worktree-agent-aa34de1a2cc3c8558; 4 uncommitted: plugin/lib/fmguard.py, plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_guard_exec_vectors.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/bench_hooks.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_bench_hooks.py
## Docs impact
none: the docstrings in fmguard.py carry it.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k script_budget_env` → ✗ exit 1 · Ran 2 tests in 2.6s (1 jobs, 8 at a time; slowest: ScriptBudgetEnv 0s; cpu 2.5 s) / FAILED (1 classes: test_guard_exec_vectors.ScriptBudgetEnv) [ran] [tree 2106768322d1] [world c30dcdb9a4] (2026-11-16T22:02:40Z)
- (step 2) `python3 plugin/tests/run.py test_guard_exec_vectors -k script_budget_env` → ✗ exit 1 · Ran 2 tests in 0.9s (1 jobs, 8 at a time; slowest: ScriptBudgetEnv 0s; cpu 0.7 s) / FAILED (1 classes: test_guard_exec_vectors.ScriptBudgetEnv) [ran] [tree cc068b82da03] [world c30dcdb9a4] (2026-11-16T22:03:20Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k script_budget_env` → exit 0 · Ran 2 tests in 0.9s (1 jobs, 8 at a time; slowest: ScriptBudgetEnv 0s; cpu 0.8 s) / OK [ran] [tree 0759a93b4be8] [world c30dcdb9a4] (2026-11-16T22:04:08Z)
- (step 2) `python3 plugin/tests/run.py test_guard_exec_vectors -k script_budget_env` → exit 0 · Ran 2 tests in 0.8s (1 jobs, 8 at a time; slowest: ScriptBudgetEnv 0s; cpu 0.7 s) / OK [ran] [tree 0759a93b4be8] [world c30dcdb9a4] (2026-11-16T22:04:11Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed` → exit 0 · Ran 9 tests in 20.4s (1 jobs, 8 at a time; slowest: ScriptReadSpeed 20s; cpu 20.0 s) / OK [ran] [tree 0759a93b4be8] [world c30dcdb9a4] (2026-11-16T22:04:33Z)
- (step 3) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed` → exit 0 · Ran 9 tests in 19.8s (1 jobs, 8 at a time; slowest: ScriptReadSpeed 19s; cpu 19.3 s) / OK [ran] [tree 0759a93b4be8] [world c30dcdb9a4] (2026-11-16T22:04:55Z)
- (step 4) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 3 tests in 5.4s (2 jobs, 8 at a time; slowest: NoBackground 2s, ScriptReadSpeed 0s; cpu 5.3 s); 19 more green in the cache / OK [ran] [tree 0759a93b4be8] [world c30dcdb9a4] (2026-11-16T22:05:25Z)
- (step 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 22 tests in 15.2s (16 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 15s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 4s, Modules.test_a_hook_run_records_the_plugin_files_its_process_imported 3s; cpu 89.2 s) / OK [ran] [tree 0759a93b4be8] [world c30dcdb9a4] (2026-11-16T22:06:01Z)
- (step 5) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 122 tests in 20.1s (61 jobs, 8 at a time; slowest: RenameAliases 5s, Ship 4s, Looking 3s; cpu 43.2 s; waited 7 s of 20 s wall for a slot (33%), 7 s summed over jobs); 503 more green in the cache / OK [ran] [tree 0759a93b4be8] [world c30dcdb9a4] (2026-11-16T22:07:54Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors -k script_budget_env` → exit 0 · Ran 2 tests in 0.8s (1 jobs, 8 at a time; slowest: ScriptBudgetEnv 0s; cpu 0.6 s) / OK [ran] [tree 1abe1111aa09] [world c30dcdb9a4] (2026-11-16T23:13:33Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_exec_vectors -k ScriptReadSpeed` → exit 0 · Ran 9 tests in 21.1s (1 jobs, 8 at a time; slowest: ScriptReadSpeed 20s; cpu 20.4 s) / OK [ran] [tree 1abe1111aa09] [world c30dcdb9a4] (2026-11-16T23:13:33Z)
- (audit edge) `review: one fm-reviewer pass approved (a LOW, max(hard, budget), noted); the train 1116k gate passed the landed tree` → an empty, negative, NaN, inf or huge FM_GUARD_SCRIPT_* falls back to the default or caps at 60 s, and the guard never raises on its own env [tree 1abe1111aa09] (2026-11-16T23:13:33Z)
- (audit adversary) `review: one fm-reviewer pass approved (a LOW, max(hard, budget), noted); the train 1116k gate passed the landed tree` → the env is the operator's own; a hostile value now yields a timed read, never an untimed one [tree 1abe1111aa09] (2026-11-16T23:13:33Z)
- (audit self) `review: one fm-reviewer pass approved (a LOW, max(hard, budget), noted); the train 1116k gate passed the landed tree` → no findings [tree 1abe1111aa09] (2026-11-16T23:13:33Z)
## Log
- 2026-11-16T18:36:37Z created
- 2026-11-16T21:59:57Z set tier=S
- 2026-11-16T21:59:59Z planned: it has criteria and steps
- 2026-11-16T22:00:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4824.builder.md
- 2026-11-16T22:00:32Z focused
- 2026-11-16T22:00:32Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-16T22:08:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-16T23:07:33Z merged worktree-agent-aa34de1a2cc3c8558 in merge train
- 2026-11-16T23:12:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa34de1a2cc3c8558
- 2026-11-16T23:13:00Z focused
- 2026-11-16T23:13:43Z done
- 2026-11-16T23:16:32Z verified: the full suite is green on 7940228aa, which contains 0153400e7
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4137 [FIX S, active, 3 steps] FIX: CI flake: test_speed_promises.Live.test_the_hook_budgets_hold_in_the_live_bench…
- research T-1846-review: Verdict: changes needed.** The adversary question you asked has a clean answer. The resource-exhaustion and error-handling findings below are rea…
- research T-1850-review: Verdict: approve with nits.** `bench()` matches the data shape of the records. I found no crash from real `fm code bench` output. The three real …
- decision 2026-11-16: [costly] T-4758: a script the command guard cannot read to the end within its hard budget is refused outright, instead of allowed after a word scan
## Close fields
CHANGELOG: FM_GUARD_SCRIPT_BUDGET and FM_GUARD_SCRIPT_HARD fall back to the default on a value that is not a positive finite number and cap a huge one at 60 s, so the guard never raises on its own env and every script read stays timed; bench_hooks prints n/a for a stage with no rows (T-4824).
TITLE: Clamp FM_GUARD_SCRIPT_* to a positive finite value; n/a for empty bench stages (T-4824)
LESSON: an env-driven timer is validated before it is armed: a value the timer API rejects or can't disarm falls back to the default, never raises or skips the timing.
NUMBERS: none: a clamp and a test bound, no runtime metric.
DOCS: none: the docstrings in fmguard.py carry it.
WHY-NOT-CAUGHT: no test fed the guard a bad budget value; ScriptBudgetEnv now does.
## Measurements
none: a clamp and a test bound, no runtime metric.
## Why not caught
no test fed the guard a bad budget value; ScriptBudgetEnv now does.
## Lessons
- an env-driven timer is validated before it is armed: a value the timer API rejects or can't disarm falls back to the default, never raises or skips the timing
## Plan gaps
- failed first: step 1 Failing test: bad env values raise or leave the read untimed
- failed first: step 2 _env_seconds clamps both readers; tighten the bound; n/a in bench_hooks
## Files touched
- plugin/tests/test_guard_exec_vectors.py
- plugin/lib/fmguard.py
- plugin/tests/bench_hooks.py
- plugin/tests/test_bench_hooks.py
