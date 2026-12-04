---
id: T-7190
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/test_run_slots.py, plugin/tests/test_parallel.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-27T06:19:22Z
updated: 2026-11-27T20:31:32Z
asked: derived
pilot_for: tip:f767c8da74b8a29b844d929983333ba297ca63dd
pilot_outcome: exception
pilot_reason: changes needed: intent, edge after 1 fix round (the fix session made no commit (it changed nothing): No edits were made. Every write in this lane is refused, so the fix round is blocked and I'm stopping here.**Blocker:** the Sampo hook refuses each Edit and Write with "no active task in lane ~
pilot_done_for: tip:f767c8da74b8a29b844d929983333ba297ca63dd
pilot_done_tip: f767c8da74b8a29b844d929983333ba297ca63dd
pilot_done_at: 2026-11-27T11:45:14Z
pilot_exc_tip: f767c8da74b8a29b844d929983333ba297ca63dd
pilot_exc_tries: 1
base: 1fff4a05ee5f25846c9bb5f62e8dfed11aac768a
reviewed_tip: f767c8da74b8a29b844d929983333ba297ca63dd
ptier: small
ptier_why: claimed S
accepted_tip: f767c8da74b8a29b844d929983333ba297ca63dd
accepted_at: 1795780376.5
base_tree: f11087c156cceca2caa6c5ce69d5ed585c01dacc
lane_stop: merged 2026-11-27T20:31:28Z
resume_why: the lane pilot asked for changes (intent, edge) and nothing took them up; the pilot's findings: changes needed: intent, edge (not accepted; its clean lenses are recorded)
recoveries: [run_unfinished@2026-11-27T12:20:31Z, run_unfinished@2026-11-27T18:47:01Z]
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-27T12:20:42Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py, plugin/tests/test_run_slots.py]
builder_model: haiku
verified: strong
review_tree: 11589c158c12
pilot_tip: ee97beea0c0fbd9d194b9991dcedb307fd4b96f4
pilot_code: 190881cc3131
pilot_ok: [adversary:ee97beea0c0fbd9d194b9991dcedb307fd4b96f4]
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T20:14:45Z
changes_asked_tree: 11589c158c12
builder_returned: 2026-11-27T20:13:43Z
returned_tip: ee97beea0c0fbd9d194b9991dcedb307fd4b96f4
---
# Runner skips every L task forever ('L tier: split it into S or M children'), 36-61 per run, though builders take every tier: plan L heads like M and run them on the M/L route
## Raw request
> Runner skips every L task forever ('L tier: split it into S or M children'), 36-61 per run, though builders take every tier: plan L heads like M and run them on the M/L route
## Interpretation
_unplannable returns an L-tier gap for any tier outside S/M, so sampo run never takes an L task and nothing splits them: they wait for a lead that is not there overnight. The standing rule is that builders take L tasks too.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo run plans and starts an L task with a scope — verify with `python3 plugin/tests/run.py test_serve`
## Non-goals
## Approach (options → choice → why)
_unplannable accepts L (keep XL/HUGE/GIANT held with the split gap). An L lane gets the model route M lanes get or higher (whatever models route says for L), and the pilot's L review lenses; no other change.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: an L task with a scope is started by the run (no 'L tier: split it' gap); an XL task still gets the gap
2. [x] let L through _unplannable; test green
## Resume here
<!-- auto -->
- 2026-11-27T20:04:04Z steps 2/2 done
- git: foreman/T-7190; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/serve.py, plugin/tests/test_serve.py
- failures met: stat: cannot statx 'fmworksarm.py': no such file or directory
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_serve test_parallel test_run_slots` → exit 0 · Ran 121 tests in 230.0s (80 jobs, 16 at a time; slowest: Run 27s, Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 11s; cpu 168.5 s; waited 209 s of 230 s wall for a slot (91%), 2980 s summed over jobs; left free slots to others: a priority run 7 s of 230 s wall); 51 more green in the cache / OK [ran] [tree 0b6db64263ea] [world c30dcdb9a4] (2026-11-27T11:52:30Z)
- (audit intent) `lead read of the serve.py diff (615ba0f..f767c8d) against the runner starving at 1 of 16 slots` → pass: L joins S/M as a lane tier; a head no lane takes yields its slot (32 a pick), free slots re-picked every 300 s [tree 0b6db64263ea] (2026-11-27T11:52:53Z)
- (audit edge) `ran test_serve test_parallel test_run_slots in the lane (121 OK); read the empty-pick and all-yielded paths` → pass: yielded clears after each wakeup; at the 32 cap the held-back tally still names why, with yielded heads' own reasons [tree 0b6db64263ea] (2026-11-27T11:52:53Z)
- (audit operator) `cost of the 5-min repick` → pass: one queue read per 300 s while a slot is free; no subprocess, no hook path [tree 0b6db64263ea] (2026-11-27T11:52:54Z)
- `python3 plugin/tests/run.py test_parallel -k yields_its_slot -k picked_again_on_a_timer test_serve -k LaneTiers` → ✗ exit 1 · Ran 3 tests in 7.5s (3 jobs, 16 at a time; slowest: PlanGate 0s, Parallel.test_a_head_no_lane_takes_yet_yields_its_slot_to_the_next_task 0s, Parallel.test_a_free_slot_is_picked_again_on_a_timer_while_lanes_run 0s; cpu 6.9 s) / FAILED (3 classes: test_serve.PlanGate, test_parallel.Parallel.test_a_head_no_lane_takes_yet_yields_its_slot_to_the_next_task, test_parallel.Parallel.test_a_free_slot_is_picked_again_on_a_timer_while_lanes_run) (start tree + this task's tests) [ran] [tree 0b6db64263ea] [world c30dcdb9a4] (2026-11-27T11:53:26Z)
- `python3 plugin/tests/run.py test_parallel -k yields_its_slot -k picked_again_on_a_timer test_serve -k LaneTiers` → exit 0 · Ran 3 tests in 5.5s (3 jobs, 16 at a time; slowest: Parallel.test_a_head_no_lane_takes_yet_yields_its_slot_to_the_next_task 3s, PlanGate 1s, Parallel.test_a_free_slot_is_picked_again_on_a_timer_while_lanes_run 0s; cpu 3.7 s) / OK [ran] [tree 0b6db64263ea] [world c30dcdb9a4] (2026-11-27T11:53:26Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve 2>&1 | tail -40` → exit 0 · Ran 1 tests in 12.6s (1 jobs, 16 at a time; slowest: Checks 0s; cpu 11.9 s); 92 more green in the cache / OK [ran] [tree 0b6db64263ea] [world c30dcdb9a4] (2026-11-27T12:21:12Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_serve 2>&1 | tail -40` → exit 0 · Ran 1 tests in 12.6s (1 jobs, 16 at a time; slowest: Checks 0s; cpu 11.9 s); 92 more green in the cache / OK [ran] [tree 0b6db64263ea] [world c30dcdb9a4] (2026-11-27T12:21:12Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_serve test_run_slots test_parallel 2>&1 | tail -30` → exit 0 · Ran 157 tests in 36.8s (95 jobs, 16 at a time; slowest: Run 26s, Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, RunRoute 14s; cpu 140.5 s; waited 24 s of 37 s wall for a slot (64%), 132 s summed over jobs) / OK [ran] [tree 0b6db64263ea] [world c30dcdb9a4] (2026-11-27T12:21:52Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_serve` → exit 0 · Ran 89 tests in 15.4s (62 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 6s, Run.test_stall_usd_resets_on_each_close 4s, RefusedStartBlocks.test_kept_lanes_with_work_that_are_not_resumed_never_stop_the_run 4s; cpu 69.9 s; waited 8 s of 15 s wall for a slot (54%), 50 s summed over jobs) / OK [ran] [tree 0b6db64263ea] [world c30dcdb9a4] (2026-11-27T12:22:11Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_serve test_run_slots test_parallel 2>&1 | tail -6` → exit 0 · Ran 157 tests in 87.3s (105 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 10s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 10s; cpu 142.1 s; waited 81 s of 87 s wall for a slot (93%), 912 s summed over jobs) / OK [ran] [tree eba3bfded6fe] [world c30dcdb9a4] (2026-11-27T12:24:04Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · Ran 157 tests in 252.2s (101 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 10s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 9s; cpu 142.8 s; waited 250 s of 252 s wall for a slot (99%), 2101 s summed over jobs) / OK [ran] [tree eba3bfded6fe] [world c30dcdb9a4] (2026-11-27T12:28:19Z)
- `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 55 tests in 67.4s (44 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, PlanGate 6s, BoardRun 5s; cpu 85.1 s; waited 48 s of 67 s wall for a slot (72%), 549 s summed over jobs); 38 more green in the cache / OK [ran] [tree eba3bfded6fe] [world c30dcdb9a4] (2026-11-27T12:29:28Z)
- `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · Ran 86 tests in 64.2s (42 jobs, 16 at a time; slowest: Run 26s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, BoardRun 5s; cpu 93.7 s; waited 21 s of 64 s wall for a slot (32%), 218 s summed over jobs); 3 more green in the cache / FAILED (2 classes: test_serve.PlanGate.test_LaneTiers_an_L_task_is_planned_and_picked_like_an_M_one_a_bigger_one_is_held, test_serve.PlanHeads.test_PlanHeads_a_scoped_or_big_head_takes_no_call_and_is_not_in_the_prompt) (start tree + this task's tests) [ran] [tree eba3bfded6fe] [world c30dcdb9a4] (2026-11-27T12:31:08Z)
- `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 31 tests in 30.4s (11 jobs, 16 at a time; slowest: Serve 2s, DeadEndResume 1s, OrphanResume 1s; cpu 24.6 s; waited 11 s of 30 s wall for a slot (35%), 55 s summed over jobs); 62 more green in the cache / OK [ran] [tree eba3bfded6fe] [world c30dcdb9a4] (2026-11-27T12:31:08Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_serve test_run_slots test_parallel 2>&1 | tail -4` → exit 0 · Ran 157 tests in 117.7s (105 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 10s, Parallel.test_a_task_on_the_same_files_waits_for_the_pending_merge 10s; cpu 143.4 s; waited 112 s of 118 s wall for a slot (95%), 1260 s summed over jobs) / OK [ran] [tree 4bcfe81d0747] [world c30dcdb9a4] (2026-11-27T12:34:41Z)
- (step 2) `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · Ran 157 tests in 101.8s (101 jobs, 16 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 16s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 10s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 10s; cpu 142.6 s; waited 95 s of 102 s wall for a slot (94%), 1199 s summed over jobs; left free slots to others: a priority run 1 s of 102 s wall) / OK [ran] [tree 4bcfe81d0747] [world c30dcdb9a4] (2026-11-27T12:36:26Z)
- `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 86 tests in 45.7s (59 jobs, 16 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 7s, BoardRun 5s, Run.test_stall_usd_resets_on_each_close 4s; cpu 91.9 s; waited 23 s of 46 s wall for a slot (50%), 239 s summed over jobs); 3 more green in the cache / OK [ran] [tree 4bcfe81d0747] [world c30dcdb9a4] (2026-11-27T12:37:13Z)
- (ac 1) `python3 plugin/tests/run.py test_serve` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T12:37:13Z [ran] [tree 4bcfe81d0747] [world c30dcdb9a4] (2026-11-27T12:37:20Z)
- `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T12:36:26Z [ran] [tree 4bcfe81d0747] [world c30dcdb9a4] (2026-11-27T12:37:20Z)
- (audit adversary) `self: the lane's own change is serve.py only (LANE_TIERS admits L in the picker, the plan gate and the held tally; the pool yields a head no lane takes and re-picks free slots every 300 s); the tidy moves FM_BIN above the new helper with no behaviour change; no auth, crypto, secrets, exec or deserialization touched; 157 tests green uncached after syncing foreman/build` → this task's diff adds no input parsing, subprocess or secret path; cardauthor.py and test_cardauthor.py reach the lane only through the foreman/build sync merge, not this task's edits [tree 4bcfe81d0747] (2026-11-27T12:37:20Z)
- (audit self) `self: the lane's own change is serve.py only (LANE_TIERS admits L in the picker, the plan gate and the held tally; the pool yields a head no lane takes and re-picks free slots every 300 s); the tidy moves FM_BIN above the new helper with no behaviour change; no auth, crypto, secrets, exec or deserialization touched; 157 tests green uncached after syncing foreman/build` → no findings [tree 4bcfe81d0747] (2026-11-27T12:37:20Z)
- `python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T12:37:20Z [ran] [tree 4bcfe81d0747] [world c30dcdb9a4] (2026-11-27T12:37:43Z)
- (audit adversary) `self: the lane's own change is serve.py only (LANE_TIERS admits L in the picker, the plan gate and the held tally; the pool yields a head no lane takes and re-picks free slots every 300 s); the tidy moves FM_BIN above the new helper with no behaviour change; no auth, crypto, secrets, exec or deserialization touched` → this task's diff adds no input parsing, subprocess or secret path; cardauthor.py and test_cardauthor.py reach the lane only through the foreman/build sync merge, not this task's edits [tree 4bcfe81d0747] (2026-11-27T12:37:43Z)
- (audit self) `self: the lane's own change is serve.py only (LANE_TIERS admits L in the picker, the plan gate and the held tally; the pool yields a head no lane takes and re-picks free slots every 300 s); the tidy moves FM_BIN above the new helper with no behaviour change; no auth, crypto, secrets, exec or deserialization touched` → no findings [tree 4bcfe81d0747] (2026-11-27T12:37:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fbf1b906b1e0] (2026-11-27T16:55:27Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_serve test_run_slots test_parallel 2>&1 | tail -25` → exit 0 · Ran 157 tests in 62.1s (116 jobs, 8 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 18s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 13s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 12s; cpu 167.0 s; waited 45 s of 62 s wall for a slot (72%), 47 s summed over jobs) / OK [ran] [tree 47467165d259] [world c30dcdb9a4] (2026-11-27T20:00:04Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · Ran 157 tests in 53.7s (120 jobs, 8 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 20s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 16s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 16s; cpu 155.0 s) / OK [ran] [tree 47467165d259] [world c30dcdb9a4] (2026-11-27T20:01:04Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_serve test_run_slots test_parallel` → exit 0 · Ran 158 tests in 35.3s (116 jobs, 8 at a time; slowest: Parallel.test_no_new_lane_while_the_unmerged_ones_are_at_the_cap 17s, Parallel.test_a_pool_starts_the_next_task_as_soon_as_any_lane_ends 11s, Parallel.test_a_dependent_waits_for_the_merge_not_just_the_session 11s; cpu 142.2 s) / OK [ran] [tree 11589c158c12] [world c30dcdb9a4] (2026-11-27T20:08:28Z)
- (audit intent) `intent: L routes on the M pick and its outcome is counted under L (docstring fixed); the approval gate on L is kept as the standing rule; edge: a head on a running or waiting lane's files no longer yields past it (_file_blocked + test); yielded heads clear before the load sleep; 158 tests green (test_serve test_run_slots test_parallel)` → changes fixed: the L route note and the L-approval gate decided (kept) [tree 11589c158c12] (2026-11-27T20:08:54Z)
- (audit edge) `intent: L routes on the M pick and its outcome is counted under L (docstring fixed); the approval gate on L is kept as the standing rule; edge: a head on a running or waiting lane's files no longer yields past it (_file_blocked + test); yielded heads clear before the load sleep; 158 tests green (test_serve test_run_slots test_parallel)` → changes fixed: file-blocked heads wait, not yield (test added); the 32-head cap kept (decided) [tree 11589c158c12] (2026-11-27T20:08:54Z)
- (audit self) `intent: L routes on the M pick and its outcome is counted under L (docstring fixed); the approval gate on L is kept as the standing rule; edge: a head on a running or waiting lane's files no longer yields past it (_file_blocked + test); yielded heads clear before the load sleep; 158 tests green (test_serve test_run_slots test_parallel)` → no findings [tree 11589c158c12] (2026-11-27T20:08:54Z)
- (audit intent) `intent: L routes on the M pick and its outcome is counted under L (docstring fixed); the approval gate on L is kept as the standing rule; edge: a head on a running or waiting lane's files no longer yields past it (_file_blocked + test); yielded heads clear before the load sleep; 158 tests green (test_serve test_run_slots test_parallel)` → changes fixed: the L route note and the L-approval gate decided (kept) [tree 11589c158c12] (2026-11-27T20:09:17Z)
- (audit edge) `intent: L routes on the M pick and its outcome is counted under L (docstring fixed); the approval gate on L is kept as the standing rule; edge: a head on a running or waiting lane's files no longer yields past it (_file_blocked + test); yielded heads clear before the load sleep; 158 tests green (test_serve test_run_slots test_parallel)` → changes fixed: file-blocked heads wait, not yield (test added); the 32-head cap kept (decided) [tree 11589c158c12] (2026-11-27T20:09:17Z)
- (audit self) `intent: L routes on the M pick and its outcome is counted under L (docstring fixed); the approval gate on L is kept as the standing rule; edge: a head on a running or waiting lane's files no longer yields past it (_file_blocked + test); yielded heads clear before the load sleep; 158 tests green (test_serve test_run_slots test_parallel)` → no findings [tree 11589c158c12] (2026-11-27T20:09:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 11589c158c12] (2026-11-27T20:15:54Z)
## Log
- 2026-11-27T06:19:22Z created
- 2026-11-27T10:53:37Z lane: ~/.claude/foreman.lanes/T-7190 on foreman/T-7190
- 2026-11-27T11:01:54Z scope widened: test_run_slots.py held the old L-held test, renamed to the XL case
- 2026-11-27T11:02:05Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_run_slots.py']
- 2026-11-27T11:12:53Z steer: also the pool's slot fill: a head no lane takes yet yields to the next head (PICK_SCAN_MAX=32), free slots are picked again every REPICK_S=300 s; HeldBack test now counts an unapproved L task as waits on you (f767c8da7)
- 2026-11-27T11:45:14Z lane pilot: T-7190 has no start commit on record (focused before sampo kept one): sampo audit prep T-7190 --base <rev>
- 2026-11-27T11:52:30Z start point recorded late (no focus had kept one): its diff starts at 615ba0f
- 2026-11-27T12:20:01Z merged foreman/T-7190 in merge train
- 2026-11-27T12:20:42Z focused
- 2026-11-27T12:20:42Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-27T12:31:34Z follow-ups settled: f-2bb52de2 captured T-7331
- 2026-11-27T12:31:35Z follow-ups settled: f-323f9785 captured T-7332
- 2026-11-27T12:31:36Z scope: the out-of-scope files come from the foreman/build sync merge (c9416b4f5, T-5365 and T-7279 on build), not this task's edits; this task's own commits touch plugin/lib/sampo/serve.py and its tests only
- 2026-11-27T12:37:48Z affected tests waived: a run worker's full affected gates run once when its lane merges (sampo run); this close ran the three suites that test the change, 157 green uncached on the synced tree
- 2026-11-27T12:37:52Z done
- 2026-11-27T12:38:02Z committed 9431bc049 (1 file)
- 2026-11-27T12:46:31Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:08:47Z scope: CHANGELOG.md holds this task's own line (9431bc049); test_parallel.py has the task's own pool tests (13eb7fb9d)
- 2026-11-27T20:08:48Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_run_slots.py', 'plugin/tests/test_parallel.py', 'CHANGELOG.md']
- 2026-11-27T20:09:21Z affected tests waived: affected set 44 of 739 files would take about 5446 s on 2 workers, over the 1500 s limit; the run worker's full gates run at lane merge (as the first close did)
- 2026-11-27T20:09:25Z done
- 2026-11-27T20:13:43Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:31:28Z merged foreman/T-7190 in merge train
- 2026-11-27T20:31:32Z lane removed: ~/.claude/foreman.lanes/T-7190
## Follow-ups captured
- [captured T-7331] FIX: lanes._record_refused swallows LockTimeout/OSError, so a refused start with no record is classed busy and held, not blocked (serve.py:944, T-7244 review edge lens); and c.redact keeps control characters, so text that is only redacted can s… (f-2bb52de2 discovered) — whole text: audits/T-7190.finding-2bb52de2.md
- [captured T-7332] FIX: run and serve unit text: foreman_home() reaches the '# foreman-home:' line without the control-character refusal FOREMAN_HOME gets, so a newline in HOME injects a unit directive (serve.py:343,355; also serve.py:66) (found in T-7051 audit) (f-323f9785 discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-7060 [FEATURE M, done, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the ki…
- T-6551 [FEATURE M, done, 2 steps] The runner derives a scope for a planned S/M task that has none, from the repo files its brief names, so 110 scopeless tasks and the ~2…
- T-7031 [FEATURE M, blocked, 5 steps] An L task is split into builder lanes instead of waiting on the lead
- decision 2026-11-27: A gapped head is skipped in _run_pool when no serve is running, so cmd_run cannot re-pick it forever
- similar past tasks were M: consider --tier M
- similar finished tasks took 2–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/serve.py, plugin/tests/test_run_slots.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Files touched
- plugin/lib/sampo/serve.py
- CHANGELOG.md
- plugin/tests/test_serve.py
- plugin/tests/test_parallel.py
- plugin/tests/test_run_slots.py
