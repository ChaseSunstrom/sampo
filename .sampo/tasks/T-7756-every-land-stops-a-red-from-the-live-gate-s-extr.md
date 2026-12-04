---
id: T-7756
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py, plugin/tests/test_lane_train.py]
depends_on: []
source: discovered
created: 2026-11-28T21:41:56Z
updated: 2026-11-28T22:35:08Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_livegate.py -q, python3 -m pytest plugin/tests/test_shape.py -q, python3 -m pytest plugin/tests/test_extras.py -q]
base: 529b49cc99f5126760da10c39c619d6899e53427
base_tree: c14de155e8a62a8c255880078b9009c874e2b647
ptier: small
ptier_why: claimed S
verified: strong
review_tree: 8f0f34642c78
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-7767
deferred_tree: 8f0f34642c78
reviewed_tip: a12a769f0fe00c26a5ac1e88ba31b02fe90af721
accepted_tip: a12a769f0fe00c26a5ac1e88ba31b02fe90af721
accepted_at: 1795904587.0
lane_stop: merged 2026-11-28T22:35:06Z
---
# Every land stops: a red from the live gate's extra scans hits the repo-shape base-verdict guard, though no repo-shape base run was needed
## Raw request
> Every land stops: a red from the live gate's extra scans hits the repo-shape base-verdict guard, though no repo-shape base run was needed
## Interpretation
Two T-7666 defects stop or weaken every land: (1) shape_split asks for a repo-shape base verdict on any red, but an extras-only red never runs the repo-shape base, so every such land stops with 'has no verdict'; (2) _live_extra_names reads the map's test paths (plugin/tests/test_x.py) as run.py module names, so _live_shape drops every affected module as 'no such module' and a class a lane turned red lands. The intake scope (livegate.py, shape.py, extras.py) named files that do not exist; the code is train.py.
## Assumptions (confidence)
## Acceptance criteria
- [x] the two T-7666 extra-scan cull tests pass — verify with `python3 plugin/tests/run.py test_lane_train::Train -k live_shape`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] guard in shape_split asks for a base verdict only for the reds it needs one for; tests red first
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → ✗ exit 1 · Ran 13 tests in 24.6s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_ … d_once_in_full 4s; cpu 24.7 s; waited 13 s of 25 s wall for a slot (51%), 79 s summed over jobs; left free slots to others: a priority run 2 s of 25 s wall) / FAILED (2 classes: test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none, test_lane_train.Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it) (start tree + this task's tests) [ran] [tree 0047a5293735] [world c30dcdb9a4] (2026-11-28T21:46:02Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → ✗ exit 1 · Ran 13 tests in 12.8s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_ … pair_parks_both_lanes_of_a_red_that_needs_them_together_and_lands_the_third 4s; cpu 18.2 s; waited 7 s of 13 s wall for a slot (54%), 40 s summed over jobs) / FAILED (2 classes: test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none, test_lane_train.Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it) [ran] [tree 0047a5293735] [world c30dcdb9a4] (2026-11-28T21:46:02Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → ✗ exit 1 · Ran 13 tests in 10.8s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_ … ps_the_land_with_nothing_parked 4s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 4s; cpu 22.3 s) / FAILED (2 classes: test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none, test_lane_train.Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it) (start tree + this task's tests) [ran] [tree 0047a5293735] [world c30dcdb9a4] (2026-11-28T21:50:56Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → ✗ exit 1 · Ran 13 tests in 5.4s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_par … l_run_gets_one_more_split_on_it 4s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 3s; cpu 17.7 s) / FAILED (2 classes: test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none, test_lane_train.Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it) [ran] [tree 0047a5293735] [world c30dcdb9a4] (2026-11-28T21:50:56Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train::Train -k whole_tree_scan` → red as expected (exit 1) · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Train 1s; cpu 2.1 s) / FAILED (1 classes: test_lane_train.Train) [ran] [tree 0047a5293735] [world c30dcdb9a4] (2026-11-28T21:51:32Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → ✗ exit 1 · Ran 13 tests in 9.0s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_par … l_run_gets_one_more_split_on_it 4s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 3s; cpu 21.4 s) / FAILED (2 classes: test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none, test_lane_train.Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it) (start tree + this task's tests) [ran] [tree 0047a5293735] [world c30dcdb9a4] (2026-11-28T21:52:18Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → ✗ exit 1 · Ran 13 tests in 4.8s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_o … ps_the_land_with_nothing_parked 3s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 3s; cpu 17.1 s) / FAILED (2 classes: test_lane_train.Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it, test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none) [ran] [tree 0047a5293735] [world c30dcdb9a4] (2026-11-28T21:52:18Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → ✗ exit 1 · Ran 13 tests in 8.4s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_par … l_run_gets_one_more_split_on_it 3s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 3s; cpu 20.7 s) / FAILED (2 classes: test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none, test_lane_train.Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it) (start tree + this task's tests) [ran] [tree 2186be8efe14] [world c30dcdb9a4] (2026-11-28T21:52:43Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → ✗ exit 1 · Ran 13 tests in 8.9s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 4s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 4s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 3s; cpu 21.8 s) / FAILED (1 classes: test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none) [ran] [tree 2186be8efe14] [world c30dcdb9a4] (2026-11-28T21:52:43Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train::Train -k affected_class_red_only` → red as expected (exit 1) · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Train 1s; cpu 1.9 s) / FAILED (1 classes: test_lane_train.Train) [ran] [tree 2186be8efe14] [world c30dcdb9a4] (2026-11-28T21:52:50Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train::Train -k affected_class_red_only` → red as expected (exit 1) · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: Train 1s; cpu 2.0 s) / FAILED (1 classes: test_lane_train.Train) [ran] [tree 44d29dcea627] [world c30dcdb9a4] (2026-11-28T21:55:14Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train::Train -k live_shape test_train::ShapeExtraRed test_train::ShapeKnownRed test_train::CullAllRed` → ✗ exit 1 · run.py: no test matches test_train::ShapeKnownRed, test_train::CullAllRed with -k live_shape [ran] [tree c88c4afb0cf3] [world c30dcdb9a4] (2026-11-28T21:56:34Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → exit 0 · Ran 13 tests in 3.7s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 3s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 3s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 2s; cpu 16.5 s) / OK [ran] [tree c88c4afb0cf3] [world c30dcdb9a4] (2026-11-28T21:56:42Z)
- (step 1) `python3 plugin/tests/run.py test_train` → ✗ exit 1 · Ran 406 tests in 172.6s (211 jobs, 16 at a time; slowest: LeftoverKnownRed 89s, PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_as_one_train 70s, PipelineLanesTrainFirst.test_pipeline_lane_among_20_feature_lanes_trains_first_when_live 62s; cpu 559.4 s; waited 60 s of 173 s wall for a slot (35%), 212 s summed over jobs; left free slots to others: a priority run 1 s of 173 s wall); 1 more green in the cache / FAILED (1 classes: test_train.ExcuseSitesKnownRed) [ran] [tree c88c4afb0cf3] [world c30dcdb9a4] (2026-11-28T21:59:36Z)
- `python3 plugin/tests/run.py test_train::ExcuseSitesKnownRed` → exit 0 · Ran 5 tests in 42.1s (1 jobs, 16 at a time; slowest: ExcuseSitesKnownRed 7s; cpu 28.6 s) / OK (start tree + this task's tests) [ran] [tree c88c4afb0cf3] [world c30dcdb9a4] (2026-11-28T22:00:41Z)
- `python3 plugin/tests/run.py test_train::ExcuseSitesKnownRed` → ✗ exit 1 · Ran 5 tests in 12.6s (5 jobs, 16 at a time; slowest: ExcuseSitesKnownRed.test_every_function_that_excuses_a_red_consults_the_lanes_own_tests_or_says_why_not 1s, ExcuseSitesKnownRed.test_the_allowlist_holds_no_stale_or_reasonless_entry 1s, ExcuseSitesKnownRed.test_the_base_red_put_back_and_the_base_split_ask_the_lane_not_a_frozen_list 1s; cpu 12.2 s) / FAILED (1 classes: test_train.ExcuseSitesKnownRed.test_every_function_that_excuses_a_red_consults_the_lanes_own_tests_or_says_why_not) [ran] [tree c88c4afb0cf3] [world c30dcdb9a4] (2026-11-28T22:00:41Z)
- (step 1) `python3 plugin/tests/run.py test_train` → exit 0 · Ran 370 tests in 498.9s (231 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_as_one_train 180s, PipelineLanesTrainFirst.test_pipeline_lane_among_20_feature_lanes_trains_first_when_live 178s, ExpressTrainsTogether.test_express_live_train_of_an_explicit_batch_4_runs_4_then_3 134s; cpu 572.3 s; waited 245 s of 499 s wall for a slot (49%), 1706 s summed over jobs); 37 more green in the cache / OK [ran] [tree 3d3f7f142935] [world c30dcdb9a4] (2026-11-28T22:10:30Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → exit 0 · Ran 13 tests in 10.3s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 5s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 4s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 4s; cpu 19.8 s; waited 7 s of 10 s wall for a slot (70%), 47 s summed over jobs) / OK [ran] [tree 3d3f7f142935] [world c30dcdb9a4] (2026-11-28T22:11:05Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → ✗ exit 1 · Ran 13 tests in 14.6s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_pa … l_run_gets_one_more_split_on_it 4s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 4s; cpu 22.1 s) / FAILED (2 classes: test_lane_train.Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none, test_lane_train.Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it) (start tree + this task's tests) [ran] [tree 3d3f7f142935] [world c30dcdb9a4] (2026-11-28T22:12:15Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → exit 0 · Ran 13 tests in 20.0s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 15s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 11s, Train.test_live_shape_pair_parks_both_lanes_of_a_red_that_needs_them_together_and_lands_the_third 10s; cpu 20.4 s; waited 9 s of 20 s wall for a slot (46%), 56 s summed over jobs) / OK [ran] [tree 3d3f7f142935] [world c30dcdb9a4] (2026-11-28T22:12:15Z)
- (step 1) `python3 plugin/tests/run.py test_train::ShapeExtraRed test_train::ExcuseSitesKnownRed` → exit 0 · Ran 10 tests in 12.8s (6 jobs, 16 at a time; slowest: ExcuseSitesKnownRed.test_the_named_excuse_sites_each_consult_the_lanes_own_tests 1s, ExcuseSitesKnownRed.test_the_allowlist_holds_no_stale_or_reasonless_entry 1s, ExcuseSitesKnownRed.test_every_function_that_excuses_a_red_consults_the_lanes_own_tests_or_says_why_not 1s; cpu 15.5 s) / OK [ran] [tree 8576968cb416] [world c30dcdb9a4] (2026-11-28T22:12:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → exit 0 · Ran 13 tests in 8.2s (13 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 5s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 5s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 4s; cpu 19.6 s) / OK [ran] [tree 8576968cb416] [world c30dcdb9a4] (2026-11-28T22:13:54Z)
- (audit edge) `self: read the whole diff; the base guard now fires only for a red whose repo-shape run gave it (repo_reds), checked on the first red and each round's full red; the map's test paths become run.py module names (plugin/tests/test_x.py -> test_x), others dropped; the excuse-site allowlist names the nested guard, which forgives nothing` → a narrowed subset run whose reds are only extra modules asks no base run; a mixed red keeps the base guard (repo_reds non-empty); a test path outside plugin/tests or not .py is no extra (ShapeExtraRed test) [tree 8576968cb416] (2026-11-28T22:13:54Z)
- (audit intent) `self: read the whole diff; the base guard now fires only for a red whose repo-shape run gave it (repo_reds), checked on the first red and each round's full red; the map's test paths become run.py module names (plugin/tests/test_x.py -> test_x), others dropped; the excuse-site allowlist names the nested guard, which forgives nothing` → both T-7666 land tests pass (whole_tree_scan, affected_class) and were red on the start tree (prove) [tree 8576968cb416] (2026-11-28T22:13:54Z)
- (audit self) `self: read the whole diff; the base guard now fires only for a red whose repo-shape run gave it (repo_reds), checked on the first red and each round's full red; the map's test paths become run.py module names (plugin/tests/test_x.py -> test_x), others dropped; the excuse-site allowlist names the nested guard, which forgives nothing` → no findings [tree 8576968cb416] (2026-11-28T22:13:54Z)
- `python3 plugin/tests/run.py test_lane_train::Train -k live_shape` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T22:13:54Z [ran] [tree 8576968cb416] [world c30dcdb9a4] (2026-11-28T22:14:22Z)
- (audit edge) `self: read the whole diff; the base guard now fires only for a red whose repo-shape run gave it (repo_reds), checked on the first red and each round's full red; the map's test paths become run.py module names (plugin/tests/test_x.py -> test_x), others dropped; the excuse-site allowlist names the nested guard, which forgives nothing` → a narrowed subset run whose reds are only extra modules asks no base run; a mixed red keeps the base guard (repo_reds non-empty); a test path outside plugin/tests or not .py is no extra (ShapeExtraRed test) [tree 8576968cb416] (2026-11-28T22:14:22Z)
- (audit intent) `self: read the whole diff; the base guard now fires only for a red whose repo-shape run gave it (repo_reds), checked on the first red and each round's full red; the map's test paths become run.py module names (plugin/tests/test_x.py -> test_x), others dropped; the excuse-site allowlist names the nested guard, which forgives nothing` → both T-7666 land tests pass (whole_tree_scan, affected_class) and were red on the start tree (prove) [tree 8576968cb416] (2026-11-28T22:14:22Z)
- (audit self) `self: read the whole diff; the base guard now fires only for a red whose repo-shape run gave it (repo_reds), checked on the first red and each round's full red; the map's test paths become run.py module names (plugin/tests/test_x.py -> test_x), others dropped; the excuse-site allowlist names the nested guard, which forgives nothing` → no findings [tree 8576968cb416] (2026-11-28T22:14:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 34f747b6bd4b] (2026-11-28T22:18:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 34f747b6bd4b] (2026-11-28T22:18:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 34f747b6bd4b] (2026-11-28T22:19:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 34f747b6bd4b] (2026-11-28T22:19:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8f0f34642c78] (2026-11-28T22:22:27Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8f0f34642c78] (2026-11-28T22:22:29Z)
- (audit intent) `fm audit run (findings deferred to T-7767)` → ok [tree 8f0f34642c78] (2026-11-28T22:22:30Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 8f0f34642c78] (2026-11-28T22:23:03Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 8f0f34642c78] (2026-11-28T22:23:03Z)
- (audit intent) `fm audit run (findings deferred to T-7767)` → ok [tree 8f0f34642c78] (2026-11-28T22:23:03Z)
## Log
- 2026-11-28T21:41:56Z created
- 2026-11-28T21:42:01Z set priority=urgent
- 2026-11-28T21:42:05Z planning pass: scope plugin/lib/sampo/livegate.py, plugin/lib/sampo/shape.py, plugin/lib/sampo/extras.py
- 2026-11-28T21:42:05Z lane: ~/.claude/foreman.lanes/T-7756 on foreman/T-7756
- 2026-11-28T22:11:26Z set scope=['plugin/lib/sampo/train.py', 'plugin/tests/test_train.py', 'plugin/tests/test_lane_train.py']
- 2026-11-28T22:14:28Z affected tests waived: train.py links 389 of 760 test files; test_train (370 green) and the land's live-shape tests ran here, and the land train's own gate runs the rest of the affected set before it reaches trunk
- 2026-11-28T22:14:31Z done
- 2026-11-28T22:14:40Z committed 0ab5248294 (4 files)
- 2026-11-28T22:35:06Z merged foreman/T-7756 in merge train
- 2026-11-28T22:35:08Z lane removed: ~/.claude/foreman.lanes/T-7756
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- T-7666 landed with its two own land tests red and its affected-module gate never running (paths read as module names): a gate's own end-to-end test must run at the lane's close, and a 'no such module' skip should be loud
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_train.py
- plugin/tests/test_train.py
## Close fields
CHANGELOG: The live gate's base-verdict guard asks only about reds the repo's shape explains, and its affected modules run under their module names (map paths are mapped to modules), so an extras-only red no longer stops a land with "has no verdict" (T-7756)
DOCS: none: internal gate behaviour, no command, flag or output a user reads changed
LESSON: A list of map paths handed to a runner that wants module names selects nothing and passes silently; convert at the boundary and test the converted list, not the input
WHY-NOT-CAUGHT: the gate's tests fed module names directly, so the path-to-module step that the live caller needs was never exercised
