---
id: T-5001
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/panels.py, plugin/lib/sampo/panelhtml.py, plugin/cards/_lib/panelkit.py, plugin/tests/test_panel_kinds.py, plugin/tests/test_panels.py, plugin/lib/sampo/custompanels.py, plugin/lib/sampo/cli.py, plugin/lib/fmguard.py, plugin/lib/fmcustompanels.py, plugin/tests/test_custompanels.py, plugin/tests/test_guard.py, MASTER.md, docs/map/files-lib-5.md]
depends_on: []
source: user
created: 2026-11-18T20:14:49Z
updated: 2026-12-03T13:02:07Z
builder_model: haiku
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T03:40:54Z
plan0_scope: []
reviewed_tip: 93a9a8d94c70b5707707119fac9627abc1f3e9c1
check_state: red
check_tip: ffcca3d18a0c40419746a51d2bd09e3ac1739294
check_tries: 1
check_first: 1795107072
check_log: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5001.log
check_code: 9b454e4ecd6f
check_failed: test_cli.HelpRegistrations
lane_stop_tip: ffcca3d18a0c40419746a51d2bd09e3ac1739294
recoveries: [red_after_merge@2026-11-22T04:01:49Z, run_unfinished@2026-11-27T11:52:42Z]
plan_verify: [python3 -m pytest plugin/tests/test_panel_kinds.py -q, python3 -m pytest plugin/tests/test_panels.py -q]
lane: ~/.claude/foreman.lanes/T-5001
lane_branch: foreman/T-5001
base: 33af694c8309a563bf370099a851daf954382d9b
base_tree: 0608cf726c1f75649a03abbdb37c2d9dd5f16550
lane_started: 2026-11-27T10:52:40Z
review_tree: f34cce8665be
run_kept: ~/.claude/foreman.lanes/T-5001
pilot_for: tip:93a9a8d94c70b5707707119fac9627abc1f3e9c1
pilot_tip: 93a9a8d94c70b5707707119fac9627abc1f3e9c1
pilot_code: 726a5b58a5c8
pilot_ok: [edge:93a9a8d94c70b5707707119fac9627abc1f3e9c1, operator:93a9a8d94c70b5707707119fac9627abc1f3e9c1]
pilot_reason: 
pilot_done_at: 2026-11-30T04:27:14Z
pilot_exc_tip: 93a9a8d94c70b5707707119fac9627abc1f3e9c1
pilot_exc_tries: 1
resume_why: its builder stopped with nothing running in its lane for 1.0 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
pilot_inputs: 5a1e8583e190e2de1924ca066169205f1682cc4623cc9b974ca624e4bfbd58dd
pilot_exc_code: 726a5b58a5c8
pilot_exc_at: 2026-11-30T04:27:14Z
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T12:16:11Z
changes_asked_tree: f34cce8665be
pilot_done_for: tip:93a9a8d94c70b5707707119fac9627abc1f3e9c1
pilot_done_tip: 93a9a8d94c70b5707707119fac9627abc1f3e9c1
pilot_outcome: accepted
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, fetch(, 1 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_tip: 93a9a8d94c70b5707707119fac9627abc1f3e9c1
accepted_at: 1796013944.0
lane_stop: merged 2026-11-30T05:22:51Z
parked_tip: 93a9a8d94c70b5707707119fac9627abc1f3e9c1
---
# Custom panels backend: sources and kit rendering (slice of T-3740)
## Raw request
> Custom panels backend: sources and kit rendering (slice of T-3740)
## Interpretation
Reading 1 (chosen): server-side backend module: defs, sources, kit check and SVG render via panelkit, sample preview, CLI verbs; no UI. Reading 2 (ruled out): draw kit kinds as canvas in board.js, because the kit is Python SVG and board.js is held by another lane.
## Assumptions (confidence)
## Acceptance criteria
- [x] a custom panel def (kit kind plus a JSON file or 127.0.0.1 URL source, cadence) loads from project and user config, its data is checked by the kit and drawn to SVG, sample data previews it, a repo-defined command is refused and named, a user-config command runs niced with a timeout — verify with `python3 plugin/tests/run.py test_custompanels`
## Non-goals
## Approach (options → choice → why)
1) use what exists: panelkit.check_data and panel_svg render a def plus fetched data to SVG; new custompanels.py holds defs in project .sampo/panels.json and user config panels.json, sources file or http 127.0.0.1 or user-config command only; likely outcome: ~250 lines, no shared-file conflicts. 2) do less: file sources only, fails if the criteria need URL and command. 3) put it in panels.py, fails if T-3733 lane edits that file. Choice 1 (88%): new module, only cli.py gets a small verb registration.
## Risks and rollback
panelkit lives at plugin/cards/_lib/panelkit.py (KINDS, kind, check_data(name, data) line ~731, panel_svg(p, T, n, ident, nested) ~763, theme()); import it as panels.py does (grep panelkit in plugin/lib/sampo/panels.py). T-3736 is editing panelkit.py: only import it, never edit it. Rollback: delete custompanels.py, its test and the cli.py verb.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/custompanels.py, plugin/tests/test_custompanels.py.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_custompanels.py
2. [x] plugin/lib/sampo/custompanels.py: defs, sources, cadence cache, refusal, sample preview
3. [x] sampo board panel add|list|rm|preview in cli.py
## Resume here
<!-- auto -->
- 2026-11-27T12:07:56Z steps 3/3 done
- git: foreman/T-5001; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_guard.py
- ruled out: the USER_ONLY table (blocks every harmless board --cmd and changes the dangerous categories).
- failures met: sampo: error: unrecognized arguments: --deadline — did you mean --drain?; valueerror: conflicting subparser: board; t-0: evidence recorded (✗ exit 0 (never ran: no tests ran) · ran 0 tests in 0.0s (0 jobs,…
## Docs impact
MASTER.md bullet for fmcustompanels and the docs/map/files-lib-5.md line (both in the cherry-picked commit); the board verb's help text in cli.py now lists panel (T-5001)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60` → exit 0 · Ran 38 tests in 151.1s (6 jobs, 8 at a time; slowest: Sources 4s, Cli 4s, Drawing 1s; cpu 10.5 s; waited 135 s of 151 s wall for a slot (89%), 510 s summed over jobs) / OK [ran] [tree 0d7fa10c36d1] [world c30dcdb9a4] (2026-11-19T03:48:13Z)
- (step 3) `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60` → exit 0 · Ran 38 tests in 151.1s (6 jobs, 8 at a time; slowest: Sources 4s, Cli 4s, Drawing 1s; cpu 10.5 s; waited 135 s of 151 s wall for a slot (89%), 510 s summed over jobs) / OK [ran] [tree 0d7fa10c36d1] [world c30dcdb9a4] [rewound] (2026-11-19T03:48:13Z)
- (step 2) `python3 plugin/tests/run.py test_custompanels` → exit 0 · Ran 27 tests in 28.9s (4 jobs, 8 at a time; slowest: Sources 3s, Cli 1s, Drawing 1s; cpu 5.4 s; waited 20 s of 29 s wall for a slot (70%), 47 s summed over jobs); 11 more green in the cache / OK [ran] [tree f5bbb48278a2] [world c30dcdb9a4] [rewound] (2026-11-19T03:59:56Z)
- (step 3) `python3 plugin/tests/run.py test_custompanels -k Cli` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 8 at a time; slowest: Cli 1s; cpu 1.4 s) / OK [ran] [tree f5bbb48278a2] [world c30dcdb9a4] [rewound] (2026-11-19T04:00:01Z)
- (ac 1) `python3 plugin/tests/run.py test_custompanels` → exit 0 · Ran 8 tests in 6.1s (1 jobs, 8 at a time; slowest: Defs 0s; cpu 4.2 s); 30 more green in the cache / OK [ran] [tree f5bbb48278a2] [world c30dcdb9a4] (2026-11-19T04:00:08Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25` → exit 0 · Ran 43 tests in 24.5s (7 jobs, 8 at a time; slowest: Sources 5s, Cli 1s, Drawing 1s; cpu 6.8 s; waited 15 s of 24 s wall for a slot (62%), 43 s summed over jobs) / OK [ran] [tree 5a54ee423fd3] [world c30dcdb9a4] (2026-11-19T04:04:38Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25` → exit 0 · Ran 43 tests in 24.5s (7 jobs, 8 at a time; slowest: Sources 5s, Cli 1s, Drawing 1s; cpu 6.8 s; waited 15 s of 24 s wall for a slot (62%), 43 s summed over jobs) / OK [ran] [tree 5a54ee423fd3] [world c30dcdb9a4] [rewound] (2026-11-19T04:04:38Z)
- (step 3) `python3 plugin/tests/run.py test_custompanels` → exit 0 · Ran 0 tests in 2.3s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 43 more green in the cache / OK [ran] [tree 5a54ee423fd3] [world c30dcdb9a4] [rewound] (2026-11-19T04:04:42Z)
- (audit intent) `Read criterion against custompanels.py, CLI wiring and tests` → ok: every clause has code and a test [tree 5594a56bf914] (2026-11-19T04:05:04Z)
- (audit adversary) `Followed command, file, url, terminal output, svg and refused-def preview paths` → fixed: unhashable kind, control chars in output, unchecked sample preview; command/file/url guards held [tree 5594a56bf914] (2026-11-19T04:05:05Z)
- (audit edge) `Walked no-network, slow, huge, corrupt, concurrent cases` → fixed: concurrent fetch reads once; low items (trickle, failure cache, stderr cap, OSError) noted [tree 5594a56bf914] (2026-11-19T04:05:05Z)
- (audit operator) `Compared MASTER.md and file map to code, multiplied draw cost` → ok: docs match code; per-draw palette cost low [tree 5594a56bf914] (2026-11-19T04:05:06Z)
- (audit maintainer) `Read 57 tests against behaviours` → fixed: ReviewFixes tests added red first; nice test weakness low [tree 5594a56bf914] (2026-11-19T04:05:06Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels` → exit 0 · Ran 46 tests in 10.3s (7 jobs, 8 at a time; slowest: Sources 4s, ReviewFixes 4s, Drawing 1s; cpu 5.2 s) / OK [ran] [tree 1a127ae88167] [world c30dcdb9a4] (2026-11-19T07:10:52Z)
- (audit intent) `review HIGH fix 098cebadb: board is in FM_STORING and _fm_stored reads --cmd for board` → met: test_guard fm_runs_for_claude refuses rm -rf ~ and npm publish as --cmd and --cmd=; test_custompanels 46 green [tree 1a127ae88167] (2026-11-19T07:27:06Z)
- (audit adversary) `a stored --cmd, a stderr flood, a trickle in headers or body` → ok: --cmd judged as Bash with the $X probe; stderr capped at MAX_BYTES; a socket timer cuts a trickle at the deadline. Residue: hand-edited panels.json is the config-dir rule's [tree 1a127ae88167] (2026-11-19T07:27:06Z)
- (audit edge) `FIFO as panels.json, failed tempfile, a reply finishing exactly at the deadline` → ok: O_NONBLOCK plus a regular-file check; each has a test; the trickle timing bound has about 2 s slack under load [tree 1a127ae88167] (2026-11-19T07:27:06Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the criterion against custompanels.py, the CLI wiring and test_custompanels.py: def kinds, file/url/cmd sources, cadence, project plus user loading, kit check,` → ok: every clause of the criterion has code and a test. Surprises: a failed read is kept the full cadence (low); the CLI preview of a user cmd runs the command (intended); the shim fmcustompanels.py follows the 181-file convention. [tree 326750e58d5e] (2026-11-19T16:51:11Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed the repo's panels.json and the sources it names into: command run (refused for project at load and again at _cmd_data), file path (realpath+commonpath, O` → changes needed: unhashable kind crashes loading (HIGH, line 119); control characters reach the terminal through file paths, field names and kit error text (MEDIUM); refused-def sample preview runs on an unchecked dict (MEDIUM). The command, file and URL guards held. A project url def still sends a G [tree 326750e58d5e] (2026-11-19T16:51:11Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked no-network, slow, huge, corrupt and concurrent cases through _read_defs, _file_data, _url_data, _cmd_data, fetch and _edit, plus NaN/Infinity cadence (kit range` → changes needed: concurrent fetches each read the source (MEDIUM); the trickle deadline is PLAUSIBLE-broken; a failure is kept up to a day; stderr uncapped; OSError uncaught in cmd_board. Missing file, bad JSON, over-size, down server and absent nice all end as errors, not crashes. [tree 326750e58d5e] (2026-11-19T16:51:11Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Compared MASTER.md and docs/map/files-lib-5.md to the code (cadence 5..86400 default 60, timeout 1..60, user wins a shared name, MAX_BYTES, CACHE_MAX), checked the` → ok with notes: docs match the code; MASTER.md bullet and file-map line follow the one-line-per-module format; the per-draw palette (git ls-files + CSS) costs 64 subprocesses per refresh at the 64-panel cap (low). CHANGELOG not checked (the repo adds changelog lines at close). cmd_board merge conflic [tree 326750e58d5e] (2026-11-19T16:51:11Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the 57 tests against each behaviour: matched helper use (c.write_atomic, c.lock_hold, panels.kit), looked for dead code and for tests that would pass withou` → changes needed (low): the nice test is weak, no test for unhashable kind, trickle, escapes, `rm --user`, default preview; the `what` argument is parsed but unused; no test was run red first. No duplicated helpers; the code matches the repo's style. I could not run the tests (read-only). [tree 326750e58d5e] (2026-11-19T16:51:11Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_hubs test_affected_rules test_affected_subprocess test_affected_symbols test_agents test_ahead test_ambient test_anergy test_approve_reads test_audit test_audit_run test_auto_evidence test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breakage_probe test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_burden_sources test_bus test_callcards test_cardauthor test_cardmine test_cards_at_prompt test_cargo_disk test_cargo_lanes test_check_log test_check_paths test_check_progress test_ci_annotations test_ci_shards test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_compact test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cost_sources test_cpu test_cpu_cap_count test_crash_hygiene test_critique test_ctx_variant test_custompanels test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_evidence_background test_evidence_quality test_evidence_tail test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fits test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_helpers_env test_home_slug test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_install test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stale_lock test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_leftover_procs test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macos_portable test_macros test_mandate test_map test_map_room test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outline_grep test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_clock test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_profile_autonomy test_progress test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_recover test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_bounded_closes test_run_cache test_run_cpu test_run_join test_run_lend test_run_orphan test_run_record test_run_small_slot test_run_wait_wall test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slot_own_share test_slot_priority test_slot_small_wait test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_keep_split test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_think test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_state_volatile test_statusline_ui test_steer test_steer_compile test_steer_two_questions test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_task_reads test_task_show_full test_task_verbs_in_lane test_taste test_taste_ledger test_taste_more test_tidy test_tmp_shared_runs test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_first_failure test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_veto_judged test_vetoes test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads test_workflow_lint && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md: `fm board` isn't an fm command; docs/map/files-lib-5.md: `fm board` isn't an fm command · ✗ exit 1 · test_cli.HelpRegistrations · Ran 10858 tests in 9832.8s (4556 jobs, 4 at a time; slowest: Compare 107s, KeptArmPairs 84s, KeptArmSameArm 64s; cpu 5871.3 s; waited 9809 s of 9833 s wall for a slot (100%), 31942 s summed over jobs; left free slots to others: a priority run 12 s of 9833 s wall); 1891 more green in the cache; joined 2 (9 tests green in a run beside this one) / FAILED (1 classes: test_cli.HelpRegistrations) [ran] [tree 326750e58d5e] [world c30dcdb9a4] (2026-11-21T02:30:20Z)
- (step 1) `python3 plugin/tests/run.py test_custompanels` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 6.7s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s; cpu 6.1 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 03b1fc47d678] [world c30dcdb9a4] (2026-11-27T10:53:21Z)
- (ac 1) `python3 plugin/tests/run.py test_custompanels` → exit 0 · Ran 46 tests in 11.4s (7 jobs, 16 at a time; slowest: Sources 4s, ReviewFixes 3s, Drawing 1s; cpu 7.9 s) / OK [ran] [tree fa9a859b1fa3] [world c30dcdb9a4] (2026-11-27T10:57:08Z)
- (step 3) `python3 plugin/tests/run.py test_custompanels` → exit 0 · Ran 46 tests in 11.4s (7 jobs, 16 at a time; slowest: Sources 4s, ReviewFixes 3s, Drawing 1s; cpu 7.9 s) / OK [ran] [tree fa9a859b1fa3] [world c30dcdb9a4] (2026-11-27T10:57:08Z)
- (step 2) `python3 plugin/tests/run.py test_custompanels test_guard` → ✗ exit 1 · Ran 912 tests in 179.4s (285 jobs, 16 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 27s, ScriptReadSpeed 25s, SameAsFm 19s; cpu 392.4 s; waited 128 s of 179 s wall for a slot (71%), 1595 s summed over jobs; left free slots to others: a priority run 6 s of 179 s wall) / FAILED (4 classes: test_custompanels.ReviewFixes, test_guard_hardening.Trust.test_asks_are_counted_per_session_side_by_side, test_guard_hardening.Trust.test_the_same_ask_again_and_again_gets_a_batching_note, test_custompanels.Cli) [ran] [tree fa9a859b1fa3] [world c30dcdb9a4] (2026-11-27T10:57:11Z)
- (step 2) `python3 plugin/tests/run.py test_custompanels` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.6 s); 46 more green in the cache / OK [ran] [tree fa9a859b1fa3] [world c30dcdb9a4] (2026-11-27T10:58:35Z)
- (step 3) `python3 plugin/tests/run.py test_custompanels test_cli test_guard` → exit 0 · Ran 34 tests in 22.4s (23 jobs, 16 at a time; slowest: Hook 3s, Journey 2s, Sample 2s; cpu 28.0 s); 1086 more green in the cache / OK [ran] [tree fa9a859b1fa3] [world c30dcdb9a4] (2026-11-27T10:59:00Z)
- (ac 1) `python3 plugin/tests/run.py test_custompanels` → exit 0 · Ran 0 tests in 4.0s (0 jobs, 16 at a time; slowest: ; cpu 3.7 s); 46 more green in the cache / OK [ran] [tree fa9a859b1fa3] [world c30dcdb9a4] (2026-11-27T11:01:34Z)
- (ac 1) `python3 plugin/tests/run.py test_custompanels 2>&1 | grep -E 'FAIL|ERROR|Ran|^OK|FAILED' | head -10` → exit 0 · Ran 49 tests in 7.7s (20 jobs, 16 at a time; slowest: ReviewFixes 3s, Sources.test_a_redirect_is_not_followed 1s, Sources.test_a_command_past_its_timeout_is_stopped 1s; cpu 8.8 s) / OK [ran] [tree e0b3adbcd8cb] [world c30dcdb9a4] (2026-11-27T11:06:04Z)
- (ac 1) `python3 plugin/tests/run.py test_guard test_guard_exec_vectors test_custompanels test_cli 2>&1 | grep -v "^run.py:" | grep -i "fail\|error\|^Ran\|^OK" | head -10` → exit 0 · Ran 308 tests in 46.2s (161 jobs, 16 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 16s, SameAsFm 14s, PluginChanges 10s; cpu 161.2 s; waited 18 s of 46 s wall for a slot (40%), 126 s summed over jobs); 815 more green in the cache / OK [ran] [tree fa2c03af032f] [world c30dcdb9a4] (2026-11-27T11:22:52Z)
- (audit intent) `read every acceptance criterion against the diff and ran test_custompanels, test_cli, test_guard, test_guard_exec_vectors` → met: defs load from project and user config; kit check and SVG draw; sample preview; repo command refused and named; user command niced with timeout; 1,123 tests green [tree 63f9a20a94df] (2026-11-27T11:41:53Z)
- (audit adversary) `/security-review via two fm-reviewer rounds: round 1 found a MEDIUM (stored board --user --cmd runs unattended); round 2 found quoted-; and option-order bypasses, then a HIGH computed --$(echo cmd) word; each fixed test-first in the guard (commits 67b5b13e8, 2e8b761e2, fac0693e3, 4a1c611d6, next); the last fix (braces, globs, self-authorize) is covered by test rows, not re-reviewed (two-round limit)` → all reported bypasses now refused with self-authorize; destructive sinks cleared (killpg targets a real Popen child; Popen errors raise before the try); the final shell-fill rule is test-covered, not independently re-reviewed [tree 2a8fee66bb5e] (2026-11-27T11:50:26Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_guard test_guard_exec_vectors test_custompanels test_cli 2>&1 | grep -v '^run.py:' | grep -iE 'FAIL|error|^Ran|^OK|arg=' | head -30` → exit 0 · Ran 1052 tests in 308.1s (394 jobs, 16 at a time; slowest: ScriptReadSpeed 23s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 19s, SameAsFm 14s; cpu 464.8 s; waited 278 s of 308 s wall for a slot (90%), 3948 s summed over jobs; left free slots to others: a priority run 60 s of 308 s wall); 72 more green in the cache / OK [ran] [tree 4f8c281568da] [world c30dcdb9a4] (2026-11-27T12:05:23Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_guard test_guard_exec_vectors test_custompanels test_cli 2>&1 | grep -v '^run.py:' | grep -iE 'FAIL|error|^Ran|^OK|arg=' | head -30` → exit 0 · Ran 1015 tests in 254.8s (396 jobs, 16 at a time; slowest: ScriptReadSpeed 23s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 19s, Latency 13s; cpu 439.7 s; waited 225 s of 255 s wall for a slot (88%), 3124 s summed over jobs; left free slots to others: a priority run 37 s of 255 s wall); 109 more green in the cache / OK [ran] [tree 691103edae46] [world c30dcdb9a4] (2026-11-27T12:10:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-27T12:43:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-27T12:43:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-27T12:48:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-27T12:48:57Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-27T12:48:57Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-27T15:56:20Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-27T15:56:21Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-27T15:56:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-27T20:53:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-27T20:53:33Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-27T20:53:34Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-27T20:53:34Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-27T22:33:56Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-27T22:33:56Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-27T22:33:57Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-27T22:33:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T01:42:43Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T01:42:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T01:42:43Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T09:34:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T09:34:11Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T09:34:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T12:22:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T12:22:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T12:22:48Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-28T12:22:49Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-28T17:42:43Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-28T17:42:43Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-28T17:42:43Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-28T17:42:44Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-28T22:04:43Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-28T22:04:44Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-28T22:04:44Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-28T22:04:44Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T05:35:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T05:35:52Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T05:35:52Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T05:35:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T06:44:39Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T06:44:39Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T06:44:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T06:50:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T06:50:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T06:50:38Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-29T08:30:04Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-29T08:30:04Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree f34cce8665be] (2026-11-29T08:30:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T12:24:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-29T12:24:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-30T04:45:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-30T04:45:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-30T04:45:40Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-30T04:45:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f34cce8665be] (2026-11-30T04:45:40Z)
## Log
- 2026-11-18T20:14:49Z created
- 2026-11-18T20:14:57Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_custompanels`
- 2026-11-19T03:40:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5001.builder.md
- 2026-11-19T03:40:54Z focused
- 2026-11-19T03:40:54Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T04:00:24Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T07:08:07Z focused
- 2026-11-19T16:51:12Z check started on ffcca3d18 (pid 961584, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5001.log)
- 2026-11-19T16:51:12Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T21:07:23Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T02:30:20Z its lane's check is red: test_cli.HelpRegistrations (tip ffcca3d18; no retry until the tip moves)
- 2026-11-21T07:15:29Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 559 affected test module(s), failing test_cli.HelpRegistrations; blamed: bisection, 3 probe(s) of only test_cli.HelpRegistrations
    '171'
    
    - ['171']
    + [] : positions shared
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.033s
    
    FAILED (failures=1)
    
      failed class: test_cli.HelpRegistrations
    
    Ran 11083 tests in 6602.3s (4451 jobs, 4 at a time; slowest: Compare 106s, KeptArmPairs 82s, KeptArmSameArm 63s; cpu 5601.0 s; waited 6568 s of 6602 s wall for a slot (99%), 19908 s summed over jobs; left free slots to others: fair share 2 s of 6602 s wall); 1375 more green in the cache; joined 21 (71 tests green in a run beside this one)
    
    FAILED (1 classes: test_cli.HelpRegistrations)
- 2026-11-21T19:33:26Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 559 affected test module(s), failing test_cli.HelpRegistrations; blamed: bisection, 3 probe(s) of only test_cli.HelpRegistrations
    '171'
    
    - ['171']
    + [] : positions shared
    
    -----------------------------------------…
- 2026-11-22T04:01:49Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 removed, work kept on worktree-wf_d2336386-b87-3 — recovery 1 of 2: red after merge
- 2026-11-27T10:52:22Z planning pass: scope plugin/lib/sampo/panels.py, plugin/lib/sampo/panelhtml.py, plugin/cards/_lib/panelkit.py, plugin/tests/test_panel_kinds.py, plugin/tests/test_panels.py
- 2026-11-27T10:52:34Z lane: ~/.claude/foreman.lanes/T-5001 on foreman/T-5001
- 2026-11-27T10:52:35Z focused
- 2026-11-27T10:52:43Z rewind: the working files (tree cb25340c6f1d) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-11-27T10:52:47Z focused
- 2026-11-27T10:59:11Z set scope=['plugin/lib/sampo/panels.py', 'plugin/lib/sampo/panelhtml.py', 'plugin/cards/_lib/panelkit.py', 'plugin/tests/test_panel_kinds.py', 'plugin/tests/test_panels.py', 'plugin/lib/sampo/custompanels.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/fmguard.py', 'plugin/lib/fmcustompanels.py', 'plugin/tests/test_custompanels.py', 'plugin/tests/test_guard.py', 'MASTER.md', 'docs/map/files-lib-5.md']
- 2026-11-27T10:59:11Z scope: the backend's own module, its tests, the sampo board panel verb (cli.py), the guard's board --cmd (fmguard.py, test_guard.py), its fm entry and the MASTER/docs map lines: each is the brief's files, restored from the earlier build
- 2026-11-27T11:19:49Z hypothesis: the board --user --cmd refusal must be appended after the command categories, scanned from the whole text at the top-level check_bash; a per-command hook in the chain loop ran before the rm-outside/publish/system findings. Ruled out: the USER_ONLY table (blocks every harmless board --cmd and changes the dangerous categories).
- 2026-11-27T11:59:07Z hypothesis: an unquoted ( in a board panel add word is read as unparseable, so the guard returns nothing; bash with extglob on a prior line expands @(…) to --cmd. Probing with bash -c echo first
- 2026-11-27T12:00:04Z hypothesis confirmed: an unquoted extglob word (@(cmd|cmd2)) is split by the guard's tokenizer at its (, so _board_store_hit never sees --cmd; bash expands it to --cmd when a file --cmd exists after shopt -s extglob on an earlier line. Fix: refuse extglob words as system in check_bash; revert the ineffective (| set addition
- 2026-11-27T12:43:58Z lane pilot: changes needed: intent, adversary, edge with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/fmguard.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T13:19:45Z blocked: its builder stopped with nothing running in its lane for 1.0 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T13:40:18Z lane pilot: reviewed at 9f9f5a9cd3c7, changes needed: waiting for the builder's next commit
- 2026-11-27T14:32:28Z lane pilot: reviewed at 9f9f5a9cd3c7, changes needed: waiting for the builder's next commit
- 2026-11-28T22:07:40Z lane pilot: reviewed at 9f9f5a9cd3c7, changes needed: waiting for the builder's next commit
- 2026-11-28T22:52:47Z lane pilot: reviewed at 9f9f5a9cd3c7, changes needed: waiting for the builder's next commit
- 2026-11-29T03:18:19Z lane pilot: reviewed at 9f9f5a9cd3c7, changes needed: waiting for the builder's next commit
- 2026-11-29T04:18:20Z lane pilot: reviewed at 9f9f5a9cd3c7, changes needed: waiting for the builder's next commit
- 2026-11-29T05:03:22Z lane pilot: reviewed at 9f9f5a9cd3c7, changes needed: waiting for the builder's next commit
- 2026-11-29T05:55:10Z lane pilot: reviewed at 9f9f5a9cd3c7, changes needed: waiting for the builder's next commit
- 2026-11-29T06:51:08Z lane pilot: changes needed: adversary, operator after 1 fix round (the fix session made no commit (it changed nothing): I made no edits: the Edit hook refuses every file in this lane because no task is focused, and Bash is disabled here, so I could not run `sampo focus T-5001`.- ✗ MEDIUM adversary (`custompanel
- 2026-11-29T07:37:04Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-29T08:32:08Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-29T10:28:47Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-29T12:13:35Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-29T13:37:25Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-29T14:40:18Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-29T15:44:03Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-29T16:31:15Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-30T03:37:00Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-30T04:27:14Z lane pilot: reviewed at 93a9a8d94c70, changes needed: waiting for the builder's next commit
- 2026-11-30T05:22:51Z merged foreman/T-5001 in merge train
- 2026-11-30T08:58:58Z follow-ups settled (land): f-b6ab08f4 captured T-8740
- 2026-11-30T08:58:58Z follow-ups settled (land): f-42505cb3 captured T-8741
- 2026-11-30T09:02:05Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c dc9d5f23504d
- 2026-11-30T12:31:53Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 7f951eb9579e
- 2026-11-30T14:59:45Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 1c1947eba9b3
- 2026-11-30T17:07:57Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c e299e2b7edbc
- 2026-11-30T19:16:12Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c af6d45fbf09f
- 2026-12-01T04:11:02Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 40c5d76fc4e5
- 2026-12-01T09:35:29Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 2cf25acad226
- 2026-12-01T16:09:56Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 9671bb1cbf20
- 2026-12-01T22:57:38Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c e09f291dec04
- 2026-12-02T05:08:56Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 42decc012e13
- 2026-12-02T12:08:15Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 9a1e2ad12070
- 2026-12-02T22:11:17Z land: close refused: waiting for the project lock (last known holder: pid 1568352, took it 2.4 s ago: sampo lane land); T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2… @ c3e70ea6c543 93a9a8d94c 9e8ea7ebf0d7
- 2026-12-03T02:28:32Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 658827d7068b
- 2026-12-03T04:06:30Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c d58d8f6f420a
- 2026-12-03T06:36:11Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 9a0e20653e24
- 2026-12-03T13:02:07Z land: close refused: T-5001 not finished, nothing ran: 1 thing missing; T-5001 touches what the user looks at (plugin/lib/sampo/panels.py) and has only `python3 plugin/tests/run.py test_custompanels 2>&1 | tail -60`, `python3 plugin/tests/run.py test_custompanels`, `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-3 && python3 plugin/tests/run.py test_custompanels 2>&1 | grep -v "^$" | tail -25`, 10 l… @ c3e70ea6c543 93a9a8d94c 367993d7fef6
## Follow-ups captured
- [captured T-8740] FIX: FIX: _file_data checks realpath then opens; an intermediate directory swapped for a symlink after the check can read outside the root. Open each path component with O_NOFOLLOW (dir_fd walk) (T-5001 review, LOW) (f-b6ab08f4 folded)
- [captured T-8741] FIX: FIX: _edit runs its defs read-modify-write unlocked when the lock file cannot be created; fail the edit instead of falling through (T-5001 review, LOW) (f-42505cb3 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5053 [FEATURE M, planned, 3 steps] panel kinds treemap, radar, dtree, bloom (slice of T-3737)
- T-5052 [FEATURE M, planned, 3 steps] panel kinds metro, flame, rain, hourglass (slice of T-3737)
- T-5002 [FEATURE S, planned, 2 steps] Custom panels on the live Board: snapshot field and cadence refresh (slice of T-3740)
- decision 2026-11-04: [confidence: 90%] Snapshot before a one-way step: ground (done by recon: mods/foreman-ui kit.ts/register.tsx/rows.tsx, smithtui.py, tokens.json, pan…
## Close fields
CHANGELOG: Custom Board panels have a backend: `sampo board panel add|list|rm|preview` defines a panel from a panel-kit kind and a JSON file, a 127.0.0.1 URL or a user-config command (a repo's own command is refused and named), on a cadence, checked by the kit and drawn to dark and light SVG, with sample-data previews (T-5001).
TITLE: Custom panels backend: sources, kit check and SVG render, sampo board panel verbs (T-5001)
LESSON: A source the repo itself can name (a file, a URL) is untrusted input, so bound where it can point, how big and how long it may be, and refuse the one thing that would run code from a repo's own file.
NUMBERS: none: a new backend module, no metric before it
DOCS: MASTER.md bullet for fmcustompanels and the docs/map/files-lib-5.md line; the verb's help text in cli.py
## Preflight
Changed in scope since this was planned (2026-11-18): plugin/cards/_lib/panelkit.py, plugin/lib/sampo/panelhtml.py, plugin/lib/sampo/panels.py, plugin/tests/test_panel_kinds.py, plugin/tests/test_panels.py; re-ground the plan against them before editing
