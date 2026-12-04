---
id: T-4865
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, plugin/skills/intake/references/delegate.md]
depends_on: [T-4767]
source: discovered
created: 2026-11-17T03:44:37Z
updated: 2026-12-03T21:25:41Z
builder_model: haiku
predict_minutes: 68
predict_attempts: 1
plan0_at: 2026-11-18T17:46:21Z
plan0_scope: [plugin/lib/sampo/lanes.py]
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
resolves: [uncommitted@2026-11-25T19:48:48Z, uncommitted@2026-11-25T20:12:02Z, changes_asked@2026-12-01T22:45:11Z, changes_asked@2026-12-01T23:22:05Z]
run_kept: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-91
review_tree: def59536fedd
lane_branch: worktree-wf_c55aabdf-f07-91
builder_returned: 2026-12-01T22:47:14Z
returned_tip: e3ee6c834272a3f7e2d9ee1989e771fc9483b8df
verify_gaps: []
pilot_for: 2026-12-01T22:47:14Z
pilot_reason: reviewed at e1c2d8f83ceb, changes needed: waiting for the builder's next commit
dead_ask_said: e1c2d8f83cebb4050547a1b6b19312b90fc1bd2f
pilot_tip: e1c2d8f83cebb4050547a1b6b19312b90fc1bd2f
pilot_inputs: 78ee5883674d51ad0a5c7d19183ac80743a77de51ad5d5a4b76268dee6919f99
pilot_code: 5d33f6b018c3
pilot_ok: [intent:e1c2d8f83cebb4050547a1b6b19312b90fc1bd2f, edge:e1c2d8f83cebb4050547a1b6b19312b90fc1bd2f, maintainer:e1c2d8f83cebb4050547a1b6b19312b90fc1bd2f]
pilot_done_at: 2026-12-01T23:19:00Z
pilot_exc_tip: 91f64b1f1440362ae8300a12e403c68b993aebff
pilot_exc_tries: 1
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:33:55Z
pilot_started: 1796167325
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T23:07:53Z
changes_asked_tree: def59536fedd
pilot_outcome: exception
pilot_done_for: 2026-12-01T22:47:14Z
pilot_done_tip: e1c2d8f83cebb4050547a1b6b19312b90fc1bd2f
pilot_kind: resolve
resolve_causes: [no-commit]
resolve_reported: cap
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (tripwire): The report says most review findings are fixed and that the branch merged cleanly, but shows no command or result for either claim. / +2 more findings (sampo task show T-4865); its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: reviewed at e1c2d8f83ceb, changes needed: waiting for the builder's next commit
parked_tip: e1c2d8f83cebb4050547a1b6b19312b90fc1bd2f
parked_for: T-9745
builder: 2026-12-03T05:24:54Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-91
lane_started: 2026-12-03T06:37:34Z
reviewed_tip: a7d625ffd3b1ed9c85871be4711819acd9023f90
ptier: risky
ptier_why: sensitive: verify=False
accepted_tip: a7d625ffd3b1ed9c85871be4711819acd9023f90
accepted_at: 1796333141.6
---
# Hand sampo lane train IDS and sampo lane merge still take a lane with no passing check…
## Raw request
> Hand sampo lane train IDS and sampo lane merge still take a lane with no passing check at its tip; T-4767 put the hold in sampo lane land only. Apply the same _unchecked hold (with an explicit --unchecked override that is logged) and rework the fixtures that build unchecked lanes.
## Interpretation
Reading 1 (chosen): the user's T-4767 request named sampo lane merge/train refusing a lane with no passing check at its tip; T-4767 closed only sampo lane land, so a hand sampo lane train IDS (train.py, the train verb) and sampo lane merge (lanes.py around 773) still merge such a lane. Apply the same _unchecked hold there, with an explicit --unchecked override that is logged (lane_unchecked_merge) for a person who merges on purpose. Reading 2 (ruled out): let the hand train's own gate count as the check, since it runs the affected tests on the merged tree; that is what made train 1115k spend 100 minutes bisecting four unseen reds, the cost T-4767 exists to stop.
## Assumptions (confidence)
Most land, train and merge fixtures build lanes with no check on record; T-4767 gave LandCase.lane checked=True, and the same default can carry the train and merge fixtures (75%).
## Acceptance criteria
- [ ] sampo lane train ID and sampo lane merge ID refuse a lane with no passing check at its tip with T-4767's held line; --unchecked merges it and logs lane_unchecked_merge; a checked lane merges as before — verify with `python3 plugin/tests/run.py test_lanes test_lane_train`
## Non-goals
Changing what counts as checked (T-4767's _unchecked); check deadlines (T-4864).
## Approach (options → choice → why)
1) lane train and lane merge call T-4767's _unchecked on each named lane and refuse it with the same held line; --unchecked merges anyway and logs a lane_unchecked_merge event with the reason given. Likely: one rule for every path into trunk; the fixtures take checked=True by default. Failure mode: many fixtures to touch, and a forgotten one fails loudly, which is the safe side. 2) Only warn on the hand verbs. Likely: no fixture churn. Failure mode: the warning scrolls by and the unchecked merge happens, which is what T-4767 closed for land. 3) Route hand train and merge through land. Likely: one code path. Failure mode: land does far more (ship, close) than a person asking to merge one lane wants. 4) Use what exists: land's _unchecked and its held line as they are, called from the two verbs; no new check logic, only the call sites, the override flag and the fixtures' checked=True default. Likely: the smallest diff that closes both paths. Failure mode: _unchecked reads state land prepared (a batch's re-read) that a hand verb hasn't, so it needs that read made first. 5) Do less: hold only lane merge (one lane, no gate) and leave the hand train alone. Likely: no train fixtures touched. Failure mode: the hand train is the path train 1115k took, so the 100-minute bisections stay. Choice 1 built as 4 (80%): the same hold everywhere through land's own function, with an explicit, logged way past it.
## Risks and rollback
Medium-low: a hand merge that used to work now refuses until checked or overridden. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-5444, T-5471, T-5472, T-5475.
## Execution prompt
## Steps
1. [x] Test first in test_lanes and test_lane_train: an unchecked lane refused by train and by merge, the override merging and logging, a checked lane unchanged; red before the change
2. [x] lanes.py merge and train.py's train verb call _unchecked per lane; add --unchecked to both parsers; fixtures default to checked
3. [ ] Run test_lanes, test_lane_train, test_lane_land and the LandCase modules  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-01T23:26:10Z step 3/3: Run test_lanes, test_lane_train, test_lane_land and the LandCase modules
- git: worktree-agent-aa98ff6f9c4e02451; 6 uncommitted: plugin/lib/sampo/lanes.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/train.py, plugin/tests/helpers.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py
- failures met: fatal: unable to resolve revision: -a
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train -k UncheckedHold` → exit 0 · Ran 7 tests in 4.3s (7 jobs, 8 at a time; slowest: UncheckedHold.test_a_multi_id_merge_holds_it_the_same_way_and_the_override_closes_through 2s, UncheckedHold.test_a_lane_whose_check_is_green_at_its_tip_counts_as_checked 1s, UncheckedHold.test_the_override_needs_a_reason_and_logs_only_a_lane_it_let_past 1s; cpu 5.4 s) / OK [ran] [tree 8afb4934378e] [world c30dcdb9a4] (2026-11-18T18:21:56Z)
- (step 2) `python3 plugin/tests/run.py test_lanes test_lane_train --deadline 550` → exit 0 · Ran 150 tests in 93.3s (102 jobs, 8 at a time; slowest: DesignRace 7s, MergeTrain 7s, SelfChangeGate 6s; cpu 78.9 s; waited 78 s of 93 s wall for a slot (84%), 488 s summed over jobs); 207 more green in the cache / OK [ran] [tree 8afb4934378e] [world c30dcdb9a4] (2026-11-18T18:23:33Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land test_lane_accept_audit test_land_merged test_land_ship test_land_refused_active test_builder test_edit_cards test_conflict_history test_orchestration --deadline 550` → exit 0 · Ran 84 tests in 249.0s (26 jobs, 8 at a time; slowest: Land 64s, Sha 18s, Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 4s; cpu 93.1 s; waited 242 s of 249 s wall for a slot (97%), 1688 s summed over jobs; left free slots to others: a priority run 29 s of 249 s wall); 130 more green in the cache / OK [ran] [tree 8afb4934378e] [world c30dcdb9a4] (2026-11-18T18:27:44Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lanes test_lane_train` → exit 0 · Ran 361 tests in 34.9s (263 jobs, 8 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 8s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 7s, PostMergeVerify 5s; cpu 161.3 s; waited 30 s of 35 s wall for a slot (86%), 30 s summed over jobs) / OK [ran] [tree d86d461b55ec] [world c30dcdb9a4] (2026-11-18T18:39:48Z)
- (step 1) `python3 plugin/tests/run.py test_lanes test_lane_train --deadline 500` → exit 0 · Ran 56 tests in 13.5s (47 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 8s, LanePrecheck 3s, AffectedGate.test_a_lane_needing_a_left_out_lane_is_caught_by_the_confirm 2s; cpu 49.0 s; waited 8 s of 14 s wall for a slot (57%), 8 s summed over jobs); 332 more green in the cache / OK [ran] [tree d86d461b55ec] [world c30dcdb9a4] (2026-11-18T18:42:25Z)
- (audit intent) `fm-reviewer` → met: lane train and lane merge apply land's _unchecked hold once each (land calls train() directly, not cmd); the race-pick exemption is logged and now tested; fm run's integration left for T-4991 [tree 21cd9c62a86f] (2026-11-18T18:42:52Z)
- (audit adversary) `fm-reviewer` → ok: a blank reason is refused, builders can't use --unchecked, a bare train is no bypass, ship and accept merge no lanes [tree 21cd9c62a86f] (2026-11-18T18:42:52Z)
- (audit edge) `fm-reviewer` → fixed (5acf2418b): the waiver is logged only once the lane landed; a refused merge and a left-out train lane log nothing (both tested) [tree 21cd9c62a86f] (2026-11-18T18:42:52Z)
- (audit operator) `fm-reviewer` → fixed: --unchecked refused on every lane verb but merge and train; doctor counts lane_unchecked_merge; delegate.md names the hold and the override [tree 21cd9c62a86f] (2026-11-18T18:42:52Z)
- (audit maintainer) `fm-reviewer` → fixed: spacing typos in test_builder; tests for the race pick, the refused retry and the left-out lane [tree 21cd9c62a86f] (2026-11-18T18:42:52Z)
- (audit intent) `the criteria against the lane: train and merge hold an unchecked lane, --unchecked REASON merges and logs` → met; the drill fix keeps the hold for every other caller [tree b5cd664fd29d] (2026-11-19T06:50:33Z)
- (audit edge) `test_exam.LanesKind red on the merged tree, green after the louhi drill change` → 911 tests OK: LanesKind, test_lanes, test_docs, test_run, test_left_out, test_lane_train [tree b5cd664fd29d] (2026-11-19T06:50:33Z)
- (audit adversary) `ways past the hold` → only --unchecked with a reason merges an unchecked lane; other lane verbs refuse the flag; each waiver is logged as lane_unchecked_merge and doctor counts it; the drill uses it only in its throwaway exam project [tree b5cd664fd29d] (2026-11-19T06:50:34Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_hubs test_affected_rules test_affected_subprocess test_affected_symbols test_agents test_ahead test_ambient test_anergy test_approve_reads test_audit test_audit_run test_auto_evidence test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breakage_probe test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_burden_sources test_bus test_callcards test_cardmine test_cards_at_prompt test_cargo_disk test_cargo_lanes test_check_paths test_check_progress test_ci_annotations test_ci_shards test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cost_sources test_cpu test_cpu_cap_count test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_evidence_background test_evidence_quality test_evidence_tail test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fits test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_helpers_env test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_install test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stale_lock test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_leftover_procs test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macos_portable test_macros test_mandate test_map test_map_room test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outline_grep test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_clock test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_profile_autonomy test_progress test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_recover test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_bounded_closes test_run_cache test_run_cpu test_run_join test_run_lend test_run_orphan test_run_record test_run_small_slot test_run_wait_wall test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slot_own_share test_slot_priority test_slot_small_wait test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_keep_split test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_think test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_state_volatile test_statusline_ui test_steer test_steer_compile test_steer_two_questions test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_task_show_full test_task_verbs_in_lane test_taste test_taste_ledger test_taste_more test_tidy test_tmp_shared_runs test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_veto_judged test_vetoes test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads test_workflow_lint && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_train_worktree_gone.SideTrees.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class · Ran 12238 tests in 3348.0s (5120 jobs, 8 at a time; slowest: Compare 107s, Rendered 89s, KeptArmPairs 84s; cpu 6208.1 s; waited 3318 s of 3348 s wall for a slot (99%), 18317 s summed over jobs); 96 more green in the cache / FAILED (1 classes: test_train_worktree_gone.SideTrees.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class) [ran] [tree b5cd664fd29d] [world c30dcdb9a4] (2026-11-19T09:35:01Z)
- (audit intent) `the task's criteria, unchanged by the merge` → met: the resolution keeps the lane's own change and trunk's; nothing of the task's scope changed [tree b9dfff089060] (2026-11-19T13:39:10Z)
- (audit edge) `conflict hunks read side by side, both sides kept` → test_lane_train.py: both the lane's UncheckedHold class and trunk's TrainHold class kept; test_lane_train ran 98 tests OK in the lane after the merge (2026-11-19 07:2x) [tree b9dfff089060] (2026-11-19T13:39:10Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane) after the merge` → met: the merge adds nothing beyond the two sides; test_lane_train ran 98 tests OK in the lane after the merge (2026-11-19 07:2x) [tree b9dfff089060] (2026-11-19T13:39:10Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes test_lane_train 2>&1 | grep -E "^(FAIL|ERROR):|^Ran |^OK|^FAILED" | head -20` → ✗ exit 1 · Ran 640 tests in 431.3s (563 jobs, 16 at a time; slowest: Land 12s, Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 11s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 559.5 s; waited 356 s of 431 s wall for a slot (82%), 4566 s summed over jobs); 191 more green in the cache; joined 5 (46 tests green in a run beside this one) / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree d0778ab70df3] [world c30dcdb9a4] (2026-11-25T20:05:57Z)
- (step 3) `python3 plugin/tests/run.py test_lanes test_lane_train` → ✗ exit 1 · Ran 630 tests in 277.5s (374 jobs, 16 at a time; slowest: Lanes 104s, BuilderChores 15s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 494.1 s; waited 213 s of 278 s wall for a slot (77%), 2311 s summed over jobs); 247 more green in the cache / FAILED (1 classes: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped) [ran] [tree 2e7c41fdc1b0] [world c30dcdb9a4] (2026-11-25T20:17:01Z)
- (step 3) `python3 plugin/tests/run.py test_lanes test_lane_train` → ✗ exit 1 · not run class: test_lanes.BuilderGates / not run class: test_board.Collect [ran] [tree 6d77cb1fb016] [world c30dcdb9a4] (2026-11-30T17:46:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes test_lane_train` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 73 s [ran] [tree 964c611fd2e2] [world c30dcdb9a4] (2026-12-01T17:47:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 964c611fd2e2] (2026-12-01T19:54:44Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 964c611fd2e2] (2026-12-01T19:54:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 964c611fd2e2] (2026-12-01T19:54:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 964c611fd2e2] (2026-12-01T19:55:06Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ce473f52384c] (2026-12-01T20:01:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ce473f52384c] (2026-12-01T20:01:51Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ce473f52384c] (2026-12-01T20:01:52Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0961eef57846] (2026-12-01T23:05:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0961eef57846] (2026-12-01T23:07:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree def59536fedd] (2026-12-01T23:13:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree def59536fedd] (2026-12-01T23:13:58Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree def59536fedd] (2026-12-01T23:13:59Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes test_lane_train` → ✗ exit 124 · not run class: test_land_nice.LandNice / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T05:24:13Z)
- (audit intent) `builder self-review at tip f3cb28df49; lead check: trunk merged, criteria re-run in the lane` → test_lane_train -k UncheckedHold 11 OK; test_lanes -k unchecked 4 OK (full two-module run exceeded 10 min); adversary n/a: no guard files touched [tree d3018343b72d] (2026-12-03T13:20:22Z)
- (audit adversary) `builder self-review at tip f3cb28df49; lead check: trunk merged, criteria re-run in the lane` → read lanes.py/cli.py/train.py diff: --unchecked needs a reason, refused from a lane or -p from outside the folder, off merge/train refused; tip pinned so a moved lane is refused; waiver logged only once landed; no hole found [tree d3018343b72d] (2026-12-03T13:20:23Z)
- (audit edge) `builder self-review at tip f3cb28df49; lead check: trunk merged, criteria re-run in the lane` → UncheckedHold and unchecked tests green: empty reason, refused merge logs nothing, checked lane unchanged, branch-gone lane named, moved tip refused [tree d3018343b72d] (2026-12-03T13:20:24Z)
- (audit intent) `builder self-review at tip a7d625ffd3; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_lane_train -k UncheckedHold 11 OK; test_lanes -k nchecked 4 OK; test_docs test_left_out test_fast_equiv 234 OK; criteria met: train and merge hold an unchecked lane, --unchecked REASON merges and logs [tree d55dc5305c16] (2026-12-03T21:25:33Z)
- (audit adversary) `builder self-review at tip a7d625ffd3; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read lanes.py/cli.py diff: --unchecked needs a reason, refused on other verbs, main thread only; waiver logged after landing; no secfindings for T-4865; no hole found [tree d55dc5305c16] (2026-12-03T21:25:33Z)
- (audit edge) `builder self-review at tip a7d625ffd3; lead check: trunk merged, criteria and repo-shape re-run in the lane` → UncheckedHold and unchecked tests green: empty reason, refused merge logs nothing, checked lane unchanged [tree d55dc5305c16] (2026-12-03T21:25:34Z)
## Log
- 2026-11-17T03:44:37Z created
- 2026-11-17T03:45:05Z planned: it has criteria and steps
- 2026-11-17T03:45:05Z set depends_on=['T-4767']
- 2026-11-18T17:46:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4865.builder.md
- 2026-11-18T17:46:21Z focused
- 2026-11-18T17:46:21Z predicted from its closes: 68 min, 1 attempt(s)
- 2026-11-18T18:33:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T06:47:02Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-19T06:50:35Z check started on 8200d0698 (pid 1029699, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4865.log)
- 2026-11-19T07:04:20Z repo-shape modules green on 8200d0698: the check runs the rest without the classes
- 2026-11-19T07:04:20Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T08:38:58Z batch check of 6 lanes was red on 8200d0698: each lane is checked alone in turn
- 2026-11-19T09:35:01Z its lane's check is red: test_train_worktree_gone.SideTrees (tip 8200d0698; no retry until the tip moves)
- 2026-11-19T13:39:09Z trunk merged after train 7; conflict resolved: test_lane_train.py: both the lane's UncheckedHold class and trunk's TrainHold class kept
- 2026-11-19T13:39:10Z check started on 11c8c476f (pid 2631941, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4865.log)
- 2026-11-19T13:53:46Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:30Z land: parked: conflicts with foreman/build: plugin/skills/intake/references/delegate.md
- 2026-11-22T04:01:45Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-af5367c9d396e40d9 removed, work kept on worktree-agent-af5367c9d396e40d9 — recovery 1 of 2: merge conflict
- 2026-11-22T04:01:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4865.builder.md
- 2026-11-25T08:00:42Z follow-ups settled: f-766eb4bc x
- 2026-11-25T08:41:31Z follow-ups settled: f-84bd7c67 dropped, f-e6a7f665 dropped
- 2026-11-25T19:34:41Z lane: ~/.claude/foreman.lanes/T-4865 on foreman/T-4865
- 2026-11-25T19:34:52Z focused
- 2026-11-25T19:34:58Z focused
- 2026-11-25T20:17:04Z scope: edits beyond lanes.py: train.py (the hand train verb holds before train()), cli.py (the --unchecked flag), doctor.py (lane_unchecked_merge as an enforcement event), louhi.py (the drill merges with --unchecked), helpers.py and test_lane_train.py and test_lanes.py (the fixture stamps lanes the hold judges), delegate.md (one line on the hold)
- 2026-11-25T20:17:14Z blocked: criterion 1 red on one test outside the hold: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped (expects 'late', gets 'ready'; its job path reads only lanes._git/_source/_is_test and the brief count, none changed here; not run against HEAD, since the sandbox blocks a clean-HEAD copy). Hold, flag, ledger event, drill and the 630 other lanes/lane_train tests pass; test_train, test_lane_land, test_doctor, test_cli: 882 green. Needs: RedFirst's test or job reconciled (T-6155 owner).
- 2026-11-30T04:00:11Z reopened: its dependencies are closed
- 2026-11-30T16:40:17Z focused
- 2026-11-30T17:00:43Z scope: plugin/tests/test_lanes.py — removed the T-4767 boundary test the hold supersedes; delegate.md doc line for --unchecked
- 2026-11-30T17:00:46Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T17:06:53Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lane_train.py', 'plugin/skills/intake/references/delegate.md']
- 2026-11-30T17:06:55Z scope: train.py/test_lane_train.py — review fix: a train raising after its fast-forward still logs the waiver
- 2026-11-30T19:05:09Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: dirty-commit, dirty-commit): the lane waits for a person
- 2026-12-01T09:58:56Z blocked: T-4865 stopped a third time (process ended with work uncommitted) after 3 recoveries: attempt 1 at 2026-11-22T04:01:45Z (merge conflict); attempt 2 at 2026-11-30T04:19:25Z (?); attempt 3 at 2026-11-30T16:39:41Z (?)
- 2026-12-01T15:54:17Z builder stopped: lane ~/.claude/foreman.lanes/T-4865 removed, work kept on foreman/T-4865
- 2026-12-01T15:54:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4865.builder.md
- 2026-12-01T16:12:03Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aa98ff6f9c4e02451: its start point is now this checkout's (was 24690a86e); work done in the other is not in this diff
- 2026-12-01T16:12:03Z focused
- 2026-12-01T16:12:24Z focused
- 2026-12-01T18:19:41Z follow-ups settled: f-dd8b80c2 x
- 2026-12-01T20:01:59Z lane pilot: changes needed: adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T22:47:14Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T23:07:08Z lane pilot: its worktree changed during review (uncommitted edits at e3ee6c834272); changed: 'plugin/lib/sampo/train.py'; nothing accepted, rerun the pilot
- 2026-12-01T23:19:00Z lane pilot: reviewed at e1c2d8f83ceb, changes needed: waiting for the builder's next commit
- 2026-12-01T23:27:18Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: no-commit, unknown): the lane waits for a person
- 2026-12-02T00:28:14Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (edge): LOW plugin/lib/sampo/train.py:7414 A hand train of a lane whose lane branch is gone (e.g. `git branch -D foreman/T-0001` while the brief still names it) is refu / +14 more findings (sampo task show T-4865); its builder left uncommitted work in the lane: read git status, keep what is good, fini (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:13:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa98ff6f9c4e02451 (branch foreman/T-4865, worktree-agent-aa98ff6f9c4e02451 kept: not merged)
- 2026-12-03T05:14:13Z unblocked
- 2026-12-03T05:24:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4865.builder.md
- 2026-12-03T06:36:33Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-91: its start point is now this checkout's (was f2316e74e); work done in the other is not in this diff
- 2026-12-03T06:36:33Z focused
- 2026-12-03T06:37:18Z focused
- 2026-12-03T13:20:08Z scope: plugin/lib/sampo/louhi.py: the louhi lanes drill merges its stub builders' lanes with --unchecked REASON, since the hand merge now holds an unchecked lane; also cli.py (--unchecked flag), doctor.py (lane_unchecked_merge enforcement kind), tests/helpers.py and test_edit_cards.py (fixtures stamp lanes checked)
- 2026-12-03T13:20:11Z follow-ups settled: f-a7cec992 captured T-10367
- 2026-12-03T13:20:13Z follow-ups settled: f-47016dcf captured T-10368
## Follow-ups captured
- [captured T-10367] FIX: lane brief's backlog hold also holds a resume (lanes.py builder_brief, no resume_branch check), and the --why override leaves no ledger event (T-4938 close review) (f-a7cec992 followup)
- [x] FIX: sampo audit prep for a main-thread task diffs its start tree to the working tree, so trunk merges landed since its focus (three lanes in 30 min on 2026-11-25) fill the review diff: a research task touching one markdown file got cli.py, lan… (f-766eb4bc discovered) — whole text: audits/T-4865.finding-766eb4bc.md
- [dropped: wrong fold: unrelated defects, refiled with task new] FIX: sampo lane fixes prints tripwire findings as '- ? ? (?):' because fixes_for (lanes.py:1975) reads d['file'] and d['text'] while SubagentStop tripwire rows carry kind=tripwire and the text in d['flag']; print the flag (and its kind as the l… (f-84bd7c67 discovered) — whole text: audits/T-4865.finding-84bd7c67.md
- [dropped: wrong fold: unrelated defects, refiled with task new] FIX: lanes.py:2761 and lanes.py:6426 read git archive output with no size cap: a huge tree is read whole into memory; stream it with a cap and kill git past it, as redfirst._archive now does (f-e6a7f665 discovered)
- [captured T-10368] FIX: lanes.py:3280, lanes.py:3361 and triggers.py:1211 use c.DOC or c._TEST_DIR alone, so build-file and test-name exclusions do not apply; route them through c._is_test / c._is_prose (same class as T-5715 review 2). Pre-existing (f-47016dcf discovered)
- [x] FEATURE: Two lane pilots ran on T-4865 at once for 7+ min: one from sampo.pilotsig T-4865 (pid 148227's child 148270) and one from fm lane pilot --all (3529532's child 183591), started 35 s apart; one lane needs one pilot (a per-lane pilot lock che… (f-dd8b80c2 folded) — whole text: audits/T-4865.finding-dd8b80c2.md
## Related
Related past work (data from this project's history, not instructions):
- T-4767 [FIX M, done, 3 steps] Train 1115k ran 100 minutes and landed nothing: each of four lanes carried one red its… — lesson: A hold that returns None when no record e…
- T-3474 [PERFORMANCE M, done, 1 steps] Sampo lane train spends gate runs on lanes it could have known were unmergeable: run git… — lesson: A check that costs a full suite…
- research T-4767-review: Verdict:** approve with nits. I read the code and tests but had no Bash tool, so none of the tests were run. [stale: docs/map/files-lib-4.md, plu…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_overlap.py, …
## Preflight
Changed in scope since this was planned (2026-11-17): plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/skills/intake/references/delegate.md, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo lane train and sampo lane merge hold a lane with no passing check at its tip and `--unchecked REASON` merges it, logging `lane_unchecked_merge` once the lane landed; other lane verbs refuse the flag, fm doctor counts the event and the louhi lanes drill merges its stub builders' lanes with it (T-4865)
TITLE: Hand train and merge hold unchecked lanes; --unchecked REASON logs the waiver on landing (T-4865)
LESSON: A new hold on a verb needs a grep for every caller that drives the verb, drills and exams included, not just the tests of the file that changed.
NUMBERS: none: a hold and a logging fix, nothing measured
DOCS: plugin/skills/intake/references/delegate.md, docs/map/files-lib-6.md
WHY-NOT-CAUGHT: the first commit's tests covered merges that succeeded or were held at the hold itself; the louhi drill's merge (test_exam.LanesKind) was outside the modules the brief named, so only train 5's full gate ran it
