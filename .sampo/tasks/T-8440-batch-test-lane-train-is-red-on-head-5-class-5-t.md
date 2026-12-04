---
id: T-8440
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_lane_train.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:17Z
updated: 2026-12-03T05:19:51Z
asked: derived
batch: [T-7735, T-7791, T-7815, T-7901, T-8083, T-8118, T-8184, T-8187]
inferred_deps: [T-6681, T-6807, T-6831]
inferred_why: T-6681: named in its request; T-6807: named in its request; T-6831: named in its request
planned_by: run-plan
rival_at: 2026-11-30T02:48:48Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run]
base: a839afdf9a5b81b5e101aaf1f77000696283c6c4
base_tree: 8a935081048c22aae0e56ab0771fa9645f208fae
reviewed_tip: c6e2ed59b712e9aad864e7c96a65b1abe6a8a3fe
ptier: normal
ptier_why: claimed M; 7 files; 200 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
accepted_tip: c6e2ed59b712e9aad864e7c96a65b1abe6a8a3fe
accepted_at: 1796078025.3
lane_stop: merged 2026-12-01T01:26:59Z
lane_stop_tip: 036aadb02c9ac57420a5f4a7920bb5962ea030e5
run_kept: ~/.claude/foreman.lanes/T-8440
recoveries: [run_unfinished@2026-11-30T21:21:44Z]
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-11-30T21:23:29Z
plan0_scope: [plugin/tests/test_lane_train.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py]
builder_model: haiku
pilot_for: tip:c6e2ed59b712e9aad864e7c96a65b1abe6a8a3fe
review_tree: b44b0c744759
pilot_tip: c6e2ed59b712e9aad864e7c96a65b1abe6a8a3fe
pilot_inputs: cfb90f692e1cd5a20d2fc050acc40bdc4273182f84a5e40c2b4ced0273024be6
pilot_code: a17b29229de6
pilot_ok: [edge:c6e2ed59b712e9aad864e7c96a65b1abe6a8a3fe]
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T21:39:36Z
changes_asked_tree: 718c8bed599a
pilot_reason: settled: its MEDIUM and LOW findings are deferred to a follow-up, no review run
pilot_done_at: 2026-11-30T22:33:48Z
pilot_exc_tip: c6e2ed59b712e9aad864e7c96a65b1abe6a8a3fe
pilot_exc_tries: 1
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T21:44:51Z
deferred_to: T-9117
deferred_tree: 718c8bed599a
pilot_done_for: tip:c6e2ed59b712e9aad864e7c96a65b1abe6a8a3fe
pilot_done_tip: c6e2ed59b712e9aad864e7c96a65b1abe6a8a3fe
pilot_outcome: accepted
verified: strong
unproven: [meaning]
---
# Batch: test_lane_train is red on HEAD: 5 class…; 5 test_lane_train tests red on the pare…; test_lane_train map-union fo…
## Raw request
> T-7735: FIX: test_lane_train is red on HEAD: 5 classes (test_map_union_follow_up, test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so, the two test_live_shape whole-tree/affected cull tests, Covered.test_a_green_owner_probe_keeps_the_map_follow_up...) fail with no working-tree change
> T-7791: FIX: 5 test_lane_train tests red on the parent commit 043ee04a91 too (not from T-6681): test_map_union_follow_up, test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so, Covered.test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one (map merge: 'left out T-0002: conflicts with an earlier lane'), test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it, test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none; find whether the map driver or the shape run is the cause
> T-7815: FIX: test_lane_train map-union follow-up reds on trunk a14ffe48a: test_map_union_follow_up, test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one, test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so (T-4375/T-5472): 'left out T-0002: conflicts with an earlier lane in the train: docs/map/ops.md' where both must land; suspect the T-6360 overlap split or T-7756 train.py changes
> T-7901: FIX: sampo lane precheck's repo-shape run keeps no output and reruns no base-red class: T-7801 was refused 4 times on test_docs.Site (a class its diff can't reach) with nothing saying which test failed or whether trunk's own archived tree is red too; save the run's output beside the refusal and rerun red classes on trunk's tree first, as the land does (base rerun green)
> T-8083: FIX: test_lane_train: four classes are red at HEAD with no change of T-6807 (test_map_union_follow_up, test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so, test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class, Covered.test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one); find the review-hold or train change that broke them and restore
> T-8118: FIX: a single-lane merge keeps a docs/map line both sides rewrote (kept twice, no read: lanes._map_merged drops _union_map's doubled list), and doctor _repeated_keys misses restated entries whose text differs past 40 chars (files-lib-4.md:19-20 fmselfcheck pair, T-5366)
> T-8184: FIX: a renamed known class (suite exit 5, no class named) reruns the full suite, and the other known classes stay unjudged; the existing test test_a_known_class_rerun_that_names_no_red_class_does_not_hold_the_sweep documents it as intentional (review of T-6831)
> T-8187: FIX: _fresh_shape forgives a red base class with no recorded base ids when the merged run names no failing id in it (T-5811 restored the committed rule; an unparsed new failure there passes)
## Interpretation
Reading 1: do T-7735, T-7791, T-7815, T-7901, T-8083, T-8118, T-8184, T-8187 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8440. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7735: test_lane_train is red on HEAD: 5 classes (test_map_union_follow_up,… works — verify with `python3 plugin/tests/run.py test_lane_train`
- [x] T-7791: 5 test_lane_train tests red on the parent commit 043ee04a91 too (not from T-6681):… works — verify with `python3 plugin/tests/run.py test_lane_train`
- [x] T-7815: test_lane_train map-union follow-up reds on trunk a14ffe48a: test_map_union_follow_up,… works — verify with `python3 plugin/tests/run.py test_lane_train -k map_union`
- [x] T-7901: Sampo lane precheck's repo-shape run keeps no output and reruns no base-red class:… works — verify with `python3 plugin/tests/run.py test_lane_train -k shape_run`
- [x] T-8083: the four test_lane_train classes red at HEAD (map union follow-up, map rewrite on both sides, live land shape base red, green owner probe) pass — verify with `python3 plugin/tests/run.py test_lane_train -k map_union -k map_rewrite -k live_land_shape_base_red -k green_owner_probe`
- [x] T-8990: a batch member dropped while batched stays dropped when its host closes — verify with `python3 plugin/tests/run.py test_batch -k dropped_while_batched`
## Non-goals
## Approach (options → choice → why)
1. Batch as one: one plan read, one gate run, one review, one commit, covering all eight members. Fails if: the members share one cause and a partial fix leaves the others red, or the map driver and the shape run need separate fixes. Likely outcome: one review, the lowest cost. 2. Split by cause: first find whether the map driver or the shape run is the cause (T-7791's open question), then batch the members by cause. Likely outcome: two commits, clearer blame, more plan reads. 3. Use what exists: the listed runner `python3 plugin/tests/run.py test_lane_train`, with -k keywords taken from the brief. Fails if: a keyword matches no test, so the gate fails until the test is found. 4. Do less: restore only the review-hold change in T-8083. Likely outcome: the other seven stay red. Choice 2 (55%): the member criteria point at two different code paths, so splitting by cause is more likely to restore a clean trunk; the batch shares one gate run only where the causes coincide.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_lane_land.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6745.
## Execution prompt
## Steps
1. [x] T-7735: test_lane_train is red on HEAD: 5 classes (test_map_union_follow_up,…
2. [x] T-7791: 5 test_lane_train tests red on the parent commit 043ee04a91 too (not from T-6681):…
3. [x] T-7815: test_lane_train map-union follow-up reds on trunk a14ffe48a: test_map_union_follow_up,…
4. [x] T-7901: Sampo lane precheck's repo-shape run keeps no output and reruns no base-red class:…
5. [x] T-8083: test_lane_train: four classes are red at HEAD with no change of T-6807…
6. [x] T-8990: _settle_batch leaves a closed member closed (test_batch -k dropped_while_batched)
## Resume here
## Docs impact
none: internal precheck, shape-cull and batch-settle behaviour; the precheck refusal itself names the kept log, and no user-facing doc describes these paths
## Verification evidence
- (step 4) `python3 plugin/tests/run.py test_lane_train -k shape_run` → exit 0 · Ran 7 tests in 3.1s (7 jobs, 16 at a time; slowest: Train.test_shape_run_a_module_that_fails_to_import_is_run_bare_not_dropped_as_green 0s, Train.test_shape_run_names_the_classes_it_is_given_and_a_class_the_tree_lacks_is_not_red 0s, Train.test_shape_run_a_red_class_that_prints_the_no_match_phrase_stays_red 0s; cpu 2.9 s) / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:37:38Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k map_union` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 16 at a time; slowest: Train 3s; cpu 3.8 s) / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:37:49Z)
- (step 5) `python3 plugin/tests/run.py test_lane_train -k review_hold` → ✗ exit 1 · run.py: no test matches test_lane_train with -k review_hold · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:37:53Z)
- (step 5) `python3 plugin/tests/run.py test_lane_train -k map_union -k map_rewrite -k live_land_shape_base_red -k green_owner_probe` → exit 0 · Ran 4 tests in 14.7s (4 jobs, 16 at a time; slowest: Train.test_map_union_follow_up 4s, Covered 3s, Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class 3s; cpu 9.5 s; waited 10 s of 15 s wall for a slot (71%), 20 s summed over jobs) / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:38:39Z)
- (step 6) `python3 plugin/tests/run.py test_batch -k dropped_while_batched` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Batch 1s; cpu 1.6 s) / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:38:53Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 201 tests in 188.5s (188 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 12s, SelfResolve.test_overlapping_lanes_train_in_two_passes_with_the_merge_between 7s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 7s; cpu 297.8 s; waited 165 s of 188 s wall for a slot (88%), 2026 s summed over jobs; left free slots to others: a priority run 44 s of 188 s wall); 35 more green in the cache / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:40:43Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 2 tests in 17.3s (2 jobs, 16 at a time; slowest: ReviewBeforeTrain 2s, LandNice 0s; cpu 15.6 s); 234 more green in the cache / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:41:29Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 2 tests in 16.8s (2 jobs, 16 at a time; slowest: ReviewBeforeTrain 1s, LandNice 0s; cpu 15.4 s); 234 more green in the cache / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:42:14Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_train -k map_union` → exit 0 · Ran 1 tests in 6.1s (1 jobs, 16 at a time; slowest: Train 3s; cpu 3.9 s) / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:42:23Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_train -k shape_run` → exit 0 · Ran 7 tests in 2.7s (7 jobs, 16 at a time; slowest: Train.test_shape_run_a_module_that_fails_to_import_is_run_bare_not_dropped_as_green 0s, Train.test_shape_run_keeps_a_red_runs_output_where_it_is_asked_and_a_green_run_keeps_none 0s, Train.test_shape_run_a_red_class_that_prints_the_no_match_phrase_stays_red 0s; cpu 3.0 s) / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:42:28Z)
- (ac 6) `python3 plugin/tests/run.py test_batch -k dropped_while_batched` → exit 0 · Ran 1 tests in 6.9s (1 jobs, 16 at a time; slowest: Batch 1s; cpu 1.6 s) / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:42:38Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 2 tests in 18.7s (2 jobs, 16 at a time; slowest: ReviewBeforeTrain 1s, LandNice 0s; cpu 15.3 s); 234 more green in the cache / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:43:02Z)
- (ac 5) `python3 plugin/tests/run.py test_lane_train -k map_union -k map_rewrite -k live_land_shape_base_red -k green_owner_probe` → exit 0 · Ran 4 tests in 9.3s (4 jobs, 16 at a time; slowest: Train.test_map_union_follow_up 3s, Covered 3s, Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class 3s; cpu 9.3 s) / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:43:14Z)
- (audit edge) `read the lanes.py, train.py and cli.py diff for empty, unnamed and module-versus-class cases: _names_red on an empty or unnamed base red, a module key against a class name and the reverse, _keep_output on an unwritable path, a pass after a red, and _settle_batch on a member closed or dropped before its host` → all fail closed: an unnamed base red or a module-level base red against a class key reads as green, so the park is kept, never forgiven; an unwritable keep path is skipped and the refusal still names its classes; a pass removes the stale log; a dropped member stays dropped and gets no done_in (test_batch dropped_while_batched, test_lane_train shape_run, 236 tests OK) [tree 25bec385142e] (2026-11-30T18:43:52Z)
- (audit intent) `matched each of the six member tasks' asks (T-7735, T-7791, T-7815, T-7901, T-8083, T-8990) to its commit and its criterion's test` → each member is met by its own commit and test, and all six criteria have run evidence; the test_train reds ExcuseSitesKnownRed and StandingShip are red on trunk too, tracked by T-8817 and T-8416, not from this lane [tree 25bec385142e] (2026-11-30T18:43:52Z)
- `python3 plugin/tests/run.py test_batch -k dropped_while_batched` → ✗ exit 1 · Ran 1 tests in 9.6s (1 jobs, 16 at a time; slowest: Batch 1s; cpu 7.1 s) / FAILED (1 classes: test_batch.Batch) (start tree + this task's tests) [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:44:16Z)
- `python3 plugin/tests/run.py test_batch -k dropped_while_batched` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Batch 1s; cpu 1.6 s) / OK · ran in lane ../foreman.lanes/T-8440 [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T18:44:16Z)
- (ac 4) `timeout 600 python3 plugin/tests/run.py test_lane_train -k shape_run 2>&1 | tail -60` → exit 0 · Ran 7 tests in 25.0s (7 jobs, 16 at a time; slowest: Train.test_shape_run_a_module_that_fails_to_import_is_run_bare_not_dropped_as_green 1s, Train.test_shape_run_names_the_classes_it_is_given_and_a_class_the_tree_lacks_is_not_red 1s, Train.test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree 1s; cpu 3.6 s; waited 20 s of 25 s wall for a slot (81%), 114 s summed over jobs) / OK [ran] [tree 25bec385142e] [world c30dcdb9a4] (2026-11-30T21:24:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b44b0c744759] (2026-11-30T21:43:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train` → exit 0 · (no output) [ran] [tree 718c8bed599a] [world c30dcdb9a4] (2026-11-30T21:49:56Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train` → exit 0 · (no output) [ran] [tree 718c8bed599a] [world c30dcdb9a4] (2026-11-30T21:49:56Z)
- (audit intent) `fm audit run (findings deferred to T-9117)` → ok [tree 718c8bed599a] (2026-11-30T22:33:28Z)
- (audit adversary) `fm audit run (findings deferred to T-9117)` → ok [tree 718c8bed599a] (2026-11-30T22:33:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 236 tests in 76.0s (185 jobs, 14 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, SelfResolve.test_a_conflict_park_is_resolved_and_merged_by_the_same_land_with_no_lead_call 9s, SelfResolve.test_overlapping_lanes_train_in_two_passes_with_the_merge_between 9s; cpu 261.0 s; waited 40 s of 76 s wall for a slot (53%), 265 s summed over jobs) / OK [ran] [tree c7d2f2449523] [world c30dcdb9a4] (2026-12-01T01:28:56Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 236 tests in 76.0s (185 jobs, 14 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, SelfResolve.test_a_conflict_park_is_resolved_and_merged_by_the_same_land_with_no_lead_call 9s, SelfResolve.test_overlapping_lanes_train_in_two_passes_with_the_merge_between 9s; cpu 261.0 s; waited 40 s of 76 s wall for a slot (53%), 265 s summed over jobs) / OK [ran] [tree c7d2f2449523] [world c30dcdb9a4] (2026-12-01T01:28:56Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_train -k map_union` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 14 at a time; slowest: Train 2s; cpu 3.5 s) / OK [ran] [tree c7d2f2449523] [world c30dcdb9a4] (2026-12-01T01:28:56Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_train -k shape_run` → exit 0 · Ran 7 tests in 2.0s (7 jobs, 14 at a time; slowest: Train.test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree 0s, Train.test_shape_run_at_precheck_forgives_a_class_red_on_trunks_own_tree_and_names_the_kept_output 0s, Train.test_shape_run_a_module_that_fails_to_import_is_run_bare_not_dropped_as_green 0s; cpu 2.5 s) / OK [ran] [tree c7d2f2449523] [world c30dcdb9a4] (2026-12-01T01:28:56Z)
- (ac 5) `python3 plugin/tests/run.py test_lane_train -k map_union -k map_rewrite -k live_land_shape_base_red -k green_owner_probe` → exit 0 · Ran 4 tests in 4.9s (4 jobs, 14 at a time; slowest: Train.test_map_union_follow_up 2s, Covered 2s, Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class 2s; cpu 8.3 s) / OK [ran] [tree c7d2f2449523] [world c30dcdb9a4] (2026-12-01T01:28:56Z)
- (ac 6) `python3 plugin/tests/run.py test_batch -k dropped_while_batched` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 14 at a time; slowest: Batch 0s; cpu 1.3 s) / OK [ran] [tree c7d2f2449523] [world c30dcdb9a4] (2026-12-01T01:28:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c6e2ed59b7)` → as recorded before the merge, after lane tip c6e2ed59b7 [tree c7d2f2449523] (2026-12-01T01:28:56Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c6e2ed59b7)` → as recorded before the merge, after lane tip c6e2ed59b7 [tree c7d2f2449523] (2026-12-01T01:28:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c6e2ed59b7)` → as recorded before the merge, after lane tip c6e2ed59b7 [tree c7d2f2449523] (2026-12-01T01:28:56Z)
## Log
- 2026-11-29T23:28:17Z created
- 2026-11-30T01:26:10Z finding 2026-11-29 19:25: test_map_union_follow_up and test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so are red at 9e1583e2e1 (before T-7134) as at 6f55c5dc8d: train._union_map returns None on _twinned (T-6457 twin refusal from T-6754, 7fbdf849c0/38a62b3e23) while these tests expect both rewrites kept; decide from T-6457 which stays and align the tests. test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class (expects nonzero, gets 0) undiagnosed, also red before T-7134. T-8472/T-8489 are duplicates of this.
- 2026-11-30T02:47:19Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:43:59Z planning pass: wrote dissent from one model call
- 2026-11-30T03:44:29Z planning pass: scope plugin/tests/test_lane_train.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py
- 2026-11-30T06:41:05Z overlap: T-8665 (in T-8672) scanner registry; the lane gate runs the scanners its diff touches (brainstorm T-8623)
- 2026-11-30T18:09:03Z lane: ~/.claude/foreman.lanes/T-8440 on foreman/T-8440
- 2026-11-30T18:22:47Z criterion 8 removed: T-8187: _fresh_shape forgives a red base class with no recorded base ids when the merged run… works — verify with `python3 plugin/tests/run.py test_lane_train -k fresh_shape`
- 2026-11-30T18:22:47Z step 8 removed: T-8187: _fresh_shape forgives a red base class with no recorded base ids when the merged run…
- 2026-11-30T18:22:48Z criterion 7 removed: T-8184: A renamed known class (suite exit 5, no class named) reruns the full suite, and the… works — verify with `python3 plugin/tests/run.py test_lane_train -k renamed_class`
- 2026-11-30T18:22:48Z step 7 removed: T-8184: A renamed known class (suite exit 5, no class named) reruns the full suite, and the…
- 2026-11-30T18:22:49Z criterion 6 removed: T-8118: FIX: a single-lane merge keeps a docs/map line both sides rewrote (kept twice, no read:… works — verify with `python3 plugin/tests/run.py test_lane_train -k single_lane`
- 2026-11-30T18:22:49Z step 6 removed: T-8118: FIX: a single-lane merge keeps a docs/map line both sides rewrote (kept twice, no read:…
- 2026-11-30T18:38:21Z criterion 5 verify: `python3 plugin/tests/run.py test_lane_train -k review_hold` → `python3 plugin/tests/run.py test_lane_train -k map_union -k map_rewrite -k live_land_shape_base_red -k green_owner_probe`
- 2026-11-30T18:38:21Z criterion 5 text: T-8083: test_lane_train: four classes are red at HEAD with no change of T-6807… works → T-8083: the four test_lane_train classes red at HEAD (map union follow-up, map rewrite on both sides, live land shape base red, green owner probe) pass
- 2026-11-30T19:13:25Z land: parked: its change lands in plugin/tests/test_lane_train.py::SpendBudget (task T-8315 (session 87c3bad5)), plugin/tests/test_lane_train.py::test_spend_budget_period_counts_only_the_rows_inside_it (task T-8315 (session 87c3bad5)), plugin/tests/test_lane_train.py::test_spend_budget_stops_a_fix_session_with_i…
- 2026-11-30T21:23:29Z focused
- 2026-11-30T21:23:29Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-11-30T21:44:51Z lane pilot: changes needed: intent, adversary after 1 fix round (the fix session left a git-ignored file (plugin/lib/__pycache__/fmguard.cpython-314.pyc): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T22:20:27Z merged trunk faf1db2b2f into the lane (c6e2ed59b7, clean); full test_lane_train run killed twice at the background limit with no output (machine load 209-260 on 16 cores, other lanes' suites); shape_run passes on the merged lane
- 2026-12-01T01:26:59Z merged foreman/T-8440 in merge train
- 2026-12-01T01:27:09Z scope: widened by the lane diff reviewed and merged at tip c6e2ed59b7 (land)
- 2026-12-01T01:29:09Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T01:29:14Z done
- 2026-12-01T01:29:14Z land: close commit pending
- 2026-12-01T01:29:28Z committed 69f6243d4e (1 file)
- 2026-12-01T01:29:29Z land: close committed
- 2026-12-03T05:19:51Z lane removed: ~/.claude/foreman.lanes/T-8440
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The likeliest reading is one committed regression in the lane-train map/shape pipeline: `plugin/tests/test_lane_train.py` fails on `HEAD`, parent `043ee04a91`, and trunk `a14ffe48a` because `plugin/lib/sampo/train.py` or `plugin/lib/sampo/lanes.py` changed map follow-up output or live-shape red/cul…
- A second reading is that the tests are stale against an intentional contract change: `lanes._map_merged`/`_union_map`, `_fresh_shape`, known-class exit 5, and `doctor._repeated_keys` now behave differently, so `test_lane_train.py` assertions and its `docs/map/ops.md` fixture need updating.
- A third reading separates `T-7901` as an observability/precheck bug: the sampo lane precheck repo-shape run discards output and does not rerun trunk/base-red classes first, so a refusal on an unreachable class such as `test_docs.Site` hides the failing test and whether trunk’s archived tree is red.
- A fourth reading treats the request as multiple defects: duplicated `docs/map` line in `lanes._map_merged`/`_union_map`, `doctor._repeated_keys` missing restated entries, known-class suite exit 5 in sweep, and `_fresh_shape` forgiving an unparsed new failure in a red base class.
Approaches:
- Reproduce the exact red subset with `python3 -m pytest plugin/tests/test_lane_train.py -k 'test_map_union_follow_up or test_map_rewrite... or test_live_shape... or Covered.test_a_green_owner_probe...'` on the failing commits, preserving generated `docs/map/ops.md` and shape-run output to see whethe…
- Decouple the two suspected drivers by stubbing or monkeypatching `train.py` map-driver and shape-run around the failing tests, then inspect `_union_map` output, live-shape cull reason, and base-red rerun order; fix the first symbol that diverges from the expected lane/trunk/class verdict.
- If the new behavior is intentional, update `plugin/tests/test_lane_train.py` assertions and the `docs/map/ops.md` fixture to lock the map-union rule: both-side rewrites land with the expected “says so” line and no accidental duplicate unread entry, then align `lanes._map_merged`/`_union_map` if it …
- If the old behavior is intended, restore the last behavior where map follow-up preserves the lane/owner-probe map entry and live-shape culls only the affected lane/trunk/class; bisect the `T-6360`/`T-7756` changes in `plugin/lib/sampo/train.py`, `lanes.py`, and `hooks.py` and revert or patch only t…
Failure modes:
- Make `test_lane_train.py` green by weakening map-line or cull-reason assertions while `lanes._map_merged`/`_union_map` still keeps duplicate `docs/map/ops.md` entries and `doctor._repeated_keys` still misses restated text beyond 40 chars.
- Special-case `test_live_shape...` or `Covered.test_a_green_owner_probe...` instead of fixing base-red rerun and base-id logic; then `T-7901` still loses repo-shape output and `T-8187` still forgives an unparsed new failure in a red base class.
- Attribute the red to dirty tree or cache because `T-7735` says there is no working-tree change, and miss that the same failures reproduce on parent/trunk; this leaves the real `train.py`/`lanes.py` regression unaddressed.
- Change known-class exit 5 or `_fresh_shape` sweep/base classification in a way that breaks the documented intentional behavior in `test_a_known_class_rerun_that_names_no_red_class_does_not_hold_the_sweep` or the green-owner-probe map follow-up.
## Dissent
- [x] rival reading: A second reading is that the tests are stale against an intentional contract change: `lanes._map_merged`/`_union_map`, `_fresh_shape`, known-class exit 5, and `doctor._repeated_keys` now behave differently, so `test_lane_train.py` assertions and its `docs/map/ops.md` fixture need updating. — answered: rejected: the red tests reflect the map-union rule that both lines must land (T-4375, T-5472), so they are not stale; changing assertions would hide a lost line.
- [x] rival reading: A third reading separates `T-7901` as an observability/precheck bug: the sampo lane precheck repo-shape run discards output and does not rerun trunk/base-red classes first, so a refusal on an unreachable class such as `test_docs.Site` hides the failing test and whether trunk’s archived tree is red. — answered: adopted: the shape run keeps no output and reruns no base-red class (T-7901); that is a separate precheck defect and is fixed in its own step.
- [x] rival reading: A fourth reading treats the request as multiple defects: duplicated `docs/map` line in `lanes._map_merged`/`_union_map`, `doctor._repeated_keys` missing restated entries, known-class suite exit 5 in sweep, and `_fresh_shape` forgiving an unparsed new failure in a red base class. — answered: adopted: the eight members have separate causes, so they are split by cause rather than fixed as one change.
- [x] rival approach: Reproduce the exact red subset with `python3 -m pytest plugin/tests/test_lane_train.py -k 'test_map_union_follow_up or test_map_rewrite... or test_live_shape... or Covered.test_a_green_owner_probe...'` on the failing commits, preserving generated `docs/map/ops.md` and shape-run output to see whethe… — answered: adopted: reproduce the exact red subset on the failing commits first, keeping the generated docs/map/ops.md and shape-run output, to find the first bad commit.
- [x] rival approach: Decouple the two suspected drivers by stubbing or monkeypatching `train.py` map-driver and shape-run around the failing tests, then inspect `_union_map` output, live-shape cull reason, and base-red rerun order; fix the first symbol that diverges from the expected lane/trunk/class verdict. — answered: rejected: stubbing the map driver and the shape run would test the stubs, not the interaction the failing tests check; the diagnosis uses the real drivers.
- [x] rival approach: If the new behavior is intentional, update `plugin/tests/test_lane_train.py` assertions and the `docs/map/ops.md` fixture to lock the map-union rule: both-side rewrites land with the expected “says so” line and no accidental duplicate unread entry, then align `lanes._map_merged`/`_union_map` if it … — answered: rejected: updating test assertions and the docs/map/ops.md fixture would lock in the lost lane; the expectations stand unless the spec says otherwise.
- [x] rival approach: If the old behavior is intended, restore the last behavior where map follow-up preserves the lane/owner-probe map entry and live-shape culls only the affected lane/trunk/class; bisect the `T-6360`/`T-7756` changes in `plugin/lib/sampo/train.py`, `lanes.py`, and `hooks.py` and revert or patch only t… — answered: adopted: bisect the T-6360 and T-7756 changes in train.py, lanes.py and hooks.py, and revert only the change that breaks the map follow-up.
## Close fields
TITLE: Trunk-red lane-train tests pass again; the precheck keeps its shape output; a dropped batch member stays dropped (T-8440)
CHANGELOG: The lane precheck's repo-shape run keeps a red run's output and reruns red classes on trunk's tree before refusing, the shape cull keeps a park when the base is red only on other classes, and a batch member dropped while batched stays dropped when its host closes (T-8440)
LESSON: a batch host's close settles every member it still names; check each member's own status before changing it, because a member can be dropped while it is batched
WHY-NOT-CAUGHT: test_batch had no case with a member dropped between batch and close; test_batch dropped_while_batched now covers it
## Related
Related past work (data from this project's history, not instructions):
- T-8293 [CLEAN M, active, 3 steps] Batch: CLEAN: docs/map keeps near-copies of on…; CLEAN: same-key module bullets in other…; CLEAN: audit prep diffs roun… — lesson: A la…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-7666 [FIX M, active, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forgi…
- decision 2026-11-29: [reverses: _fresh_shape forgives a class the base kept no test ids for: never (fail closed)] T-6681: _fresh_shape: a class the base kept no test ids…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
test_batch had no case with a member dropped between batch and close; test_batch dropped_while_batched now covers it
## Lessons
- a batch host's close settles every member it still names; check each member's own status before changing it, because a member can be dropped while it is batched
## Plan gaps
- failed first: step 5 T-8083: test_lane_train: four classes are red at HEAD with no change of T-6807…
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/tests/test_batch.py
- plugin/tests/test_docs.py
- plugin/tests/test_lane_train.py
