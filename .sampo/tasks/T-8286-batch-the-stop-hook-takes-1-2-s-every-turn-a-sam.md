---
id: T-8286
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/prove.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_prove.py, plugin/tests/test_train.py, plugin/tests/test_lanes.py, plugin/tests/test_selfgate.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/concerns.py]
depends_on: []
source: followup
created: 2026-11-29T23:25:15Z
updated: 2026-12-03T06:12:15Z
asked: derived
batch: [T-4939, T-5991, T-7099, T-7152, T-7400, T-8017, T-8160, T-8161]
planned_by: run-plan
rival_at: 2026-11-30T08:37:08Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_prove, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
lane_branch: foreman/T-8286
base: 84d5d47c3815a5c23dd7c37aa322df69c44d46b6
base_tree: f4ad622ef4893269e8a0347bb036ecaec9f31315
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-30T09:39:10Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/prove.py, plugin/lib/sampo/core.py]
builder_model: haiku
paused_tree: 15c4012b20a45108c6d28e9a73d707c652e953d4
run_kept: ~/.claude/foreman.lanes/T-8286
parked_tip: 84d5d47c3815a5c23dd7c37aa322df69c44d46b6
parked_for: T-9541
---
# Batch: The Stop hook takes ~1.2 s every turn a…; Sampo task prove cannot prove a test-on…; ExcuseSitesKnownRed fails on…
## Raw request
> T-4939: the Stop hook takes ~1.2 s every turn at load 0.0 and none of it is attributed: STAGE_MARKS (hooks.py:244) covers PreToolUse only, so _stop (hooks.py:4977) books all its time as 'after'; add stage marks between _stop's phases (load_briefs, state_dict, the gate chain, _drive), then cut the largest
> (a follow-up captured on T-3363)
> T-5991: sampo task prove cannot prove a test-only repair of a stale test: accept the old test failing on the start tree as the red (T-5990)
> T-7099: ExcuseSitesKnownRed fails on trunk: _adopt_land_handoff and _land_report mention 'inherit' and the test wants them to consult the lane's own tests (identical to 164767741)
> T-7152: three test_lanes failures on the T-5736 base (builder/lane binding and keyword filter: test_AlreadyTrueNeedsOwnTest_a_keyword_filter_with_equals_is_still_read, test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read, RecoverAfterStop) and test_close_gates PostMergeProof.test_post_merge_green_on_another_code_tree_or_long_ago_proves_nothing; none touch the landing record
> (a follow-up captured on T-5736)
> T-7400: pre-existing red on trunk, not from T-5033: test_train.EveryPathToTrunkIsReviewed (lanes.py _start), test_train.ExcuseSitesKnownRed (_adopt_land_handoff, _land_report), test_lanes.DerivedChangelog (2), test_lanes.RecoverAfterStop (1-3), test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read, test_lanes.LaneStart.test_a_lock_timeout_in_the_lease_take (30 s timeout), test_train_worktree_gone.SideTrees (NameError lanes at test_lane_train.py:2152)
> (a follow-up captured on T-5033)
> T-8017: Prove a land's close check passes on the shape tests this task made green, not only the test colour
> T-8160: Gate timing: scale the self-gate hook p95 margins (selfgate._slower) with measured load so LeanKindGate* stop going red on a loaded box (T-5413 follow-up)
> T-8161: Timing spoof: _timing_only accepts a doctor PASS/WARN row and a hook FAIL line printed by any test, so a lane test can turn a red into a green; the gate must run doctor itself to close this (T-3982 residual)
## Interpretation
Reading 1: do T-4939, T-5991, T-7099, T-7152, T-7400, T-8017, T-8160, T-8161 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8286. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4939: The Stop hook takes ~1.2 s every turn at load 0.0 and none of it is attributed:… works — verify with `python3 plugin/tests/run.py test_lanes -k StopHookStageMarks`
- [ ] T-5991: Sampo task prove cannot prove a test-only repair of a stale test: accept the old test… works — verify with `python3 plugin/tests/run.py test_lanes -k ProveStaleTestRed`
- [ ] T-7099: ExcuseSitesKnownRed fails on trunk: _adopt_land_handoff and _land_report mention… works — verify with `python3 plugin/tests/run.py test_lanes -k ExcuseSitesKnownRed`
- [ ] T-7152: Three test_lanes failures on the T-5736 base (builder/lane binding and keyword filter:… works — verify with `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop && python3 plugin/tests/run.py test_lanes -k keyword_filter_with_equals && python3 plugin/tests/run.py test_lanes -k not_bound_to_a_task`
- [ ] T-7400: Pre-existing red on trunk, not from T-5033: test_train.EveryPathToTrunkIsReviewed… works — verify with `python3 plugin/tests/run.py test_lanes -k DerivedChangelog && python3 plugin/tests/run.py test_lanes -k RecoverAfterStop && python3 plugin/tests/run.py test_lanes -k a_lock_timeout_in_the_lease_take`
- [ ] T-8017: Prove a land's close check passes on the shape tests this task made green, not only the… works — verify with `python3 plugin/tests/run.py test_lanes -k CloseCheckShapeTests`
- [ ] T-8160: Gate timing: scale the self-gate hook p95 margins (selfgate._slower) with measured load… works — verify with `python3 plugin/tests/run.py test_lanes -k LeanKindGate`
- [ ] T-8161: Timing spoof: _timing_only accepts a doctor PASS/WARN row and a hook FAIL line printed… works — verify with `python3 plugin/tests/run.py test_lanes -k TimingSpoof`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each member in place with the existing runner; extend the existing STAGE_MARKS mechanism to _stop's phases and scale selfgate._slower margins by measured load; fails if: the T-7099 and T-7400 tests live in test_train, which no listed runner covers, so their -k filters match nothing under test_lanes and the batch is reported blocked. 2. do less: fix only the red trunk tests (T-7099, T-7152, T-7400) and the T-5991 prove rule, and defer the timing members (T-4939, T-8160, T-8161); likely outcome: a smaller batch closes and the timing gates stay flaky on a loaded box. 3. separate gate work: give T-8161 its own doctor run inside the gate and leave the rest for another batch; fails if: the timing and spoof fixes share selfgate code and conflict. Choice 1 (55%): one batch closes all eight at once with one read and one gate run, and members that no listed runner covers are reported as blocked rather than worked around; the T-7152 PostMergeProof test in test_close_gates also has no listed runner and is flagged the same way.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_evidence_quality.py; past FIXes T-6441, T-6677, T-6689, T-6706, T-6745.
## Execution prompt
## Steps
1. [x] T-4939: The Stop hook takes ~1.2 s every turn at load 0.0 and none of it is attributed:…
2. [x] T-5991: Sampo task prove cannot prove a test-only repair of a stale test: accept the old test…
3. [x] T-7099: ExcuseSitesKnownRed fails on trunk: _adopt_land_handoff and _land_report mention…
4. [x] T-7152: Three test_lanes failures on the T-5736 base (builder/lane binding and keyword filter:…
5. [x] T-7400: Pre-existing red on trunk, not from T-5033: test_train.EveryPathToTrunkIsReviewed…
6. [x] T-8017: Prove a land's close check passes on the shape tests this task made green, not only the…  <- CURRENT
7. [ ] T-8160: Gate timing: scale the self-gate hook p95 margins (selfgate._slower) with measured load…
8. [ ] T-8161: Timing spoof: _timing_only accepts a doctor PASS/WARN row and a hook FAIL line printed…
## Resume here
<!-- auto -->
- 2026-11-30T09:45:21Z step 1/8: T-4939: The Stop hook takes ~1.2 s every turn at load 0.0 and none of it is attributed:…
- git: foreman/T-8286; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/tests/test_prove.py, plugin/tests/test_train.py
- touched since last checkpoint: plugin/tests/test_prove.py, plugin/lib/sampo/cli.py, plugin/tests/test_train.py, plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k StopHookStageMarks` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: StopHookStageMarks 0s; cpu 1.3 s) / OK [ran] [tree 15c4012b20a4] [world c30dcdb9a4] (2026-11-30T09:48:15Z)
- (step 2) `python3 plugin/tests/run.py test_prove` → exit 0 · Ran 164 tests in 44.7s (69 jobs, 16 at a time; slowest: ReleaseProof 3s, DocsProof 3s, DataProof 3s; cpu 63.2 s; waited 22 s of 45 s wall for a slot (50%), 290 s summed over jobs; left free slots to others: a priority run 9 s of 45 s wall) / OK [ran] [tree 15c4012b20a4] [world c30dcdb9a4] (2026-11-30T09:49:07Z)
- (step 3) `python3 plugin/tests/run.py test_train -k ExcuseSitesKnownRed` → exit 0 · Ran 5 tests in 4.1s (1 jobs, 16 at a time; slowest: ExcuseSitesKnownRed 3s; cpu 4.0 s) / OK [ran] [tree 15c4012b20a4] [world c30dcdb9a4] (2026-11-30T09:49:18Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k RecoverAfterStop && python3 plugin/tests/run.py test_lanes -k keyword_filter_with_equals && python3 plugin/tests/run.py test_lanes -k not_bound_to_a_task` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.5 s) / OK [ran] [tree 15c4012b20a4] [world c30dcdb9a4] (2026-11-30T09:53:23Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k DerivedChangelog && python3 plugin/tests/run.py test_lanes -k a_lock_timeout_in_the_lease_take && python3 plugin/tests/run.py test_train -k EveryPathToTrunkIsReviewed && python3 plugin/tests/run.py test_train_worktree_gone -k SideTrees` → exit 0 · Ran 30 tests in 11.7s (30 jobs, 16 at a time; slowest: SideTrees.test_two_ambiguous_culprits_go_from_one_red_run 3s, SideTrees.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 3s, SideTrees.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 3s; cpu 51.1 s; waited 8 s of 12 s wall for a slot (71%), 75 s summed over jobs) / OK [ran] [tree 15c4012b20a4] [world c30dcdb9a4] (2026-11-30T09:54:07Z)
- (step 6) `true` → exit 0 · (no output) [ran] [tree 15c4012b20a4] [world c30dcdb9a4] (2026-11-30T09:54:33Z)
## Log
- 2026-11-29T23:25:15Z created
- 2026-11-30T08:34:56Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T09:38:42Z planning pass: wrote dissent from one model call
- 2026-11-30T09:38:56Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/prove.py, plugin/lib/sampo/core.py
- 2026-11-30T09:39:08Z lane: ~/.claude/foreman.lanes/T-8286 on foreman/T-8286
- 2026-11-30T09:39:10Z focused
- 2026-11-30T09:39:10Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-30T09:39:22Z focused
- 2026-11-30T09:43:27Z scope widened: plugin/lib/sampo/cli.py and plugin/tests/test_train.py, test_prove.py, test_lanes.py, test_selfgate.py hold the named repairs (the brief's scope names prove.py/hooks.py/core.py only; the failing sites live in cli.py and the tests), for T-5991/T-7099/T-8017/T-8161/T-8160
- 2026-11-30T09:43:29Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/prove.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_prove.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_selfgate.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-30T09:44:56Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/prove.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_prove.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_selfgate.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_hooks.py']
- 2026-11-30T09:44:56Z scope: test_hooks.py holds the Stop stage-mark test (T-4939; the stage rows live there)
- 2026-11-30T09:46:46Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/prove.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_prove.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_selfgate.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_hooks.py', 'plugin/lib/sampo/concerns.py']
- 2026-11-30T09:46:47Z scope: concerns.py _next_part (T-4939 gate.offer cost: plan_next scans every brief title per plan)
- 2026-11-30T09:55:25Z correction: the step 6 evidence line `true` → exit 0 (09:54:33Z) was recorded by mistake, not a run of any check; step 6 has no evidence yet
- 2026-11-30T09:56:08Z blocked: Batch partly done, changes uncommitted in the lane. Evidence recorded: T-5991 (test_prove 164 OK), T-7099 (ExcuseSitesKnownRed 5 OK), T-7152 (3 named tests OK), T-7400 (30 OK), T-4939 (StopHookStageMarks OK; gate.offer cut 130 to ~45 ms, state_dict not cut). Not done: T-8017 (CloseCheckShapeTests does not exist; the shape mark trusted by train._clean_run needs a design choice), T-8160 (LeanKindGate 7 OK at load ~20; no red reproduced, no margin change made), T-8161 (_timing_only is not in this tree; no spoof path to test). test_lanes has 4 red classes outside this batch (BaseTree x2, TaskBase, BriefOversizeRefused, LaneRecovery one test): not verified as pre-existing. A step 6 evidence line 'true' was recorded by mistake; no removal verb; logged as a correction.
- 2026-12-03T06:11:10Z lane removed: ~/.claude/foreman.lanes/T-8286 (branch foreman/T-8286 kept: not merged)
- 2026-12-03T06:12:15Z unblocked
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Most likely: do T-4939 only.** The other lines are backlog context. Split `_stop` (`plugin/lib/sampo/hooks.py:4977`) into marked stages: `load_briefs`, `state_dict`, the gate chain and `_drive`. Today all of its ~1.2 s is booked as `'after'`. Extend `STAGE_MARKS` (`hooks.py:244`) beyond PreToolUs…
- **Instrumentation only.** Add the Stop marks and report the breakdown, but leave the "cut the largest" step for a follow-up once the numbers are in. This is weaker, because the request explicitly says to cut it.
- **Work through the whole list.** Treat T-5991, T-7099, T-7152, T-7400, T-8017, T-8160 and T-8161 as one batch. Only T-8160 (`selfgate._slower` load scaling) touches the same timing area. The rest are trunk-red test failures (`test_train`, `test_lanes`, `test_lane_train.py:2152` NameError) and prove…
- **Make trunk green first.** Fix the T-7400/T-7152 reds before landing T-4939, because the gate `python3 -m pytest -q` cannot pass on trunk otherwise.
Approaches:
- **Generalize the mark table.** Make `STAGE_MARKS` keyed by event (`PreToolUse`, `Stop`) and call the existing mark helper at each phase boundary in `_stop`. The bench and doctor attribution code then reads per-event stage names instead of falling back to `'after'`.
- **Use a scoped timer.** Wrap each phase in `_stop` with a context manager such as `with stage('load_briefs'):` that writes into the same accumulator PreToolUse uses. This avoids hand-placed start/stop pairs and leaves no gaps that fall back to `'after'`.
- **Cut the slowest phase, with a cache as the likely fix.** My guess is that `load_briefs` (re-reading `.sampo/tasks/`, about 2.4k files) or a gate in the chain that shells out to `fm doctor` or git dominates the cost. If so, memoize it on HEAD plus the dir mtime, or skip gates whose inputs didn't c…
- **Move `_drive` off the critical path.** If `_drive` is the largest stage, defer or background it after Stop returns its decision, keeping it synchronous only when its output changes the hook's verdict.
Failure modes:
- **Mark name drift.** If the new names don't match what `bench_hooks.py` and `fm doctor` parse, the time still shows as `'after'` or vanishes, and the 1.2 s looks "fixed" without being cut.
- **Stale cache hides real blocks.** Caching `load_briefs` or `state_dict` on the wrong key (mtime granularity, missing HEAD) lets the Stop gate chain read stale task state and pass a stop it should block. This interacts with the T-8161 spoof concern.
- **Timing gates stay flaky.** Measuring on a loaded box while the T-8160 `selfgate._slower` margins remain unscaled means LeanKindGate* goes red or green for reasons unrelated to the change.
- **Pre-existing reds blamed on this change.** The T-7400 trunk reds (`ExcuseSitesKnownRed`, `RecoverAfterStop`, the `test_lane_train.py:2152` NameError) get attributed to it, or worse, get "fixed" by editing `_adopt_land_handoff` or `_land_report` as part of an unrelated hook-timing change.
## Dissent
- [x] rival reading: **Most likely: do T-4939 only.** The other lines are backlog context. Split `_stop` (`plugin/lib/sampo/hooks.py:4977`) into marked stages: `load_briefs`, `state_dict`, the gate chain and `_drive`. Today all of its ~1.2 s is booked as `'after'`. Extend `STAGE_MARKS` (`hooks.py:244`) beyond PreToolUs… — answered: rejected: Reading 1 is chosen, and the brief asks for one batch. A timing-only reading would leave seven members open with no criteria closed. Rival reading: Most likely: do T-4939 only. The other li…
- [x] rival reading: **Instrumentation only.** Add the Stop marks and report the breakdown, but leave the "cut the largest" step for a follow-up once the numbers are in. This is weaker, because the request explicitly says to cut it. — answered: rejected: the brief says to cut the largest phase, and an instrumentation-only change leaves that unmet. Rival reading: Instrumentation only. Add the Stop marks and report the breakdown, but leave th…
- [x] rival approach: **Generalize the mark table.** Make `STAGE_MARKS` keyed by event (`PreToolUse`, `Stop`) and call the existing mark helper at each phase boundary in `_stop`. The bench and doctor attribution code then reads per-event stage names instead of falling back to `'after'`. — answered: adopted: STAGE_MARKS keyed by event is the table the bench and doctor already read, so per-event stage names fit without a second mechanism. Rival approach: Generalize the mark table. Make STAGE_MARK…
- [x] rival approach: **Use a scoped timer.** Wrap each phase in `_stop` with a context manager such as `with stage('load_briefs'):` that writes into the same accumulator PreToolUse uses. This avoids hand-placed start/stop pairs and leaves no gaps that fall back to `'after'`. — answered: rejected: it adds a second timing mechanism beside the one-accumulator table, which would split the attribution. The table keyed by event (line above) is chosen. Rival approach: Use a scoped timer. W…
- [x] rival approach: **Cut the slowest phase, with a cache as the likely fix.** My guess is that `load_briefs` (re-reading `.sampo/tasks/`, about 2.4k files) or a gate in the chain that shells out to `fm doctor` or git dominates the cost. If so, memoize it on HEAD plus the dir mtime, or skip gates whose inputs didn't c… — answered: adopted: conditionally: the cut is chosen from the measured marks, not from the guess. If load_briefs or a gate in the chain dominates, memoize on HEAD plus the directory mtime, or skip gates whose i…
- [x] rival approach: **Move `_drive` off the critical path.** If `_drive` is the largest stage, defer or background it after Stop returns its decision, keeping it synchronous only when its output changes the hook's verdict. — answered: rejected: for now: deferring _drive changes when the hook's decision is final, and the brief does not ask for it. Reconsider only if the marks show _drive dominates and its output never changes the v…
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- decision 2026-11-29: T-5413: the base-red LeanKindGate* and Versions reds are bench timing under machine load, not a date
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
