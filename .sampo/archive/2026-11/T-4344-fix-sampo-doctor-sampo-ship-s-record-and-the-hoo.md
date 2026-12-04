---
id: T-4344
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T17:25:19Z
updated: 2026-11-11T18:33:49Z
base: 737dad1878c39d389c017be1c7e1aa92fefed95e
base_tree: 50fe54e9d2dafa8a0bfe956748a3636549c01e58
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-11T17:25:28Z
plan0_scope: []
accepted_at: 1794419017.5
lane_stop: merged 2026-11-11T18:29:27Z
verified: strong
unproven: [docs]
lane_verified: 65662e56945aed940e71dbf05ee15658daa20c4a
---
# FIX: sampo doctor, sampo ship's record and the hook benchmark start a real model call. bench_hooks._scratch_project builds its environment from the caller's and never sets FOREMAN_NO_BACKGROUND, so the UserPromptSubmit hook it measures (prompt 'FIX: a FEATURE!: b CLEAN?: c CONTEXT: d', 8 words) starts a detached 'fm exam steer expand doctor HASH', which runs claude -p on sonnet with a 6 dollar cap (seen live 2026-11-11 from the ship's gate copy). Each doctor, ship and bench run outside the test harness pays for it and adds load; the scratch state is deleted, so the spend is recorded nowhere
## Raw request
> FIX: sampo doctor, sampo ship's record and the hook benchmark start a real model call. bench_hooks._scratch_project builds its environment from the caller's and never sets FOREMAN_NO_BACKGROUND, so the UserPromptSubmit hook it measures (prompt 'FIX: a FEATURE!: b CLEAN?: c CONTEXT: d', 8 words) starts a detached 'fm exam steer expand doctor HASH', which runs claude -p on sonnet with a 6 dollar cap (seen live 2026-11-11 from the ship's gate copy). Each doctor, ship and bench run outside the test harness pays for it and adds load; the scratch state is deleted, so the spend is recorded nowhere
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the scratch project's environment turns background work off even when the caller's does not, and a measured UserPromptSubmit run starts no child — verify with `python3 plugin/tests/run.py test_bench_hooks -k no_background`
- [x] the hook benchmark's own suite stays green — verify with `python3 plugin/tests/run.py test_bench_hooks`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in plugin/tests/test_bench_hooks.py (name contains no_background): with FOREMAN_NO_BACKGROUND removed from the caller's environment, _scratch_project's env has it set, and injection_sizes with a stand-in fm on the plugin path records no 'exam steer expand' start
2. [x] set it in bench_hooks._scratch_project; one sentence in the docs/map line that describes the hook benchmark
## Resume here
## Docs impact
docs/map/ops-1.md (the hook latency line)
## Verification evidence
- `python3 plugin/tests/run.py test_bench_hooks -k no_background` → ✗ exit 1 · Ran 2 tests in 4.2s (1 jobs, 16 at a time; slowest: NoBackground 2s; cpu 4.1 s) / FAILED (1 classes: test_bench_hooks.NoBackground) (start tree + this task's tests) [ran] [tree 47679872edb0] [world c30dcdb9a4] (2026-11-11T17:26:09Z)
- `python3 plugin/tests/run.py test_bench_hooks -k no_background` → ✗ exit 1 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: NoBackground 2s; cpu 2.3 s) / FAILED (1 classes: test_bench_hooks.NoBackground) [ran] [tree 47679872edb0] [world c30dcdb9a4] (2026-11-11T17:26:09Z)
- `python3 plugin/tests/run.py test_bench_hooks -k no_background` → ✗ exit 1 · Ran 2 tests in 4.4s (1 jobs, 16 at a time; slowest: NoBackground 2s; cpu 4.2 s) / FAILED (1 classes: test_bench_hooks.NoBackground) (start tree + this task's tests) [ran] [tree 7a8074098ea0] [world c30dcdb9a4] (2026-11-11T17:26:25Z)
- `python3 plugin/tests/run.py test_bench_hooks -k no_background` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 16 at a time; slowest: NoBackground 2s; cpu 2.5 s) / OK [ran] [tree 7a8074098ea0] [world c30dcdb9a4] (2026-11-11T17:26:25Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_tiers test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_burden_sources test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_annotations test_ci_matrix test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_limit test_exam_smith_findings test_exam_taxonomy test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_proved test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_help test_helpers_env test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_ship test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_moonshot_bench test_motion_score test_motion_verify test_movemod test_never_ran test_nice_runs test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_owner test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_run_cpu test_run_join test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slots test_small_cards test_smith_budget test_smith_cards test_smith_carry test_smith_early_done test_smith_fit test_smith_record test_smith_small test_smith_think test_smoke test_smoke_profiles test_snapshots test_spar test_spec_suite test_speed test_speed_promises test_split test_splits test_stack test_state_volatile test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads test_workflows && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_cli_speed.ForkServer · Ran 8510 tests in 961.1s (2001 jobs, 16 at a time; slowest: Rendered 96s, JudgmentKinds 72s, Ship 67s; cpu 3923.9 s; waited 7632 s for a slot) / FAILED (1 classes: test_cli_speed.ForkServer) [ran] [tree 7a8074098ea0] [world c30dcdb9a4] (2026-11-11T17:42:56Z)
- (step 1) `python3 plugin/tests/run.py test_bench_hooks -k no_background` → exit 0 · Ran 2 tests in 5.7s (1 jobs, 16 at a time; slowest: NoBackground 5s; cpu 3.6 s) / OK [ran] [tree 7a8074098ea0] [world c30dcdb9a4] (2026-11-11T17:43:02Z)
- (step 2) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (63 pass, 17 warn, [ran] [tree 7a8074098ea0] [world c30dcdb9a4] (2026-11-11T17:43:23Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks -k no_background` → exit 0 · Ran 2 tests in 3.6s (1 jobs, 16 at a time; slowest: NoBackground 3s; cpu 3.3 s) / OK [ran] [tree 7a8074098ea0] [world c30dcdb9a4] (2026-11-11T17:43:28Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 16 more green in the cache / OK [ran] [tree 7a8074098ea0] [world c30dcdb9a4] (2026-11-11T17:43:30Z)
- (audit intent) `read the three-file diff at tip 4aa769b19 against both criteria; the red test failed on 'None != 1' before the change and passes after; the cause was seen live (a claude -p child of 'fm exam steer expand doctor' under the ship's gate copy)` → met: _scratch_project sets FOREMAN_NO_BACKGROUND=1 over the caller's environment and leaves the caller's as it was; every function in bench_hooks.py that runs the hook builds its environment there (pinned by a test that reads the file) [tree 7a8074098ea0] (2026-11-11T17:43:35Z)
- (audit edge) `what the benchmark no longer measures, a caller that already sets the variable, a new function that runs the hook with its own environment, other background starts the same switch covers` → the hook's one detached start (a fork and exec, about a millisecond) is no longer inside the measured time: noted, the gate's limits are far above it; an already-set variable stays 1; a new hook-running function that skips the scratch project fails the pin; the switch is the one every background start in hooks.py already honours [tree 7a8074098ea0] (2026-11-11T17:43:35Z)
- (ac 1) `python3 plugin/tests/run.py test_bench_hooks -k no_background` → exit 0 · Ran 2 tests in 5.0s (1 jobs, 16 at a time; slowest: NoBackground 4s; cpu 3.7 s) / OK [ran] [tree bcaaa6e19c87] [world c30dcdb9a4] (2026-11-11T18:30:54Z)
- (ac 2) `python3 plugin/tests/run.py test_bench_hooks` → exit 0 · Ran 4 tests in 9.7s (4 jobs, 16 at a time; slowest: Modules.test_a_hook_run_records_the_plugin_files_its_process_imported 5s, Modules.test_the_hook_writes_only_under_the_temp_dir 1s, CappedScope 0s; c [ran] [tree bcaaa6e19c87] [world c30dcdb9a4] (2026-11-11T18:30:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4aa769b19)` → as recorded before the merge, after lane tip 4aa769b19 [tree bcaaa6e19c87] (2026-11-11T18:30:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4aa769b19)` → as recorded before the merge, after lane tip 4aa769b19 [tree bcaaa6e19c87] (2026-11-11T18:30:54Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4aa769b19)` → as recorded before the merge, after lane tip 4aa769b19 [tree bcaaa6e19c87] (2026-11-11T18:30:54Z)
## Log
- 2026-11-11T17:25:19Z created
- 2026-11-11T17:25:23Z lane: ~/.claude/foreman.lanes/T-4344 on foreman/T-4344
- 2026-11-11T17:25:28Z focused
- 2026-11-11T17:25:28Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-11T18:29:27Z merged foreman/T-4344 in merge train
- 2026-11-11T18:31:12Z done
- 2026-11-11T18:31:19Z committed b20c0160e (1 file)
- 2026-11-11T18:31:22Z lane removed: ~/.claude/foreman.lanes/T-4344
- 2026-11-11T18:33:49Z verified: the full suite is green on 65662e569, which contains 65662e569
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3704 [FIX M, done, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override C…
- research mission-20261102-142447.pack: Genesis gen-3 Mission 5: #12 Staying lean and safe (gen-0.md #12), per the standing mandate 'Genesis: build Foreman into a self-di…
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: sampo doctor, sampo ship's record and the hook benchmark no longer start a detached steer expansion (a paid model call) when run outside the tests: the scratch project they measure in turns background work off (T-4344).
TITLE: sampo doctor, the ship's record and the hook benchmark start no background work (T-4344)
LESSON: A measurement that runs real hooks must set its own environment in full, never inherit the caller's: what the tests' harness sets for every test hid what a user's run does.
NUMBERS: model calls started by one sampo doctor run outside the tests: 1 before (claude -p on sonnet, seen live from the ship's gate copy) → 0.
DOCS: docs/map/ops-1.md (the hook latency line)
## Why not caught
Every test runs with FOREMAN_NO_BACKGROUND=1 set by helpers.py, so no test ever ran the benchmark the way sampo doctor runs it for a user; the scratch state that recorded the call is deleted with the measurement. test_bench_hooks.NoBackground removes the variable from the caller's environment first.
## Measurements
model calls started by one sampo doctor run outside the tests: 1 before (claude -p on sonnet, seen live from the ship's gate copy) → 0.
## Lessons
- A measurement that runs real hooks must set its own environment in full, never inherit the caller's: what the tests' harness sets for every test hid what a user's run does.
## Files touched
- docs/map/ops-1.md
- plugin/tests/bench_hooks.py
- plugin/tests/test_bench_hooks.py
