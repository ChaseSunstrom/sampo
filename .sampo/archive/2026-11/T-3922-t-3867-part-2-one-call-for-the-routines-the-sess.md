---
id: T-3922
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T15:08:18Z
updated: 2026-11-08T20:51:29Z
builder_model: haiku
base: ba0d43dec7c686cf1743798c39f288a174b24a56
base_tree: 5c36e2e359fd83ebd66b4be2fa170da15b142de4
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-08T15:28:26Z
plan0_scope: []
builder_returned: 2026-11-08T17:10:05Z
lane_stop: merged 2026-11-08T18:11:06Z
lane_verified: a2f125dd5b99f0f9e18d059d651062e6906dd4c6
verified: strong
unproven: [docs, tui-unshot]
---
# T-3867 part 2: one call for the routines the session repeats by hand: sampo lane accept ID (record the review audits given, check close fields and evidence gaps, queue it --first in the running land or train it) and sampo lane recover --all (every lane to recover, one launch line each), plus a sampo do NAME registry (plugin/macros) for the rest with short output
## Raw request
> T-3867 part 2: one call for the routines the session repeats by hand: sampo lane accept ID (record the review audits given, check close fields and evidence gaps, queue it --first in the running land or train it) and sampo lane recover --all (every lane to recover, one launch line each), plus a sampo do NAME registry (plugin/macros) for the rest with short output
## Interpretation
Reading 1 (taken): the routines this session repeated by hand become one call each: accepting a reviewed builder lane (audits, gap check, queue it) is sampo lane accept, recovering every returned lane is sampo lane recover --all, and other routines run as sampo do NAME from a small registry, each with short output.
Reading 2 (ruled out): only a sampo do registry of shell snippets. Ruled out because a macro that shells out to five verbs keeps their five outputs and refusals; a verb doing its own next step is shorter and testable.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane accept T-X --audit intent 'how' 'result' --audit edge 'how' 'result' records both audits, names any close-field or evidence gap, and queues the lane first in a running land (or trains it when none runs) in one call — verify with `python3 plugin/tests/run.py -k test_macros`
- [x] sampo lane recover --all prints one launch line per lane to recover, and sampo do NAME runs a registered routine with a result of 5 lines or fewer — verify with `python3 plugin/tests/run.py -k test_macros`
## Non-goals
## Approach (options → choice → why)
A complete version has: lane accept (records each --audit, names close-field and evidence gaps, queues --first into a running land or trains when none runs), recover --all (one launch line per lane), plugin/macros/*.json for routines no verb owns, sampo do NAME/--list, results of 5 lines or fewer.
1) do less: document the routines in a skill. Fails if: the session still runs 5 calls each time.
2) a generic sampo do over shell snippets only. Fails if: the snippets break when a verb's output changes, and refusals come back in 5 pieces.
3) one mega-verb sampo autopilot. Fails if: it hides decisions the review must make (the audits' content).
4) use what exists: train.first_ids and train for the queue, task_audit for audits, _close_gaps for the gap check, lanes.recover for recover --all; a registry file read by a thin cmd_do. Likely outcome: review-to-queue is 1 call instead of 5. Fails if: lane accept duplicates finish's checks (call _close_gaps, don't copy it).
Choice 4 (80%): every piece already exists as a function.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests; lane accept in train.py/cli; recover --all; plugin/macros registry and sampo do
## Resume here
<!-- auto -->
- 2026-11-08T15:42:28Z steps 1/1 done
- git: worktree-agent-ac97d0c7dc425f216; 9 uncommitted: MASTER.md, docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/lib/fmmacros.py, plugin/lib/sampo/macros.py, plugin/macros/, plugin/tests/test_macros.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/macros.py, plugin/macros/sweep-lanes.json, plugin/lib/fmmacros.py, docs/map/files-lib-3.md, MASTER.md, plugin/tests/test_macros.py
## Docs impact
MASTER.md, docs/map/files-1.md, docs/map/files-lib-3.md (the macros module and plugin/macros)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py -k test_macros 2>&1 | tail -n 80` → ✗ exit 1 · Ran 8 tests in 107.8s (3 jobs, 16 at a time; slowest: Accept 1s, Do 0s, Recover 0s; cpu 2.0 s) / FAILED (1 classes: test_macros.Accept) [ran] [tree 036581efcc86] [world 3c28630d6b] (2026-11-08T15:36:21Z)
- (ac 2) `python3 plugin/tests/run.py -k test_macros 2>&1 | tail -n 80` → ✗ exit 1 · Ran 8 tests in 107.8s (3 jobs, 16 at a time; slowest: Accept 1s, Do 0s, Recover 0s; cpu 2.0 s) / FAILED (1 classes: test_macros.Accept) [ran] [tree 036581efcc86] [world 3c28630d6b] (2026-11-08T15:36:21Z)
- (ac 1) `python3 plugin/tests/run.py -k test_macros 2>&1 | tail -n 40` → ✗ exit 1 · Ran 8 tests in 52.6s (3 jobs, 16 at a time; slowest: Accept 1s, Do 0s, Recover 0s; cpu 2.0 s) / FAILED (1 classes: test_macros.Accept) [ran] [tree 2b461702bfaf] [world 3c28630d6b] (2026-11-08T15:37:21Z)
- (ac 2) `python3 plugin/tests/run.py -k test_macros 2>&1 | tail -n 40` → ✗ exit 1 · Ran 8 tests in 52.6s (3 jobs, 16 at a time; slowest: Accept 1s, Do 0s, Recover 0s; cpu 2.0 s) / FAILED (1 classes: test_macros.Accept) [ran] [tree 2b461702bfaf] [world 3c28630d6b] (2026-11-08T15:37:21Z)
- (ac 1) `python3 plugin/tests/run.py -k test_macros 2>&1 | tail -n 40` → exit 0 · Ran 8 tests in 12.2s (3 jobs, 16 at a time; slowest: Accept 1s, Recover 0s, Do 0s; cpu 2.0 s) / OK [ran] [tree 2abaef92b4e7] [world 3c28630d6b] (2026-11-08T15:37:41Z)
- (ac 2) `python3 plugin/tests/run.py -k test_macros 2>&1 | tail -n 40` → exit 0 · Ran 8 tests in 12.2s (3 jobs, 16 at a time; slowest: Accept 1s, Recover 0s, Do 0s; cpu 2.0 s) / OK [ran] [tree 2abaef92b4e7] [world 3c28630d6b] (2026-11-08T15:37:41Z)
- (step 1) `python3 plugin/tests/run.py -k test_macros 2>&1 | tail -n 40` → exit 0 · Ran 8 tests in 12.2s (3 jobs, 16 at a time; slowest: Accept 1s, Recover 0s, Do 0s; cpu 2.0 s) / OK [ran] [tree 2abaef92b4e7] [world 3c28630d6b] (2026-11-08T15:37:41Z)
- (step 1) `python3 plugin/tests/run.py -k test_macros` → exit 0 · Ran 8 tests in 83.9s (3 jobs, 16 at a time; slowest: Accept 1s, Recover 0s, Do 0s; cpu 2.0 s) / OK [ran] [tree 2abaef92b4e7] [world 3c28630d6b] (2026-11-08T15:39:09Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_rename_aliases.RenameAliases, test_board_verbs.BoardVerbs, test_unattended.RunRepeatSkip, test_hooks.Stop.test_an_engine_list_without_the_agents_and_a_far_start_still_hold_the_drive, test_hooks.Stop.test_drive_feedback_is_one_short_line_naming_the_next_action, test_code_worker.Worker.test_a_planted_hook_in_a_read_only_hooks_folder_is_still_removed, test_code_worker.Worker.test_the_users_own_uncommitted_work_survives_a_stash_or_a_delete, test_hooks.PreToolUse.test_a_broken_working_copy_leaves_non_tool_events_running_as_committed, test_live_page.Page.test_forge_brings_back_the_sc [ran] [tree 2abaef92b4e7] [world 3c28630d6b] (2026-11-08T16:03:04Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · test_ship.Ship.test_the_default_fm_check_in_the_scratch_tree_never_waits_for_its_own_ship, test_hooks.Stop.test_an_auto_backgrounded_bash_and_a_monitor_are_background_starts, test_code_worker.Worker.test_stream_targets_carry_no_control_characters, test_hooks.PreToolUse.test_brief_refusal_names_the_task_to_resume, test_callcards.Confinement.test_no_network_connection_tcp_udp_or_unix, test_incident.IncidentSentinel.test_the_signal_runs_without_credentials, test_callcards.Apply.test_the_interpreter_is_part_of_the_cache_key, test_onwrite.OnWrite.test_python_that_does_not_compile_block [ran] [tree a5ff64f651f1] [world 3c28630d6b] (2026-11-08T16:59:13Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_rename_aliases test_board_verbs test_macros test_docsdrift test_map test_doctor test_lanes` → exit 0 · Ran 434 tests in 90.4s (208 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, PostMergeVerify 8s, ViewsRepair 8s; cpu 126.0 s) / OK [ran] [tree a5ff64f651f1] [world 3c28630d6b] (2026-11-08T17:04:14Z)
- (audit intent) `read b43b3bbdc: accept and lane land --bg spawn a detached fm lane land (own session, appending land.log) instead of running the land inside the caller's Bash call; the sweep-lanes macro uses --bg` → pass: matches the fix asked (a land outliving the caller); accept still queues first_ids before spawning [tree cb2ac1283a5c] (2026-11-08T17:10:35Z)
- (audit adversary) `Popen argv is fixed ([PLUGIN_ROOT/bin/fm, lane, land]), no shell, cwd=main, stdin DEVNULL; no user text reaches the command` → pass: no injection path; FOREMAN_NO_BACKGROUND and paused skip the spawn [tree cb2ac1283a5c] (2026-11-08T17:10:35Z)
- (audit edge) `two accepts at once: landing(p) checks a running land before each spawn, so a near-simultaneous pair could both spawn; the land's own lock decides` → pass with note: the window is the Popen-to-lock gap (ms); the spawn itself is tested only against a mocked Popen [tree cb2ac1283a5c] (2026-11-08T17:10:36Z)
- (ac 1) `python3 plugin/tests/run.py -k test_macros` → exit 0 · Ran 10 tests in 0.9s (4 jobs, 16 at a time; slowest: Accept 0s, Do 0s, Recover 0s; cpu 1.4 s) / OK [ran] [tree 88ee30475d49] [world 3c28630d6b] (2026-11-08T20:51:06Z)
- (ac 2) `python3 plugin/tests/run.py -k test_macros` → exit 0 · Ran 10 tests in 0.9s (4 jobs, 16 at a time; slowest: Accept 0s, Do 0s, Recover 0s; cpu 1.4 s) / OK [ran] [tree 88ee30475d49] [world 3c28630d6b] (2026-11-08T20:51:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b43b3bbdc)` → as recorded before the merge, after lane tip b43b3bbdc [tree 88ee30475d49] (2026-11-08T20:51:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b43b3bbdc)` → as recorded before the merge, after lane tip b43b3bbdc [tree 88ee30475d49] (2026-11-08T20:51:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b43b3bbdc)` → as recorded before the merge, after lane tip b43b3bbdc [tree 88ee30475d49] (2026-11-08T20:51:06Z)
## Log
- 2026-11-08T15:08:18Z created
- 2026-11-08T15:28:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3922.builder.md
- 2026-11-08T15:28:26Z focused
- 2026-11-08T15:28:26Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-08T18:11:06Z merged worktree-agent-ac97d0c7dc425f216 in merge train
- 2026-11-08T18:12:23Z verified: the full suite is green on 525e41615, which contains a2f125dd5
- 2026-11-08T20:51:22Z done
- 2026-11-08T20:51:29Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac97d0c7dc425f216
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- T-3867 [FEATURE L, planned, 5 steps] Calling cards for big models too: one Sampo verb (a macro) that does a whole routine…
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–5 steps
## Close fields
CHANGELOG: sampo lane accept ID records the review audits you give, checks the close fields and evidence gaps, and queues the lane first in the running land (or starts one detached); sampo lane recover --all takes back every stalled lane; sampo do NAME runs a saved routine of up to three verbs from plugin/macros (sampo do --list) (T-3922)
TITLE: One call for the routines the session repeats: sampo lane accept, lane recover --all, sampo do NAME (T-3922)
LESSON: A routine repeated 46 times by hand across 46 sessions is a missing verb, not a habit to keep.
DOCS: MASTER.md, docs/map/files-1.md, docs/map/files-lib-3.md (the macros module and plugin/macros)
## Lessons
- A routine repeated 46 times by hand across 46 sessions is a missing verb, not a habit to keep.
## Files touched
- plugin/tests/test_macros.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/macros.py
- plugin/macros/sweep-lanes.json
- plugin/lib/fmmacros.py
- docs/map/files-lib-3.md
- MASTER.md
- docs/map/files-1.md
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
