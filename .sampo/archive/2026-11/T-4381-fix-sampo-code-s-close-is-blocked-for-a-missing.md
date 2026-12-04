---
id: T-4381
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T20:25:58Z
updated: 2026-11-14T00:56:33Z
builder_model: haiku
base: 13ab82f10824271d2f1880f8267b95dbeddb41b7
base_tree: a97a04bb636f992c293c5ac3dec066d81ee65fdc
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-11T21:14:01Z
plan0_scope: []
builder_returned: 2026-11-11T21:33:42Z
lane_stop: merged 2026-11-12T18:16:43Z
lane_verified: 953be987890392e9b6551ad36e96336dec983a7b
verified: strong
unproven: [docs]
---
# FIX: sampo code's close is blocked for a missing adversary audit ('audit missing:…
## Raw request
> FIX: sampo code's close is blocked for a missing adversary audit ('audit missing: adversary (security-sensitive: Cargo.toml, Cargo.lock)') after the work was done and 3 of 4 defects fixed: the run cannot record that lens itself, so a change that touches a manifest never closes (exam s8-047 goal-rust-107230)
## Interpretation
1) (chosen) sampo task finish asks for the adversary lens whenever the change touches a security-sensitive file (a manifest such as Cargo.toml or package.json, CI, an install script) or adds sensitive code. sampo code gives that lens only for a tier M plan (its close notes); a tier S plan has no way to give it, so the run ends blocked with the work done (exam s8-047 goal-rust-107230: 3 of 4 defects fixed; s8-051 goal-ts-d77eda the same). Before finish, sampo code asks what finish would ask: when the task's files are security-sensitive and the plan's close has no adversary lens, one more close question gets it from the model, shown the diff of those files, and it rides the finish as --lens adversary.
2) Stop counting manifests as sensitive for sampo code: ruled out, a run that adds a dependency is exactly what the lens is for.
3) Let the run close without the lens and say so: ruled out, the gate is the user's, a run does not waive it.
## Assumptions (confidence)
## Acceptance criteria
- [x] a tier S run whose change touches a manifest closes: the model is asked once for the adversary lens with the diff of the sensitive files (fenced, bounded), the answer rides fm task finish as --lens adversary, and the task shows the audit — verify with `python3 plugin/tests/run.py test_smith_adversary -k manifest_closes`
- [x] a run that touches no sensitive file is asked nothing more; a tier M run gives its lens once (the close notes) and is not asked twice; a resumed run reuses the journaled answer — verify with `python3 plugin/tests/run.py test_smith_adversary -k not_asked -k once -k resume`
- [x] the code suites stay green — verify with `python3 plugin/tests/run.py test_smith_adversary test_code test_code_close_scaffold`
## Non-goals
## Approach (options → choice → why)
1) ask what finish would ask: _gaps_needed already reads the brief for the close keys finish would refuse (decision, numbers, regression); add adversary from the same source finish uses (the task's files through core.sensitive), ask it through _gap_slot with the diff of those files, journal it (gap_notes) and pass --lens; fails if: the model's lens is empty or generic (the slot's check asks for what was tried and what held, in text).
2) use what exists: _gaps_needed, _gap_slot, GAP_FIELDS, the gap_notes journal record and its replay, cli._task_files; likely outcome: about 30 lines.
3) retry finish after reading its refusal text: fails if: the refusal's wording changes.
4) do less: say in the block reason how to record the lens by hand: fails if: an unattended run still ends blocked.
Choice 1 on 2 (85%): the run asks exactly what the gate asks, from the gate's own source, once.
## Risks and rollback
A local model's adversary note is weaker than a reviewer's: it is recorded as the run's own (the audit line names the model), never as an independent review. Rollback: git revert of the lane's merge.
Blast radius (sampo graph blast): unknown, no co-change history for plugin/tests/test_smith_adversary.py.
## Execution prompt
## Steps
1. [x] failing tests in a new plugin/tests/test_smith_adversary.py (a fake model as test_code.py builds one; a temp repo with a Cargo.toml the run edits): manifest_closes, not_asked, once, resume
2. [x] smith: _gaps_needed learns 'adversary' from what finish itself reads (cli._task_files' risky list for the task) when the plan's close gives none; GAP_FIELDS gains its field with a worked example; the gap question for it carries the sensitive files' diff; _finish passes --lens adversary
3. [x] docs/map line for sampo code
## Resume here
## Docs impact
docs/map/files-lib-1.md (a T-4381 line under the sampo code entry)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_smith_adversary` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 10 more green in the cache / OK [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T21:19:48Z)
- (step 1) `python3 plugin/tests/run.py test_smith_adversary` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 10 more green in the cache / OK [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T21:34:19Z)
- (step 2) `python3 plugin/tests/run.py test_smith_adversary -k manifest_closes -k once` → exit 0 · Ran 6 tests in 10.2s (6 jobs, 16 at a time; slowest: Adversary.test_manifest_closes_after_a_copied_example_is_asked_again 4s, Adversary.test_manifest_closes_a_tier_s_run_with_the_adversary_lens_it_was [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T21:34:30Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 55 tests in 62.9s (18 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; c [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T21:35:33Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_adversary -k manifest_closes` → exit 0 · Ran 5 tests in 9.5s (5 jobs, 16 at a time; slowest: Adversary.test_manifest_closes_after_a_copied_example_is_asked_again 3s, Adversary.test_manifest_closes_with_a_bounded_diff 3s, Adversary.test_manif [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T21:35:44Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_adversary -k not_asked -k once -k resume` → exit 0 · Ran 5 tests in 7.3s (5 jobs, 16 at a time; slowest: Adversary.test_resume_reuses_the_journaled_answer_and_does_not_ask_again 3s, Adversary.test_resume_journals_the_answer_it_was_asked 3s, Adversary.te [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T21:35:52Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_adversary test_code test_code_close_scaffold` → exit 0 · Ran 51 tests in 112.6s (36 jobs, 16 at a time; slowest: Fuzz.test_any_event_stream_draws_at_any_size 14s, Failover.test_a_limit_resetting_soon_is_waited_out_and_the_turn_done_again 6s, Review.test_a_p [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T21:37:45Z)
- `python3 plugin/tests/run.py test_smith_adversary -k manifest_closes` → ✗ exit 1 · Ran 5 tests in 12.2s (5 jobs, 16 at a time; slowest: Adversary.test_manifest_closes_with_a_bounded_diff 3s, Adversary.test_manifest_closes_with_the_diff_since_the_base_even_when_the_edit_is_staged 3s, (start tree + this task's tests) [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T21:39:22Z)
- `python3 plugin/tests/run.py test_smith_adversary -k manifest_closes` → exit 0 · Ran 5 tests in 11.5s (5 jobs, 16 at a time; slowest: Adversary.test_manifest_closes_a_tier_s_run_with_the_adversary_lens_it_was_asked_for 4s, Adversary.test_manifest_closes_with_the_audit_worded_as_th [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T21:39:22Z)
- (audit intent) `read the 45 added lines of smith.py against the three criteria` → a close whose task files sampo task finish would call sensitive (read through cli._task_files and cli._adversary_gaps, the functions finish itself calls) and whose plan is not tier M asks the gap slot for one more key, shown the redacted diff of those files since the task's base cut at 4,000 characters; the answer is journaled with the other gap notes, reused on a resume, and rides finish as --lens adversary; a run that touches no sensitive file, a tier M run and a run with no model are asked nothing more [tree ee5449c53629] (2026-11-11T21:39:23Z)
- (audit adversary) `what the run's own lens could be made to hide or claim` → the audit line says the lens is the run's own model's, shown the diff, not an independent review, so a reader never takes it for one; the diff is fenced as data and redacted before the model and the answer redacted before finish; a copied worked example is asked again; the gate itself is unchanged and still the user's: the run answers it and never waives it; with no base the question says the diff could not be read [tree ee5449c53629] (2026-11-11T21:39:23Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_early_done test_smith_small test_smith_think test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test . && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_hooks.NoTaskGateKinds · not run class: test_suite_hygiene.SuiteHygiene.test_the_screenshot_harness_runs_on_a_socket_of_its_own / not run class: test_ledger_kinds_guard.LedgerKindsGuard.test_the_guard_sees_the_catch_rates_mis [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T22:12:16Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_early_done test_smith_small test_smith_think test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test . && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → ✗ exit 1 · test_hooks.NoTaskGateKinds, test_cli_speed.ForkServer · not run class: test_suite_hygiene.SuiteHygiene.test_the_screenshot_harness_runs_on_a_socket_of_its_own / not run class: test_prove.MigrationDialect [ran] [tree ee5449c53629] [world c30dcdb9a4] (2026-11-11T22:33:48Z)
- (audit intent) `merged trunk; the one conflict was a map file where both sides added lines, both kept, no line over 2000 characters` → sampo code asks the model once for the adversary lens when its close is refused for lacking one [tree d686d2be515d] (2026-11-12T18:25:20Z)
- (audit edge) `merged trunk into the lane; the lane's check at the new tip is the full run` → nothing else changed at this tip beyond trunk's commits [tree d686d2be515d] (2026-11-12T18:25:20Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_adversary -k manifest_closes` → exit 0 · Ran 5 tests in 12.1s (5 jobs, 8 at a time; slowest: Adversary.test_manifest_closes_with_the_diff_since_the_base_even_when_the_edit_is_staged 6s, Adversary.test_manifest_closes_a_tier_s_run_with_the_ad [ran] [tree 522b4976f6e8] [world c30dcdb9a4] (2026-11-12T19:58:39Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_adversary -k not_asked -k once -k resume` → exit 0 · Ran 5 tests in 13.1s (5 jobs, 8 at a time; slowest: Adversary.test_resume_reuses_the_journaled_answer_and_does_not_ask_again 7s, Adversary.test_resume_journals_the_answer_it_was_asked 7s, Adversary.te [ran] [tree 522b4976f6e8] [world c30dcdb9a4] (2026-11-12T19:58:39Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_adversary test_code test_code_close_scaffold` → ✗ exit 124 · not run class: test_code_tui.Columns / run.py: stopped at its deadline [ran] [tree 522b4976f6e8] [world c30dcdb9a4] (2026-11-12T19:58:39Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_adversary test_code test_code_close_scaffold` → exit 0 · Ran 151 tests in 39.1s (121 jobs, 8 at a time; slowest: Worker.test_a_hanging_worker_is_killed_at_the_timeout 12s, Worker.test_a_lean_claude_worker_whose_session_loads_more_than_the_guard_is_stopped 7s, Worker.test_a_quiet_turn_sends_a_heartbeat 5s; cpu 153.2 s); 517 more green in the cache / OK [ran] [tree 2f2bf70175ea] [world c30dcdb9a4] (2026-11-14T00:56:10Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49017be04)` → as recorded before the merge, after lane tip 49017be04 [tree 2f2bf70175ea] (2026-11-14T00:56:10Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49017be04)` → as recorded before the merge, after lane tip 49017be04 [tree 2f2bf70175ea] (2026-11-14T00:56:10Z)
## Log
- 2026-11-11T20:25:58Z created
- 2026-11-11T21:11:06Z planned: it has criteria and steps
- 2026-11-11T21:13:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4381.builder.md
- 2026-11-11T21:14:01Z focused
- 2026-11-11T21:14:01Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-11T21:34:13Z focused
- 2026-11-11T21:39:24Z check started on 846694930 (pid 554646, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4381.log)
- 2026-11-11T22:12:16Z check started on 846694930 (pid 4160740, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4381.log)
- 2026-11-11T22:33:48Z check cut off 2x at its deadline on 846694930: run sampo check --affected --hold --evidence T-4381 in the lane
- 2026-11-12T18:16:43Z merged worktree-agent-a7db92e645030470b in merge train
- 2026-11-12T19:42:48Z verified: the full suite is green on 409a79278, which contains 953be9878
- 2026-11-12T19:58:39Z land: close refused: T-4381 not finished; failing (recorded):; ac 3: python3 plugin/tests/run.py test_smith_adversary test_code test_code_close_scaffold → ✗ exit 124 · not run class: test_code_tui.Columns / run.py: stopped at its deadline; its lane is kept @ 43473bd2f7fd 49017be04 a213aace5b2c
- 2026-11-14T00:56:27Z done
- 2026-11-14T00:56:30Z committed 75b787df7 (1 file)
- 2026-11-14T00:56:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7db92e645030470b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4283 [FIX M, planned, 3 steps] Sampo code ends a finished local run 'blocked' when the close gate names an audit the…
- T-4362 [FIX M, active, 4 steps] FIX: sampo code on a local model: a plan criterion whose verify command can never pass…
- T-2937 [FEATURE M, done, 5 steps] Small-model close scaffold: Smith asks a local model for the close's Decision line and… — lesson: A new model call in a shared path mus…
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
- the similar finished task took 5 steps
## Close fields
CHANGELOG: sampo code now asks its model once for the adversary lens, shown the diff of the sensitive files, when a tier S change touches a manifest or another security-sensitive file, so the close is no longer blocked for a lens the run had no way to give (T-4381)
TITLE: sampo code gives the adversary lens itself when its change touches a sensitive file (T-4381)
LESSON: When a gate asks for something a run cannot give, derive the question from the gate's own reading (the same function), ask once, journal the answer and say plainly whose look it was.
NUMBERS: exam runs s8-047 goal-rust-107230 and s8-051 goal-ts-d77eda ended blocked with 3 of 4 defects fixed; the test's run closes after one more question
DOCS: docs/map/files-lib-1.md (a T-4381 line under the sampo code entry)
## Why not caught
The adversary lens reached sampo code's close only through a tier M plan's close notes; the tests of the close ran tier S plans on Python files that sampo task finish does not call sensitive, so no test had a small plan that edits a manifest. The first to meet one were exam runs on Rust and TypeScript projects. The new tests edit a Cargo.toml in a tier S run.
## Measurements
exam runs s8-047 goal-rust-107230 and s8-051 goal-ts-d77eda ended blocked with 3 of 4 defects fixed; the test's run closes after one more question
## Lessons
- When a gate asks for something a run cannot give, derive the question from the gate's own reading (the same function), ask once, journal the answer and say plainly whose look it was.
## Files touched
- plugin/tests/test_smith_adversary.py
- plugin/lib/sampo/smith.py
- docs/map/files-lib-1.md
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/ops-3.md
- plugin/lib/fmbigview.py
- plugin/lib/fmfuncreview.py
- plugin/lib/sampo/big.py
- plugin/lib/sampo/bigview.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/funcreview.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/long.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/train.py
- plugin/tests/run.py
- plugin/tests/test_accept_check.py
- plugin/tests/test_accept_harness.py
- plugin/tests/test_big_plan.py
- plugin/tests/test_big_run.py
- plugin/tests/test_big_turn.py
