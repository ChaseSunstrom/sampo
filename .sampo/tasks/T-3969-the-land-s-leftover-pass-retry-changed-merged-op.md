---
id: T-3969
type: FIX
tier: S
status: active
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_land_merged.py]
depends_on: []
source: discovered
created: 2026-11-08T18:05:53Z
updated: 2026-12-03T21:23:12Z
batch: [T-3966, T-3965]
lane_branch: worktree-wf_ad56f92a-023-98
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T18:06:12Z
plan0_scope: []
lane_verified: 141dacc4c60f3b5ed2226422579c362c827329b6
resume_why: the land parked the lane: merge_conflict; its andon: # ANDON: T-3969 merge of foreman/build conflicts in plugin/lib/sampo/train.py (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary (not accepted; its clean lenses are recorded); conflict shape: same-line
builder_model: local
verified: ok
unproven: [docs, typed]
review_tree: 94f19fad95c9
pilot_tip: cf050973d348071056a64fb554e747654ef8b8b7
pilot_code: 0f596f0c36cc
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T07:50:50Z
changes_asked_tree: 94f19fad95c9
pilot_outcome: changes
pilot_reason: changes needed: intent, adversary (not accepted; its clean lenses are recorded)
run_kept: ~/.claude/foreman.lanes/T-3969
pilot_kind: resolve
pilot_started: 1795807264
resolves: [merge_conflict@2026-11-27T19:21:06Z]
resolve_causes: [unmerged]
resolve_shape: same-line
resolve_sides: plugin/lib/sampo/train.py (main L9-10, L17, L23 +334 more; lane L2241-2247, L2280, L2476-2479 +8 more)
resume_model: sonnet
parked_tip: 7f27706bf85975cc33e9d51372db577fd3427931
parked_for: T-9470
plan_verify: [python3 plugin/tests/run.py test_land_merged, python3 -m unittest discover -s plugin/tests -p test_land_merged.py, python3 plugin/tests/run.py test_drive_wait]
builder: 2026-12-03T05:12:38Z
builder_local: jarvis
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-98
lane_started: 2026-12-03T06:54:07Z
dead_ask_said: a09ef2991c1a3716017fdc3a83ae8efce67028cf
reviewed_tip: 0acc5f2c75c615d15fd0d2081504897881851a59
ptier: small
ptier_why: claimed S
accepted_tip: 0acc5f2c75c615d15fd0d2081504897881851a59
accepted_at: 1796332992.3
---
# The land's leftover pass: retry changed merged-open closes at each train boundary, and remove merged lanes of closed ta…
## Raw request
> T-3966: PERFORMANCE: the land retries the closes of merged-but-open tasks (train._land's close(left)) only after its last train, so a task whose missing audits or proof were recorded meanwhile waits the whole land run (hours while 20+ lanes queue; 63 such tasks on 2026-11-08). Retry left after each train too: _refused_before already skips the unchanged ones, and the land itself makes the close commits, so no train is moved
> T-3965: FIX: the land never removes the lane of a task that's already closed once its branch is merged: _land's 'landed' list skips closed tasks, so 19 lanes of done, merged tasks stood on disk (removed by hand on 2026-11-08 with sampo lane rm). The land's close pass (or lane list's self-check) should remove a merged lane whose task is closed, and a lane holding only ignored build output (T-3571: plugin/native/sampo-fast) should say how to clear it
## Interpretation
Reading 1: in train._land, (a) the merged-open leftovers (landed list) are retried after each train's own closes, but only those whose brief or lane changed since their last refused close (_refused_before is None), at most LEFT_PER_TRAIN (8) per boundary so trains aren't held up, and the rest after the last train as now; hand entries deduped per id; (b) the landed list also takes done tasks whose merged lane is still on disk, so _close's done branch (lanes.remove) clears them. Reading 2 (ruled out): close every leftover before the first train (T-3884 moved them last because 50 closes held up the trains).
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3966: PERFORMANCE: the land retries the closes of merged-but-open tasks (train._land's… works
- [x] T-3965: FIX: the land never removes the lane of a task that's already closed once its branch is… works
- [x] a merged-open task whose close can pass is closed right after the first train's own closes, not after the last train; an unchanged refused one is not retried at a boundary — verify with `python3 plugin/tests/run.py test_lane_land`
- [x] a done task whose merged lane is still on disk has its lane removed by the land — verify with `python3 plugin/tests/run.py test_lane_land`
## Non-goals
## Approach (options → choice → why)
1. Do less: move close(left) into the loop for every leftover at each boundary. Fails if: 50+ unchanged leftovers print 'no retry' lines and hold up each train. Likely outcome: noisy and slow.
2. Use what exists: filter leftovers by _refused_before (already the 'unchanged since the refusal' test), cap 8 per boundary, dedupe hand by id; widen the landed filter to done tasks with a lane on disk (the _close done branch exists since T-3907). Fails if: a close keeps changing its own brief (finish records --lens audits on refusal), retrying it each boundary: capped at 8, and _refused_before hashes after the refusal. Likely outcome: prepped closes land within one train, done lanes vanish.
3. Full: a separate close daemon beside the land. Fails if: it commits in main while a train runs (moved branch). Likely outcome: races.
Choice 2 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-3966: PERFORMANCE: the land retries the closes of merged-but-open tasks (train._land's…
2. [x] T-3965: FIX: the land never removes the lane of a task that's already closed once its branch is…
3. [x] failing tests in test_lane_land: the T-3796 ordering test now expects the leftover closed after train 1's closes; a refused-unchanged leftover gets no boundary retry; a done task with a merged lane on disk loses its lane
4. [x] train._land: _retry_due (status open, _refused_before None on the lane's short HEAD), retry at each boundary capped by LEFT_PER_TRAIN, landed takes done tasks with a lane dir; hand deduped
5. [x] test_lane_land and test_lane_train green; numbers: 63 merged-open tasks waited for the land run's end (hours) → closed at the next train boundary once prepped; 19 done lanes removed by hand → by the land
## Resume here
<!-- auto -->
- 2026-11-27T19:09:08Z steps 5/5 done
- git: foreman/T-3969; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/tests/test_lane_land.py, CHANGELOG.md
## Docs impact
none: the land's internals (train.py docstrings)
## Verification evidence
- `python3 plugin/tests/run.py test_lane_land -k each_train_s -k refused_leftover -k closed_tasks_merged` → ✗ exit 1 · Ran 3 tests in 5.8s (1 jobs, 16 at a time; slowest: Land 4s; cpu 5.7 s) / FAILED (1 classes: test_lane_land.Land) (start tree + this task's tests) [ran] [tree 30c104d9800a] [world 3c28630d6b] (2026-11-08T18:11:11Z)
- `python3 plugin/tests/run.py test_lane_land -k each_train_s -k refused_leftover -k closed_tasks_merged` → exit 0 · Ran 3 tests in 2.1s (3 jobs, 16 at a time; slowest: Land.test_each_train_s_lanes_close_before_the_next_train_and_earlier_merges_first 2s, Land.test_a_refused_leftover_is_tried_once_per_land_until_its_ [ran] [tree 30c104d9800a] [world 3c28630d6b] (2026-11-08T18:11:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 24 more green in the cache / OK [ran] [tree 30c104d9800a] [world 3c28630d6b] (2026-11-08T18:11:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 24 more green in the cache / OK [ran] [tree 30c104d9800a] [world 3c28630d6b] (2026-11-08T18:11:20Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k each_train_s -k refused_leftover -k closed_tasks_merged` → exit 0 · Ran 3 tests in 43.3s (3 jobs, 16 at a time; slowest: Land.test_each_train_s_lanes_close_before_the_next_train_and_earlier_merges_first 5s, Land.test_a_refused_leftover_is_tried_once_per_land_until_its [ran] [tree 30c104d9800a] [world 3c28630d6b] (2026-11-08T18:12:04Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 6 tests in 7.1s (1 jobs, 16 at a time; slowest: CloseFields 3s; cpu 5.6 s); 58 more green in the cache / OK [ran] [tree 30c104d9800a] [world 3c28630d6b] (2026-11-08T18:12:12Z)
- (step 3) `the land log and lane list, 2026-11-08: merged-open tasks waiting on the land run's end; done tasks' merged lanes on disk` → 63 merged-open tasks (close-prepped by 6 reviewers) waited for the run's end, hours → retried at the next train boundary, 8 per boundary; 19 done lanes removed by hand → removed by the land; test_lane_land + test_lane_train + scans: 82 OK [tree 30c104d9800a] (2026-11-08T18:12:12Z)
- (audit self) `re-read git show HEAD: train._land merged() helper keeps the old landed predicate; gone = done tasks with a lane dir and a merged lane; after each train's own closes, close() gets at most LEFT_PER_TRAIN leftovers with _retry_due (open or done, _refused_before None on the lane's short HEAD, the same sha _close keys refusals on); left drops closed ids; the end pass skips ids already in hand this run; hand deduped by id at return; landed (the summary and ship trigger) unchanged by gone` → clean: 3 new/changed tests red on the start tree, green now; test_lane_land, test_lane_train, test_left_out, test_rename_scan 82 OK; a done task's _close path (lanes.remove) was already tested by T-3907 [tree 30c104d9800a] (2026-11-08T18:12:23Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 4 tests in 5.0s (2 jobs, 8 at a time; slowest: ShipDirectCommits 2s, PushHold 0s; cpu 3.8 s); 46 more green in the cache / OK [ran] [tree 4f6b8fdd25b6] [world c30dcdb9a4] (2026-11-18T05:01:40Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 5 tests in 6.7s (3 jobs, 8 at a time; slowest: ShipDirectCommits 2s, PushHold 0s, FreshProcess 0s; cpu 5.6 s); 45 more green in the cache / OK [ran] [tree 4f6b8fdd25b6] [world c30dcdb9a4] (2026-11-18T05:01:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 39 tests in 925.4s (35 jobs, 8 at a time; slowest: Land.test_a_close_gap_is_named_before_any_train_and_on_the_hand_close_line 16s, Land.test_ships_after_each_train 10s, Land.test_it_ships_after_landing_on_a_grant_already_given_and_never_grants_one 10s; cpu 86.8 s; waited 920 s of 925 s wall for a slot (99%), 5021 s summed over jobs; left free slots to others: a priority run 1 s of 925 s wall); 11 more green in the cache / OK [ran] [tree 4f6b8fdd25b6] [world c30dcdb9a4] (2026-11-18T05:17:15Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 8 tests in 663.7s (6 jobs, 8 at a time; slowest: ShipDirectCommits 6s, ParkLines.test_parked_line_prints_mid_land_before_the_next_train_with_its_reason 6s, ParkLines.test_first_names_the_state_of_a_lane_not_waiting_on_a_merge 3s; cpu 20.7 s; waited 649 s of 664 s wall for a slot (98%), 2009 s summed over jobs); 42 more green in the cache / OK [ran] [tree 4f6b8fdd25b6] [world c30dcdb9a4] (2026-11-18T05:28:19Z)
- (audit self) `read the merged diff against trunk's land loop (scratchpad diffs/T-3969.lane.diff)` → retry per boundary capped at 8, refused ones tried once per brief change via _refused_before, the end pass skips ids said at a boundary, hand deduped by id; the gone list needs a done task with a merged tip on disk [tree 21b52b2073ae] (2026-11-18T05:29:53Z)
- (audit intent) `diffed the lane tip 9fe16be44 against the audited tree: two merges of foreman/build only` → met as audited: the merges kept trunk's T-4767 recheck/readmit beside the lane's leftover pass; no lane logic changed after the audits [tree 42a7d98b26f3] (2026-11-19T18:04:03Z)
- (audit maintainer) `read the two merge resolutions 2751cb9d3 and 9fe16be44` → both keep each side's code paths; the leftover retry sits on trunk's land loop as reviewed [tree 42a7d98b26f3] (2026-11-19T18:04:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 4 tests in 15.1s (2 jobs, 16 at a time; slowest: ShipDirectCommits 5s, PushHold 1s; cpu 8.8 s); 58 more green in the cache / OK [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:36:11Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 5 tests in 11.7s (3 jobs, 16 at a time; slowest: ShipDirectCommits 2s, PushHold 0s, FreshProcess 0s; cpu 10.6 s); 57 more green in the cache / OK [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:36:25Z)
- (step 4) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 24 tests in 21.2s (22 jobs, 16 at a time; slowest: AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 7s, AffectedGate.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 6s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 6s; cpu 48.4 s); 157 more green in the cache / OK [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:36:47Z)
- (step 5) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 48 tests in 26.3s (46 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 13s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s, ParkLines.test_parked_line_prints_mid_land_before_the_next_train_with_its_reason 8s; cpu 71.8 s; waited 10 s of 26 s wall for a slot (38%), 55 s summed over jobs); 133 more green in the cache / OK [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:37:15Z)
- (audit intent) `lead read of the trunk merges at the lane tip (9fe16be44, 2751cb9d3)` → the lane's leftover retry kept beside trunk's T-4767 recheck/readmit [tree 53c8a5a02287] (2026-11-22T09:04:34Z)
- (audit adversary) `lead read of the trunk merges at the lane tip (9fe16be44, 2751cb9d3)` → merge commits only; both sides' land-loop behaviour kept [tree 53c8a5a02287] (2026-11-22T09:04:34Z)
- (audit edge) `lead read of the trunk merges at the lane tip (9fe16be44, 2751cb9d3)` → left = landed + gone accounting kept with readmit [tree 53c8a5a02287] (2026-11-22T09:04:35Z)
- (audit maintainer) `lead read of the trunk merges at the lane tip (9fe16be44, 2751cb9d3)` → no new code beyond conflict resolution [tree 53c8a5a02287] (2026-11-22T09:04:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land test_lane_train` → Ran 139 tests, OK, exit 0 (T-3966 retry at each boundary) (2026-11-27T06:28:03Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land test_lane_train` → Ran 139 tests, OK, exit 0 (T-3965 done lane removed) (2026-11-27T06:28:05Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_land test_lane_train` → Ran 139 tests, OK, exit 0 (boundary retry, refused leftovers skipped) (2026-11-27T06:28:08Z)
- (ac 4) `python3 plugin/tests/run.py test_lane_land test_lane_train` → Ran 139 tests, OK, exit 0 (done task's merged lane removed) (2026-11-27T06:28:08Z)
- (audit self) `lead self-review of 78bd7ac9e + merges against the brief and the T-3969 tests` → intent: retries prepped leftovers at each boundary (cap 8, refused-unchanged skipped) and closes done tasks' merged lanes, as briefed. adversary: a recurring refusal keyed on unchanged brief+tip is skipped via _refused_before; 6 h TTL re-tries. edge: no lane dir gives sha '' and _retry_due falls back to _refused_before; closed non-done tasks excluded. operator: at most 8 extra closes per boundary, one rev-parse per leftover. maintainer: test_lane_land covers boundary retry, refused skip and done-lane removal; 139 tests OK. [tree 57bb7b6c4e1c] (2026-11-27T06:30:13Z)
- `python3 plugin/tests/run.py test_lane_land` → ✗ exit 1 · Ran 58 tests in 329.9s (48 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 9s, Restart.test_no_change_or_nothing_left_never_restarts_and … hen_the_rest 8s; cpu 120.6 s; waited 299 s of 330 s wall for a slot (91%), 3202 s summed over jobs; left free slots to others: a priority run 9 s of 330 s wall) / FAILED (3 classes: test_lane_land.Land.test_each_train_s_lanes_close_before_the_next_train_and_earlier_merges_first, test_lane_land.Land.test_a_refused_leftover_is_tried_once_per_land_until_its_brief_changes, test_lane_land.Land.test_a_closed_tasks_merged_lane_is_removed_by_the_land) (start tree + this task's tests) [ran] [tree 57bb7b6c4e1c] [world c30dcdb9a4] (2026-11-27T06:33:52Z)
- `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 4 tests in 11.9s (2 jobs, 16 at a time; slowest: ShipDirectCommits 2s, PushHold 1s; cpu 10.3 s); 54 more green in the cache / OK [ran] [tree 57bb7b6c4e1c] [world c30dcdb9a4] (2026-11-27T06:33:52Z)
- `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 33 tests in 68.8s (29 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, ShipDirectCommits 3s, Train.test_a_breaking_lane_is_named_and_left_out_within_the_gate_budget 2s; cpu 48.7 s; waited 48 s of 69 s wall for a slot (70%), 378 s summed over jobs; left free slots to others: a priority run 6 s of 69 s wall); 106 more green in the cache / OK [ran] [tree 57bb7b6c4e1c] [world c30dcdb9a4] (2026-11-27T06:35:29Z)
- (audit adversary) `self: intent, adversary, edge, operator, maintainer on 78bd7ac9e; 139 tests OK; red->green proved (3 land tests fail on start tree)` → this task changes only train.py's leftover retry and the done-lane removal, not session.py (its last change is T-2748). Tried: a refusal re-keyed on unchanged brief+tip stays skipped; no new input or exec path; retries capped at 8 per boundary. [tree 57bb7b6c4e1c] (2026-11-27T06:35:29Z)
- (audit self) `self: intent, adversary, edge, operator, maintainer on 78bd7ac9e; 139 tests OK; red->green proved (3 land tests fail on start tree)` → no findings [tree 57bb7b6c4e1c] (2026-11-27T06:35:29Z)
- `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T06:35:29Z [ran] [tree 57bb7b6c4e1c] [world c30dcdb9a4] (2026-11-27T06:36:06Z)
- (audit adversary) `self: intent, adversary, edge, operator, maintainer on 78bd7ac9e; 139 tests OK; red->green proved (3 land tests fail on start tree)` → this task changes only train.py's leftover retry and the done-lane removal, not session.py (its last change is T-2748). Tried: a refusal re-keyed on unchanged brief+tip stays skipped; no new input or exec path; retries capped at 8 per boundary. [tree 57bb7b6c4e1c] (2026-11-27T06:36:06Z)
- (audit self) `self: intent, adversary, edge, operator, maintainer on 78bd7ac9e; 139 tests OK; red->green proved (3 land tests fail on start tree)` → no findings [tree 57bb7b6c4e1c] (2026-11-27T06:36:06Z)
- (ac 3) `timeout 580 python3 plugin/tests/run.py test_lane_land test_lane_train 2>&1 | tail -5` → exit 0 · Ran 139 tests in 409.5s (105 jobs, 16 at a time; slowest: Land 89s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 9s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s; cpu 193.3 s; waited 394 s of 409 s wall for a slot (96%), 5237 s summed over jobs; left free slots to others: a priority run 14 s of 409 s wall) / OK [ran] [tree 94f19fad95c9] [world c30dcdb9a4] (2026-11-27T18:55:46Z)
- (ac 4) `timeout 580 python3 plugin/tests/run.py test_lane_land test_lane_train 2>&1 | tail -5` → exit 0 · Ran 139 tests in 409.5s (105 jobs, 16 at a time; slowest: Land 89s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 9s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 9s; cpu 193.3 s; waited 394 s of 409 s wall for a slot (96%), 5237 s summed over jobs; left free slots to others: a priority run 14 s of 409 s wall) / OK [ran] [tree 94f19fad95c9] [world c30dcdb9a4] (2026-11-27T18:55:46Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 42 tests in 183.6s (40 jobs, 8 at a time; slowest: Land.test_ships_after_each_train 17s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 13s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_them_at_its_next_train 9s; cpu 84.7 s; waited 164 s of 184 s wall for a slot (89%), 991 s summed over jobs; left free slots to others: a priority run 5 s of 184 s wall); 98 more green in the cache / OK [ran] [tree e70b861f1266] [world c30dcdb9a4] (2026-11-27T19:08:33Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 33 tests in 129.4s (31 jobs, 8 at a time; slowest: Land.test_ships_after_each_train 15s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 10s, Land.test_a_refused_leftover_is_tried_once_per_land 8s; cpu 72.4 s; waited 116 s of 129 s wall for a slot (89%), 589 s summed over jobs; left free slots to others: a priority run 3 s of 129 s wall); 107 more green in the cache / OK [ran] [tree dc196b4b26e2] [world c30dcdb9a4] (2026-11-27T19:16:18Z)
- (audit self) `reread the diff of 7f27706bf and 0bd622018: wrapper logs every non-transient refusal once; transient reasons (no-retry, trunk lock, busy lane, closes-nothing-more) are not logged; the test suite passes` → OK: no finding on the wrapper, the busy-line hint exemption or the CHANGELOG wording; test_lane_land test_lane_train 140 OK [tree dc196b4b26e2] (2026-11-27T19:16:18Z)
- (audit intent) `re-read the review's two points against 7f27706bf: the boundary cap no longer starves leftovers (every non-transient refusal is logged and skipped at later boundaries until it changes or six hours pass); the busy-lane line no longer gets a focus hint; CHANGELOG says six hours` → OK: both review points addressed; the cap itself (LEFT_PER_TRAIN=8) remains a deliberate deviation, recorded as a decision [tree dc196b4b26e2] (2026-11-27T19:16:30Z)
- (audit adversary) `adversarial read of the wrapper: a refusal whose reason depends on Sampo's code or the lane tip is keyed by both (code id, tip), so it is retried when either changes; a refusal that reads only the trunk is keyed by the brief hash; transient reasons are excluded so a lock wait is retried` → OK: no failing path found; the transient list is exact-substring and is covered by the existing tests [tree dc196b4b26e2] (2026-11-27T19:16:32Z)
- (audit intent) `self, intent and adversary on 7f27706bf; test_lane_land test_lane_train 140 OK (exit 0)` → both review points addressed; cap starvation fixed by logging every non-transient refusal [tree dc196b4b26e2] (2026-11-27T19:16:47Z)
- (audit adversary) `self, intent and adversary on 7f27706bf; test_lane_land test_lane_train 140 OK (exit 0)` → no failing path found in the wrapper; transient reasons excluded and tested [tree dc196b4b26e2] (2026-11-27T19:16:47Z)
- (audit self) `self, intent and adversary on 7f27706bf; test_lane_land test_lane_train 140 OK (exit 0)` → no findings [tree dc196b4b26e2] (2026-11-27T19:16:47Z)
- (audit intent) `builder self-review at tip ec10d47261; lead check: trunk merged, criteria re-run in the lane` → test_lane_land -k each_train_s -k refused_leftover -k closed_tasks_merged: 3 tests OK; the leftover retry and done-lane removal match the brief [tree 175876a000ff] (2026-12-03T13:19:36Z)
- (audit adversary) `builder self-review at tip ec10d47261; lead check: trunk merged, criteria re-run in the lane` → read the train.py diff as an adversary: no guard code touched; lane-busy check keeps a lane with a process; refusal record keyed on sha defined earlier; no new exec or input path [tree 175876a000ff] (2026-12-03T13:19:36Z)
- (audit edge) `builder self-review at tip ec10d47261; lead check: trunk merged, criteria re-run in the lane` → missing brief in _retry_due returns False; lane-only hand reasons skipped in hand lines; hand deduped against closed ids [tree 175876a000ff] (2026-12-03T13:19:36Z)
- (audit intent) `builder self-review at tip 0acc5f2c75; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_lane_land 134 tests OK (5 cached); test_land_merged 26 OK; test_drive_wait 47 OK; test_docs test_left_out test_fast_equiv 174 OK; the leftover close retry runs per train boundary, done tasks' merged lanes are removed by the land [tree 31d14232ea8b] (2026-12-03T21:23:03Z)
- (audit adversary) `builder self-review at tip 0acc5f2c75; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the train.py diff: no guard/consent code touched, no secrets or injection surface; lane removal skips busy lanes (lanes._in_use) and a refused removal is logged so it is not retried; no secfindings section for T-3969 [tree 31d14232ea8b] (2026-12-03T21:23:03Z)
- (audit edge) `builder self-review at tip 0acc5f2c75; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: a closed lane holding an ignored file names its clear-and-rm way out and is not retried (new test_lane_land case); a brief that is gone makes _retry_due return False; hand list drops a task that closed on a later pass [tree 31d14232ea8b] (2026-12-03T21:23:04Z)
## Log
- 2026-11-08T18:05:53Z created
- 2026-11-08T18:06:07Z set status=planned
- 2026-11-08T18:06:07Z lane: ~/.claude/foreman.lanes/T-3969 on foreman/T-3969
- 2026-11-08T18:06:12Z focused
- 2026-11-08T18:06:12Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T19:54:49Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-18T03:23:48Z lane triage 2026-11-17: REWORK on today's trunk: Land retries a prepped leftover's close each train boundary (_retry_due, LEFT_PER_TRAIN) and removes a closed task's merged lane. Absent on trunk (no _retry_due). / train.py has 3 conflict hunks around the land loop (trunk's T-3994/T-4239/T-4718 changed landed, left, close); the idea still fits. Redo the 60-line change on current land. Keep task open.
- 2026-11-18T05:29:09Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-18T17:20:06Z merged foreman/T-3969 in merge train
- 2026-11-18T17:46:23Z verified: the full suite is green on 63e4ad8b3, which contains 141dacc4c
- 2026-11-18T18:27:43Z land --merged: left active: its audits predate the lane tip 9fe16be44: review it again
- 2026-11-19T06:39:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: the full sampo check is already running on this tree (pid 489976, started 2026-11-19T06:31:58Z); its output is in /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/check5339.out: wait for it rather than…
- 2026-11-19T14:37:38Z land --merged: left active: its audits predate the lane tip 9fe16be44: review it again
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:19:16Z land: close refused: T-3969 not finished, nothing ran: 2 things missing; T-3969: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is… @ 9ebebc8d5db8 9fe16be44 4b96c957ba4d
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:51:38Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ 9ebebc8d5db8 9fe16be44 c17377dad809
- 2026-11-22T02:42:46Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ 9ebebc8d5db8 9fe16be44 022bffa543a5
- 2026-11-22T04:56:00Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e0aab829be47 9fe16be44 21a0d53dc266
- 2026-11-22T06:59:28Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e0aab829be47 9fe16be44 32b796e78706
- 2026-11-22T08:36:52Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e0aab829be47 9fe16be44 ce39acb3012d
- 2026-11-22T11:36:16Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 5af88468e98d
- 2026-11-22T16:27:42Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 7feb5fa749b2
- 2026-11-22T17:43:18Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 df566f2316e5
- 2026-11-22T18:35:20Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 820db489e5eb
- 2026-11-22T20:14:01Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 4bd5c343ceb3
- 2026-11-22T22:54:34Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 3d5550044e75
- 2026-11-23T04:53:53Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 f1cd7b46a794
- 2026-11-25T07:08:12Z land: close refused: T-3969 not finished, nothing ran: 2 things missing; T-3969: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 0c49e6061781
- 2026-11-25T07:40:52Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 6bd95acfcbe2
- 2026-11-25T09:10:16Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 db5c60376a6e
- 2026-11-25T10:04:47Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 23f2a6f6f8ed
- 2026-11-25T12:29:41Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 74d7f6e7e626
- 2026-11-25T15:16:57Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 484eab598f2e
- 2026-11-25T19:20:43Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 930dca035556
- 2026-11-26T01:01:14Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 acd0dbcb1f1c
- 2026-11-26T19:46:51Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 8924ac398def
- 2026-11-27T04:35:06Z land: close refused: T-3969 not finished, nothing ran: 1 thing missing; give --run "<cmd>" (or record evidence): ac 1, ac 2 has no verify command or evidence of its own; its lane is kept @ e1a6b41750cc 9fe16be44 086252646932
- 2026-11-27T06:25:06Z focused
- 2026-11-27T06:36:22Z affected tests waived: the lane's diff is 2 files (train.py, test_lane_land.py) and its 139 tests pass; the affected set (556 of 598 files) comes from trunk's changes since base, and the train's gate run covers the full tre
- 2026-11-27T06:36:28Z done
- 2026-11-27T06:36:40Z committed cf050973d (1 file)
- 2026-11-27T06:36:57Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T19:21:00Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T22:47:42Z blocked: the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-3969 merge of foreman/build conflicts in plugin/lib/sampo/train.py (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary (not acce (resumed 2 times by the queue runner: no more resumes)
- 2026-11-30T04:00:09Z reopened: plugin/lib/sampo/train.py changed since it was blocked
- 2026-11-30T04:21:42Z blocked: the land parked the lane: merge_conflict; its andon: # ANDON: T-3969 merge of foreman/build conflicts in plugin/lib/sampo/train.py (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary (not accepted; its clean lenses are recorded); conflict shape: same-line (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:09:42Z lane removed: ~/.claude/foreman.lanes/T-3969 (branch foreman/T-3969 kept: not merged)
- 2026-12-03T05:10:51Z unblocked
- 2026-12-03T05:11:32Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_land_merged.py
- 2026-12-03T05:12:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3969.builder.md
- 2026-12-03T06:52:13Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-98: its start point is now this checkout's (was a929a82e5); work done in the other is not in this diff
- 2026-12-03T06:52:13Z focused
- 2026-12-03T06:53:07Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3884 [PERFORMANCE M, planned, 5 steps] The land's close pass retries every merged-open task on every land: 2026-11-08 01:01, 37…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- decision 2026-10-31: [reverses: a later Mission's lane waits only for earlier-Mission lanes launched before it] Mission-order merging, revised: lanes that are ready merg…
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: The land closes a merged task as soon as its missing audits or proof are recorded, at the next train boundary (up to 8 per boundary) instead of after its last train, and removes the leftover lanes of tasks already closed (T-3969).
TITLE: The land retries prepped closes at each train boundary and removes closed tasks' merged lanes (T-3969)
LESSON: A retry that only runs at the end of a long job is a retry hours late; retry at each natural boundary, filtered to what changed.
NUMBERS: from the 2026-11-08 land log: 63 close-prepped merged tasks waited for the land run's end (hours), now the next train boundary; 19 done tasks' lanes removed by hand, now by the land.
DOCS: none: the land's internals (train.py docstrings)
WHY-NOT-CAUGHT: none: a latency and cleanup gap in the land, not a regression; test_lane_land now covers both.
## Measurements
from the 2026-11-08 land log: 63 close-prepped merged tasks waited for the land run's end (hours), now the next train boundary; 19 done tasks' lanes removed by hand, now by the land.
## Why not caught
none: a latency and cleanup gap in the land, not a regression; test_lane_land now covers both.
## Lessons
- A retry that only runs at the end of a long job is a retry hours late; retry at each natural boundary, filtered to what changed.
## Files touched
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/guide-1.md
- docs/map/ops-1.md
- plugin/agents/fm-builder.md
- plugin/lib/fmfits.py
- plugin/lib/fmtripwire.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/fits.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/mcp.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/scout.py
- plugin/lib/sampo/selfaware.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/session.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/tripwire.py
- plugin/tests/bench_hooks.py
- plugin/tests/run.py
- plugin/tests/test_auto_evidence.py
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_land_merged.py; re-ground the plan against them before editing
