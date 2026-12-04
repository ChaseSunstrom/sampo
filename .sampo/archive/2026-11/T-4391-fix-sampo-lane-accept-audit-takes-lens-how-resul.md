---
id: T-4391
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T20:53:17Z
updated: 2026-11-12T00:57:57Z
builder_model: haiku
base: 6cf42dcb0c2bac12afb3d4f837ae465954b8380b
base_tree: 434511d1dd7947d48f5ed9dc466196275e298f4f
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-11T21:36:01Z
plan0_scope: []
builder_returned: 2026-11-11T21:57:56Z
check_state: running
check_tip: 4093eb1ac92aa04b921286e0c2260e96aeeb782b
check_pid: 2765707
check_ticks: 21602848
check_tries: 1
check_log: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4391.log
inferred_deps: [T-4359, T-4362, T-4375]
inferred_why: T-4359: named in its request; T-4362: named in its request; T-4375: named in its request
group: CLI argument parsing
lane_stop: merged 2026-11-12T00:47:40Z
verified: strong
unproven: [docs]
lane_verified: 3c9bb179771502b0f532c21ca2d02794391c9180
---
# FIX: sampo lane accept --audit takes LENS HOW RESULT, but given two values and a second…
## Raw request
> FIX: sampo lane accept --audit takes LENS HOW RESULT, but given two values and a second --audit (accept ID --audit intent '<text>' --audit adversary '<text>') it records one audit (intent), drops the adversary one and says nothing: three closes today (T-4359, T-4362, T-4375) each needed the second audit recorded by hand; refuse the malformed form with the usage, or take LENS TEXT as how+result
## Interpretation
1) (chosen) sampo lane accept ID --audit LENS HOW RESULT takes three values per audit. Typed with two (accept ID --audit intent '<text>' --audit adversary '<text>') it recorded the intent audit, dropped the adversary one and printed nothing about it, three times on 2026-11-11 (T-4359, T-4362, T-4375). First find how the two-value form gets past a parser that declares nargs=3 (a pre-pass, an abbreviation, the next flag eaten as a value); then any --audit that does not carry exactly a known lens, a how and a result is refused before anything is recorded or started, with one line showing the form.
2) Take LENS TEXT and use the text as both how and result: ruled out, an audit's how and result are two facts and a guess would put a wrong one on record.
3) Warn and go on: ruled out, an accept with a missing audit starts a check and lands a lane the close then refuses.
## Assumptions (confidence)
## Acceptance criteria
- [x] accept with two values to --audit and a second --audit is refused (non-zero exit, a line naming --audit LENS HOW RESULT and the lens it could not read), and records no audit, no acceptance and starts no check — verify with `python3 plugin/tests/run.py test_lane_accept_audit -k two_values_refused`
- [x] a value of --audit that is itself a flag of the command (--audit eaten as HOW or RESULT), an unknown lens and an empty how or result are refused the same way; the three-value form, once or repeated, records each audit as before — verify with `python3 plugin/tests/run.py test_lane_accept_audit -k eaten_flag -k unknown_lens -k empty -k three_values`
- [x] the lane suites stay green — verify with `python3 plugin/tests/run.py test_lane_accept_audit test_accept_check`
## Non-goals
## Approach (options → choice → why)
Choice 1 on 3 (85%): validate before any effect.
1) validate every triple first, in the accept action, against the lenses the audit gate itself knows (the same list sampo task audit checks), and refuse with the form; fails if: the cause is in a pre-pass that never reaches the action (then fix it there too).
2) use what exists: sampo task audit's own lens check and its UsageError wording; likely outcome: about 15 lines.
3) a custom argparse action for --audit: fails if: the two-value form never reaches argparse's nargs check, which today's silent pass suggests.
4) do less: only the help text: fails if: the next close types it the same way.
## Risks and rollback
A script that relied on the silent form now fails loudly: that is the point. Rollback: git revert of the lane's merge.
## Execution prompt
## Steps
1. [x] reproduce in a new plugin/tests/test_lane_accept_audit.py (a temp project and lane as test_accept_check.py builds them): the two-value form as typed above records one audit and exits 0; name in the test's docstring how it got past nargs=3
2. [x] the fix at that cause, and one validation of every --audit triple (lens known to the audit gate's own list, how and result non-empty, no value that is one of the parser's own option strings) before accept records or starts anything
3. [x] the flag's help line and the docs/map line for sampo lane accept say the three values
## Resume here
## Docs impact
docs/map/files-lib-4.md (the `accept` line) and the `--audit` help text in plugin/lib/sampo/cli.py.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_accept_audit -k two_values_refused` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: TwoValues 1s; cpu 1.0 s) / OK [ran] [tree 2842b5490bee] [world c30dcdb9a4] (2026-11-11T21:40:31Z)
- (step 2) `python3 plugin/tests/run.py test_lane_accept_audit -k eaten_flag -k unknown_lens -k empty -k three_values` → exit 0 · Ran 5 tests in 1.6s (2 jobs, 16 at a time; slowest: Malformed 1s, ThreeValues 1s; cpu 1.6 s) / OK [ran] [tree 2842b5490bee] [world c30dcdb9a4] (2026-11-11T21:40:35Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 70 tests in 217.5s (25 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; [ran] [tree 2842b5490bee] [world c30dcdb9a4] (2026-11-11T22:22:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_accept_audit -k two_values_refused` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: TwoValues 0s; cpu 0.9 s) / OK [ran] [tree 2842b5490bee] [world c30dcdb9a4] (2026-11-11T22:22:53Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_accept_audit -k eaten_flag -k unknown_lens -k empty -k three_values` → exit 0 · Ran 5 tests in 1.6s (2 jobs, 16 at a time; slowest: Malformed 1s, ThreeValues 1s; cpu 1.7 s) / OK [ran] [tree 2842b5490bee] [world c30dcdb9a4] (2026-11-11T22:22:55Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_accept_audit test_accept_check` → exit 0 · Ran 24 tests in 79.0s (11 jobs, 16 at a time; slowest: MergeTip 1s, Red 1s, CutOff 1s; cpu 12.5 s; waited 296 s for a slot); 24 more green in the cache / OK [ran] [tree 2842b5490bee] [world c30dcdb9a4] (2026-11-11T22:24:15Z)
- `python3 plugin/tests/run.py test_lane_accept_audit -k two_values_refused` → ✗ exit 1 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: TwoValues 0s; cpu 3.6 s) / FAILED (1 classes: test_lane_accept_audit.TwoValues) (start tree + this task's tests) [ran] [tree 2842b5490bee] [world c30dcdb9a4] (2026-11-11T22:35:36Z)
- `python3 plugin/tests/run.py test_lane_accept_audit -k two_values_refused` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: TwoValues 0s; cpu 0.9 s) / OK [ran] [tree 2842b5490bee] [world c30dcdb9a4] (2026-11-11T22:35:36Z)
- (audit intent) `read the 40 added lines of train.py and the help text against the three criteria` → ok: _audit_rows reads every typed audit before accept records or starts anything: a value that is one of the lane parser's own option strings, an empty how or result, an unknown lens, and words left after the audits are each refused with the three-value form and the lens it could not read; the three-value form, once or repeated, reaches the old code unchanged; 6 tests, the two-value test red on the old code [tree 2842b5490bee] (2026-11-11T22:38:12Z)
- (audit edge) `a result that legitimately starts with two dashes, --audit=value forms, a lens typed twice, words after the audits on purpose` → ok: a value is refused only when the part before = is exactly an option of the lane verb, so prose that starts with dashes passes; a lens typed twice records twice as before; accept takes one lane, so words after the audits were never task ids there; no accepted form is newly refused except leftover words, which were silently dropped before (my own close scripts typed a fourth value today and lost it without a word) [tree 2842b5490bee] (2026-11-11T22:38:12Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_tbench test_bench_under test_big_plan test_big_tiers test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_contract test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_kinds test_exam_think test_execution test_export test_extras test_find test_finish_proved test_finish_reuse test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmshot test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_exec_vectors test_guard_hardening test_guard_mine test_guard_try test_handoff test_headroom test_help test_hooks test_hotfn test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_nice_runs test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_budget test_smith_cards test_smith_carry test_smith_early_done test_smith_fit test_smith_record test_smith_small test_smoke test_smoke_profiles test_snapshots test_spar test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 10 tests in 4.6s (1 jobs, 16 at a time; slowest: PluginFiles 0s; cpu 4.4 s); 14 more green in the cache / OK [ran] [tree 2842b5490bee] [world c30dcdb9a4] (2026-11-11T23:42:48Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_accept_audit -k two_values_refused` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: TwoValues 0s; cpu 0.6 s) / OK [ran] [tree 19f776b072c7] [world c30dcdb9a4] (2026-11-12T00:47:53Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_accept_audit -k eaten_flag -k unknown_lens -k empty -k three_values` → exit 0 · Ran 5 tests in 0.9s (2 jobs, 16 at a time; slowest: Malformed 0s, ThreeValues 0s; cpu 1.1 s) / OK [ran] [tree 19f776b072c7] [world c30dcdb9a4] (2026-11-12T00:47:53Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_accept_audit test_accept_check` → exit 0 · Ran 6 tests in 5.2s (2 jobs, 16 at a time; slowest: Red 1s, Starts 1s; cpu 5.1 s); 51 more green in the cache / OK [ran] [tree 19f776b072c7] [world c30dcdb9a4] (2026-11-12T00:47:53Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4093eb1ac)` → as recorded before the merge, after lane tip 4093eb1ac [tree 19f776b072c7] (2026-11-12T00:47:53Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4093eb1ac)` → as recorded before the merge, after lane tip 4093eb1ac [tree 19f776b072c7] (2026-11-12T00:47:53Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4093eb1ac)` → as recorded before the merge, after lane tip 4093eb1ac [tree 19f776b072c7] (2026-11-12T00:47:53Z)
## Log
- 2026-11-11T20:53:17Z created
- 2026-11-11T21:35:41Z planned: it has criteria and steps
- 2026-11-11T21:35:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4391.builder.md
- 2026-11-11T21:36:01Z focused
- 2026-11-11T21:36:01Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-11T21:57:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T22:19:11Z focused
- 2026-11-11T22:38:13Z check started on 4093eb1ac (pid 2765707, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4391.log)
- 2026-11-12T00:47:40Z merged worktree-agent-ab650c59f09127849 in merge train
- 2026-11-12T00:48:10Z done
- 2026-11-12T00:48:15Z committed 76b5b0e86 (1 file)
- 2026-11-12T00:48:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab650c59f09127849
- 2026-11-12T00:57:57Z verified: the full suite is green on 7d9cb7690, which contains 3c9bb1797
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- T-4286 [FEATURE M, active, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected…
- research T-2335-review: Changes needed, but only for the MEDIUM items. I read the code and could not run it; no shell was available. The 9 PlanContent tests are green in…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: sampo lane accept now refuses a malformed --audit (two values, an option eaten as a value, an unknown lens, an empty how or result, leftover words) with the --audit LENS HOW RESULT form before recording or starting anything (T-4391).
TITLE: lane accept refuses a malformed --audit before recording anything (T-4391)
LESSON: a fixed-count argparse option can swallow the next option as its last value (Python 3.14), and a trailing nargs="*" positional swallows the rest, so a verb that reads such an option must validate every value before it acts.
NUMBERS: none: a validation fix, no metric moves.
DOCS: docs/map/files-lib-4.md (the `accept` line) and the `--audit` help text in plugin/lib/sampo/cli.py.
## Why not caught
T-3922's tests typed --audit with three values every time, and argparse was trusted to refuse a short one: on Python 3.14 an option that takes a fixed count accepts the next option string as its last value, and the lane verb's trailing list of task ids took the rest, so the short form parsed. No test typed the wrong form. The new tests type each wrong form through the real parser and assert that nothing was recorded or started.
## Measurements
none: a validation fix, no metric moves.
## Lessons
- a fixed-count argparse option can swallow the next option as its last value (Python 3.14), and a trailing nargs="*" positional swallows the rest, so a verb that reads such an option must validate every value before it acts.
## Files touched
- plugin/tests/test_lane_accept_audit.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-4.md
- plugin/lib/sampo/cli.py
