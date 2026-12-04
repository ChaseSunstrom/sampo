---
id: T-5074
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-19T05:14:42Z
updated: 2026-11-22T05:40:26Z
base: b934c5b20657fc357a29b8e6101701b401ebe6bb
base_tree: 06bffca56ea348e4bab6a08450d4dcafb5f5ae7d
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-19T05:14:46Z
plan0_scope: []
lane_stop: merged 2026-11-21T08:52:16Z
lane_verified: 2cd10a2190513ff8358f2b6d33535cc40c60a564
verified: strong
---
# Guard script read leaks its open mark when the budget timer fires at the mark
## Raw request
> Guard script read leaks its open mark when the budget timer fires at the mark
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] ScriptCache passes on 3.12 and 3.14 — verify with `python3 plugin/tests/run.py test_guard_exec_vectors`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test then fix _script_verdict
## Resume here
## Docs impact
none: no map entry names the script-read mark
## Verification evidence
- (audit intent) `fm-reviewer 2026-11-19: read the ScriptCache criterion and the new nested-read test in test_guard_exec_vectors against the diff` → met by trace: the test fails on trunk (marks stays [1]) and passes on the lane; the accept check runs it here [tree 53f7519656a2] (2026-11-19T12:59:13Z)
- (audit edge) `traced each point SIGPROF can raise _OverBudget: before, at and after the append, and the 10x retry` → holds: the leak is closed at the append; the retry ends in too_long and a refusal; one pre-existing tiny window logged [tree 53f7519656a2] (2026-11-19T12:59:13Z)
- (audit adversary) `asked whether the cleanup can leave a script read unclocked, cached or allowed unread` → no bypass: deleting by length removes only this call's marks; a twice-cut read is still refused (fail-closed) [tree 53f7519656a2] (2026-11-19T12:59:14Z)
- (audit operator) `compared the guard's hot path before and after` → one len() and a slice del per script read; no I/O, subprocess or timer added [tree 53f7519656a2] (2026-11-19T12:59:14Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_affected_rules test_agents test_ambient test_away test_bench test_bench_family test_bench_hooks test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_builder test_builder_wide_check test_bus test_check_paths test_cli test_cloned_config test_close_affected test_close_affected_narrow test_close_gates test_close_own_change test_close_reuse_row test_close_step_times test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_context_tax test_contract test_crash_hygiene test_docs test_doctor test_ecosystem test_exam test_fast_equiv test_finish_refusal_round test_firewall test_fits test_flywheel test_foresight test_friction test_funcreview test_genesis test_guard test_guard_cases test_guard_cpu test_guard_debris test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_read_modes test_guard_sampo test_guard_script_scale test_guard_script_size test_guard_state_key test_guard_verb test_guard_writer_index test_hand_close_covered test_headroom test_hooks test_hunks test_judge_home test_judgment test_land_merged test_lane_behaviour_lock test_lane_land test_lanes test_left_out test_library test_mcp test_models test_nice_runs test_night test_parallel test_pass4 test_pause_both test_pause_owner test_perf_bench test_perf_measure_first test_perf_scenario_step test_plan_field_fallback test_plan_multiline_verify test_private_terms test_profile test_prompt_lock test_proof_red_on_unfixed test_prove test_prove_steer test_recover test_redefinitions test_relate test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_robustness test_round_f test_round_g test_run test_safety_gate test_sampo_spelling test_scout test_second test_self_match_wait test_serve test_setup test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_spar test_spec_docs_inline test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_unattended test_usage_age test_user_rules test_verification test_verify_strength test_visibility test_wants_hardening && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm headroom · ✗ exit 1 · Ran 0 tests in 7.3s (0 jobs, 4 at a time; slowest: ; cpu 4.9 s); 25 more green in the cache / OK [ran] [tree 53f7519656a2] [world c30dcdb9a4] (2026-11-20T09:27:28Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_guard_exec_vectors on tree e43445ac2be2 [ran] [tree e43445ac2be2] [world c30dcdb9a4] (2026-11-21T08:52:18Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors` → ✗ exit 1 · Ran 102 tests in 40.1s (9 jobs, 16 at a time; slowest: ScriptReadSpeed 27s, ScriptCache 7s, BuilderCheckConfine 1s; cpu 42.3 s) / FAILED (2 classes: test_guard_exec_vectors.BuilderCheckConfine, test_guard_exec_vectors.ScriptHook) (start tree + this task's tests) [ran] [tree 6d3c0082b51d] [world c30dcdb9a4] (2026-11-22T03:22:35Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · Ran 97 tests in 38.1s (7 jobs, 16 at a time; slowest: ScriptReadSpeed 29s, ScriptCache 7s, BuilderCheckConfine 1s; cpu 39.6 s); 5 more green in the cache / OK [ran] [tree 6d3c0082b51d] [world c30dcdb9a4] (2026-11-22T03:22:35Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors` → ✗ exit 1 · Ran 102 tests in 48.8s (9 jobs, 16 at a time; slowest: ScriptReadSpeed 34s, ScriptCache 7s, BuilderCheckConfine 1s; cpu 44.1 s; waited 34 s of 49 s wall for a slot (69%), 105 s summed over jobs) / FAILED (2 classes: test_guard_exec_vectors.ScriptHook, test_guard_exec_vectors.BuilderCheckConfine) (start tree + this task's tests) [ran] [tree 4d830fee74d7] [world c30dcdb9a4] (2026-11-22T04:12:42Z)
- `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · Ran 1 tests in 16.8s (1 jobs, 16 at a time; slowest: ScriptHook 1s; cpu 8.4 s); 101 more green in the cache / OK [ran] [tree 4d830fee74d7] [world c30dcdb9a4] (2026-11-22T04:12:42Z)
- (step 1) `python3 plugin/tests/run.py test_guard_exec_vectors` → exit 0 · Ran 20 tests in 10.8s (3 jobs, 16 at a time; slowest: ScriptHook 1s, Review 0s, ScriptBudgetEnv 0s; cpu 8.2 s); 82 more green in the cache / OK [ran] [tree 87cafcf63615] [world c30dcdb9a4] (2026-11-22T05:39:58Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 87cafcf63615] [world c30dcdb9a4] (2026-11-22T05:39:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2eb74bc54)` → as recorded before the merge, after lane tip 2eb74bc54 [tree 87cafcf63615] (2026-11-22T05:39:58Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2eb74bc54)` → as recorded before the merge, after lane tip 2eb74bc54 [tree 87cafcf63615] (2026-11-22T05:39:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2eb74bc54)` → as recorded before the merge, after lane tip 2eb74bc54 [tree 87cafcf63615] (2026-11-22T05:39:58Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2eb74bc54)` → as recorded before the merge, after lane tip 2eb74bc54 [tree 87cafcf63615] (2026-11-22T05:39:58Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2eb74bc54)` → as recorded before the merge, after lane tip 2eb74bc54 [tree 87cafcf63615] (2026-11-22T05:39:58Z)
## Log
- 2026-11-19T05:14:42Z created
- 2026-11-19T05:14:46Z focused
- 2026-11-19T05:14:46Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-19T12:59:13Z review nits (LOW): fmguard.py:9581 a SIGPROF at the start of finally after a non-budget exception could leak the mark (pre-existing; set live[0]=False first or disarm before del); the test simulates the raise with a list subclass, not a real signal
- 2026-11-19T12:59:15Z check started on 2eb74bc54 (pid 1485992, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5074.log)
- 2026-11-19T12:59:15Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T13:26:08Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T09:27:28Z its lane's check is red: no failing class recorded (tip 2eb74bc54; no retry until the tip moves)
- 2026-11-21T08:52:16Z merged worktree-agent-a0ed0a30095363194 in merge train
- 2026-11-21T08:52:26Z land: close refused: T-5074 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5074 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5074 --run "<test cmd>", both times), or say why there is none (sampo task set T-5074 --section "Regression test" --text "none: <why>"); its lane … @ e9fa6b748a8b 2eb74bc54 56ca7d691116
- 2026-11-21T11:41:47Z verified: the full suite is green on d0799f2fd, which contains 2cd10a219
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:13:13Z land: close refused: T-5074 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5074 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5074 --run "<test cmd>", both times), or say why there is none (sampo task set T-5074 --section "Regression test" --text "none: <why>"); its lane … @ e9fa6b748a8b 2eb74bc54 c17377dad809
- 2026-11-22T02:47:50Z land: close refused: T-5074 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5074 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5074 --run "<test cmd>", both times), or say why there is none (sampo task set T-5074 --section "Regression test" --text "none: <why>"); its lane … @ e9fa6b748a8b 2eb74bc54 022bffa543a5
- 2026-11-22T05:40:08Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T05:40:13Z done
- 2026-11-22T05:40:22Z committed 19dd796fd (1 file)
- 2026-11-22T05:40:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0ed0a30095363194
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4820 [FIX M, done, 5 steps] FIX: CI red on main 3b427eb9c (run 43849881397): four jobs fail on five causes — lesson: a signal timer set around a read must be disarmed …
- decision 2026-11-16: [costly] Parked T-4820 at a one-way, ambiguous step: test_cargo_disk.TheOldSharedFolder.test_tidy_lists_it_and_apply_removes_it (test_cargo_disk.py:…
- T-4736 [FIX M, done, 4 steps] Guard after T-4686: read-mode opens are reads, map over literals is bound, one rule for argv spawns, the script scan in… — lesson: when a g…
- T-4824 [FIX S, done, 2 steps] FIX: fmguard._script_budget/_script_hard (fmguard.py:7201-7217) take… — lesson: an env-driven timer is validated before it is armed: a valu…
## Close fields
CHANGELOG: The guard's script read undoes its open mark by length inside its try, so a budget timer that fires as the mark is set no longer leaves every later script read counted as nested: unclocked, uncached and never refused (T-5074)
TITLE: Guard script reads: the open mark is undone by length, so the budget timer can't leak it (T-5074)
LESSON: Cleanup that a signal handler can interrupt must restore by a recorded length inside the try, not pop() after it: a raise between the append and the try leaves state that every later call reads as nested
NUMBERS: none: a correctness fix; one len() and a slice del per script read on the guard path
DOCS: none: no map entry names the script-read mark
WHY-NOT-CAUGHT: ScriptCache tested a timer firing inside a read, never at the append itself; the gap shows only on 3.12, where the signal lands at that call
## Measurements
none: a correctness fix; one len() and a slice del per script read on the guard path
## Why not caught
ScriptCache tested a timer firing inside a read, never at the append itself; the gap shows only on 3.12, where the signal lands at that call
## Lessons
- Cleanup that a signal handler can interrupt must restore by a recorded length inside the try, not pop() after it: a raise between the append and the try leaves state that every later call reads as nested
## Files touched
- plugin/tests/test_guard_exec_vectors.py
- plugin/lib/fmguard.py
