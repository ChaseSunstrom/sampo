---
id: T-4997
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/armpick.py, plugin/lib/sampo/gatemap.py, plugin/tests/test_armpick.py, plugin/tests/test_gatemap.py, plugin/lib/fmworksarm.py, plugin/lib/sampo/worksarm.py, plugin/tests/test_worksarm.py, MASTER.md, docs/map/files-lib-4.md]
depends_on: []
source: user
created: 2026-11-18T19:50:56Z
updated: 2026-11-27T11:42:54Z
builder_model: haiku
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T21:00:03Z
plan0_scope: []
reviewed_tip: 42a4b0c665d5a792904d8aba72a77a4f54d4ab71
accepted_at: 1795777503.2
lane_stop_tip: 7e4baebeaaef5649585dbcd469b549fa7ffac407
recoveries: [merge_conflict@2026-11-21T21:12:53Z]
plan_verify: [python3 -m pytest plugin/tests/test_armpick.py -q, python3 -m pytest plugin/tests/test_gatemap.py -q]
base: bd3965c654fcc8f7cb51ae8423b1549b457a1a07
base_tree: 5ff109b4c1cc5269add61679e93982a4c45d6db4
ptier: normal
ptier_why: claimed M; 5 files; 535 changed lines; no linked test for plugin/lib/fmworksarm.py, plugin/lib/sampo/worksarm.py
verified: strong
builder_returned: 2026-11-27T10:59:34Z
review_tree: 397dd3a56f55
deferred_to: T-7318
deferred_tree: 397dd3a56f55
accepted_tip: 42a4b0c665d5a792904d8aba72a77a4f54d4ab71
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T11:42:50Z
---
# Local arm gate: a local writer joins a work type only when its gate-pass and pick rates clear the strongest writer's by the bar (slice of T-3112)
## Raw request
> Local arm gate: a local writer joins a work type only when its gate-pass and pick rates clear the strongest writer's by the bar (slice of T-3112)
## Interpretation
Reading 1 (chosen): a new worksarm module, pure and testable: from per-type, per-writer records of gate-pass rate and pick rate it decides whether a local writer may write a type, by the strongest writer rate plus a bar derived from the user picks, and records each decision. Reading 2 (ruled out): wiring into the night job now, because the writer loop store (T-3110) is not built yet.
## Assumptions (confidence)
## Acceptance criteria
- [x] a pure decision over per-type writer stats, recorded, with the bar set from picks — verify with `python3 plugin/tests/run.py test_worksarm`
## Non-goals
## Approach (options → choice → why)
1) use what exists: reuse the lift-vs-original comparison pattern in smallcards.py; likely outcome: a small tested decision function. 2) do less: a fixed threshold; fails if: the bar cannot follow the picks. 3) learn the bar online: fails if: no picks data exists yet. Choice 1 (85%): pure function over stats first.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, docs/map/files-lib-4.md, docs/map/ops-5.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_worksarm.py
2. [x] plugin/lib/sampo/worksarm.py: stats, bar, decide, record
## Resume here
## Docs impact
MASTER.md (fmworksarm bullet), docs/map/files-lib-4.md (fmworksarm line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_worksarm` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 16.7s (1 jobs, 8 at a time; slowest: loader._FailedTest 0s; cpu 4.9 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree e2c34b02f247] [world c30dcdb9a4] (2026-11-18T21:02:58Z)
- (step 1) `python3 plugin/tests/run.py test_worksarm` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 8.8s (1 jobs, 8 at a time; slowest: loader._FailedTest 0s; cpu 2.0 s) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree e2c34b02f247] [world c30dcdb9a4] [rewound] (2026-11-18T21:03:11Z)
- (ac 1) `python3 plugin/tests/run.py test_worksarm` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree faa1fbe80e08] [world c30dcdb9a4] (2026-11-18T21:09:09Z)
- (step 2) `python3 plugin/tests/run.py test_worksarm` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree faa1fbe80e08] [world c30dcdb9a4] [rewound] (2026-11-18T21:09:09Z)
- (step 2) `python3 plugin/tests/run.py test_worksarm` → exit 0 · Ran 20 tests in 8.7s (1 jobs, 8 at a time; slowest: Decide 0s; cpu 4.6 s); 13 more green in the cache / OK [ran] [tree 8d778a4732fb] [world c30dcdb9a4] [rewound] (2026-11-18T21:17:05Z)
- (ac 1) `python3 plugin/tests/run.py test_worksarm` → exit 0 · Ran 10 tests in 5.2s (1 jobs, 8 at a time; slowest: Record 0s; cpu 4.0 s); 23 more green in the cache / OK [ran] [tree 8d778a4732fb] [world c30dcdb9a4] (2026-11-18T21:42:13Z)
- (step 1) `python3 plugin/tests/run.py test_worksarm` → exit 0 · Ran 3 tests in 30.2s (1 jobs, 8 at a time; slowest: Bar 0s; cpu 5.1 s; waited 20 s of 30 s wall for a slot (67%), 20 s summed over jobs); 40 more green in the cache / OK [ran] [tree 66bf33c24dbf] [world c30dcdb9a4] [rewound] (2026-11-18T21:46:28Z)
- (audit intent) `Read diff and worksarm.py against request; traced tests by hand` → Pure decision, bar from picks and decisions.jsonl present; review gaps (rival fail-open, huge count, window, gate sample size) fixed in a83686531 with tests [tree 5594a56bf914] (2026-11-18T21:46:58Z)
- (audit adversary) `Tried bools, negatives, strings, huge ints, long names, collisions, corrupt rival, lock and torn-tail paths` → Fail-open on bad rival and OverflowError found and fixed (bounded _count, per-entry _decide, rival unreadable blocks join); locking and torn rows sound [tree 5594a56bf914] (2026-11-18T21:46:59Z)
- (audit edge) `Empty, missing, torn files, concurrent runs, caps, timestamps` → MAX_ROWS window defect fixed by streaming whole file; caps tested; file growth unbounded, known [tree 5594a56bf914] (2026-11-18T21:46:59Z)
- (audit operator) `Compared MASTER.md and files-lib-4 map with code and siblings` → ok: consistent, no hook or schedule, no always-on cost [tree 5594a56bf914] (2026-11-18T21:46:59Z)
- (audit maintainer) `Compared shim with fmcardmine; traced tests for what removal would catch` → Missing cap, rounding and rival-branch tests added; fail-open test inverted [tree 5594a56bf914] (2026-11-18T21:46:59Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff and the full worksarm.py in the worktree against the request and criterion. Traced each of the 38 tests by hand against the cod` → changes needed. The pure decision, the bar from picks and the recorded decisions.jsonl are all present, and the test traces are consistent with the code. Gaps: the gate half has no sample-size guard (made=1 can join), and a corrupt rival is skipped rather than blocking, which is the 'bad stat must n [tree f2af5b7d62d1] (2026-11-19T16:53:38Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Tried bools, negatives, strings, floats, huge ints, long names, name collisions after truncation, a corrupt strongest rival, and the lock` → changes needed. Bools, negatives, strings and the 'local' flag fail closed correctly. Found a fail-open on a bad or incomplete rival, an OverflowError on a huge count that aborts the whole run, and a 4-decimal rounded bar that understates the threshold. Locking and torn rows are handled soundly: app [tree f2af5b7d62d1] (2026-11-19T16:53:38Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Checked empty stats, a missing file, a torn tail, concurrent runs, state_dir() versus the cwd, the 500-type and 64-writer caps, MAX_ROWS=2000 a` → changes needed. Empty, missing and torn files, the cwd and the UTC clock are all fine. The 2000-row read window against churning rows (a known soft spot) is a real defect: members() drops a joined writer and run() re-books the same row. With more than 2000 pairs it books almost everything every run. [tree f2af5b7d62d1] (2026-11-19T16:53:38Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Compared the MASTER.md bullet (line 259) and the docs/map/files-lib-4.md line 21 with the code and with sibling entries such as fmcardmine.` → ok. MASTER.md and files-lib-4 are consistent with the code: the 1.64 value, MIN_PICKS 5, the 500/64 caps, the idempotent booking and the deferred slices T-3110 and the night job. No hook, schedule or install is added, so no always-on cost: it runs only when run() is called. Pre-audit: MASTER.md need [tree f2af5b7d62d1] (2026-11-19T16:53:38Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared fmworksarm.py byte for byte with fmcardmine.py. Traced each test against the code for what it would catch if the behaviour were` → changes needed. The shim matches its siblings and there is no duplicated helper or dead code. Tests assert behaviour. The caps and cut count, the MAX_ROWS window, the 'no rival with picks' branch and the rounding are not tested, and test_an_unreadable_rival_is_skipped_not_trusted locks in the fail-o [tree f2af5b7d62d1] (2026-11-19T16:53:38Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_hubs test_affected_rules test_affected_subprocess test_affected_symbols test_agents test_ahead test_ambient test_anergy test_approve_reads test_audit test_audit_run test_auto_evidence test_autonomy_user test_away test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breakage_probe test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_burden_sources test_bus test_callcards test_cardauthor test_cardmine test_cards_at_prompt test_cargo_disk test_cargo_lanes test_check_log test_check_paths test_check_progress test_ci_annotations test_ci_shards test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_compact test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_control_room test_core test_cost test_cost_forecast test_cost_sources test_cpu test_cpu_cap_count test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_evidence_background test_evidence_quality test_evidence_tail test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fits test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_helpers_env test_home_slug test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_install test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stale_lock test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_leftover_procs test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macos_portable test_macros test_mandate test_map test_map_room test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_motion_score test_motion_verify test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outline_grep test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_clock test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_profile_autonomy test_progress test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_recover test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_bounded_closes test_run_cache test_run_cpu test_run_join test_run_lend test_run_orphan test_run_record test_run_small_slot test_run_wait_wall test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sampo_spelling test_sandbox test_scaffold test_scene test_scene_verify test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slot_own_share test_slot_priority test_slot_small_wait test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_keep_split test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_think test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_state_volatile test_statusline_ui test_steer test_steer_compile test_steer_two_questions test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_task_reads test_task_show_full test_task_verbs_in_lane test_taste test_taste_ledger test_taste_more test_tidy test_tmp_shared_runs test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_first_failure test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_veto_judged test_vetoes test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads test_workflow_lint test_worksarm && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 11.5s (0 jobs, 4 at a time; slowest: ; cpu 7.7 s); 25 more green in the cache / OK [ran] [tree f2af5b7d62d1] [world c30dcdb9a4] (2026-11-20T03:12:55Z)
- (step 1) `python3 plugin/tests/run.py test_worksarm` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 43 more green in the cache / OK [ran] [tree da800f9e0c13] [world c30dcdb9a4] (2026-11-27T10:53:50Z)
- (step 2) `python3 plugin/tests/run.py test_worksarm` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 43 more green in the cache / OK [ran] [tree da800f9e0c13] [world c30dcdb9a4] (2026-11-27T10:53:56Z)
- (ac 1) `python3 plugin/tests/run.py test_worksarm` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 16 at a time; slowest: ; cpu 2.3 s); 43 more green in the cache / OK [ran] [tree da800f9e0c13] [world c30dcdb9a4] (2026-11-27T10:53:59Z)
- (audit intent) `Read worksarm.py and test_worksarm.py against the request and criterion; traced decide, bar, run, members` → Pure decision over per-type writer stats; bar = Z x worst-case SE of the two pick samples; no picks means no join; decisions recorded once under c.lock. Matches the criterion [tree da800f9e0c13] (2026-11-27T10:57:16Z)
- (audit adversary) `Read the code for bools, negatives, strings, huge counts, corrupt rival, torn record tail, lock busy; ran test_worksarm (43 green)` → Fail-closed on every bad input checked; no fail-open path found in decide, _strongest or run [tree da800f9e0c13] (2026-11-27T10:57:17Z)
- (audit edge) `Empty, missing and torn stats/record files; size caps; rounding; the decisions file is read whole on each run` → Sound. Known: decisions.jsonl grows without bound (one row per changed decision); capture as a follow-up [tree da800f9e0c13] (2026-11-27T10:57:17Z)
- (ac 1) `python3 plugin/tests/run.py test_worksarm` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T10:53:59Z [ran] [tree da800f9e0c13] [world c30dcdb9a4] (2026-11-27T10:58:09Z)
- (audit edge) `intent, adversary and edge self-audits on worksarm.py and its tests (43 green); no fail-open path found` → decisions.jsonl grows without bound (known, follow-up) [tree da800f9e0c13] (2026-11-27T10:58:09Z)
- (audit edge) `intent, adversary and edge self-audits on worksarm.py and its tests (43 green); no fail-open path found` → decisions.jsonl grows without bound (known, follow-up) [tree da800f9e0c13] (2026-11-27T10:58:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3c9a67d5a3b0] (2026-11-27T11:01:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 397dd3a56f55] (2026-11-27T11:05:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 397dd3a56f55] (2026-11-27T11:05:00Z)
- (audit intent) `fm audit run (findings deferred to T-7318)` → ok [tree 397dd3a56f55] (2026-11-27T11:05:00Z)
## Log
- 2026-11-18T19:50:56Z created
- 2026-11-18T19:51:05Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_worksarm`
- 2026-11-18T19:51:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4997.builder.md
- 2026-11-18T21:00:03Z focused
- 2026-11-18T21:00:03Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T21:42:26Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:53:39Z check started on 7e4baebea (pid 1036769, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4997.log)
- 2026-11-19T16:53:39Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T22:20:29Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T03:12:55Z check green on 7e4baebea
- 2026-11-21T00:52:52Z land: parked: conflicts with an earlier lane in the train: MASTER.md
- 2026-11-21T21:12:53Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_74025eec-7af-8 removed, work kept on worktree-wf_74025eec-7af-8 — recovery 1 of 2: merge conflict
- 2026-11-27T10:52:22Z planning pass: scope plugin/lib/sampo/armpick.py, plugin/lib/sampo/gatemap.py, plugin/tests/test_armpick.py, plugin/tests/test_gatemap.py
- 2026-11-27T10:52:24Z lane: ~/.claude/foreman.lanes/T-4997 on foreman/T-4997
- 2026-11-27T10:52:25Z focused
- 2026-11-27T10:52:34Z rewind: the working files (tree cb25340c6f1d) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-27T10:52:38Z focused
- 2026-11-27T10:57:33Z set scope=['plugin/lib/sampo/armpick.py', 'plugin/lib/sampo/gatemap.py', 'plugin/tests/test_armpick.py', 'plugin/tests/test_gatemap.py', 'plugin/lib/fmworksarm.py', 'plugin/lib/sampo/worksarm.py', 'plugin/tests/test_worksarm.py', 'MASTER.md', 'docs/map/files-lib-4.md']
- 2026-11-27T10:57:34Z scope: the brief's own files (worksarm.py, test_worksarm.py, the fmworksarm shim) and the two map entries (MASTER.md, files-lib-4.md) named in the brief's Files the base lacks and the file-map rule; the restored work came from 7e4baebea
- 2026-11-27T10:58:55Z affected tests waived: the affected set (117 of 737 files, 33%) is too big for a close; the lane's merge goes through the train's full gate before it lands, and the repo-shape modules and test_worksarm (43 green) ran here
- 2026-11-27T10:59:09Z done
- 2026-11-27T10:59:16Z committed 160ddfb28 (1 file)
- 2026-11-27T10:59:34Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T11:42:50Z merged foreman/T-4997 in merge train
- 2026-11-27T11:42:54Z lane removed: ~/.claude/foreman.lanes/T-4997
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3112 [FEATURE M, planned, 3 steps] Design works part 4: fill to 3,000 kept across 10+ types over nights; local models learn SVG techniques as cards and join when their…
- T-5006 [FEATURE M, planned, 3 steps] Yardstick core: per-kind pass and the local-vs-Claude gap from bench rows (slice of T-4314)
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-06: T-3082 closes with the drive's Stop hook not running Kalevala rounds; night runs them. Wiring the drive (and handing gen-1 seeds to sessions) is T-3…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: A local writer joins a work type only when its gate-pass and pick rates each lead the strongest other writer's by a bar set from the user picks, and every decision is recorded once (T-4997)
TITLE: Local arm gate: local writers join a type only on a pick-set bar (T-4997)
LESSON: Set a promotion bar from the sample size behind the rates, not a fixed number, so a lead inside the noise of few picks never promotes and the bar loosens as evidence grows.
NUMBERS: none: a new pure module with no prior measure
DOCS: MASTER.md (fmworksarm bullet), docs/map/files-lib-4.md (fmworksarm line)
## Preflight
Changed in scope since this was planned (2026-11-18): plugin/lib/sampo/armpick.py, plugin/lib/sampo/gatemap.py, plugin/tests/test_armpick.py; re-ground the plan against them before editing
## Measurements
none: a new pure module with no prior measure
## Lessons
- Set a promotion bar from the sample size behind the rates, not a fixed number, so a lead inside the noise of few picks never promotes and the bar loosens as evidence grows.
## Files touched
- plugin/lib/fmworksarm.py
- plugin/lib/sampo/worksarm.py
- plugin/tests/test_worksarm.py
- MASTER.md
- docs/map/files-lib-4.md
