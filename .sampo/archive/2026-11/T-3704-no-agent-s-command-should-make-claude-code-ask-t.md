---
id: T-3704
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T19:33:32Z
updated: 2026-11-09T17:48:15Z
base: cf502ccf83f955af9239a092d563cbdf15f9d967
base_tree: 41ca6f3232427b45628078ecd11651dbf33ec9d6
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-07T19:42:55Z
plan0_scope: []
builder_returned: 2026-11-07T23:28:00Z
lane_stop: merged 2026-11-08T03:18:22Z
lane_verified: bbae84cb2a9b40236b7cbd28ffc9e0359742f114
verified: strong
unproven: [docs, meaning, ui-unshot]
---
# Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override CC's dangerousRemoval safety check (read from CC 2.1.319: only the permission mode waives it), so fm-builder.md's "delete ANDON.md" becomes a sampo verb, kalevala's rm -rf undo hint a sampo undo, builders leave scratch instead of deleting it, and sampo doctor reports the builder permission mode and that rm will prompt in it
## Raw request
> No agent's command should make Claude Code ask the user to approve an rm ('dangerous rm command not ruled out', 2026-11-07 19:28, a builder's 'rm .fm-scratch/after3.per'): Sampo's PreToolUse refuses a plain rm in an agent's Bash before Claude Code's prompt and says what to do instead (scratch: leave it, it goes with the worktree or scratchpad, or overwrite with >; a tracked file: git rm); lane briefs and the profile digest carry the rule
## Interpretation
Reading 1: agents need no delete command for Sampo bookkeeping (andon clear, kalevala undo hint) and doctor reports the permission mode, info only. Reading 2, ruled out: the Ward pre-filter refusing plain deletes, which another lane owns.
## Assumptions (confidence)
## Acceptance criteria
- [x] andon verb clears and reads answered — verify with `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_lanes.py -k AndonClear`
- [x] kalevala hint holds no rm — verify with `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_kalevala.py -k RestartUndoHasNoRm`
- [x] doctor line reflects permission mode — verify with `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_doctor.py -k PermissionMode`
## Non-goals
Ward pre-filter for plain deletes. Raw-request items not done here: No agent's command should make Claude Code ask the user to approve an rm; a tracked file: git rm); lane briefs and the profile digest carry the rule.
## Approach (options → choice → why)
1) sampo lane andon renames ANDON.md to .fm-scratch/ANDON.answered.md; fails if .fm-scratch is not git-ignored (it is). 2) use what exists: overwrite ANDON.md empty; fails because it reads as (empty) still raised. 3) do less: leave the instruction as delete; fails because every builder gets a Claude Code prompt. Kalevala undo: mv aside. Doctor: read permissions.defaultMode. Choice 1 (90%): rename is rm-free and reads answered.
## Risks and rollback
## Execution prompt
## Steps
1. [x] andon verb, kalevala hint, doctor line, tests first
## Resume here
<!-- auto -->
- 2026-11-07T20:07:49Z steps 1/1 done
- git: worktree-agent-a014064f218787854; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/agents/fm-builder.md
## Docs impact
none: the diff touches no README or docs; the rule lives in plugin/agents/fm-builder.md and the new doctor line
## Verification evidence
- (step 1) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_hooks.py -k unverifiable` → exit 0 · Ran 1 test in 1.833s / OK [ran] [tree aa0397cca93c] [world 2f1906870a] (2026-11-07T19:52:55Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_compact test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_fast_equiv test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_cases test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_model_probe test_models test_models_systemone test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_profile test_progress test_projects test_prompt_lock test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_robustness test_roles test_round_f test_round_g test_round_i test_run test_runner_lint test_runtime test_safety test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_showpieces test_site test_site_build test_site_sections test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_stale test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [32.83s] [ran] [tree aa0397cca93c] [world 2f1906870a] (2026-11-07T20:05:21Z)
- (step 1) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_hooks.py -k unverifiable` → exit 0 · Ran 1 test in 0.058s / OK [ran] [tree 03db82ec839f] [world 2f1906870a] (2026-11-07T20:12:52Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_compact test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_fast_equiv test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_model_probe test_models test_models_systemone test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_profile test_progress test_projects test_prompt_lock test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_robustness test_roles test_round_f test_round_g test_round_i test_run test_runner_lint test_runtime test_safety test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_showpieces test_site test_site_build test_site_sections test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_stale test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [21.09s] [ran] [tree 2bea7168cc9a] [world 2f1906870a] (2026-11-07T20:29:38Z)
- (audit self) `read hooks._rm_var against Claude Code 2.1.319's own patterns (tXt, NVo, derived) and probed CC headless: wildcard deny rules were the prompt's cause; setup prune keeps the user's own rules` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:04Z)
- (audit intent) `read hooks._rm_var against Claude Code 2.1.319's own patterns (tXt, NVo, derived) and probed CC headless: wildcard deny rules were the prompt's cause; setup prune keeps the user's own rules` → no issues [tree 673f04ab6c3f] (2026-11-07T21:47:04Z)
- (audit self) `merged foreman/build into its branch (test_doctor's and test_hooks' new tests sat beside T-3727's and T-3725's at the same spots; kept both); test_doctor and test_hooks green after the merge (467 tests)` → no issues [tree ab2c81a94589] (2026-11-08T02:36:08Z)
- (audit intent) `unchanged by the merge: no rm deny rules installed, install-user prunes old ones, rm-variable refusal narrowed` → no issues [tree ab2c81a94589] (2026-11-08T02:36:09Z)
- (audit intent) `re-read the landed diff (merge bbae84cb2 vs its first parent): setup.py drops the five rm deny rules and prunes retired ones from deny_added, lanes.py adds the andon verb (moves ANDON.md to .fm-scratch), kalevala.py undo hint is mv not rm -rf, doctor.py adds an info-only permission mode line, hooks.py _rm_var refuses only the shapes CC 2.1.319 flags; each matches the three acceptance criteria and the Interpretation` → no issues [tree 281b9f00f686] (2026-11-08T04:22:00Z)
- (audit edge) `read hooks._rm_var/_rm_fix and setup.plan_install: literal paths, ${VAR:?} guards and no-rm commands return None; cd/pwd/dirname-derived vars get a literal-path message; a user's own deny rule is kept because only names in deny_added not in DENY_RULES are removed; lanes.cmd_lane andon with no ANDON.md answers 'nothing to answer' and a second call after a rename is safe (os.replace overwrites); split is quote-blind but errs toward not refusing` → no issues [tree 281b9f00f686] (2026-11-08T04:22:01Z)
- `python3 plugin/tests/run.py test_lanes test_kalevala test_doctor` → ✗ exit 1 · Ran 460 tests in 245.0s (79 jobs, 16 at a time; slowest: Lanes 35s, KalevalaStep 30s, LaneRecovery 25s) / FAILED (9 classes: test_lanes.Lanes, test_doctor.Checks, test_kalevala.KalevalaStep, test_lane (start tree + this task's tests) [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:21:07Z)
- `python3 plugin/tests/run.py test_lanes test_kalevala test_doctor` → exit 0 · Ran 341 tests in 206.7s (183 jobs, 16 at a time; slowest: KalevalaStep 11s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, ViewsRepair 8s; cpu 105.5 s); 127 more green in the [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:21:07Z)
- `python3 plugin/tests/run.py test_lanes test_kalevala test_doctor -k AndonClear -k RestartUndoHasNoRm -k PermissionMode` → ✗ exit 1 · Ran 6 tests in 2.2s (3 jobs, 16 at a time; slowest: AndonClear 0s, RestartUndoHasNoRm 0s, PermissionMode 0s) / FAILED (3 classes: test_doctor.PermissionMode, test_lanes.AndonClear, test_kalevala.Resta (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:27Z)
- `python3 plugin/tests/run.py test_lanes test_kalevala test_doctor -k AndonClear -k RestartUndoHasNoRm -k PermissionMode` → exit 0 · Ran 6 tests in 0.6s (3 jobs, 16 at a time; slowest: AndonClear 0s, RestartUndoHasNoRm 0s, PermissionMode 0s; cpu 0.7 s) / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:27Z)
- (audit adversary) `read its merged diff (bbae84cb2, 13 files): hooks._rm_var only adds a deny (an rm/rmdir/unlink whose target starts with an unverifiable shell variable) with a rewrite as advice, never an allow; tried rm -rf $X/, rm -rf "$d", rm -rf ${X:?}/y in my head against _RM_A/_RM_B: the first two refused, the guarded one passes; the retired settings deny rules (rm -rf / and friends) are covered by the Ward (test_guard_cases: rm -rf ~ blocks) and CC's dangerousRemoval; setup only removes rules it installed itself (deny_added)` → held: no path from this change makes a catastrophic delete pass [tree 057f9295ed83] (2026-11-09T10:04:22Z)
- (audit adversary) `read merge bbae84cb2: _rm_var only adds denials (a missed shape lets through what passed before, never more); the andon verb is os.replace of the lane's own ANDON.md into .fm-scratch, no path from input; setup drops only rules it installed itself (deny_added minus DENY_RULES), never the user's own; the retired rm deny rules leave the Ward's catastrophic-delete block, which test_guard_cases and test_guard_diff still pin with rm -rf ~ payloads` → ok [tree 48372ed0a66a] (2026-11-09T15:19:32Z)
- (audit operator) `the deny text names the rewrite to run, so an agent fixes the command in one step; doctor names the prompts CC raises itself; fm-builder.md tells builders to leave scratch rather than rm it` → ok [tree 48372ed0a66a] (2026-11-09T15:19:33Z)
- (audit edge) `_rm_var: ${VAR:?} guards and literal paths pass; a var set to a literal earlier on the line is rewritten to that literal; cd/pwd/dirname/git-derived vars get no mechanical rewrite and say so; the quote-blind token split errs toward allowing; the andon verb with no ANDON.md says there is nothing to answer` → ok [tree 48372ed0a66a] (2026-11-09T15:19:38Z)
- (ac 1) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_lanes.py -k AndonClear` → exit 0 · Ran 2 tests in 0.136s / OK [ran] [tree f3c5cd17bc93] [world 3c28630d6b] (2026-11-09T17:45:24Z)
- (ac 2) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_kalevala.py -k RestartUndoHasNoRm` → exit 0 · Ran 1 test in 0.028s / OK [ran] [tree f3c5cd17bc93] [world 3c28630d6b] (2026-11-09T17:45:24Z)
- (ac 3) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_doctor.py -k PermissionMode` → exit 0 · Ran 3 tests in 0.001s / OK [ran] [tree f3c5cd17bc93] [world 3c28630d6b] (2026-11-09T17:45:24Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree f3c5cd17bc93] [world 3c28630d6b] (2026-11-09T17:45:24Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7733eff6f)` → as recorded before the merge, after lane tip 7733eff6f [tree f3c5cd17bc93] (2026-11-09T17:45:24Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7733eff6f)` → as recorded before the merge, after lane tip 7733eff6f [tree f3c5cd17bc93] (2026-11-09T17:45:24Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7733eff6f)` → as recorded before the merge, after lane tip 7733eff6f [tree f3c5cd17bc93] (2026-11-09T17:45:24Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7733eff6f)` → as recorded before the merge, after lane tip 7733eff6f [tree f3c5cd17bc93] (2026-11-09T17:45:24Z)
## Log
- 2026-11-07T19:33:32Z created
- 2026-11-07T19:36:47Z set title=Safe rm runs without asking the user: when the Ward can prove an rm, unlink or find -delete touches only literal paths inside the agent's own worktree, lane, scratchpad, /tmp/claude-* or a mktemp dir made on the same line, Sampo's PreToolUse pre-approves it so Claude Code never prompts ("dangerous rm command not ruled out", 2026-11-07); anything else keeps Claude Code's prompt and the Ward's rules unchanged
- 2026-11-07T19:41:28Z set title=Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override CC's dangerousRemoval safety check (read from CC 2.1.319: only the permission mode waives it), so fm-builder.md's "delete ANDON.md" becomes a sampo verb, kalevala's rm -rf undo hint a sampo undo, builders leave scratch instead of deleting it, and sampo doctor reports the builder permission mode and that rm will prompt in it
- 2026-11-07T19:42:28Z planned: it has criteria and steps
- 2026-11-07T19:42:28Z set approved=True
- 2026-11-07T19:42:55Z focused
- 2026-11-07T19:42:55Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-07T23:10:30Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/e2e/roundtrip.py; blamed: bisection, 3 probe(s) of the whole red gate
    PASS  installed: plugin foreman@foreman
    PASS  uninstall.sh exits 0: [1m==>[0m Done. The repo itself stays at /run/user/1000/fm-roundtrip-u1nv3tug/home/.claude/foreman (delete it if you no longer want it).
    PASS  uninstalled: settings.json identical to the original: {}
    PASS  uninstalled: original statusLine and permission mode restored
    PASS  uninstalled: CLAUDE.md identical
    PASS  uninstalled: no rules symlink
    PASS  uninstalled: plugin removed
    PASS  uninstalled: marketplace removed: Configured marketplaces:
    
      ❯ anthropic-plugin-directory
        Source: Built in (Anthropic Directory)
    PASS  uninstalled: state/ removed only after archiving
    PASS  reinstall: identical wiring: {}
    
    roundtrip: 16/17 checks passed
- 2026-11-08T03:18:22Z merged worktree-agent-a014064f218787854 in merge train
- 2026-11-08T03:19:33Z verified: the full suite is green on 3d198acb6, which contains bbae84cb2
- 2026-11-08T17:58:30Z close-prep: red-to-green proved on test_lanes/test_kalevala/test_doctor (AndonClear, RestartUndoHasNoRm, PermissionMode)
- 2026-11-08T20:37:40Z land: close refused: T-3704 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/lib/sampo/setup.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_cpu.py, plugin/tests/test_guard_pipes.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adver… @ 1c87cc8ad2b5 7733eff6f
- 2026-11-09T02:57:09Z land: close refused: T-3704 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/lib/sampo/setup.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_cpu.py, plugin/tests/test_guard_pipes.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adver… @ 1c87cc8ad2b5 7733eff6f
- 2026-11-09T09:22:28Z land: close refused: T-3704 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: plugin/lib/sampo/setup.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_cpu.py, plugin/tests/test_guard_pipes.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adver… @ 1c87cc8ad2b5 7733eff6f
- 2026-11-09T15:41:30Z land: close refused: T-3704: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; its lane is kept @ 8d8f84db6dc6 7733eff6f
- 2026-11-09T17:48:05Z done
- 2026-11-09T17:48:08Z committed e883f9add (1 file)
- 2026-11-09T17:48:15Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a014064f218787854
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-2563 [FEATURE M, done, 3 steps] Anergy for permission prompts: time each prompt to its PostToolUse and report reflex-approved command classes (spike) — lesson: A spike…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
## Close fields
CHANGELOG: Sampo no longer installs Bash(rm -rf …) deny rules, and install-user removes the ones an earlier install added (a user's own deny rules stay): a wildcard rule such as rm -rf /* denied every rm -rf of an absolute path, and its text inside a command Claude Code could not parse simply made it ask the user, bypass-immune. Sampo also refuses an agent's rm only where Claude Code 2.1.319's removal check would ask, and says the literal path to write; agents need no rm for Sampo's own bookkeeping (T-3704)
TITLE: rm needs no approval: no rm deny rules, narrow rm-variable refusal, andon verb (T-3704)
LESSON: A wildcard deny rule in Claude Code matches far more than its literal text, and any deny rule's text found inside a hard-to-parse command makes it ask, so a backstop rule must never name a common command prefix.
NUMBERS: none: not a performance task; the brief shows tests passing, no timings
DOCS: none: the diff touches no README or docs; the rule lives in plugin/agents/fm-builder.md and the new doctor line
## Why not caught
No test ran Claude Code's own permission check against Sampo's installed deny rules; a gate that installs the rules into a temp settings file and runs a headless CC with a parse-hostile rm -rf command would have shown the prompt. Now test_setup pins that no Bash(rm ...) rule is installed and test_hooks pins the rm-variable shapes.
## Measurements
none: not a performance task; the brief shows tests passing, no timings
## Lessons
- A wildcard deny rule in Claude Code matches far more than its literal text, and any deny rule's text found inside a hard-to-parse command makes it ask, so a backstop rule must never name a common command prefix.
## Files touched
- plugin/tests/test_lanes.py
- plugin/tests/test_kalevala.py
- plugin/tests/test_doctor.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/kalevala.py
- plugin/agents/fm-builder.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_hooks.py
- plugin/lib/sampo/hooks.py
- .fm-scratch/note.txt
- plugin/tests/test_setup.py
- plugin/lib/sampo/setup.py
- plugin/tests/e2e/roundtrip.py
- MASTER.md
- README.md
- docs/board.md
- docs/map/files-1.md
- docs/map/files-lib-1.md
- docs/map/files-lib-3.md
- docs/map/ops-1.md
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/tests/foreman-ui.test.tsx
- mods/foreman-ui/types/index.d.ts
- plugin/bin/sampo
- plugin/hooks/hook
- plugin/lib/fmboard.py
- plugin/lib/fmguard.py
- plugin/lib/fmreadme.py
- plugin/lib/sampo/board.py
