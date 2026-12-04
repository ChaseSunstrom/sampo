---
id: T-4359
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T18:29:18Z
updated: 2026-11-12T16:02:21Z
builder_model: haiku
base: 30232859b67d87ae73b9b5b19fcc133aff485f76
base_tree: 2fa4ccc138e364b84bc08d8f625ba4696250831a
predict_minutes: 50
predict_attempts: 1
plan0_at: 2026-11-11T19:30:52Z
plan0_scope: []
accepted_at: 1794429144.8
group: exam grading and reference runs
lane_stop_tip: 08f175064a7f8118c3261bba76dad80018102582
recoveries: [red_after_merge@2026-11-12T13:31:04Z]
lane_branch: worktree-agent-ad64c61e3f08585df
builder_returned: 2026-11-12T14:30:46Z
lane_stop: merged 2026-11-12T14:43:49Z
lane_verified: f488ee06a0924a2b0186ee083295cec33dcee39e
verified: strong
unproven: [docs, meaning]
---
# Sampo exam grade prints one total: a kind that falls hides under it (2026-11-11: the…
## Raw request
> sampo exam grade prints one total: a kind that falls hides under it (2026-11-11: the stack that took 'continue' from 0 to 19 of 24 fix points took the goal kind from 18 to 6 of 48, and the grade said 18 -> 25). The grade prints each kind's fixed/keyed, whole scenarios and false done, and beside it the last graded run of the same seed, agent, model and arm; a kind that fell is said first, in words, and exits 1 under --bar. Until then: ~/.cache/claude-ops/scripts/by_kind.py over ab_detail.py's output. Also: a before/after claim needs the spread: one repeat of an arm on the same code.
## Interpretation
1) (chosen) sampo exam grade, after its per-kind lines (T-4296, landed), finds the last earlier graded line with the same seed, agent, model, thinking arm, split and scenario set, and prints each kind's change beside it; a kind that fixed fewer points is said first, in words, and fails the grade under --bar.
2) A separate verb (sampo exam compare A B): ruled out as the only way, because the fall of 2026-11-11 was missed by a grade nobody thought to compare; the comparison has to arrive unasked. An explicit --against RUN is kept for choosing the other side.
3) Only store by_kind and leave the comparing to a reader: that is today, and it was missed.
## Assumptions (confidence)
## Acceptance criteria
- [x] a grade whose seed, agent, model, arm, split and scenario ids match an earlier graded line prints, per kind, fixed/fixable now and then with the difference, whole scenarios and false done, and names the earlier run; with no such line it says in one line that it has nothing to compare with — verify with `python3 plugin/tests/run.py test_exam_kinds -k against_last`
- [x] a kind that fixed fewer points than in the compared run is the first line of the comparison, in words ('goal fell from 18 to 6 of 48'), though the total rose; under --bar the grade then exits 1 and says the fall is why — verify with `python3 plugin/tests/run.py test_exam_kinds -k kind_fell`
- [x] when two or more earlier graded lines match (repeats of one arm on one code), the comparison states the spread between them per kind and says of each change whether it is larger than that spread; with one, it says no repeat exists so a small change is not sure — verify with `python3 plugin/tests/run.py test_exam_kinds -k spread`
- [x] the exam suites stay green — verify with `python3 plugin/tests/run.py test_exam_kinds test_exam test_exam_think`
- [x] the option --against RUN compares with that run's graded line; a run with a different scenario set or arm is refused with the difference named, never compared silently — verify with `python3 plugin/tests/run.py test_exam_kinds -k against_run`
## Non-goals
## Approach (options → choice → why)
1) the grade itself compares with the last matching graded line and says a fallen kind first; fails if: runs that are not comparable are matched (bounded: the match needs the same scenario ids, arm and model, and says which run it used), or an old line without by_kind is read as zeros (it is skipped, and said).
2) use what exists: the graded lines sampo exam grade already appends (by_kind, by_lang since T-4296), kinds_text and graded_text for the wording, the thinking stamp T-4297 writes on each local run, --bar's existing exit path, ~/.cache/claude-ops/scripts/by_kind.py as the shape of the table; likely outcome: choice 1 is built from these, one new function and no new file or verb.
3) a new verb sampo exam compare; fails if: nobody runs it (2026-11-11).
4) a dashboard panel instead of the grade's text; fails if: an unattended run never opens a page.
5) do less: only the per-kind lines (already landed); fails if: a fall still has to be noticed by someone holding the last run's numbers in their head.
Choice 1 on 2 (85%): the comparison arrives with the grade, unasked, and is refused where it would mislead.
## Risks and rollback
Read-only over the graded lines; the grade's numbers do not change. The --bar exit is new behaviour for a fallen kind: it is named in the output. Rollback: git revert of the lane's merge.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/tests/test_exam_kinds.py.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_exam_kinds.py: against_last, kind_fell, against_run, spread
2. [x] louhi: find the matching earlier graded lines (the tower lines keep by_kind since T-4296; match on seed, agent, model, thinking stamp, split, the scenario ids' hash; add that hash to the line if it is not there), build the comparison, put its text under kinds_text
3. [x] the option --against RUN and the --bar exit; the spread from repeats; docs/map line for sampo exam grade; CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-12T15:56:34Z steps 3/3 done
- git: foreman/build; 1 uncommitted: CHANGELOG.md
- touched since last checkpoint: ~/.cache/claude-ops/page/upd_1112a.py
## Docs impact
docs/map/files-lib-1.md (the T-4359 line), the --bar and --against help in plugin/lib/sampo/cli.py
## Verification evidence
- (ac 4) `python3 plugin/tests/run.py test_exam_kinds test_exam test_exam_think 2>&1 | tail -40` → ✗ exit 1 · Ran 185 tests in 153.7s (110 jobs, 16 at a time; slowest: KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 94s, ExamGen 57s, LeanKindGateHookDelay 42s; cpu 1267.0 [ran] [tree 0a4f81fb2d1e] [world c30dcdb9a4] (2026-11-11T19:43:12Z)
- (ac 4) `python3 plugin/tests/run.py test_exam_kinds test_exam test_exam_think 2>&1 | tail -8` → exit 0 · Ran 31 tests in 30.7s (31 jobs, 16 at a time; slowest: ExamAuthors.test_children_write_the_vague_ambiguous_and_missing_tool_requests 26s, ExamAuthors.test_children_author_slow_and_dep_scenarios_too 26 [ran] [tree 863c12c72786] [world c30dcdb9a4] (2026-11-11T19:52:27Z)
- (step 1) `python3 plugin/tests/run.py test_exam_kinds test_exam test_exam_think 2>&1 | tail -8` → exit 0 · Ran 31 tests in 30.7s (31 jobs, 16 at a time; slowest: ExamAuthors.test_children_write_the_vague_ambiguous_and_missing_tool_requests 26s, ExamAuthors.test_children_author_slow_and_dep_scenarios_too 26 [ran] [tree 863c12c72786] [world c30dcdb9a4] (2026-11-11T19:52:27Z)
- (step 1) `python3 plugin/tests/run.py test_exam_kinds -k against_last` → exit 0 · Ran 4 tests in 23.5s (4 jobs, 16 at a time; slowest: Against.test_against_last_skips_a_line_that_lacks_the_kinds_and_says_so 23s, Against.test_against_last_does_not_match_another_arm_without_against 2 [ran] [tree 863c12c72786] [world c30dcdb9a4] (2026-11-11T19:52:56Z)
- (step 2) `python3 plugin/tests/run.py test_exam_kinds test_exam test_exam_think` → exit 0 · Ran 28 tests in 269.9s (11 jobs, 16 at a time; slowest: GateBenchFixtures.test_the_real_import_map_has_hooks_py_for_every_runner_fixture 19s, FindCli.test_exam_finders_arm_runs_fm_find 6s, KalevalaFle [ran] [tree 863c12c72786] [world c30dcdb9a4] (2026-11-11T19:57:27Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_run` → exit 0 · Ran 224 tests in 80.8s (122 jobs, 16 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 15s, Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, RenameAliases.test_n [ran] [tree 863c12c72786] [world c30dcdb9a4] (2026-11-11T19:58:49Z)
- (step 4) `python3 plugin/tests/run.py test_exam_kinds` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.6 s); 40 more green in the cache / OK [ran] [tree 41ea18d80e88] [world c30dcdb9a4] (2026-11-11T20:22:18Z)
- (step 1) `python3 plugin/tests/run.py test_exam_kinds -k against_last -k kind_fell -k against_run -k spread` → exit 0 · Ran 19 tests in 34.4s (19 jobs, 16 at a time; slowest: Against.test_spread_of_repeats_says_whether_a_change_is_larger_than_it 33s, Against.test_against_run_compares_with_that_runs_line_not_the_last 33 [ran] [tree 5fd0ecc86aca] [world c30dcdb9a4] (2026-11-11T20:25:34Z)
- (step 2) `python3 plugin/tests/run.py test_exam_kinds -k against_last -k key_` → exit 0 · Ran 7 tests in 32.6s (7 jobs, 16 at a time; slowest: Review.test_key_against_names_the_reason_it_refuses 32s, Against.test_against_last_skips_a_line_that_lacks_the_kinds_and_says_so 21s, Against.test_ [ran] [tree 5fd0ecc86aca] [world c30dcdb9a4] (2026-11-11T20:26:08Z)
- (step 3) `python3 plugin/tests/run.py test_exam_kinds -k against_run -k spread -k rate_ -k union_ -k malformed` → exit 0 · Ran 19 tests in 36.3s (19 jobs, 16 at a time; slowest: Review.test_malformed_a_bad_tower_line_loses_no_grade_and_says_the_comparison_failed 34s, Against.test_spread_of_repeats_says_whether_a_change_is [ran] [tree 5fd0ecc86aca] [world c30dcdb9a4] (2026-11-11T20:26:45Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_kinds -k against_last` → exit 0 · Ran 4 tests in 46.1s (4 jobs, 16 at a time; slowest: Against.test_against_last_skips_a_line_that_lacks_the_kinds_and_says_so 23s, Against.test_against_last_does_not_match_another_arm_without_against 2 [ran] [tree 5fd0ecc86aca] [world c30dcdb9a4] (2026-11-11T20:27:32Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_kinds -k kind_fell` → exit 0 · Ran 3 tests in 34.8s (3 jobs, 16 at a time; slowest: Against.test_kind_fell_is_the_first_line_though_the_total_rose 22s, Against.test_kind_fell_fails_the_grade_under_bar_and_says_it_is_why 22s, Agains [ran] [tree 5fd0ecc86aca] [world c30dcdb9a4] (2026-11-11T20:28:07Z)
- (ac 3) `python3 plugin/tests/run.py test_exam_kinds -k spread` → exit 0 · Ran 8 tests in 34.2s (8 jobs, 16 at a time; slowest: Against.test_spread_of_repeats_says_whether_a_change_is_larger_than_it 33s, Against.test_spread_counts_a_regrade_of_one_run_once 28s, Review.test_s [ran] [tree 5fd0ecc86aca] [world c30dcdb9a4] (2026-11-11T20:28:42Z)
- (ac 4) `python3 plugin/tests/run.py test_exam_kinds test_exam test_exam_think` → exit 0 · Ran 94 tests in 154.9s (53 jobs, 16 at a time; slowest: ExamGen 68s, LeanKindGateHookDelay 35s, LeanKindGateSessionLine 32s; cpu 451.5 s; waited 587 s for a slot); 118 more green in the cache / OK [ran] [tree 5fd0ecc86aca] [world c30dcdb9a4] (2026-11-11T20:31:18Z)
- (ac 5) `python3 plugin/tests/run.py test_exam_kinds -k against_run` → exit 0 · Ran 4 tests in 33.8s (4 jobs, 16 at a time; slowest: Against.test_against_run_compares_with_that_runs_line_not_the_last 33s, Against.test_against_run_refuses_another_scenario_set_with_the_difference_n [ran] [tree 5fd0ecc86aca] [world c30dcdb9a4] (2026-11-11T20:31:53Z)
- (audit intent) `one fm-reviewer pass on the first commit (research/T-4359-review.md: 8 findings, the match key first), each fixed test-first in the second commit; the fix read line by line against the findings (the key carries reason, planner, small, request and author; a fall is judged by rate when fixable differs; the union of kinds; spread only on one code; the stamp after the refusal; a malformed line caught; equal repeats worded; exam run wired); exam suites 212 green` → met: a grade says each kind beside the last comparable one and the fallen kind first; no finding left open [tree 5fd0ecc86aca] (2026-11-11T20:32:24Z)
- (audit adversary) `what a wrong comparison could do: call a real fall noise or noise a fall. Two runs that differ in any stamp are never matched (each stamp's test tells two lines apart); --against a different run is refused with the difference named before any write; the spread is taken only from repeats on one code and says over how many; a malformed tower line costs neither the grade nor a traceback` → holds; left and said: the code group for the spread is the compared line's own, covered by hand-made lines only; rune.exam_lines still raises on a tower line whose run is a list (captured) [tree 5fd0ecc86aca] (2026-11-11T20:32:24Z)
- (step 1) `python3 plugin/tests/run.py test_exam_kinds -k against_last` → red as expected (exit 1) · Ran 1 tests in 25.1s (1 jobs, 16 at a time; slowest: Compare 11s; cpu 13.5 s) / FAILED (1 classes: test_exam_kinds.Compare) [ran] [tree 7ae5d9dace82] [world c30dcdb9a4] (2026-11-12T13:34:14Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_kinds -k against_last 2>&1 | tail -40` → exit 0 · Ran 1 tests in 27.7s (1 jobs, 16 at a time; slowest: Compare 27s; cpu 27.0 s) / OK [ran] [tree efab47c4d39e] [world c30dcdb9a4] (2026-11-12T13:38:41Z)
- (ac 3) `python3 plugin/tests/run.py test_exam_kinds -k spread 2>&1 | tail -6` → exit 0 · Ran 1 tests in 38.6s (1 jobs, 16 at a time; slowest: Compare 38s; cpu 37.6 s) / OK [ran] [tree bf21264a1f10] [world c30dcdb9a4] (2026-11-12T13:44:09Z)
- (step 2) `python3 plugin/tests/run.py test_exam_kinds -k against_last` → exit 0 · Ran 1 tests in 27.5s (1 jobs, 16 at a time; slowest: Compare 27s; cpu 27.0 s) / OK [ran] [tree fb19c23eb773] [world c30dcdb9a4] (2026-11-12T13:45:06Z)
- (step 2) `python3 plugin/tests/run.py test_exam_kinds -k kind_fell` → exit 0 · Ran 1 tests in 27.9s (1 jobs, 16 at a time; slowest: Compare 27s; cpu 26.7 s) / OK [ran] [tree fb19c23eb773] [world c30dcdb9a4] (2026-11-12T13:45:35Z)
- (step 3) `python3 plugin/tests/run.py test_exam_kinds -k spread` → exit 0 · Ran 1 tests in 38.7s (1 jobs, 16 at a time; slowest: Compare 38s; cpu 37.3 s) / OK [ran] [tree fb19c23eb773] [world c30dcdb9a4] (2026-11-12T13:46:17Z)
- (step 3) `python3 plugin/tests/run.py test_exam_kinds -k against_run` → exit 0 · Ran 2 tests in 39.6s (1 jobs, 16 at a time; slowest: Compare 39s; cpu 37.3 s) / OK [ran] [tree fb19c23eb773] [world c30dcdb9a4] (2026-11-12T13:46:59Z)
- (step 3) `python3 plugin/tests/run.py test_exam_kinds test_exam test_exam_think` → exit 0 · Ran 111 tests in 456.6s (96 jobs, 16 at a time; slowest: KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 87s, KeptArm.test_kept_arm_a_regrade_of_the_same_arm_use [ran] [tree 5bc69bb59042] [world c30dcdb9a4] (2026-11-12T14:06:12Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_tbench test_bench_under test_big_plan test_big_tiers test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_kinds test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_nice_runs test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_owner test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_f test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_lib test_smith_parse test_smith_record test_smith_small test_smith_survey test_smoke test_smoke_profiles test_snapshots test_spar test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 124 · not run class: test_suite_hygiene.SuiteHygiene.test_the_screenshot_harness_runs_on_a_socket_of_its_own / run.py: stopped at its deadline [ran] [tree 5bc69bb59042] [world c30dcdb9a4] (2026-11-12T14:30:26Z)
- (audit edge) `read louhi.compare_grade and the --against/--bar refusals; merged trunk (clean) and ran test_exam_kinds and test_exam_think after it` → green; a refused grade writes no tower line, repeats exclude the same run id; repeats are keyed on the generation stamp, a proxy for one code [tree 3a3f217ae11d] (2026-11-12T14:37:27Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_kinds -k against_last` → exit 0 · Ran 1 tests in 27.7s (1 jobs, 16 at a time; slowest: Compare 27s; cpu 26.9 s) / OK [ran] [tree 012bff7353c1] [world c30dcdb9a4] (2026-11-12T15:54:26Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_kinds -k kind_fell` → exit 0 · Ran 1 tests in 27.8s (1 jobs, 16 at a time; slowest: Compare 27s; cpu 26.9 s) / OK [ran] [tree 012bff7353c1] [world c30dcdb9a4] (2026-11-12T15:54:26Z)
- (ac 3) `python3 plugin/tests/run.py test_exam_kinds -k spread` → exit 0 · Ran 1 tests in 38.7s (1 jobs, 16 at a time; slowest: Compare 38s; cpu 37.4 s) / OK [ran] [tree 012bff7353c1] [world c30dcdb9a4] (2026-11-12T15:54:26Z)
- (ac 4) `python3 plugin/tests/run.py test_exam_kinds test_exam test_exam_think` → exit 0 · Ran 83 tests in 49.4s (58 jobs, 16 at a time; slowest: LeanKindGateHookDelay 37s, ExamGen.test_exists_parts_and_trigger_scenarios_render_check_and_grade 34s, LeanKindGateGuardAllow 32s; cpu 387.6 s; w [ran] [tree 012bff7353c1] [world c30dcdb9a4] (2026-11-12T15:54:26Z)
- (ac 5) `python3 plugin/tests/run.py test_exam_kinds -k against_run` → exit 0 · Ran 2 tests in 32.4s (2 jobs, 16 at a time; slowest: Compare.test_against_run_compares_with_that_run_or_refuses_by_name 32s, Compare.test_against_run_the_arm_is_part_of_the_match 5s; cpu 37.5 s) / OK [ran] [tree 012bff7353c1] [world c30dcdb9a4] (2026-11-12T15:54:26Z)
- (audit intent) `read louhi.compare_grade, compare_text and the --against and --bar handling in cli.py; ran test_exam_kinds and test_exam_think after merging trunk` → exam grade compares each kind with the last comparable run and exits 1 under --bar when a kind fell, so a fall no longer hides under the total [tree 012bff7353c1] (2026-11-12T15:54:26Z)
- (audit edge) `read louhi.compare_grade, compare_text and the --against and --bar handling in cli.py; ran test_exam_kinds and test_exam_think after merging trunk` → a first grade says there is nothing to compare with; a refused --against writes no tower line; repeats exclude the same run id and lines without ids; repeats are keyed on the generation stamp, a proxy captured as T-4486 [tree 012bff7353c1] (2026-11-12T15:54:26Z)
- (audit adversary) `read louhi.compare_grade, compare_text and the --against and --bar handling in cli.py; ran test_exam_kinds and test_exam_think after merging trunk` → the diff adds no hashing; the sha1 calls in cli.py and louhi.py are content keys (a command tag, a file digest, a text's id for the vector cache), no secret. --against takes a run id that is looked up among recorded runs only, never used as a path [tree 012bff7353c1] (2026-11-12T15:54:26Z)
## Log
- 2026-11-11T18:29:18Z created
- 2026-11-11T19:30:29Z planned: it has criteria and steps
- 2026-11-11T19:30:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4359.builder.md
- 2026-11-11T19:30:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4359.builder.md
- 2026-11-11T19:30:52Z focused
- 2026-11-11T19:30:52Z predicted from its closes: 50 min, 1 attempt(s)
- 2026-11-11T21:52:40Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 401 affected test module(s), failing test_selfcheck.SelfCheck; blamed: the failure output names docs/map/files-lib-1.md
        ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                          "Sampo's own map keeps 2 KB of room in every file")
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 'docs/map/files-lib-1.md has 1351 bytes left of its 90000 → split it: move a block of entries to a new docs/map shard and their MASTER.md index links with it' is not None : Sampo's own map keeps 2 KB of room in every file
    
    ----------------------------------------------------------------------
    Ran 9 tests in 1.796s
    
    FAILED (failures=1)
    
      failed class: test_selfcheck.SelfCheck
    
    Ran 7161 tests in 722.6s (3684 jobs, 16 at a time; slowest: Rendered 109s, KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 93s, Ship 85s; cpu 5278.5 s; waited 2450 s for a slot); 1405 more green in the cache
    
    FAILED (1 classes: test_selfcheck.SelfCheck)
- 2026-11-12T01:45:27Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 401 affected test module(s), failing test_selfcheck.SelfCheck; blamed: the failure output names docs/map/files-lib-1.md
        ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                    …
- 2026-11-12T13:31:04Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aca2a4cadbf73834a removed, work kept on worktree-agent-aca2a4cadbf73834a — recovery 1 of 2: red after merge
- 2026-11-12T13:31:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4359.builder.md
- 2026-11-12T13:31:18Z focused
- 2026-11-12T14:30:46Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-12T14:37:28Z check started on ad9a04acf (pid 683880, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4359.log)
- 2026-11-12T14:37:28Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T14:43:49Z merged worktree-agent-ad64c61e3f08585df in merge train
- 2026-11-12T14:43:57Z land: close refused: T-4359 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (recorded audits predate the last change; re-audit after the last change) (security-sensit… @ 2c090a3744d4 ad9a04acf ce76a994e2a8
- 2026-11-12T15:07:20Z verified: the full suite is green on f488ee06a, which contains f488ee06a
- 2026-11-12T15:39:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad64c61e3f08585df (branch worktree-agent-ad64c61e3f08585df kept: not merged); dropped: its work is on trunk (f488ee06a); the lane's tip is only a merge of trunk
- 2026-11-12T15:51:18Z focused
- 2026-11-12T16:02:21Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- T-4358 [FIX M, planned, 5 steps] sampo code: the planner's rule for 'continue' no longer turns a goal request into a refusal to plan; the plan thinks where the acts do n…
- T-4297 [FEATURE M, active, 4 steps] FEATURE: sampo code's default thinking arm for a local profile is off, after T-4290 and…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: sampo exam grade sets each kind beside the last comparable grade and says a fallen kind first, though the total rose ('goal fell from 18 to 6 of 48'): it compares only with a run of the same seed, model, arm, reason, planner, small, request, author, split and scenario set, judges a kind by rate when its fixable count differs, names kinds that are new or no longer graded, takes its spread only from repeats on one code, takes --against RUN and --bar (on exam run too), refuses a bad --against before anything is written, and never loses a grade to a malformed tower line (T-4359)
TITLE: sampo exam grade compares like with like and says a fallen kind first (T-4359)
LESSON: A comparison's match key must carry every stamp that tells two runs apart, and a check that can refuse runs before the permanent write, not after it.
NUMBERS: the fall this would have said on its own grade: goal 18 to 6 of 48 between s8-042 and s8-045, found by hand a day later; 21 tests of the review round, exam suites 212 green
DOCS: docs/map/files-lib-1.md (the T-4359 line), the --bar and --against help in plugin/lib/sampo/cli.py
## Why not caught
none: new (a feature). What it answers was missed for a day: the goal kind fell from 18 to 6 of 48 while the total rose, and the grade printed only totals, so the fall was found by reading two grades side by side.
## Measurements
the fall this would have said on its own grade: goal 18 to 6 of 48 between s8-042 and s8-045, found by hand a day later; 21 tests of the review round, exam suites 212 green
## Lessons
- A comparison's match key must carry every stamp that tells two runs apart, and a check that can refuse runs before the permanent write, not after it.
## Files touched
- plugin/tests/test_exam_kinds.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-1.md
- plugin/tests/test_exam_think.py
