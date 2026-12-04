---
id: T-4411
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T22:17:40Z
updated: 2026-11-12T00:02:58Z
base: 94fa26c3c8ebdf988174bf4a29a9a085cc7e8082
base_tree: 57c6f0b12de4ecdb721480787064240f112512b2
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-11T22:25:45Z
plan0_scope: []
check_state: running
check_tip: 8f1115290830f13e6b44fb14f0810ea0bafc9341
check_pid: 2553586
check_ticks: 21592411
check_tries: 1
check_log: ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4411.log
lane_stop: merged 2026-11-11T23:52:02Z
verified: strong
lane_verified: 2633a9b39ffdbf579b47d15f65f394efd191997c
---
# FIX: a docs/map shard's read cap is checked on the trunk only: four waiting lanes added…
## Raw request
> FIX: a docs/map shard's read cap is checked on the trunk only: four waiting lanes added 5 KB to a shard with 3 KB left and two trains went red on test_selfcheck before anyone was told; sampo lane accept (or the train's precheck) should add up what the accepted lanes bring to each capped map file and name the split while they wait (T-4408 was the hand split)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a capped map file with room on the trunk but under 2 KB once the accepted, waiting lanes' additions are counted is named with the lanes and their bytes; lanes not accepted, closed tasks and files with plenty of room cost no git call — verify with `python3 plugin/tests/run.py test_selfcheck -k waiting_lanes`
- [x] the tree-only reading (no briefs) is unchanged — verify with `python3 plugin/tests/run.py test_selfcheck`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_selfcheck.py: a shard with 5 KB left and an accepted lane branch adding 4 KB is named; an unaccepted one is not
2. [x] selfcheck.map_room adds up accepted lanes' additions (git ls-tree sizes against each lane's merge base) for files under 10 KB of room
## Resume here
## Docs impact
none
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_selfcheck -k waiting_lanes` → exit 0 · Ran 4 tests in 1.1s (1 jobs, 16 at a time; slowest: SelfCheck 0s; cpu 0.8 s) / OK [ran] [tree db5f81f5741f] [world c30dcdb9a4] (2026-11-11T22:32:22Z)
- (step 2) `python3 plugin/tests/run.py test_selfcheck -k waiting_lanes` → exit 0 · Ran 4 tests in 1.2s (1 jobs, 16 at a time; slowest: SelfCheck 0s; cpu 0.8 s) / OK [ran] [tree db5f81f5741f] [world c30dcdb9a4] (2026-11-11T22:32:24Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck -k waiting_lanes` → exit 0 · Ran 4 tests in 1.2s (1 jobs, 16 at a time; slowest: SelfCheck 0s; cpu 0.9 s) / OK [ran] [tree db5f81f5741f] [world c30dcdb9a4] (2026-11-11T22:32:26Z)
- (ac 2) `python3 plugin/tests/run.py test_selfcheck` → exit 0 · Ran 22 tests in 49.4s (3 jobs, 16 at a time; slowest: SelfCheck 2s, SelfAct 1s, SelfCheckBehaviour 0s; cpu 7.5 s; waited 74 s for a slot) / OK [ran] [tree db5f81f5741f] [world c30dcdb9a4] (2026-11-11T22:33:16Z)
- `python3 plugin/tests/run.py test_selfcheck -k waiting_lanes` → ✗ exit 1 · Ran 4 tests in 4.8s (1 jobs, 16 at a time; slowest: SelfCheck 0s; cpu 4.0 s) / FAILED (1 classes: test_selfcheck.SelfCheck) (start tree + this task's tests) [ran] [tree db5f81f5741f] [world c30dcdb9a4] (2026-11-11T22:36:27Z)
- `python3 plugin/tests/run.py test_selfcheck -k waiting_lanes` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: SelfCheck 0s; cpu 0.9 s) / OK [ran] [tree db5f81f5741f] [world c30dcdb9a4] (2026-11-11T22:36:27Z)
- (audit intent) `read the 45 added lines of selfcheck.py against the two criteria` → ok: a file under 2 KB on the trunk is named as before; one between 2 and 10 KB has each accepted, open lane's additions (git ls-tree -l sizes at the branch minus at its merge base, only growth counted) added, and is named with the lanes and bytes when what is left falls under 2 KB; with no briefs, or 10 KB of room everywhere, no git call is made (tested with git replaced by a raise) [tree db5f81f5741f] (2026-11-11T22:36:28Z)
- (audit edge) `a branch git does not know, a lane that shrinks the file, a file the lane creates, more than six lanes, a lane behind a split` → ok: an unknown branch has no merge base and adds nothing; shrinkage is not credited (only growth counts, so the warning errs early); a file missing at the base counts whole; past six lanes the list ends with an ellipsis and the total still counts all; a lane cut before a split counts its own additions against the split file, which is what its merge adds there [tree db5f81f5741f] (2026-11-11T22:36:28Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_surfaces test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reaper test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research_rigor test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_files test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_taste_more test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 16 at a time; slowest: ; cpu 6.1 s); 24 more green in the cache / OK [ran] [tree db5f81f5741f] [world c30dcdb9a4] (2026-11-11T23:31:25Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck -k waiting_lanes` → exit 0 · Ran 4 tests in 1.4s (1 jobs, 16 at a time; slowest: SelfCheck 0s; cpu 0.9 s) / OK [ran] [tree 6b238adc890b] [world c30dcdb9a4] (2026-11-11T23:52:58Z)
- (ac 2) `python3 plugin/tests/run.py test_selfcheck` → exit 0 · Ran 10 tests in 8.0s (2 jobs, 16 at a time; slowest: SelfAct 1s, SelfCheckBehaviour 1s; cpu 6.2 s); 12 more green in the cache / OK [ran] [tree 6b238adc890b] [world c30dcdb9a4] (2026-11-11T23:52:58Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f1115290)` → as recorded before the merge, after lane tip 8f1115290 [tree 6b238adc890b] (2026-11-11T23:52:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f1115290)` → as recorded before the merge, after lane tip 8f1115290 [tree 6b238adc890b] (2026-11-11T23:52:58Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8f1115290)` → as recorded before the merge, after lane tip 8f1115290 [tree 6b238adc890b] (2026-11-11T23:52:58Z)
## Log
- 2026-11-11T22:17:40Z created
- 2026-11-11T22:25:39Z planned: it has criteria and steps
- 2026-11-11T22:25:42Z lane: ~/.claude/foreman.lanes/T-4411 on foreman/T-4411
- 2026-11-11T22:25:45Z focused
- 2026-11-11T22:25:45Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-11T22:36:29Z check started on 8f1115290 (pid 2553586, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4411.log)
- 2026-11-11T23:52:02Z merged foreman/T-4411 in merge train
- 2026-11-11T23:53:13Z done
- 2026-11-11T23:53:19Z committed 6cf42dcb0 (1 file)
- 2026-11-11T23:53:22Z lane removed: ~/.claude/foreman.lanes/T-4411
- 2026-11-12T00:02:58Z verified: the full suite is green on 2633a9b39, which contains 2633a9b39
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-4252 [FIX M, active, 3 steps] A lane a train drops (its merge turns the gate red, or bisection blames it) says nothing…
- T-4408 [CLEAN S, active, 1 steps] CLEAN: docs/map/files-lib-1.md is 3 KB from its read cap and four waiting lanes add 5 KB: move fmcore..fmevolve to a new shard files-li…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: sampo next's map-room self-check now counts what the accepted, waiting lanes add to MASTER.md or a docs/map shard that has under 10 KB left, and names the file, the lanes and their bytes before a train carries them past the read cap (T-4411)
TITLE: The map-room self-check counts what the accepted lanes add to a capped map file (T-4411)
LESSON: A limit on a shared file has to be checked against what is queued to land, not only what has landed: the queue is where it fills.
NUMBERS: files-lib-1.md had 3,178 bytes left and four accepted lanes added 5,077; trains 8 and 9 went red on it (about 20 minutes each) before the hand split T-4408; the check makes three git calls a lane and none while every file has 10 KB of room
DOCS: none
## Why not caught
T-4057's check and its test read the sizes of the files in one tree. Nothing modelled the lanes that wait: with one or two lanes waiting the trunk's 2 KB margin was enough, and today fifteen waited at once. The new tests build a branch that adds to a shard and hand the check an accepted brief for it.
## Measurements
files-lib-1.md had 3,178 bytes left and four accepted lanes added 5,077; trains 8 and 9 went red on it (about 20 minutes each) before the hand split T-4408; the check makes three git calls a lane and none while every file has 10 KB of room
## Lessons
- A limit on a shared file has to be checked against what is queued to land, not only what has landed: the queue is where it fills.
## Files touched
- plugin/lib/sampo/selfcheck.py
- plugin/tests/test_selfcheck.py
