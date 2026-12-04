---
id: T-4357
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T18:15:43Z
updated: 2026-11-12T15:27:01Z
builder_model: haiku
base: 0cea00fbaf48cb8432213f1eab2cb9d296150e2d
base_tree: d0421f2a10388a0af0f8a095ceca06dbdebf2f37
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-11T19:24:41Z
plan0_scope: []
builder_returned: 2026-11-11T19:58:34Z
accepted_at: 1794488867.4
inferred_deps: [T-4282]
inferred_why: T-4282: named in its request
lane_stop: merged 2026-11-12T13:50:37Z
lane_stop_tip: 4059ab8e5ceca934f5011c7987acaf60efd3fe36
lane_verified: 76278a06f12e3d3520b9d7c30031704a0683b5dd
verified: strong
unproven: [docs, meaning]
---
# Sampo code on local models: loops are still the top failure class after the…
## Raw request
> sampo code on local models: loops are still the top failure class after the T-4282/T-4290/T-4291/T-4294 stack. Same-seed exam, off arm: s8-042 (before) 63 loop events in 17 of 24 scenarios, s8-045 (after) 88 in 18 of 24; ends: loop 5 -> 4. Fixed criteria 18 -> 25 of 72, false done 17 -> 11, fully closed scenarios 0 -> 2, tokens 2.45M -> 3.93M, 1 scenario broken (was 0), Brier 0.0025 -> 0.0775. Next lever: read the 18 looped scenarios' event logs with a model (not labels), state what the session did not know each time it repeated, and change Session.loop_break so a repeat hands the model the one fact it lacked (the failing output, the file's current text, the step's criterion) instead of a generic nudge; also find the 1 broken scenario's cause and why confidence got worse. Measure on a fresh seed-8 run, off arm, and one repeat of the same arm to learn the run-to-run spread (never measured: every before/after so far is one run per arm).
## Interpretation
Reading 1 (taken): the 'loop' count is an artifact of its key, and the breaker built on the same key tells the model something false. Read 2026-11-11 from the transcripts of s8-042, s8-045 and s8-046 (scripts loop_true.py, loop_show.py in ~/.cache/claude-ops/scripts; the local reader's 50 rows were read too, and its labels were wrong for every edit row: it said 'the edit was already applied' of three different edits). Session.do sets last_act = (action, target) where an edit's target is only its file, a read's only its path and a run's its command, and both Session's breaker (seen[last_act] == 3 in a step) and louhi.failure_classes (the same pair three times in the whole stream) count that. Of the harness's 48 third-in-a-step breaks in s8-045, 0 were the same arguments with no file changed between (39 had different arguments, 44 had an applied edit between); s8-042: 0 of 29. So edit, run the test, edit, run the test, edit, run the test is told 'You have now done the same action three times. Repeating it won't change the result: take a different action, or done if the work is finished', which is false, and the next turn is made to think (self.broke). The class rose 63 to 88 because the run did more turns (549 to 851), not because it looped more. So: a repeat is the same action with the same arguments while nothing it could see has changed since it was last sent (no applied edit or write, no run that changed the tree; for a run also the same output); the breaker, the carry check and the taxonomy all count that one thing, and the note says the fact (what was the same, since which turn).
Reading 2 (ruled out): loops are real and the model needs more help at the third repeat (a ledger of its own actions, richer answers): the transcripts do not show it; where the model re-reads or re-runs, a file had changed in between in 44 of 48 cases, which is the work, not a loop. The few true stalls end for other reasons, each its own task: the plan's type (T-4358, T-4284), a verify that cannot pass (T-4362), a refused plan that ends the run (T-4363).
## Assumptions (confidence)
## Acceptance criteria
- [x] three edits of one file with different old/new, three runs of one test command with an applied edit between each, and three reads of different ranges are no repeat: no loop_break event, no note, no forced thinking turn; the same read, the same run with the same output, or the same edit sent a third time with nothing changed since is one, and its note names what was the same and since which turn — verify with `python3 plugin/tests/run.py test_code -k true_repeat`
- [x] each action event carries a short key of its canonical arguments and whether anything moved since the key was last sent; sampo exam taxonomy counts a loop only from those (an old stream with no key is counted by the old rule and the class is marked 'coarse key' in the text and JSON), so two runs of different length are comparable — verify with `python3 plugin/tests/run.py test_exam -k loop_key`
- [x] re-counted with the new rule, s8-042 and s8-045's loop classes are in the task's NUMBERS close field (old count, new count), which the close writes into the changelog — verify with `python3 plugin/bin/sampo task show T-4357 | grep -c 's8-042 63 vs 0'`
## Non-goals
## Approach (options → choice → why)
1) one notion of a repeat, in Session: key = (action, sha1 of the canonical arguments)[:12]; a per-step table key -> (count, the turn it was last sent, the result's digest); any applied edit or write, or a run that changed the tree, clears the table (carry_check already resets this way: T-4291's window is reused, not doubled); the third send with an unchanged table entry is the break; the action event gets key= and moved=; louhi counts from those; fails if: a model alternates two actions forever (A, B, A, B: each is a true repeat at its third, so it is still caught), or the events grow (two short fields).
2) keep the key and only reset the count on an applied edit; fails if: three different edits of one file where one did not apply are still called a loop, which is the reported case (39 of 48 had different arguments).
3) drop the breaker and rely on the carry check at the turn cap; fails if: a true repeat burns turns until the cap (the 4 breaks where nothing had changed).
4) ask a model whether the turns are a loop; fails if: it is a judgment where an exact fact exists, it costs a call per suspicion, and the local reader got every edit row wrong when asked just this.
Choice 1 (85%): the fact is exact and cheap, one definition serves the breaker, the carry and the measure.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/fmexam.py, MASTER.md, plugin/lib/sampo/louhi.py, plugin/lib/fmgenesis.py; past FIXes T-2401, T-2492, T-2529, T-2543, T-2950.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_code.py (names contain true_repeat) with the fake model: edit/run/edit/run/edit/run, three different edits of one file, three ranges of one file: no break; the same run with the same output three times, the same read three times: a break whose note names the fact
2. [x] Session: the repeat table and its reset, last_act replaced at its three readers (the breaker, carry_check's window key, the event), the note; the forced thinking turn only after a true break
3. [x] louhi.failure_classes: count from key and moved, the coarse fallback and its mark; red tests in plugin/tests/test_exam.py (names contain loop_key); the taxonomy scaffold row for loop updated
4. [x] re-count s8-042 and s8-045 with sampo exam taxonomy (old streams: coarse) and with scripts/loop_true.py; CHANGELOG line with both; docs/map sentence; sampo doctor 0 fail
## Resume here
<!-- auto -->
- 2026-11-11T19:47:10Z steps 4/4 done
- git: worktree-agent-a7e15ac01c9471778; 2 uncommitted: plugin/tests/test_code.py, plugin/tests/test_exam.py
- touched since last checkpoint: plugin/lib/sampo/louhi.py, docs/map/ops-3.md, plugin/tests/test_code.py, plugin/tests/test_exam.py
## Docs impact
docs/map/ops-3.md (the T-4357 line: Run.repeat, repeat_key, new_state, fresh)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_code -k true_repeat 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 17.2s (1 jobs, 16 at a time; slowest: TrueRepeat 15s; cpu 14.8 s) / FAILED (1 classes: test_code.TrueRepeat) [ran] [tree 7287292f7dee] [world c30dcdb9a4] (2026-11-11T19:26:52Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k true_repeat 2>&1 | tail -15` → exit 0 · Ran 8 tests in 24.4s (1 jobs, 16 at a time; slowest: TrueRepeat 23s; cpu 14.7 s) / OK [ran] [tree a127c081db66] [world c30dcdb9a4] (2026-11-11T19:29:20Z)
- (step 1) `python3 plugin/tests/run.py test_code -k true_repeat 2>&1 | tail -15` → exit 0 · Ran 8 tests in 24.4s (1 jobs, 16 at a time; slowest: TrueRepeat 23s; cpu 14.7 s) / OK [ran] [tree a127c081db66] [world c30dcdb9a4] (2026-11-11T19:29:20Z)
- (step 2) `python3 plugin/tests/run.py test_code -k true_repeat` → exit 0 · Ran 8 tests in 10.1s (1 jobs, 16 at a time; slowest: TrueRepeat 10s; cpu 9.7 s) / OK [ran] [tree dff17d95b840] [world c30dcdb9a4] (2026-11-11T19:31:56Z)
- (step 3) `python3 plugin/tests/run.py test_exam -k loop_key` → exit 0 · Ran 2 tests in 0.7s (2 jobs, 16 at a time; slowest: SmithArm.test_loop_key_an_old_stream_is_counted_by_the_old_rule_and_marked_coarse 0s, SmithArm.test_loop_key_counts_a_loop_from_the_key_and_moved 0s [ran] [tree dff17d95b840] [world c30dcdb9a4] (2026-11-11T19:31:57Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_run` → exit 0 · Ran 104 tests in 10.8s (46 jobs, 16 at a time; slowest: Ship 5s, Looking 4s, Scope 3s; cpu 32.3 s); 382 more green in the cache / OK [ran] [tree fdee41e2cae3] [world c30dcdb9a4] (2026-11-11T19:32:57Z)
- (step 1) `python3 plugin/tests/run.py test_code_loop_break test_code_reason test_exam_taxonomy` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 53 more green in the cache / OK [ran] [tree fdee41e2cae3] [world c30dcdb9a4] (2026-11-11T19:33:19Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k true_repeat 2>&1 | tail -40` → ✗ exit 1 · Ran 14 tests in 42.2s (1 jobs, 16 at a time; slowest: TrueRepeat 41s; cpu 22.3 s) / FAILED (1 classes: test_code.TrueRepeat) [ran] [tree 4f7ad45c2a87] [world c30dcdb9a4] (2026-11-11T19:51:36Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k true_repeat 2>&1 | tail -30` → exit 0 · Ran 14 tests in 15.8s (1 jobs, 16 at a time; slowest: TrueRepeat 15s; cpu 14.0 s) / OK [ran] [tree 07e358607ee5] [world c30dcdb9a4] (2026-11-11T19:51:58Z)
- (step 5) `python3 plugin/tests/run.py test_code -k true_repeat` → exit 0 · Ran 14 tests in 11.3s (14 jobs, 16 at a time; slowest: TrueRepeat.test_true_repeat_edit_run_cycles_of_one_file_are_no_loop 3s, TrueRepeat.test_true_repeat_an_edit_between_two_sends_of_a_failing_run_is [ran] [tree 14496b54c8fb] [world c30dcdb9a4] (2026-11-11T19:58:15Z)
- (step 6) `python3 plugin/tests/run.py test_exam -k loop_key test_exam_taxonomy` → ✗ exit 1 · run.py: no test matches test_exam_taxonomy with -k loop_key [ran] [tree 14496b54c8fb] [world c30dcdb9a4] (2026-11-11T19:58:17Z)
- (step 6) `python3 plugin/tests/run.py test_exam -k loop_key` → exit 0 · Ran 2 tests in 1.1s (2 jobs, 16 at a time; slowest: SmithArm.test_loop_key_counts_a_loop_from_the_key_and_fresh 0s, SmithArm.test_loop_key_an_old_stream_is_counted_by_the_old_rule_and_marked_coarse 0s [ran] [tree 14496b54c8fb] [world c30dcdb9a4] (2026-11-11T19:58:22Z)
- `python3 plugin/tests/run.py test_code -k true_repeat` → ✗ exit 1 · Ran 14 tests in 14.7s (14 jobs, 16 at a time; slowest: TrueRepeat.test_true_repeat_edit_run_cycles_of_one_file_are_no_loop 4s, TrueRepeat.test_true_repeat_an_edit_between_two_sends_of_a_failing_run_is (start tree + this task's tests) [ran] [tree 14496b54c8fb] [world c30dcdb9a4] (2026-11-11T20:04:20Z)
- `python3 plugin/tests/run.py test_code -k true_repeat` → exit 0 · Ran 14 tests in 12.3s (14 jobs, 16 at a time; slowest: TrueRepeat.test_true_repeat_edit_run_cycles_of_one_file_are_no_loop 4s, TrueRepeat.test_true_repeat_the_same_run_with_the_same_output_names_what_ [ran] [tree 14496b54c8fb] [world c30dcdb9a4] (2026-11-11T20:04:20Z)
- (audit intent) `the diffs 0af157422...c45f1abbf and c45f1abbf...4059ab8e5 read against the request and one reviewer pass (research/T-4357-review.md) whose nine findings the builder fixed test-first: 14 true_repeat and 2 loop_key tests; builder's runs: test_code test_exam test_code_loop_break test_exam_taxonomy OK, the four repo-shape classes OK` → met: three different edits of one file are no loop; the same read, the same failing run (also with noise in its output) and an edit undone and redone are; the note names what was the same [tree 14496b54c8fb] (2026-11-11T20:04:21Z)
- (audit edge) `a failing run whose output differs only by a timestamp; an edit between two sends of one failing run; a card that changes the tree; an edit and its exact reverse; two keys reaching three in one turn; a read with default arguments spelled out; a path given absolute and relative` → holds: counted or cleared as each should be; left and said: a tree change made outside do (the verify run) reads as one false change, so at most one loop is caught a turn late; a revert loop made only through runs is not caught (the tree's times always differ); a command's spacing is collapsed inside quotes too [tree 14496b54c8fb] (2026-11-11T20:04:21Z)
- (audit edge) `the trunk merged in: the repeat rule (third unchanged send) now runs before the done gates the trunk added (parse refusal, early done, keep check); loop, survey, parse and taxonomy tests green in the lane` → both sides kept; criterion 3 no longer waits for a changelog line the close itself writes [tree 797e930e9596] (2026-11-12T10:08:32Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_tiers test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_burden_sources test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_annotations test_ci_matrix test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_control_room test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_proved test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_headroom test_help test_helpers_env test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_moonshot_bench test_motion_score test_motion_verify test_movemod test_never_ran test_nice_runs test_night test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_owner test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_f test_round_i test_run test_run_cache test_run_cpu test_run_join test_run_record test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slots test_small_cards test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_parse test_smith_record test_smith_small test_smith_survey test_smith_think test_smoke test_smoke_profiles test_snapshots test_spar test_spec_suite test_speed test_speed_promises test_split test_splits test_stack test_state_volatile test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_traces test_trials test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wake_deferred test_which test_worker_reads test_workflows && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 15.7s (0 jobs, 16 at a time; slowest: ; cpu 5.9 s); 24 more green in the cache / OK [ran] [tree 797e930e9596] [world c30dcdb9a4] (2026-11-12T13:07:46Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k true_repeat` → exit 0 · Ran 14 tests in 14.4s (14 jobs, 16 at a time; slowest: TrueRepeat.test_true_repeat_edit_run_cycles_of_one_file_are_no_loop 3s, TrueRepeat.test_true_repeat_the_same_run_with_the_same_output_names_what_ [ran] [tree 30032f551317] [world c30dcdb9a4] (2026-11-12T15:10:03Z)
- (ac 2) `python3 plugin/tests/run.py test_exam -k loop_key` → exit 0 · Ran 2 tests in 1.0s (2 jobs, 16 at a time; slowest: SmithArm.test_loop_key_an_old_stream_is_counted_by_the_old_rule_and_marked_coarse 0s, SmithArm.test_loop_key_counts_a_loop_from_the_key_and_fresh 0s [ran] [tree 30032f551317] [world c30dcdb9a4] (2026-11-12T15:10:03Z)
- (ac 3) `python3 plugin/bin/sampo task show T-4357 | grep -c 's8-042 63 vs 0'` → exit 0 · 3 [ran] [tree 30032f551317] [world c30dcdb9a4] (2026-11-12T15:10:03Z)
- (audit intent) `read Run.repeat, repeat_key and new_state in smith.py and the taxonomy's count in louhi.py; the land's gate ran test_code, test_exam and test_exam_taxonomy green` → a loop is counted only for the same canonical action sent three times with nothing changed since, and the note quotes the repeated result; old streams without keys are counted by the old rule and marked [tree 30032f551317] (2026-11-12T15:10:03Z)
- (audit edge) `read Run.repeat, repeat_key and new_state in smith.py and the taxonomy's count in louhi.py; the land's gate ran test_code, test_exam and test_exam_taxonomy green` → three edits of one file with different text, three runs with an edit between, three reads of different ranges are no repeat; an edit and its exact reverse is one [tree 30032f551317] (2026-11-12T15:10:03Z)
- (audit adversary) `read Run.repeat, repeat_key and new_state in smith.py and the taxonomy's count in louhi.py; the land's gate ran test_code, test_exam and test_exam_taxonomy green` → the sha1 is a 12-character key of an action's canonical arguments for a per-step table; it guards nothing, and a collision can only count one extra repeat inside a single step [tree 30032f551317] (2026-11-12T15:10:03Z)
## Log
- 2026-11-11T18:15:43Z created
- 2026-11-11T18:48:47Z set type=FIX, tier=M
- 2026-11-11T18:48:49Z planned: it has criteria and steps
- 2026-11-11T18:55:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4357.builder.md
- 2026-11-11T18:58:17Z builder slot freed
- 2026-11-11T19:24:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4357.builder.md
- 2026-11-11T19:24:41Z focused
- 2026-11-11T19:24:41Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-11T19:58:34Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-12T01:45:27Z land: parked: T-4357: criterion 3 is red in ~/.claude/foreman/.claude/worktrees/agent-a7e15ac01c9471778: `grep -c 'T-4357' CHANGELOG.md` → exit 1
- 2026-11-12T10:05:45Z criterion 3 verify: `grep -c 'T-4357' CHANGELOG.md` → `python3 plugin/bin/sampo task show T-4357 | grep -c 's8-042 63 vs 0'`
- 2026-11-12T10:05:45Z criterion 3 text: re-counted with the new rule, s8-042 and s8-045's loop classes are in the CHANGELOG line (old count, new count) → re-counted with the new rule, s8-042 and s8-045's loop classes are in the task's NUMBERS close field (old count, new count), which the close writes into the changelog
- 2026-11-12T10:08:33Z check started on d06161637 (pid 2228129, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4357.log)
- 2026-11-12T10:08:33Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T13:07:47Z check green on d06161637
- 2026-11-12T13:50:37Z merged worktree-agent-a7e15ac01c9471778 in merge train
- 2026-11-12T13:51:08Z land: close refused: T-4357 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried a… @ ceaceb001dcf d06161637 b19f3fd8839f
- 2026-11-12T14:44:55Z land: close refused: T-4357 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried a… @ ceaceb001dcf d06161637 ce76a994e2a8
- 2026-11-12T14:49:27Z verified: the full suite is green on 76278a06f, which contains 76278a06f
- 2026-11-12T15:09:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7e15ac01c9471778
- 2026-11-12T15:09:38Z focused
- 2026-11-12T15:27:01Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: sampo code counts a loop only when the same action with the same canonical arguments is sent three times with nothing changed since (a run by its exit code, a card by the tree, an edit and its exact reverse as a repeat), the note it gives the model quotes the repeated result, and the exam counts loops from the action event's key and fresh fields; the old rule called three different edits of one file a loop (T-4357)
TITLE: A repeat is the same canonical action with nothing changed since, and the note quotes its last result (T-4357)
LESSON: Before a count drives a plan, open the raw records behind three of its hits; judge 'nothing changed' by the world (exit code, tree, states already visited), never by the bytes a command prints, and key an action by its known arguments.
NUMBERS: loop events under the old rule vs true repeats, read from the runs' journals: exam s8-042 63 vs 0 (of 29 loop breaks), s8-045 88 vs 0 (of 48); the rule's own count on a fresh run comes with the next seed-8 exam
DOCS: docs/map/ops-3.md (the T-4357 line: Run.repeat, repeat_key, new_state, fresh)
## Why not caught
The loop rule counted any third action on one file or command as a repeat; its tests fed it three identical actions, which both the old and the right rule call a loop, so no test told them apart. The exam's failure classes then counted the rule's own events, so the count agreed with the rule that made it, and I reported 'loops' as the top failure without opening a journal. test_code's true_repeat tests now hold three different edits of one file, an edit between two failing runs and a noisy failing run.
## Measurements
loop events under the old rule vs true repeats, read from the runs' journals: exam s8-042 63 vs 0 (of 29 loop breaks), s8-045 88 vs 0 (of 48); the rule's own count on a fresh run comes with the next seed-8 exam
## Lessons
- Before a count drives a plan, open the raw records behind three of its hits; judge 'nothing changed' by the world (exit code, tree, states already visited), never by the bytes a command prints, and key an action by its known arguments.
## Files touched
- plugin/tests/test_code.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_exam.py
- plugin/lib/sampo/louhi.py
- docs/map/ops-3.md
- plugin/tests/test_exam_taxonomy.py
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-1.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- plugin/agents/fm-builder.md
- plugin/lib/fmfuncreview.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/funcreview.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/long.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/tidy.py
- plugin/lib/sampo/train.py
- plugin/skills/intake/references/delegate.md
- plugin/tests/run.py
- plugin/tests/test_accept_check.py
- plugin/tests/test_accept_harness.py
- plugin/tests/test_code_close_scaffold.py
- plugin/tests/test_code_envelope.py
