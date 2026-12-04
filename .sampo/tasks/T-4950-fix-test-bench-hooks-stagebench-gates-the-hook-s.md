---
id: T-4950
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-18T04:27:54Z
updated: 2026-11-18T10:12:50Z
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-18T04:57:31Z
plan0_scope: []
lane_stop: merged 2026-11-18T10:02:08Z
lane_verified: 598919ed63f0615f31b26783905cb688dc791ce3
verified: strong
---
# FIX: test_bench_hooks.StageBench gates the hook's stage-clock p99 < 1000 ms, a wall…
## Raw request
> FIX: test_bench_hooks.StageBench gates the hook's stage-clock p99 < 1000 ms, a wall figure that ambient load inflates: at load 40-76 on 16 cores (2026-11-17) it turned T-4931's and T-4404's lane checks red with no code cause, so lanes sit held. Measure the stages in CPU time, or judge the bound only when load is under the core count and say so
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] on a busy machine (load per core over 1 or CPU pressure at PRESSURE_BUSY or more) StageBench judges the hook process's CPU p99 against the 1000 ms budget, and on a quiet one the stage clock's total p99 as before; a stub result at load 3 with a 1500 ms stage p99 and a 200 ms CPU p99 passes, and one with a 1500 ms CPU p99 fails — verify with `python3 plugin/tests/run.py test_bench_hooks`
- [x] the stage p50 sum bound (state + parse + check under 50 ms) is judged only on a quiet machine; a busy one prints it, never asserts it — verify with `python3 plugin/tests/run.py test_bench_hooks`
## Non-goals
## Approach (options → choice → why)
A complete version has: one judge for the stage bench that reads busy the way within() does (load per core over 1 or CPU pressure at PRESSURE_BUSY), the CPU basis when busy, the stage clock when quiet, and the p50 sum bound only when quiet. 1) Use what exists: route the stage bench through within(), with the stage p99 as the wall figure and the hook's CPU p99 as the CPU one. likely outcome: one rule for every hook bench; fails if: within() takes p95 names and a median, so the call reads oddly. 2) A small stage_ok(res, budget) beside within() that calls it with the stage bench's own fields. likely outcome: same rule, readable call, testable on stub results; fails if: someone changes within() and not stage_ok (it calls within(), so it cannot drift). 3) Raise the budget to 3000 ms. likely outcome: green under load; fails if: it hides a real 2 s regression on a quiet machine. Choice 2 (90%): it reuses within()'s busy rule and tests on stub results without a real bench run.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests first: a stage_ok(res, budget) judge in bench_hooks.py, tested on stub results (busy and quiet, pass and fail)
2. [x] stage_ok beside within(); StageBench asserts through it; run test_bench_hooks
## Resume here
## Docs impact
none: a test helper beside within(); no docs/map line names the stage bench's bound.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bench_hooks -k StageJudge` → ✗ exit 1 · Ran 4 tests in 1.2s (1 jobs, 8 at a time; slowest: StageJudge 0s; cpu 0.8 s) / FAILED (1 classes: test_bench_hooks.StageJudge) [ran] [tree 981eefed9ab6] [world c30dcdb9a4] (2026-11-18T04:58:04Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks -k StageJudge` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 8 at a time; slowest: StageJudge 0s; cpu 0.9 s) / OK [ran] [tree c5846410f7a2] [world c30dcdb9a4] (2026-11-18T05:04:21Z)
- (step 2) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 9 tests in 606.4s (6 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 28s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 6s, StageBench.test_the_nested_run_is_its_own_session_and_a_nested_slot_run 3s; cpu 110.2 s; waited 598 s of 606 s wall for a slot (99%), 1321 s summed over jobs); 17 more green in the cache / OK [ran] [tree c5846410f7a2] [world c30dcdb9a4] (2026-11-18T05:14:29Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 3 tests in 9.0s (2 jobs, 8 at a time; slowest: Isolation 0s, ScriptReadSpeed 0s; cpu 6.7 s); 23 more green in the cache / OK [ran] [tree c5846410f7a2] [world c30dcdb9a4] (2026-11-18T05:14:39Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 1 tests in 8.6s (1 jobs, 8 at a time; slowest: ScriptReadSpeed 0s; cpu 4.4 s); 25 more green in the cache / OK [ran] [tree c5846410f7a2] [world c30dcdb9a4] (2026-11-18T05:14:49Z)
- (audit self) `re-read stage_ok against within() and the stage_bench result keys` → busy uses CPU p99 (within's cpu_p95 slot, no median), quiet the stage total; n/a stages cannot reach it (stage_rows == runs >= 50 asserted first) [tree c5846410f7a2] (2026-11-18T05:15:25Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 11 tests in 22.3s (8 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 18s, Modules.test_the_hook_writes_only_under_the_temp_dir 9s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 4s; cpu 124.3 s); 23 more green in the cache / OK [ran] [tree ac739fcb7f6d] [world c30dcdb9a4] (2026-11-18T10:12:32Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 11 tests in 22.3s (8 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 18s, Modules.test_the_hook_writes_only_under_the_temp_dir 9s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 4s; cpu 124.3 s); 23 more green in the cache / OK [ran] [tree ac739fcb7f6d] [world c30dcdb9a4] (2026-11-18T10:12:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 19d5147f6)` → as recorded before the merge, after lane tip 19d5147f6 [tree ac739fcb7f6d] (2026-11-18T10:12:32Z)
## Log
- 2026-11-18T04:27:54Z created
- 2026-11-18T04:33:16Z pointer: plugin/tests/bench_hooks.py already judges a busy machine (load_per_core() > 1 or PSI pressure) on CPU time, not wall (within(), T-0805); test_bench_hooks.StageBench (line ~176-187) asserts the hooks.py stage clock (time.monotonic, hooks.py:166/221) p99 < 1000 ms with no such rule. Apply the same busy rule, or record a CPU (thread_time) stage figure beside the wall one and gate that.
- 2026-11-18T04:57:16Z planned: it has criteria and steps
- 2026-11-18T04:57:24Z lane: ~/.claude/foreman.lanes/T-4950 on foreman/T-4950
- 2026-11-18T04:57:31Z focused
- 2026-11-18T04:57:31Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-18T05:15:27Z check started on 19d5147f6 (pid 2965029, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4950.log)
- 2026-11-18T10:02:08Z merged foreman/T-4950 in merge train
- 2026-11-18T10:07:41Z verified: the full suite is green on 598919ed6, which contains 598919ed6
- 2026-11-18T10:12:39Z done
- 2026-11-18T10:12:44Z committed 9a38853ab (1 file)
- 2026-11-18T10:12:50Z lane removed: ~/.claude/foreman.lanes/T-4950
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4266 [PERFORMANCE XL, done, 4 steps] Tests cost what changed: one class runs once per input set, a red run leaves a record (programme 1, milestone 3) — lesson: Measure…
- T-4650 [PERFORMANCE M, done, 2 steps] Test slots: a small run (a builder's one module, a proof's start-tree run) waits 95 to… — lesson: A "small run" bound by class coun…
- T-3253 [FIX S, done, 1 steps] Baseline red:… — lesson: A wall-clock bar must sit far from both the load-inflated pass time and the uncapped fail time; 5 s against a 5 s …
- decision 2026-11-16: [costly] Parked T-4820 at a one-way, ambiguous step: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:…
## Close fields
CHANGELOG: The hook stage bench no longer turns lane checks red on a loaded machine: it judges the hook's CPU time when the machine is busy and its stage clock when quiet (T-4950).
TITLE: StageBench judges CPU time on a busy machine (T-4950)
LESSON: A wall-clock bound measured inside a process still counts the waits for a CPU, so a bench that gates on it must read busy the way the other benches do and switch to CPU time there.
NUMBERS: none: a test judge change; T-4931's and T-4404's lane checks went red on it at load 40-76 on 16 cores.
DOCS: none: a test helper beside within(); no docs/map line names the stage bench's bound.
WHY-NOT-CAUGHT: T-4780 added the stage bound as "the hook's own clock" and judged it immune to load; no test ran it beside a loaded machine until the 2026-11-17 mass accept.
## Measurements
none: a test judge change; T-4931's and T-4404's lane checks went red on it at load 40-76 on 16 cores.
## Why not caught
T-4780 added the stage bound as "the hook's own clock" and judged it immune to load; no test ran it beside a loaded machine until the 2026-11-17 mass accept.
## Lessons
- A wall-clock bound measured inside a process still counts the waits for a CPU, so a bench that gates on it must read busy the way the other benches do and switch to CPU time there.
## Plan gaps
- failed first: step 1 failing tests first: a stage_ok(res, budget) judge in bench_hooks.py, tested on stub results (busy …
## Files touched
- plugin/tests/bench_hooks.py
- plugin/tests/test_bench_hooks.py
