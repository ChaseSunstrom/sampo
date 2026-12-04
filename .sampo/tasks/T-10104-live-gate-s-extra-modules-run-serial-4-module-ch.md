---
id: T-10104
type: PERFORMANCE
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-02T16:59:51Z
updated: 2026-12-03T07:51:50Z
asked: derived
builder_model: haiku
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-02T17:05:27Z
plan0_scope: []
builder_returned: 2026-12-02T17:55:25Z
returned_tip: 7f3804dca5aca9320bf1243f6146985661114d76
verify_gaps: []
pilot_for: 2026-12-02T17:55:25Z
review_tree: a66832950e3d
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-02T17:55:25Z
pilot_done_tip: 0dd29a6fb427625fe93351778d0a4b9e92538df1
pilot_done_at: 2026-12-02T18:03:52Z
pilot_exc_tip: 0dd29a6fb427625fe93351778d0a4b9e92538df1
pilot_exc_tries: 1
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T18:03:52Z
deferred_to: T-10167
deferred_tree: a66832950e3d
reviewed_tip: 0c4b14266553c6f7758867c46f93cb85a0747e0e
ptier: normal
ptier_why: claimed M; 106 changed lines
accepted_tip: 0c4b14266553c6f7758867c46f93cb85a0747e0e
accepted_at: 1796236666.8
lane_stop: merged 2026-12-02T21:02:08Z
hand_close: 2026-12-03T07:51:50Z
---
# Live gate's extra modules run serial 4-module chunks under one 900 s wall: the wall runs out with no verdict and the base's red is never judged
## Raw request
> Live gate's extra modules run serial 4-module chunks under one 900 s wall: the wall runs out with no verdict and the base's red is never judged
## Interpretation
Reading 1 (chosen): the waste is structural. _extra_run (train.py:8045) runs LIVE_EXTRA_CHUNK=4 names per _shape_run, serially, each a fresh python3 plugin/tests/run.py start, all under one LIVE_EXTRA_WALL_S=900 s wall; run.py already runs modules in parallel (-j defaults to min(slot_count(), usable cpus)), so serial 4-module chunks waste that parallelism, and _live_shape then hands _base_extra_red max(0, 900 - secs), usually 0 s, so a red extra is 'not judged' and the lane waits. In the 2026-12-02 09:02 train both walls ran out (09:36:06, 09:56:29): about 30 of 64.1 gate minutes gave no verdict and 3 lanes landed. Reading 2 (ruled out): raise LIVE_EXTRA_WALL_S. It hides the cost, makes every train longer and still leaves the base judgment with the remainder; the cap is right, the use of it is not.
## Assumptions (confidence)
## Acceptance criteria
- [ ] _extra_run runs its names as one parallel run.py call (run.py -j), not serial LIVE_EXTRA_CHUNK runs, and _base_extra_red gets its own bounded wall instead of what the extras left (often 0 s); a test pins both — verify with `python3 plugin/tests/run.py test_lane_train test_train -k extra`
- [ ] NUMBERS: wall seconds of the extra run on the same 12-module set before and after, measured in the lane and written in the close — verify with `python3 plugin/tests/run.py test_lane_train -k live_shape`
## Non-goals
## Approach (options → choice → why)
Option 1: one _shape_run call naming every extra (run.py -j parallelises the modules); a cut marks all names unrun, so keep per-class red from the run record. likely outcome: extra wall drops to about the slowest module (minutes, not 15). Option 2: use-what-exists: keep the chunks but run them concurrently through the existing run_command slots (threads over _shape_run). fails if: N concurrent run.py each spawn -j workers and oversubscribe the CPU the train shares with builders. Option 3: do-less: make LIVE_EXTRA_CHUNK large (all names) and leave the base wall alone. fails if: _base_extra_red still gets 0 s whenever the extras are slow, which is the second half of the waste. Option 4: give _base_extra_red its own bounded wall (a fixed share, e.g. SHAPE_WALL_S / 3, run only for the red modules) rather than the remainder. likely outcome: a red extra gets a red-on-base or new-red verdict in the same train instead of no verdict. Choice 1+4 (80%): one parallel call removes the serial waste with the least code, and a wall of its own makes a red extra judged instead of parked; test pins one call for N names and a non-zero base wall after a spent extra wall.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanepilot.py, docs/map/ops-1.md, plugin/tests/test_lanes.py; past FIXes T-6677, T-6698, T-6896, T-8282.
## Execution prompt
## Steps
1. [x] Red test: N extra names make one _shape_run call, and the base judgment gets a non-zero wall when the extras spent theirs
2. [x] Run the extras as one call (run.py parallelises it); keep unrun/red semantics per class; give _base_extra_red a bounded wall of its own
3. [x] Measure before/after on one real 12-module set; write NUMBERS
## Resume here
<!-- auto -->
- 2026-12-02T17:32:38Z step 3/3: Measure before/after on one real 12-module set; write NUMBERS
- git: worktree-agent-afac4e5fbea6ee809; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_train -k extra` → exit 0 · Ran 9 tests in 2.9s (5 jobs, 14 at a time; slowest: CloserParallel 1s, Train.test_live_shape_an_extra_module_only_red_on_a_base_with_no_verdict_carries_no_repo_reds_and_is_not_refused 0s, Train.test_live_shape_extra_base_judgment_gets_its_own_wall_after_the_extras_spend_theirs 0s; cpu 2.4 s) / OK [ran] [tree b0fa6ee02ddc] [world c30dcdb9a4] (2026-12-02T17:07:03Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train test_train -k extra` → exit 0 · Ran 9 tests in 2.9s (5 jobs, 14 at a time; slowest: CloserParallel 1s, Train.test_live_shape_an_extra_module_only_red_on_a_base_with_no_verdict_carries_no_repo_reds_and_is_not_refused 0s, Train.test_live_shape_extra_base_judgment_gets_its_own_wall_after_the_extras_spend_theirs 0s; cpu 2.4 s) / OK [ran] [tree b0fa6ee02ddc] [world c30dcdb9a4] (2026-12-02T17:07:03Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k live_shape` → ✗ exit 1 · File "~/.claude/foreman/.claude/worktrees/agent-afac4e5fbea6ee809/plugin/lib/sampo/train.py", line 3290, in _run / if live and merged and (shape := _live_shape(wt, p, main, base, files=tfiles, own=own_tests)).verdict != "green":  # T-5590, T-5805: the batch's new repo-shape reds, once [ran] [tree b0fa6ee02ddc] [world c30dcdb9a4] (2026-12-02T17:07:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 18 tests in 17.6s (18 jobs, 14 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 7s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 7s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 5s; cpu 28.1 s; waited 13 s of 18 s wall for a slot (73%), 105 s summed over jobs) / OK [ran] [tree bc00b64af471] [world c30dcdb9a4] (2026-12-02T17:07:45Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 18 tests in 17.6s (18 jobs, 14 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 7s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 7s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 5s; cpu 28.1 s; waited 13 s of 18 s wall for a slot (73%), 105 s summed over jobs) / OK [ran] [tree bc00b64af471] [world c30dcdb9a4] (2026-12-02T17:07:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_train -k extra` → exit 0 · Ran 9 tests in 24.2s (5 jobs, 14 at a time; slowest: CloserParallel 2s, Train.test_live_shape_extra_base_judgment_gets_its_own_wall_after_the_extras_spend_theirs 2s, Train.test_live_shape_an_extra_module_only_red_on_a_base_with_no_verdict_carries_no_repo_reds_and_is_not_refused 1s; cpu 3.2 s; waited 17 s of 24 s wall for a slot (71%), 70 s summed over jobs) / OK [ran] [tree c15188a66332] [world c30dcdb9a4] (2026-12-02T17:41:42Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train test_train -k extra` → exit 0 · Ran 9 tests in 24.2s (5 jobs, 14 at a time; slowest: CloserParallel 2s, Train.test_live_shape_extra_base_judgment_gets_its_own_wall_after_the_extras_spend_theirs 2s, Train.test_live_shape_an_extra_module_only_red_on_a_base_with_no_verdict_carries_no_repo_reds_and_is_not_refused 1s; cpu 3.2 s; waited 17 s of 24 s wall for a slot (71%), 70 s summed over jobs) / OK [ran] [tree c15188a66332] [world c30dcdb9a4] (2026-12-02T17:41:42Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 18 tests in 40.4s (18 jobs, 14 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 16s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 13s, Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none 11s; cpu 31.0 s; waited 20 s of 40 s wall for a slot (50%), 210 s summed over jobs) / OK [ran] [tree c15188a66332] [world c30dcdb9a4] (2026-12-02T17:42:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_train -k extra` → exit 0 · Ran 9 tests in 28.0s (5 jobs, 14 at a time; slowest: CloserParallel 1s, Train.test_live_shape_extra_base_judgment_gets_its_own_wall_after_the_extras_spend_theirs 1s, Train.test_live_shape_an_extra_module_only_red_on_a_base_with_no_verdict_carries_no_repo_reds_and_is_not_refused 1s; cpu 3.0 s; waited 20 s of 28 s wall for a slot (72%), 73 s summed over jobs) / OK [ran] [tree c15188a66332d65894e5e991bfce3bd31ba94d4e] [world c30dcdb9a4] (2026-12-02T17:56:40Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 18 tests in 39.3s (18 jobs, 14 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 14s, Train.test_live_shape_pair_parks_both_lanes_of_a_red_that_needs_them_together_and_lands_the_third 10s, Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none 10s; cpu 31.4 s; waited 32 s of 39 s wall for a slot (80%), 292 s summed over jobs) / OK [ran] [tree c15188a66332d65894e5e991bfce3bd31ba94d4e] [world c30dcdb9a4] (2026-12-02T17:56:40Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c15188a66332] (2026-12-02T18:02:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c15188a66332] (2026-12-02T18:02:59Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c15188a66332] (2026-12-02T18:03:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c15188a66332] (2026-12-02T18:03:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c15188a66332] (2026-12-02T18:03:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_train -k extra` → exit 0 · Ran 9 tests in 34.3s (5 jobs, 14 at a time; slowest: Train.test_live_shape_an_extra_module_only_red_on_a_base_with_no_verdict_carries_no_repo_reds_and_is_not_refused 1s, Train.test_live_shape_extra_run_is_one_parallel_call_and_names_what_its_cap_leaves_unrun 1s, CloserParallel 1s; cpu 8.6 s; waited 20 s of 34 s wall for a slot (59%), 83 s summed over jobs) / OK [ran] [tree a66832950e3d312abbb683e7f9d4f3d966c0c056] [world c30dcdb9a4] (2026-12-02T18:31:10Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 18 tests in 51.5s (18 jobs, 14 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 20s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 20s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 14s; cpu 33.5 s; waited 46 s of 52 s wall for a slot (89%), 341 s summed over jobs) / OK [ran] [tree a66832950e3d312abbb683e7f9d4f3d966c0c056] [world c30dcdb9a4] (2026-12-02T18:31:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a66832950e3d] (2026-12-02T18:37:30Z)
- (audit intent) `fm audit run (findings deferred to T-10167)` → ok [tree a66832950e3d] (2026-12-02T18:37:31Z)
- (audit adversary) `fm audit run (findings deferred to T-10167)` → ok [tree a66832950e3d] (2026-12-02T18:37:32Z)
## Log
- 2026-12-02T16:59:51Z created
- 2026-12-02T17:03:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10104.builder.md
- 2026-12-02T17:05:27Z focused
- 2026-12-02T17:05:27Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-02T17:05:44Z focused
- 2026-12-02T18:03:52Z lane pilot: sampo audit prep needs a git repository; no lens asked for changes, so nothing is stamped: the next sweep reads 0c4b14266553 again
- 2026-12-02T21:02:08Z merged worktree-agent-afac4e5fbea6ee809 in merge train
- 2026-12-02T21:02:20Z land: close refused: T-10104 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10104, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 1d7091099687 0c4b142665 9e8ea7ebf0d7
- 2026-12-03T02:25:28Z land: close refused: T-10104 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10104, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 1d7091099687 0c4b142665 658827d7068b
- 2026-12-03T04:04:53Z land: close refused: T-10104 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10104, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 1d7091099687 0c4b142665 d58d8f6f420a
- 2026-12-03T06:30:38Z land: close refused: T-10104 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-10104, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lan… @ 1d7091099687 0c4b142665 9a0e20653e24
- 2026-12-03T07:51:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afac4e5fbea6ee809
- 2026-12-03T07:51:50Z left for a hand close T-10104: its merge is on trunk; its lane is removed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, active, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forgi…
- T-9715 [FIX M, active, 2 steps] A runner near its --max leaves its free slots empty while runnable work waits, and nothing can raise a live run's cap — lesson: a finish …
- T-6764 [FIX M, active, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A park…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
