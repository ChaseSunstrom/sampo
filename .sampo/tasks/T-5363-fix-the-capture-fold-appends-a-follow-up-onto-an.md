---
id: T-5363
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/triggers.py, plugin/tests/test_discovered_fold.py, CHANGELOG.md, docs/map]
depends_on: []
source: discovered
created: 2026-11-19T13:37:11Z
updated: 2026-11-22T05:47:39Z
builder_model: haiku
base: b934c5b20657fc357a29b8e6101701b401ebe6bb
base_tree: 06bffca56ea348e4bab6a08450d4dcafb5f5ae7d
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-19T13:48:51Z
plan0_scope: [plugin/lib/sampo/triggers.py, plugin/tests/test_discovered_fold.py, CHANGELOG.md, docs/map]
builder_returned: 2026-11-19T14:28:36Z
accepted_at: 1795176302.9
lane_stop: merged 2026-11-21T08:52:16Z
lane_verified: 740abcea9802c39c66e3f6c5b5ce577b36229452
inferred_deps: [T-5359]
inferred_why: T-5359: named in its request
group: capture fold misrouting
verified: strong
unproven: [meaning]
---
# FIX: the capture fold appends a follow-up onto an open task whose lane has already…
## Raw request
> FIX: the capture fold appends a follow-up onto an open task whose lane has already merged (lane_stop: merged, waiting for lane land --merged to close it) or is held by a builder: triggers._place picks it by scope, the builder never sees the line, and the close gate (follow_gaps) then refuses that task's close until someone settles it by hand. Seen 2026-11-19: a T-5359 review follow-up naming core.py went onto T-4980 (merged in train 7, closing). Fix: _place skips a host with a lane (lane_stop merged, or a live lane) so the item files as its own task; test both cases
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a capture naming a file in the scope of an open task whose lane has merged (lane_stop merged) or whose lane a builder holds files as its own task, not onto that task's follow-ups — verify with `python3 plugin/tests/run.py test_discovered_fold -k lane`
- [x] a capture naming a file in an open task's scope with no lane is still appended to its follow-ups as before — verify with `python3 plugin/tests/run.py test_discovered_fold`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red: two tests in the fold's test module (a merged-lane host, a live-lane host) and one for the no-lane host
2. [x] triggers._place: skip a candidate host with a lane (meta lane set and lane_stop merged, or a lane still open)
## Resume here
## Docs impact
none: internal placement rule, no documented behaviour changed.
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 37 tests in 16.3s (1 jobs, 8 at a time; slowest: Fold 7s; cpu 9.7 s) / OK [ran] [tree 5a2a4e0a3361] [world c30dcdb9a4] (2026-11-19T13:49:52Z)
- (audit intent) `read the 37-line diff (triggers._in_lane, the _place candidate filter) against both criteria and the three new tests` → met: an open task with meta lane set, or lane_stop starting merged, is no longer an append host; a lane-less host in scope still takes the append; the near-match fold (log only) is unchanged [tree 5a2a4e0a3361] (2026-11-19T14:29:25Z)
- (audit edge) `a stale lane key with the folder gone, under= naming a lane host, a held lane vs a merged one` → a stale lane key skips the host (the safe side: the item files as its own task); under= no longer forces an append onto a lane host, so a --task report on a merged task files separately; both are in the brief's intent [tree 5a2a4e0a3361] (2026-11-19T14:29:25Z)
- (audit operator) `cost of the extra meta reads in _place per capture` → two dict lookups per open brief already loaded by load_briefs: no new IO; captures are a few hundred a day [tree 5a2a4e0a3361] (2026-11-19T14:29:25Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_restart test_affected_rules test_agents test_ahead test_ambient test_away test_bench test_bench_family test_bench_hooks test_bench_under test_big_tiers test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_builder test_builder_mark test_builder_wide_check test_bus test_check_paths test_cli test_cli_ergonomics test_cloned_config test_close_affected test_close_affected_narrow test_close_gates test_close_own_change test_close_reuse_row test_close_step_times test_code test_code_bench test_code_bytecode test_code_carry test_code_close_scaffold test_code_envelope test_code_fakes test_code_gate test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_skills test_code_truncation test_code_tui test_code_window test_code_worker test_code_write_hygiene test_concerns test_context_tax test_contract test_core test_crash_hygiene test_demo test_discovered_fold test_docs test_doctor test_doctor_fix test_drill test_ecosystem test_exam test_fast_equiv test_finish_refusal_round test_firewall test_foresight test_foresight_drop_field test_funcreview test_genesis test_guard test_guard_cases test_guard_diff test_guard_evasions test_guard_exec_vectors test_guard_hardening test_guard_latency test_guard_overrefusal test_guard_pipes test_guard_sampo test_guard_script_size test_guard_state_key test_guard_writer_index test_hand_close_covered test_headroom test_help test_hooks test_hunks test_ideas test_judge_home test_judgment test_land_merged test_land_ship test_lane_behaviour_lock test_lane_land test_lanes test_ledger_kinds_guard test_left_out test_library test_mcp test_misses_why test_models test_nice_runs test_night test_nudges test_outcomes test_outside test_parallel test_pass4 test_pause_both test_pause_owner test_perf_bench test_perf_measure_first test_perf_scenario_step test_plan_field_fallback test_plan_multiline_verify test_private_terms test_profile test_prompt_lock test_proof_red_on_unfixed test_prove test_prove_lane test_prove_steer test_rank test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_replan test_repro test_resilience test_rewind test_risk test_robustness test_roles test_round_f test_round_g test_rules_headroom test_run test_runtime test_safety_gate test_sampo_spelling test_scout test_second test_selfcheck test_serve test_setup test_smith_adversary test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_focus_refusal test_smith_lib test_smith_look test_smith_parse test_smith_repair test_smith_small test_smith_speed_up_plan test_smith_survey test_smith_tool_detour test_smith_unprovable test_smith_unproven test_smith_verify test_spar test_spec_docs_inline test_speed_promises test_stale test_suite_hygiene test_sync test_task_reads test_tidy test_tool_proof test_tool_taint test_train_beside_focus test_train_ship_order test_triggers test_ui test_ui_signals test_unattended test_usage_age test_user_rules test_verification test_verify_strength test_visibility test_wants_hardening test_which && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [25.23s] [ran] [tree 5a2a4e0a3361] [world c30dcdb9a4] (2026-11-20T12:05:02Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold -k lane` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_discovered_fold on tree e43445ac2be2 [ran] [tree e43445ac2be2] [world c30dcdb9a4] (2026-11-21T08:52:19Z)
- (ac 2) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_discovered_fold on tree e43445ac2be2 [ran] [tree e43445ac2be2] [world c30dcdb9a4] (2026-11-21T08:52:19Z)
- `python3 plugin/tests/run.py test_discovered_fold -k lane` → ✗ exit 1 · Ran 3 tests in 7.2s (3 jobs, 16 at a time; slowest: Fold.test_a_host_whose_lane_has_merged_gets_no_follow_up_the_item_files_as_its_own_task 0s, Fold.t … ne_gets_no_follow_up_the_item_files_as_its_own_task 0s, Fold.test_a_host_with_no_lane_still_gets_the_follow_up 0s; cpu 5.4 s) / FAILED (3 classes: test_discovered_fold.Fold.test_a_host_whose_lane_has_merged_gets_no_follow_up_the_item_files_as_its_own_task, test_discovered_fold.Fold.test_a_host_with_no_lane_still_gets_the_follow_up, test_discovered_fold.Fold.test_a_host_a_builder_holds_in_a_lane_gets_no_follow_up_the_item_files_as_its_own_task) (start tree + this task's tests) [ran] [tree 3d7b8b33805f] [world c30dcdb9a4] (2026-11-22T03:26:32Z)
- `python3 plugin/tests/run.py test_discovered_fold -k lane` → exit 0 · Ran 3 tests in 2.2s (3 jobs, 16 at a time; slowest: Fold.test_a_host_whose_lane_has_merged_gets_no_follow_up_the_item_files_as_its_own_task 0s, Fold.test_a_host_a_builder_holds_in_a_lane_gets_no_follow_up_the_item_files_as_its_own_task 0s, Fold.test_a_host_with_no_lane_still_gets_the_follow_up 0s; cpu 1.7 s) / OK [ran] [tree 3d7b8b33805f] [world c30dcdb9a4] (2026-11-22T03:26:32Z)
- `python3 plugin/tests/run.py test_discovered_fold -k lane` → ✗ exit 1 · Ran 3 tests in 9.9s (3 jobs, 16 at a time; slowest: Fold.test_a_host_a_builder_holds_in_a_lane_gets_no_follow_up_the_item_files_as_its_own_task 0s, Fo … ed_gets_no_follow_up_the_item_files_as_its_own_task 0s, Fold.test_a_host_with_no_lane_still_gets_the_follow_up 0s; cpu 5.6 s) / FAILED (3 classes: test_discovered_fold.Fold.test_a_host_whose_lane_has_merged_gets_no_follow_up_the_item_files_as_its_own_task, test_discovered_fold.Fold.test_a_host_with_no_lane_still_gets_the_follow_up, test_discovered_fold.Fold.test_a_host_a_builder_holds_in_a_lane_gets_no_follow_up_the_item_files_as_its_own_task) (start tree + this task's tests) [ran] [tree 227e5462ab51] [world c30dcdb9a4] (2026-11-22T04:25:18Z)
- `python3 plugin/tests/run.py test_discovered_fold -k lane` → exit 0 · Ran 3 tests in 4.3s (3 jobs, 16 at a time; slowest: Fold.test_a_host_a_builder_holds_in_a_lane_gets_no_follow_up_the_item_files_as_its_own_task 1s, Fold.test_a_host_whose_lane_has_merged_gets_no_follow_up_the_item_files_as_its_own_task 1s, Fold.test_a_host_with_no_lane_still_gets_the_follow_up 0s; cpu 1.7 s) / OK [ran] [tree 227e5462ab51] [world c30dcdb9a4] (2026-11-22T04:25:18Z)
- (step 1) `python3 plugin/tests/run.py test_discovered_fold -k lane` → exit 0 · Ran 3 tests in 22.9s (3 jobs, 16 at a time; slowest: Fold.test_a_host_whose_lane_has_merged_gets_no_follow_up_the_item_files_as_its_own_task 1s, Fold.test_a_host_with_no_lane_still_gets_the_follow_up 1s, Fold.test_a_host_a_builder_holds_in_a_lane_gets_no_follow_up_the_item_files_as_its_own_task 1s; cpu 1.8 s; waited 20 s of 23 s wall for a slot (88%), 60 s summed over jobs) / OK [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:53:14Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:53:14Z)
- (audit self) `the lens audits already recorded on the task (fm-reviewer passes and main-thread reads, each named in its entry); merged by the lane train; no new review at this close` → no findings [tree e0d9dc26db2b] (2026-11-22T04:53:14Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7828d6d00996] [world c30dcdb9a4] (2026-11-22T05:47:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2d35c619d)` → as recorded before the merge, after lane tip 2d35c619d [tree 7828d6d00996] (2026-11-22T05:47:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2d35c619d)` → as recorded before the merge, after lane tip 2d35c619d [tree 7828d6d00996] (2026-11-22T05:47:18Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2d35c619d)` → as recorded before the merge, after lane tip 2d35c619d [tree 7828d6d00996] (2026-11-22T05:47:18Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2d35c619d)` → as recorded before the merge, after lane tip 2d35c619d [tree 7828d6d00996] (2026-11-22T05:47:18Z)
## Log
- 2026-11-19T13:37:11Z created
- 2026-11-19T13:48:05Z planned: it has criteria and steps
- 2026-11-19T13:48:25Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_discovered_fold -k lane`
- 2026-11-19T13:48:26Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_discovered_fold`
- 2026-11-19T13:48:27Z set scope=['plugin/lib/sampo/triggers.py', 'plugin/tests/test_discovered_fold.py', 'CHANGELOG.md', 'docs/map']
- 2026-11-19T13:48:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5363.builder.md
- 2026-11-19T13:48:51Z focused
- 2026-11-19T13:48:51Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-19T14:28:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T14:29:25Z check started on 2d35c619d (pid 4143983, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5363.log)
- 2026-11-19T14:29:25Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T14:58:33Z repo-shape modules green on 2d35c619d: the check runs the rest without the classes
- 2026-11-19T14:58:35Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-20T07:53:43Z batch check of 4 lanes was red on 2d35c619d: each lane is checked alone in turn
- 2026-11-20T12:05:02Z check green on 2d35c619d
- 2026-11-21T08:52:16Z merged worktree-agent-a85388bde56d95be4 in merge train
- 2026-11-21T08:52:34Z land: close refused: T-5363 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5363 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5363 --run "<test cmd>", both times), or say why there is none (sampo task set T-5363 --section "Regression test" --text "none: <why>"); its lane … @ ba5627d6644a 2d35c619d 56ca7d691116
- 2026-11-21T11:41:48Z verified: the full suite is green on d0799f2fd, which contains 740abcea9
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:15:55Z land: close refused: T-5363 not finished, nothing ran: 2 things missing; T-5363: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; no red→green proof: sampo task prove T-5363 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task ev… @ ba5627d6644a 2d35c619d c17377dad809
- 2026-11-22T03:00:31Z land: close refused: T-5363 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5363 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5363 --run "<test cmd>", both times), or say why there is none (sampo task set T-5363 --section "Regression test" --text "none: <why>"); its lane … @ ba5627d6644a 2d35c619d 022bffa543a5
- 2026-11-22T05:47:21Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T05:47:26Z done
- 2026-11-22T05:47:35Z committed 8b461820c (1 file)
- 2026-11-22T05:47:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a85388bde56d95be4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-4743-review2: Verdict: approve with fixes.** Both earlier blockers are fixed. Two small loss paths remain (bulk `--done`, batch close), plus a lost-text path …
- research T-4743-review: return to builder
- research T-4865-review: Verdict:** approve with nits. [stale: docs/map/files-lib-6.md, plugin/tests/run.py changed since it was written]
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_board_export.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_bu…
## Close fields
CHANGELOG: A capture naming a file in an open task's scope no longer appends onto a task whose lane has merged or is held by a builder; it files as its own task, so the close gate isn't left refusing a follow-up no builder saw (T-5363).
TITLE: Captures skip hosts with a lane when appending follow-ups (T-5363)
LESSON: A rule that picks a host for work must check whether the host is still reachable by whoever would act on it; a task whose lane has merged or is held is not.
NUMBERS: none: a placement-rule fix with no metric.
DOCS: none: internal placement rule, no documented behaviour changed.
WHY-NOT-CAUGHT: none: no test covered a lane-holding host in the append path, since the fold tests only used lane-less tasks.
## Measurements
none: a placement-rule fix with no metric.
## Why not caught
none: no test covered a lane-holding host in the append path, since the fold tests only used lane-less tasks.
## Lessons
- A rule that picks a host for work must check whether the host is still reachable by whoever would act on it; a task whose lane has merged or is held is not.
## Files touched
- plugin/tests/test_discovered_fold.py
- plugin/lib/sampo/triggers.py
