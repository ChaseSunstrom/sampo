---
id: T-7666
type: FIX
tier: M
status: blocked
priority: urgent
scope: [plugin/lib/sampo/live.py, plugin/lib/sampo/livegate.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/shape.py, plugin/tests/test_live.py, plugin/tests/test_shape.py, plugin/tests/test_lane_train.py, plugin/tests/test_train.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py]
depends_on: []
source: discovered
created: 2026-11-28T10:32:00Z
updated: 2026-12-02T17:10:49Z
asked: derived
builder_model: sonnet
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T10:50:19Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FIX M closes (376) held on the first finish 91% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-28T11:09:50Z
pilot_reason: 
pilot_done_at: 2026-11-28T13:29:55Z
pilot_exc_tip: a16096ea1f8791f290816fd9f5bdae86b980fd92
pilot_exc_tries: 2
pilot_started: 1795863885
resolves: [uncommitted@2026-11-28T11:04:46Z]
review_tree: 738d75de5880
deferred_to: T-7694
deferred_tree: 738d75de5880
reviewed_tip: 132346c652c378e992a2c143ec313b60f69d81d2
ptier: normal
ptier_why: claimed M; 224 changed lines; no linked test for plugin/lib/sampo/train.py
accepted_tip: 132346c652c378e992a2c143ec313b60f69d81d2
accepted_at: 1795872594.3
pilot_outcome: accepted
pilot_done_for: 2026-11-28T11:09:50Z
pilot_done_tip: a16096ea1f8791f290816fd9f5bdae86b980fd92
plan_verify: [python3 -m compileall -q plugin/lib/sampo, python3 -m pytest -q plugin/tests/test_live.py plugin/tests/test_livegate.py plugin/tests/test_shape.py, python3 -m pytest -q plugin/tests/test_lanes.py plugin/tests/test_land_ship.py]
lane: ~/.claude/foreman.lanes/T-7666
lane_branch: foreman/T-7666
lane_started: 2026-11-29T23:21:07Z
recoveries: [run_unfinished@2026-11-30T00:21:10Z, run_unfinished@2026-11-30T16:39:52Z, run_unfinished@2026-12-02T00:30:50Z]
run_kept: ~/.claude/foreman.lanes/T-7666
resume_why: its builder stopped with nothing running in its lane for 64.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
parked_for: T-10120
---
# Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forgiven, before trunk moves
## Raw request
> Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forgiven, before trunk moves
## Interpretation
Reading 1 (chosen): a live land keeps its speed but no longer moves trunk on a change that turns a class red that was green at base: the whole-tree scan classes (inventory, hygiene, budget, map-room, private-term scans, which combined merges turn red although each lane alone is green) and the batch's affected behavioral classes run on the merged tree against base, under a wall cap; a newly red class culls its lane by bisect; red at base is forgiven; what the cap leaves unrun is named and left to the post-merge verify. Reading 2 (ruled out): keep relying on the post-merge verify alone: it was starved for 21 h and a red found after the merge costs a revert and a full suite per merge. Evidence: on 2026-11-28 the full suite on trunk had 50 red classes, about 15 of them whole-tree scans; _live_smoke is compileall only and _live_shape runs only the REPO_SHAPE modules.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a live land whose batch turns a whole-tree scan class red that was green at base culls the culprit lane and trunk never gets that red — verify with `python3 plugin/tests/run.py test_lane_train -k live_shape`
- [ ] a batch that turns one of its affected behavioral classes red, green at base, culls the culprit lane; a class red at base is forgiven and blames no lane — verify with `python3 plugin/tests/run.py test_lane_train -k live_shape`
- [ ] the gate runs under a wall cap; classes it could not run are named in the land log and left to the post-merge verify; a 50-lane batch's gate time is measured and stated in the close — verify with `python3 plugin/tests/run.py test_train test_lane_train`
## Non-goals
## Approach (options → choice → why)
1) every affected class of the batch from the tests-to-sources map at land time. Likely outcome: a 50-lane batch maps most of the suite, so the land slows to a full suite unless capped. 2) use what exists: widen train._live_shape's base-relative check (its forgiveness and bisect cull already work) from the 6 REPO_SHAPE modules to every whole-tree scan class plus the batch's affected classes, red-first, under a wall cap measured on the real land; past the cap the rest are named for the verify. Likely outcome: the 15 scan-class reds and most behavioral reds stop before trunk; fails if: the cap is too short for the scan classes, so they run first and the cap is measured. 3) do less: only add the scan classes to REPO_SHAPE. Fails if: the behavioral half (about 35 of the 50 reds) still reaches trunk. Choice 2 (70%): it reuses the gate that already forgives and culls, and the cap keeps the land fast.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/tests/test_recover.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [x] failing tests in test_lane_train for a scan-class red and a behavioral red introduced by one lane of a batch
2. [x] train.py _live_shape: class set = whole-tree scan classes plus the batch's affected classes; red-first order; wall cap; uncapped rest named
3. [x] measure the gate on a real-sized batch fixture and state the seconds
4. [ ] run test_train test_lane_train and sampo check --affected  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-29T23:57:20Z step 4/4: run test_train test_lane_train and sampo check --affected
- git: foreman/T-7666; 1 uncommitted: plugin/tests/test_lane_train.py
- touched since last checkpoint: /tmp/t7666_probe/probe.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
- failures met: sed: -e expression #0, char 0: unknown command: ','; failed class: test_lane_train.train.test_live_shape_extra_run_names_what_its_cap_leaves_u…; sampo: can't read train.py: no such file or directory
## Docs impact
none: the merge changes only plugin/lib/sampo/train.py and plugin/tests/test_lane_train.py; no docs file was touched.
## Verification evidence
- (ac 3) `python3 plugin/tests/run.py test_train test_lane_train` → ✗ exit 1 · not run class: test_train.OwnTestsKnownRed / not run class: test_lane_train.GateNames [ran] [world c30dcdb9a4] (2026-11-28T10:45:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 810a82c395e8] (2026-11-28T11:21:42Z)
- (audit intent) `fm audit run (findings deferred to T-7694)` → ok [tree 738d75de5880] (2026-11-28T13:29:49Z)
- (audit adversary) `fm audit run (findings deferred to T-7694)` → ok [tree 738d75de5880] (2026-11-28T13:29:50Z)
- (audit edge) `fm audit run (findings deferred to T-7694)` → ok [tree 738d75de5880] (2026-11-28T13:29:51Z)
- `python3 plugin/tests/run.py test_lane_train -k live_shape` → ✗ exit 1 · Ran 14 tests in 40.1s (14 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_pa … e_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it, test_lane_train.Train.test_live_shape_extra_run_names_what_its_cap_leaves_unrun_and_runs_in_chunks, test_lane_train.Train.test_live_shape_names_what_a_cut_run_or_a_deleted_module_leaves_unrun_and_the_base_gets_the_rest_of_the_wall, test_lane_train.Train.test_live_shape_an_extra_module_only_red_on_a_base_with_no_verdict_carries_no_repo_reds_and_is_not_refused) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:47:56Z)
- `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 14 tests in 30.6s (14 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 9s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 7s, Train.test_live_shape_cull_runs_only_the_red_classes_on_each_subset_tree_and_the_kept_build_once_in_full 7s; cpu 21.3 s; waited 20 s of 31 s wall for a slot (66%), 247 s summed over jobs; left free slots to others: a priority run 2 s of 31 s wall) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:47:56Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 14 tests in 25.4s (14 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 6s, Train.test_live_shape_bisect_parks_the_one_lane_that_adds_the_red_class_and_lands_the_rest 4s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 4s; cpu 19.7 s; waited 20 s of 25 s wall for a slot (79%), 185 s summed over jobs; left free slots to others: a priority run 6 s of 25 s wall) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:48:28Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 14 tests in 24.0s (14 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 5s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 5s, Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none 4s; cpu 19.9 s; waited 20 s of 24 s wall for a slot (84%), 181 s summed over jobs; left free slots to others: a priority run 7 s of 24 s wall) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:48:54Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 14 tests in 19.2s (14 jobs, 16 at a time; slowest: Train.test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it 4s, Train.test_live_shape_pair_parks_both_lanes_of_a_red_that_needs_them_together_and_lands_the_third 3s, Train.test_live_shape_bisect_parks_the_one_lane_that_adds_the_red_class_and_lands_the_rest 3s; cpu 19.2 s; waited 15 s of 19 s wall for a slot (77%), 103 s summed over jobs; left free slots to others: a priority run 10 s of 19 s wall) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:49:15Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 14 tests in 24.6s (14 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 5s, Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 5s, Train.test_live_shape_pair_parks_both_lanes_of_a_red_that_needs_them_together_and_lands_the_third 4s; cpu 20.4 s; waited 20 s of 25 s wall for a slot (82%), 210 s summed over jobs; left free slots to others: a priority run 12 s of 25 s wall) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:49:42Z)
- (audit intent) `Read _live_shape, _live_extra_names, _extra_run, _live_unrun against the 3 criteria; ran test_lane_train -k live_shape on trunk (14 green); checked whether the 50-lane gate time is stated anywhere in the task (it is not)` → fail: criterion 3's 50-lane gate time is not measured or stated, so the criterion is not met; the wall-cap and unrun-naming paths are covered by the green tests [tree 1a93bd215ca8] (2026-11-29T02:50:00Z)
- (audit adversary) `Read _extra_run and _shape_selectors: names reach the shell string in _shape_run only after fullmatch on the identifier regex; a bad name goes unrun, never the default set; the wall cap bounds each run` → pass: every name in the command string matches the identifier regex (word characters, optional . or ::) before it is joined; invalid names are unrun, not run [tree 1a93bd215ca8] (2026-11-29T02:50:00Z)
- (audit edge) `Read the cut-run, deleted-module, empty-extra and spent-wall branches of _live_shape and _extra_run; ran the 14 live_shape tests on the current tree` → pass: a cut run or deleted module is named unrun and the base gets the rest of the wall; no path turns an unrun class into a pass [tree 1a93bd215ca8] (2026-11-29T02:50:01Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lane_train -k live_shape 2>&1 | tail -25` → exit 0 · Ran 14 tests in 17.5s (14 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 4s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 4s, Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none 3s; cpu 26.0 s; waited 7 s of 18 s wall for a slot (41%), 44 s summed over jobs) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T23:21:56Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_lane_train -k live_shape 2>&1 | tail -25` → exit 0 · Ran 14 tests in 17.5s (14 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 4s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 4s, Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none 3s; cpu 26.0 s; waited 7 s of 18 s wall for a slot (41%), 44 s summed over jobs) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T23:21:56Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_lane_train -k live_shape 2>&1 | tail -25` → exit 0 · Ran 14 tests in 17.5s (14 jobs, 16 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 4s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 4s, Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none 3s; cpu 26.0 s; waited 7 s of 18 s wall for a slot (41%), 44 s summed over jobs) / OK [ran] [tree 40241e8bdea4] [world c30dcdb9a4] (2026-11-29T23:21:56Z)
- (step 3) `python3 /tmp/t7666_measure.py <worktree>` → measured: 66 changed files (last 50 commits), 152 extra modules; live shape wall 1091.1 s total (repo-shape + extras), extras hit the 900 s wall and left modules unrun; verdict red with no base run (base forgiveness not exercised): PrivateSinkInventory, SuiteHygiene, MapRoom, BoardPosture [tree 40241e8bdea4] (2026-11-29T23:42:41Z)
- (step 4) `python3 plugin/tests/run.py test_train test_lane_train` → ✗ exit 1 · Ran 112 tests in 515.9s (106 jobs, 7 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_spli … merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none 7s; cpu 147.8 s; waited 493 s of 516 s wall for a slot (96%), 3036 s summed over jobs); 563 more green in the cache / FAILED (3 classes: test_lane_train.Covered.test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one, test_lane_train.Train.test_map_union_follow_up, test_lane_train.Train.test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so) [ran] [tree e8066eddec32] [world c30dcdb9a4] (2026-11-30T01:10:46Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k live_shape` → exit 0 · Ran 14 tests in 51.3s (14 jobs, 14 at a time; slowest: Train.test_live_shape_confirm_a_class_red_only_on_the_kept_builds_full_run_gets_one_more_split_on_it 23s, Train.test_live_shape_confirm_a_second_new_red_on_the_kept_build_stops_the_land_with_nothing_parked 22s, Train.test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none 18s; cpu 24.7 s; waited 20 s of 51 s wall for a slot (39%), 260 s summed over jobs) / OK [ran] [tree e8066eddec32] [world c30dcdb9a4] (2026-12-02T00:37:05Z)
- (step 4) `python3 plugin/tests/run.py test_train test_lane_train` → ✗ exit 124 · not run class: test_train_scratch.SampoTrainRemover / run.py: stopped at its deadline [ran] [tree e8066eddec32] [world c30dcdb9a4] (2026-12-02T01:24:24Z)
## Log
- 2026-11-28T10:32:00Z created
- 2026-11-28T10:32:54Z set priority=urgent, approved=True
- 2026-11-28T10:36:49Z set tier=M
- 2026-11-28T10:36:50Z re-tiered L to M: the change is one function (train._live_shape) reusing its existing base-relative forgiveness and cull; its cross-cutting risk is land speed, held by the wall-cap criterion; builders take every tier (user 2026-11-27) and lane brief still refuses L until T-7031
- 2026-11-28T10:46:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7666.builder.md
- 2026-11-28T10:50:19Z focused
- 2026-11-28T10:50:19Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T10:50:55Z focused
- 2026-11-28T10:51:56Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T11:09:50Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-28T11:21:43Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T12:18:13Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied again, s
- 2026-11-28T13:40:11Z merged worktree-agent-a87d5caaee78cb58b in merge train
- 2026-11-28T13:40:14Z steps settled (land): step 1 took criterion 1's run (python3 plugin/tests/run.py test_lane_train -k live_shape)
- 2026-11-28T13:40:14Z steps settled (land): step 2 took criterion 1's run (python3 plugin/tests/run.py test_lane_train -k live_shape)
- 2026-11-28T13:40:14Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_lane_train -k live_shape)
- 2026-11-28T13:40:14Z steps settled (land): step 4 took criterion 1's run (python3 plugin/tests/run.py test_lane_train -k live_shape)
- 2026-11-28T13:40:24Z land: close refused: T-7666 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 0fcdd699f931 132346c652 971bab7a351c
- 2026-11-28T14:18:05Z land: close refused: T-7666 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 0fcdd699f931 132346c652 33d5ad23c5d6
- 2026-11-28T16:50:23Z land: close refused: T-7666 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 0fcdd699f931 132346c652 f154969c294f
- 2026-11-28T17:56:27Z land: close refused: T-7666 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 0fcdd699f931 132346c652 3cab5188a4ed
- 2026-11-28T22:01:45Z land: close refused: T-7666 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ 0fcdd699f931 132346c652 5c08a89e8aef
- 2026-11-29T00:16:29Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a87d5caaee78cb58b
- 2026-11-29T02:49:58Z lesson: a gate that re-runs whole-tree scans on every land must name what its wall leaves unrun, or a slow batch drops a check silently
- 2026-11-29T02:49:58Z scope: scope globs are empty (scope: []); the merged change is in plugin/lib/sampo/train.py and its test module only
- 2026-11-29T10:35:00Z planning pass: scope plugin/lib/sampo/live.py, plugin/lib/sampo/livegate.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/shape.py, plugin/tests/test_live.py, plugin/tests/test_shape.py
- 2026-11-29T23:21:02Z lane: ~/.claude/foreman.lanes/T-7666 on foreman/T-7666
- 2026-11-29T23:21:02Z focused
- 2026-11-29T23:21:11Z rewind: the working files (tree 40241e8bdea4) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-29T23:58:04Z scope: plugin/lib/sampo/train.py (_shape_cull base-rerun drop for a one-lane batch, T-7666 step 2): outside the lane's scope globs, needed for AC1/AC2
- 2026-11-30T00:47:32Z set scope=['plugin/lib/sampo/live.py', 'plugin/lib/sampo/livegate.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/shape.py', 'plugin/tests/test_live.py', 'plugin/tests/test_shape.py', 'plugin/tests/test_lane_train.py', 'plugin/tests/test_train.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T00:47:32Z scope widened: the T-7666 work lives in plugin/lib/sampo/train.py (_live_shape, its extras) and plugin/tests/test_lane_train.py; the original scope named the wrong modules
- 2026-11-30T01:11:08Z blocked: Step 4 verify is red for reasons outside this change: test_lane_train has three map-union reds (Covered.test_a_green_owner_probe_keeps_the_map_follow_up..., Train.test_map_union_follow_up, Train.test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so) that also fail on the committed test file at base 6f55c5dc8d; captured as T-8489. The T-7666 live-shape tests (14 incl. the scan-class and affected-class cases) pass in the same run. Still open: AC 3's 50-lane gate time is not measured. sampo check --affected is refused in a run worker (the gates run at lane merge), so it was not run here. Uncommitted diff in plugin/tests/test_lane_train.py kept (the T-5805 stub and the T-5806 park assertion); evidence recorded at step 4 (exit 1).
- 2026-11-30T04:00:37Z reopened: plugin/tests/test_lane_train.py changed since it was blocked
- 2026-11-30T17:00:25Z focused
- 2026-11-30T17:50:58Z verify: test_lanes LaneRecovery and BriefOversizeRefused red in isolation; lane diff does not touch lanes.py or test_lanes.py, so inherited from base 6f55c5dc8d
- 2026-12-02T17:10:40Z blocked: its builder stopped with nothing running in its lane for 64.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
## Follow-ups captured
- [ ] PERFORMANCE: PERF: the live land's shape gate on a 66-file batch took 1091 s and its 900 s extras wall left many of 152 modules unrun (T-7666 measure); the scan modules alone are most of it: cut the extra set or run them per lane (f-4ad861f1 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5444 [FIX M, active, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind s…
- T-5365 [PERFORMANCE M, done, 2 steps] PERF: a merge train's confirm stage dominates its time: train 7 (2026-11-19, 37 lanes)… — lesson: A rerun that guards against a mas…
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- decision 2026-11-23: T-6160's train gate runs merged-tree dependents by a ranked time budget (patches a changed symbol > names one > reads a changed data/web file > name…
## Close fields
CHANGELOG: The live land's gate also runs the whole-tree scan classes and the batch's affected classes, under a wall cap, so a red that only the merged tree shows culls its lane before trunk moves (T-7666).
TITLE: Live land gate runs whole-tree scans and affected classes before trunk moves, under a wall cap (T-7666)
LESSON: A gate that re-runs whole-tree scans on every land must name what its wall leaves unrun, or a slow batch drops a check silently.
NUMBERS: not measured: AC 3 asks for the gate time of a 50-lane batch; no such run was made, so no figure is stated here.
DOCS: none: the merge changes only plugin/lib/sampo/train.py and plugin/tests/test_lane_train.py; no docs file was touched.
WHY-NOT-CAUGHT: the live gate ran only the six repo-shape modules, so a whole-tree scan class red only on the merged tree reached trunk unseen; test_lane_train had no case for it.
## Preflight
Changed in scope since this was planned (2026-11-28): plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/live.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, plugin/tests/test_train.py; re-ground the plan against them before editing
