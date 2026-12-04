---
id: T-3808
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-08T02:22:41Z
updated: 2026-11-08T20:47:44Z
builder_model: haiku
base: 3c8735ffb093d7e415296e679605b8148711e5fe
base_tree: 2e10ced241f29d76ad08fe0d22c8f9892dfe82dd
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T12:37:09Z
plan0_scope: []
builder_returned: 2026-11-08T12:56:33Z
lane_stop: merged 2026-11-08T16:56:31Z
lane_verified: aa8c335b695d1ed4e2fb0d34463a3eeaf19c4a67
verified: strong
---
# Sampo task prove copies every changed file under plugin/tests/ into the start tree as a…
## Raw request
> sampo task prove copies every changed file under plugin/tests/ into the start tree as a test file, including run.py and forkcli.py (the runner and its fork server: code, not tests), so a proof of a run.py change passes on the start tree and reads 'not proved' (T-3757, 2026-11-08); a changed tests-folder file counts as a test file only when it holds a TestCase (or matches test_*.py)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a changed tests-folder file that holds no TestCase and isn't test_*.py (run.py, forkcli.py) stays at its start version in prove's start tree, and a run.py change's own test proves red then green — verify with `nice -n 10 python3 plugin/tests/run.py test_prove -k runner_is_code_not_a_test`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in test_prove with a changed plugin/tests/run.py and its test; fix prove's test-file pick (TESTISH plus a TestCase check)
## Resume here
## Docs impact
none: the change is internal to the prove verb and its test comments
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_prove -k runner_is_code_not_a_test` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: TaskProveRunner 0s; cpu 2.0 s) / FAILED (1 classes: test_prove.TaskProveRunner) [ran] [tree 97d4160d3ebf] [world 3c28630d6b] (2026-11-08T12:38:17Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_prove -k runner_is_code_not_a_test` → exit 0 · (no output) [ran] [tree 4cbfe46567eb] [world 3c28630d6b] (2026-11-08T12:40:57Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_prove -k runner_is_code_not_a_test` → exit 0 · Ran 1 tests in 100.6s (1 jobs, 16 at a time; slowest: TaskProveRunner 0s; cpu 1.0 s) / OK [ran] [tree 4cbfe46567eb] [world 3c28630d6b] (2026-11-08T12:44:50Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_mandate test_map test_mcp test_memory test_metacog test_mint test_mission test_models test_models_systemone test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_steer test_queue_preview test_race test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_alias test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 182 tests across 6 files. [26.79s] [ran] [tree 4cbfe46567eb] [world 3c28630d6b] (2026-11-08T12:56:21Z)
- (audit self) `read 1f58bd87a (cli.task_prove pick, _has_testcase, test_prove runner test, test_diagnosis T-1919 flip); a helper a new test needs now stays at its start version, which the AC asks for; the kept note already tells the user to record the red run by hand then` → pass: run.py-style code in a tests folder stays at its start version, so a runner change can no longer prove itself by a copy [tree e757a7e13324] (2026-11-08T12:56:58Z)
- `nice -n 10 python3 plugin/tests/run.py test_prove -k runner_is_code_not_a_test` → ✗ exit 1 · Ran 1 tests in 23.8s (1 jobs, 16 at a time; slowest: TaskProveRunner 0s; cpu 3.4 s) / FAILED (1 classes: test_prove.TaskProveRunner) (start tree + this task's tests) [ran] [tree 4cbfe46567eb] [world 3c28630d6b] (2026-11-08T12:57:51Z)
- `nice -n 10 python3 plugin/tests/run.py test_prove -k runner_is_code_not_a_test` → exit 0 · Ran 1 tests in 27.3s (1 jobs, 16 at a time; slowest: TaskProveRunner 1s; cpu 0.9 s) / OK [ran] [tree 4cbfe46567eb] [world 3c28630d6b] (2026-11-08T12:57:51Z)
- (audit self) `Read git diff of cli.task_prove / _has_testcase and test_prove, test_diagnosis changes: tests = named-test or holds a TestCase; code files (run.py, forkcli.py) stay at start version, new ones a test imports are copied; summary count excludes kept; runner test red then green` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:23Z)
- (audit adversary) `The sha1( the gate flagged is hashlib.sha1 at cli.py lines 5631 and 6079, pre-existing and outside the diff (short non-security tags). Tried against the new code: _has_testcase opens a changed path under the repo root (names come from git diff), read bounded to 1 MiB, OSError returns False, regex is anchored per line without nested quantifiers so no catastrophic backtracking; a symlinked changed file would only be read, not executed; copies stay inside the temp worktree via os.path.join(wt, f) of repo-relative paths from git` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:23Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_prove -k runner_is_code_not_a_test` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: TaskProveRunner 0s; cpu 0.5 s) / OK [ran] [tree e3be64abbe0c] [world 3c28630d6b] (2026-11-08T20:47:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1f58bd87a)` → as recorded before the merge, after lane tip 1f58bd87a [tree e3be64abbe0c] (2026-11-08T20:47:30Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1f58bd87a)` → as recorded before the merge, after lane tip 1f58bd87a [tree e3be64abbe0c] (2026-11-08T20:47:30Z)
## Log
- 2026-11-08T02:22:41Z created
- 2026-11-08T05:01:03Z another case (T-3841): prove's start tree + 0 test files passed a test that was red before the fix in the same lane; the first lane commit held both test and fix, so the start tree may be that commit, not the lane's branch point
- 2026-11-08T05:12:47Z set priority=urgent
- 2026-11-08T05:17:40Z planned: it has criteria and steps
- 2026-11-08T12:36:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3808.builder.md
- 2026-11-08T12:37:09Z focused
- 2026-11-08T12:37:09Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T16:56:31Z merged worktree-agent-a323b5cdfe3770776 in merge train
- 2026-11-08T17:02:16Z verified: the full suite is green on 8cd5af0a9, which contains aa8c335b6
- 2026-11-08T17:57:23Z close-prep: self + adversary recorded (sha1 hits are pre-existing, not in the diff)
- 2026-11-08T20:47:36Z done
- 2026-11-08T20:47:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a323b5cdfe3770776
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-1919 [FIX M, done, 2 steps] Prove keeps a changed tests-folder file the start tree has at its start version — lesson: A prove fix that keeps files must test the carrie…
- T-3252 [PERFORMANCE L, dropped, 4 steps] PERF: Sampo's work shouldn't eat the whole CPU, and should get faster. Measured…
- decision 2026-10-31: Mission 7 (proof, #6 #10) approach A: grow fm prove into the one proof verb with a kind per domain (--docs, --infra, --migration, --data, --release;…
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: sampo task prove keeps code in a tests folder (run.py, forkcli.py) at its start version, so a runner change's red-to-green proof is no longer passed by a copy (T-3808).
TITLE: Prove leaves code in a tests folder at its start version (T-3808)
DOCS: none: the change is internal to the prove verb and its test comments
LESSON: A test-file pick must classify by what a file is (a named test or a TestCase class), not by the folder it sits in, or code under change gets copied and the red run passes.
NUMBERS: none: a correctness change to the pick
## Measurements
none: a correctness change to the pick
## Lessons
- A test-file pick must classify by what a file is (a named test or a TestCase class), not by the folder it sits in, or code under change gets copied and the red run passes.
## Plan gaps
- failed first: step 1 red test in test_prove with a changed plugin/tests/run.py and its test; fix prove's test-file pick …
## Files touched
- plugin/tests/test_prove.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_diagnosis.py
- plugin/lib/fmbenchswe.py
- plugin/lib/fmdockershim.py
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/bench_swe.py
- plugin/lib/sampo/dockershim.py
- plugin/tests/test_bench_swe.py
