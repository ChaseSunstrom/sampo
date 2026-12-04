---
id: T-3809
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-08T02:24:09Z
updated: 2026-11-22T06:05:33Z
builder_model: haiku
base: 045b17deafc4cf2818a4e24da4e4b09b580ce9a2
base_tree: 84afa964c1701925990a7db5813673f46e7b042d
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-19T12:10:09Z
plan0_scope: []
builder_returned: 2026-11-19T14:06:36Z
lane_stop: merged 2026-11-19T16:36:18Z
verified: strong
unproven: [docs, perf-typed]
lane_verified: 9000647af3906e4d9d2f4bdef2450cb4c7f69a91
---
# PERFORMANCE: with T-3770 a train's probes run no tests, but each lane's criteria still…
## Raw request
> PERFORMANCE: with T-3770 a train's probes run no tests, but each lane's criteria still re-run in its worktree before the gate (3 lanes at once; 2026-11-08 20:14 train of 7: run.py test_live, test_setup test_doctor, test_docs test_setup test_cli … drove load to 72), and the gate then runs the same modules on the merged tree. When the gate runs affected tests (suite_gate), a criterion that is run.py on named modules whose files exist in the lane (and whose -k patterns appear in them) should be covered by the gate instead: its modules added to the gate's affected set, its separate run skipped; other criteria (non-run.py commands, missing modules) still run first. Measure the criteria minutes of the next trains first (Minutes: probe … with probes off is the criteria stage)
## Interpretation
Reading 1 (chosen): a lane criterion the train's gate will run anyway (python3 plugin/tests/run.py on modules present in the merged tree, -k patterns found in them) is covered by the gate and not re-run in the lane's worktree first; other criteria still run before the gate. Reading 2 (ruled out): drop the criteria stage from trains entirely - it would also drop criteria the gate never runs (non-test commands, a module only the lane has), so a lane could land with an unchecked criterion. Measured on train 7: 198 minutes from start to its gate, the criteria stage under load 14-34.
## Assumptions (confidence)
## Acceptance criteria
- [x] In a train, a lane criterion that is python3 plugin/tests/run.py on modules present in the merged tree (with any -k patterns found in them) is not run in the lane's worktree before the gate: the train notes it as covered by the gate, and its modules are in the gate's test set when the gate runs affected tests; other criteria still run first — verify with `python3 plugin/tests/run.py test_lane_train test_lane_land`
- [x] A red gate in a covered module still leaves out the lane that owns it (bisection as today), and a landed lane's close records the gate run as the evidence of each covered criterion — verify with `python3 plugin/tests/run.py test_lane_train test_lane_land test_accept_check`
- [x] The train's Minutes line reports the criteria stage on its own (criteria N min, covered K of M), so the next trains show the saving — verify with `python3 plugin/tests/run.py test_lane_train test_core.LazyPatterns test_docs test_left_out test_run`
## Non-goals
## Approach (options → choice → why)
Option 1: run the criteria stage with more parallelism. Likely outcome: shorter wall time only while the machine is idle; failure mode: the same CPU at load 14-34, so the gate still starts hours late. Option 2: skip criteria in trains entirely. Likely outcome: the gate starts at once; failure mode: a criterion the gate never runs (a non-test command, a module only the lane has) lands unchecked. Option 3: classify each criterion: a run.py command whose named modules exist in the merged tree is gate-covered (its modules join the gate's set when the gate runs affected tests; the full suite covers it as is), the rest run as today; a red gate in a covered module blames that lane through the existing bisection, and the close takes the gate pass as that criterion's evidence. Likely outcome: the criteria stage drops to the few non-test criteria; failure mode: a -k pattern or module the merged tree lacks is wrongly counted covered, so the check falls back to running it. Choice 3 (85%): the gate already runs these modules on a stricter tree, the merged one.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_run.py, docs/map/ops-1.md, plugin/tests/test_run_cache.py, plugin/tests/test_slots.py, plugin/lib/sampo/core.py; past FIXes T-3246.
## Execution prompt
## Steps
1. [x] Test first: a train of three lanes whose criteria are run.py modules runs none of them before the gate and adds their modules to an affected gate; a non-run.py criterion still runs
2. [x] Classify criteria in lanes._verify's train path; feed covered modules to the gate's affected set; record the gate pass as their evidence at close
3. [x] Split the criteria minutes out in the train's Minutes line; docs/map entry for train.py
## Resume here
<!-- auto -->
- 2026-11-19T13:45:59Z step 1/3: Test first: a train of three lanes whose criteria are run.py modules runs none of them before the gate and adds their modules to an affected gate; a non-run.py criterion still runs
- git: worktree-agent-a0a7a7192042461cb; 2 uncommitted: plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
## Docs impact
docs/map/files-lib-6.md (covered criteria entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train.Covered test_lane_train.GateNames` → ✗ exit 1 · Ran 9 tests in 6.2s (8 jobs, 8 at a time; slowest: Covered.test_a_suite_criterion_is_covered_by_the_gate_and_its_modules_join_the_gate 1s, Covered.tes … rity run 1 s of 6 s wall) / FAILED (7 classes: test_lane_train.GateNames, test_lane_train.Covered.test_a_landed_lane_records_the_gate_run_as_its_criterion_evidence, test_lane_train.Covered.test_a_pattern_the_module_lacks_or_a_missing_module_is_run_in_the_lane, test_lane_train.Covered.test_a_red_covered_module_still_leaves_out_its_lane, test_lane_train.Covered.test_a_suite_criterion_is_covered_by_the_gate_and_its_modules_join_the_gate, +2 more) [ran] [tree b78b6ac49295] [world c30dcdb9a4] (2026-11-19T12:15:35Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train.Covered test_lane_train.GateNames test_lane_land` → exit 0 · Ran 58 tests in 102.2s (48 jobs, 8 at a time; slowest: Land.test_ships_after_each_train 9s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 6s, Land.test_lanes_go_through_in_batches 6s; cpu 79.7 s; waited 91 s of 102 s wall for a slot (90%), 561 s summed over jobs); 9 more green in the cache / OK [ran] [tree 6273cb9df8ec] [world c30dcdb9a4] (2026-11-19T12:21:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_lane_land test_accept_check` → exit 0 · Ran 161 tests in 67.0s (93 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, OneId 4s, Review 4s; cpu 83.6 s; waited 56 s of 67 s wall for a slot (83%), 353 s summed over jobs; left free slots to others: a priority run 2 s of 67 s wall); 63 more green in the cache / OK [ran] [tree 6273cb9df8ec] [world c30dcdb9a4] (2026-11-19T12:22:21Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train test_lane_land test_accept_check` → exit 0 · Ran 161 tests in 67.0s (93 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, OneId 4s, Review 4s; cpu 83.6 s; waited 56 s of 67 s wall for a slot (83%), 353 s summed over jobs; left free slots to others: a priority run 2 s of 67 s wall); 63 more green in the cache / OK [ran] [tree 6273cb9df8ec] [world c30dcdb9a4] (2026-11-19T12:22:21Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train test_lane_land test_accept_check` → exit 0 · Ran 161 tests in 67.0s (93 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, OneId 4s, Review 4s; cpu 83.6 s; waited 56 s of 67 s wall for a slot (83%), 353 s summed over jobs; left free slots to others: a priority run 2 s of 67 s wall); 63 more green in the cache / OK [ran] [tree 6273cb9df8ec] [world c30dcdb9a4] (2026-11-19T12:22:21Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train test_core.LazyPatterns test_docs test_left_out test_run` → exit 0 · Ran 412 tests in 105.3s (170 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 20s, Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 7s; cpu 210.6 s; waited 92 s of 105 s wall for a slot (87%), 520 s summed over jobs); 250 more green in the cache / OK [ran] [tree 88ec732c9f87] [world c30dcdb9a4] (2026-11-19T12:24:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_lane_merge test_lane_land test_accept_check test_docs test_run` → exit 0 · run.py: skipped 50 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree 7f87bb879aed] [world c30dcdb9a4] (2026-11-19T12:45:03Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train test_lane_merge test_lane_land test_accept_check test_docs test_run` → exit 0 · run.py: skipped 50 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree 7f87bb879aed] [world c30dcdb9a4] (2026-11-19T12:45:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_lane_merge test_lane_land test_accept_check test_docs test_run` → exit 0 · run.py: skipped 106 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree 7f87bb879aed] [world c30dcdb9a4] (2026-11-19T13:15:02Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train test_lane_merge test_lane_land test_accept_check test_docs test_run` → exit 0 · run.py: skipped 106 classes green at the same code; FOREMAN_NO_TEST_CACHE=1 runs them / run.py: waiting for a CPU slot, 5 s [ran] [tree 7f87bb879aed] [world c30dcdb9a4] (2026-11-19T13:15:02Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train.Covered test_lane_train.GateNames` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 8 at a time; slowest: ; cpu 3.2 s); 17 more green in the cache / OK [ran] [tree 7f87bb879aed] [world c30dcdb9a4] (2026-11-19T13:34:42Z)
- (audit intent) `fm-reviewer 2026-11-19 on the fixes and the trunk merge (train.py 1549 hunk), then read fix commit 661ce7742` → met: gate runs covered modules (train.py ~1422); evidence recorded only when the row's affected lists every module of the criterion; close takes it (_record_covered) [tree 0f84380eaf03] (2026-11-19T14:06:56Z)
- (audit edge) `fm-reviewer walked owner_probe, explained, mine, left, kept_maps through the resolved block; read 661ce7742` → met after fixes: kept_maps snapshotted and restored around the probe build (test: a green owner probe keeps the map follow-up); a swapped lane's other names go back to bisection (test: lands in 2 gate runs, mutant 3); two weak blames with one owner leave only the owner out [tree 0f84380eaf03] (2026-11-19T14:06:56Z)
- (audit adversary) `fm-reviewer: ways to land a criterion that never ran or record evidence for a red/cut gate` → none found: a cut sets need[suite]=None and forces the whole gate; a red row returns []; a refused add_evidence/check_ac yields a note and persists nothing; LOW: -k matching a helper name counts as covered (the gate still runs that module whole) [tree 0f84380eaf03] (2026-11-19T14:06:56Z)
- (audit operator) `fm-reviewer multiplied out the owner probe and the covered-criteria skip` → one extra build+probe of one name only on a weak map-link blame with covered lanes; the criteria stage (32.1 min in train 7) skips covered criteria [tree 0f84380eaf03] (2026-11-19T14:06:57Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train test_lane_land` → exit 0 · Ran 64 tests in 180.0s (58 jobs, 8 at a time; slowest: Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 14s, Land.test_ships_after_each_train 11s, Land.test_lanes_go_through_in_batches 9s; cpu 107.4 s; waited 157 s of 180 s wall for a slot (87%), 796 s summed over jobs); 122 more green in the cache / OK [ran] [tree a8999973acd8] [world c30dcdb9a4] (2026-11-19T16:44:27Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train test_lane_land test_accept_check` → exit 0 · Ran 14 tests in 12.2s (5 jobs, 8 at a time; slowest: ShipDirectCommits 2s, Result 1s, Green 1s; cpu 8.9 s); 235 more green in the cache / OK [ran] [tree a8999973acd8] [world c30dcdb9a4] (2026-11-19T16:44:27Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_train test_core.LazyPatterns test_docs test_left_out test_run` → exit 0 · Ran 239 tests in 138.4s (113 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 27s, Fences.test_a_panel_that_quits_or_hangs_never_passes 13s, UnknownNames.test_a_name_whose_tests_a_k_filters_out_names_the_k 8s; cpu 229.9 s; waited 123 s of 138 s wall for a slot (89%), 646 s summed over jobs); 936 more green in the cache / OK [ran] [tree a8999973acd8] [world c30dcdb9a4] (2026-11-19T16:44:27Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 661ce7742)` → as recorded before the merge, after lane tip 661ce7742 [tree a8999973acd8] (2026-11-19T16:44:27Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 661ce7742)` → as recorded before the merge, after lane tip 661ce7742 [tree a8999973acd8] (2026-11-19T16:44:27Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 661ce7742)` → as recorded before the merge, after lane tip 661ce7742 [tree a8999973acd8] (2026-11-19T16:44:27Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 661ce7742)` → as recorded before the merge, after lane tip 661ce7742 [tree a8999973acd8] (2026-11-19T16:44:27Z)
## Log
- 2026-11-08T02:24:09Z created
- 2026-11-08T02:33:25Z measured 2026-11-08 20:14 train (7 lanes, probes off since T-3770): Minutes probe 4.0 (the criteria stage), gate 8.3; the load waits I saw were mostly the gate's. The criteria stage is ~1/3 of a train now, not the bulk: worth doing, after the merge-conflict churn
- 2026-11-19T12:09:07Z measured 2026-11-19, train 7 (41 lanes, most with trunk merged in, so few criteria passes reused): started 02:09, last lane merged into the train tree 05:27, gate run from 05:30; the train tree's merge commits came in bursts at 03:31, 04:25, 05:05 and 05:27 as lanes' criteria (lanes._verify: run.py of named modules, load_scaled(1200) each) finished under load 14-34. The gate then runs the same modules on the merged tree
- 2026-11-19T12:09:12Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_lane_train test_lane_merge`
- 2026-11-19T12:09:14Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_lane_train test_lane_land test_accept_check`
- 2026-11-19T12:09:15Z criterion 3 verify: `placeholder` → `python3 plugin/tests/run.py test_lane_train test_core.LazyPatterns test_docs test_left_out test_run`
- 2026-11-19T12:09:16Z planned: it has criteria and steps
- 2026-11-19T12:09:17Z set tier=M
- 2026-11-19T12:09:17Z set priority=urgent
- 2026-11-19T12:09:17Z set status=planned
- 2026-11-19T12:09:22Z criterion 1 verify: `python3 plugin/tests/run.py test_lane_train test_lane_merge` → `python3 plugin/tests/run.py test_lane_train test_lane_land`
- 2026-11-19T12:09:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3809.builder.md
- 2026-11-19T12:10:09Z focused
- 2026-11-19T12:10:09Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-19T12:29:32Z close lines not stored: the sampo:fm-builder's report held changelog, title, lesson, numbers, docs lines that do not end it (quoted, in a fence, or followed by prose)
- 2026-11-19T12:30:34Z correction 2026-11-19 06:30: train 7's own Minutes line reads probe 32.1 (the criteria stage), gate 8.4, confirm 163.8, land 0.2. The 3 h before its last tree were confirm runs after each blamed lane (4 lanes left out red, each confirm reran the suite on what the left-out lanes' diffs reach, about 600 modules), not criteria; this task saves up to the 32 min criteria stage per train
- 2026-11-19T13:39:17Z close lines not stored: the sampo:fm-builder's report held changelog, title, lesson, numbers, docs lines that do not end it (quoted, in a fence, or followed by prose)
- 2026-11-19T13:44:02Z review (fm-reviewer 2026-11-19): approve-with-nits; 2 MEDIUM (kept_maps lost by an owner-probe build; del out[i] drops i's other explained names) and 2 LOW sent back to the builder
- 2026-11-19T14:06:57Z check started on 661ce7742 (pid 3453092, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3809.log)
- 2026-11-19T14:06:57Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T14:07:02Z review nits (LOW), left as is: _test_names counts any test* function or class, so a -k matching only a helper is 'covered' (the gate runs the module whole anyway); after a lane is dropped the evidence text says 'on tree <landed>' for a pass from the pre-drop tree; dropped[o] keeps only the owner's first name when weak blames collapse on it (cosmetic); builder renamed one test fixture module with sed
- 2026-11-19T14:33:52Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T16:36:18Z merged worktree-agent-a0a7a7192042461cb in merge train
- 2026-11-19T16:56:35Z done
- 2026-11-19T16:56:41Z committed 88dfd1e20 (1 file)
- 2026-11-20T03:08:10Z verified: the full suite is green on a5f7e2086, which contains 9000647af
- 2026-11-22T06:05:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0a7a7192042461cb
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3596 [FEATURE M, done, 1 steps] PERFORMANCE merge latency (user 2026-11-06 21:40: why is merging still so slow): a… — lesson: Measure which phase of a merge is slow be…
- T-4864 [PERFORMANCE M, done, 4 steps] Lane checks are cut off at a fixed 1200 s deadline (train.py CHECK_WALL_S) while a lane… — lesson: When two tasks change one rule, …
- T-3531 [PERFORMANCE M, done, 1 steps] The train's pre-filter probes (T-3474) run one lane at a time, about 2-4 min each when a… — lesson: Run per-item checks in parallel…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Close fields
CHANGELOG: A train's gate runs the modules a lane's run.py criteria name, so a lane no longer runs them before the train, and the close takes that gate pass as the criterion's evidence; the lane carrying a red covered module is probed before a map-link blame, and -k patterns match test names (T-3809)
TITLE: Train gate covers lanes' run.py criteria; the close reuses its pass (T-3809)
LESSON: Moving a check from one stage to a later one drops the evidence the earlier stage gave the blame logic, so give that logic the same probe at its new place.
NUMBERS: Train 7's criteria stage measured 32.1 min (its Minutes line); no after-figure measured yet, so none claimed
DOCS: docs/map/files-lib-6.md (covered criteria entry)
WHY-NOT-CAUGHT: none: a speed change; the stage it moves was correct, only slow
## Measurements
Train 7's criteria stage measured 32.1 min (its Minutes line); no after-figure measured yet, so none claimed
## Why not caught
none: a speed change; the stage it moves was correct, only slow
## Lessons
- Moving a check from one stage to a later one drops the evidence the earlier stage gave the blame logic, so give that logic the same probe at its new place.
## Plan gaps
- failed first: step 1 Test first: a train of three lanes whose criteria are run.py modules runs none of them before the g…
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
