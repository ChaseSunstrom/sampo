---
id: T-4410
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T22:15:41Z
updated: 2026-11-12T00:02:58Z
base: 94fa26c3c8ebdf988174bf4a29a9a085cc7e8082
base_tree: 57c6f0b12de4ecdb721480787064240f112512b2
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-11T22:15:46Z
plan0_scope: []
check_state: running
check_tip: 996003c48beaed6c4c46a62a5f6ff4fdc219e02e
check_pid: 1328704
check_ticks: 21523098
check_tries: 1
check_log: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4410.log
lane_stop: merged 2026-11-11T23:52:02Z
verified: strong
lane_verified: 70057fcb46e551fb2f22b21f5e5f79a22bc97aed
---
# FIX: a lane's accept check runs the lane's own older sampo, which may not know --hold or carries a check bug already fixed on the trunk; the usage error is then reported as 'cut off at its deadline'
## Raw request
> FIX: a lane's accept check runs the lane's own older sampo, which may not know --hold or carries a check bug already fixed on the trunk; the usage error is then reported as 'cut off at its deadline'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the accept check runs the trunk's sampo on the lane's tree (no hand-over to the lane's plugin), so a check fix on the trunk holds for every waiting lane — verify with `python3 plugin/tests/run.py test_accept_harness -k trunk`
- [x] a check that ends on its own without a result is reported with its exit code and last output line, not as a deadline — verify with `python3 plugin/tests/run.py test_accept_harness -k no_result`
- [x] the existing accept check behaviour is unchanged — verify with `python3 plugin/tests/run.py test_accept_check`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in a new plugin/tests/test_accept_harness.py
2. [x] train._run_check keeps the trunk's plugin (SAMPO_LANE_CHILD) and _accept_check_child words a no-result end honestly
## Resume here
## Docs impact
none
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_harness` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 16 at a time; slowest: ; cpu 2.5 s); 4 more green in the cache / OK [ran] [tree 9b51e666819a] [world c30dcdb9a4] (2026-11-11T22:24:09Z)
- (step 2) `python3 plugin/tests/run.py test_accept_harness` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.5 s); 4 more green in the cache / OK [ran] [tree 9b51e666819a] [world c30dcdb9a4] (2026-11-11T22:24:13Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_harness -k trunk` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 16 at a time; slowest: Trunk 0s; cpu 0.8 s) / OK [ran] [tree 9b51e666819a] [world c30dcdb9a4] (2026-11-11T22:24:14Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_harness -k no_result` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: NoResult 0s; cpu 0.9 s) / OK [ran] [tree 9b51e666819a] [world c30dcdb9a4] (2026-11-11T22:24:16Z)
- (ac 3) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 21 tests in 10.8s (2 jobs, 16 at a time; slowest: Review 5s, Green 1s; cpu 9.0 s); 21 more green in the cache / OK [ran] [tree 9b51e666819a] [world c30dcdb9a4] (2026-11-11T22:24:28Z)
- `python3 plugin/tests/run.py test_accept_harness` → ✗ exit 1 · Ran 4 tests in 7.3s (2 jobs, 16 at a time; slowest: NoResult 1s, Trunk 0s; cpu 6.3 s) / FAILED (2 classes: test_accept_harness.NoResult, test_accept_harness.Trunk) (start tree + this task's tests) [ran] [tree 9b51e666819a] [world c30dcdb9a4] (2026-11-11T22:24:40Z)
- `python3 plugin/tests/run.py test_accept_harness` → exit 0 · Ran 0 tests in 3.0s (0 jobs, 16 at a time; slowest: ; cpu 2.5 s); 4 more green in the cache / OK [ran] [tree 9b51e666819a] [world c30dcdb9a4] (2026-11-11T22:24:40Z)
- (audit intent) `read the 12 changed lines of train.py against the three criteria and py.lane_reexec` → ok: _run_check adds SAMPO_LANE_CHILD=1 to the check's own environment only (the parent's is untouched, tested), the same flag hooks.py already uses to keep this plugin; lane_reexec returns at once on it, so the trunk's cli composes and records the check while python3 plugin/tests/run.py, started in the lane, still runs the lane's tests against the lane's lib; a no-result end that was not timed out names exit code and last line, redacted and cut at 200 characters; 4 new tests red before and green after, test_accept_check unchanged and green [tree 9b51e666819a] (2026-11-11T22:24:55Z)
- (audit adversary) `what the trunk's checker could now miss or be made to run` → ok: a lane that changes the checker itself is no longer judged by its own changed checker in this run, but its tests still run and the train's gate runs on the merged tree; the flag only stops a hand-over to lane code, so less lane code runs with the session's rights, not more; the last output line goes through core.redact before it reaches the task; no new code path executes lane-controlled files [tree 9b51e666819a] (2026-11-11T22:24:55Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_finished_lanes_batch test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_pause_owner test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_budget test_smith_cards test_smith_carry test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 10 tests in 25.6s (10 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 11s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases. [ran] [tree 9b51e666819a] [world c30dcdb9a4] (2026-11-11T23:03:45Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_harness -k trunk` → exit 0 · Ran 2 tests in 0.7s (1 jobs, 16 at a time; slowest: Trunk 0s; cpu 0.6 s) / OK [ran] [tree 59a34faa5689] [world c30dcdb9a4] (2026-11-11T23:52:13Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_harness -k no_result` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: NoResult 0s; cpu 0.6 s) / OK [ran] [tree 59a34faa5689] [world c30dcdb9a4] (2026-11-11T23:52:13Z)
- (ac 3) `python3 plugin/tests/run.py test_accept_check` → exit 0 · Ran 5 tests in 3.8s (2 jobs, 16 at a time; slowest: CutOff 1s, Green 0s; cpu 3.8 s); 39 more green in the cache / OK [ran] [tree 59a34faa5689] [world c30dcdb9a4] (2026-11-11T23:52:13Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 996003c48)` → as recorded before the merge, after lane tip 996003c48 [tree 59a34faa5689] (2026-11-11T23:52:13Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 996003c48)` → as recorded before the merge, after lane tip 996003c48 [tree 59a34faa5689] (2026-11-11T23:52:13Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 996003c48)` → as recorded before the merge, after lane tip 996003c48 [tree 59a34faa5689] (2026-11-11T23:52:13Z)
## Log
- 2026-11-11T22:15:41Z created
- 2026-11-11T22:15:43Z lane: ~/.claude/foreman.lanes/T-4410 on foreman/T-4410
- 2026-11-11T22:15:46Z focused
- 2026-11-11T22:15:46Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-11T22:24:55Z check started on 996003c48 (pid 1328704, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4410.log)
- 2026-11-11T23:52:02Z merged foreman/T-4410 in merge train
- 2026-11-11T23:52:24Z done
- 2026-11-11T23:52:32Z committed efec61acd (1 file)
- 2026-11-11T23:52:35Z lane removed: ~/.claude/foreman.lanes/T-4410
- 2026-11-12T00:02:58Z verified: the full suite is green on 2633a9b39, which contains 70057fcb4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4151 [FIX M, active, 3 steps] FIX: the session ran --help 605 times in 8,950 sampo calls (task ac 120, task finish 56,…
- research T-4286-review: Verdict** — changes needed. [stale: plugin/agents/fm-builder.md, plugin/lib/sampo/train.py changed since it was written]
- research T-4222-review: Verdict: changes needed.** I could not run anything, so every test result below is unverified. The structure is sound and I found no injection pa…
- decision 2026-11-11: [costly] [confidence: 70%] [revisit: when plugin/lib/sampo/smith.py changes @0ba1cb8cee8f] sampo code's turn-cap carry (T-4291) also applies to the …
## Close fields
CHANGELOG: the check sampo lane accept starts is run by the trunk's sampo on the lane's tree, so a lane cut before an option existed is still checked and a check fix on the trunk holds for every waiting lane at once; a check that ends without a result is reported with its exit code and last output line instead of as cut off at its deadline (T-4410)
TITLE: A lane's accept check is run by the trunk's sampo, and a check that ends without a result says why (T-4410)
LESSON: A checker that is part of what it checks ages with every waiting copy: the code under test is the lane's, the code that judges it has to be the newest. And a message must name what was seen (an exit code, a line), never the cause that was expected.
NUMBERS: T-4362, T-4365, T-4381, T-4382 and T-4387 were each reported 'cut off 2x at its deadline' within minutes of starting; a hand run in T-4362's lane printed 'unrecognized arguments: --hold'
DOCS: none
## Why not caught
T-4286's tests replace the check with a stub command, so none ran sampo from inside a lane whose own plugin was older than the option the check passes; and the test for a check without a result asserted only the state, not what the task was told. Every lane waiting when T-4286 landed was older than it, so the first real use was the failure. The new tests check the hand-over flag on the real runner and the words a no-result end leaves on the task.
## Measurements
T-4362, T-4365, T-4381, T-4382 and T-4387 were each reported 'cut off 2x at its deadline' within minutes of starting; a hand run in T-4362's lane printed 'unrecognized arguments: --hold'
## Lessons
- A checker that is part of what it checks ages with every waiting copy: the code under test is the lane's, the code that judges it has to be the newest. And a message must name what was seen (an exit code, a line), never the cause that was expected.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_accept_harness.py
