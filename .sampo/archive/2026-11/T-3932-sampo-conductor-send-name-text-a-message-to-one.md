---
id: T-3932
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T15:55:37Z
updated: 2026-11-08T20:51:52Z
builder_model: haiku
base: ba0d43dec7c686cf1743798c39f288a174b24a56
base_tree: 5c36e2e359fd83ebd66b4be2fa170da15b142de4
predict_minutes: 3
predict_attempts: 1
plan0_at: 2026-11-08T16:24:49Z
plan0_scope: []
builder_returned: 2026-11-08T17:16:45Z
lane_stop: merged 2026-11-08T18:11:06Z
lane_verified: 117c01264651928d79c46bff3478c9426517f5a0
verified: strong
unproven: [docs, tui-unshot]
---
# sampo conductor send NAME "text": a message to one session or one remote (JARVIS) instead of steer's broadcast to every session and every remote, delivered by that session's hooks at its next tool call
## Raw request
> sampo conductor send NAME "text": a message to one session or one remote (JARVIS) instead of steer's broadcast to every session and every remote, delivered by that session's hooks at its next tool call
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo conductor send jarvis 'text' reaches only the named remote's sessions (bus send over the remote's ssh), and send <session-id-prefix> reaches one local session; steer keeps broadcasting; an unknown name lists the known ones — verify with `python3 plugin/tests/run.py test_bus`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in plugin/tests/test_bus.py: send to one remote calls only that remote; send to a local session prefix writes only its mailbox
2. [x] bus.py conductor send action; docs line; sampo check --affected and commit
## Resume here
<!-- auto -->
- 2026-11-08T17:16:11Z step 1/2: red test in plugin/tests/test_bus.py: send to one remote calls only that remote; send to a local session prefix writes only its mailbox
- git: worktree-agent-a5b547a2e0da5bc6b; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_bus.py, plugin/lib/sampo/cli.py
## Docs impact
`docs/map/files-lib-1.md` (the fmbus line now describes `conductor send`).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bus` → ✗ exit 1 · Ran 29 tests in 216.9s (6 jobs, 16 at a time; slowest: Lease 5s, Watch 4s, Conductor 2s; cpu 14.1 s); 13 more green in the cache / FAILED (1 classes: test_bus.Conductor) [ran] [tree 60a8810ceb11] [world 3c28630d6b] (2026-11-08T16:29:17Z)
- (step 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 28 tests in 69.3s (6 jobs, 16 at a time; slowest: Watch 6s, Approvals 4s, Lease 3s; cpu 11.3 s); 2 more green in the cache / OK [ran] [tree 6f1e1372b194] [world 3c28630d6b] (2026-11-08T16:30:49Z)
- (step 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 27 tests in 313.7s (12 jobs, 16 at a time; slowest: Approvals 4s, Lease 3s, Conductor 2s; cpu 13.0 s); 3 more green in the cache / OK [ran] [tree aff778da936b] [world 3c28630d6b] (2026-11-08T16:48:46Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_mandate test_map test_mcp test_memory test_metacog test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_steer test_queue_preview test_race test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · test_prove.InfraFinish, test_reviewer_findings.ReviewerFindings, test_run.Args, test_run.Hang, test_run.UnknownNames, test_serve.NightInstall, test_serve.RunRoute, test_showpieces.CityBrowser, test_showpieces.GraphBrowser, test_site.KalevalaExport, test_skillroute.SkillRoute, test_smith_early_done.EarlyDone, test_suite_hygiene.SuiteHygiene, test_task_ergonomics.ExpectFail, test_taste_ledger.Calibration, test_taste_ledger.Ledger, test_taste_ledger.Sources, test_taste_more.History, test_tidy.StalePlans, test_tidy.TidyHygiene, test_trust.ExplainBlock, test_ui.UiSkills, test_ui_cache. [ran] [tree aff778da936b] [world 3c28630d6b] (2026-11-08T16:51:57Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_mandate test_map test_mcp test_memory test_metacog test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_steer test_queue_preview test_race test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 182 tests across 6 files. [14.88s] [ran] [tree aff778da936b] [world 3c28630d6b] (2026-11-08T17:06:07Z)
- (step 1) `python3 plugin/tests/run.py test_bus` → ✗ exit 1 · Ran 30 tests in 4.9s (6 jobs, 16 at a time; slowest: Watch 3s, Lease 2s, Conductor 1s; cpu 7.6 s); 13 more green in the cache / FAILED (1 classes: test_bus.Conductor) [ran] [tree 2a3d4004015c] [world 3c28630d6b] (2026-11-08T17:06:51Z)
- (step 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 29 tests in 5.8s (6 jobs, 16 at a time; slowest: Approvals 4s, Watch 3s, Lease 2s; cpu 8.9 s); 2 more green in the cache / OK [ran] [tree ee93e48af087] [world 3c28630d6b] (2026-11-08T17:07:03Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 182 tests across 6 files. [13.96s] [ran] [tree ee93e48af087] [world 3c28630d6b] (2026-11-08T17:16:06Z)
- (audit intent) `read 542aa27e7+af7527a4c: conductor send NAME text goes to one added remote or one live session by id prefix; steer still broadcasts; the argparse choice gap is closed with a real-parser test; real run 'conductor send nosuch-name x' exits 1 listing 'remote jarvis'` → pass: the relay to JARVIS can go through sampo instead of tmux send-keys [tree cb2ac1283a5c] (2026-11-08T17:17:19Z)
- (audit edge) `unknown name, a prefix matching two sessions, text starting with '-'` → pass with note: unknown exits 1 with the known names; text starting with '-' breaks the remote's argparse (same as steer, pre-existing) [tree cb2ac1283a5c] (2026-11-08T17:17:20Z)
- (ac 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 29 tests in 5.5s (13 jobs, 16 at a time; slowest: Approvals 3s, Lease 2s, Watch.test_a_resumed_session_keeps_its_watcher 1s; cpu 9.3 s); 2 more green in the cache / OK [ran] [tree 5cf226d458c8] [world 3c28630d6b] (2026-11-08T20:51:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af7527a4c)` → as recorded before the merge, after lane tip af7527a4c [tree 5cf226d458c8] (2026-11-08T20:51:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af7527a4c)` → as recorded before the merge, after lane tip af7527a4c [tree 5cf226d458c8] (2026-11-08T20:51:38Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af7527a4c)` → as recorded before the merge, after lane tip af7527a4c [tree 5cf226d458c8] (2026-11-08T20:51:38Z)
## Log
- 2026-11-08T15:55:37Z created
- 2026-11-08T16:24:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3932.builder.md
- 2026-11-08T16:24:49Z focused
- 2026-11-08T16:24:49Z predicted from its closes: 3 min, 1 attempt(s)
- 2026-11-08T17:16:45Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T18:11:06Z merged worktree-agent-a5b547a2e0da5bc6b in merge train
- 2026-11-08T18:12:23Z verified: the full suite is green on 525e41615, which contains 117c01264
- 2026-11-08T20:51:45Z done
- 2026-11-08T20:51:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5b547a2e0da5bc6b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0708 [FEATURE M, done, 5 steps] Frontier 08 — Orchestrator control plane — lesson: Cross-session control fits in the hooks that already run: deliver on the next tool c…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-2779 [CLEAN M, done, 5 steps] Hook notes and library messages say Sampo (T-2742 step 5a): every user-visible 'Foreman' string in plugin/lib/sampo/*.py, plugin/hooks/co…
- decision 2026-10-09: Added JARVIS (<host>) as a fm conductor remote so the Foreman pane shows its sessions as tiles: the user's own host over their own …
## Close fields
CHANGELOG: `sampo conductor send NAME "text"` messages one added remote or one live session by its id prefix, not all of them; an unknown name exits 1 listing the known names (T-3932).
TITLE: conductor send is a real CLI action; an unknown name exits 1 listing the known (T-3932)
LESSON: a new CLI verb needs its own entry in the argparse choices and a test through the real parser, not only through the handler function.
NUMBERS: none: a behaviour addition, with no timed or counted metric.
DOCS: `docs/map/files-lib-1.md` (the fmbus line now describes `conductor send`).
## Measurements
none: a behaviour addition, with no timed or counted metric.
## Lessons
- a new CLI verb needs its own entry in the argparse choices and a test through the real parser, not only through the handler function.
## Plan gaps
- failed first: step 1 red test in plugin/tests/test_bus.py: send to one remote calls only that remote; send to a local se…
## Files touched
- plugin/tests/test_bus.py
- plugin/lib/sampo/bus.py
- docs/map/files-lib-1.md
- ANDON.md
- plugin/lib/sampo/cli.py
- plugin/hooks/statusline
- plugin/lib/fmracemetrics.py
- plugin/lib/fmshape.py
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/racemetrics.py
- plugin/lib/sampo/shape.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/tests/test_ambient.py
- plugin/tests/test_budget.py
- plugin/tests/test_diagnosis.py
- plugin/tests/test_docsdrift.py
- plugin/tests/test_exam.py
- plugin/tests/test_graph.py
- plugin/tests/test_incident.py
- plugin/tests/test_ledger_chain.py
- plugin/tests/test_mint.py
- plugin/tests/test_moons_scale.py
- plugin/tests/test_prove.py
- plugin/tests/test_racemetrics.py
- plugin/tests/test_reaper.py
- plugin/tests/test_shape.py
- plugin/tests/test_showpieces.py
- plugin/tests/test_suite_hygiene.py
- plugin/tests/test_task_ergonomics.py
