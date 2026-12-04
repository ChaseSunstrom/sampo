---
id: T-3274
type: FEATURE
tier: M
status: done
priority: normal
scope: [MASTER.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md, plugin/lib/fmmovemod.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/movemod.py, plugin/tests/test_movemod.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-06T02:27:49Z
updated: 2026-11-09T07:05:19Z
builder_model: haiku
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T02:28:32Z
plan0_scope: [plugin/lib/sampo/movemod.py, plugin/tests/test_movemod.py, plugin/lib/sampo/cli.py, CHANGELOG.md, MASTER.md]
recoveries: [red_after_merge@2026-11-08T15:06:10Z, red_after_merge@2026-11-09T05:14:44Z]
base: 43adbd0956a3ab1a772fd703eeb604f768cabc89
base_tree: 4967811cda0aacfbfde1e07cdf4a372c9180c3f9
verified: ok
unproven: [docs, typed]
lane_stop: merged 2026-11-09T06:58:59Z
lane_verified: df642174419f1232359b73811f700ebd9cd1aa63
---
# Moon C-010030: sampo move OLD NEW renames a sampo module and rewrites every import and reference, then proves it by importing every module
## Raw request
> Moon C-010030: sampo move OLD NEW renames a sampo module and rewrites every import and reference, then proves it by importing every module
## Interpretation
Reading 1 (chosen): a module mover for Sampo's own package: sampo move OLD NEW renames plugin/lib/sampo/OLD.py and rewrites every reference, proven by importing every module. Reading 2 (ruled out): moving arbitrary files in any codebase; sampo rewrite already renames identifiers, and a generic mover needs per-language import rules, too big for one lane. Partial: rewrite exists at plugin/lib/sampo/change.py:202 (identifiers only, no file move, no import proof).
## Assumptions (confidence)
## Acceptance criteria
- [x] dry run lists the files and sites it would change and writes nothing; --apply git-mvs the module and rewrites its imports, dotted uses, file-path mentions and test names in code, tests and docs, leaving no alias — verify with `python3 plugin/tests/run.py test_movemod`
- [x] --apply refuses a NEW that already exists or an OLD that is not a module, and --alias leaves a sys.modules shim like plugin/lib/fmcli.py — verify with `python3 plugin/tests/run.py test_movemod`
- [x] after --apply every module under plugin/lib/sampo imports in a fresh interpreter and the proof prints the affected tests to run; a failed import rolls the move back — verify with `python3 plugin/tests/run.py test_movemod`
## Non-goals
## Approach (options → choice → why)
1. New movemod.py: regex plan over git ls-files for import, dotted and path forms, git mv, subprocess import proof, rollback. Likely outcome: small, no collision with big files, covers the real alias pain.
2. Extend change.rewrite with a file-move mode. Likely outcome: reuses token rewriting but change.py grows and the identifier rule does not fit dotted module paths.
3. Use Python ast/libcst for exact import rewriting. fails if: libcst is not installed and docs and tests mention paths as text anyway.
4. Do less: only print the plan, no apply. Likely outcome: leaves the risky edit by hand, little value.

Choice 1 (85%): isolated new module, regex is enough because the proof import and the tests catch misses. Captured: none.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py, plugin/lib/fmhooks.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [x] write test_movemod.py first: a temp git repo with a tiny package (a.py imported by b.py, a test and a doc), red
2. [x] write plugin/lib/sampo/movemod.py: plan finds files and sites by regex on import, dotted and path forms; apply does git mv and atomic writes; prove imports every module in a subprocess python -I; rollback on failure; --alias writes the shim
3. [x] register move in cli.py with lazy() next to rewrite (flags --apply --alias)
4. [x] CHANGELOG line and a MASTER.md mention beside rewrite; run test_movemod
## Resume here
<!-- auto -->
- 2026-11-06T06:21:52Z step 1/4: write test_movemod.py first: a temp git repo with a tiny package (a.py imported by b.py, a test and a doc), red
- git: worktree-agent-a426fb9da61abd0f7; 0 uncommitted
## Docs impact
MASTER.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_movemod` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 1.5s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) (ran] (tree d4b356c33d2b] (world 2f1906870a] (2026-11-06T02:31:21Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_movemod` → exit 0 · Ran 7 tests in 25.2s (7 jobs, 16 at a time; slowest: MoveModTest.test_a_failed_import_rolls_the_move_back 9s, MoveModTest.test_a_bare_name_clash_in_a_file_blocks_the_move 5s, MoveModTest.test_apply_mo (ran] (tree ed991656961d] (world 2f1906870a] (2026-11-06T02:41:44Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_movemod` → exit 0 · Ran 7 tests in 21.0s (7 jobs, 16 at a time; slowest: MoveModTest.test_the_proof_names_the_affected_tests 4s, MoveModTest.test_alias_leaves_a_sys_modules_shim_like_the_fm_shims 3s, MoveModTest.test_app (ran] (tree ee583f1adf5c] (world 2f1906870a] (2026-11-06T02:45:29Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_movemod test_docs` → ✗ exit 1 · Ran 122 tests in 98.1s (35 jobs, 16 at a time; slowest: Fences 90s, DocsProof 86s, TaskLifecycle 49s) / FAILED (1 classes: test_rename_scan.RenameScan) (ran] (tree ee583f1adf5c] (world 2f1906870a] (2026-11-06T02:47:46Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_movemod test_rename_scan test_docs` → ✗ exit 1 · Ran 131 tests in 139.8s (93 jobs, 16 at a time; slowest: RenameScan 95s, TaskLifecycle 74s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 53s) / FAILED (1 classes: test_docs.Fenc (ran] (tree 0107fed94228] (world 2f1906870a] (2026-11-06T02:50:48Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_movemod test_rename_scan` → exit 0 · Ran 17 tests in 145.8s (17 jobs, 16 at a time; slowest: RenameScan.test_no_fm_only_command_regex 123s, RenameScan.test_user_visible_foreman_only_goes_down 14s, MoveModTest.test_the_proof_names_the_aff (ran] (tree 0107fed94228] (world 2f1906870a] (2026-11-06T02:54:29Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_movemod test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2349 tests in 1341.7s (801 jobs, 16 at a time; slowest: LeanKindGateSessionLine 394s, LeanKindGateGuardAllow 391s, LeanKindGateHookDelay 383s) / FAILED (1 classes: test_bookkeeping.FinishGaps) (ran] (tree 0107fed94228] (world 2f1906870a] (2026-11-06T03:17:01Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_movemod test_bookkeeping.FinishGaps.test_a_refused_field_naming_a_section_says_how_to_fill_it` → exit 0 · Ran 8 tests in 43.3s (8 jobs, 16 at a time; slowest: FinishGaps 28s, MoveModTest.test_a_failed_import_rolls_the_move_back 5s, MoveModTest.test_dry_run_names_every_site_and_writes_nothing 4s) / OK (ran] (tree a842eb3ee917] (world 2f1906870a] (2026-11-06T03:20:29Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_movemod test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [72.17s] (ran] (tree a842eb3ee917] (world 2f1906870a] (2026-11-06T03:35:47Z)
- (step 4) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_movemod` → ✗ exit 1 · Ran 11 tests in 4.5s (1 jobs, 2 at a time; slowest: MoveModTest 2s) / FAILED (1 classes: test_movemod.MoveModTest) (ran] (tree 49f66806df5b] (world 2f1906870a] (2026-11-06T04:33:16Z)
- (step 4) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_movemod` → exit 0 · Ran 11 tests in 9.6s (1 jobs, 2 at a time; slowest: MoveModTest 5s) / OK (ran] (tree e22072f25c09] (world 2f1906870a] (2026-11-06T04:34:05Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_cli test_code test_design_tokens test_docs test_docsdrift test_doctor test_exam test_find test_genesis test_goal test_hooks test_inbox_spec test_kalevala test_left_out test_library test_louhi_models test_mcp test_mint test_models test_moons_scale test_movemod test_parallel test_proof test_rename_scan test_scaffold test_session_fixes test_showpieces test_site_build test_small_cards test_snapshots test_ui_signals test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 2350 tests in 4649.7s (1690 jobs, 2 at a time; slowest: LeanKindGateHookDelay 486s, LeanKindGateSessionLine 486s, LeanKindGateGuardAllow 481s) / FAILED (5 classes: test_exam.LeanKindGateHookDelay, (ran] (tree e22072f25c09] (world 2f1906870a] (2026-11-06T05:51:53Z)
- (step 4) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_movemod` → exit 0 · Ran 11 tests in 6.3s (1 jobs, 2 at a time; slowest: MoveModTest 4s) / OK (ran] (tree e22072f25c09] (world 2f1906870a] (2026-11-06T06:17:54Z)
- (step 4) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_cli` → exit 0 · Ran 152 tests in 151.1s (128 jobs, 2 at a time; slowest: StateViews.test_state_md_is_bounded 42s, DecisionsResearchSelf 12s, TaskLifecycle.test_docs_named_in_docs_impact_must_exist_and_be_current 8s) (ran] (tree e22072f25c09] (world 2f1906870a] (2026-11-06T06:20:56Z)
- (step 4) `PYTHON_CPU_COUNT=2 nice -n 10 python3 plugin/tests/run.py test_left_out` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 2 at a time; slowest: LeftOut 1s) / OK (ran] (tree e22072f25c09] (world 2f1906870a] (2026-11-06T06:21:12Z)
- (ac 1) `python3 plugin/tests/run.py test_movemod 2>&1 | tail -60` → exit 0 · Ran 11 tests in 4.1s (1 jobs, 16 at a time; slowest: MoveModTest 0s; cpu 3.9 s) / OK [ran] [tree 80e97f316d11] [world 3c28630d6b] (2026-11-08T15:06:44Z)
- (ac 2) `python3 plugin/tests/run.py test_movemod 2>&1 | tail -60` → exit 0 · Ran 11 tests in 4.1s (1 jobs, 16 at a time; slowest: MoveModTest 0s; cpu 3.9 s) / OK [ran] [tree 80e97f316d11] [world 3c28630d6b] (2026-11-08T15:06:44Z)
- (ac 3) `python3 plugin/tests/run.py test_movemod 2>&1 | tail -60` → exit 0 · Ran 11 tests in 4.1s (1 jobs, 16 at a time; slowest: MoveModTest 0s; cpu 3.9 s) / OK [ran] [tree 80e97f316d11] [world 3c28630d6b] (2026-11-08T15:06:44Z)
- (step 2) `python3 plugin/tests/run.py test_movemod` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 11 more green in the cache / OK [ran] [tree 80e97f316d11] [world 3c28630d6b] (2026-11-08T15:09:19Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_live test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_movemod test_never_ran test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_ship test_ship_next test_showpieces test_site test_site_build test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · test_lane_overlap.Scan, test_scene_verify.Sketchbook, test_trust.ExplainBlock, test_approve_reads.ApproveReads, test_bench_family.Ablation, test_bookkeeping.CommitAfterFocus, test_bookkeeping.CommitOwnFiles, test_builder_mark.BuilderMark, test_bus.Conductor, test_callcards.Guard, test_check_paths.CheckPaths, test_code.PlanReadings, test_code_tui.Events, test_code_worker.Routing, test_conflict_history.ConflictHistory, test_control_room.Chords, test_core.LaterImports, test_core.RoundFirst, test_cost.SkillUsage, test_cpu.Cap, test_critique.InABrowser, test_defect_classes.DefectClasse [ran] [tree 80e97f316d11] [world 3c28630d6b] (2026-11-08T15:16:39Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_movemod` → exit 0 · Ran 11 tests in 71.8s (1 jobs, 16 at a time; slowest: MoveModTest 1s; cpu 1.2 s) / OK [ran] [tree 80e97f316d11] [world 3c28630d6b] (2026-11-08T15:17:58Z)
- (ac 1) `python3 plugin/tests/run.py test_movemod` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 11 more green in the cache / OK [ran] [tree c2136be3dfa5] [world 3c28630d6b] (2026-11-09T05:38:52Z)
- (ac 2) `python3 plugin/tests/run.py test_movemod` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.1 s); 11 more green in the cache / OK [ran] [tree c2136be3dfa5] [world 3c28630d6b] (2026-11-09T05:38:54Z)
- (ac 3) `python3 plugin/tests/run.py test_movemod` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 16 at a time; slowest: ; cpu 1.0 s); 11 more green in the cache / OK [ran] [tree c2136be3dfa5] [world 3c28630d6b] (2026-11-09T05:38:56Z)
- (ac 1) `python3 plugin/tests/run.py test_movemod` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:38:56Z [ran] [tree c2136be3dfa5] [world 3c28630d6b] (2026-11-09T05:39:17Z)
- (ac 2) `python3 plugin/tests/run.py test_movemod` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:38:56Z [ran] [tree c2136be3dfa5] [world 3c28630d6b] (2026-11-09T05:39:17Z)
- (ac 3) `python3 plugin/tests/run.py test_movemod` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:38:56Z [ran] [tree c2136be3dfa5] [world 3c28630d6b] (2026-11-09T05:39:17Z)
- (audit edge) `self: read movemod.py (330 lines) on today's tree: a dry run plans moves and rewrite sites and writes nothing; apply first proves the probe can run and notes modules already failing, then git-mvs, writes each rewritten file atomically and creates shims, and a fresh python -I -B interpreter must import every module of the package; any new failure, Ctrl-C or SystemExit rolls back created files, the git mvs (reversed) and the original bytes, and an incomplete rollback names its errors` → a NEW that exists or an OLD that isn't a module is refused before any write; a module already failing to import is not blamed on the move; a bare name clash in a file blocks the move; whole names only (lookarounds), so a module named like a prefix of another is left alone; --alias leaves the sys.modules shim at the old path [tree c2136be3dfa5] (2026-11-09T05:39:17Z)
- (audit adversary) `self: read movemod.py (330 lines) on today's tree: a dry run plans moves and rewrite sites and writes nothing; apply first proves the probe can run and notes modules already failing, then git-mvs, writes each rewritten file atomically and creates shims, and a fresh python -I -B interpreter must import every module of the package; any new failure, Ctrl-C or SystemExit rolls back created files, the git mvs (reversed) and the original bytes, and an incomplete rollback names its errors` → every git call is a fixed argv on the project's own root (no shell), the import probe is python -I -B with module names from the package listing (identifiers only), and nothing outside the repo's tracked files is rewritten [tree c2136be3dfa5] (2026-11-09T05:39:17Z)
- (audit intent) `self: read movemod.py (330 lines) on today's tree: a dry run plans moves and rewrite sites and writes nothing; apply first proves the probe can run and notes modules already failing, then git-mvs, writes each rewritten file atomically and creates shims, and a fresh python -I -B interpreter must import every module of the package; any new failure, Ctrl-C or SystemExit rolls back created files, the git mvs (reversed) and the original bytes, and an incomplete rollback names its errors` → the three criteria (dry run then apply rewrites every form, refusals and --alias, the fresh-interpreter proof with rollback) pass test_movemod, test_rename_aliases and test_rename_scan on today's tree [tree c2136be3dfa5] (2026-11-09T05:39:17Z)
## Log
- 2026-11-06T02:27:49Z created
- 2026-11-06T02:27:55Z set scope=['plugin/lib/sampo/movemod.py', 'plugin/tests/test_movemod.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md', 'MASTER.md']
- 2026-11-06T02:27:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3274.builder.md
- 2026-11-06T02:28:31Z focused
- 2026-11-06T02:28:32Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T02:42:08Z steer: scope widened to plugin/lib/fmmovemod.py, the fm shim a new plugin/lib module needs (standing rule)
- 2026-11-06T02:44:40Z steer: scope widened to docs/map/files-lib-1.md (the map entry for the new fmmovemod shim, beside fmchange, as the brief's docs step asks)
- 2026-11-07T16:04:33Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py, failing test_rename_aliases.RenameAliases, test_rename_scan.RenameScan; blamed: bisection, 3 probe(s) of the whole red gate
    
    - ['fmbisecthunk', 'fmmodmutate', 'fmmovemod', 'fmobjections']
    + [] : not exactly the shim
    
    ----------------------------------------------------------------------
    Ran 9 tests in 5.665s
    
    FAILED (failures=1, errors=4)
    
      failed class: test_rename_scan.RenameScan
      failed class: test_rename_aliases.RenameAliases
    
    Ran 7639 tests in 310.6s (1822 jobs, 16 at a time; slowest: JudgmentKinds 69s, Rendered 49s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 43s)
    
    FAILED (2 classes: test_rename_scan.RenameScan, test_rename_aliases.RenameAliases)
- 2026-11-08T06:09:32Z land: parked: T-3274: criterion 1 is red in ~/.claude/foreman/.claude/worktrees/agent-a426fb9da61abd0f7: `python3 plugin/tests/run.py test_movemod` → exit 1
- 2026-11-08T15:06:10Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a426fb9da61abd0f7 removed, work kept on worktree-agent-a426fb9da61abd0f7 — recovery 1 of 2: red after merge
- 2026-11-08T15:06:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3274.builder.md
- 2026-11-08T15:06:36Z focused
- 2026-11-08T20:06:37Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  state size           foreman-4a056f 5803 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             3 shipped feature(s) never showed their outcome; oldest foreman-4a056f seed:skills (metric:skills_loaded, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 292k over 11397 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 36% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 131 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          440 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  self docs            MASTER.md is over 90000 bytes
    
    fm doctor: FAILED (57 pass, 19 warn, 1 fail)
- 2026-11-08T21:19:46Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  state size           foreman-4a056f 5804 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             3 shipped feature(s) never showed their outcome; oldest foreman-4a056f seed:skills (metric:skills_loaded, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in trader-feebec: fm doctor --fix regenerates them
    WARN  proof worlds         541 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 289k over 11625 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 132 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 35% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 130 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          476 unreleased CHANGELOG entries, 6 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    WARN  integrity            ~/.claude/foreman: git core.fsync is not set, so a crash can leave empty objects (fm doctor --repair sets it)
    FAIL  self docs            MASTER.md is over 90000 bytes
    
    fm doctor: FAILED (58 pass, 18 warn, 1 fail)
- 2026-11-08T23:35:16Z land: parked: its merge turns the gates red: fm doctor; blamed: bisection, 3 probe(s) of the whole red gate
    WARN  state size           foreman-4a056f 5804 MB (most in exam: 5019 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes…
- 2026-11-09T05:14:44Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a1c5e218fd2040790 removed, work kept on worktree-agent-a1c5e218fd2040790 — recovery 2 of 2: red after merge
- 2026-11-09T05:14:52Z lane: ~/.claude/foreman.lanes/T-3274 on foreman/T-3274
- 2026-11-09T05:14:53Z focused
- 2026-11-09T05:26:19Z set scope=['plugin/lib/sampo/movemod.py', 'plugin/tests/test_movemod.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md', 'MASTER.md', 'docs/map/files-lib-2.md']
- 2026-11-09T05:26:19Z recovery: red was doctor's MASTER.md cap (90,206 of 90,000 bytes); the move line cut to the map's one-line form and focus's blast-radius detail moved from MASTER to docs/map/files-lib-2.md under fmgraph
- 2026-11-09T05:38:50Z set scope=['MASTER.md', 'docs/map/files-lib-1.md', 'docs/map/files-lib-2.md', 'plugin/lib/fmmovemod.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/movemod.py', 'plugin/tests/test_movemod.py', 'CHANGELOG.md']
- 2026-11-09T05:38:50Z scope: the whole diff (move module, its fm shim that test_rename_aliases requires per module, CLI verb, tests, the map lines in MASTER, files-lib-1 and files-lib-2)
- 2026-11-09T05:50:17Z done
- 2026-11-09T05:50:26Z committed 8eb6f08c5 (1 file)
- 2026-11-09T06:58:59Z merged foreman/T-3274 in merge train
- 2026-11-09T06:59:01Z lane removed: ~/.claude/foreman.lanes/T-3274
- 2026-11-09T07:05:19Z verified: the full suite is green on 09350a0dc, which contains df6421744
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2748 [CLEAN M, done, 4 steps] Internals become Sampo (T-2742 step 4): plugin/lib/fmX.py moves to the package plugin/lib/sampo/ under the decided map, each old fmX.py s…
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cli.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_verify_alias.py
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, MASTER.md, plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: `sampo move OLD NEW` renames a Sampo module with its shim and test, rewrites its imports, dotted uses, paths and test names across code, tests and docs (a dry run by default, --apply to write, --alias to keep the old path), then proves every module still imports in a fresh interpreter and rolls back on a failure (T-3274).
TITLE: sampo move: rename a module and prove it (T-3274)
LESSON: A builder adding a module line to MASTER.md must keep the map's one-line form: the file sits at its byte cap, so a long line turns doctor red only at land.
NUMBERS: none: a new verb, no measured metric
DOCS: MASTER.md, docs/map/files-lib-1.md, docs/map/files-lib-2.md
## Measurements
none: a new verb, no measured metric
## Why not caught
the builder's tests passed; only doctor's MASTER.md byte cap, run at land, saw the long map line (T-4034 adds a line-length check the builder runs)
## Lessons
- A builder adding a module line to MASTER.md must keep the map's one-line form: the file sits at its byte cap, so a long line turns doctor red only at land.
## Files touched
- MASTER.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- plugin/lib/fmmovemod.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/movemod.py
- plugin/tests/test_movemod.py
