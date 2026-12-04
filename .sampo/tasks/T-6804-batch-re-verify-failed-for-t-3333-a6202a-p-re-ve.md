---
id: T-6804
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/reverify.py, plugin/lib/fmreverify.py, plugin/tests/test_verify_check.py]
depends_on: [T-3082, T-3333, T-3454, T-3929, T-4062, T-5997, T-6011]
source: discovered
created: 2026-11-26T01:51:27Z
updated: 2026-11-28T16:04:06Z
asked: derived
batch: [T-5489, T-5490, T-5491, T-5492, T-5801, T-5804, T-6245, T-6301]
inferred_deps: [T-6184]
inferred_why: T-6184: named in its request
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_verify_check.py -q, python3 -m pytest plugin/tests/test_verifying.py -q]
base: f0c3c405f3065c832aded13899bac4434b16cdeb
base_tree: 3947cb67dd4f77a9aa1a0ad9a9235919dfb466dc
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T12:41:20Z
plan0_scope: [plugin/lib/sampo/reverify.py, plugin/lib/fmreverify.py, plugin/tests/test_verify_check.py]
base_note: Calibration: this plan states Choice 65% where FIX M closes (380) held on the first finish 90% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: 1cb69883dba7
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T13:14:25Z
returned_tip: fe06258940cc920ade2e30f6604f795ee19fd3c3
pilot_for: 2026-11-28T13:14:25Z
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied again, s
pilot_done_at: 2026-11-28T15:56:21Z
pilot_exc_tip: fe06258940cc920ade2e30f6604f795ee19fd3c3
pilot_exc_tries: 3
pilot_outcome: exception
pilot_done_for: 2026-11-28T13:14:25Z
pilot_done_tip: fe06258940cc920ade2e30f6604f795ee19fd3c3
lane_stop: merged 2026-11-28T16:04:04Z
---
# Batch: Re-verify failed for T-3333 (a6202a): p…; Re-verify failed for T-3929 (7e0bbb): p…; Re-verify failed for T-3929 …
## Raw request
> T-5489: Re-verify failed for T-3333 (a6202a): python3 plugin/tests/run.py test_kalevala (now ✗ exit 1 · Ran 23 tests in 25.6s (3 jobs, 16 at a time; slowest: Landed 6s, KalevalaCapabilities 2s, KalevalaBirths 2s; cpu 13.7 s; waited 6 s of 26 s wall for a slot (22%), 11 s summed over jobs); 137 more green in the cache / FAILED (1 c…; queued by 8e709c079… KalevalaWatch's unreadable tower is a gen folder this user can't list: a list as a train id no longer crashes the reade…)
> T-5490: Re-verify failed for T-3929 (7e0bbb): python3 plugin/tests/run.py test_night… (now ✗ exit 1 · Ran 50 tests in 40.8s (16 jobs, 16 at a time; slowest: Landed 5s, KalevalaNight 3s, NightInstall.test_night_doctor_names_staged_timers_waiting_and_units_of_another_home 2s; cpu 21.5 s; waited 7 s of 41 s wall for a slot (18%), 6…; queued by 8e709c079… KalevalaWatch's unreadable tower is a gen folder this user can't list: a list as a train id no longer crashes the reade…)
> T-5491: Re-verify failed for T-3929 (f9672c): python3 plugin/tests/run.py test_night (now ✗ exit 1 · Ran 14 tests in 12.9s (4 jobs, 16 at a time; slowest: KalevalaNight 2s, GuardCases 0s, Draft 0s; cpu 9.3 s); 86 more green in the cache / FAILED (1 classes: test_night.KalevalaNight); queued by 8e709c079… KalevalaWatch's unreadable tower is a gen folder this user can't list: a list as a train id no longer crashes the reade…)
> T-5492: Re-verify failed for T-3082 (140658): python3 plugin/tests/run.py test_kalevala test_night (now ✗ exit 1 · Ran 42 tests in 33.5s (21 jobs, 16 at a time; slowest: Landed 5s, NightTimers 3s, KalevalaNight 3s; cpu 23.6 s; waited 9 s of 34 s wall for a slot (27%), 97 s summed over jobs); 220 more green in the cache / FAILED (2 classes: t…; queued by 8e709c079… KalevalaWatch's unreadable tower is a gen folder this user can't list: a list as a train id no longer crashes the reade…)
> T-5801: Re-verify failed for T-4062 (99a190): python3 plugin/tests/run.py test_lane_land (now ✗ exit 1 · Ran 13 tests in 23.0s (5 jobs, 16 at a time; slowest: CloseFields 4s, ShipDirectCommits 2s, PushHold 0s; cpu 20.3 s; left free slots to others: a priority run 1 s of 23 s wall); 59 more green in the cache / FAILED (1 classes: te…; queued by d5bd27ca9… The panels help counts 29 kinds (T-3737))
> T-5804: Re-verify failed for T-3454 (8ba10a): python3 plugin/tests/run.py test_cli… (now ✗ exit 1 · Ran 40 tests in 107.6s (20 jobs, 16 at a time; slowest: BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 5s, TaskErgonomics 5s, Journey 2s; cpu 44.8 s; waited 72 s of 108 s wall for a slot (67%), 406 s summ…; queued by aa6bace68… Board bigs_more joins the test part set, is kept 5 s and documented (T-5027))
> T-6245: Re-verify failed for T-6011 (ffec72): python3 plugin/tests/run.py test_lanepilot… (now ✗ exit 1 · Ran 35 tests in 25.7s (10 jobs, 16 at a time; slowest: LensDepth 5s, Hardened 3s, SpendCap 3s; cpu 36.6 s); 365 more green in the cache / FAILED (1 classes: test_pilotsig.KillGroupPid); queued by 18c8429ee… Reviewer effort lifts one level once a low-effort review class escapes more than its earlier reviews (T-6165))
> T-6301: Re-verify failed for T-5997 (b1a2dc): python3 plugin/tests/run.py… (now ✗ exit 1 · not run class: test_smith_budget.Looking.test_looking_a_read_and_a_search_count_as_before / not run class: test_smith_budget.Carry.test_carry_turns_running_out_with_edits_in_the_tree_carries_on_once; queued by b95de0119… The stale-runner sweep signals a runner by its start-time record, as killpg_other (T-6184))
## Interpretation
Reading 1: do T-5489, T-5490, T-5491, T-5492, T-5801, T-5804, T-6245, T-6301 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6804. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5489: Re-verify failed for T-3333 (a6202a): python3 plugin/tests/run.py test_kalevala works — verify with `python3 plugin/tests/run.py test_kalevala`
- [x] T-5490: Re-verify failed for T-3929 (7e0bbb): python3 plugin/tests/run.py test_night… works — verify with `python3 plugin/tests/run.py test_night`
- [x] T-5491: Re-verify failed for T-3929 (f9672c): python3 plugin/tests/run.py test_night works — verify with `python3 plugin/tests/run.py test_night`
- [x] T-5492: Re-verify failed for T-3082 (140658): python3 plugin/tests/run.py test_kalevala test_night works — verify with `python3 plugin/tests/run.py test_kalevala test_night`
- [x] T-5801: Re-verify failed for T-4062 (99a190): python3 plugin/tests/run.py test_lane_land works — verify with `python3 plugin/tests/run.py test_lane_land`
- [x] T-5804: Re-verify failed for T-3454 (8ba10a): python3 plugin/tests/run.py test_cli… works — verify with `python3 plugin/tests/run.py test_cli`
- [x] T-6245: Re-verify failed for T-6011 (ffec72): python3 plugin/tests/run.py test_lanepilot… works — verify with `python3 plugin/tests/run.py test_lanepilot`
- [x] T-6301: Re-verify failed for T-5997 (b1a2dc): python3 plugin/tests/run.py… works — verify with `python3 plugin/tests/run.py test_smith_budget`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run the eight failing test modules, read each failure, and fix the cause in the code they cover; likely outcome: the named tests pass in one gate run. 2. do less: fix only the test modules named in the eight task lines and skip others that share the same cause; fails if: another module fails with the same error after the fix. 3. do more: rewrite the affected test fixtures to match current behavior, whether or not the code is wrong; fails if: a real regression is hidden by an edited expectation. Choice 1 (65%): the failures come from the code under test and must be fixed there, but the exact causes are not visible in the brief, so the certainty is limited until each failure is read. Test names for T-6245 and T-6301 are placeholders to confirm against plugin/tests.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/reverify.py, plugin/lib/fmreverify.py, plugin/tests/test_verify_check.py.
## Execution prompt
## Steps
1. [x] T-5489: Re-verify failed for T-3333 (a6202a): python3 plugin/tests/run.py test_kalevala
2. [x] T-5490: Re-verify failed for T-3929 (7e0bbb): python3 plugin/tests/run.py test_night…
3. [x] T-5491: Re-verify failed for T-3929 (f9672c): python3 plugin/tests/run.py test_night
4. [x] T-5492: Re-verify failed for T-3082 (140658): python3 plugin/tests/run.py test_kalevala test_night
5. [x] T-5801: Re-verify failed for T-4062 (99a190): python3 plugin/tests/run.py test_lane_land
6. [x] T-5804: Re-verify failed for T-3454 (8ba10a): python3 plugin/tests/run.py test_cli…
7. [x] T-6245: Re-verify failed for T-6011 (ffec72): python3 plugin/tests/run.py test_lanepilot…
8. [x] T-6301: Re-verify failed for T-5997 (b1a2dc): python3 plugin/tests/run.py…
## Resume here
## Docs impact
none: test-only isolation fix; no doc describes the land test setup
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 173 tests in 39.1s (20 jobs, 16 at a time; slowest: KalevalaStep 21s, KalevalaFleet 6s, KalevalaWatch 6s; cpu 48.1 s) / OK [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:42:21Z)
- (step 2) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 72 tests in 18.8s (31 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 5s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 5s, KalevalaNight 3s; cpu 44.4 s); 13 more green in the cache; joined 1 class from a run beside this one (test_night.NightLong: 14 of this run's tests) / OK [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:42:43Z)
- (step 3) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 19 tests in 14.1s (6 jobs, 16 at a time; slowest: NightLong 1s, GuardCases 0s, Draft 0s; cpu 14.9 s); 80 more green in the cache / OK [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:42:57Z)
- (step 4) `python3 plugin/tests/run.py test_kalevala test_night` → exit 0 · Ran 5 tests in 9.1s (5 jobs, 16 at a time; slowest: GuardCases 0s, Draft 0s, CliTest 0s; cpu 9.6 s); 267 more green in the cache / OK [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:43:07Z)
- (step 5) `python3 plugin/tests/run.py test_lane_land` → ✗ exit 1 · Ran 123 tests in 53.5s (115 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 29s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 12s, Land.test_ships_after_each_train 11s; cpu 288.9 s; waited 36 s of 54 s wall for a slot (68%), 248 s summed over jobs; left free slots to others: a priority run 2 s of 54 s wall) / FAILED (1 classes: test_lane_land.Land.test_a_refused_leftover_is_tried_once_per_land_until_its_brief_changes) [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:44:01Z)
- (step 6) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 208 tests in 31.5s (156 jobs, 16 at a time; slowest: CliPlanner 5s, StateViews 4s, Checks.test_the_suite_gate_deadline_scales_with_load_and_a_timeout_names_both 3s; cpu 109.1 s; waited 13 s of 32 s wall for a slot (40%), 87 s summed over jobs; left free slots to others: a priority run 2 s of 32 s wall) / OK [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:44:34Z)
- (step 7) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 357 tests in 68.9s (299 jobs, 16 at a time; slowest: Unparsed 6s, FixRoundLenses 6s, SweepParallel.test_a_child_ending_frees_its_slot_for_a_lane_returned_at_once 4s; cpu 395.8 s; waited 55 s of 69 s wall for a slot (79%), 432 s summed over jobs; left free slots to others: a priority run 3 s of 69 s wall); 142 more green in the cache / OK [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:45:43Z)
- (step 8) `python3 plugin/tests/run.py test_b1a2dc` → ✗ exit 1 · run.py: no test matches test_b1a2dc [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:45:45Z)
- (step 8) `python3 plugin/tests/run.py test_smith_budget` → exit 0 · Ran 15 tests in 39.1s (15 jobs, 16 at a time; slowest: Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 7s, Carry.test_carry_the_second_run_out_stops_as_before_and_says_what_is_left 7s, Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 7s; cpu 83.9 s; waited 18 s of 39 s wall for a slot (47%), 133 s summed over jobs; left free slots to others: a priority run 2 s of 39 s wall) / OK [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:46:32Z)
- (step 5) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 35 tests in 28.1s (33 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 13s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 10s, Land.test_first_puts_lanes_ahead_and_a_running_land_takes_them_at_its_next_train 9s; cpu 108.1 s; waited 11 s of 28 s wall for a slot (38%), 74 s summed over jobs; left free slots to others: a priority run 1 s of 28 s wall); 88 more green in the cache / OK [ran] [tree c7d1eb19ba16] [world c30dcdb9a4] (2026-11-28T12:47:14Z)
- (step 5) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 121 tests in 121.9s (110 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 34s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 15s, Land.test_ships_after_each_train 14s; cpu 304.6 s; waited 75 s of 122 s wall for a slot (62%), 790 s summed over jobs); 6 more green in the cache / OK [ran] [tree 4040a08f9985] [world c30dcdb9a4] (2026-11-28T12:58:37Z)
- (step 5) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 121 tests in 108.7s (111 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 33s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 15s, Land.test_ships_after_each_train 15s; cpu 302.5 s; waited 88 s of 109 s wall for a slot (81%), 886 s summed over jobs); 6 more green in the cache / OK [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:02:06Z)
- (audit intent) `sampo:fm-reviewer, intent lens` → The one-line reset fixes the land-test leak. Its intent finding (seven modules still red) came from the brief's stale 'now ✗' text; the current runs record steps 1-8 OK. The T-6301 command named a nonexistent module and is corrected to test_smith_budget. [tree ace5aaa70a82] (2026-11-28T13:07:01Z)
- (audit adversary) `sampo:fm-reviewer, adversary lens` → No destructive sink in the diff: a test-only setUp line. The kill paths in pilotsig.py refuse non-int pids via killsafe. [tree ace5aaa70a82] (2026-11-28T13:07:02Z)
- (audit intent) `sampo:fm-reviewer afa9b9bab51ec2061` → approve, 0 findings [tree ace5aaa70a82] (2026-11-28T13:08:16Z)
- (audit adversary) `sampo:fm-reviewer afa9b9bab51ec2061` → approve, 0 findings [tree ace5aaa70a82] (2026-11-28T13:08:16Z)
- (audit intent) `sampo:fm-reviewer, intent lens, final diff` → ok: the reset and the cleanup restore train._own around each LandCase test; the stale 'now ✗' brief text is not a finding [tree ace5aaa70a82] (2026-11-28T13:08:20Z)
- (audit adversary) `sampo:fm-reviewer, adversary lens, final diff` → ok: no kill, remove or reset sink; the kill paths refuse non-int pids [tree ace5aaa70a82] (2026-11-28T13:08:21Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 1 tests in 19.5s (1 jobs, 16 at a time; slowest: CloseWithoutKalevala 1s; cpu 18.4 s); 172 more green in the cache / OK [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:12:11Z)
- (ac 2) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 36 tests in 33.8s (17 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 5s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 5s, NightTimers 3s; cpu 42.9 s; waited 12 s of 34 s wall for a slot (35%), 78 s summed over jobs); 73 more green in the cache / OK [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:12:11Z)
- (ac 3) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 36 tests in 33.8s (17 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 5s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 5s, NightTimers 3s; cpu 42.9 s; waited 12 s of 34 s wall for a slot (35%), 78 s summed over jobs); 73 more green in the cache / OK [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:12:11Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala test_night` → exit 0 · Ran 3 tests in 15.3s (3 jobs, 16 at a time; slowest: GuardCases 0s, Draft 0s, ScoutDrive 0s; cpu 14.7 s); 279 more green in the cache / OK [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:12:11Z)
- (ac 5) `python3 plugin/tests/run.py test_lane_land` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T13:02:06Z [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:12:11Z)
- (ac 6) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 171 tests in 52.6s (91 jobs, 16 at a time; slowest: CaptureAndIntake 7s, AuditPrep 7s, CliPlanner 6s; cpu 109.6 s; waited 19 s of 53 s wall for a slot (36%), 156 s summed over jobs); 105 more green in the cache / OK [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:12:11Z)
- (ac 7) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 357 tests in 91.1s (243 jobs, 16 at a time; slowest: FixRoundLenses 7s, OneRound 7s, Busy 6s; cpu 382.6 s; waited 69 s of 91 s wall for a slot (76%), 667 s summed over jobs); 142 more green in the cache / OK [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:12:11Z)
- (ac 8) `python3 plugin/tests/run.py test_b1a2dc` → ✗ exit 1 · run.py: no test matches test_b1a2dc [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:12:11Z)
- (ac 8) `python3 plugin/tests/run.py test_smith_budget` → exit 0 · Ran 15 tests in 61.6s (15 jobs, 16 at a time; slowest: Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 7s, Carry.test_carry_the_second_run_out_stops_as_before_and_says_what_is_left 7s, Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 7s; cpu 85.5 s; waited 38 s of 62 s wall for a slot (62%), 303 s summed over jobs; left free slots to others: a priority run 18 s of 62 s wall) / OK [ran] [tree ace5aaa70a82] [world c30dcdb9a4] (2026-11-28T13:13:27Z)
- (audit self) `fm-reviewer intent + adversary on the final diff: ok; steps 1-8 OK on this tree (test_lane_land 121 tests OK via run.py; sequential module OK)` → no findings [tree ace5aaa70a82] (2026-11-28T13:13:35Z)
- (audit self) `fm-reviewer intent + adversary on the final diff: ok; steps 1-8 OK on this tree (test_lane_land 121 tests OK via run.py; sequential module OK)` → no findings [tree ace5aaa70a82] (2026-11-28T13:13:52Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → exit 0 · Ran 1 tests in 18.8s (1 jobs, 16 at a time; slowest: CloseWithoutKalevala 1s; cpu 18.1 s); 172 more green in the cache / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:20:44Z)
- (ac 2) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 36 tests in 29.7s (17 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 5s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 5s, NightInstall 3s; cpu 43.1 s; waited 8 s of 30 s wall for a slot (28%), 68 s summed over jobs); 73 more green in the cache / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:20:44Z)
- (ac 3) `python3 plugin/tests/run.py test_night` → exit 0 · Ran 3 tests in 15.5s (3 jobs, 16 at a time; slowest: GuardCases 0s, ScoutDrive 0s, Draft 0s; cpu 14.7 s); 106 more green in the cache / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:20:44Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala test_night` → exit 0 · Ran 3 tests in 15.8s (3 jobs, 16 at a time; slowest: GuardCases 0s, Draft 0s, ScoutDrive 0s; cpu 14.9 s); 279 more green in the cache / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:20:44Z)
- (ac 5) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 118 tests in 79.9s (110 jobs, 16 at a time; slowest: RestartClose.test_restart_close_a_new_land_queues_every_leftover_after_its_first_train_not_before_it 33s, Land.test_ships_after_each_train 13s, SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 13s; cpu 301.4 s; waited 52 s of 80 s wall for a slot (65%), 409 s summed over jobs); 9 more green in the cache / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:20:44Z)
- (ac 6) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 170 tests in 52.7s (135 jobs, 16 at a time; slowest: StateViews 4s, CliPlanner.test_cli_planner_plans_read_only_and_the_model_does_the_steps 4s, DecisionsResearchSelf 4s; cpu 117.9 s; waited 18 s of 53 s wall for a slot (35%), 167 s summed over jobs); 106 more green in the cache / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:20:44Z)
- (ac 7) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 357 tests in 110.1s (306 jobs, 16 at a time; slowest: SweepParallel.test_a_child_ending_frees_its_slot_for_a_lane_returned_at_once 4s, ChangesNeeded 4s, EffortByStep 4s; cpu 411.7 s; waited 88 s of 110 s wall for a slot (80%), 890 s summed over jobs); 142 more green in the cache / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:20:44Z)
- (ac 8) `python3 plugin/tests/run.py test_smith_budget` → exit 0 · Ran 15 tests in 47.6s (15 jobs, 16 at a time; slowest: Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 8s, Carry.test_carry_the_second_run_out_stops_as_before_and_says_what_is_left 8s, Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 8s; cpu 89.0 s; waited 16 s of 48 s wall for a slot (33%), 107 s summed over jobs) / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:20:44Z)
- (ac 1) `python3 plugin/tests/run.py test_kalevala` → exit 0 · reused: passed on this lane tree before (1cb69883d) [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:21:51Z)
- (ac 2) `python3 plugin/tests/run.py test_night` → exit 0 · reused: passed on this lane tree before (1cb69883d) [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:21:51Z)
- (ac 3) `python3 plugin/tests/run.py test_night` → exit 0 · reused: passed on this lane tree before (1cb69883d) [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:21:51Z)
- (ac 4) `python3 plugin/tests/run.py test_kalevala test_night` → exit 0 · reused: passed on this lane tree before (1cb69883d) [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:21:51Z)
- (ac 5) `python3 plugin/tests/run.py test_lane_land` → exit 0 · reused: passed on this lane tree before (1cb69883d) [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:21:51Z)
- (ac 6) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 0 tests in 84.9s (96 jobs, 16 at a time; slowest: ; cpu 28.6 s; waited 43 s of 85 s wall for a slot (50%), 130 s summed over jobs); 106 more green in the cache; joined 32 classes from a run beside this one (test_cli.AffectedPairs, test_cli.AskClosed, test_cli.AuditPrep, +29 more: 170 of this run's tests) / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:21:51Z)
- (ac 7) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 79 tests in 94.3s (306 jobs, 16 at a time; slowest: EffortByStep 11s, WalkAndLinks 11s, DrySweep 10s; cpu 108.4 s; waited 49 s of 94 s wall for a slot (52%), 519 s summed over jobs); 142 more green in the cache; joined 43 classes from a run beside this one (test_lanepilot.ChangesNeeded, test_lanepilot.DefaultRound, test_lanepilot.DeferAfterCap, +40 more: 278 of this run's tests) / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:21:51Z)
- (ac 8) `python3 plugin/tests/run.py test_smith_budget` → exit 0 · Ran 15 tests in 69.3s (15 jobs, 16 at a time; slowest: Progress.test_progress_the_t4151_shape_is_forced_to_run_the_test_then_to_edit_the_source 22s, Looking.test_looking_a_run_of_the_test_after_an_edit_resets_the_count 21s, Progress.test_progress_a_failed_forced_turn_gives_half_the_budget_back_so_a_diagnosis_is_not_cut 19s; cpu 95.0 s; waited 20 s of 69 s wall for a slot (29%), 118 s summed over jobs) / OK [ran] [tree 1cb69883dba7be9027172af381dd932fa70eb9ee] [world c30dcdb9a4] (2026-11-28T13:21:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1cb69883dba7] (2026-11-28T15:56:20Z)
## Log
- 2026-11-26T01:51:27Z created
- 2026-11-28T12:41:04Z planning pass: wrote approach, criteria from one model call
- 2026-11-28T12:41:16Z planning pass: scope plugin/lib/sampo/reverify.py, plugin/lib/fmreverify.py, plugin/tests/test_verify_check.py
- 2026-11-28T12:41:19Z lane: ~/.claude/foreman.lanes/T-6804 on foreman/T-6804
- 2026-11-28T12:41:20Z focused
- 2026-11-28T12:41:20Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T12:41:31Z focused
- 2026-11-28T12:56:34Z scope widened: plugin/tests/test_lane_land.py: LandCase.setUp resets train._own (the close-commit clock) so a close that let go within 2 s of an earlier test cannot leak into this one; step 5's flakes came from that leak (sequential run failed RestartClose's _own_closer assertion; parallel run failed the refused-leftover retry count)
- 2026-11-28T13:12:16Z criterion 8 verify: `python3 plugin/tests/run.py test_b1a2dc` → `python3 plugin/tests/run.py test_smith_budget`
- 2026-11-28T13:13:55Z affected tests waived: a sampo run worker never runs the full gate here: sampo run runs it once at the lane merge; this diff is test-only in test_lane_land.py, whose own 121 tests pass
- 2026-11-28T13:13:58Z done
- 2026-11-28T13:14:08Z committed 453c6f74ad (2 files)
- 2026-11-28T13:14:25Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T14:03:05Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T14:53:05Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T15:56:21Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied again, s
- 2026-11-28T16:04:04Z merged foreman/T-6804 in merge train
- 2026-11-28T16:04:06Z lane removed: ~/.claude/foreman.lanes/T-6804
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, blocked, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesso…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6748 [CLEAN M, blocked, 3 steps] Batch: CLEAN: the friction digest carries nois…; CLEAN: plugin/tests/run.py joins anothe…; CLEAN: panelkit's layers kin… — lesson: a r…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Why not caught
a sequential run of test_lane_land (python3 -m unittest test_lane_land) fails RestartClose on the leak; run.py's parallel split does not
## Lessons
- Land tests share train._own (a close-commit clock) across tests in one process: a test reading it must reset and restore it in setUp; run.py's per-class processes hid the leak, a sequential module run shows it
## Plan gaps
- failed first: step 5 T-5801: Re-verify failed for T-4062 (99a190): python3 plugin/tests/run.py test_lane_land
- failed first: step 8 T-6301: Re-verify failed for T-5997 (b1a2dc): python3 plugin/tests/run.py…
## Files touched
- plugin/tests/test_lane_land.py
