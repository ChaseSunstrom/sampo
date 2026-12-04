---
id: T-4925
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-17T19:50:58Z
updated: 2026-11-19T15:31:42Z
builder_model: haiku
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-17T20:23:12Z
plan0_scope: []
builder_returned: 2026-11-17T20:40:21Z
lane_stop: merged 2026-11-18T17:20:05Z
lane_verified: 85dcc0fda57e57de813e6046abd45f11a24224d0
verified: strong
---
# Guard: the script-too-long-to-read refusal (fmguard.py:7962) names only the budgets; add…
## Raw request
> Guard: the script-too-long-to-read refusal (fmguard.py:7962) names only the budgets; add the script's bytes, lines and CPU spent. And _hint (fmguard.py:298) matches only the too-long-to-parse suffix, so this refusal gets the generic hint. Done when the refusal for an overrunning script shows its size and CPU time
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the guard's script-too-long-to-read refusal names the script's size in bytes and lines and the CPU seconds spent, and gets the shorter-script hint (not the generic one) — verify with `python3 plugin/tests/run.py test_guard_script_size`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: a script past both read budgets is refused with its bytes, lines and CPU seconds in the text, and _hint gives the shorter-script hint
2. [x] add the numbers to the refusal at fmguard.py near 7962 and widen _hint (near 298) to match this refusal
## Resume here
## Docs impact
none: no docs or map line quotes this refusal's text
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_script_size` → ✗ exit 1 · Ran 6 tests in 3.8s (1 jobs, 8 at a time; slowest: ScriptSizeRefusal 0s; cpu 3.4 s) / FAILED (1 classes: test_guard_script_size.ScriptSizeRefusal) [ran] [tree a9e68d1c44e0] [world c30dcdb9a4] (2026-11-17T20:25:24Z)
- (step 2) `python3 plugin/tests/run.py test_guard_script_size` → exit 0 · Ran 6 tests in 4.1s (1 jobs, 8 at a time; slowest: ScriptSizeRefusal 0s; cpu 3.4 s) / OK [ran] [tree b73365069905] [world c30dcdb9a4] (2026-11-17T20:25:49Z)
- (step 3) `python3 plugin/tests/run.py test_guard_diff` → exit 0 · Ran 8 tests in 15.0s (4 jobs, 8 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 5s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 4s, GuardAgainstBash.test_saved_fuzz_escapes_stay_blocked 1s; cpu 12.9 s; waited 6 s of 15 s wall for a slot (41%), 8 s summed over jobs) / OK [ran] [tree b73365069905] [world c30dcdb9a4] (2026-11-17T20:26:08Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 90 tests in 58.3s (46 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 23s, Looking 9s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 5s; cpu 135.6 s; waited 43 s of 58 s wall for a slot (74%), 192 s summed over jobs); 660 more green in the cache / OK [ran] [tree b73365069905] [world c30dcdb9a4] (2026-11-17T20:34:21Z)
- (step 2) `python3 plugin/tests/run.py test_guard_script_size` → exit 0 · Ran 6 tests in 4.8s (1 jobs, 8 at a time; slowest: ScriptSizeRefusal 0s; cpu 3.8 s) / OK [ran] [tree 483e5db2c228] [world c30dcdb9a4] (2026-11-17T20:34:50Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 294 tests in 206.5s (172 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 40s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 30s, Installer.test_a_real_offline_locked_build_of_the_committed_tree 21s; cpu 323.1 s; waited 196 s of 207 s wall for a slot (95%), 1179 s summed over jobs; left free slots to others: a priority run 30 s of 207 s wall); 439 more green in the cache; joined 1 (1 tests green in a run beside this one) / OK [ran] [tree 483e5db2c228] [world c30dcdb9a4] (2026-11-17T20:38:19Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 93 tests in 72.3s (40 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 21s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 8s, Looking 5s; cpu 130.0 s; waited 56 s of 72 s wall for a slot (78%), 316 s summed over jobs); 657 more green in the cache / OK [ran] [tree 483e5db2c228] [world c30dcdb9a4] (2026-11-17T20:39:37Z)
- (step 3) `python3 plugin/tests/run.py test_guard_diff` → exit 0 · Ran 8 tests in 10.7s (4 jobs, 8 at a time; slowest: GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 5s, GuardAgainstBash.test_every_form_that_runs_a_dangerous_call_is_blocked 4s, GuardAgainstBash.test_saved_fuzz_escapes_stay_blocked 1s; cpu 11.7 s) / OK [ran] [tree 483e5db2c228] [world c30dcdb9a4] (2026-11-17T20:39:52Z)
- (audit intent) `read the diff against the brief's ACs` → the refusal names bytes, lines, CPU; the hint matches only this refusal's tail plus prefix; same scripts refused and allowed [tree 483e5db2c228] (2026-11-17T20:45:30Z)
- (audit adversary) `looked for a refusal that could now pick up the hint or lose its category` → none: _unread and unliftable match on endings this text lacks; category and cache keys unchanged [tree 483e5db2c228] (2026-11-17T20:45:30Z)
- (audit edge) `a last line without a newline, a 1 us budget, the parse-too-long hint, other refusals` → pinned by test_guard_script_size (6 tests); exec_vectors, hooks and script_size: 402 tests OK [tree 483e5db2c228] (2026-11-17T20:45:30Z)
- (audit maintainer) `read the two hunks and the new test` → small and commented; a cache hit repeats the CPU figure of the read that wrote it, which the text still states truly [tree 483e5db2c228] (2026-11-17T20:45:30Z)
- (audit operator) `read the refusal as a session would` → it now says how big the script is and how much CPU it cost, then how to get past it [tree 483e5db2c228] (2026-11-17T20:45:30Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_batch_edit test_bench test_bench_family test_bench_hooks test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_builder test_builder_wide_check test_bus test_check_paths test_cli test_cloned_config test_close_affected test_close_affected_narrow test_close_gates test_close_own_change test_close_reuse_row test_close_step_times test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_context_tax test_contract test_core test_crash_hygiene test_demo test_docs test_doctor test_ecosystem test_exam test_fast_equiv test_finish_refusal_round test_firewall test_flywheel test_fmpy test_foresight test_friction test_funcreview test_genesis test_goal test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_hand_close_covered test_headroom test_hooks test_hunks test_integrity test_judge_home test_judgment test_land_merged test_lane_behaviour_lock test_lane_guard_agent test_lane_land test_lanes test_left_out test_library test_mcp test_models test_nice_runs test_night test_panic test_parallel test_pass4 test_pause_both test_pause_owner test_perf_bench test_perf_measure_first test_perf_scenario_step test_plan_field_fallback test_plan_multiline_verify test_private_terms test_profile test_prompt_lock test_proof_red_on_unfixed test_prove test_prove_steer test_quiet test_recover test_redefinitions test_relate test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run test_safety test_safety_gate test_sampo_spelling test_scout test_second test_self_match_wait test_serve test_settings test_settings_extras test_settings_power test_settings_scopes test_setup test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_spar test_spec_docs_inline test_stale test_stale_git_lock test_suite_hygiene test_sync test_tidy test_tool_queue test_tool_taint test_trust test_ui_signals test_unattended test_usage_age test_user_rules test_verification test_verify_strength test_visibility test_wants_hardening && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_code_worker.Worker / run.py: stopped at its deadline [ran] [tree 483e5db2c228] [world c30dcdb9a4] (2026-11-17T21:07:46Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_affected_rules test_agents test_ambient test_away test_batch_edit test_bench test_bench_family test_bench_hooks test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_builder test_builder_wide_check test_bus test_check_paths test_cli test_cloned_config test_close_affected test_close_affected_narrow test_close_gates test_close_own_change test_close_reuse_row test_close_step_times test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_context_tax test_contract test_core test_crash_hygiene test_demo test_docs test_doctor test_ecosystem test_exam test_fast_equiv test_finish_refusal_round test_firewall test_flywheel test_fmpy test_foresight test_friction test_funcreview test_genesis test_goal test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_try test_guard_verb test_hand_close_covered test_headroom test_hooks test_hunks test_integrity test_judge_home test_judgment test_land_merged test_lane_behaviour_lock test_lane_guard_agent test_lane_land test_lanes test_left_out test_library test_mcp test_models test_nice_runs test_night test_panic test_parallel test_pass4 test_pause_both test_pause_owner test_perf_bench test_perf_measure_first test_perf_scenario_step test_plan_field_fallback test_plan_multiline_verify test_private_terms test_profile test_prompt_lock test_proof_red_on_unfixed test_prove test_prove_steer test_quiet test_recover test_redefinitions test_relate test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run test_safety test_safety_gate test_sampo_spelling test_scout test_second test_self_match_wait test_serve test_settings test_settings_extras test_settings_power test_settings_scopes test_setup test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_spar test_spec_docs_inline test_stale test_stale_git_lock test_suite_hygiene test_sync test_tidy test_tool_queue test_tool_taint test_trust test_ui_signals test_unattended test_usage_age test_user_rules test_verification test_verify_strength test_visibility test_wants_hardening && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_core.ConfidenceRoutes / run.py: stopped at its deadline [ran] [tree 483e5db2c228] [world c30dcdb9a4] (2026-11-17T23:18:19Z)
- (audit self) `the five-lens checklist over the lane diff, read beside the recorded lens audits (adversary edge intent maintainer operator )` → each lens recorded with its result on the task; no finding left open [tree 21b52b2073ae] (2026-11-18T05:53:19Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_script_size` → exit 0 · Ran 6 tests in 4.4s (1 jobs, 8 at a time; slowest: ScriptSizeRefusal 0s; cpu 4.0 s) / OK [ran] [tree 42cada40bfbd] [world c30dcdb9a4] (2026-11-18T18:25:08Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 42cada40bfbd] [world c30dcdb9a4] (2026-11-18T18:25:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8c2648a0e)` → as recorded before the merge, after lane tip 8c2648a0e [tree 42cada40bfbd] (2026-11-18T18:25:08Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8c2648a0e)` → as recorded before the merge, after lane tip 8c2648a0e [tree 42cada40bfbd] (2026-11-18T18:25:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8c2648a0e)` → as recorded before the merge, after lane tip 8c2648a0e [tree 42cada40bfbd] (2026-11-18T18:25:08Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8c2648a0e)` → as recorded before the merge, after lane tip 8c2648a0e [tree 42cada40bfbd] (2026-11-18T18:25:08Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8c2648a0e)` → as recorded before the merge, after lane tip 8c2648a0e [tree 42cada40bfbd] (2026-11-18T18:25:08Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8c2648a0e)` → as recorded before the merge, after lane tip 8c2648a0e [tree 42cada40bfbd] (2026-11-18T18:25:08Z)
## Log
- 2026-11-17T19:50:58Z created
- 2026-11-17T20:22:30Z planned: it has criteria and steps
- 2026-11-17T20:22:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4925.builder.md
- 2026-11-17T20:23:12Z focused
- 2026-11-17T20:23:12Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-17T20:40:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-17T20:45:32Z check started on 8c2648a0e (pid 801028, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4925.log)
- 2026-11-17T20:47:59Z repo-shape modules green on 8c2648a0e: the check runs the rest without the classes
- 2026-11-17T21:07:48Z check started on 8c2648a0e (pid 1695931, try 2, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4925.log)
- 2026-11-17T21:07:48Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-17T23:18:20Z check cut off 2x on 8c2648a0e: stopped at its deadline (1200 s): 86 of 886 classes ran; rerun with a larger one: sampo check --affected --timeout 1200 --hold --evidence T-4925 (its output: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4925.log)
- 2026-11-18T17:20:05Z merged worktree-agent-a73110f0882e94729 in merge train
- 2026-11-18T17:46:21Z verified: the full suite is green on 63e4ad8b3, which contains 85dcc0fda
- 2026-11-18T18:25:20Z done
- 2026-11-18T18:25:24Z committed 9b2c5200d (1 file)
- 2026-11-19T15:31:42Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a73110f0882e94729
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-1932-review: Changes needed. The core change is correct, but the third-refusal advice still points to a grant that can't help, and one unread-program refusal …
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) may land: on its current head the guard reads all 726 real scripts on this machine and 381 user-owned ones …
- T-4811 [FIX M, done, 3 steps] Ward's script read is superlinear in a long shell script's prefix, and misreads a trap's… — lesson: Profile a "superlinear" report on a syn…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The guard's refusal of a script too long to read now names its bytes, lines and the CPU seconds the reads spent, and gets the shorter-script hint (T-4925).
TITLE: Guard: the too-long-to-read refusal names size and CPU, and says how to get past it (T-4925)
LESSON: Widen a hint by the refusal's full tail plus its prefix, never a prefix alone, and pin the refusal's numbers and hint with a test so the next wording change is caught.
NUMBERS: none: a text change; one process_time() call per cold script read
DOCS: none: no docs or map line quotes this refusal's text
WHY-NOT-CAUGHT: none: nothing pinned this refusal's numbers or hint; test_guard_script_size now does
## Measurements
none: a text change; one process_time() call per cold script read
## Why not caught
none: nothing pinned this refusal's numbers or hint; test_guard_script_size now does
## Lessons
- Widen a hint by the refusal's full tail plus its prefix, never a prefix alone, and pin the refusal's numbers and hint with a test so the next wording change is caught.
## Plan gaps
- failed first: step 1 test first: a script past both read budgets is refused with its bytes, lines and CPU seconds in the…
## Files touched
- plugin/tests/test_guard_script_size.py
- plugin/lib/fmguard.py
