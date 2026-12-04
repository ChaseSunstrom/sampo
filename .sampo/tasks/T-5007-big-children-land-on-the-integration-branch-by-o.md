---
id: T-5007
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/tests/test_train.py, plugin/tests/test_big_run.py, plugin/tests/test_big_land_train.py, docs/map/files-lib-4.md, MASTER.md, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-18T20:59:00Z
updated: 2026-12-03T05:18:52Z
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (947) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-18T21:00:53Z
rival_split: true
builder_model: haiku
base: f2316e74e707a5b440ff9ad31ccef8b22541d0d0
base_tree: dedbe3b3a4b04bed04ccf1bd25184429c942b06e
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T22:12:15Z
plan0_scope: []
plan_verify: [python3 -m pytest plugin/tests/test_train.py -q, python3 -m pytest plugin/tests/test_big_run.py -q]
review_tree: 7b2156c6118d
changes_asked: lane-pilot
changes_asked_tree: 7b2156c6118d
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a7c0b3789849222de
pilot_for: 2026-12-01T17:06:44Z
pilot_tip: c2455ed611366a45563197841979196db26cd01c
pilot_inputs: 279fc8d68c67a1ff78233cd87443183342dc4f7d1eaff39d57550ca7ba756b9a
pilot_code: 953cd67d7267
pilot_ok: [operator:c2455ed611366a45563197841979196db26cd01c]
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: 2026-12-01T17:06:44Z
pilot_done_tip: 65bf0fe53788535938bffbb90df98b471c29ad5e
pilot_done_at: 2026-12-01T17:31:32Z
pilot_exc_tip: c2455ed611366a45563197841979196db26cd01c
pilot_exc_tries: 1
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:33:56Z
pilot_started: 1796065832
resolves: [uncommitted@2026-11-30T19:10:32Z, uncommitted@2026-11-30T19:11:15Z]
resolve_causes: [no-commit, dirty-commit]
resolve_reported: cap
lane_branch: worktree-agent-a7c0b3789849222de
verify_gaps: []
changes_asked_at: 2026-12-02T02:40:36Z
dead_ask_said: c2455ed611366a45563197841979196db26cd01c
parked_tip: c2455ed611366a45563197841979196db26cd01c
parked_for: T-9746
resume_model: sonnet
builder: 2026-12-03T05:18:52Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Big children land on the integration branch by one train, affected tests only, no ship (slice of T-4224)
## Raw request
> Big children land on the integration branch by one train, affected tests only, no ship (slice of T-4224)
## Interpretation
Reading 1 (chosen): a big task child accepted through lane accept lands on big/PARENT via one train whose scratch tree, base and target are that branch, affected tests only, no ship. Reading 2 (ruled out): a plain git merge of children with no train, because a red combination would name no lane.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a wave's children accepted together land on big/PARENT in one train with affected tests only and no ship; a red child is named; a non-big lane lands as today — verify with `python3 plugin/tests/run.py test_big_land_train`
## Non-goals
## Approach (options → choice → why)
1) use what exists: train.train(p, main, ids) already takes a main path and a scratch tree; add a target-branch parameter and a light gate flag, lanes accept picks the target from big.anchor; likely outcome: small diff, every build-branch assumption in train.py found by a temp-repo test. 2) do less: plain git merge, no train; fails if a red combination is found only at the parent close with no lane named. 3) separate integration queue per target; fails if it changes queue state shape that test_accept_restart relies on. Choice 1 (75%): smallest change reusing bisect and child argv.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, docs/map/files-lib-2.md; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_big_land_train.py on a temp git repo with two child lanes
2. [x] target branch through lane accept and train (scratch tree on the parent's integration branch, light gate, no ship, no full suite); child closes on landing with its capsule to the parent
3. [x] affected train and lane suites green; MASTER.md and help
## Resume here
<!-- auto -->
- 2026-12-02T08:01:14Z step 3/3: affected train and lane suites green; MASTER.md and help
- git: worktree-agent-a7c0b3789849222de; 4 uncommitted: plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_big_land_train.py
- touched since last checkpoint: plugin/lib/sampo/big.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_big_land_train.py
- ruled out: `python3 plugin/tests/run.py test_big_land_train` ×3 on step 1, failing the same way
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_big_land_train` → ✗ exit 1 · Ran 10 tests in 131.1s (2 jobs, 8 at a time; slowest: OnTheBranch 16s, Landing 10s; cpu 19.4 s; waited 60 s of 131 s wall for a slot (46%), 80 s summed over jobs) / FAILED (2 classes: test_big_land_train.OnTheBranch, test_big_land_train.Landing) [ran] [tree c12470a2bff2] [world c30dcdb9a4] (2026-11-18T22:21:58Z)
- (step 1) `python3 plugin/tests/run.py test_big_land_train` → ✗ exit 1 · Ran 10 tests in 173.1s (10 jobs, 8 at a time; slowest: Landing.test_land_trains_the_children_onto_the_branch_closes_them_with_a_capsule_and_ships_noth … ore_any_gate_runs, test_big_land_train.Landing.test_a_red_child_is_parked_by_name_and_the_green_one_still_lands_and_closes, test_big_land_train.Landing.test_land_trains_the_children_onto_the_branch_closes_them_with_a_capsule_and_ships_nothing, test_big_land_train.OnTheBranch.test_a_mix_of_a_child_and_a_trunk_lane_is_refused_and_moves_nothing, test_big_land_train.OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands, +4 more) [ran] [tree c12470a2bff2] [world c30dcdb9a4] (2026-11-18T22:24:56Z)
- (ac 1) `python3 plugin/tests/run.py test_big_land_train` → ✗ exit 1 · Ran 10 tests in 40.8s (10 jobs, 8 at a time; slowest: Landing.test_land_trains_the_children_onto_the_branch_closes_them_with_a_capsule_and_ships_nothing 7s, OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 3s, Landing.test_a_red_child_is_parked_by_name_and_the_green_one_still_lands_and_closes 3s; cpu 16.6 s; waited 20 s of 41 s wall for a slot (49%), 111 s summed over jobs) / FAILED (1 classes: test_big_land_train.OnTheBranch.test_it_ships_nothing_and_records_no_postmerge_run_or_trunk_pass) [ran] [tree 44bdd53ed5d9] [world c30dcdb9a4] (2026-11-18T22:31:27Z)
- (ac 1) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 7 tests in 38.2s (7 jobs, 8 at a time; slowest: OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 4s, OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 4s, OnTheBranch.test_it_ships_nothing_and_records_no_postmerge_run_or_trunk_pass 3s; cpu 11.9 s; waited 20 s of 38 s wall for a slot (53%), 110 s summed over jobs); 3 more green in the cache / OK [ran] [tree 2b9003e80733] [world c30dcdb9a4] (2026-11-18T22:32:13Z)
- (step 2) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 10 more green in the cache / OK [ran] [tree 2b9003e80733] [world c30dcdb9a4] [rewound] (2026-11-18T22:32:20Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train test_lane_land test_big_run test_big_plan test_train test_train_trunk_moved test_train_cut_gate test_train_ship_order test_train_base_recheck test_big_land_train` → exit 0 · Ran 52 tests in 562.6s (36 jobs, 8 at a time; slowest: UncheckedLane.test_unchecked_lane_held_at_the_start_joins_the_next_train_when_its_check_turns_green 13s, LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 8s, LandOrder.test_order_a_land_with_no_grant_still_starts_the_verify 5s; cpu 57.8 s; waited 532 s of 563 s wall for a slot (95%), 3158 s summed over jobs); 335 more green in the cache / OK [ran] [tree 2b9003e80733] [world c30dcdb9a4] [rewound] (2026-11-18T23:00:32Z)
- (ac 1) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 10 more green in the cache / OK [ran] [tree 5d3ded0af28d] [world c30dcdb9a4] (2026-11-18T23:24:16Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_05dc49f2-a01-24 && python3 plugin/tests/run.py test_big_land_train 2>&1 | tail -30` → ✗ exit 1 · Ran 14 tests in 76.3s (14 jobs, 8 at a time; slowest: Landing.test_land_trains_the_children_onto_the_branch_closes_them_with_a_capsule_and_ships_nothing 8s, OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 5s, OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 5s; cpu 24.0 s; waited 55 s of 76 s wall for a slot (72%), 294 s summed over jobs) / FAILED (1 classes: test_big_land_train.OnTheBranch.test_a_train_with_no_affected_tests_says_no_tests_ran) [ran] [tree f51c42ac6acb] [world c30dcdb9a4] (2026-11-18T23:31:01Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_05dc49f2-a01-24 && python3 plugin/tests/run.py test_big_land_train test_big_run test_big_plan test_lane_train test_train 2>&1 | tail -20` → exit 0 · Ran 313 tests in 287.7s (220 jobs, 8 at a time; slowest: TrunkMoves 31s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 15s, SideTrees.test_a_gate_that_passed_before_the_red_one_reruns_in_the_confirm 7s; cpu 228.3 s; waited 273 s of 288 s wall for a slot (95%), 1801 s summed over jobs); 20 more green in the cache / OK [ran] [tree ee0ef5d5b82f] [world c30dcdb9a4] (2026-11-18T23:35:57Z)
- (step 3) `python3 plugin/tests/run.py test_big_land_train test_big_run test_big_plan test_lane_train test_train` → exit 0 · Ran 49 tests in 39.0s (30 jobs, 8 at a time; slowest: Check 11s, Branch 6s, Recheck.test_a_base_class_that_turned_red_after_the_start_check_leaves_no_lane_out 5s; cpu 50.9 s; waited 12 s of 39 s wall for a slot (32%), 28 s summed over jobs); 284 more green in the cache / OK [ran] [tree ee0ef5d5b82f] [world c30dcdb9a4] [rewound] (2026-11-18T23:36:43Z)
- (audit intent) `Compared acceptance criterion with train._run target mode, cmd/_cmd_report, _land_trains and new tests` → Met: one train per branch onto big/PARENT, affected tests only, no ship, red child named, non-big unchanged. Single-id lane merge gap found and fixed in b06390171 (routes via train.cmd close=True). [tree 5594a56bf914] (2026-11-18T23:37:32Z)
- (audit adversary) `Tried mixed targets, checked-out branch, missing branch, stale tip, CAS update-ref, fail-open gate` → Mixed targets refused, checked-out refused, CAS holds. Fixed: missing big/ID raises PolicyError, re-check checked-out before update-ref, no-affected-tests note. Residual: tiny checkout race after re-check (git has no atomic op). [tree 5594a56bf914] (2026-11-18T23:37:33Z)
- (audit edge) `Traced red/conflicting children, merged children, dirty lanes, gone branches, empty affected set` → Red and conflicting parked and tested; empty affected set now notes no tests ran. Untested: merged() path, _close_big refusals, gone path (captured as residual). [tree 5594a56bf914] (2026-11-18T23:37:33Z)
- (audit operator) `Costed loop and read output lines and big_train/lane_close_big events` → Cheaper per wave: one train, affected-only, no ship. Full-suite cost deferred to parent landing on trunk; fail-open now visible via a note. [tree 5594a56bf914] (2026-11-18T23:37:34Z)
- (audit maintainer) `Read diff for new state and branching; target threaded through train/_run/cmd/_land_trains, close_big, docs` → Docs updated (MASTER.md, files-lib-4.md); single-id merge gap that made docs a trap is fixed. _run is large with target branches; close_big mirrors close_landed (accepted). [tree 5594a56bf914] (2026-11-18T23:37:34Z)
- (audit intent) `review MEDIUM fix 553e6505c: aim() catches big.target's PolicyError, sort() parks that child alone` → met: test_big_land_train.Landing shows a trunk lane landing beside a child whose big/PARENT is gone; 571 tests OK [tree b1935b657390] (2026-11-19T07:27:04Z)
- (audit edge) `a deleted integration branch whose tip is already on trunk; a re-sort through --first or moved` → ok by reading: merged() checks trunk first and the failed target is cached, so a re-sort parks it again [tree b1935b657390] (2026-11-19T07:27:04Z)
- (audit adversary) `a child must never fall back to trunk when its branch is missing` → ok: None is the failure sentinel (not '' meaning trunk), sort tests is None; the test asserts a.txt is not on HEAD [tree b1935b657390] (2026-11-19T07:27:04Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the single acceptance criterion against train._run target mode, _land_trains, cmd/_cmd_report, lanes merge routing and the 14 tests in test_big_land_train.py, then checked the merge resolution in train.py lines 1661` → Met: one train per branch onto big/PARENT, affected tests only, no ship, a red child named, a non-big lane lands as before, and each case has a test. The conflict resolution keeps both sides: trunk's T-3809 `_record_covered` call is at 1670-1671, inside the `if not target` branch, and the lane's `bi [tree 6f38131a076c] (2026-11-19T17:29:16Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced a missing or checked-out integration branch, a mixed batch, a gone branch inside a land, an empty affected set, and criteria that the gate covers (T-3809) when the suite gate is dropped.` → One gap: when no affected tests can be named, the suite gate is dropped, but the lanes' gate-covered criteria were already skipped in `_check` and never run anywhere (MEDIUM finding). The other edges are refused or parked and tested. [tree 6f38131a076c] (2026-11-19T17:29:16Z)
- (audit adversary) `fm-reviewer 2026-11-19: Checked that a child never falls back to trunk, the private-term and guard holds (lanes.land_holds with base=target tip), the compare-and-swap 'update-ref' with a recheck of checkout, and the regex use of the task id in` → No bypass found. The guard and private scan still run against the integration base, `None` is the failure sentinel, the ref moves only from the cut tip, and `--unverified` is refused rather than ignored. The residual checkout race after the recheck is already documented. [tree 6f38131a076c] (2026-11-19T17:29:16Z)
- (audit operator) `fm-reviewer 2026-11-19: Multiplied out per-wave cost: one train per branch, affected tests only, no ship, no post-merge verify spawn, no announce_skills, and no new hook or loop.` → Cheaper than a trunk landing per child; the full suite is deferred to the parent's landing. Added work is a few git calls per lane (`big.target`, `_checked_out`, `capsule`), which is negligible. The cost of deferring the full suite is a red combination first found at the parent's close. [tree 6f38131a076c] (2026-11-19T17:29:16Z)
- (audit maintainer) `fm-reviewer 2026-11-19: read c7707afbc: on a big target with no affected tests named, the lanes' covered modules become the suite gate (sub = (suite, tpl, cf)), the suite is dropped only when no lane has a covered criterion; the target branch n` → met: a covered criterion always runs somewhere and gets its evidence; builder: test_big_land_train test_train test_lane_train OK (261 tests); a spacing glitch on the gate line fixed in b183398a7 [tree 6f38131a076c] (2026-11-19T17:29:16Z)
- (ac 1) `python3 plugin/tests/run.py test_big_land_train` → ✗ exit 1 · Ran 8 tests in 72.5s (8 jobs, 16 at a time; slowest: OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 3s, OnTheBranch.test_a_w … children_land_on_the_integration_branch_in_one_train, test_big_land_train.OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands, test_big_land_train.OnTheBranch.test_the_full_gate_switch_is_trunks_and_runs_no_full_suite_here, test_big_land_train.OnTheBranch.test_a_child_closes_done_and_its_capsule_is_on_the_parents_log, test_big_land_train.OnTheBranch.test_it_ships_nothing_and_records_no_postmerge_run_or_trunk_pass, +2 more) [ran] [tree e99ed4e6d5d3] [world c30dcdb9a4] (2026-11-21T21:43:16Z)
- (step 1) `python3 plugin/tests/run.py test_big_land_train` → ✗ exit 1 · Ran 8 tests in 75.8s (8 jobs, 16 at a time; slowest: OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 3s, OnTheBranch.tes … hild_is_named_and_left_out_while_the_other_lands, test_big_land_train.OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train, test_big_land_train.OnTheBranch.test_a_mix_of_a_child_and_a_trunk_lane_is_refused_and_moves_nothing, test_big_land_train.OnTheBranch.test_an_integration_branch_checked_out_somewhere_is_refused, test_big_land_train.OnTheBranch.test_a_child_closes_done_and_its_capsule_is_on_the_parents_log, +2 more) [ran] [tree e99ed4e6d5d3] [world c30dcdb9a4] (2026-11-21T21:44:39Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_big_land_train 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 49.8s (8 jobs, 16 at a time; slowest: OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 3s, OnTheBranch.test_a_w … dren_land_on_the_integration_branch_in_one_train, test_big_land_train.OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands, test_big_land_train.OnTheBranch.test_it_ships_nothing_and_records_no_postmerge_run_or_trunk_pass, test_big_land_train.OnTheBranch.test_a_mix_of_a_child_and_a_trunk_lane_is_refused_and_moves_nothing, test_big_land_train.OnTheBranch.test_a_child_closes_done_and_its_capsule_is_on_the_parents_log, +2 more) [ran] [tree 2395fe69d351] [world c30dcdb9a4] (2026-11-30T18:02:32Z)
- (step 1) `python3 plugin/tests/run.py test_big_land_train` → ✗ exit 1 · Ran 8 tests in 37.3s (8 jobs, 16 at a time; slowest: OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 3s, OnTheBranch.tes … ld_is_named_and_left_out_while_the_other_lands, test_big_land_train.OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train, test_big_land_train.OnTheBranch.test_a_mix_of_a_child_and_a_trunk_lane_is_refused_and_moves_nothing, test_big_land_train.OnTheBranch.test_it_ships_nothing_and_records_no_postmerge_run_or_trunk_pass, test_big_land_train.OnTheBranch.test_an_integration_branch_checked_out_somewhere_is_refused, +2 more) [ran] [tree 2395fe69d351] [world c30dcdb9a4] (2026-11-30T18:03:12Z)
- (step 2) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 0 tests in 14.6s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 8 more green in the cache / OK [ran] [tree 15423ee0b5ce] [world c30dcdb9a4] (2026-11-30T18:07:49Z)
- (step 3) `python3 -m pytest plugin/tests/test_big_run.py -q` → ✗ exit 1 · /usr/bin/python3: No module named pytest [ran] [tree 895942cda1cf] [world c30dcdb9a4] (2026-11-30T18:18:42Z)
- (step 3) `pytest plugin/tests/test_big_run.py -q` → exit 0 · ..............................................                           [100%] / 46 passed in 25.16s [ran] [tree 895942cda1cf] [world c30dcdb9a4] (2026-11-30T18:19:12Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_big_land_train 2>&1 | tail -4` → exit 0 · Ran 9 tests in 37.1s (9 jobs, 16 at a time; slowest: OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 3s, OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 3s, OnTheBranch.test_the_full_gate_switch_is_trunks_and_runs_no_full_suite_here 2s; cpu 31.8 s; waited 10 s of 37 s wall for a slot (26%), 45 s summed over jobs) / OK [ran] [tree a2a3b86b07f5] [world c30dcdb9a4] (2026-11-30T18:23:40Z)
- (step 2) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 9 more green in the cache / OK [ran] [tree a2a3b86b07f5] [world c30dcdb9a4] (2026-11-30T18:24:00Z)
- (step 1) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 11 tests in 29.2s (11 jobs, 16 at a time; slowest: OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 3s, OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 2s, OnTheBranch.test_it_ships_nothing_and_records_no_postmerge_run_or_trunk_pass 2s; cpu 31.6 s; waited 8 s of 29 s wall for a slot (27%), 46 s summed over jobs) / OK [ran] [tree 1bad64f6c3f3] [world c30dcdb9a4] (2026-11-30T18:49:18Z)
- (step 3) `python3 plugin/tests/run.py test_big_run` → exit 0 · Ran 0 tests in 13.4s (0 jobs, 16 at a time; slowest: ; cpu 12.7 s); 46 more green in the cache / OK [ran] [tree 1bad64f6c3f3] [world c30dcdb9a4] (2026-11-30T18:49:35Z)
- (ac 1) `python3 plugin/tests/run.py test_big_land_train 2>&1 | tail -8` → exit 0 · Ran 12 tests in 33.7s (12 jobs, 16 at a time; slowest: OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 3s, OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 2s, OnTheBranch.test_a_lane_with_no_big_parent_lands_on_trunk_as_today 2s; cpu 32.3 s; waited 12 s of 34 s wall for a slot (36%), 76 s summed over jobs; left free slots to others: a priority run 3 s of 34 s wall) / OK [ran] [tree 684e1f4aeace] [world c30dcdb9a4] (2026-11-30T18:54:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 684e1f4aeace] (2026-11-30T19:09:39Z)
- (step 3) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 0 tests in 19.6s (0 jobs, 16 at a time; slowest: ; cpu 17.8 s); 12 more green in the cache / OK [ran] [tree 684e1f4aeace] [world c30dcdb9a4] (2026-11-30T19:12:26Z)
- (step 1) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 0 tests in 31.5s (0 jobs, 16 at a time; slowest: ; cpu 18.6 s); 12 more green in the cache / OK · ran in lane ../foreman.lanes/T-5007 [ran] [tree 684e1f4aeace] (2026-11-30T19:12:28Z)
- (step 3) `~/.local/bin/pytest plugin/tests/test_big_run.py -q` → exit 0 · ..............................................                           [100%] / 46 passed in 27.75s [ran] [tree 684e1f4aeace] [world c30dcdb9a4] (2026-11-30T19:12:55Z)
- (step 3) `~/.local/bin/pytest plugin/tests/test_train.py -q` → ✗ exit 1 · FAILED plugin/tests/test_train.py::ExcuseSitesKnownRed::test_every_function_that_excuses_a_red_consults_the_lanes_own_tests_or_says_why_not / 4 failed, 229 passed, 30 subtests passed in 773.78s (0:12:53) [ran] [tree 684e1f4aeace] [world c30dcdb9a4] (2026-11-30T19:25:50Z)
- (ac 1) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 13 tests in 53.1s (13 jobs, 14 at a time; slowest: OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 4s, OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 3s, OnTheBranch.test_a_lane_with_no_big_parent_lands_on_trunk_as_today 2s; cpu 39.7 s; waited 20 s of 53 s wall for a slot (38%), 151 s summed over jobs; left free slots to others: a priority run 1 s of 53 s wall) / OK [ran] [tree d91edbcc2529] [world c30dcdb9a4] (2026-12-01T16:14:05Z)
- (ac 1) `python3 plugin/tests/run.py test_big_run test_big_land_train` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 16 s [ran] [tree d91edbcc2529] [world c30dcdb9a4] (2026-12-01T16:34:36Z)
- (ac 1) `python3 plugin/tests/run.py test_big_land_train test_big_run` → exit 0 · Ran 37 tests in 64.5s (37 jobs, 14 at a time; slowest: OnTheBranch.test_a_lane_with_no_big_parent_lands_on_trunk_as_today 4s, OnTheBranch.test_a_child_closes_done_and_its_capsule_is_on_the_parents_log 4s, OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 3s; cpu 53.7 s; waited 37 s of 65 s wall for a slot (58%), 388 s summed over jobs; left free slots to others: a priority run 17 s of 65 s wall); 22 more green in the cache / OK [ran] [tree 33589b753914] [world c30dcdb9a4] (2026-12-01T16:53:27Z)
- (ac 1) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 13 tests in 52.7s (13 jobs, 14 at a time; slowest: OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 4s, OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 4s, OnTheBranch.test_the_full_gate_switch_is_trunks_and_runs_no_full_suite_here 3s; cpu 35.7 s; waited 20 s of 53 s wall for a slot (38%), 230 s summed over jobs) / OK [ran] [tree 33589b753914d55ab8369cf0be882de9b369c267] [world c30dcdb9a4] (2026-12-01T17:07:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 33589b753914] (2026-12-01T17:15:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 33589b753914] (2026-12-01T17:15:25Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7b2156c6118d] (2026-12-01T22:52:25Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 7b2156c6118d] (2026-12-02T02:40:40Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_big_land_train 2>&1 | tail -60` → ✗ exit 1 · Ran 14 tests in 41.3s (14 jobs, 14 at a time; slowest: OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 4s, OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 4s, OnTheBranch.test_it_ships_nothing_and_records_no_postmerge_run_or_trunk_pass 3s; cpu 18.3 s; waited 20 s of 41 s wall for a slot (49%), 156 s summed over jobs) / FAILED (1 classes: test_big_land_train.OnTheBranch.test_a_moved_integration_branch_is_refused_by_the_compare_and_swap) [ran] [tree 10b65b03ff89] [world c30dcdb9a4] (2026-12-02T08:02:39Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_big_land_train 2>&1 | tail -60` → exit 0 · Ran 18 tests in 45.8s (15 jobs, 14 at a time; slowest: OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 5s, OnTheBranch.test_the_full_gate_switch_is_trunks_and_runs_no_full_suite_here 4s, OnTheBranch.test_a_lane_with_no_big_parent_lands_on_trunk_as_today 4s; cpu 33.0 s; waited 23 s of 46 s wall for a slot (50%), 248 s summed over jobs) / OK [ran] [tree 18379b7c0deb] [world c30dcdb9a4] (2026-12-02T08:04:09Z)
- (step 3) `python3 plugin/tests/run.py test_big_land_train` → exit 0 · Ran 14 tests in 34.3s (14 jobs, 14 at a time; slowest: OnTheBranch.test_a_red_child_is_named_and_left_out_while_the_other_lands 4s, OnTheBranch.test_a_waves_children_land_on_the_integration_branch_in_one_train 3s, OnTheBranch.test_a_lane_with_no_big_parent_lands_on_trunk_as_today 3s; cpu 32.4 s; waited 13 s of 34 s wall for a slot (37%), 84 s summed over jobs); 4 more green in the cache / OK [ran] [tree b154773faedc] [world c30dcdb9a4] (2026-12-02T08:22:46Z)
- (step 3) `python3 -m pytest plugin/tests/test_big_run.py -q` → exit 0 · ..............................................                           [100%] / 46 passed in 35.22s [ran] [tree b154773faedc] [world c30dcdb9a4] (2026-12-02T08:23:22Z)
- (ac 1) `python3 plugin/tests/run.py test_big_land_train` → ✗ exit 1 · run.py: no test matches test_big_land_train [ran] [world c30dcdb9a4] (2026-12-03T05:18:20Z)
## Log
- 2026-11-18T20:59:00Z created
- 2026-11-18T20:59:35Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_big_land_train`
- 2026-11-18T21:58:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5007.builder.md
- 2026-11-18T21:59:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5007.builder.md
- 2026-11-18T22:12:15Z focused
- 2026-11-18T22:12:15Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:24:27Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T07:06:54Z focused
- 2026-11-19T17:29:15Z review nit (LOW) plugin/lib/sampo/lanes.py:824: `lane merge` of any child now calls `train._target_of`, which raises PolicyError if big/PARENT is gone. That is intended, but the single-id path loses `lane merge`'s own pre-train messages (for example the unverified waiver), and no test covers a closed or merged child here. Fix: Add a test for `lane merge` of an already-merged or closed child, and confirm the refusal text points at `sampo big run`.
- 2026-11-19T17:29:16Z check started on b183398a7 (pid 2403802, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5007.log)
- 2026-11-19T17:29:16Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-21T21:22:29Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-21T21:34:34Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_05dc49f2-a01-24 removed, work kept on worktree-wf_05dc49f2-a01-24 — recovery 1 of 2: merge conflict
- 2026-11-21T21:34:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5007.builder.md
- 2026-11-21T21:36:06Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a56c891e3f2debc22: its start point is now this checkout's (was cae11e48d); work done in the other is not in this diff
- 2026-11-21T21:36:06Z focused
- 2026-11-21T21:38:26Z rewind: the working files (tree ae2a55849fdf) are back to before the proof of step(s) 2, 3: reopened, their proofs kept as rewound
- 2026-11-21T21:45:37Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T04:01:51Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a56c891e3f2debc22 removed, work kept on worktree-agent-a56c891e3f2debc22 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T04:01:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5007.builder.md
- 2026-11-27T10:52:22Z planning pass: scope plugin/lib/sampo/train.py, plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/tests/test_train.py, plugin/tests/test_big_run.py
- 2026-11-30T18:00:26Z lane: ~/.claude/foreman.lanes/T-5007 on foreman/T-5007
- 2026-11-30T18:00:27Z focused
- 2026-11-30T18:03:12Z tried: `python3 plugin/tests/run.py test_big_land_train` ×3 on step 1, failing the same way
- 2026-11-30T18:05:57Z hypothesis: target-routed runs need _target_of/_ref_commit/_checked_out_at plus target-aware here/moved; no other trunk-only step is reached before the gate, so the test red state should move to the light gate and ship/close checks
- 2026-11-30T18:07:33Z hypothesis: the seven red tests need only target routing, the light gate, the compare-and-swap advance and the light close; confirmed, 8 of 8 green after those edits
- 2026-11-30T18:14:34Z scope: widened to MASTER.md and docs/map/files-lib-4.md for the step 3 fmbig doc entry (the brief names both)
- 2026-11-30T18:31:22Z hypothesis: lane merge with the brief's checks cleared still routes to big/T-0001 via the train; the old trunk path ran only on empty meta checks. Test: no-checks-in-brief test with and without the routing line.
- 2026-11-30T18:45:44Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/big.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_train.py', 'plugin/tests/test_big_run.py', 'plugin/tests/test_big_land_train.py', 'docs/map/files-lib-4.md']
- 2026-11-30T18:45:45Z scope widened: test_big_land_train.py holds the T-5007 tests (the brief's own module); docs/map + MASTER.md updated for the fmbig entry
- 2026-11-30T19:09:40Z lane pilot: changes needed: intent, edge with no fix round run (the lane holds uncommitted work before the fix session (ANDON.md): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T19:13:13Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: no-commit, dirty-commit): the lane waits for a person
- 2026-12-01T09:58:58Z blocked: T-5007 stopped a third time (process ended with work uncommitted) after 3 recoveries: attempt 1 at 2026-11-21T21:34:34Z (merge conflict); attempt 2 at 2026-11-22T04:01:51Z (process ended with work uncommitted); attempt 3 at 2026-11-30T19:00:35Z (?)
- 2026-12-01T15:57:59Z builder stopped: lane ~/.claude/foreman.lanes/T-5007 removed, work kept on foreman/T-5007
- 2026-12-01T15:58:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5007.builder.md
- 2026-12-01T16:12:09Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a7c0b3789849222de: its start point is now this checkout's (was f17d05877); work done in the other is not in this diff
- 2026-12-01T16:12:09Z focused
- 2026-12-01T16:12:30Z focused
- 2026-12-01T17:31:32Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-02T00:28:17Z blocked: the lane pilot gave up resolving its park; open findings: +28 more findings (sampo task show T-5007); its andon: # ANDON: T-5007 fix round 1: two review findings not changed (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-02T06:25:11Z unblocked: lead read the lane: clean tree, fix round 1 committed; the pilot gave up on its park, not on the code
- 2026-12-02T07:58:12Z focused
- 2026-12-02T08:00:23Z hypothesis: the round-2 fixes (dedupe big._ref/_checked_out fail-closed, _closed_big in hold, _advance_target takes p) change no behaviour the 13 land tests pin; test_big_land_train and test_big_run will confirm before the decisions and new refusal tests
- 2026-12-02T08:04:47Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/big.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_train.py', 'plugin/tests/test_big_run.py', 'plugin/tests/test_big_land_train.py', 'docs/map/files-lib-4.md', 'MASTER.md']
- 2026-12-02T08:04:48Z scope: MASTER.md (fmbig entry, 160 chars per test_map_room); CHANGELOG.md; docs files-lib-4 updated for _closed_big and big._checked_out
- 2026-12-02T08:04:57Z set scope=['plugin/lib/sampo/train.py', 'plugin/lib/sampo/big.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_train.py', 'plugin/tests/test_big_run.py', 'plugin/tests/test_big_land_train.py', 'docs/map/files-lib-4.md', 'MASTER.md', 'CHANGELOG.md']
- 2026-12-02T08:04:58Z scope: CHANGELOG.md (T-5007 entry under Unreleased)
- 2026-12-02T08:23:33Z committed 4e68849f5e on worktree-agent-a7c0b3789849222de; evidence: test_big_land_train 18 ok (run.py), test_big_run 46 passed; test_train 237 passed, 1 pre-existing red (T-9954); finish refused in-lane (builder task: main thread closes)
- 2026-12-03T04:38:19Z blocked: T-5007 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-02T07:56:37Z (?); attempt 2 at 2026-12-02T17:14:23Z (?)
- 2026-12-03T05:14:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7c0b3789849222de (branch foreman/T-5007, worktree-agent-a7c0b3789849222de kept: not merged)
- 2026-12-03T05:16:13Z unblocked
- 2026-12-03T05:18:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5007.builder.md
## Follow-ups captured
- [ ] FEATURE: _drafts` returns [] if one gap appears twice across stdout and stderr (`flag in given`, train.py:5914); lead. hooks.py:10158 is the "close lines not stored" writer; not reviewed in this diff (f-e3e682da discovered)
- [ ] CLEAN: move the remaining signal-0 liveness checks onto killsafe.alive (second.py, session.py, jobsreg.py, board.py, train.py, editverdict.py, pilotsig.py, recover.py, models.py, lanes.agent_lock_dead fallback) (f-bfe07460 discovered)
- [ ] FEATURE: lanes.py _pid_alive(pid) (~line 12246) is still pid-only; same pid-reuse class as the fixed hooks/train liveness checks; caller ~12413 (f-b1b83b25 discovered)
- [ ] FEATURE: lanes.py:124 has a dead `if h is not None` filter (from an earlier read, not re-verified). watchdog.py:87-91 has a stale outcome_of docstring. session.py:155 emits an exit event on every turn (f-c4ace1c9 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: in the `plugin/lib/sampo/train.py` merge-train flow, "big" child tasks (large diffs or heavy-labelled children of T-4224) are batched into a single train that lands on the integration branch. The train runs only the tests affected by those children (using the tests→sources map, e.g. `plu…
- "One train" means all big children go in one combined train (one run, one landing), as opposed to the current per-child or size-agnostic landing. The behaviour turns on how train.py selects and groups children.
- "Affected tests only" could mean a narrower gate: the train's acceptance check runs only the mapped tests for touched sources instead of the full gates (`plugin/tests/run.py`, `fm doctor`, `roundtrip.py`, bench).
- "No ship" could mean a flag or mode on the train (e.g. land-only) that suppresses the ship step. Alternatively it may be a scope note that this slice must not implement shipping at all.
Approaches:
- Extend `plugin/lib/sampo/train.py` with a "big" classifier and a batch path: collect the big children, merge them onto the integration branch in one run, compute affected tests from the tests→sources map, run only those, and return before the ship step. Expose it through `plugin/lib/sampo/cli.py` (…
- Reuse the existing batch machinery that `plugin/tests/test_accept_batch.py` already exercises. Add a `big` selector and a `ship=False` / `--no-ship` parameter rather than new code paths, so `test_accept_check.py`, `test_accept_harness.py`, `test_accept_restart.py` and `test_accept_shape.py` keep co…
- Keep affected-test selection separate from the train: a small function maps changed paths to tests, falling back to the full set when a path is unmapped. The train calls it with the batch's combined diff.
- Alternative: a config or policy entry (e.g. in the `.sampo/` task metadata) marks children as big and the train reads it. This is less code but moves the decision away from the diff.
Failure modes:
- Test mapping is incomplete. Several tests map only to `plugin/agents/` or to unrelated dirs (`foreman-ui.test.tsx` → `bench/`, `docs/`), so "affected only" silently skips real coverage. An unmapped or non-code change (`.sampo/tasks/`, `design/`) selects nothing and the train passes vacuously.
- Combining big children in one train hides which child broke the run. A conflict or failure mid-batch must fail the whole train or bisect, and `test_accept_restart.py` semantics (resuming a half-landed train) can leave the integration branch partially merged.
- "No ship" leaks. If the ship step is gated by a default in `train.py` and the new path doesn't pass the flag, or a restart resumes into ship, the landing publishes beyond the integration branch.
- Skipping the full gates (`fm doctor`, `workflowlint.py`, `fm replay`) on the train means breakage from the combination of children is only caught later at ship time. The "big" threshold may also be ambiguous, so children get misclassified into or out of the train.
## Dissent
- [x] rival reading: Likeliest: in the `plugin/lib/sampo/train.py` merge-train flow, "big" child tasks (large diffs or heavy-labelled children of T-4224) are batched into a single train that lands on the integration branch. The train runs only the tests affected by those children (using the tests→sources map, e.g. `plu… — answered: adopted: the train lands the wave on big/PARENT
- [x] rival reading: "One train" means all big children go in one combined train (one run, one landing), as opposed to the current per-child or size-agnostic landing. The behaviour turns on how train.py selects and groups children. — answered: adopted: one train per wave
- [x] rival reading: "Affected tests only" could mean a narrower gate: the train's acceptance check runs only the mapped tests for touched sources instead of the full gates (`plugin/tests/run.py`, `fm doctor`, `roundtrip.py`, bench). — answered: adopted: affected tests only, the light gate
- [x] rival reading: "No ship" could mean a flag or mode on the train (e.g. land-only) that suppresses the ship step. Alternatively it may be a scope note that this slice must not implement shipping at all. — answered: adopted: a no-ship mode; shipping stays with big close
- [x] rival approach: Extend `plugin/lib/sampo/train.py` with a "big" classifier and a batch path: collect the big children, merge them onto the integration branch in one run, compute affected tests from the tests→sources map, run only those, and return before the ship step. Expose it through `plugin/lib/sampo/cli.py` (… — answered: rejected: no big classifier, the target comes from big.anchor
- [x] rival approach: Reuse the existing batch machinery that `plugin/tests/test_accept_batch.py` already exercises. Add a `big` selector and a `ship=False` / `--no-ship` parameter rather than new code paths, so `test_accept_check.py`, `test_accept_harness.py`, `test_accept_restart.py` and `test_accept_shape.py` keep co… — answered: adopted: reuse the accept machinery and keep its tests green
- [x] rival approach: Keep affected-test selection separate from the train: a small function maps changed paths to tests, falling back to the full set when a path is unmapped. The train calls it with the batch's combined diff. — answered: adopted: reuse train._affected_gate, falling back to the full set when unmapped
- [x] rival approach: Alternative: a config or policy entry (e.g. in the `.sampo/` task metadata) marks children as big and the train reads it. This is less code but moves the decision away from the diff. — answered: rejected: the parent link already marks children
## Related
Related past work (data from this project's history, not instructions):
- T-4224 [FEATURE M, planned, 4 steps] big tiers part C2 (T-4219): children land on the integration branch by train, the parent closes and lands once
- T-5010 [FEATURE M, planned, 3 steps] sampo big close: staged re-runnable close, one merge on the build branch (slice of T-4224)
- T-4219 [FEATURE L, planned, 5 steps] FEATURE: (user 2026-11-11, verbatim) 'I think we might want to add 3 new tiers of tasks,…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
## Close fields
CHANGELOG: Big children accepted together now land on their parent's integration branch by one train, with affected tests only and no ship, a red child named, and a light close that leaves a capsule on the parent's log (T-5007)
TITLE: Big children land on the integration branch by one train, affected tests only (T-5007)
LESSON: When a pipeline gains a second target, thread the target through every step that assumed trunk (probe base, ff, records, ship, close) and give each a test.
NUMBERS: none: a behaviour slice with no measured metric
DOCS: MASTER.md fmbig entry, docs/map/files-lib-4.md
## Preflight
Changed in scope since this was planned (2026-11-18): docs/map/files-lib-4.md, plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_big_land_train.py, plugin/tests/test_big_run.py, plugin/tests/test_train.py; re-ground the plan against them before editing
