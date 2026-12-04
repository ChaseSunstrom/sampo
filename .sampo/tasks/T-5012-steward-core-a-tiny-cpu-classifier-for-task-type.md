---
id: T-5012
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/steer.py, plugin/lib/sampo/steward.py, plugin/lib/sampo/cli.py, plugin/lib/fmsteward.py, plugin/tests/test_steward.py, MASTER.md, docs/map/files-lib-4.md]
depends_on: []
source: user
created: 2026-11-18T20:59:35Z
updated: 2026-12-04T00:23:31Z
lane_branch: worktree-wf_ad56f92a-023-87
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T21:42:33Z
plan0_scope: []
reviewed_tip: e41372dd71fe871b2841c9d877d1f25799973574
resume_why: the lane pilot asked for changes (intent, adversary, edge after 1 fix round) and nothing took them up; open findings: +5 more findings (sampo task show T-5012); its andon: # ANDON: T-5012 needs one edit outside the brief's named symbols (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-5012 not accepted, nothing recorded: the close would refuse this lane: edited outsi
builder_model: haiku
review_tree: 9d0da5dfbfc7
deferred_to: T-9988
deferred_tree: 9d0da5dfbfc7
pilot_tip: 668f512060ff334f768e2ff7d3c908a60010696a
pilot_code: 06ba7e10be12
pilot_ok: [intent:668f512060ff334f768e2ff7d3c908a60010696a, adversary:668f512060ff334f768e2ff7d3c908a60010696a]
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T09:36:51Z
changes_asked_tree: 9d0da5dfbfc7
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-5012 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/cpu.py, plugin/lib/sampo/steer.py]: plugin/lib/sampo/steward.py, ANDON.md, plugin/lib/sampo/cli.py, research/mode
verified: strong
ptier: normal
ptier_why: claimed M; 7 files; 582 changed lines; no linked test for plugin/lib/fmsteward.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/steward.py
accepted_tip: e41372dd71fe871b2841c9d877d1f25799973574
accepted_at: 1796343811.8
plan_verify: [python3 plugin/tests/run.py test_serve -k MaxCapRaise, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo research show brainstorm-20261130-intelligence]
builder_returned: 2026-12-02T09:31:35Z
returned_tip: 84d08a8160629ce8e547110e1cfcd63777e99c8d
verify_gaps: []
pilot_for: 2026-12-02T09:31:35Z
pilot_inputs: 95a19207182e21a53d29e80541b86952f87d22de997f5ddfcbe1ece37db90a4b
pilot_relayed: 2026-12-02T09:37:46Z
pilot_done_for: 2026-12-02T09:31:35Z
pilot_done_tip: 84d08a8160629ce8e547110e1cfcd63777e99c8d
pilot_done_at: 2026-12-02T09:37:50Z
pilot_exc_tip: 84d08a8160629ce8e547110e1cfcd63777e99c8d
pilot_exc_tries: 1
pilot_exc_code: 06ba7e10be12
pilot_exc_at: 2026-12-02T09:37:50Z
dead_ask_said: c9bfc85f9d12252c4a12ea1d273beabfd67beadd
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a41e00a92835a3e3d
recoveries: [run_unfinished@2026-12-02T17:14:27Z]
builder: 2026-12-03T04:59:45Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-87
lane_started: 2026-12-03T06:15:55Z
---
# Steward core: a tiny CPU classifier for task type and tier that works on a new project at once (slice of T-4315)
## Raw request
> Steward core: a tiny CPU classifier for task type and tier that works on a new project at once (slice of T-4315)
## Interpretation
Reading 1 (chosen): the first steward organ, a pure-Python tiny classifier (type and tier from task text) usable at once via built-in keyword priors and sharper after training on the project history, plus the sampo steward verb that later slices plug into. Reading 2 (ruled out): reuse the logistic head in verifier.py or call a local LLM, because verifier takes count features not text and the milestone wants millisecond CPU models.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo steward classify gives type and tier from a title in milliseconds, cold-start from built-in keyword priors, sharper after training on the project's own task history — verify with `python3 plugin/tests/run.py test_steward`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend verifier.py logistic head to text hashing; likely outcome: couples to close scoring, wrong features. 2) do less: keyword regex only (as selfaware.classify); fails if: it never learns from the project history so a new-project-only result is all it gives. 3) new steward.py hashed naive Bayes blended with keyword priors, steward verb dispatching to steward_<sub> modules; fails if: tiny histories overfit, mitigated by prior blend weight shrinking with count. Choice 3 (85%): meets cold start and learning, disjoint from other slices.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/steward.py, plugin/tests/test_steward.py.
## Execution prompt
## Steps
1. [x] plugin/lib/sampo/steward.py: hashed bag-of-words naive Bayes over (title+raw) trained from the project's finished tasks, blended with keyword priors; weights json in research/models/steward.json; sampo steward classify/train verbs, dispatching steward <sub> to steward_<sub> modules when present
2. [x] plugin/tests/test_steward.py: cold start (empty history) classifies obvious titles, training on a planted history beats priors, millisecond bound, verb works
## Resume here
## Docs impact
none: internal prior, no user-facing docs change
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_steward 2>&1 | tail -40` → exit 0 · Ran 15 tests in 36.1s (3 jobs, 8 at a time; slowest: Verb 2s, Trained 0s, Cold 0s; cpu 8.7 s; waited 20 s of 36 s wall for a slot (56%), 60 s summed over jobs) / OK [ran] [tree 9e61028f9147] [world c30dcdb9a4] (2026-11-18T21:45:46Z)
- (step 2) `python3 plugin/tests/run.py test_steward 2>&1 | tail -40` → exit 0 · Ran 15 tests in 36.1s (3 jobs, 8 at a time; slowest: Verb 2s, Trained 0s, Cold 0s; cpu 8.7 s; waited 20 s of 36 s wall for a slot (56%), 60 s summed over jobs) / OK [ran] [tree 9e61028f9147] [world c30dcdb9a4] (2026-11-18T21:45:46Z)
- (step 1) `python3 plugin/tests/run.py test_steward` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 15 more green in the cache / OK [ran] [tree 9e61028f9147] [world c30dcdb9a4] (2026-11-18T21:45:55Z)
- (step 2) `python3 plugin/tests/run.py test_steward -k Cold` → exit 0 · Ran 4 tests in 22.6s (1 jobs, 8 at a time; slowest: Cold 0s; cpu 1.1 s; waited 20 s of 23 s wall for a slot (89%), 20 s summed over jobs) / OK [ran] [tree 9e61028f9147] [world c30dcdb9a4] (2026-11-18T21:46:18Z)
- (ac 1) `python3 plugin/tests/run.py test_steward` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 15 more green in the cache / OK [ran] [tree 9e61028f9147] [world c30dcdb9a4] (2026-11-18T21:46:24Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_74025eec-7af-10 && python3 plugin/tests/run.py test_steward 2>&1 | grep -E "FAIL|Error|OK|Ran" | head` → ✗ exit 1 · Ran 16 tests in 30.2s (10 jobs, 8 at a time; slowest: Verb.test_train_reads_only_finished_tasks_and_writes_the_weights 3s, Verb.test_raw_changes_the_features_through_the_cli 2s, Verb.test_train_drops_stale_weights_when_no_finished_tasks_remain 2s; cpu 6.1 s; waited 20 s of 30 s wall for a slot (67%), 111 s summed over jobs); 4 more green in the cache / FAILED (2 classes: test_steward.Trained, test_steward.Verb.test_raw_changes_the_features_through_the_cli) [ran] [tree 4cc408ff6568] [world c30dcdb9a4] (2026-11-18T23:04:08Z)
- (step 2) `python3 plugin/tests/run.py test_steward` → exit 0 · Ran 11 tests in 11.8s (2 jobs, 8 at a time; slowest: Trained 0s, Cold 0s; cpu 5.7 s); 9 more green in the cache / OK [ran] [tree 98e899199552] [world c30dcdb9a4] (2026-11-18T23:04:53Z)
- (audit intent) `Read the diff against the criterion and traced planted-history tests by hand; checked priors against six cold-start titles.` → Initially changes needed (Bayes favoured small classes on unseen words); fixed in ebb0c2bec by skipping unseen buckets, imbalanced-history test added and passes. Auto-train staleness noted, not in scope. [tree 5594a56bf914] (2026-11-18T23:05:22Z)
- (audit adversary) `Followed title, --raw, brief text and sub name to every sink: tokenizer, crc32 buckets, weights JSON, importlib, output.` → ok. Input only becomes hashed counts; sub_module accepts only [a-z][a-z0-9_]* names under sampo.steward_*, tested with ../x; weights written with write_atomic. Residual lows (lower before cap, corrupt weights) noted. [tree 5594a56bf914] (2026-11-18T23:05:23Z)
- (audit edge) `Walked empty history, corrupt weights, concurrent train, huge/odd text, no TTY, other HOME.` → Low items only: load_model Infinity/non-numeric tok and the exists-then-remove race in cmd_train, tests cover empty/odd/100KB/unicode. [tree 5594a56bf914] (2026-11-18T23:05:23Z)
- (audit operator) `Checked cost at scale, docs/map, shim convention, parser registration, hooks.` → ok. No hook, loop or schedule; classify on demand; weights bounded under 700 KB; MASTER.md, files-lib-4.md and fmsteward.py shim follow conventions. [tree 5594a56bf914] (2026-11-18T23:05:24Z)
- (audit maintainer) `Read tests for behaviour vs mocks, compared with neighbouring code, looked for duplication and dead code.` → Timing test now scaled by cpu_scale; dispatch, stale-weights removal, --raw and evaluate tests added in ebb0c2bec. core.guess_tier remains a separate heuristic. [tree 5594a56bf914] (2026-11-18T23:05:24Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff against the criterion (type and tier from a title in milliseconds, cold start from priors, sharper after training) and traced the planted-history tests` → changes needed. Cold start and the CLI are met: priors answer at once, and the six obvious titles and the tier tests check out by hand. 'Sharper after training' is not shown for a real history: the Bayes head favours small or empty classes on unseen words (steward.py:141), so a trained model on an i [tree 4802d7e5bee9] (2026-11-19T16:51:53Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed the title, --raw, brief Raw request text and the sub name to every sink: the tokenizer, crc32 buckets, the weights JSON, importlib and the printed output` → ok. Input text only becomes hashed counts and never reaches a shell, a prompt, a path or the terminal; the output prints the class names and numbers only. sub_module accepts only [a-z][a-z0-9_]* names and finds them under sampo.steward_*, so no path or import trick works, and the test covers '../x'. [tree 4802d7e5bee9] (2026-11-19T16:51:54Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked the environment matrix: empty history, corrupt weights, concurrent train, huge and odd text, no TTY, other HOME.` → changes needed (low items only). Empty and odd text is handled (tests cover '', '???', 100 KB, unicode). load_model misses Infinity n and non-numeric tok values (steward.py:205). The exists-then-remove race in cmd_train (:283). Weights are per-project under p.dir, so other HOME or XDG dirs are fine. [tree 4802d7e5bee9] (2026-11-19T16:51:54Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Checked cost at scale, docs and map, the shim convention and the parser registration. Looked for hooks or always-on work.` → ok. The change adds no hook, loop or schedule; classify is on-demand and train reads the archive only when run. Weights are bounded by 12 classes x 4096 buckets (below about 700 KB). MASTER.md and files-lib-4.md entries and the fmsteward.py shim follow the existing conventions (fmstories, fmsteermet [tree 4802d7e5bee9] (2026-11-19T16:51:54Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the tests for behaviour versus mocks, compared with neighbouring code (core.guess_tier, helpers.cpu_scale, other verbs' metavars) and looked for duplication` → changes needed. The wall-clock timing test is unscaled (test_steward.py:95), the dispatch test only checks refusals, and the stale-weights removal, --raw, subs() and the imbalance case are untested. core.guess_tier (core.py:5660) is a second keyword tier heuristic, left unconnected. In-function `imp [tree 4802d7e5bee9] (2026-11-19T16:51:54Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_hubs test_affected_rules test_affected_subprocess test_affected_symbols test_agents test_ahead test_ambient test_anergy test_approve_reads test_audit test_audit_run test_auto_evidence test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breakage_probe test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_burden_sources test_bus test_callcards test_cardauthor test_cardmine test_cards_at_prompt test_cargo_disk test_cargo_lanes test_check_log test_check_paths test_check_progress test_ci_annotations test_ci_shards test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_compact test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cost_sources test_cpu test_cpu_cap_count test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_evidence_background test_evidence_quality test_evidence_tail test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fits test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_helpers_env test_home_slug test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_install test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stale_lock test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_leftover_procs test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macos_portable test_macros test_mandate test_map test_map_room test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outline_grep test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_clock test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_profile_autonomy test_progress test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_recover test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_bounded_closes test_run_cache test_run_cpu test_run_join test_run_lend test_run_orphan test_run_record test_run_small_slot test_run_wait_wall test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slot_own_share test_slot_priority test_slot_small_wait test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_keep_split test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_think test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_state_volatile test_statusline_ui test_steer test_steer_compile test_steer_two_questions test_steering test_steermeter test_steward test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_task_reads test_task_show_full test_task_verbs_in_lane test_taste test_taste_ledger test_taste_more test_tidy test_tmp_shared_runs test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_first_failure test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_veto_judged test_vetoes test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads test_workflow_lint && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → self docs: MASTER.md: `fm steward` isn't an fm command; docs/map/files-lib-4.md: `fm steward` isn't an fm command · ✗ exit 1 · test_big_tiers.TiersUnchanged · Ran 10905 tests in 4249.1s (4299 jobs, 4 at a time; slowest: Compare 107s, KeptArmPairs 80s, KeptArmSameArm 64s; cpu 5659.5 s; waited 4226 s of 4249 s wall for a slot (99%), 10342 s summed over jobs); 1779 more green in the cache; joined 13 (48 tests green in a run beside this one) / FAILED (1 classes: test_big_tiers.TiersUnchanged) [ran] [tree 4802d7e5bee9] [world c30dcdb9a4] (2026-11-20T14:04:33Z)
- (step 1) `python3 plugin/tests/run.py test_steward` → exit 0 · Ran 7 tests in 12.1s (1 jobs, 16 at a time; slowest: Trained 0s; cpu 8.2 s); 13 more green in the cache / OK [ran] [tree bd0609c4f5db] [world c30dcdb9a4] (2026-11-27T05:50:01Z)
- (step 2) `python3 plugin/tests/run.py test_big_tiers test_steward` → exit 0 · Ran 12 tests in 26.5s (2 jobs, 16 at a time; slowest: BigTiersAccepted 1s, Cold 0s; cpu 10.0 s; waited 15 s of 27 s wall for a slot (58%), 31 s summed over jobs); 22 more green in the cache / OK [ran] [tree bd0609c4f5db] [world c30dcdb9a4] (2026-11-27T05:50:28Z)
- (ac 1) `python3 plugin/tests/run.py test_steward` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T05:50:01Z [ran] [tree bd0609c4f5db] [world c30dcdb9a4] (2026-11-27T05:51:56Z)
- (audit intent) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → fix matches the stated reason; the literal moved to core.TIERS with the same values and order [tree bd0609c4f5db] (2026-11-27T05:51:56Z)
- (audit adversary) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → constant expression, no input path; nothing new reaches a sink [tree bd0609c4f5db] (2026-11-27T05:51:56Z)
- (audit edge) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → a seventh tier without a value would be truncated by zip, but the old literal failed the same way; not a regression [tree bd0609c4f5db] (2026-11-27T05:51:56Z)
- (audit operator) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → no runtime or import cost change [tree bd0609c4f5db] (2026-11-27T05:51:56Z)
- (audit maintainer) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → test_big_tiers now passes; the comment says why the literal is not used [tree bd0609c4f5db] (2026-11-27T05:51:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bd0609c4f5db] (2026-11-27T05:53:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bd0609c4f5db] (2026-11-27T05:53:02Z)
- (audit intent) `fm audit run (findings deferred to T-7166)` → ok [tree 49cca22c4c03] (2026-11-27T05:54:10Z)
- (audit adversary) `fm audit run (findings deferred to T-7166)` → ok [tree 49cca22c4c03] (2026-11-27T05:54:11Z)
- (audit edge) `fm audit run (findings deferred to T-7166)` → ok [tree 49cca22c4c03] (2026-11-27T05:54:11Z)
- (audit intent) `fm audit run (findings deferred to T-7166)` → ok [tree 49cca22c4c03] (2026-11-27T05:55:26Z)
- (audit adversary) `fm audit run (findings deferred to T-7166)` → ok [tree 49cca22c4c03] (2026-11-27T05:55:26Z)
- (audit edge) `fm audit run (findings deferred to T-7166)` → ok [tree 49cca22c4c03] (2026-11-27T05:55:27Z)
- (audit intent) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → fix matches the stated reason; the literal moved to core.TIERS with the same values and order [tree 49cca22c4c03] (2026-11-27T05:57:11Z)
- (audit adversary) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → constant expression, no input path; nothing new reaches a sink [tree 49cca22c4c03] (2026-11-27T05:57:11Z)
- (audit edge) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → a seventh tier without a value would be truncated by zip, but the old literal failed the same way; not a regression [tree 49cca22c4c03] (2026-11-27T05:57:11Z)
- (audit operator) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → no runtime or import cost change [tree 49cca22c4c03] (2026-11-27T05:57:11Z)
- (audit maintainer) `fm-reviewer pass on the one-line fix (85354412b vs f76976866): read zip order, import order (core.py has no steward import), prior() reader, and the BARE regex; ran test_steward and test_big_tiers (34 OK) and steward classify on two titles` → test_big_tiers now passes; the comment says why the literal is not used [tree 49cca22c4c03] (2026-11-27T05:57:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6f1f4af45a6d] (2026-11-27T05:59:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6f1f4af45a6d] (2026-11-27T05:59:02Z)
- (audit edge) `fm audit run (findings deferred to T-7171)` → ok [tree 6f1f4af45a6d] (2026-11-27T05:59:02Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 6f1f4af45a6d] (2026-11-27T05:59:08Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 6f1f4af45a6d] (2026-11-27T05:59:09Z)
- (audit edge) `fm audit run (findings deferred to T-7171)` → ok [tree 6f1f4af45a6d] (2026-11-27T05:59:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6f1f4af45a6d] (2026-11-27T08:06:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6f1f4af45a6d] (2026-11-27T08:06:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d6b6fd592848] (2026-11-27T08:07:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d6b6fd592848] (2026-11-27T08:07:50Z)
- (audit edge) `fm audit run (findings deferred to T-7240)` → ok [tree d6b6fd592848] (2026-11-27T08:07:50Z)
- (audit intent) `fm audit run (findings deferred to T-7240)` → ok [tree d6b6fd592848] (2026-11-27T08:08:25Z)
- (audit adversary) `fm audit run (findings deferred to T-7240)` → ok [tree d6b6fd592848] (2026-11-27T08:08:25Z)
- (audit edge) `fm audit run (findings deferred to T-7240)` → ok [tree d6b6fd592848] (2026-11-27T08:08:26Z)
- (audit intent) `fm audit run (findings deferred to T-7240)` → ok [tree d6b6fd592848] (2026-11-27T10:48:44Z)
- (audit adversary) `fm audit run (findings deferred to T-7240)` → ok [tree d6b6fd592848] (2026-11-27T10:48:44Z)
- (audit edge) `fm audit run (findings deferred to T-7240)` → ok [tree d6b6fd592848] (2026-11-27T10:48:44Z)
- (step 1) `python3 plugin/tests/run.py test_steward test_big_tiers` → exit 0 · Ran 4 tests in 9.8s (1 jobs, 16 at a time; slowest: TiersUnchanged 1s; cpu 9.2 s); 34 more green in the cache / OK [ran] [tree 3f7820955628] [world c30dcdb9a4] (2026-11-27T12:23:16Z)
- (step 2) `python3 plugin/tests/run.py test_steward test_big_tiers` → exit 0 · Ran 13 tests in 17.2s (2 jobs, 16 at a time; slowest: Trained 0s, Cold 0s; cpu 9.5 s; waited 7 s of 17 s wall for a slot (42%), 13 s summed over jobs); 25 more green in the cache / OK [ran] [tree 3f7820955628] [world c30dcdb9a4] (2026-11-27T12:23:39Z)
- (step 1) `python3 plugin/tests/run.py test_steward test_big_tiers` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 16 at a time; slowest: ; cpu 4.0 s); 42 more green in the cache / OK [ran] [tree 91506336e7fb] [world c30dcdb9a4] (2026-11-27T12:31:57Z)
- (step 2) `python3 plugin/tests/run.py test_steward test_big_tiers` → exit 0 · Ran 2 tests in 9.8s (1 jobs, 16 at a time; slowest: BigNeverLane 0s; cpu 9.2 s); 40 more green in the cache / OK [ran] [tree 91506336e7fb] [world c30dcdb9a4] (2026-11-27T12:32:08Z)
- (ac 1) `python3 plugin/tests/run.py test_steward test_big_tiers` → exit 0 · Ran 8 tests in 10.4s (1 jobs, 16 at a time; slowest: BigTiersAccepted 1s; cpu 9.7 s); 34 more green in the cache / OK [ran] [tree 91506336e7fb] [world c30dcdb9a4] (2026-11-27T12:32:23Z)
- (audit intent) `fm-reviewer pass on 4e101ee62 (git diff afcf4161d..HEAD), the six prior findings checked against the diff` → fixed: hyphen keys and cold-start HUGE (test); fix/auth/stud stems explicit (test); counts, remove race, subs listing, test isolation fixed (tests). Stem over-match captured as T-7333 [tree 91506336e7fb] (2026-11-27T12:32:29Z)
- (audit edge) `fm-reviewer pass on 4e101ee62: found hyphen parts lost (auth-token, non-trivial, cross-platform) and a package dir listed as a sub` → fixed in b962fff2e: parts emitted with the joined word (tests: auth-token SECURITY, cross-platform XL); sub_module requires the steward_<n>.py file (test: package dir not a sub). Stem over-match captured as T-7333 [tree 91506336e7fb] (2026-11-27T12:32:30Z)
- (audit adversary) `fm-reviewer pass on 4e101ee62: input reaches no sink; sub name regex-gated before import` → ok; the sub_module file check in b962fff2e narrows imports further [tree 91506336e7fb] (2026-11-27T12:32:31Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 91506336e7fb] (2026-11-27T12:36:03Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 91506336e7fb] (2026-11-27T12:36:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 91506336e7fb] (2026-11-27T12:36:04Z)
- (ac 1) `python3 plugin/tests/run.py test_steward` → exit 0 · Ran 46 tests in 46.9s (2 jobs, 14 at a time; slowest: Dup 2s, Steward 2s; cpu 13.8 s; waited 17 s of 47 s wall for a slot (36%), 32 s summed over jobs) / OK [ran] [tree 313771970ec4] [world c30dcdb9a4] (2026-12-02T09:10:38Z)
- (ac 1) `python3 plugin/tests/run.py test_steward` → exit 0 · Ran 46 tests in 27.3s (2 jobs, 14 at a time; slowest: Dup 2s, Steward 1s; cpu 8.9 s; waited 12 s of 27 s wall for a slot (43%), 12 s summed over jobs) / OK [ran] [tree 189dc04791b0] [world c30dcdb9a4] (2026-12-02T09:30:52Z)
- (ac 1) `python3 plugin/tests/run.py test_steward` → exit 0 · Ran 0 tests in 10.5s (0 jobs, 14 at a time; slowest: ; cpu 4.3 s); 46 more green in the cache / OK [ran] [tree 189dc04791b05851e852cff7bda04bb666ae50f7] [world c30dcdb9a4] (2026-12-02T09:31:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 189dc04791b0] (2026-12-02T09:35:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 189dc04791b0] (2026-12-02T09:35:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9d0da5dfbfc7] (2026-12-02T09:37:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9d0da5dfbfc7] (2026-12-02T09:37:34Z)
- (audit edge) `fm audit run (findings deferred to T-9988)` → ok [tree 9d0da5dfbfc7] (2026-12-02T09:37:35Z)
- (ac 1) `python3 plugin/tests/run.py test_steward` → exit 0 · Ran 47 tests in 52.6s (2 jobs, 14 at a time; slowest: Dup 2s, Steward 1s; cpu 15.1 s; waited 20 s of 53 s wall for a slot (38%), 27 s summed over jobs) / OK [ran] [tree 9d0da5dfbfc7e0ded96545193b4eec29c04660b3] [world c30dcdb9a4] (2026-12-02T09:40:18Z)
- (audit intent) `fm audit run (findings deferred to T-9988)` → ok [tree 9d0da5dfbfc7] (2026-12-02T09:44:17Z)
- (audit adversary) `fm audit run (findings deferred to T-9988)` → ok [tree 9d0da5dfbfc7] (2026-12-02T09:44:19Z)
- (audit edge) `fm audit run (findings deferred to T-9988)` → ok [tree 9d0da5dfbfc7] (2026-12-02T09:44:20Z)
- (ac 1) `python3 plugin/tests/run.py test_steward` → ✗ exit 1 · Ran 58 tests in 70.9s (2 jobs, 14 at a time; slowest: Steward 3s, Dup 2s; cpu 20.0 s) / FAILED (1 classes: test_steward.Steward) [ran] [tree 6187367a3aee] [world c30dcdb9a4] (2026-12-03T06:23:57Z)
- (ac 1) `python3 plugin/tests/run.py test_steward` → exit 0 · Ran 27 tests in 24.9s (1 jobs, 14 at a time; slowest: Steward 1s; cpu 12.3 s); 31 more green in the cache / OK [ran] [tree 4642676e0603] [world c30dcdb9a4] (2026-12-03T06:25:16Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-87 && python3 plugin/tests/run.py test_steward test_left_out test_docs 2>&1 | tail -25` → exit 0 · Ran 208 tests in 293.2s (107 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 21s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s, DocsImpactResolve.test_finish_takes_the_one_doc_the_lane_committed_and_writes_its_path_into_the_brief 3s; cpu 70.9 s; waited 213 s of 293 s wall for a slot (73%), 3068 s summed over jobs; left free slots to others: a priority run 15 s of 293 s wall); joined 10 classes from a run beside this one (test_claude_gate.DocsSay, test_docs.Agents, test_docs.ChangelogClaims, +7 more: 14 of this run's tests) / OK [ran] [tree b8b8278227f9] [world c30dcdb9a4] (2026-12-03T12:49:25Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-87 && nice -n 15 python3 plugin/tests/run.py test_steward 2>&1 | tail -15` → exit 0 · Ran 31 tests in 30.1s (1 jobs, 16 at a time; slowest: Dup 2s; cpu 12.8 s; waited 8 s of 30 s wall for a slot (28%), 8 s summed over jobs); 27 more green in the cache / OK [ran] [tree bd3e021cccb0] [world c30dcdb9a4] (2026-12-03T13:09:40Z)
- (audit intent) `builder self-review at tip 56dac06a2b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → nice python3 plugin/tests/run.py test_steward: Ran 31 tests, OK (27 cached green); trunk merge clean, no conflicts; steward classify/train verbs behave per criterion [tree bd3e021cccb0] (2026-12-03T13:10:32Z)
- (audit adversary) `builder self-review at tip 56dac06a2b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read steward.py at the tip: action limited by argparse choices (dup, classify, train) before importlib so no path-traversal import; model file opened O_NOFOLLOW, size-capped, symlink/escape refused, temp file cleaned on failure; no shell, eval or pickle; no guard code touched [tree bd3e021cccb0] (2026-12-03T13:10:33Z)
- (audit edge) `builder self-review at tip 56dac06a2b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_steward 31 OK covers empty history, corrupt weights, negative or unknown-label models, symlinked model path, unicode and huge text [tree bd3e021cccb0] (2026-12-03T13:10:33Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-87 && nice -n 15 python3 plugin/tests/run.py test_steward 2>&1 | tail -15` → exit 0 · Ran 58 tests in 12.2s (2 jobs, 16 at a time; slowest: Dup 2s, Steward 1s; cpu 6.1 s) / OK [ran] [tree 677371e8751b] [world c30dcdb9a4] (2026-12-03T23:58:59Z)
- (audit intent) `builder self-review at tip e41372dd71; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_steward 58 tests OK; test_docs test_left_out test_fast_equiv 220 tests OK in the lane after the trunk merge; steward classify/train meet the criterion [tree 677371e8751b] (2026-12-04T00:23:23Z)
- (audit adversary) `builder self-review at tip e41372dd71; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_steward 58 OK; adversary: read steward.py model path handling (symlink and escape refused, O_NOFOLLOW read, size cap, atomic write), action restricted by argparse choices before importlib; no secfindings for T-5012; no hole [tree 677371e8751b] (2026-12-04T00:23:23Z)
- (audit edge) `builder self-review at tip e41372dd71; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_steward 58 OK covering empty history, corrupt/negative/unknown-label model, odd and huge text; repo-shape 220 OK [tree 677371e8751b] (2026-12-04T00:23:24Z)
## Log
- 2026-11-18T20:59:35Z created
- 2026-11-18T21:00:01Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_steward`
- 2026-11-18T21:42:33Z focused
- 2026-11-18T21:42:33Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T22:57:50Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:51:55Z check started on f76976866 (pid 976629, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5012.log)
- 2026-11-19T16:51:55Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T17:11:04Z repo-shape modules green on f76976866: the check runs the rest without the classes
- 2026-11-19T17:11:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T01:42:21Z batch check of 5 lanes was red on f76976866: each lane is checked alone in turn
- 2026-11-20T14:04:33Z its lane's check is red: test_big_tiers.TiersUnchanged (tip f76976866; no retry until the tip moves)
- 2026-11-21T21:22:32Z land: parked: takes docs/map/files-lib-4.md (90061 bytes) over its 90000-byte cap with the lanes merged before it: move its map line to a docs/map file with room (sampo selfcheck names them)
- 2026-11-27T05:48:21Z focused
- 2026-11-27T05:57:15Z done
- 2026-11-27T05:57:27Z committed dd3f2fc1f (1 file)
- 2026-11-27T05:58:02Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T12:11:50Z land: parked: its union keeping both sides' added lines in plugin/lib/sampo/cli.py fails the tests that file reaches: failing test_accept_batch.Fallback, test_accept_batch.Grouping, test_accept_batch.Slots, test_accept_check.CutOff, 247 left out
- 2026-11-27T12:32:38Z done
- 2026-11-27T12:32:52Z done
- 2026-11-27T12:33:40Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T14:32:20Z land: parked: its union keeping both sides' added lines in plugin/lib/sampo/cli.py fails the tests that file reaches: failing test_accept_batch.Fallback, test_accept_batch.Grouping, test_accept_batch.Slots, test_accept_check.CutOff, 132 left out
- 2026-11-27T15:24:49Z blocked: the land parked the lane: red_after_merge (resumed 2 times by the queue runner: no more resumes)
- 2026-12-01T18:03:06Z unblocked: its merge went red on an older trunk: retry on today's trunk and triage the red classes
- 2026-12-01T20:35:42Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_74025eec-7af-10 (branch worktree-wf_74025eec-7af-10 kept: not merged)
- 2026-12-01T20:36:17Z lane: ~/.claude/foreman.lanes/T-5012 on foreman/T-5012
- 2026-12-01T20:37:32Z lane removed: ~/.claude/foreman.lanes/T-5012 (branch foreman/T-5012 kept: not merged)
- 2026-12-01T20:38:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5012.builder.md
- 2026-12-02T01:21:07Z planning pass: scope plugin/lib/sampo/cpu.py, plugin/lib/sampo/steer.py
- 2026-12-02T08:54:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5012.builder.md
- 2026-12-02T09:07:02Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a41e00a92835a3e3d: its start point is now this checkout's (was b962fff2e); work done in the other is not in this diff
- 2026-12-02T09:07:02Z focused
- 2026-12-02T09:07:37Z focused
- 2026-12-02T09:31:58Z steer (lead review of 84d08a816): the trained model must not live at research/models/steward.json, which is tracked: every train dirties the checkout and a later commit carries a model built from private task titles. Write it under the project state dir (untracked) and drop the committed stub; a test that train leaves git status clean. Fix in the pilot round with the review findings.
- 2026-12-02T09:37:50Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-5012 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/cpu.py, plugin/lib/sampo/steer.py]: plugin/lib/sampo/steward.py, ANDON.md, plugin/lib/sampo/cli.py, research/mode
- 2026-12-03T04:58:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a41e00a92835a3e3d (branch foreman/T-5012, worktree-agent-a41e00a92835a3e3d kept: not merged)
- 2026-12-03T04:59:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5012.builder.md
- 2026-12-03T06:15:26Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-87: its start point is now this checkout's (was 4ced5e57a); work done in the other is not in this diff
- 2026-12-03T06:15:26Z focused
- 2026-12-03T06:15:46Z focused
- 2026-12-03T06:20:37Z set scope=['plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/steer.py', 'plugin/lib/sampo/steward.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/fmsteward.py', 'plugin/tests/test_steward.py', 'MASTER.md', 'docs/map/files-lib-4.md']
- 2026-12-03T13:10:16Z scope: ANDON.md and research/models/steward.json are the andon note and the model path named in the brief (the trained weights file train writes); neither is committed in the final diff, no other out-of-scope edit
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5015 [FEATURE M, planned, 2 steps] Steward stall watch: a tiny detector over the event stream for stalled work (slice of T-4315)
- T-4315 [FEATURE HUGE, planned, 1 steps] The steward
- T-5019 [FEATURE M, planned, 2 steps] Steward dedupe and fold: a tiny hashed-vector similarity to find duplicate and foldable tasks (slice of T-4315)
- decision 2026-11-10: T-4105, T-4106, T-4107 stay separate from T-4109 rather than one batch: T-4105's one-call classifier at capture is the seam the steward's tier-1 hea…
## Close fields
CHANGELOG: Added `sampo steward classify` and `train`, a millisecond CPU classifier for a task's type and tier that answers a new project from keyword priors at once and sharpens on its finished tasks (T-5012).
TITLE: Steward core: CPU task type and tier classifier, sampo steward classify and train (T-5012)
LESSON: A new sampo module needs an fm shim and MASTER.md plus docs/map bullets, or the repo-shape tests fail. Add them with the module.
NUMBERS: none: a new feature with no prior baseline; classify is under 5 ms median in the test.
DOCS: MASTER.md and docs/map/files-lib-4.md (fmsteward bullet)
## Measurements
none: a new feature with no prior baseline; classify is under 5 ms median in the test.
## Lessons
- a new module with a tier table reads core.TIERS, because test_big_tiers forbids a bare S/M/L list
- a hyphenated keyword must match both its joined word and its parts: the tokenizer splits on hyphens and the priors' stems are prefixes, so a single form silently drops hits
- a hyphenated keyword must match both its joined word and its parts: the tokenizer splits on hyphens and the priors' stems are prefixes, so a single form silently drops hits
## Files touched
- plugin/lib/sampo/steward.py
- CHANGELOG.md
- plugin/tests/test_steward.py
- plugin/lib/fmsteward.py
- plugin/lib/sampo/editverdict.py
- plugin/tests/test_callcards.py
- plugin/tests/test_editverdict.py
- plugin/tests/test_guard_script_scale.py
- plugin/tests/test_slot_priority.py
## Preflight
Changed in scope since this was planned (2026-11-18): plugin/lib/sampo/cpu.py, plugin/lib/sampo/steer.py; re-ground the plan against them before editing
