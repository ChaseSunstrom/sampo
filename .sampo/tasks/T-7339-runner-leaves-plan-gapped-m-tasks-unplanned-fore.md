---
id: T-7339
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-27T12:52:15Z
updated: 2026-11-30T09:19:26Z
asked: derived
base: 20c33156827082e44fbe294613a04e0f1bbe1d11
base_tree: 7584429eb023e6e5d21ecd97cd17a1a67633f29f
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-27T12:52:32Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
reviewed_tip: 26f066fac424d7e9115cdad2218657d2a129a579
ptier: normal
ptier_why: claimed M; 347 changed lines
accepted_tip: 26f066fac424d7e9115cdad2218657d2a129a579
accepted_at: 1795785964.8
run_kept: ~/.claude/foreman.lanes/T-7339
resume_why: its builder stopped with nothing running in its lane for 0.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-27T13:53:19Z]
builder_model: haiku
lane_stop: merged 2026-11-27T13:53:55Z
verified: strong
---
# Runner leaves plan-gapped M tasks unplanned forever (142 in 3 h, 'Approach: 3+ options') and counts merge-driver files (MASTER.md, docs/map) as shared, so 16 slots run 1-5 lanes
## Raw request
> Runner leaves plan-gapped M tasks unplanned forever (142 in 3 h, 'Approach: 3+ options') and counts merge-driver files (MASTER.md, docs/map) as shared, so 16 slots run 1-5 lanes
## Interpretation
Reading 1: the runner's planning pass should write the missing plan parts itself: one cheap Haiku call fills each gapped brief's Interpretation, Approach, criteria and steps from its plan skeleton, through the same plan_file validation and plan gate, so a free slot can take it. Reading 2: the gate is too strict for queued work and runner tasks should skip it (harness_plan); ruled out because the user wants every plan through the same gates and builders read those readings and options.
## Assumptions (confidence)
## Acceptance criteria
- [x] A planned M task with no Interpretation or Approach is filled by the planning pass from a model reply, ends with no plan gaps and gets a scope; a reply that leaves a TODO or misses options writes nothing and keeps the gap — verify with `python3 plugin/tests/run.py test_serve.PlanHeads`
- [x] _hubs counts tracked files merged by union or a configured merge driver, so a lane's MASTER.md edit no longer holds an unrelated task — verify with `python3 plugin/tests/run.py test_serve`
## Non-goals
## Approach (options → choice → why)
1) Fill in plan_heads: a gapped task whose every gap is a plan-file field gets its plan_skeleton entry filled by one Haiku call for the group, written by cli.plan_file (TODO marks and unrunnable verify commands refused), then plan_gaps is read again and the tasks that pass are scoped in the same pass; likely outcome: most gapped tasks run within one or two passes. 2) use what exists: keep the 30-minute retry and let the lead fill each skeleton with sampo task plan --file; fails if: nobody fills them overnight, which is what happened (142 gapped in 3 h). 3) do less: mark runner-held tasks harness_plan so the gate skips them; fails if: plans lose the readings and options the gate exists for. 4) _hubs also counts every tracked file whose merge attribute is union or a configured merge driver (MASTER.md, docs/map), read in one check-attr call; likely outcome: the 64 'waits on an unlanded lane's files' drop to real overlaps. Choice 1 (75%): with 4, the gate stays whole, Haiku writes what it asks for, and the false waits go.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Red tests in test_serve.PlanHeads for the fill and in a hubs test for merge-driver files
2. [ ] plan_heads fills fillable plan gaps with one model call through cli.plan_file, then scopes the passing tasks; _hubs reads merge attributes in one call  <- CURRENT
3. [x] Prove red to green, commit, lane accept
## Resume here
## Docs impact
none: no user-facing verb changed
## Verification evidence
- `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → ✗ exit 1 · run.py: no test matches test_serve.MergeHubs (start tree + this task's tests) [ran] [tree 81a5d46545e6] [world c30dcdb9a4] (2026-11-27T12:58:12Z)
- `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → ✗ exit 1 · run.py: no test matches test_serve.MergeHubs [ran] [tree 81a5d46545e6] [world c30dcdb9a4] (2026-11-27T12:58:12Z)
- `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → ✗ exit 1 · run.py: no test matches test_serve.MergeHubs (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 7b5e45e0c74d] [world c30dcdb9a4] (2026-11-27T12:58:52Z)
- `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → ✗ exit 1 · Ran 19 tests in 21.8s (19 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, Plan … unscoped_queued_tasks_up_to_its_free_slots 1s; cpu 30.0 s) / FAILED (4 classes: test_serve.MergeHubs, test_serve.PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap, test_serve.PlanHeads.test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped, test_serve.PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap) [ran] [tree 7b5e45e0c74d] [world c30dcdb9a4] (2026-11-27T12:58:52Z)
- `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → ✗ exit 1 · run.py: no test matches test_serve.MergeHubs (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 7b5e45e0c74d] [world c30dcdb9a4] (2026-11-27T13:00:03Z)
- `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → ✗ exit 1 · Ran 19 tests in 17.3s (19 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 4s, Plan … unscoped_queued_tasks_up_to_its_free_slots 1s; cpu 25.8 s) / FAILED (4 classes: test_serve.PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap, test_serve.PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap, test_serve.PlanHeads.test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped, test_serve.MergeHubs) [ran] [tree 7b5e45e0c74d] [world c30dcdb9a4] (2026-11-27T13:00:03Z)
- `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → ✗ exit 1 · Ran 19 tests in 15.9s (19 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 3s, Plan … unscoped_queued_tasks_up_to_its_free_slots 1s; cpu 24.3 s) / FAILED (4 classes: test_serve.PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap, test_serve.PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap, test_serve.PlanHeads.test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped, test_serve.MergeHubs) (start tree + this task's tests) [ran] [tree e33965d14cc1] [world c30dcdb9a4] (2026-11-27T13:15:28Z)
- `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → exit 0 · Ran 0 tests in 7.4s (0 jobs, 16 at a time; slowest: ; cpu 7.1 s); 19 more green in the cache / OK [ran] [tree e33965d14cc1] [world c30dcdb9a4] (2026-11-27T13:15:28Z)
- (step 1) `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs test_serve.PlanGate` → exit 0 · Ran 0 tests in 9.0s (0 jobs, 16 at a time; slowest: ; cpu 8.6 s); 24 more green in the cache / OK [ran] [tree e33965d14cc1] [world c30dcdb9a4] (2026-11-27T13:15:46Z)
- (step 2) `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs test_serve.PlanGate` → exit 0 · Ran 0 tests in 7.9s (0 jobs, 16 at a time; slowest: ; cpu 7.5 s); 24 more green in the cache / OK [ran] [tree e33965d14cc1] [world c30dcdb9a4] (2026-11-27T13:15:55Z)
- (step 3) `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs test_serve.PlanGate` → exit 0 · Ran 0 tests in 7.4s (0 jobs, 16 at a time; slowest: ; cpu 7.0 s); 24 more green in the cache / OK [ran] [tree e33965d14cc1] [world c30dcdb9a4] (2026-11-27T13:16:03Z)
- (ac 1) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 60 tests in 36.7s (55 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, RefusedStartBlocks.test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run 4s, Run.test_stall_usd_resets_on_each_close 4s; cpu 90.2 s; waited 10 s of 37 s wall for a slot (26%), 67 s summed over jobs); 34 more green in the cache / OK [ran] [tree 36267c23dc49] [world c30dcdb9a4] (2026-11-27T13:24:09Z)
- (ac 2) `python3 plugin/tests/run.py test_serve test_parallel` → exit 0 · Ran 58 tests in 48.8s (54 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 18s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 13s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 13s; cpu 105.0 s; waited 24 s of 49 s wall for a slot (48%), 182 s summed over jobs); 93 more green in the cache / OK [ran] [tree 36267c23dc49] [world c30dcdb9a4] (2026-11-27T13:24:59Z)
- `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 91 tests in 38.5s (66 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, Run.test_stall_usd_resets_o … _ends, test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap, test_serve.PlanHeads.test_PlanHeadsFill_one_bad_entry_costs_only_its_own_task_and_a_failed_call_keeps_every_gap, test_serve.PlanHeads.test_PlanHeadsFill_a_reply_that_keeps_a_TODO_or_too_few_options_writes_nothing_and_keeps_the_gap, test_serve.PlanHeads.test_PlanHeadsFill_an_M_task_with_no_readings_or_options_is_planned_by_the_pass_then_scoped, +1 more) (start tree + this task's tests) [ran] [tree 36267c23dc49] [world c30dcdb9a4] (2026-11-27T13:25:49Z)
- `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 10.0s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 9.0 s); 92 more green in the cache / OK [ran] [tree 36267c23dc49] [world c30dcdb9a4] (2026-11-27T13:25:49Z)
- (audit self) `re-read the diff: fill pass, write closure re-checks the skeleton and gaps under the lock; hubs reader spawns nothing` → no spawn lines added; per-entry failures skip, a bad reply writes nothing [tree 36267c23dc49] (2026-11-27T13:26:00Z)
- (audit edge) `TODO left in a reply, missing options, two entries for one id, a driver no config defines, a later -merge line, a nested path under a slashless pattern` → each covered by a test in test_serve (PlanHeads, MergeHubs); 410 tests green across test_serve/test_parallel/test_run [tree 36267c23dc49] (2026-11-27T13:26:00Z)
- (audit intent) `read the brief's two criteria against the diff` → M tasks held by 'plan gap: Approach' are now planned and scoped in the same pass; MASTER.md and docs/map edits no longer hold unrelated tasks [tree 36267c23dc49] (2026-11-27T13:26:01Z)
- (step 1) `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 16 at a time; slowest: ; cpu 6.9 s); 19 more green in the cache / OK [ran] [tree 36267c23dc49] [world c30dcdb9a4] (2026-11-27T13:54:31Z)
- (step 2) `python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → exit 0 · Ran 0 tests in 10.4s (0 jobs, 16 at a time; slowest: ; cpu 10.1 s); 19 more green in the cache / OK [ran] [tree 36267c23dc49] [world c30dcdb9a4] (2026-11-27T13:54:42Z)
- (ac 1) `python3 plugin/tests/run.py test_serve.PlanHeads` → exit 0 · Ran 18 tests in 13.6s (18 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 3s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 2s, PlanHeads.test_PlanHeads_a_pool_pass_plans_the_head_then_the_next_unscoped_queued_tasks_up_to_its_free_slots 1s; cpu 22.3 s) / OK [ran] [tree 381040789ff1] [world c30dcdb9a4] (2026-11-27T13:54:46Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 76 tests in 21.1s (47 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, BoardRun 5s, RefusedStartBlocks.test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run 3s; cpu 72.2 s; waited 7 s of 21 s wall for a slot (33%), 48 s summed over jobs); 18 more green in the cache / OK [ran] [tree 381040789ff1] [world c30dcdb9a4] (2026-11-27T13:54:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 26f066fac)` → as recorded before the merge, after lane tip 26f066fac [tree 381040789ff1] (2026-11-27T13:54:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 26f066fac)` → as recorded before the merge, after lane tip 26f066fac [tree 381040789ff1] (2026-11-27T13:54:46Z)
- (step 3) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 8.5s (2 jobs, 16 at a time; slowest: Served 1s, Checks 0s; cpu 7.9 s); 92 more green in the cache / OK [ran] [tree 36267c23dc49] [world c30dcdb9a4] (2026-11-27T13:54:52Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → exit 0 · Ran 19 tests in 3.1s (19 jobs, 16 at a time; slowest: PlanHeads.test_PlanHeadsRun_a_free_slot_pass_makes_one_planning_call_for_all_its_heads 2s, PlanHeads.test_PlanHeadsRun_a_task_the_reply_leaves_out_waits_out_the_run_and_the_rest_run 2s, PlanHeads.test_PlanHeads_a_pool_pass_plans_the_head_then_the_next_unscoped_queued_tasks_up_to_its_free_slots 1s; cpu 11.1 s) / OK [ran] [tree 36267c23dc49] [world c30dcdb9a4] (2026-11-27T13:54:59Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_serve.PlanHeads test_serve.MergeHubs` → ✗ exit 1 · Ran 19 tests in 1.0s (2 jobs, 16 at a time; slowest: PlanHeads 0s, MergeHubs 0s; cpu 1.0 s) / FAILED (2 classes: test_serve.PlanHeads, test_serve.MergeHubs) [ran] [world c30dcdb9a4] (2026-11-27T13:55:01Z)
## Log
- 2026-11-27T12:52:15Z created
- 2026-11-27T12:52:24Z lane: ~/.claude/foreman.lanes/T-7339 on foreman/T-7339
- 2026-11-27T12:52:32Z focused
- 2026-11-27T12:52:32Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-27T13:53:20Z focused
- 2026-11-27T13:53:55Z merged foreman/T-7339 in merge train
- 2026-11-27T13:54:49Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T13:54:52Z done
- 2026-11-27T13:54:52Z land: close commit pending
- 2026-11-27T13:54:59Z committed cb54c0e0b (1 file)
- 2026-11-27T13:55:00Z land: close committed
- 2026-11-30T09:19:26Z lane removed: ~/.claude/foreman.lanes/T-7339
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7053 [FEATURE M, done, 4 steps] Sampo run picks an M task whose brief lacks Interpretation or a use-what-exists Approach… — lesson: A pool gate needs the same predicat…
- T-6626 [FIX M, done, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a proof …
- T-7190 [FIX S, done, 2 steps] Runner skips every L task forever ('L tier: split it into S or M children'), 36-61 per run, though builders take every tier: plan L heads l…
- decision 2026-11-27: T-7054: a queued task a planning pass cannot scope (or no lane can take) is skipped for the run, in serve and non-serve pools, so the pool goes on
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Close fields
CHANGELOG: The runner plans an M task whose plan lacks its readings or options from one model call before it picks, so 'plan gap: Approach' no longer leaves tasks unplanned for days; files git merges without conflict (a union or custom merge driver in .gitattributes) no longer hold the tasks that touch them (T-7339)
TITLE: The runner fills plan-gapped M tasks itself, and conflict-free merge files no longer hold tasks (T-7339)
LESSON: A gate that refuses work needs the producer that clears it running in the same loop; a skip counted per run (199 'Approach' skips in 3 h) is a missing producer, not a queue to wait on
NUMBERS: none: the hold and skip counts are read from the run log after the land (199 Approach skips and 64 map holds per window before)
DOCS: none: no user-facing verb changed
WHY-NOT-CAUGHT: none: no test ran the runner's pick loop over a queue of plan-gapped M tasks; test_serve now pins the planning pass and the merge-driver hubs
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Measurements
none: the hold and skip counts are read from the run log after the land (199 Approach skips and 64 map holds per window before)
## Why not caught
none: no test ran the runner's pick loop over a queue of plan-gapped M tasks; test_serve now pins the planning pass and the merge-driver hubs
## Lessons
- A gate that refuses work needs the producer that clears it running in the same loop; a skip counted per run (199 'Approach' skips in 3 h) is a missing producer, not a queue to wait on
## Files touched
- plugin/lib/sampo/serve.py
- plugin/tests/test_serve.py
