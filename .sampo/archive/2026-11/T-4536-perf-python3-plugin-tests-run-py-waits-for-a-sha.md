---
id: T-4536
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T00:13:53Z
updated: 2026-11-14T01:04:58Z
builder_model: haiku
base: 28ba534e77722cf9e793b3a87fb94e3ce689e5a9
base_tree: 5336bf3d0274bc0d266720f6a2bfe02c418ddeeb
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-13T07:09:31Z
plan0_scope: []
builder_returned: 2026-11-13T08:27:33Z
lane_stop: merged 2026-11-13T09:55:19Z
lane_verified: b874db70a807d934961494cfb12ac92949ee301d
group: test slot waits and deadlines
verified: strong
unproven: [docs, perf-typed]
---
# PERF: python3 plugin/tests/run.py waits for a shared CPU slot even for one small module:…
## Raw request
> PERF: python3 plugin/tests/run.py waits for a shared CPU slot even for one small module: on 2026-11-12 a 14 s module waited 786 s and builders' foreground runs timed out, so they fell back to python3 -m unittest or started duplicates. Give a small targeted run (few classes, short history) an express path that does not queue behind full suites (the two express slots exist: T-4247; check why they did not serve these), and print a 'waiting for a CPU slot, N s' line while it waits
## Interpretation
Reading 1 (chosen): the wait itself is the fault: a small run (a few classes) must not queue behind full suites, and time spent waiting for a slot must not count against the run's deadline. Reading 2 (ruled out): raise the slot count under the cap; it hides the queue and breaks the 50% CPU share this session was given. Reading 3 (ruled out): builders call unittest directly; that drops the history, cache and slot accounting the runner gives.
## Assumptions (confidence)
## Acceptance criteria
- [x] a small targeted run (at most a few classes) whose pool slots are all held takes an express slot or, after a short bounded wait, runs anyway, so it never queues for minutes behind full suites; and any run that waits for a slot prints one 'waiting for a CPU slot' line with the seconds waited so far — verify with `python3 plugin/tests/run.py test_slot_small_wait`
## Non-goals
No change to the number of pool slots or the CPU cap; full suites stay queued; no change to the load gate.
## Approach (options → choice → why)
1) use what exists: run.py's cpu_slot already takes small= and has the express slots x0 and x1 (T-4247); small runs take one, and when both are held run anyway after a bounded wait (about 20 s), printing one waiting line; a run's deadline starts when it gets its slot, with a separate cap on the wait. Likely outcome: small runs start within 20 s; fails if: many small runs at once oversubscribe the cap. 2) a priority queue over the flock files so small runs jump ahead. Likely outcome: fair order; fails if: suites starve, and it is more machinery to keep right. 3) more pool slots. Likely outcome: shorter queue for a while; fails if: the 50% CPU share is to hold, which it is. 4) do less: only print the waiting line and leave the queue. Likely outcome: builders see why they wait; fails if: the wait itself is the cost, which the 786 s and the exit 124 with zero tests show. Choice 1 (85%): local to cpu_slot, both failures were measured, and the express slots are already there.
## Risks and rollback
Risk: many small runs at once oversubscribe the cap; bounded by counting run-anyway starts and keeping the wait line. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_slot_small_wait.py on run.py's cpu_slot (it already takes small= and has EXPRESS slots x0, x1 from T-4247): read why a 14 s, 13-test module waited 786 s on 2026-11-12 (which path took the wait: the per-class slot, the suite slot, or a load wait before the run), fix that path for small runs with a bounded wait, add the waiting line; keep full suites queued as they are
## Resume here
## Docs impact
docs/map/ops-1.md (the T-4536 clause on the express slots and the wait line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_slot_small_wait` → ✗ exit 1 · Ran 6 tests in 7.0s (1 jobs, 8 at a time; slowest: SmallWait 1s; cpu 3.4 s) / FAILED (1 classes: test_slot_small_wait.SmallWait) [ran] [tree b26404464bf3] [world c30dcdb9a4] (2026-11-13T07:11:15Z)
- (step 1) `python3 plugin/tests/run.py test_slot_small_wait test_slots` → exit 0 · Ran 28 tests in 81.9s (3 jobs, 8 at a time; slowest: Slots 5s, SmallWait 3s, Idle 0s; cpu 4.3 s; waited 161 s for a slot) / OK [ran] [tree 4dadc1f5362a] [world c30dcdb9a4] (2026-11-13T07:12:53Z)
- (step 1) `python3 plugin/tests/run.py test_slot_small_wait test_slots` → exit 0 · Ran 28 tests in 44.3s (3 jobs, 8 at a time; slowest: Slots 5s, SmallWait 3s, Idle 0s; cpu 4.1 s; waited 81 s for a slot) / OK [ran] [tree e5a7c3429aee] [world c30dcdb9a4] (2026-11-13T07:14:10Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_anergy test_approve_reads test_audit test_audit_run test_autonomy_user test_backlog test_backtest test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_bisect_hunks test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_brainstorm_skill test_breaker test_budget test_builder test_builder_mark test_burden_sources test_bus test_callcards test_cards_at_prompt test_check_paths test_ci_annotations test_ci_matrix test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_fields_why test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_concerns_repeat test_conflict_history test_contract test_control_room test_core test_cost test_cost_forecast test_cpu test_cpu_cap_count test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_diverge test_design_gates test_design_lint test_design_sprint test_design_surfaces test_design_tokens test_design_works test_desk test_diagnosis test_diff_gates test_dirty_at_focus test_docexamples test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drift_fleet test_drill test_drive_plan_left test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_gap test_exam_kinds test_exam_limit test_exam_smith_findings test_exam_taxonomy test_exam_think test_execution test_exit_next test_export test_extras test_fast_equiv test_file_map_close test_find test_finish_proved test_finish_reuse test_finish_self_docs test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_flake_forecast test_flake_rates test_flow test_flywheel test_fmpy test_fmshot test_focus_lock test_followups test_foresight test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_state_key test_guard_try test_guard_verb test_handoff test_headroom test_help test_helpers_env test_hooks test_host_strain test_hotfn test_hunks test_id_blocks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_instruments test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_kalevala_fleet test_kalevala_live test_knowledge test_lake test_land_refused_active test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lane_twins test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds test_ledger_kinds_guard test_left_out test_lib_hostile test_lib_source_kill test_library test_live test_live_page test_long test_looks_gallery test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_marks test_mcp test_memory test_metacog test_migrate test_mint test_misses_why test_mission test_model_probe test_models test_models_systemone test_modmutate test_moons_scale test_moonshot test_moonshot_bench test_motion_score test_motion_verify test_movemod test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_notify_delivery test_nudges test_objections test_office test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panels test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_owner test_paused test_perf_bench test_perf_cost test_piped_gate_hint test_planhistory test_planning test_playbook_check test_playbook_draft test_playbook_evals test_playbook_machinery test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_private_terms test_profile_autonomy test_progress test_projects test_proof test_prove test_prove_lane test_prove_steer test_proxy test_question_answers test_queue_preview test_quiet test_race test_racemetrics test_rank test_raster test_readme test_readme_diagrams test_readme_figures test_reaper test_reasoning test_recall test_receipt_yield test_receipts test_recordings test_redefinitions test_regen test_regen_deferred test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_f test_round_i test_run test_run_cache test_run_cpu test_run_join test_run_record test_runner_lint test_runtime test_safety test_safety_gate test_sampo_design test_sandbox test_scaffold test_scene test_scene_verify test_scout test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_selfgate test_serve test_served_context test_session test_session_care test_session_files test_session_fixes test_settings test_settings_extras test_settings_power test_settings_room test_settings_safety test_settings_scopes test_settings_serve test_setup test_shade test_shape test_ship test_ship_next test_shot test_showpieces test_site test_site_build test_site_gallery test_site_hero test_site_landing test_site_sampo test_site_sections test_site_shell test_skillroute test_slot_small_wait test_slots test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_small test_smith_survey test_smith_think test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_suite test_speed test_speed_promises test_split test_splits test_stack test_state_volatile test_statusline_ui test_steer test_steer_compile test_steering test_steermeter test_stories test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_taste_more test_tidy test_todo test_tombstones test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_traces test_train_flaky test_trials test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_usage_burn test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_vetoes test_visibility test_wait_deadline test_wake_deferred test_which test_worker_reads test_workflows && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 4 tests in 12.1s (2 jobs, 8 at a time; slowest: LeftOut 0s, EnvClassified 0s; cpu 7.7 s); 20 more green in the cache / OK [ran] [tree 23c5a759769e] [world c30dcdb9a4] (2026-11-13T08:27:16Z)
- (audit intent) `read the diff of run.py's cpu_slot at tip 15612fa5e against the criterion and the brief` → a small run (at most two classes) waits at most 20 s for an express or pool slot and then runs with none; a run that waits 5 s says so once per process; large runs queue as before. The brief's second half (a run's deadline starts when it gets its slot) is not built and is captured as its own task [tree 5336bf3d0274] (2026-11-13T08:34:57Z)
- (audit edge) `read the path for a small run whose jobs are split per test (13 jobs, one class), for a slot granted at once, and for a run with slots switched off` → each job is bounded by the same 20 s, so the 786 s queue cannot recur; a slot at once prints nothing; with no slot folder the function returns before the new code [tree 5336bf3d0274] (2026-11-13T08:34:57Z)
- (audit adversary) `asked what many small runs at once do under the CPU cap, and whether the merge gate's small priority runs are affected` → after 20 s each runs without a slot, up to its own -j, so the pool can be oversubscribed for the length of a small run; the cgroup cap bounds the total and the slowdown is shared. A small priority run is bounded too. The builder ran test_slot_small_wait and test_slots (28 tests), the six repo-shape modules (459 tests) and the affected check (485 tests), each OK; the 786 s cause is read from the code, not reproduced [tree 5336bf3d0274] (2026-11-13T08:34:58Z)
- (ac 1) `python3 plugin/tests/run.py test_slot_small_wait` → exit 0 · Ran 0 tests in 1.3s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 6 more green in the cache / OK [ran] [tree be8b455ec512] [world c30dcdb9a4] (2026-11-14T01:04:34Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 15612fa5e)` → as recorded before the merge, after lane tip 15612fa5e [tree be8b455ec512] (2026-11-14T01:04:34Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 15612fa5e)` → as recorded before the merge, after lane tip 15612fa5e [tree be8b455ec512] (2026-11-14T01:04:34Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 15612fa5e)` → as recorded before the merge, after lane tip 15612fa5e [tree be8b455ec512] (2026-11-14T01:04:34Z)
## Log
- 2026-11-13T00:13:53Z created
- 2026-11-13T00:14:05Z planned: it has criteria and steps
- 2026-11-13T00:14:06Z set status=planned
- 2026-11-13T00:17:49Z wider cause seen 2026-11-12: a run's deadline counts the time it waits for a slot, so runs end 'at their deadline' with classes never started (T-4493's hold check: two classes not run after 52 min; a builder's evidence run: exit 124 after 527 s waiting, zero tests run). With 8 slots under the cap and a lane check, the post-merge verify, the ship gate and builder slices all drawing on them, every run starves the others. Part of this task: time spent waiting for a slot does not count against a class's or a run's deadline (the wait itself bounded and said), so a starved run is slow, not red
- 2026-11-13T00:17:50Z set tier=M
- 2026-11-13T07:09:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4536.builder.md
- 2026-11-13T07:09:31Z focused
- 2026-11-13T07:09:31Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-13T08:27:34Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-13T09:55:19Z merged worktree-agent-a4c4cb51652a88cea in merge train
- 2026-11-13T10:02:13Z verified: the full suite is green on b874db70a, which contains b874db70a
- 2026-11-14T01:04:46Z done
- 2026-11-14T01:04:50Z committed 75e3e9aac (1 file)
- 2026-11-14T01:04:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4c4cb51652a88cea
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4247 [PERFORMANCE M, done, 3 steps] A small test run never waits behind a gate: one or two test classes take an express slot at once — lesson: A throttle that defers t…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4267 [PERFORMANCE M, done, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once — lesson: A shortcut around a cache m…
- decision 2026-11-13: T-4491 (two lane checks at once by default) is held out of the trains: on 2026-11-12 two concurrent checks under the 8-core cap each ran past their …
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: Small test runs wait at most 20 s for a CPU slot and then run, and a run that waits says so once (T-4536).
TITLE: PERF: a small run waits at most 20 s for a CPU slot, then runs (T-4536)
LESSON: A bounded helper that falls back to a pool must bound every waiter, not just the first one: per-job waits under -j multiply a single queue.
NUMBERS: none: the 786 s incident could not be reproduced here, and no before/after timing was measured.
DOCS: docs/map/ops-1.md (the T-4536 clause on the express slots and the wait line)
## Measurements
none: the 786 s incident could not be reproduced here, and no before/after timing was measured.
## Lessons
- A bounded helper that falls back to a pool must bound every waiter, not just the first one: per-job waits under -j multiply a single queue.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_slot_small_wait.py on run.py's cpu_slot (it already takes small=…
## Files touched
- plugin/tests/test_slot_small_wait.py
- plugin/tests/run.py
- docs/map/ops-1.md
