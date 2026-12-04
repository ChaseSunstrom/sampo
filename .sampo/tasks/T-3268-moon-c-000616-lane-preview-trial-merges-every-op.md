---
id: T-3268
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lane_preview.py, plugin/lib/fmlane_preview.py, MASTER.md, docs/map/files-lib-2.md, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-06T02:27:17Z
updated: 2026-11-28T16:48:41Z
builder_model: haiku
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T02:28:21Z
plan0_scope: [plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_preview.py, CHANGELOG.md]
builder_returned: 2026-11-06T04:52:27Z
base: 11a7f66f9f8e3f84947fe13f2052fe436efacc0a
base_tree: 1fa622173f77df8ae61ce312aba8cb3ef73f9bb1
lane_stop: merged 2026-11-22T00:04:58Z
verified: strong
unproven: [docs]
---
# Moon C-000616: lane_preview trial-merges every open lane branch against main and each other (git merge-tree) and lane list names the conflicting files
## Raw request
> Moon C-000616: lane_preview trial-merges every open lane branch against main and each other (git merge-tree) and lane list names the conflicting files
## Interpretation
Reading 1 (chosen): a read-only trial merge of every open foreman/* lane branch against main and against each other, surfaced in lane list, so conflicts show before lane merge. Reading 2 (ruled out): a nightly scheduled job with suggested resolutions, because the early warning is the valuable part, resolutions need a model, and lane list already runs on demand and in the drive line later.
## Assumptions (confidence)
## Acceptance criteria
- [x] lane_preview.clashes(main, branches) returns {(a,b): [files]} for conflicting pairs, with main as 'main', using git merge-tree --write-tree --name-only and no checkout; clean pairs omitted — verify with `python3 plugin/tests/run.py test_lane_preview`
- [x] fm lane list prints a 'Will conflict:' line per clashing pair of open lane branches (<=10 pairs, files capped) and adds a 'conflicts' key to its json; nothing printed when clean — verify with `python3 plugin/tests/run.py test_lane_preview`
- [x] pairs are capped (<=12 branches, n^2 merge-tree calls with a timeout) and a git failure yields no clash, never an exception in lane list — verify with `python3 plugin/tests/run.py test_lane_preview`
## Non-goals
## Approach (options → choice → why)
1. New module lane_preview.py using git merge-tree --write-tree --name-only per pair, called from lane list. Likely outcome: no checkout, no collision with other lanes, small diff in lanes.py.
2. Use what exists: lanes._conflict_brief and the lane_conflict ledger (hot_files) only report after a failed lane merge, and merge() aborts a real merge. Likely outcome: reuse _git and the files-list format, but they cannot predict, so only the helpers are reused.
3. Real throwaway worktree merges per pair. Likely outcome: works but slow and leaves worktrees behind.
4. Predict from changed-file overlap only. fails if: both lanes touch different hunks of one file, giving false alarms.
5. Do less: main-vs-lane only. Likely outcome: misses lane-vs-lane clashes, the late ones.

Choice 1 (88%): merge-tree is exact, object-only and available (git 2.56). Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [x] write failing test_lane_preview.py on a temp git repo: two branches editing same line, one clean branch, one clashing with main
2. [x] write plugin/lib/sampo/lane_preview.py clashes() parsing merge-tree --write-tree --name-only (exit 1 = conflicts; file list after the tree line up to blank line)
3. [x] register in cmd_lane list branch of lanes.py: call clashes on the foreman/* branches, append lines and json key
4. [x] CHANGELOG.md entry; run test_lane_preview and test_lanes
## Resume here
<!-- auto -->
- 2026-11-06T04:31:19Z steps 4/4 done
- git: worktree-agent-a924b708954d48496; 2 uncommitted: plugin/lib/sampo/lane_preview.py, plugin/tests/test_lane_preview.py
- touched since last checkpoint: plugin/lib/sampo/lane_preview.py, plugin/tests/test_lane_preview.py
## Docs impact
MASTER.md (the fmlane_preview bullet kept beside trunk's fmmacros); docs/map/files-lib-2.md already had the line.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lane_preview` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 1.5s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 04ef38134f83] [world 2f1906870a] (2026-11-06T02:30:37Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 9 tests in 1.6s (2 jobs, 16 at a time; slowest: LaneListPreview 1s, Clashes 0s) / OK [ran] [tree 09a8547ef35e] [world 2f1906870a] (2026-11-06T02:32:21Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 9 tests in 2.0s (2 jobs, 16 at a time; slowest: LaneListPreview 2s, Clashes 0s) / OK [ran] [tree 09a8547ef35e] [world 2f1906870a] (2026-11-06T02:32:24Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_lane_preview test_lane_twins test_lanes test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [68.54s] [ran] [tree 17357afe89d0] [world 2f1906870a] (2026-11-06T02:47:17Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_lane_preview test_lane_twins test_lanes test_left_out test_library test_mcp test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [142.27s] [ran] [tree 17357afe89d0] [world 2f1906870a] (2026-11-06T03:06:13Z)
- (step 4) `sampo check --affected --evidence T-3268` → exit 0 · ✓ affected tests only (34): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find t [ran] [tree 17357afe89d0] [world 2f1906870a] (2026-11-06T03:06:15Z)
- (step 1) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 18 tests in 25.7s (18 jobs, 2 at a time; slowest: LaneListPreview.test_more_than_twelve_branches_says_the_preview_is_incomplete 8s, LaneListPreview.test_ten_pairs_and_three_files_at_most_in_text 5 [ran] [tree 23b2f8c859a7] [world 2f1906870a] (2026-11-06T04:10:08Z)
- (step 2) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 18 tests in 33.6s (18 jobs, 2 at a time; slowest: LaneListPreview.test_more_than_twelve_branches_says_the_preview_is_incomplete 9s, LaneListPreview.test_no_preview_skips_the_trial_merges 7s, LaneL [ran] [tree 23b2f8c859a7] [world 2f1906870a] (2026-11-06T04:10:46Z)
- (step 3) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_lane_preview test_docs test_rename_aliases test_lanes` → exit 0 · Ran 326 tests in 386.2s (287 jobs, 2 at a time; slowest: Lanes.test_tidy_sweeps_stale_lanes 25s, Lanes.test_an_audit_on_the_current_tree_beats_an_older_pre_merge_one 24s, ProbeProvisional.test_revert_ [ran] [tree 23b2f8c859a7] [world 2f1906870a] (2026-11-06T04:17:16Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_lane_preview test_lane_twins test_lanes test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [33.27s] [ran] [tree 23b2f8c859a7] [world 2f1906870a] (2026-11-06T04:24:12Z)
- (step 4) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_lane_preview test_lanes` → exit 0 · Ran 202 tests in 506.1s (179 jobs, 2 at a time; slowest: Lanes.test_another_lanes_merge_is_not_this_tasks_scope_or_stale_audit 37s, Lanes.test_finish_after_two_other_merges_has_no_audit_gap 35s, RaceE [ran] [tree 23b2f8c859a7] [world 2f1906870a] (2026-11-06T04:25:47Z)
- (step 2) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 21 tests in 20.8s (9 jobs, 2 at a time; slowest: Clashes 8s, LaneListPreview.test_more_than_twelve_branches_says_the_preview_is_incomplete 7s, LaneListPreview.test_ten_pairs_and_three_files_at_mos [ran] [tree 8ba6e3c8bd69] [world 2f1906870a] (2026-11-06T04:33:02Z)
- (step 4) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 21 tests in 14.8s (21 jobs, 2 at a time; slowest: LaneListPreview.test_clashes_are_named_in_text_and_json 4s, LaneListPreview.test_more_than_twelve_branches_says_the_preview_is_incomplete 3s, Lane [ran] [tree 8ba6e3c8bd69] [world 2f1906870a] (2026-11-06T04:33:19Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_lane_preview test_lane_twins test_lanes test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [59.45s] [ran] [tree 8ba6e3c8bd69] [world 2f1906870a] (2026-11-06T04:45:14Z)
- (audit intent) `read the rework merge (4 hunks: run.py switch, lanes.py imports and lane list output, MASTER.md) against the three criteria` → pairwise merge-tree preview with no checkout, Will conflict lines capped at 10 pairs with the cut counted, json conflicts key beside trunk's git_locks; test_lane_preview 21 OK [tree 21b52b2073ae] (2026-11-18T06:33:44Z)
- (audit edge) `a bad ref, more than 12 branches, a slow git, a large repo` → a bad ref or git failure is no clash, never an exception (tree id checked first); 12-branch cap and per-call timeout, whole scan capped at 20 s; 0.12 s for 78 pairs at load 24 [tree 21b52b2073ae] (2026-11-18T06:33:44Z)
- (audit operator) `lane list runs often in every session` → the preview adds about 0.1 s at 12 lanes and --no-preview skips it; test_lanes and test_lane_twins 267 OK [tree 21b52b2073ae] (2026-11-18T06:33:44Z)
- (audit intent) `the task's criteria, unchanged by the repair` → met: the repair touches only what train 5's gate named; the lane's own change is as accepted before [tree 53e8d425eaba] (2026-11-19T07:39:56Z)
- (audit edge) `train 5 left-out repair: trunk merged, the train's failing classes rerun in the lane` → ok: trunk merged in, train 5's 15 failing classes rerun in the lane all green [tree 53e8d425eaba] (2026-11-19T07:39:56Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane), not the trunk merge` → ok: the lane's own diff against trunk, unchanged since its accepted review; the trunk merge brings no lane code [tree 53e8d425eaba] (2026-11-19T07:39:56Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_hubs test_affected_rules test_affected_subprocess test_affected_symbols test_agents test_ahead test_ambient test_anergy test_approve_reads test_audit test_audit_run test_auto_evidence test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breakage_probe test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_burden_sources test_bus test_callcards test_cardmine test_cards_at_prompt test_cargo_disk test_cargo_lanes test_check_paths test_check_progress test_ci_annotations test_ci_matrix test_ci_shards test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_compact test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cost_sources test_cpu test_cpu_cap_count test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_evidence_background test_evidence_quality test_evidence_tail test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fits test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_helpers_env test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_install test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_preview test_lane_stale_lock test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_leftover_procs test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macos_portable test_macros test_mandate test_map test_map_room test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_moonshot_bench test_motion_score test_motion_verify test_movemod test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outline_grep test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_clock test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_profile_autonomy test_progress test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_recover test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_bounded_closes test_run_cache test_run_cpu test_run_join test_run_lend test_run_orphan test_run_record test_run_sigterm test_run_small_slot test_run_wait_wall test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slot_own_share test_slot_priority test_slot_small_wait test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_keep_split test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_think test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_spec_suite test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_state_volatile test_statusline_ui test_steer test_steer_compile test_steer_two_questions test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_task_show_full test_task_verbs_in_lane test_taste test_taste_ledger test_taste_more test_tidy test_tmp_shared_runs test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_veto_judged test_vetoes test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads test_workflow_lint test_workflows && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_ci_matrix.CiMatrix / run.py: stopped at its deadline [ran] [tree 53e8d425eaba] [world c30dcdb9a4] (2026-11-19T12:32:34Z)
- (audit intent) `the task's criteria, unchanged by the merge` → met: the resolution keeps the lane's own change and trunk's; nothing of the task's scope changed [tree 1452575ebb9f] (2026-11-19T13:39:13Z)
- (audit edge) `conflict hunks read side by side, both sides kept` → run.py: OPERATOR_SWITCHES.add(LANE_PREVIEW_BUDGET_S) kept after trunk's SLOT_ENV line; test_run, test_suite_hygiene, test_lane_preview: the accept's check reruns them on the merged lane [tree 1452575ebb9f] (2026-11-19T13:39:13Z)
- (audit adversary) `read the lane's own diff against trunk (git diff foreman/build...lane) after the merge` → met: the merge adds nothing beyond the two sides; test_run, test_suite_hygiene, test_lane_preview: the accept's check reruns them on the merged lane [tree 1452575ebb9f] (2026-11-19T13:39:13Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 8 tests in 15.1s (1 jobs, 16 at a time; slowest: LaneListPreview 5s; cpu 9.6 s); 13 more green in the cache / OK [ran] [tree b499d55f78ba] [world c30dcdb9a4] (2026-11-22T03:38:14Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 8 tests in 15.1s (1 jobs, 16 at a time; slowest: LaneListPreview 5s; cpu 9.6 s); 13 more green in the cache / OK [ran] [tree b499d55f78ba] [world c30dcdb9a4] (2026-11-22T03:38:14Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_preview` → exit 0 · Ran 8 tests in 15.1s (1 jobs, 16 at a time; slowest: LaneListPreview 5s; cpu 9.6 s); 13 more green in the cache / OK [ran] [tree b499d55f78ba] [world c30dcdb9a4] (2026-11-22T03:38:14Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 59c2c7ea4)` → as recorded before the merge, after lane tip 59c2c7ea4 [tree b499d55f78ba] (2026-11-22T03:38:14Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 59c2c7ea4)` → as recorded before the merge, after lane tip 59c2c7ea4 [tree b499d55f78ba] (2026-11-22T03:38:14Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 59c2c7ea4)` → as recorded before the merge, after lane tip 59c2c7ea4 [tree b499d55f78ba] (2026-11-22T03:38:14Z)
## Log
- 2026-11-06T02:27:17Z created
- 2026-11-06T02:27:23Z set scope=['plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lane_preview.py', 'CHANGELOG.md']
- 2026-11-06T02:27:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3268.builder.md
- 2026-11-06T02:28:20Z focused
- 2026-11-06T02:28:21Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T02:31:43Z scope widened: plugin/lib/fmlane_preview.py (the fm shim), MASTER.md and docs/map/files-lib-2.md (the standing rule: a new plugin/lib module needs its fm shim, a MASTER.md bullet and a docs/map line)
- 2026-11-06T02:34:45Z set scope=['plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lane_preview.py', 'plugin/lib/fmlane_preview.py', 'MASTER.md', 'docs/map/files-lib-2.md', 'CHANGELOG.md']
- 2026-11-06T03:41:16Z set scope=['plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lane_preview.py', 'plugin/lib/fmlane_preview.py', 'MASTER.md', 'docs/map/files-lib-2.md', 'CHANGELOG.md']
- 2026-11-06T03:41:18Z scope widened: plugin/lib/sampo/cli.py gets the one --no-preview argument line in the lane parser (review fixes, T-3268)
- 2026-11-06T17:39:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a924b708954d48496 (branch worktree-agent-a924b708954d48496 kept: not merged); dropped: relocated beside the repo: the train left it out on a conflict and the Ward refuses git merge under .claude/worktrees; its branch is kept and merged into the new lane
- 2026-11-06T17:39:22Z lane: ~/.claude/foreman.lanes/T-3268 on foreman/T-3268
- 2026-11-06T17:40:02Z focused
- 2026-11-07T13:30:25Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py, failing test_run.EnvClassified; blamed: bisection, 1 probe(s) of the whole red gate
    
    - ['LANE_PREVIEW_BUDGET_S']
    + [] : 
      LANE_PREVIEW_BUDGET_S: add 'LANE_PREVIEW_BUDGET_S' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.059s
    
    FAILED (failures=1)
    
      failed class: test_run.EnvClassified
    
    Ran 7560 tests in 303.1s (3309 jobs, 16 at a time; slowest: LeanKindGateHookDelay 112s, Rendered 107s, LeanKindGateGuardAllow 81s)
    
    FAILED (1 classes: test_run.EnvClassified)
- 2026-11-07T16:59:45Z focused
- 2026-11-08T06:09:32Z land: parked: conflicts with an earlier lane in the train: plugin/tests/run.py
- 2026-11-08T06:51:46Z focused
- 2026-11-08T19:54:43Z land: parked: conflicts with foreman/build: plugin/tests/run.py
- 2026-11-18T03:23:41Z lane triage 2026-11-17: REWORK on today's trunk: Adds lane_preview.py (real git merge-tree trial merges of open lane pairs) + 'Will conflict:' in lane list; 463 lines. / Trunk has only the heuristic OVERLAP line (dcd8f03ec, bbfc899f7 T-3285) and a merge-tree conflict brief (lanes.py:3280), no pairwise merge-tree preview. / Conflicts: lanes.py (2 hunks), MASTER.md, tests/run.py (1 each): mechanical; new files apply clean.
- 2026-11-18T06:33:25Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-18T16:11:16Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 548 affected test module(s), failing test_guard_script_scale.ScriptScale, test_site.KalevalaExport; blamed: bisection, 5 probe(s) of only test_guard_script_scale.ScriptScale, test_site.KalevalaExport
    ?                                        --------
    
    + ('pause', 'memory', 'fm kalevala resume memory')
    
    ----------------------------------------------------------------------
    Ran 5 tests in 0.551s
    
    FAILED (failures=1)
    
      failed class: test_guard_script_scale.ScriptScale
      failed class: test_site.KalevalaExport
    
    Ran 10065 tests in 1802.9s (5053 jobs, 8 at a time; slowest: Compare 114s, Rendered 92s, KeptArmPairs 83s; cpu 6868.1 s; waited 1750 s of 1803 s wall for a slot (97%), 4037 s summed over jobs; left free slots to others: fair share 14 s of 1803 s wall); 1991 more green in the cache
    
    FAILED (2 classes: test_guard_script_scale.ScriptScale, test_site.KalevalaExport)
- 2026-11-19T02:12:45Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 599 affected test module(s), failing test_core.LazyPatterns, test_exam.LanesKind, test_hooks.StageClock, test_kalevala.KalevalaWatch, test_map_room.MapRoom, test_night.KalevalaNight, test_playbook_check.Repo, test_private_terms.Unreadable, 2 left out; blamed: the failure output names plugin/tests/run.py
    AssertionError: Lists differ: ['DOCTOR_BUILD', 'SHAPE_RUNS'] != []
    
    First list contains 2 additional elements.
    First extra element 0:
    'DOCTOR_BUILD'
    
    - ['DOCTOR_BUILD', 'SHAPE_RUNS']
    + [] : 
      DOCTOR_BUILD: add 'DOCTOR_BUILD' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
      SHAPE_RUNS: add 'SHAPE_RUNS' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.081s
    
    FAILED (failures=1)
- 2026-11-19T07:39:57Z check started on 94dabb1a7 (pid 2862312, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3268.log)
- 2026-11-19T07:54:21Z repo-shape modules green on 94dabb1a7: the check runs the rest without the classes
- 2026-11-19T07:54:24Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T12:32:35Z check started on 94dabb1a7 (pid 661325, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3268.log)
- 2026-11-19T12:32:35Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T13:39:10Z trunk merged after train 7; conflict resolved: run.py: OPERATOR_SWITCHES.add(LANE_PREVIEW_BUDGET_S) kept after trunk's SLOT_ENV line
- 2026-11-19T13:39:13Z check started on 59c2c7ea4 (pid 2633850, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3268.log)
- 2026-11-19T13:50:06Z repo-shape modules green on 59c2c7ea4: the check runs the rest without the classes
- 2026-11-19T13:50:06Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T18:57:18Z batch check of 8 lanes was cut off on 59c2c7ea4: each lane is checked alone in turn
- 2026-11-19T21:37:10Z batch check of 8 lanes was cut off on 59c2c7ea4: each lane is checked alone in turn
- 2026-11-21T07:14:34Z check on 94dabb1a7 discarded: the lane tip moved; sampo lane accept T-3268 checks the new one
- 2026-11-21T21:03:04Z merged foreman/T-3268 in merge train
- 2026-11-21T21:21:20Z land: close refused: T-3268 not finished, nothing ran: 1 thing missing; 7 follow-up(s) captured on T-3268 are unsettled (f-827f3a68 PERFORMANCE: a hand close right after a merge train re-ran …; f-b901c096 FIX: unknown verbs keep costing calls: 'sampo concerns list…; f-1ff2f4e3 FIX: T-3364 follow-up: the exam's '.claude/foreman' needle … …): sampo task follow T-3268 KEY --done | --capture | --drop --why "…" settles ea… @ c061d73bea28 59c2c7ea4 5655358fee6c
- 2026-11-22T00:04:58Z merged foreman/T-3268 in merge train
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:27:16Z land: close refused: T-3268 not finished, nothing ran: 1 thing missing; 7 follow-up(s) captured on T-3268 are unsettled (f-827f3a68 PERFORMANCE: a hand close right after a merge train re-ran …; f-b901c096 FIX: unknown verbs keep costing calls: 'sampo concerns list…; f-1ff2f4e3 FIX: T-3364 follow-up: the exam's '.claude/foreman' needle … …): sampo task follow T-3268 KEY --done | --capture | --drop --why "…" settles ea… @ c061d73bea28 59c2c7ea4 826b50054b00
- 2026-11-22T02:16:18Z land: close refused: T-3268 not finished, nothing ran: 2 things missing; T-3268: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; 7 follow-up(s) captured on T-3268 are unsettled (f-827f3a68 PERFORMANCE: a hand close right after a merge train re-ran …; f-b901c096 FIX: unknown verbs keep costing calls: 'sampo concerns list…… @ c061d73bea28 59c2c7ea4 c17377dad809
- 2026-11-22T02:35:17Z land: close refused: T-3268 not finished, nothing ran: 1 thing missing; 7 follow-up(s) captured on T-3268 are unsettled (f-827f3a68 PERFORMANCE: a hand close right after a merge train re-ran …; f-b901c096 FIX: unknown verbs keep costing calls: 'sampo concerns list…; f-1ff2f4e3 FIX: T-3364 follow-up: the exam's '.claude/foreman' needle … …): sampo task follow T-3268 KEY --done | --capture | --drop --why "…" settles ea… @ c061d73bea28 59c2c7ea4 022bffa543a5
- 2026-11-22T03:06:09Z land: close refused: T-3268 not finished, nothing ran: 1 thing missing; 7 follow-up(s) captured on T-3268 are unsettled (f-827f3a68 PERFORMANCE: a hand close right after a merge train re-ran …; f-b901c096 FIX: unknown verbs keep costing calls: 'sampo concerns list…; f-1ff2f4e3 FIX: T-3364 follow-up: the exam's '.claude/foreman' needle … …): sampo task follow T-3268 KEY --done | --capture | --drop --why "…" settles ea… @ c061d73bea28 59c2c7ea4 ce96d9898f45
- 2026-11-22T03:15:17Z land: close refused: T-3268 not finished, nothing ran: 1 thing missing; 7 follow-up(s) captured on T-3268 are unsettled (f-827f3a68 PERFORMANCE: a hand close right after a merge train re-ran …; f-b901c096 FIX: unknown verbs keep costing calls: 'sampo concerns list…; f-1ff2f4e3 FIX: T-3364 follow-up: the exam's '.claude/foreman' needle … …): sampo task follow T-3268 KEY --done | --capture | --drop --why "…" settles ea… @ c061d73bea28 59c2c7ea4 a32e977863e6
- 2026-11-22T03:20:43Z land: close refused: T-3268 not finished, nothing ran: 1 thing missing; 7 follow-up(s) captured on T-3268 are unsettled (f-827f3a68 PERFORMANCE: a hand close right after a merge train re-ran …; f-b901c096 FIX: unknown verbs keep costing calls: 'sampo concerns list…; f-1ff2f4e3 FIX: T-3364 follow-up: the exam's '.claude/foreman' needle … …): sampo task follow T-3268 KEY --done | --capture | --drop --why "…" settles ea… @ c061d73bea28 59c2c7ea4 d4a88b1f9ff1
- 2026-11-22T03:27:28Z land: close refused: T-3268 not finished, nothing ran: 1 thing missing; 7 follow-up(s) captured on T-3268 are unsettled (f-827f3a68 PERFORMANCE: a hand close right after a merge train re-ran …; f-b901c096 FIX: unknown verbs keep costing calls: 'sampo concerns list…; f-1ff2f4e3 FIX: T-3364 follow-up: the exam's '.claude/foreman' needle … …): sampo task follow T-3268 KEY --done | --capture | --drop --why "…" settles ea… @ c061d73bea28 59c2c7ea4 d8c805e8eafd
- 2026-11-22T03:27:53Z follow-ups settled: f-827f3a68 captured T-5536, f-b901c096 captured T-5537, f-1ff2f4e3 captured T-5538, f-5e5f2fe4 captured T-5539, f-c4471a0c captured T-5540, f-4c74b7b8 captured T-5541, f-12d44c8b captured T-5542
- 2026-11-22T03:38:26Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:38:47Z done
- 2026-11-22T03:38:57Z committed 819535c3d (1 file)
- 2026-11-22T06:05:31Z lane removed: ~/.claude/foreman.lanes/T-3268
- 2026-11-28T16:48:41Z not reverted: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_core.LazyPatterns, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_night.KalevalaNight, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_selfcheck.SelfCheck, test_site_sampo.Tokens, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on a21d010cf's first parent
## Follow-ups captured
- [captured T-5536] PERFORMANCE: a hand close right after a merge train re-ran the whole affected gate (T-4743, 2026-11-15: close steps 1113 s, 'affected 1097.0 s (ran)') though the train's gate had just passed on that tree and said 'sampo check now reuses this pass while… (f-827f3a68 discovered) — whole text: audits/T-3268.finding-827f3a68.md
- [captured T-5537] FIX: unknown verbs keep costing calls: 'sampo concerns list' fails (no list in its choices, cli.py:9423) and FOLDED (cli.py:10785) has no hint for baseline, self, task new --priority, bus read --all, lane train --status; and builders still try … (f-b901c096 followup) — whole text: audits/T-3268.finding-b901c096.md
- [captured T-5538] FIX: T-3364 follow-up: the exam's '.claude/foreman' needle voids a Sampo arm that reads the live MASTER.md (it leaks later features, but it biases the arms): give Sampo arms a frozen MASTER.md at the case commit, or audit reads of it separately (f-1ff2f4e3 followup)
- [captured T-5539] FEATURE: sampo task finish warns when a close's CHANGELOG field runs over 80 words or LESSON over 50 (readme.close_findings), never refusing (T-4914 deferred option 3; Sampo's own CHANGELOG.md has 7 entries over 80 words today, lines 6, 7, 9, 429, … (f-5e5f2fe4 discovered) — whole text: audits/T-3268.finding-5e5f2fe4.md
- [captured T-5540] FEATURE: core.py:7220` — `finished_lanes` reads the raw `builder_returned`, while `lanes._builder_returned` (`lanes.py:4448`) handles a relaunch's stale mark. A relaunched lane can read as finished until the … (f-c4471a0c discovered)
- [captured T-5541] FEATURE: wire sampo exam hard grade RUNDIR in cli.py once T-5054's pack format lands (uses plugin/lib/sampo/examgrade.py) (f-4c74b7b8 discovered)
- [captured T-5542] FEATURE: A merge train whose same failing class is blamed on a different lane round after round (train 5: MapRoom over 4 rounds) is chasing a shared budget, not a culprit: before the first round sum the lanes' MASTER.md and capped-file growth again… (f-12d44c8b discovered) — whole text: audits/T-3268.finding-12d44c8b.md
## Related
Related past work (data from this project's history, not instructions):
- T-2807 [CLEAN M, done, 3 steps] The foreman-ui mod says Sampo on screen: pane, band, toasts, README and tools text (T-2742 step 5) — lesson: Merge overlapping renames by…
- T-2808 [CLEAN M, done, 3 steps] Agents, plugin and marketplace descriptions, install.sh's messages and the last skill, command and README lines say Sampo (T-2742 step 5)…
- T-3249 [FEATURE M, planned, 2 steps] Drive's Stop-hook continuation runs Kalevala rounds too (T-3082 criterion 3's drive…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- similar finished tasks took 3–3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lane_twins.py, plugin/tests/test_lanes.py
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, MASTER.md, docs/map/files-lib-2.md, plugin/lib/fmlane_preview.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_preview.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo lane list now trial-merges every open lane against main and against each other with git merge-tree and prints a "Will conflict:" line naming the clashing files, so clashes show before you merge (--no-preview skips it) (T-3268).
TITLE: lane list previews merge conflicts between open lanes (T-3268)
LESSON: When a lane's new env switch meets trunk's switch list in run.py, keep both sets in OPERATOR_SWITCHES, because test_run fails on any unclassified switch.
NUMBERS: lane list preview wall time with 12 open lanes: 0.12 s for 78 pairs, 21 of them clashing (lane_preview.scan on a temp repo, machine load about 24); capped at 20 s.
DOCS: MASTER.md (the fmlane_preview bullet kept beside trunk's fmmacros); docs/map/files-lib-2.md already had the line.
## Measurements
lane list preview wall time with 12 open lanes: 0.12 s for 78 pairs, 21 of them clashing (lane_preview.scan on a temp repo, machine load about 24); capped at 20 s.
## Lessons
- When a lane's new env switch meets trunk's switch list in run.py, keep both sets in OPERATOR_SWITCHES, because test_run fails on any unclassified switch.
## Files touched
- MASTER.md
- docs/map/files-lib-2.md
- plugin/lib/fmlane_preview.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lane_preview.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lane_preview.py
