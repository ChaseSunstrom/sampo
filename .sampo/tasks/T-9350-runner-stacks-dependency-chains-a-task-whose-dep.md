---
id: T-9350
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/lanes.py, plugin/tests/test_serve.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T08:44:26Z
updated: 2026-12-03T05:58:57Z
asked: derived
lane_branch: foreman/T-9350
base: fe0e0cbcdf44de6c693012a2358cfcd0df9212af
base_tree: 4193910aa2a34a95165e528dce9a27bf308a6c68
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T08:27:41Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/lanes.py, plugin/tests/test_serve.py, plugin/tests/test_lanes.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T09:27:58Z, run_unfinished@2026-12-02T17:15:42Z]
run_kept: ~/.claude/foreman.lanes/T-9350
resume_model: sonnet
builder: 2026-12-03T05:58:57Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Runner stacks dependency chains: a task whose dependencies all have finished, unlanded lanes reaching one tip starts on that tip (lanes.stack_base) instead of waiting as deps open, so a chain builds while its first link waits for a train
## Raw request
> Runner stacks dependency chains: a task whose dependencies all have finished, unlanded lanes reaching one tip starts on that tip (lanes.stack_base) instead of waiting as deps open, so a chain builds while its first link waits for a train
## Interpretation
Reading 1 (chosen): the runner's pool gate holds a dependent while any depends_on task is open, even when its dependencies' finished, unlanded lanes already reach one tip. Make the runner's gate stack-aware: a dependency that the stack tip covers no longer holds the task, while building or unreported dependencies still do. The gate sites are serve.py:903 (free() calls c.open_deps), serve.py:910 (_open_dep holds the head), serve.py:1559 and 1626 (the held-back trace says deps open) and serve.py:3238 (waits on X (open); skipped). Reading 2 (ruled out): change lanes.stack_base or builder_brief. Ruled out because the stacking rule already exists (lanes.py:6956 stack_base, T-5725) and lanes.brief_ready already uses it (lanes.py:6410), and builder_brief already bases a lane on the stack tip (lanes.py:7701). grep finds no stack call in serve.py, so only the runner's gate is missing it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a dependent whose dependency's finished, unlanded lane reaches one tip is picked by the runner's pool — verify with `python3 plugin/tests/run.py test_serve -k StackedRunnerStart`
- [ ] a dependent whose dependency is still building waits and is named as building, not as stacked — verify with `python3 plugin/tests/run.py test_serve -k StackedRunnerStart`
- [ ] the existing pool classes stay green — verify with `python3 plugin/tests/run.py test_serve -k FreeFill`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: in serve._batch (serve.py:883) call lanes.stack_base per candidate, memoized per pick as brief_ready does (lanes.py:6389 stk), and drop only its stack[2] tips from c.open_deps; building and unreported deps still hold. Fails if: stack_base's git reads (one status, one log per dependency) slow a pool pick with many candidates, or a stacked dependent's files overlap its dependency (the file gate _file_blocked, serve.py:1012, still applies, so that case is not a fail). Likely outcome: a chain's second link starts on the first link's tip in the same pick. 2. Copy the rule into serve.py: its own finished-lane and tip check. Fails if: it drifts from stack_base's building, unreported and split rules (T-6555 uncommitted work, T-5725 split tips) and starts a dependent on a dirty or split lane. Likely outcome: duplicate logic and wrong starts. 3. Do less: change only the head hold at serve.py:910, leaving free() at serve.py:903. Fails if: a non-head dependent is still skipped by free(), so the chain waits for the next pick. Likely outcome: one link per pick, and the chain still waits on the train. Choice 1 (70%): it reuses the T-5725 rule that brief_ready already trusts, touches one gate, and the per-pick memo bounds the git cost to one call per candidate; option 2 would fork the rule, option 3 fixes only the head.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py; past FIXes T-5906, T-5907, T-6332, T-6399, T-6409.
## Execution prompt
## Steps
1. [ ] Red first: add class StackedRunnerStart to plugin/tests/test_serve.py beside UnlandedShare (line ~931) on the LaneFiles fixture. Dependency A: a committed unlanded lane, a builder_returned stamp, status active. Dependent B: planned, depends_on A, scope disjoint from A. Assert _batch(p, B, ...) picks B. Second case: A with no return stamp, B waits with the text 'still building'. Run python3 plugin/tests/run.py test_serve -k StackedRunnerStart and confirm the pick case is red (B skipped as deps open at serve.py:903).  <- CURRENT
2. [x] In plugin/lib/sampo/serve.py add a helper beside _open_dep (line 876): open = c.open_deps(b, by_id); when open, sb = lanes.stack_base(p, b, briefs) memoized per pick, and return the open deps minus sb.stack[2] (or all of them when sb.stack is None). Use it in free() (line 903), the head hold (line 910) and the held-back trace (line 1626). Leave core.open_deps (core.py:6748) unchanged.
3. [x] Assert the dependent's lane is based on A's tip: builder_brief (lanes.py:7701) takes the stack; if the lane is based on main, fix it in builder_brief only, never in stack_base.
4. [x] Regress: python3 plugin/tests/run.py test_serve -k FreeFill, -k HeadYields, -k PlanGate, and python3 plugin/tests/run.py test_lane_brief -k DirtyDepNotStacked. Time one pool pick before and after (speed standing) and put both numbers in the log.
5. [x] Run plugin/bin/sampo check --affected on serve.py, lanes.py and the two test files.
## Resume here
<!-- auto -->
- 2026-12-02T08:38:16Z step 5/5: Run plugin/bin/sampo check --affected on serve.py, lanes.py and the two test files.
- git: foreman/T-9350; 3 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, ~/.cache/claude-ops/T-9350/profile_pick.py, plugin/lib/sampo/lanes.py, ~/.cache/claude-ops/T-9350/bench_pick.py, plugin/lib/sampo/serve.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve -k StackedRunnerStart 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 10.3s (1 jobs, 14 at a time; slowest: StackedRunnerStart 1s; cpu 7.0 s) / FAILED (1 classes: test_serve.StackedRunnerStart) [ran] [tree 517e95717765] [world c30dcdb9a4] (2026-12-02T08:29:22Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_serve -k StackedRunnerStart 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 10.3s (1 jobs, 14 at a time; slowest: StackedRunnerStart 1s; cpu 7.0 s) / FAILED (1 classes: test_serve.StackedRunnerStart) [ran] [tree 517e95717765] [world c30dcdb9a4] (2026-12-02T08:29:22Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k StackedRunnerStart` → ✗ exit 1 · Ran 2 tests in 3.3s (1 jobs, 14 at a time; slowest: StackedRunnerStart 1s; cpu 2.0 s) / FAILED (1 classes: test_serve.StackedRunnerStart) [ran] [tree 517e95717765] [world c30dcdb9a4] (2026-12-02T08:29:31Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k StackedRunnerStart 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 6.1s (1 jobs, 14 at a time; slowest: StackedRunnerStart 2s; cpu 2.3 s) / FAILED (1 classes: test_serve.StackedRunnerStart) [ran] [tree 577aa10a2478] [world c30dcdb9a4] (2026-12-02T08:30:10Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve -k StackedRunnerStart 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 6.1s (1 jobs, 14 at a time; slowest: StackedRunnerStart 2s; cpu 2.3 s) / FAILED (1 classes: test_serve.StackedRunnerStart) [ran] [tree 577aa10a2478] [world c30dcdb9a4] (2026-12-02T08:30:10Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_serve -k StackedRunnerStart 2>&1 | tail -25` → exit 0 · Ran 2 tests in 4.1s (1 jobs, 14 at a time; slowest: StackedRunnerStart 2s; cpu 2.3 s) / OK [ran] [tree b0bab718f780] [world c30dcdb9a4] (2026-12-02T08:30:33Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_serve -k StackedRunnerStart 2>&1 | tail -25` → exit 0 · Ran 2 tests in 4.1s (1 jobs, 14 at a time; slowest: StackedRunnerStart 2s; cpu 2.3 s) / OK [ran] [tree b0bab718f780] [world c30dcdb9a4] (2026-12-02T08:30:33Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k StackedRunnerStart` → exit 0 · Ran 2 tests in 6.5s (1 jobs, 14 at a time; slowest: StackedRunnerStart 2s; cpu 2.2 s) / OK [ran] [tree 44f5ccc078bb] [world c30dcdb9a4] (2026-12-02T08:37:24Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k stacked_base` → exit 0 · Ran 3 tests in 7.1s (1 jobs, 14 at a time; slowest: Lanes 5s; cpu 3.5 s) / OK [ran] [tree 44f5ccc078bb] [world c30dcdb9a4] (2026-12-02T08:37:32Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k FreeFill -k HeadYields -k PlanGate` → exit 0 · Ran 11 tests in 12.0s (8 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s, FreeFill 3s; cpu 11.9 s; waited 5 s of 12 s wall for a slot (45%), 26 s summed over jobs) / OK [ran] [tree 44f5ccc078bb] [world c30dcdb9a4] (2026-12-02T08:37:49Z)
- (step 5) `python3 plugin/tests/run.py test_serve -k StackedRunnerStart` → exit 0 · Ran 2 tests in 3.6s (1 jobs, 14 at a time; slowest: StackedRunnerStart 2s; cpu 2.2 s) / OK [ran] [tree 44f5ccc078bb] [world c30dcdb9a4] (2026-12-02T08:39:19Z)
- (step 5) `python3 plugin/tests/run.py test_serve -k StackedRunnerStart -k FreeFill -k HeadYields -k PlanGate -k DirtyDepNotStacked` → exit 0 · Ran 13 tests in 128.5s (9 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 5s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s, FreeFill 3s; cpu 14.6 s; waited 121 s of 129 s wall for a slot (94%), 648 s summed over jobs) / OK [ran] [tree 44f5ccc078bb] [world c30dcdb9a4] (2026-12-02T09:24:12Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k StackedRunnerStart` → exit 0 · Ran 2 tests in 23.9s (1 jobs, 14 at a time; slowest: StackedRunnerStart 2s; cpu 2.3 s; waited 20 s of 24 s wall for a slot (84%), 20 s summed over jobs) / OK [ran] [tree 44f5ccc078bb] [world c30dcdb9a4] (2026-12-02T09:31:12Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k stacked_base` → exit 0 · Ran 3 tests in 26.9s (1 jobs, 14 at a time; slowest: Lanes 5s; cpu 3.6 s; waited 20 s of 27 s wall for a slot (75%), 20 s summed over jobs) / OK [ran] [tree 44f5ccc078bb] [world c30dcdb9a4] (2026-12-02T09:31:40Z)
- (step 4) `python3 plugin/tests/run.py test_serve -k FreeFill -k HeadYields -k PlanGate` → exit 0 · Ran 11 tests in 69.2s (8 jobs, 14 at a time; slowest: PlanGate.test_a_gapped_head_beside_a_free_task_is_skipped_without_serve_and_the_run_ends 4s, PlanGate.test_the_pool_takes_a_plan_the_lane_start_takes 4s, FreeFill 3s; cpu 12.4 s; waited 66 s of 69 s wall for a slot (95%), 228 s summed over jobs) / OK [ran] [tree 44f5ccc078bb] [world c30dcdb9a4] (2026-12-02T09:32:51Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k StackedRunnerStart` → ✗ exit 1 · run.py: no test matches test_serve with -k StackedRunnerStart [ran] [world c30dcdb9a4] (2026-12-03T05:58:11Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k StackedRunnerStart` → ✗ exit 1 · run.py: no test matches test_serve with -k StackedRunnerStart [ran] [world c30dcdb9a4] (2026-12-03T05:58:11Z)
## Log
- 2026-12-01T08:44:26Z created
- 2026-12-01T08:46:10Z set priority=urgent
- 2026-12-02T08:27:35Z lane: ~/.claude/foreman.lanes/T-9350 on foreman/T-9350
- 2026-12-02T08:27:41Z focused
- 2026-12-02T08:27:41Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T08:35:25Z hypothesis: the remaining ~0.75 s is the stack_base calls for the picked stacked tasks (lane git reads) or the finished_lanes pass; ruled out so far: finished_lanes(fresh) per call (fixed by the per-pick finished read), stack_base for tasks with no finished dep (prefiltered)
- 2026-12-03T05:54:49Z lane removed: ~/.claude/foreman.lanes/T-9350 (branch foreman/T-9350 kept: not merged)
- 2026-12-03T05:58:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9350.builder.md
## Follow-ups captured
- [ ] FIX: FIX: the serial-path skip message in serve.py (the 'waits on … (open); skipped' line) names _open_dep, which ignores the stack cover T-9350 added to _gate_deps; name the dep _gate_deps holds instead (f-321fb044 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6659 [FIX L, blocked, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix…
- T-8407 [FIX M, done, 5 steps] Batch: Review findings left on T-7047 after it…; Review findings left on T-7279 after it…; A lane stacked on a blocked … — lesson: a reset …
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- decision 2026-11-27: T-4013: a --first lane held for review says held: <reason>, not the catch-all; a lane whose tip moved past a conflict still waits for a review of th…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plu…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanes.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
