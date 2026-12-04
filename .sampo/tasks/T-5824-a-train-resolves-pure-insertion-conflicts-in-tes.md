---
id: T-5824
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T11:33:03Z
updated: 2026-11-22T22:09:55Z
asked: derived
builder_model: sonnet
base: 763373c9f54561e8674001fc9ec30fa9d1bc6578
base_tree: b59f4ab324c7c2bf916f5c6a1e78a7a1ddb174fd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T11:33:59Z
plan0_scope: []
pilot_for: 2026-11-22T11:46:53Z
review_tree: 544628df8834
changes_asked: a1d8d810bc6bc2da7
changes_asked_at: 2026-11-22T11:43:10Z
changes_asked_tree: 544628df8834
builder_returned: 2026-11-22T11:46:53Z
reviewed_tip: 65910210705df23f0edb796e55dfa089b614421d
accepted_at: 1795348040.0
lane_stop: merged 2026-11-22T13:20:26Z
ptier: normal
ptier_why: claimed M; 4 files; 301 changed lines; no linked test for .fm-scratch/mf.py, plugin/lib/sampo/train.py
verified: strong
unproven: [docs, perf-typed]
---
# A train resolves pure-insertion conflicts in test files itself (both sides only added lines at one spot): keep both, let the gate verify; a hunk that changed base lines still parks
## Raw request
> A train resolves pure-insertion conflicts in test files itself (both sides only added lines at one spot): keep both, let the gate verify; a hunk that changed base lines still parks
## Interpretation
Reading 1: the train's merge (_merge_in) resolves a conflict itself when the conflicted files are all plugin/tests/*.py and every conflict hunk is a pure insertion (empty base part in diff3): it keeps ours then theirs, adds the file, and the train's gate run decides as for any merge; anything else parks as today. Tonight T-5497, T-5725 and T-5793 parked on exactly this shape (two lanes appending a test class at one spot), each costing a builder round and a later train. Reading 2: a .gitattributes merge=union for test files. Chosen: Reading 1, because a blanket union also unions hunks where both sides changed base lines, silently keeping both versions of a changed test.
## Assumptions (confidence)
## Acceptance criteria
- [x] Two lanes that each append a class at the end of one test file both land in one train with no park, and a lane that edits a line the other changed still parks — verify with `python3 plugin/tests/run.py test_lane_train -k insertion_union`
## Non-goals
## Approach (options → choice → why)
1) use what exists: _union_map and _merge_in's map-only path (train.py:482, :535) already resolve one conflict shape and abort the rest; add a test-file insertion union beside it: per file, git merge-file -p --diff3 on the three stages; if every hunk's base part is empty, write the union (ours block then theirs block) and git add; if any hunk has base lines, return None and abort as today. Outcome: append-append conflicts land in the train, the gate catches a bad union (red bisects the lane out). Fails if two appended classes share a name (the second shadows the first): detect a duplicated top-level def or class name in the result and park. 2) .gitattributes `plugin/tests/*.py merge=union`. Outcome: no code. Fails: unions changed-line hunks too and hides real disagreements. 3) leave it to the lane pilot's headless resolver (T-5766). Outcome: resolves anything. Fails: costs a paid session and a train round per park, which is what this avoids. Choice 1 (80%): cheap, scoped to the shape that is safe, and the gate still judges.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red tests in test_lane_train: two lanes appending different classes at the end of one test file both land in one train; a lane editing a line the other changed parks; two appended classes with the same name park; a non-test file conflict parks
2. [x] Implement the insertion union beside _union_map and call it from _merge_in for test-only conflicts; log it like map_union
3. [x] Run test_lane_train, test_train, test_lane_land and test_left_out
## Resume here
## Docs impact
docs/map/files-lib-6.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train -k insertion_union` → ✗ exit 1 · Ran 6 tests in 11.5s (6 jobs, 16 at a time; slowest: Train.test_insertion_union_parks_when_one_test_file_is_unioned_and_another_is_not 2s, Train.test_insertion_union_lands_two_lanes_that_each_append_a_class_at_one_spot 2s, Train.test_insertion_union_parks_a_lane_that_edits_a_line_the_other_changed 2s; cpu 11.4 s; left free slots to others: a priority run 1 s of 11 s wall) / FAILED (1 classes: test_lane_train.Train.test_insertion_union_lands_two_lanes_that_each_append_a_class_at_one_spot) [ran] [tree dc9c1c1ef6f1] [world c30dcdb9a4] (2026-11-22T11:35:33Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k insertion_union` → ✗ exit 1 · Ran 6 tests in 2.5s (6 jobs, 16 at a time; slowest: Train.test_insertion_union_lands_two_lanes_that_each_append_a_class_at_one_spot 1s, Train.test_insertion_union_parks_when_one_test_file_is_unioned_and_another_is_not 1s, Train.test_insertion_union_parks_a_lane_that_edits_a_line_the_other_changed 1s; cpu 6.2 s) / FAILED (1 classes: test_lane_train.Train.test_insertion_union_parks_an_insertion_beside_a_changed_line) [ran] [tree 8b92e0e98691] [world c30dcdb9a4] (2026-11-22T11:36:18Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k insertion_union` → exit 0 · Ran 6 tests in 1.6s (6 jobs, 16 at a time; slowest: Train.test_insertion_union_lands_two_lanes_that_each_append_a_class_at_one_spot 1s, Train.test_insertion_union_parks_when_one_test_file_is_unioned_and_another_is_not 1s, Train.test_insertion_union_parks_two_appended_classes_with_one_name 1s; cpu 6.2 s) / OK [ran] [tree 7b78acde231f] [world c30dcdb9a4] (2026-11-22T11:36:47Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train test_train test_lane_land test_left_out --deadline 560` → ✗ exit 1 · Ran 386 tests in 82.0s (288 jobs, 16 at a time; slowest: TrunkMoves 31s, OffTrain.test_a_first_lane_queued_while_closes_are_pending_trains_before_the_remaining_closes_finish 10s, Land.test_ships_after_each_train 9s; cpu 451.2 s; waited 71 s of 82 s wall for a slot (87%), 518 s summed over jobs; left free slots to others: a priority run 18 s of 82 s wall) / FAILED (1 classes: test_lane_land.CloseFields) [ran] [tree 7b78acde231f] [world c30dcdb9a4] (2026-11-22T11:38:19Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k insertion_union` → exit 0 · Ran 9 tests in 1.9s (9 jobs, 16 at a time; slowest: Train.test_insertion_union_lands_two_lanes_that_each_append_a_class_at_one_spot 1s, Train.test_insertion_union_parks_when_one_test_file_is_unioned_and_another_is_not 1s, Train.test_insertion_union_parks_a_class_beside_a_method_added_to_the_last_class 1s; cpu 8.9 s) / OK [ran] [tree 32d5b5ba8587] [world c30dcdb9a4] (2026-11-22T11:44:38Z)
- (audit intent) `insertion_union 9 tests (red first), one review round fixed` → pass: two lanes appending classes to one tests file both land; a changed base line parks [tree 548c5db37a24] (2026-11-22T11:47:18Z)
- (audit adversary) `reviewer's class-plus-method case: method reattached to the wrong class` → pass: blocks at different indents, or deeper than the line before the hunk, park; test drives the real train [tree 548c5db37a24] (2026-11-22T11:47:18Z)
- (audit edge) `checked same names, tab indents, imports, unparsable blocks, merge-file timeout` → pass: each block parsed alone; a name both bind parks; an unparsable block or union parks; TimeoutExpired parks [tree 548c5db37a24] (2026-11-22T11:47:19Z)
- (audit operator) `ran test_lane_train, test_train, test_left_out, test_docs` → pass: 395 OK; the report says keeping both sides' added lines; temp dir removed on exceptions [tree 548c5db37a24] (2026-11-22T11:47:19Z)
- (audit maintainer) `read _bound, _block, _insertion_union and the map line` → pass: only empty-base hunks in plugin/tests/*.py; the aligned-line case left to the gate, noted in the report [tree 548c5db37a24] (2026-11-22T11:47:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k insertion_union` → exit 0 · Ran 9 tests in 2.9s (9 jobs, 16 at a time; slowest: Train.test_insertion_union_lands_two_lanes_that_each_append_a_class_at_one_spot 1s, Train.test_insertion_union_parks_a_lane_that_edits_a_line_the_other_changed 1s, Train.test_insertion_union_parks_when_one_test_file_is_unioned_and_another_is_not 1s; cpu 10.2 s) / OK [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:34:51Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train test_train test_lane_land test_left_out --deadline 560` → ✗ exit 1 · Ran 238 tests in 39.8s (171 jobs, 16 at a time; slowest: OffTrain.test_a_first_lane_queued_while_closes_are_pending_trains_before_the_remaining_closes … ree slots to others: fair share 3 s of 40 s wall); 267 more green in the cache / FAILED (4 classes: test_lane_land.CloseFields, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:34:51Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train test_train test_lane_land test_left_out --deadline 560` → ✗ exit 1 · Ran 55 tests in 15.0s (41 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_are_recorded_for_an_open_lane_with_commits, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree d1fb7431bb02] [world c30dcdb9a4] (2026-11-22T20:27:35Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train test_train test_lane_land test_left_out --deadline 560` → ✗ exit 1 · Ran 254 tests in 42.8s (199 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, OneId 6s, CloseF … ree slots to others: fair share 8 s of 43 s wall); 350 more green in the cache / FAILED (4 classes: test_lane_land.CloseFields, test_lane_land.StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll, test_lane_land.StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check, test_lane_land.StaleCheckStart.test_stale_lane_with_a_red_check_is_reported_and_does_not_train) [ran] [tree cc0c79a47e0a] [world c30dcdb9a4] (2026-11-22T21:19:10Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train test_train test_lane_land test_left_out --deadline 560` → exit 0 · Ran 221 tests in 129.1s (192 jobs, 16 at a time; slowest: PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_as_one_train 93s, PipelineLanesTrainFirst.test_pipeline_lane_among_20_feature_lanes_trains_first_when_live 86s, ExpressTrainsTogether.test_express_live_train_of_an_explicit_batch_4_runs_4_then_3 23s; cpu 393.9 s; waited 52 s of 129 s wall for a slot (40%), 332 s summed over jobs; left free slots to others: fair share 5 s of 129 s wall); 368 more green in the cache / OK [ran] [tree 0018d016ea45] [world c30dcdb9a4] (2026-11-22T22:02:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 659102107)` → as recorded before the merge, after lane tip 659102107 [tree 0018d016ea45] (2026-11-22T22:02:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 659102107)` → as recorded before the merge, after lane tip 659102107 [tree 0018d016ea45] (2026-11-22T22:02:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 659102107)` → as recorded before the merge, after lane tip 659102107 [tree 0018d016ea45] (2026-11-22T22:02:54Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 659102107)` → as recorded before the merge, after lane tip 659102107 [tree 0018d016ea45] (2026-11-22T22:02:54Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 659102107)` → as recorded before the merge, after lane tip 659102107 [tree 0018d016ea45] (2026-11-22T22:02:54Z)
## Log
- 2026-11-22T11:33:03Z created
- 2026-11-22T11:33:42Z set priority=urgent
- 2026-11-22T11:33:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5824.builder.md
- 2026-11-22T11:33:59Z focused
- 2026-11-22T11:33:59Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T11:39:53Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T11:46:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T13:20:26Z merged worktree-agent-a8dad412db9da8965 in merge train
- 2026-11-22T19:34:51Z land: close refused: T-5824 not finished; failing (recorded):; step 3: python3 plugin/tests/run.py test_lane_train test_train test_lane_land test_left_out --deadline 560 → ✗ exit 1 · Ran 238 tests in 39.8s (171 jobs, 16 at a time; slowest: OffTrain.test_a_first_lane_queued_while_closes_are_pending_trains_before_the_remaining_closes … ree slots to others: fair share 3 s of 40 s wall); 267 more green in the cache / FAI… @ 3467fb14ac36 659102107 7f781c51c5fa
- 2026-11-22T20:27:35Z land: close refused: T-5824 not finished; failing (recorded):; step 3: python3 plugin/tests/run.py test_lane_train test_train test_lane_land test_left_out --deadline 560 → ✗ exit 1 · Ran 55 tests in 15.0s (41 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers … LED (4 classes: test_lane_land.CloseFields.test_every_editing_agents_trailing_lines_… @ 21acdfacb444 659102107 43dedc7f8b7d
- 2026-11-22T21:19:11Z land: close refused: T-5824 not finished; failing (recorded):; step 3: python3 plugin/tests/run.py test_lane_train test_train test_lane_land test_left_out --deadline 560 → ✗ exit 1 · Ran 254 tests in 42.8s (199 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, OneId 6s, CloseF … ree slots to others: fair share 8 s of 43 s wall); 350 more green in the cache / FAI… @ 8b27f78d9094 659102107 1b55ee0c5f21
- 2026-11-22T22:03:07Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:03:19Z done
- 2026-11-22T22:03:19Z land: close commit pending
- 2026-11-22T22:09:51Z committed 5118d749c (1 file)
- 2026-11-22T22:09:55Z land: close committed
- 2026-11-22T22:09:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8dad412db9da8965
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- research T-5472-review: Verdict:** changes needed (one silent duplicate, one silent drop, both from hand traces). [stale: plugin/lib/sampo/lanes.py, plugin/lib/sampo/map…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: A merge train keeps both sides when two lanes only added lines at one spot of a plugin/tests file (a hunk that changed a base line, a name both added, or a non-test file still parks) (T-5824).
TITLE: Train unions pure-insertion test-file conflicts (T-5824)
LESSON: resolve only the conflict shape that is provably safe (empty base hunk) and let the gate judge; leave anything that changed base lines to a human or the gate.
NUMBERS: none: a behaviour change; three lanes parked on this shape on 2026-11-22
DOCS: docs/map/files-lib-6.md
## Measurements
none: a behaviour change; three lanes parked on this shape on 2026-11-22
## Lessons
- resolve only the conflict shape that is provably safe (empty base hunk) and let the gate judge; leave anything that changed base lines to a human or the gate.
## Plan gaps
- failed first: step 1 Red tests in test_lane_train: two lanes appending different classes at the end of one test file bot…
- failed first: step 2 Implement the insertion union beside _union_map and call it from _merge_in for test-only conflicts;…
- failed first: step 3 Run test_lane_train, test_train, test_lane_land and test_left_out
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
- .fm-scratch/mf.py
- docs/map/files-lib-6.md
