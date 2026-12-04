---
id: T-7325
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T11:44:47Z
updated: 2026-11-27T12:35:10Z
asked: derived
branch: foreman/T-7325
base: 13eb7fb9d7e2aeb105033f91e7e7658a4589b1c5
base_tree: 4ffe7c1e0199a162e208307c0d57cfe5c182d1cc
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-27T11:56:36Z
plan0_scope: []
reviewed_tip: 5416b7f80beaa7123609cd97ec02f544ba25f512
ptier: small
ptier_why: claimed S
accepted_tip: 5416b7f80beaa7123609cd97ec02f544ba25f512
accepted_at: 1795782009.9
lane_stop: merged 2026-11-27T12:33:16Z
verified: strong
---
# Accept's speed gate reads a lane whose task has no start against origin main, so trunk's own hook-path code (ahead.py's Popen) blocks it: T-7190's accept refused, the runner stays at 1 of 16 slots
## Raw request
> Accept's speed gate reads a lane whose task has no start against origin main, so trunk's own hook-path code (ahead.py's Popen) blocks it: T-7190's accept refused, the runner stays at 1 of 16 slots
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a no-start lane is judged on its diff from where it left trunk; its own hook child still blocks — verify with `python3 plugin/tests/run.py test_accept_check -k MergeTip`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: MergeTip no-start lane past main red, then train._accept_gaps falls back to c.lane_base before the default branch
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 81 tests in 136.2s (38 jobs, 16 at a time; slowest: Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 4s, SizedDeadline 4s, MergeTip 4s; cpu 69.3 s; waited 119 s of 136 s wall for a slot (87%), 1331 s summed over jobs; left free slots to others: a priority run 61 s of 136 s wall); 5 more green in the cache / OK [ran] [tree d22b68a985a6] [world c30dcdb9a4] (2026-11-27T11:55:58Z)
- `python3 plugin/tests/run.py test_accept_check -k MergeTip` → ✗ exit 1 · Ran 7 tests in 10.7s (1 jobs, 16 at a time; slowest: MergeTip 4s; cpu 9.0 s) / FAILED (1 classes: test_accept_check.MergeTip) (start tree + this task's tests) [ran] [tree d22b68a985a6] [world c30dcdb9a4] (2026-11-27T11:56:16Z)
- `python3 plugin/tests/run.py test_accept_check -k MergeTip` → exit 0 · Ran 7 tests in 5.2s (1 jobs, 16 at a time; slowest: MergeTip 4s; cpu 4.0 s) / OK [ran] [tree d22b68a985a6] [world c30dcdb9a4] (2026-11-27T11:56:16Z)
- `python3 plugin/tests/run.py test_accept_check -k no_start` → ✗ exit 1 · Ran 2 tests in 7.7s (1 jobs, 16 at a time; slowest: MergeTip 1s; cpu 6.9 s) / FAILED (1 classes: test_accept_check.MergeTip) (start tree + this task's tests) [ran] [tree d22b68a985a6] [world c30dcdb9a4] (2026-11-27T12:00:45Z)
- `python3 plugin/tests/run.py test_accept_check -k no_start` → exit 0 · Ran 2 tests in 6.5s (1 jobs, 16 at a time; slowest: MergeTip 1s; cpu 5.8 s) / OK [ran] [tree d22b68a985a6] [world c30dcdb9a4] (2026-11-27T12:00:45Z)
- (step 1) `python3 plugin/tests/run.py test_accept_check test_lane_land -k MergeTip -k Accept` → exit 0 · Ran 8 tests in 4.6s (2 jobs, 16 at a time; slowest: MergeTip 3s, AcceptDuringMerge 1s; cpu 4.6 s) / OK [ran] [tree d22b68a985a6] [world c30dcdb9a4] (2026-11-27T12:01:03Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_bench::Bench test_bench_family test_bench_hooks::StageBench test_big_tiers::TiersUnchanged test_board_posture::BoardPostureBench test_check_log test_check_progress test_cloned_config test_close_fields_trailer test_close_gates test_concerns test_docs::UiModTestCommand test_doctor test_doctor_hook_fallback test_drill::BriefWrites test_drive_during_train test_evidence_quality test_exam test_express_lane test_fast_equiv test_finished_lanes_batch test_gate_ledger::GateLedger test_guard test_guard_cases test_guard_diff::HashInQuotedText test_guard_hardening test_guard_latency test_guard_overrefusal test_guard_sampo::SameAsFm test_guard_writer_index::Allowed test_guard_writer_index::Index test_guard_writer_index::Reach test_guard_writer_index::Refused test_hand_close_covered test_headroom::HeadroomTest test_hooks test_hooksmoke test_land_back_to_back test_land_empty_lane test_land_merged test_land_settle test_land_ship test_lane_accept_audit test_lane_flow::LiveFlow test_lane_land test_lane_train test_lanepilot test_lanepilot_fix test_lanes test_ledger_kinds_guard test_left_out test_macros test_measure::Measure test_misses_why test_mod_rename::Layout test_models test_outcome_probes test_outward_sink_inventory::OutwardSinkInventory test_pass4::EditTool test_pass4::GuardHeredoc test_pm_reopen::AncestorExitCodes test_postmerge test_private_terms::Unreadable test_proof_red_on_unfixed::Run test_ptier_audits test_recover test_redefinitions test_release test_rename_aliases test_rename_scan test_repro::Smoke test_rules_name::OneName test_rules_name::RenameScan test_run test_scout::ScoutProbes test_ship_refusal_names test_skill_output_route test_smith_small::PlanForm test_suite_hygiene test_train test_train_machine_first test_train_map_cap test_train_paused test_train_worktree_gone test_usage_age::RustMirror test_user_rules test_wired::WiredVerb && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage · ✗ exit 1 · test_train.EveryPathToTrunkIsReviewed.test_every_call_site_is_placed, test_suite_hygiene.DeadFunctions, test_lanes.LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start, test_cloned_config.ClonedConfig, test_land_empty_lane.EmptyLane.test_a_lane_fast_forwarded_in_is_landed_not_empty_by_its_commit_naming_the_task, test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home · not run class: test_suite_hygiene.SuiteHygiene.test_the [ran] [tree d22b68a985a6] [world c30dcdb9a4] (2026-11-27T12:14:50Z)
- (audit intent) `read train._accept_gaps' new fallback: a no-start task diffs from c.lane_base (where the lane left the main checkout's branch) before the default branch` → trunk's own hook child no longer refuses a no-start lane: MergeTip no_start test red on start, green on fix (prove) [tree d22b68a985a6] (2026-11-27T12:20:06Z)
- (audit adversary) `a lane could hide its own hook child by having no start: test_a_no_start_lanes_own_hook_child_still_blocks commits one in the lane` → still refused with 'hook path blocks accept'; 8 MergeTip/Accept tests OK [tree d22b68a985a6] (2026-11-27T12:20:07Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check -k MergeTip` → exit 0 · Ran 7 tests in 15.6s (1 jobs, 16 at a time; slowest: MergeTip 13s; cpu 4.4 s) / OK [ran] [tree 086a9cadefd3] [world c30dcdb9a4] (2026-11-27T12:34:29Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5416b7f80)` → as recorded before the merge, after lane tip 5416b7f80 [tree 086a9cadefd3] (2026-11-27T12:34:29Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5416b7f80)` → as recorded before the merge, after lane tip 5416b7f80 [tree 086a9cadefd3] (2026-11-27T12:34:29Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5416b7f80)` → as recorded before the merge, after lane tip 5416b7f80 [tree 086a9cadefd3] (2026-11-27T12:34:29Z)
## Log
- 2026-11-27T11:44:47Z created
- 2026-11-27T11:47:50Z set branch=foreman/T-7325
- 2026-11-27T11:55:58Z start point recorded late (no focus had kept one): its diff starts at b436e7c
- 2026-11-27T11:56:36Z moved from the main checkout to lane ~/.claude/foreman.lanes/T-7325: its start point is now this checkout's (was b436e7c1f); work done in the other is not in this diff
- 2026-11-27T11:56:36Z focused
- 2026-11-27T11:56:36Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-27T12:00:00Z lane removed: ~/.claude/foreman.lanes/T-7325 (branch foreman/T-7325 kept: not merged)
- 2026-11-27T12:00:06Z moved from the main checkout to lane ~/.claude/foreman.lanes/T-7325-b: its start point is now this checkout's (was 0a905557c); work done in the other is not in this diff
- 2026-11-27T12:00:06Z focused
- 2026-11-27T12:33:16Z merged foreman/T-7325-b in merge train
- 2026-11-27T12:34:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T12:34:52Z done
- 2026-11-27T12:34:52Z land: close commit pending
- 2026-11-27T12:35:08Z committed 914804b6d (1 file)
- 2026-11-27T12:35:10Z land: close committed
- 2026-11-27T12:35:10Z lane removed: ~/.claude/foreman.lanes/T-7325-b (branch foreman/T-7325 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- T-5960 [PERFORMANCE M, active, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-7053 [FEATURE M, done, 4 steps] Sampo run picks an M task whose brief lacks Interpretation or a use-what-exists Approach… — lesson: A pool gate needs the same predicat…
- decision 2026-11-27: [cites: T-5410 brief: the landed trunk is pushed] T-5410 acceptance criterion checks origin/main is an ancestor of the lane HEAD; a replayed push ne…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_accept_check.py
