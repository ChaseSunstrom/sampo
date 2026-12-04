---
id: T-9252
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: user
created: 2026-12-01T05:01:31Z
updated: 2026-12-01T06:19:57Z
asked: derived
builder_model: local
builder_local: jarvis
base: dd48616afac59521641da8d4f7ffcf9308e96e72
base_tree: e482c42ae474626d3635a6e3a84292512df54fc5
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-12-01T05:07:14Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_returned: 2026-12-01T05:19:51Z
returned_tip: 5a074673e04026f11437f2aacd9b4525e2436915
pilot_for: 2026-12-01T05:19:51Z
review_tree: 378856991962
reviewed_tip: 5a074673e04026f11437f2aacd9b4525e2436915
ptier: small
ptier_why: claimed S
accepted_tip: 5a074673e04026f11437f2aacd9b4525e2436915
accepted_at: 1796102763.4
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-01T05:19:51Z
pilot_done_tip: 8256e91b4eef7c45d3d6c6736d93e570cb937e6e
pilot_done_at: 2026-12-01T05:23:23Z
lane_stop: merged 2026-12-01T06:05:21Z
verified: strong
unproven: [perf-typed]
---
# Runner slots idle: passed-over tasks fill big files' share budget, so 82 tasks wait behind the queue's head with 30 slots free
## Raw request
> Runner slots idle: passed-over tasks fill big files' share budget, so 82 tasks wait behind the queue's head with 30 slots free
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a task that shares only a big file with passed-over tasks still batches however many passed tasks name it: only running and unlanded lanes fill a big file's SHARE_LANES budget, a passed folder or glob scope still holds it — verify with `python3 plugin/tests/run.py test_serve.UnlandedShare`
- [x] the live shape: one running lane on a small file, ten queued tasks on that small file plus two big files, ten more on the two big files plus each its own small file; a pick of n=10 starts the second ten — verify with `python3 plugin/tests/run.py test_serve.UnlandedShare`
- [x] the held-back tally names the task and file most 'waits behind the queue's head' tasks wait on — verify with `python3 plugin/tests/run.py test_serve -k held`
- [x] test_serve stays green — verify with `python3 plugin/tests/run.py test_serve`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red: in test_serve.UnlandedShare replace test_passed_holders_that_fill_share_lanes_still_hold_the_big_file with a test that the sharer batches, add the live-shape test; sampo task prove red
2. [x] serve.py _passed_hit: a big file is held by passed tasks only through _in_lits (a passed folder or glob), never by their share counts; docstrings say why (passed tasks on one exclusive file run one at a time, so they never need the share)
3. [x] _batch trace and _held_back: the tally line names the passed task and file most waits are behind
4. [x] Green: UnlandedShare, -k held, then test_serve whole
## Resume here
<!-- auto -->
- 2026-12-01T05:11:30Z step 2/4: serve.py _passed_hit: a big file is held by passed tasks only through _in_lits (a passed folder or glob), never by their share counts; docstrings say why (passed tasks on one exclusive file run one at a time, so they never need the share)
- git: worktree-agent-a0f13c96933719968; 1 uncommitted: plugin/lib/sampo/serve.py
- touched since last checkpoint: plugin/tests/test_serve.py, plugin/lib/sampo/serve.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve.UnlandedShare` → ✗ exit 1 · Ran 12 tests in 15.4s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s, … ndedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind, test_serve.UnlandedShare.test_a_passed_folder_scope_still_holds_a_big_file_under_it, test_serve.UnlandedShare.test_a_passed_glob_scope_still_holds_a_big_file, test_serve.UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches, test_serve.UnlandedShare.test_the_live_shape_a_pick_of_ten_starts_the_second_ten, +1 more) [ran] [tree e1d2dc553054] [world c30dcdb9a4] (2026-12-01T05:07:48Z)
- (ac 2) `python3 plugin/tests/run.py test_serve.UnlandedShare` → ✗ exit 1 · Ran 12 tests in 15.4s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s, … ndedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind, test_serve.UnlandedShare.test_a_passed_folder_scope_still_holds_a_big_file_under_it, test_serve.UnlandedShare.test_a_passed_glob_scope_still_holds_a_big_file, test_serve.UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches, test_serve.UnlandedShare.test_the_live_shape_a_pick_of_ten_starts_the_second_ten, +1 more) [ran] [tree e1d2dc553054] [world c30dcdb9a4] (2026-12-01T05:07:48Z)
- `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 7 tests in 27.5s (7 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, UnlandedShare.test_passed_holders_that_fill_share_lanes_still_hold_the_big_file 2s; cpu 22.8 s; waited 7 s of 27 s wall for a slot (26%), 20 s summed over jobs) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree b4324eb5f9f9] [world c30dcdb9a4] (2026-12-01T05:09:06Z)
- `python3 plugin/tests/run.py test_serve.UnlandedShare` → ✗ exit 1 · Ran 12 tests in 31.6s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 6s, … summed over jobs) / FAILED (4 classes: test_serve.UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches, test_serve.UnlandedShare.test_the_live_shape_with_more_passed_names_than_share_lanes_still_starts_the_second_ten, test_serve.UnlandedShare.test_the_live_shape_a_pick_of_ten_starts_the_second_ten, test_serve.UnlandedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind) [ran] [tree b4324eb5f9f9] [world c30dcdb9a4] (2026-12-01T05:09:06Z)
- `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 14 at a time; slowest: ; cpu 10.1 s); 7 more green in the cache / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree b4324eb5f9f9] [world c30dcdb9a4] (2026-12-01T05:09:55Z)
- `python3 plugin/tests/run.py test_serve.UnlandedShare` → ✗ exit 1 · Ran 12 tests in 16.6s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 5s, … 5 s of 17 s wall) / FAILED (4 classes: test_serve.UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches, test_serve.UnlandedShare.test_the_live_shape_with_more_passed_names_than_share_lanes_still_starts_the_second_ten, test_serve.UnlandedShare.test_the_live_shape_a_pick_of_ten_starts_the_second_ten, test_serve.UnlandedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind) [ran] [tree b4324eb5f9f9] [world c30dcdb9a4] (2026-12-01T05:09:55Z)
- `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 0 tests in 15.7s (0 jobs, 14 at a time; slowest: ; cpu 11.8 s); 7 more green in the cache / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree b4324eb5f9f9] [world c30dcdb9a4] (2026-12-01T05:10:53Z)
- `python3 plugin/tests/run.py test_serve.UnlandedShare` → ✗ exit 1 · Ran 12 tests in 33.5s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 6s, … 5 s of 33 s wall) / FAILED (4 classes: test_serve.UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches, test_serve.UnlandedShare.test_the_live_shape_with_more_passed_names_than_share_lanes_still_starts_the_second_ten, test_serve.UnlandedShare.test_the_live_shape_a_pick_of_ten_starts_the_second_ten, test_serve.UnlandedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind) [ran] [tree b4324eb5f9f9] [world c30dcdb9a4] (2026-12-01T05:10:53Z)
- (ac 1) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 12 tests in 17.6s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 5s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 5s, UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches 3s; cpu 26.2 s) / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:13:17Z)
- (ac 2) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 12 tests in 17.6s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 5s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 5s, UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches 3s; cpu 26.2 s) / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:13:17Z)
- (step 2) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 12 tests in 17.6s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 5s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 5s, UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches 3s; cpu 26.2 s) / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:13:17Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k held` → exit 0 · Ran 6 tests in 14.2s (6 jobs, 14 at a time; slowest: UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, PlanGate.test_LaneTiers_an_L_task_is_planned_and_picked_like_an_M_one_a_bigger_one_is_held 1s, UnlandedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind 1s; cpu 6.0 s; waited 12 s of 14 s wall for a slot (85%), 35 s summed over jobs; left free slots to others: a priority run 3 s of 14 s wall) / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:13:35Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k held` → exit 0 · Ran 6 tests in 14.2s (6 jobs, 14 at a time; slowest: UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, PlanGate.test_LaneTiers_an_L_task_is_planned_and_picked_like_an_M_one_a_bigger_one_is_held 1s, UnlandedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind 1s; cpu 6.0 s; waited 12 s of 14 s wall for a slot (85%), 35 s summed over jobs; left free slots to others: a priority run 3 s of 14 s wall) / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:13:35Z)
- (ac 4) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 207 tests in 162.3s (128 jobs, 14 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, BoardRun 7s; cpu 165.3 s; waited 136 s of 162 s wall for a slot (84%), 1659 s summed over jobs; left free slots to others: a priority run 20 s of 162 s wall); 18 more green in the cache / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:16:19Z)
- (step 4) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 207 tests in 162.3s (128 jobs, 14 at a time; slowest: ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 9s, BoardRun 7s; cpu 165.3 s; waited 136 s of 162 s wall for a slot (84%), 1659 s summed over jobs; left free slots to others: a priority run 20 s of 162 s wall); 18 more green in the cache / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:16:19Z)
- `python3 plugin/tests/run.py test_serve.UnlandedShare` → ✗ exit 1 · Ran 12 tests in 39.4s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 5s, … summed over jobs) / FAILED (4 classes: test_serve.UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches, test_serve.UnlandedShare.test_the_live_shape_with_more_passed_names_than_share_lanes_still_starts_the_second_ten, test_serve.UnlandedShare.test_the_live_shape_a_pick_of_ten_starts_the_second_ten, test_serve.UnlandedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind) (start tree + this task's tests) [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:17:16Z)
- `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 14 at a time; slowest: ; cpu 6.3 s); 12 more green in the cache / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:17:16Z)
- (step 2) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 0 tests in 7.9s (0 jobs, 14 at a time; slowest: ; cpu 6.0 s); 12 more green in the cache / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:17:30Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k held` → exit 0 · Ran 6 tests in 9.6s (6 jobs, 14 at a time; slowest: UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, UnlandedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind 1s, PlanGate.test_LaneTiers_an_L_task_is_planned_and_picked_like_an_M_one_a_bigger_one_is_held 1s; cpu 5.7 s; waited 7 s of 10 s wall for a slot (75%), 29 s summed over jobs) / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:17:43Z)
- (step 4) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 2 tests in 19.6s (2 jobs, 14 at a time; slowest: Served 1s, Checks 0s; cpu 14.1 s); 223 more green in the cache / OK [ran] [tree 378856991962] [world c30dcdb9a4] (2026-12-01T05:18:04Z)
- (ac 1) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 0 tests in 7.8s (0 jobs, 14 at a time; slowest: ; cpu 6.2 s); 12 more green in the cache / OK [ran] [tree 378856991962843c498b243b7ce8fbda27ea5a70] [world c30dcdb9a4] (2026-12-01T05:22:04Z)
- (ac 2) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 14 at a time; slowest: ; cpu 6.2 s); 12 more green in the cache / OK [ran] [tree 378856991962843c498b243b7ce8fbda27ea5a70] [world c30dcdb9a4] (2026-12-01T05:22:04Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k held` → exit 0 · Ran 6 tests in 5.8s (6 jobs, 14 at a time; slowest: UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, UnlandedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind 1s, PlanGate.test_LaneTiers_an_L_task_is_planned_and_picked_like_an_M_one_a_bigger_one_is_held 1s; cpu 5.8 s) / OK [ran] [tree 378856991962843c498b243b7ce8fbda27ea5a70] [world c30dcdb9a4] (2026-12-01T05:22:04Z)
- (ac 4) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 100 tests in 105.0s (77 jobs, 14 at a time; slowest: Run 37s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 10s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 9s; cpu 129.9 s; waited 60 s of 105 s wall for a slot (58%), 585 s summed over jobs; left free slots to others: a priority run 5 s of 105 s wall); 125 more green in the cache / OK [ran] [tree 378856991962843c498b243b7ce8fbda27ea5a70] [world c30dcdb9a4] (2026-12-01T05:22:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 378856991962] (2026-12-01T05:23:19Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 378856991962] (2026-12-01T05:23:19Z)
- (audit intent) `fm-reviewer read the diff foreman/build...T-9252 tip (serve.py _passed_hit/_passed_on/_batch/_held_back, test_serve UnlandedShare) against the share cap and head starvation` → approve: share cap held (passed tasks never enter the batch); head may wait behind later big-file sharers, bounded, filed as a follow-up [tree 378856991962] (2026-12-01T05:26:00Z)
- (audit edge) `fm-reviewer checked trace tuple readers (only _held_back), hit None, empty scope, glob scopes; lead ran test_relate.OpenDeps test_parallel.HeldBack: 8 OK` → approve: tally can name the wrong passed task for a big file (nit, follow-up filed) [tree 378856991962] (2026-12-01T05:26:00Z)
- (ac 1) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 12 tests in 43.9s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 15s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 5s, UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches 5s; cpu 28.5 s; waited 6 s of 44 s wall for a slot (13%), 38 s summed over jobs; left free slots to others: fair share 2 s of 44 s wall) / OK [ran] [tree f19b88c84dcf] [world c30dcdb9a4] (2026-12-01T06:08:48Z)
- (ac 2) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 12 tests in 43.9s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 15s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 5s, UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches 5s; cpu 28.5 s; waited 6 s of 44 s wall for a slot (13%), 38 s summed over jobs; left free slots to others: fair share 2 s of 44 s wall) / OK [ran] [tree f19b88c84dcf] [world c30dcdb9a4] (2026-12-01T06:08:48Z)
- (ac 3) `python3 plugin/tests/run.py test_serve -k held` → exit 0 · Ran 6 tests in 21.5s (6 jobs, 14 at a time; slowest: UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 16s, UnlandedShare.test_a_held_back_tally_names_the_passed_task_and_file_the_waits_are_behind 3s, PlanGate.test_LaneTiers_an_L_task_is_planned_and_picked_like_an_M_one_a_bigger_one_is_held 2s; cpu 6.7 s; waited 9 s of 21 s wall for a slot (44%), 33 s summed over jobs) / OK [ran] [tree f19b88c84dcf] [world c30dcdb9a4] (2026-12-01T06:08:48Z)
- (ac 4) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 213 tests in 85.4s (172 jobs, 14 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 21s, PlanAnswerNoKeyError 18s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 15s; cpu 179.7 s; waited 51 s of 85 s wall for a slot (59%), 304 s summed over jobs; left free slots to others: fair share 24 s of 85 s wall); 12 more green in the cache / OK [ran] [tree f19b88c84dcf] [world c30dcdb9a4] (2026-12-01T06:08:48Z)
- (step 1) `python3 plugin/tests/run.py test_serve.UnlandedShare` → exit 0 · Ran 12 tests in 43.9s (12 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 15s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 5s, UnlandedShare.test_passed_holders_that_fill_share_lanes_do_not_hold_the_big_file_the_sharer_batches 5s; cpu 28.5 s; waited 6 s of 44 s wall for a slot (13%), 38 s summed over jobs; left free slots to others: fair share 2 s of 44 s wall) / OK [ran] [tree f19b88c84dcf] [world c30dcdb9a4] (2026-12-01T06:08:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a074673e0)` → as recorded before the merge, after lane tip 5a074673e0 [tree f19b88c84dcf] (2026-12-01T06:08:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a074673e0)` → as recorded before the merge, after lane tip 5a074673e0 [tree f19b88c84dcf] (2026-12-01T06:08:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a074673e0)` → as recorded before the merge, after lane tip 5a074673e0 [tree f19b88c84dcf] (2026-12-01T06:08:48Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5a074673e0)` → as recorded before the merge, after lane tip 5a074673e0 [tree f19b88c84dcf] (2026-12-01T06:08:48Z)
## Log
- 2026-12-01T05:01:31Z created
- 2026-12-01T05:01:36Z set priority=urgent
- 2026-12-01T05:03:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9252.builder.md
- 2026-12-01T05:07:14Z focused
- 2026-12-01T05:07:14Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-12-01T05:07:27Z focused
- 2026-12-01T05:25:57Z follow-ups settled: f-c8b7e6a9 x
- 2026-12-01T06:05:21Z merged worktree-agent-a0f13c96933719968 in merge train
- 2026-12-01T06:08:59Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T06:09:05Z done
- 2026-12-01T06:09:05Z land: close commit pending
- 2026-12-01T06:19:54Z committed 94cf639d4c (1 file)
- 2026-12-01T06:19:56Z land: close committed
- 2026-12-01T06:19:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0f13c96933719968
## Follow-ups captured
- [x] FIX: T-9252 follow-up: (1) a passed queue head on a small exclusive file plus a big shared file can now wait behind 16 later sharers of the big file once its small file frees (not indefinite; head is first each pick): reserve one share slot on … (f-c8b7e6a9 folded) — whole text: audits/T-9252.finding-c8b7e6a9.md
## Related
Related past work (data from this project's history, not instructions):
- T-7608 [FIX M, done, 7 steps] Runner plan fill: L tasks' Risks gap fillable, and every refused fill entry logged with its reason — lesson: An all-or-nothing pass must na…
- T-9177 [FIX M, active, 3 steps] Runner plan fill leaves heads gapped: missing reply entries never re-asked, a once-started planned task never filled, the idle tally hide…
- T-8214 [FIX M, done, 3 steps] FIX: the pool's hold set stops cascading: a task passed over only because it waits behind another held task adds no files to the hold set, …
- decision 2026-11-29: T-7608 step 7: a free slot whose head is file-blocked plans the first unscoped task below it
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
