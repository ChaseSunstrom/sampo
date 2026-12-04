---
id: T-5077
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-19T05:25:46Z
updated: 2026-11-22T06:05:39Z
builder_model: haiku
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 68
predict_attempts: 1
plan0_at: 2026-11-19T05:26:16Z
plan0_scope: []
builder_returned: 2026-11-19T06:05:46Z
lane_stop: merged 2026-11-19T12:23:29Z
lane_verified: cd43d218dd9df3c8593f36f3c51db05cce670397
verified: strong
unproven: [docs]
---
# The guard holds a commit to trunk while a merge train's gate runs, naming the train and how long its gate has run
## Raw request
> The guard holds a commit to trunk while a merge train's gate runs, naming the train and how long its gate has run
## Interpretation
Reading 1 (taken): on 2026-11-18 a subagent committed 'Review fixes (T-4670)' onto foreman/build at 15:40 and train 4's 3 h 13 min gate over 38 lanes was thrown away (trunk moved). The guard refuses trunk-moving git commands in the main checkout while a live train holds its lock, the train's own merge exempt. Reading 2 (ruled out): let the train rebase onto the new trunk; its gate still has to rerun.
## Assumptions (confidence)
## Acceptance criteria
- [x] git commit, merge, cherry-pick, rebase or reset onto trunk in the main checkout is refused while the train lock is held by a live train, with the train's own land exempt and lane worktrees untouched — verify with `python3 plugin/tests/run.py test_guard test_lane_train`
## Non-goals
## Approach (options → choice → why)
1) Guard rule on Bash git commands that move HEAD of the trunk branch in the main checkout (commit, merge, cherry-pick, rebase, reset, pull, am) while the train lock's pid is alive; exempt the train process tree by its env mark; likely outcome: no voided gates; fails if: a train's lock is stale with a reused pid (check the pid's start time).
2) Use what exists: the train lock file and its holder record already exist (sampo lane train takes it); the guard's git-command parser already classifies commits; likely outcome: a small rule; fails if: commits through sampo task finish --commit bypass Bash (then cli's commit path checks the lock too).
3) Do less: a PreToolUse note warning instead of a refusal; likely outcome: agents read it; fails if: a subagent ignores notes (as on 2026-11-18).
Choice: 1 with 2 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing guard tests: a commit on trunk with a live train lock is refused; a dead lock, a lane worktree, the train's own process and a read-only git command pass
2. [x] the guard reads the train lock (pid alive, its start time) and refuses trunk-moving git commands in the main checkout, naming the train and its gate time
3. [x] docs: the refusal and how to wait for the train
## Resume here
<!-- auto -->
- 2026-11-19T05:29:43Z step 1/3: failing guard tests: a commit on trunk with a live train lock is refused; a dead lock, a lane worktree, the train's own process and a read-only git command pass
- git: worktree-agent-aa7c367d8a863df31; 1 uncommitted: plugin/tests/test_guard.py
- touched since last checkpoint: plugin/tests/test_guard.py
## Docs impact
docs/map/ops-2.md (the guard holds trunk while a train runs)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k TrainHold` → exit 0 · Ran 6 tests in 1.3s (1 jobs, 8 at a time; slowest: TrainHold 0s; cpu 1.0 s) / OK [ran] [tree 5e30f155b993] [world c30dcdb9a4] (2026-11-19T05:34:33Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k TrainHold` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 8 at a time; slowest: TrainHold 1s; cpu 1.5 s) / OK [ran] [tree 5e30f155b993] [world c30dcdb9a4] (2026-11-19T05:34:36Z)
- (ac 1) `python3 plugin/tests/run.py test_guard test_lane_train` → exit 0 · Ran 73 tests in 520.5s (36 jobs, 8 at a time; slowest: SameAsFm 15s, Hook 3s, GuardMine 1s; cpu 39.2 s; waited 501 s of 521 s wall for a slot (96%), 3006 s summed over jobs; left free slots to others: a priority run 2 s of 521 s wall); 675 more green in the cache / OK [ran] [tree 84385c35c791] [world c30dcdb9a4] (2026-11-19T05:51:40Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 354 tests in 777.6s (227 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 34s, Reads.test_read_cases 27s, Passthrough.test_watched_covers_every_file_the_hook_loads 23s; cpu 395.3 s; waited 758 s of 778 s wall for a slot (97%), 4758 s summed over jobs; left free slots to others: a priority run 20 s, fair share 13 s of 778 s wall); 240 more green in the cache; joined 9 (39 tests green in a run beside this one) / OK [ran] [tree 84385c35c791] [world c30dcdb9a4] (2026-11-19T06:04:48Z)
- (audit intent) `fm-reviewer pass against the three criteria` → met: refused while a live train holds, the train's own process tree exempt (train_hold skips its ancestry), lane worktrees untouched [tree 9d1a8abe5752] (2026-11-19T06:24:27Z)
- (audit adversary) `fm-reviewer: other ways to void the gate` → fixed: checkout/switch/branch -f -M/update-ref now refused (train.moved reads HEAD too); git commit -m --abort no longer passes as an undo [tree 9d1a8abe5752] (2026-11-19T06:24:27Z)
- (audit edge) `fm-reviewer: path forms, chained -C, damaged record` → fixed: file forms pass and are named in the refusal; a second -C is read from the first; a record with lanes 5 or held inf still refuses, without the detail [tree 9d1a8abe5752] (2026-11-19T06:24:27Z)
- (audit operator) `fm-reviewer: the refusal's way out` → names pid, lane count and run time; wait, or work in a lane worktree; no grant lifts it [tree 9d1a8abe5752] (2026-11-19T06:24:27Z)
- (audit maintainer) `fm-reviewer` → test_guard, test_lane_train, test_guard_evasions, test_fast_equiv: 800 tests OK after the fixes [tree 9d1a8abe5752] (2026-11-19T06:24:27Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_batch test_accept_check test_accept_harness test_accept_restart test_accept_shape test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ahead test_ambient test_approve_reads test_audit test_audit_run test_auto_evidence test_autonomy_user test_away test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_under test_big_plan test_big_run test_big_tiers test_big_turn test_blocked_review test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_brief_cited_files test_brief_refusal_whole test_budget test_builder test_builder_mark test_builder_wide_check test_bus test_cargo_disk test_cargo_lanes test_check_paths test_check_progress test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_affected_narrow test_close_fields_tail test_close_fields_why test_close_gates test_close_one_view test_close_own_change test_close_reuse_row test_close_step_times test_cockpit test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_hold test_concerns_order test_concerns_repeat test_conflict_history test_context_tax test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_discovered_fold test_disk_pressure test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_during_train test_drive_job_table test_drive_plan_left test_drive_queued_finish test_drive_side test_drive_wait test_drive_wait_queue test_drive_wait_requeue test_economics test_ecosystem test_edit_cards test_editverdict test_evidence_background test_evidence_quality test_evidence_tail test_evolve test_exam test_execution test_export test_fast_equiv test_find test_finish_cheap_first test_finish_proved test_finish_refusal_round test_finish_reuse test_finished_lanes_batch test_firewall test_first_note test_firstrun test_firstrun_shell test_fits test_fixes test_flywheel test_fmpy test_focus_keeps_base test_focus_lock test_followups test_foresight test_foresight_drop_field test_friction test_funcreview test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_git test_guard_hardening test_guard_interp_leftovers test_guard_latency test_guard_mine test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_guard_writer_index test_hand_close_covered test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_incident test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_empty_lane test_land_merged test_land_refused_active test_land_ship test_landed_view_siblings test_lane_accept_audit test_lane_behaviour_lock test_lane_bytecode test_lane_cargo_target test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_leftover_procs test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_map_room test_mcp test_memory test_metacog test_migrate test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_nice_runs test_night test_nongoal_carry test_not_verified test_notify_delivery test_nudges test_objections test_onwrite test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outline_first test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_pass5 test_pause_both test_pause_owner test_paused test_perf_bench test_perf_cost test_perf_measure_first test_perf_scenario_step test_piped_gate_hint test_plan_field_fallback test_plan_gate_reads test_plan_multiline_verify test_planhistory test_planning test_playbook_draft test_playbook_machinery test_playbook_route test_playbook_use test_pm_cover_once test_portability test_pr_train test_private_terms test_profile test_projects test_prompt_lock test_proof test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_queue_preview test_quiet test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_recover test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_replay test_repro test_request test_resilience test_reviewer_findings test_rewind test_risk test_risk_collisions test_robustness test_roles test_round_f test_round_g test_round_i test_rules_headroom test_run test_run_cache test_runtime test_safety test_safety_gate test_sampo_spelling test_scaffold test_scope_own_change test_scout test_scratch_root test_second test_secrets test_self_aware test_self_match_wait test_selfcheck test_serve test_served_context test_session_care test_session_fixes test_settings test_settings_extras test_settings_power test_settings_scopes test_setup test_ship test_ship_next test_ship_refusal_names test_ship_waits_for_ship test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_focus_refusal test_smith_keep_flaky test_smith_keep_passing test_smith_keep_split test_smith_lib test_smith_look test_smith_parse test_smith_record test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_time_restore test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_smoke test_smoke_profiles test_snapshots test_spar test_spec_docs_inline test_speed test_speed_promises test_split test_splits test_stack test_stale test_stale_git_lock test_statusline_ui test_steer test_steer_two_questions test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_task_show_full test_task_verbs_in_lane test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_train test_train_base_recheck test_train_beside_focus test_train_cut_gate test_train_flaky test_train_flaky_narrow test_train_machine_first test_train_ship_order test_train_trunk_moved test_train_worktree_gone test_trials test_triggers test_trust test_turn_began test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_urge_is_no_task test_usage_age test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_veto_judged test_visibility test_wait_deadline test_wake_deferred test_wants_hardening test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_rename_scan.RenameScan.test_old_repo_address_counts / run.py: stopped at its deadline [ran] [tree 9d1a8abe5752] [world c30dcdb9a4] (2026-11-19T12:08:41Z)
- `python3 plugin/tests/run.py test_guard -k TrainHold` → ✗ exit 1 · Ran 8 tests in 5.4s (1 jobs, 4 at a time; slowest: TrainHold 0s; cpu 3.9 s) / FAILED (1 classes: test_guard.TrainHold) (start tree + this task's tests) [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:10:57Z)
- `python3 plugin/tests/run.py test_guard -k TrainHold` → exit 0 · Ran 8 tests in 2.3s (1 jobs, 4 at a time; slowest: TrainHold 0s; cpu 1.0 s) / OK [ran] [tree 42a7d98b26f3] [world c30dcdb9a4] (2026-11-19T18:10:57Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm headroom, measure, wired · ✗ exit 1 · Ran 25 tests in 14.3s (13 jobs, 4 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 5s, RenameAliases.test_completion_and_help_teach_the_sampo_names 0s, RenameAliases.test_sampo_prints_its_own_name_not_fm 0s; cpu 12.7 s; waited 7 s of 14 s wall for a slot (49%), 11 s summed over jobs) / OK [ran] [tree 9d1a8abe5752] [world c30dcdb9a4] (2026-11-21T17:57:03Z)
- (ac 1) `python3 plugin/tests/run.py test_guard test_lane_train` → exit 0 · Ran 487 tests in 68.1s (177 jobs, 16 at a time; slowest: Train 42s, ScriptReadSpeed 36s, Mutation 26s; cpu 376.1 s; waited 38 s of 68 s wall for a slot (56%), 39 s summed over jobs); 330 more green in the cache / OK [ran] [tree 04f715247832] [world c30dcdb9a4] (2026-11-22T02:14:39Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 04f715247832] [world c30dcdb9a4] (2026-11-22T02:14:39Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 25007117b)` → as recorded before the merge, after lane tip 25007117b [tree 04f715247832] (2026-11-22T02:14:39Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 25007117b)` → as recorded before the merge, after lane tip 25007117b [tree 04f715247832] (2026-11-22T02:14:39Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 25007117b)` → as recorded before the merge, after lane tip 25007117b [tree 04f715247832] (2026-11-22T02:14:39Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 25007117b)` → as recorded before the merge, after lane tip 25007117b [tree 04f715247832] (2026-11-22T02:14:39Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 25007117b)` → as recorded before the merge, after lane tip 25007117b [tree 04f715247832] (2026-11-22T02:14:39Z)
## Log
- 2026-11-19T05:25:46Z created
- 2026-11-19T05:25:54Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_guard test_lane_train`
- 2026-11-19T05:25:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5077.builder.md
- 2026-11-19T05:26:16Z focused
- 2026-11-19T05:26:16Z predicted from its closes: 68 min, 1 attempt(s)
- 2026-11-19T06:05:46Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T06:24:28Z check started on 25007117b (pid 207155, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5077.log)
- 2026-11-19T06:27:12Z repo-shape modules green on 25007117b: the check runs the rest without the classes
- 2026-11-19T06:27:12Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T08:22:25Z batch check of 5 lanes was red on 25007117b: each lane is checked alone in turn
- 2026-11-19T12:08:42Z check started on 25007117b (pid 4001344, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5077.log)
- 2026-11-19T12:08:42Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T12:23:29Z merged worktree-agent-aa7c367d8a863df31 in merge train
- 2026-11-19T14:37:38Z land --merged: left active: a running train holds trunk: the close waits for it, and the next land retries it; its lane is kept
- 2026-11-19T16:29:19Z verified: the full suite is green on 787233b4a, which contains cd43d218d
- 2026-11-19T17:39:46Z land: close refused: T-5077 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5077 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5077 --run "<test cmd>", both times), or say why there is none (sampo task set T-5077 --section "Regression test" --text "none: <why>"); its lane … @ 361612fcc58b 25007117b 74b9c0b6ba61
- 2026-11-19T17:41:04Z land --merged: left active: T-5077 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5077 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5077 --run "<test cmd>", both times), or say w…
- 2026-11-20T19:57:16Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✓ fm doctor → exit 0 · WARN core integrity protected core differs from the last commit: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py — commit it through a task, or git checkout it back / fm doctor: OK (67 pass, 19 warn, 0 fail) (32.7 s)…
- 2026-11-20T20:19:53Z land: close refused: T-5077 not finished, nothing ran: 1 thing missing; T-5077: the newest full sampo check on this tree failed (python3 plugin/tests/run.py: test_run.EnvClassified.test_every_env_name_sampo_reads_is_an_operator_switch_or_a_named_harness_name): fix it and run sampo check again before closing; its lane is kept @ 7f6b7fdc8b59 25007117b 4b96c957ba4d
- 2026-11-21T17:57:03Z its lane's check is red: no failing class recorded (tip 25007117b; no retry until the tip moves)
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:14:47Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:14:53Z done
- 2026-11-22T02:14:59Z committed 1bf0703d1 (1 file)
- 2026-11-22T06:05:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa7c367d8a863df31
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4540 [FIX M, done, 2 steps] FIX: a train that passed its gate is thrown away whole when trunk moved meanwhile… — lesson: A lock that guards one writer is not a guard i…
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-4007 [FIX M, done, 3 steps] FIX!: a merge train's work is thrown away when the main checkout is dirty at its… — lesson: A step that writes a file must hand it to the s…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: The guard refuses a git command that moves trunk or takes HEAD off it (commit, merge, cherry-pick, rebase, reset, pull, am, revert, a branch checkout or switch, a forced branch move, update-ref) in the main checkout while a live merge train holds it, naming the train and how long it has run, so a stray commit no longer voids hours of gate time (T-5077)
TITLE: Guard holds trunk while a merge train runs (T-5077)
LESSON: A lock that protects a run must be enforced against every writer, including the agents that only reach the repo through git; list what the run checks (train.moved reads the branch and HEAD) and refuse each way of changing it, not only the named verbs.
NUMBERS: none: a refusal rule, nothing measured
DOCS: docs/map/ops-2.md (the guard holds trunk while a train runs)
WHY-NOT-CAUGHT: T-4540 made Sampo's own trunk commits wait on the train lock, but the guard had no rule for a subagent's Bash git commit, and no test put a git command beside a live train
## Measurements
none: a refusal rule, nothing measured
## Why not caught
T-4540 made Sampo's own trunk commits wait on the train lock, but the guard had no rule for a subagent's Bash git commit, and no test put a git command beside a live train
## Lessons
- A lock that protects a run must be enforced against every writer, including the agents that only reach the repo through git; list what the run checks (train.moved reads the branch and HEAD) and refuse each way of changing it, not only the named verbs.
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/hooks.py
- plugin/lib/fmguard.py
- .fm-scratch/probe.py
- plugin/tests/test_lane_train.py
- docs/map/ops-2.md
