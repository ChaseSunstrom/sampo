---
id: T-6164
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:14:01Z
updated: 2026-11-25T08:16:42Z
asked: derived
builder_model: sonnet
base: a53e986d8f0e0a64fc2de6ce6e731fb217b4d4f5
base_tree: c3b7195fcf48fb79d0ba6a766085aae21ad8afb1
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-23T04:14:34Z
plan0_scope: []
pilot_for: 2026-11-25T07:18:34Z
pilot_done_for: 2026-11-25T07:18:34Z
pilot_done_tip: 4e56cc69cd9c5e80d4cdbb64750802382764f522
pilot_outcome: exception
review_tree: 17e81eb74896
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/setup.py, plugin/tests/test_guard.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
resolves: [merge_conflict@2026-11-23T05:31:53Z, merge_conflict@2026-11-23T06:29:45Z]
pilot_tip: 4e56cc69cd9c5e80d4cdbb64750802382764f522
pilot_ok: [adversary:4e56cc69cd9c5e80d4cdbb64750802382764f522, edge:4e56cc69cd9c5e80d4cdbb64750802382764f522, operator:4e56cc69cd9c5e80d4cdbb64750802382764f522, maintainer:4e56cc69cd9c5e80d4cdbb64750802382764f522]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T07:20:17Z
changes_asked_tree: 17e81eb74896
group: Haiku-first model routing
builder_returned: 2026-11-25T07:18:34Z
pilot_code: 8e854546f207
reviewed_tip: 4e56cc69cd9c5e80d4cdbb64750802382764f522
accepted_tip: 4e56cc69cd9c5e80d4cdbb64750802382764f522
accepted_at: 1795591702.5
lane_stop: merged 2026-11-25T07:34:58Z
verified: strong
unproven: [docs]
---
# Pilot reviewers follow the Haiku routing: lanepilot.PILOT_MODEL still sends normal and risky lanes' headless reviewers to sonnet, against the user's 2026-11-22 rule (Haiku for everything, Sonnet only after two Haiku failures)
## Raw request
> Pilot reviewers follow the Haiku routing: lanepilot.PILOT_MODEL still sends normal and risky lanes' headless reviewers to sonnet, against the user's 2026-11-22 rule (Haiku for everything, Sonnet only after two Haiku failures)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] PILOT_MODEL picks haiku at every tier; a lens whose Haiku run errors, times out or gives no verdict twice re-runs on sonnet with the reason logged; a HIGH Haiku finding stays a verdict, never a sonnet re-run (the user's rule 2026-11-22: sonnet only after two failed Haiku runs) — verify with `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: PilotHaiku red on trunk
2. [x] lanepilot: PILOT_MODEL haiku, the escalation rule and log line; update the tests that pin sonnet, naming this task
## Resume here
<!-- auto -->
- 2026-11-25T07:07:02Z step 1/2: test-first: PilotHaiku red on trunk
- git: worktree-agent-adcd64cc1164a4002; 2 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/lanepilot.py
- failures met: failed class: test_lanepilot.pilothaiku.test_a_high_adversary_finding_on_a_lane_that_is_n…
## Docs impact
docs/map/files-lib-1.md and docs/map/ops-1.md (pilot model lines).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → ✗ exit 1 · Ran 8 tests in 15.2s (2 jobs, 16 at a time; slowest: PilotHaiku 4s, PilotHaikuSensitive 2s; cpu 9.5 s) / FAILED (2 classes: test_lanepilot.PilotHaiku, test_lanepilot.PilotHaikuSensitive) [ran] [tree c8c5c2b56e04] [world c30dcdb9a4] (2026-11-23T04:17:20Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → ✗ exit 1 · Ran 8 tests in 6.3s (2 jobs, 16 at a time; slowest: PilotHaiku 5s, PilotHaikuSensitive 2s; cpu 6.3 s) / FAILED (1 classes: test_lanepilot.PilotHaiku) [ran] [tree 1feefe990e6d] [world c30dcdb9a4] (2026-11-23T04:18:07Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 8 tests in 5.2s (2 jobs, 16 at a time; slowest: PilotHaiku 4s, PilotHaikuSensitive 2s; cpu 5.7 s) / OK [ran] [tree 5fb0308848bf] [world c30dcdb9a4] (2026-11-23T04:18:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k MediumLane` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: MediumLane 1s; cpu 2.0 s) / OK [ran] [tree 2a73d0890ced] [world c30dcdb9a4] (2026-11-23T04:19:39Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k LensDepth` → exit 0 · Ran 9 tests in 5.5s (9 jobs, 16 at a time; slowest: LensDepth.test_every_group_the_close_gate_asks_is_covered 1s, LensDepth.test_the_dry_plan_and_the_run_name_the_same_lenses_and_model 1s, LensDepth.test_a_sensitive_diff_always_includes_the_adversary_on_haiku 1s; cpu 7.2 s) / OK [ran] [tree 2a73d0890ced] [world c30dcdb9a4] (2026-11-23T04:19:46Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k LocalReview` → exit 0 · Ran 17 tests in 8.5s (17 jobs, 16 at a time; slowest: LocalReviewFirst.test_a_high_local_finding_escalates_its_lens_to_claude 1s, LocalReviewParity.test_ten_clean_samples_let_the_local_verdict_stand 1s, LocalReviewParity.test_a_disagreeing_local_verdict_is_recorded_and_claude_still_governs 1s; cpu 15.1 s; waited 7 s of 8 s wall for a slot (79%), 57 s summed over jobs) / OK [ran] [tree 2a73d0890ced] [world c30dcdb9a4] (2026-11-23T04:19:56Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 299 tests in 75.7s (231 jobs, 16 at a time; slowest: LastLineReaders 6s, Busy 6s, PilotHaiku 5s; cpu 240.2 s; waited 52 s of 76 s wall for a slot (69%), 562 s summed over jobs; left free slots to others: a priority run 1 s, fair share 1 s of 76 s wall) / FAILED (4 classes: test_lanepilot_fix.LoopExits.test_a_re_review_that_gave_no_verdict_after_a_fix_is_stamped, test_lanepilot.PilotAnswer.test_a_reply_with_no_section_names_how_it_ended_bounded_and_redacted, test_lanepilot.Unparsed.test_audit_output_that_is_not_json_is_its_own_reason_not_unparsed, test_lanepilot_fix.Busy) [ran] [tree 2a73d0890ced] [world c30dcdb9a4] (2026-11-23T04:21:17Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix` → ✗ exit 1 · Ran 9 tests in 12.6s (7 jobs, 16 at a time; slowest: LoopExits 4s, Busy.test_a_lock_busy_through_every_try_is_an_exception_row_not_a_hang_or_a_crash 2s, Busy.test_a_busy_lock_is_retried_with_backoff_and_the_pilot_goes_on 2s; cpu 19.5 s); 100 more green in the cache / FAILED (2 classes: test_lanepilot_fix.LoopExits, test_lanepilot_fix.Busy.test_a_lock_busy_when_the_review_is_recorded_never_reruns_the_paid_reviewers) [ran] [tree 2a73d0890ced] [world c30dcdb9a4] (2026-11-23T04:21:31Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 222 tests in 100.5s (164 jobs, 16 at a time; slowest: LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, LoopExits 6s, Exhausted 5s; cpu 222.8 s; waited 83 s of 101 s wall for a slot (83%), 1031 s summed over jobs; left free slots to others: a priority run 13 s of 101 s wall); 77 more green in the cache / FAILED (1 classes: test_lanepilot_fix.Busy.test_a_lock_busy_when_the_review_is_recorded_never_reruns_the_paid_reviewers) [ran] [tree 74dc0c9a3691] [world c30dcdb9a4] (2026-11-23T04:24:47Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix` → ✗ exit 1 · Ran 6 tests in 19.8s (6 jobs, 16 at a time; slowest: Busy.test_a_lock_busy_when_the_review_is_recorded_never_reruns_the_paid_reviewers 2s, Busy.test_a_busy_lock_is_retried_with_backoff_and_the_pilot_goes_on 2s, Busy.test_a_lock_busy_through_every_try_is_an_exception_row_not_a_hang_or_a_crash 2s; cpu 20.2 s); 103 more green in the cache / FAILED (1 classes: test_lanepilot_fix.Busy.test_a_lock_busy_when_the_review_is_recorded_never_reruns_the_paid_reviewers) [ran] [tree 74dc0c9a3691] [world c30dcdb9a4] (2026-11-23T04:25:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 8 tests in 8.7s (7 jobs, 16 at a time; slowest: PilotHaikuSensitive 2s, PilotHaiku.test_a_haiku_run_that_errors_once_is_retried_on_haiku_and_not_escalated 1s, PilotHaiku.test_every_tier_answers_haiku_and_the_run_names_it 1s; cpu 8.2 s; waited 6 s of 9 s wall for a slot (73%), 26 s summed over jobs) / OK [ran] [tree af9d0f9b8b69] [world c30dcdb9a4] (2026-11-23T04:27:35Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 8 tests in 8.9s (7 jobs, 16 at a time; slowest: PilotHaikuSensitive 2s, PilotHaiku.test_every_tier_answers_haiku_and_the_run_names_it 1s, PilotHaiku.test_a_haiku_run_that_errors_once_is_retried_on_haiku_and_not_escalated 1s; cpu 8.2 s; waited 6 s of 9 s wall for a slot (70%), 22 s summed over jobs) / OK [ran] [tree 817d63d07004] [world c30dcdb9a4] (2026-11-23T04:28:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 8 tests in 8.3s (7 jobs, 16 at a time; slowest: PilotHaikuSensitive 2s, PilotHaiku.test_a_lens_whose_haiku_run_times_out_twice_reruns_on_sonnet_with_the_reason_logged 2s, PilotHaiku.test_a_haiku_run_that_errors_once_is_retried_on_haiku_and_not_escalated 2s; cpu 8.3 s; waited 6 s of 8 s wall for a slot (66%), 17 s summed over jobs) / OK [ran] [tree 1c3248860bd7] [world c30dcdb9a4] (2026-11-23T04:30:12Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 222 tests in 93.4s (175 jobs, 16 at a time; slowest: LastLineReaders 7s, SpendCap 4s, Hardened 4s; cpu 229.2 s; waited 72 s of 93 s wall for a slot (78%), 823 s summed over jobs; left free slots to others: a priority run 13 s of 93 s wall); 77 more green in the cache / OK [ran] [tree 1c3248860bd7] [world c30dcdb9a4] (2026-11-23T04:31:50Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k RiskDepth` → exit 0 · Ran 38 tests in 7.4s (11 jobs, 16 at a time; slowest: RiskDepthFull 2s, RiskDepthPrep.test_risk_depth_gate_prep_a_floored_small_lane_still_asks_for_self 1s, RiskDepthPrep.test_risk_depth_gate_prep_a_ui_diff_adds_design_to_the_map 1s; cpu 8.0 s) / OK [ran] [tree f1019e1b8563] [world c30dcdb9a4] (2026-11-23T04:39:33Z)
- (step 4) `python3 plugin/tests/run.py test_audit_run -k depth_map` → exit 0 · Ran 4 tests in 5.1s (4 jobs, 16 at a time; slowest: AuditRun.test_depth_map_an_explicit_lens_or_model_wins 2s, AuditRun.test_depth_map_a_protected_path_runs_all_five_on_haiku 2s, AuditRun.test_depth_map_review_depth_full_runs_the_five_lenses 1s; cpu 5.3 s) / OK [ran] [tree f1019e1b8563] [world c30dcdb9a4] (2026-11-23T04:39:40Z)
- (step 5) `python3 plugin/tests/run.py test_localruns -k Escalate` → exit 0 · Ran 16 tests in 16.1s (2 jobs, 16 at a time; slowest: EscalateBrief 3s, Escalate 3s; cpu 4.7 s; waited 12 s of 16 s wall for a slot (76%), 12 s summed over jobs) / OK [ran] [tree 37b57f54b4b6] [world c30dcdb9a4] (2026-11-23T04:46:21Z)
- (step 6) `python3 plugin/tests/run.py test_localruns -k LocalFirstBounds` → exit 0 · Ran 16 tests in 10.1s (16 jobs, 16 at a time; slowest: LocalFirstBounds.test_a_committed_build_or_cache_path_outside_the_scope_is_refused 2s, LocalFirstBounds.test_a_verify_that_plants_a_symlink_or_an_untracked_hook_is_refused_even_when_it_fails 1s, LocalFirstBounds.test_a_hook_or_migration_path_is_refused_by_the_same_pattern_the_gate_uses 1s; cpu 9.4 s; waited 8 s of 10 s wall for a slot (79%), 68 s summed over jobs) / OK [ran] [tree 37b57f54b4b6] [world c30dcdb9a4] (2026-11-23T04:46:32Z)
- (step 7) `python3 plugin/tests/run.py test_outcomes -k ModelRouter` → exit 0 · Ran 2 tests in 10.6s (2 jobs, 16 at a time; slowest: ModelRouter.test_a_cheaper_model_that_keeps_needing_rework_escalates_to_opus 9s, ModelRouter.test_too_few_samples_or_a_small_gap_keeps_sonnet_and_says_so 8s; cpu 10.2 s) / OK [ran] [tree 37b57f54b4b6] [world c30dcdb9a4] (2026-11-23T04:46:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 1ef6100a8cc7] (2026-11-23T05:28:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1ef6100a8cc7] (2026-11-23T05:28:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1ef6100a8cc7] (2026-11-23T05:28:23Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b3d8f1180cef] (2026-11-23T06:07:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b3d8f1180cef] (2026-11-23T06:07:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b3d8f1180cef] (2026-11-23T06:07:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 541f53222350] (2026-11-23T06:34:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 541f53222350] (2026-11-23T06:34:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 541f53222350] (2026-11-23T06:34:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → ✗ exit 1 · Ran 15 tests in 27.9s (14 jobs, 16 at a time; slowest: PilotHaikuSensitive 3s, PilotHaiku.test_a_lens_whose_haiku_run_times_out_twice_reruns_on_sonnet … classes: test_lanepilot.PilotHaikuSensitive, test_lanepilot.PilotHaiku.test_every_tier_answers_haiku_and_the_run_names_it, test_lanepilot.PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run, test_lanepilot.PilotHaiku.test_a_busy_lock_refusal_stops_the_later_scope_groups_and_another_refusal_does_not, test_lanepilot.PilotHaiku.test_an_unparsed_haiku_reply_is_a_failed_run_retried_once_then_escalated, +4 more) [ran] [tree d29e817443ad] [world c30dcdb9a4] (2026-11-23T06:45:37Z)
- (step 9) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 7 tests in 11.0s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 10.3 s) / OK [ran] [tree 3c52eee870a5] [world c30dcdb9a4] (2026-11-23T06:48:09Z)
- (step 10) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 143 tests in 17.9s (42 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 3s, DocsImpactResolve 2s; cpu 31.8 s) / OK [ran] [tree 3c52eee870a5] [world c30dcdb9a4] (2026-11-23T06:48:33Z)
- (step 10) `python3 plugin/tests/run.py test_builder -k Brief` → exit 0 · Ran 16 tests in 4.1s (1 jobs, 16 at a time; slowest: Brief 3s; cpu 3.5 s) / OK [ran] [tree 3c52eee870a5] [world c30dcdb9a4] (2026-11-23T06:48:38Z)
- (step 11) `python3 plugin/tests/run.py test_audit` → ✗ exit 1 · Ran 225 tests in 140.2s (130 jobs, 16 at a time; slowest: DesignLens 23s, BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 14s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 14s; cpu 181.1 s; waited 109 s of 140 s wall for a slot (77%), 1054 s summed over jobs; left free slots to others: a priority run 3 s of 140 s wall); 15 more green in the cache / FAILED (1 classes: test_lanepilot.Unparsed) [ran] [tree 3c52eee870a5] [world c30dcdb9a4] (2026-11-23T06:51:04Z)
- (step 11) `python3 plugin/tests/run.py test_outcomes` → exit 0 · Ran 84 tests in 105.4s (63 jobs, 16 at a time; slowest: Survival.test_settling_logs_one_grade_per_task_and_shows_in_digest_and_history 9s, ModelRouter.test_a_cheaper_model_that_keeps_needing_rework_escalates_to_opus 8s, TrackRecord.test_track_record_and_would_do_differently_in_digest_and_focus 7s; cpu 106.6 s; waited 67 s of 105 s wall for a slot (63%), 785 s summed over jobs; left free slots to others: a priority run 30 s of 105 s wall) / OK [ran] [tree 3c52eee870a5] [world c30dcdb9a4] (2026-11-23T06:52:51Z)
- (step 12) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 15 tests in 10.8s (14 jobs, 16 at a time; slowest: PilotHaikuSensitive 2s, PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run 2s, PilotHaiku.test_an_unparsed_haiku_reply_that_the_retry_answers_is_not_escalated 2s; cpu 13.7 s; waited 8 s of 11 s wall for a slot (73%), 53 s summed over jobs; left free slots to others: a priority run 3 s of 11 s wall) / OK [ran] [tree 54bfe78a6074] [world c30dcdb9a4] (2026-11-23T06:53:09Z)
- (step 12) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 348 tests in 199.3s (267 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, Unparsed 5s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 5s; cpu 282.9 s; waited 179 s of 199 s wall for a slot (90%), 2502 s summed over jobs; left free slots to others: a priority run 27 s of 199 s wall) / OK [ran] [tree 54bfe78a6074] [world c30dcdb9a4] (2026-11-23T06:56:30Z)
- (step 13) `python3 plugin/tests/run.py test_audit` → exit 0 · Ran 170 tests in 132.1s (122 jobs, 16 at a time; slowest: DesignLens 17s, BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 13s, BriefSizeReal.test_a_failed_sink_scan_still_reaches_every_brief 7s; cpu 175.1 s; waited 98 s of 132 s wall for a slot (74%), 1238 s summed over jobs; left free slots to others: a priority run 19 s of 132 s wall); 75 more green in the cache / OK [ran] [tree 54bfe78a6074] [world c30dcdb9a4] (2026-11-23T06:58:48Z)
- (step 13) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 0 tests in 14.1s (0 jobs, 16 at a time; slowest: ; cpu 12.3 s); 80 more green in the cache / OK [ran] [tree 54bfe78a6074] [world c30dcdb9a4] (2026-11-23T06:59:03Z)
- (step 14) `python3 plugin/tests/run.py test_localruns` → exit 0 · Ran 79 tests in 42.0s (24 jobs, 16 at a time; slowest: Escalate 3s, LocalFirst 2s, EscalateBrief 2s; cpu 34.5 s; waited 21 s of 42 s wall for a slot (49%), 154 s summed over jobs; left free slots to others: a priority run 9 s of 42 s wall) / OK [ran] [tree 54bfe78a6074] [world c30dcdb9a4] (2026-11-23T06:59:50Z)
- (step 14) `python3 plugin/tests/run.py test_roles` → exit 0 · Ran 12 tests in 22.7s (7 jobs, 16 at a time; slowest: SeedReview 1s, Andon 1s, Noticed 0s; cpu 19.6 s) / OK [ran] [tree 54bfe78a6074] [world c30dcdb9a4] (2026-11-23T07:00:14Z)
- (step 15) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 11.1s (0 jobs, 16 at a time; slowest: ; cpu 10.3 s); 348 more green in the cache / OK [ran] [tree 54bfe78a6074] [world c30dcdb9a4] (2026-11-23T07:00:28Z)
- (step 15) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 0 tests in 9.3s (0 jobs, 16 at a time; slowest: ; cpu 8.7 s); 109 more green in the cache / OK [ran] [tree 54bfe78a6074] [world c30dcdb9a4] (2026-11-23T07:00:39Z)
- (step 16) `python3 plugin/tests/run.py test_lanes -k HaikuDefault` → exit 0 · Ran 14 tests in 2.7s (1 jobs, 16 at a time; slowest: HaikuDefault 2s; cpu 2.3 s) / OK [ran] [tree 54bfe78a6074] [world c30dcdb9a4] (2026-11-23T07:00:48Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 54bfe78a6074] (2026-11-23T07:03:42Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 54bfe78a6074] (2026-11-23T07:04:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54bfe78a6074] (2026-11-23T07:04:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54bfe78a6074] (2026-11-23T07:04:53Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku 2>&1 | grep -v "ResourceWarning\|json.load\|open(self.log)" | tail -60` → ✗ exit 1 · Ran 17 tests in 10.4s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 2s, PilotHaiku.test_a_busy_ledger_on_the_escalation_or_the_lens_log_still_runs_the_sonnet_run 1s, PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs 1s; cpu 15.7 s; waited 6 s of 10 s wall for a slot (55%), 41 s summed over jobs) / FAILED (2 classes: test_lanepilot.PilotHaiku.test_the_result_names_the_model_and_the_model_that_answered_each_lens, test_lanepilot.PilotHaiku.test_two_failed_scope_groups_both_retry_on_haiku_and_both_escalate) [ran] [tree 5450032c8ace] [world c30dcdb9a4] (2026-11-25T07:10:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku 2>&1 | grep -v "ResourceWarning\|json.load\|open(self.log)" | tail -30` → exit 0 · Ran 17 tests in 13.8s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 2s, PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs 2s, PilotHaiku.test_an_unparsed_haiku_reply_that_the_retry_answers_is_not_escalated 2s; cpu 16.2 s; waited 11 s of 14 s wall for a slot (79%), 82 s summed over jobs) / OK [ran] [tree c3a82bcde123] [world c30dcdb9a4] (2026-11-25T07:10:34Z)
- `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → ✗ exit 1 · Ran 17 tests in 28.1s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 2s, PilotHaiku.test_a_clean_ledger_writes_the_lens_lines_of_the_round_in_on … ) / FAILED (16 classes: test_lanepilot.PilotHaikuSensitive, test_lanepilot.PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs, test_lanepilot.PilotHaiku.test_an_unparsed_haiku_reply_is_a_failed_run_retried_once_then_escalated, test_lanepilot.PilotHaiku.test_a_haiku_run_that_errors_once_is_retried_on_haiku_and_not_escalated, test_lanepilot.PilotHaiku.test_a_clean_ledger_writes_the_lens_lines_of_the_round_in_one_lock_take, +11 more) (start tree + this task's tests) [ran] [tree 17e81eb74896] [world c30dcdb9a4] (2026-11-25T07:16:56Z)
- `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 18.7s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 2s, PilotHaiku.test_a_haiku_run_that_errors_once_is_retried_on_haiku_and_not_escalated 2s, PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs 2s; cpu 16.1 s; waited 16 s of 19 s wall for a slot (85%), 107 s summed over jobs) / OK [ran] [tree 17e81eb74896] [world c30dcdb9a4] (2026-11-25T07:16:56Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k FixModelEscalation` → exit 0 · Ran 5 tests in 9.7s (5 jobs, 16 at a time; slowest: FixModelEscalation.test_a_second_haiku_run_that_works_does_not_escalate 2s, FixModelEscalation.test_each_run_is_capped_by_what_the_earlier_ones_left 2s, FixModelEscalation.test_two_failed_haiku_fix_runs_are_followed_by_one_on_sonnet_that_fixes_the_lane 2s; cpu 9.4 s; waited 7 s of 10 s wall for a slot (70%), 15 s summed over jobs) / OK [ran] [tree 17e81eb74896] [world c30dcdb9a4] (2026-11-25T07:17:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · Ran 17 tests in 21.1s (16 jobs, 16 at a time; slowest: PilotHaikuSensitive 2s, PilotHaiku.test_a_busy_lock_costs_no_wait_between_two_paid_runs 2s, PilotHaiku.test_an_unparsed_haiku_reply_that_the_retry_answers_is_not_escalated 1s; cpu 15.7 s; waited 18 s of 21 s wall for a slot (85%), 165 s summed over jobs) / OK [ran] [tree 17e81eb74896] [world c30dcdb9a4] (2026-11-25T07:18:22Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 17e81eb74896] (2026-11-25T07:21:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 17e81eb74896] (2026-11-25T07:25:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 17e81eb74896] (2026-11-25T07:25:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 17e81eb74896] (2026-11-25T07:25:21Z)
- (audit intent) `lead read of the 4 intent findings against the user's routing rule and the lane's merge-base` → 1 fixed: criterion reworded to the user's rule (sonnet only after two failed Haiku runs); 2 false: trunk T-6226/T-6227/T-6229 entered the fix-round delta (merge-base is a53e986d8; bug filed as T-6303); 3 rejected: the user's rule puts fixers on Haiku; 4 docstring LOW moved to T-6303 [tree 17e81eb74896] (2026-11-25T07:28:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotHaiku` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T07:18:22Z [ran] [tree 17e81eb74896] [world c30dcdb9a4] (2026-11-25T07:35:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4e56cc69c)` → as recorded before the merge, after lane tip 4e56cc69c [tree 17e81eb74896] (2026-11-25T07:35:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4e56cc69c)` → as recorded before the merge, after lane tip 4e56cc69c [tree 17e81eb74896] (2026-11-25T07:35:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4e56cc69c)` → as recorded before the merge, after lane tip 4e56cc69c [tree 17e81eb74896] (2026-11-25T07:35:11Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4e56cc69c)` → as recorded before the merge, after lane tip 4e56cc69c [tree 17e81eb74896] (2026-11-25T07:35:11Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4e56cc69c)` → as recorded before the merge, after lane tip 4e56cc69c [tree 17e81eb74896] (2026-11-25T07:35:11Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4e56cc69c)` → as recorded before the merge, after lane tip 4e56cc69c [tree 17e81eb74896] (2026-11-25T07:35:11Z)
## Log
- 2026-11-23T04:14:01Z created
- 2026-11-23T04:14:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6164.builder.md
- 2026-11-23T04:14:34Z focused
- 2026-11-23T04:14:34Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-23T04:50:41Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T04:50:41Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T05:28:33Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py, plugin/tests/test_audit_run.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-23T05:34:45Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-23T05:34:47Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-23T05:59:43Z follow-ups settled: f-3714862d captured T-6202
- 2026-11-23T06:07:06Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-23T06:30:51Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-23T06:34:56Z lane pilot: changes needed: operator, maintainer after 1 fix round (the fix session made no commit (it changed nothing): I made no edits for T-6164, and nothing is committed. Both Edit attempts on `plugin/lib/sampo/lanepilot.py`, one absolute path and one relative, were refused with "File is in a directory that
- 2026-11-23T07:01:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T07:05:16Z lane pilot: changes needed: operator after 1 fix round (the fix session made no commit (it changed nothing): I did not fix the finding: the Edit tool refused all three edits to `plugin/lib/sampo/lanepilot.py` with "File is in a directory that is denied by your permission settings." Nothing is changed and no tes
- 2026-11-25T07:02:28Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-abce4dbdb2426e510 removed, work kept on worktree-agent-abce4dbdb2426e510
- 2026-11-25T07:02:30Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6164.builder.md
- 2026-11-25T07:04:05Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-adcd64cc1164a4002: its start point is now this checkout's (was 3863086c8); work done in the other is not in this diff
- 2026-11-25T07:04:05Z focused
- 2026-11-25T07:18:34Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-25T07:26:15Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): I couldn't make the edit. The edit hook keeps refusing every write to `plugin/lib/sampo/lanepilot.py`, so the worktree is unchanged. It says `review_escalated` is leased by T-6164 (session e43fecc5, "for 1
- 2026-11-25T07:27:15Z criterion 1 text: PILOT_MODEL picks haiku at every tier; a lens whose Haiku run errors or times out twice, or a sensitive lane's adversary lens after a HIGH Haiku finding, re-runs on sonnet with the reason logged → PILOT_MODEL picks haiku at every tier; a lens whose Haiku run errors, times out or gives no verdict twice re-runs on sonnet with the reason logged; a HIGH Haiku finding stays a verdict, never a sonnet re-run (the user's rule 2026-11-22: sonnet only after two failed Haiku runs)
- 2026-11-25T07:27:15Z steer: lead ruling 2026-11-25: the sensitive-HIGH sonnet re-run is dropped per the user's routing rule; criterion 1 reworded to match
- 2026-11-25T07:34:58Z merged worktree-agent-adcd64cc1164a4002 in merge train
- 2026-11-25T07:35:28Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T07:35:35Z done
- 2026-11-25T07:35:35Z land: close commit pending
- 2026-11-25T08:16:38Z committed dd5c82727 (1 file)
- 2026-11-25T08:16:41Z land: close committed
- 2026-11-25T08:16:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-adcd64cc1164a4002
## Follow-ups captured
- [captured T-6202] FEATURE: Leases die with their session: a headless pilot fix session that ended (T-6164's, last edit 23:34) held lanepilot.py::pilot for its full 20 min, and T-6194's builder sat blocked on it; release a session's leases when its process ends (the … (f-3714862d folded) — whole text: audits/T-6164.finding-3714862d.md
## Related
Related past work (data from this project's history, not instructions):
- T-6101 [FEATURE M, done, 2 steps] Haiku is the default Claude model everywhere Sampo picks one: the builder route… — lesson: a default that several readers each spell ou…
- T-6102 [FEATURE M, done, 2 steps] The land resolves its own parked conflicts with no lead turn: a lane parked for a code… — lesson: A parked lane the land can resolve co…
- T-6044 [PERFORMANCE M, done, 2 steps] The lane pilot picks review lenses from lanes.DEPTH_LENSES by tier and touched paths… — lesson: A review cache is keyed on every in…
- decision 2026-11-05: T-3188 builder on sonnet, not the routed haiku
- similar past tasks were M: consider --tier M
- similar finished tasks took 2–2 steps
## Close fields
CHANGELOG: Pilot reviewers run on Haiku at every tier, with sonnet only after two Haiku failures on a lens (T-6164).
TITLE: Pilot reviewers follow the Haiku routing (T-6164)
LESSON: when a default model changes, sweep every test that pins the old default by name, and make a test about a non-default route opt into it explicitly.
NUMBERS: pilot tiers on haiku 4 of 4 (was sonnet for normal and risky); swept pins red to green, each class run alone: test_roles Lean 1, test_builder Brief 1, test_audit RiskDepth 7, test_audit_run depth_map 2, test_localruns Escalate and LocalFirstBounds 7, test_outcomes ModelRouter 2 (opt-in, expectations kept).
DOCS: docs/map/files-lib-1.md and docs/map/ops-1.md (pilot model lines).
LENSES: cost: up to 3 paid calls per failing lens per review, cached by diff bytes; error: a Haiku error twice falls to sonnet with the reason logged, unparsed is not escalated, a busy lock refuses the whole run, fails closed; races: a busy-lock refusal stops the loop after reviewers answer, so a later retry still pays once; test: PilotHaiku in test_lanepilot.py fails without the change (expects haiku, haiku, sonnet); input: reply text is untrusted, redaction bounds not re-verified this session.
## Measurements
pilot tiers on haiku 4 of 4 (was sonnet for normal and risky); swept pins red to green, each class run alone: test_roles Lean 1, test_builder Brief 1, test_audit RiskDepth 7, test_audit_run depth_map 2, test_localruns Escalate and LocalFirstBounds 7, test_outcomes ModelRouter 2 (opt-in, expectations kept).
## Lessons
- when a default model changes, sweep every test that pins the old default by name, and make a test about a non-default route opt into it explicitly.
## Plan gaps
- failed first: step 1 test-first: PilotHaiku red on trunk
- failed first: step 2 lanepilot: PILOT_MODEL haiku, the escalation rule and log line; update the tests that pin sonnet, n…
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_lanes.py
- plugin/tests/test_lanepilot_fix.py
- plugin/tests/test_roles.py
- plugin/tests/test_builder.py
- .fm-scratch/sweep1.json
- plugin/tests/test_audit.py
- plugin/tests/test_audit_run.py
- .fm-scratch/sweep2.json
- plugin/tests/test_localruns.py
- plugin/tests/test_outcomes.py
- .fm-scratch/sweep3.json
- docs/map/files-lib-1.md
- docs/map/ops-1.md
