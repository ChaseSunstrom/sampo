---
id: T-4908
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-17T14:57:21Z
updated: 2026-11-19T15:31:38Z
base: e9195d4db762504a687cff7e8d1ea508a2989c7a
lane_stop: merged 2026-11-17T22:05:27Z
lane_stop_tip: a71159f90587f137701a3b77c2fe8f6ddeaae79a
base_tree: b21a47d11d079c728bc37d8cf952c60596296214
verified: strong
unproven: [docs]
lane_verified: 292175a0eb214aa3c18a2136582ff2e94f63fd3d
---
# Sampo check --affected in a hand-made lane whose task has no base picks a near-empty…
## Raw request
> sampo check --affected in a hand-made lane whose task has no base picks a near-empty test set and records it as green evidence: T-4906's lane changes plugin/lib/fmguard.py (a hub for every test_guard module) yet the check ran 4 classes (24 tests) and passed; T-4893's lane has no base either. With no base, --affected should take the merge base with trunk (foreman/build), or refuse with the --since hint, never pass on a tiny set
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane task with no recorded start commit answers sampo check --affected from the merge-base with main — verify with `python3 plugin/tests/run.py test_affected_rules`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
docs/map/ops-1.md (check --affected: T-4908 sentence beside T-3696's lane_base)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_affected_rules.AffectedLaneBase` → red as expected (exit 1) · Ran 3 tests in 6.8s (1 jobs, 8 at a time; slowest: AffectedLaneBase 1s; cpu 4.7 s) / FAILED (1 classes: test_affected_rules.AffectedLaneBase) [ran] [tree 96ddaf09cb7d] [world c30dcdb9a4] (2026-11-17T14:58:25Z)
- (step 1) `python3 plugin/tests/run.py test_affected_rules test_lanes_base test_check_base` → ✗ exit 1 · run.py: no test matches test_lanes_base, test_check_base [ran] [tree 39a82cb1f9a2] [world c30dcdb9a4] (2026-11-17T15:00:33Z)
- (step 1) `python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_close_reuse_row test_close_affected_narrow test_accept_check test_train_ship_order test_close_one_view test_close_own_change test_affected_symbols` → exit 0 · Ran 241 tests in 617.6s (76 jobs, 8 at a time; slowest: CloseReuseRow 16s, LandOrder.test_order_a_two_train_land_starts_the_verify_after_the_last_ship_of_its_trains 5s, OwnChange 4s; cpu 80.5 s; waited 607 s of 618 s wall for a slot (98%), 2556 s summed over jobs); 6 more green in the cache / OK [ran] [tree 02866c4f34f5] [world c30dcdb9a4] (2026-11-17T15:11:12Z)
- `python3 plugin/tests/run.py test_affected_rules.AffectedLaneBase` → ✗ exit 1 · Ran 3 tests in 16.7s (1 jobs, 8 at a time; slowest: AffectedLaneBase 3s; cpu 7.0 s) / FAILED (1 classes: test_affected_rules.AffectedLaneBase) (start tree + this task's tests) [ran] [tree 02866c4f34f5] [world c30dcdb9a4] (2026-11-17T16:21:42Z)
- `python3 plugin/tests/run.py test_affected_rules.AffectedLaneBase` → exit 0 · Ran 3 tests in 10.8s (1 jobs, 8 at a time; slowest: AffectedLaneBase 3s; cpu 6.3 s) / OK [ran] [tree 02866c4f34f5] [world c30dcdb9a4] (2026-11-17T16:21:42Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_shape test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ahead test_ambient test_audit test_audit_run test_autonomy_user test_away test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_bus test_cargo_disk test_check_paths test_ci_annotations test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_evidence_quality test_evidence_tail test_evolve test_exam test_execution test_fast_equiv test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_overrefusal test_guard_pipes test_guard_sampo test_hand_close_covered test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_leftover_procs test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_map_room test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_nongoal_carry test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_piped_gate_hint test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_recover test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research test_research_rigor test_resilience test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_cache test_run_record test_runtime test_safety test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scope_own_change test_scout test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_serve test_session_care test_session_fixes test_setup test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_statusline_ui test_steer test_steer_two_questions test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_task_verbs_in_lane test_taste test_tidy test_tmp_shared_runs test_todo test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 6.8s (0 jobs, 8 at a time; slowest: ; cpu 5.5 s); 24 more green in the cache / OK [ran] [tree 2e7c0bd7fb53] [world c30dcdb9a4] (2026-11-17T18:32:23Z)
- (audit intent) `read the merged diff (core.py lane base)` → a lane with no recorded start answers from its merge-base with the main branch, not HEAD, so the affected set isn't near-empty [tree bc16f29b328b] (2026-11-17T22:09:11Z)
- (audit edge) `no start, a pruned start, a start that is an ancestor of the merge-base, no main` → start None skips the ancestor test; tip read whenever main exists; falls back to task_base then mb; test_affected_rules pins the no-base lane [tree bc16f29b328b] (2026-11-17T22:09:12Z)
- (ac 1) `python3 plugin/tests/run.py test_affected_rules` → exit 0 · Ran 7 tests in 5.3s (1 jobs, 8 at a time; slowest: AffectedVenv 2s; cpu 4.7 s); 16 more green in the cache / OK [ran] [tree bc16f29b328b] [world c30dcdb9a4] (2026-11-17T22:09:25Z)
- (audit self) `reviewed the merged diff; affected rules tests landed green in train 1` → no findings [tree bc16f29b328b] (2026-11-17T22:09:25Z)
## Log
- 2026-11-17T14:57:21Z created
- 2026-11-17T14:57:57Z lane: ~/.claude/foreman.lanes/T-4908 on foreman/T-4908
- 2026-11-17T14:58:25Z start point recorded late (no focus had kept one): its diff starts at 4417946
- 2026-11-17T17:49:00Z land: parked: T-4908 has no criterion with a verify command, so there is nothing to re-run: plan verify commands first (fm task ac T-4908 add "…" --verify "<cmd>")
- 2026-11-17T22:05:27Z merged foreman/T-4908 in merge train
- 2026-11-17T22:09:35Z done
- 2026-11-18T04:48:24Z verified: the full suite is green on 1dad56cb3, which contains 292175a0e
- 2026-11-19T15:31:38Z lane removed: ~/.claude/foreman.lanes/T-4908
## Follow-ups captured
## Close fields
CHANGELOG: sampo check --affected in a lane whose task has no start commit picks its tests from where the lane left the main checkout's branch, not HEAD, which counted nothing as changed (T-4908).
DOCS: docs/map/ops-1.md (check --affected: T-4908 sentence beside T-3696's lane_base)
LESSON: A fallback that answers 'no change' (HEAD) turns a missing input into a green result; when the start of a change is unknown, fall back to the widest honest base (the merge-base), never to none.
WHY-NOT-CAUGHT: AffectedLaneBase built every lane from a focused task, which always has a base; no test made a lane by hand from a captured task.
## Why not caught
AffectedLaneBase built every lane from a focused task, which always has a base; no test made a lane by hand from a captured task.
## Lessons
- A fallback that answers 'no change' (HEAD) turns a missing input into a green result; when the start of a change is unknown, fall back to the widest honest base (the merge-base), never to none.
## Files touched
- docs/map/ops-1.md
- plugin/tests/test_affected_rules.py
