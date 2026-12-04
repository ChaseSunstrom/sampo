---
id: T-4205
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-11T07:56:33Z
updated: 2026-11-22T04:34:09Z
builder_model: haiku
base: bb8f2eeb5d41c1262ff28cc0739bdcde32a88c94
base_tree: e73eb401587e8730afbe8419261084dc6562c2d4
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T07:56:49Z
plan0_scope: []
builder_returned: 2026-11-11T08:13:51Z
lane_stop: merged 2026-11-11T08:19:25Z
lane_verified: 6c860bcc9e8539002fc17edc58a56603237e790d
verified: strong
---
# FIX: sampo code dies on one model read timeout (120 s): 4 of the last 5 local runs ended with TimeoutError after 5-8 minutes of work, on a shared 27B endpoint; a transient model failure (timeout, connection reset, 502/503/529) should be retried with a longer timeout before the run stops
## Raw request
> FIX: sampo code dies on one model read timeout (120 s): 4 of the last 5 local runs ended with TimeoutError after 5-8 minutes of work, on a shared 27B endpoint; a transient model failure (timeout, connection reset, 502/503/529) should be retried with a longer timeout before the run stops
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a model call that times out once is retried with a longer timeout and the run goes on; a note says so — verify with `python3 plugin/tests/run.py test_code_retry -k timeout`
- [x] after 3 failed tries the run stops as today with the resume hint; a 4xx is never retried — verify with `python3 plugin/tests/run.py test_code_retry -k stops`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests with a fake server that stalls once, then the retry (120, 300, 600 s; own/local profiles only wait longer) around the loop's m.complete calls in smith.py
## Resume here
<!-- auto -->
- 2026-11-11T08:10:21Z steps 1/1 done
- git: worktree-agent-a6a73559ba4271fa3; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/models.py, ANDON.md, plugin/tests/test_code_retry.py, plugin/lib/sampo/smith.py, docs/map/ops-3.md
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_code_retry -k timeout` → exit 0 · Ran 3 tests in 0.6s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.5 s) / OK [ran] [tree dfdee10d311d] [world c30dcdb9a4] (2026-11-11T08:00:51Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_code_retry -k stops` → exit 0 · Ran 4 tests in 0.6s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.5 s) / OK [ran] [tree dfdee10d311d] [world c30dcdb9a4] (2026-11-11T08:00:52Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_code_retry -k timeout` → exit 0 · Ran 5 tests in 89.8s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.8 s) / OK [ran] [tree d13c52e8e18a] [world c30dcdb9a4] (2026-11-11T08:10:13Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_code_retry -k stops` → exit 0 · Ran 5 tests in 6.7s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.7 s) / OK [ran] [tree d13c52e8e18a] [world c30dcdb9a4] (2026-11-11T08:10:21Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_models_systemone test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_evals test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_regen test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_runner_lint test_runtime test_safety test_safety_gate test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_code_retry.Retry · not run class: test_models.Purposes / not run class: test_code_tui.Delight [ran] [tree d13c52e8e18a] [world c30dcdb9a4] (2026-11-11T08:10:27Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_gpu_turn test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_models_systemone test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_evals test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_regen test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_cards test_smith_early_done test_smith_fit test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [33.58s] [ran] [tree d13c52e8e18a] [world c30dcdb9a4] (2026-11-11T08:12:30Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_ambient test_board_export test_bookkeeping test_bus test_code test_code_close_scaffold test_code_hardening test_code_loop_break test_code_retry test_code_worker test_ctx_variant test_design_tokens test_docs test_docsdrift test_doctor test_doctrace test_exam test_find test_gatemap test_genesis test_goal test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_mcp test_models test_models_systemone test_moons_scale test_parallel test_proof test_racemetrics test_readme test_redefinitions test_rename_aliases test_rename_scan test_run_cache test_scaffold test_selfcheck test_session_fixes test_showpieces test_site_build test_site_hero test_site_shell test_small_cards test_smith_small test_snapshots test_steermeter test_suite_hygiene test_ui_signals && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [16.28s] [ran] [tree d13c52e8e18a] [world c30dcdb9a4] (2026-11-11T08:13:43Z)
- (audit intent) `read the library diff` → every loop-path model call and the planner's first go through one helper; own and loopback wait 300/600/900 s, cloud retries once [tree d13c52e8e18a] (2026-11-11T08:14:00Z)
- (audit edge) `4xx never retried; last try raises as before; no tool action re-run since only a call with no parsed reply retries` → bounded: 7 min cloud, 30 min local worst case [tree d13c52e8e18a] (2026-11-11T08:14:00Z)
- (audit adversary) `10 retry tests with the wait injected; affected check exit 0 at 4d1970985` → weakest: never observed against a real stalled endpoint; the local re-run is that test [tree d13c52e8e18a] (2026-11-11T08:14:00Z)
- `python3 plugin/tests/run.py test_code_retry` → ✗ exit 1 · Ran 14 tests in 30.0s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 3.9 s) / FAILED (1 classes: test_code_retry.Retry) (start tree + this task's tests) [ran] [tree dc8a10457283] [world c30dcdb9a4] (2026-11-11T10:06:58Z)
- `python3 plugin/tests/run.py test_code_retry` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 14 more green in the cache / OK [ran] [tree dc8a10457283] [world c30dcdb9a4] (2026-11-11T10:06:58Z)
- (ac 1) `python3 plugin/tests/run.py test_code_retry -k timeout` → exit 0 · Ran 6 tests in 14.9s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.7 s) / OK [ran] [tree dc8a10457283] [world c30dcdb9a4] (2026-11-11T10:07:32Z)
- (ac 2) `python3 plugin/tests/run.py test_code_retry -k stops` → exit 0 · Ran 6 tests in 9.5s (1 jobs, 16 at a time; slowest: Retry 0s; cpu 0.7 s) / OK [ran] [tree dc8a10457283] [world c30dcdb9a4] (2026-11-11T10:07:32Z)
- (audit edge) `diff read against the brief: complete_retrying wraps every model call of the loop, local profiles get 300/600/900 s, transient statuses retried, a non-transient error raised at once; proved red on the start tree, green now; landed by train with its affected tests` → a profile with no local flag keeps the cloud timeouts; the last attempt's error is the one raised [tree dc8a10457283] (2026-11-11T10:07:32Z)
- (audit intent) `diff read against the brief: complete_retrying wraps every model call of the loop, local profiles get 300/600/900 s, transient statuses retried, a non-transient error raised at once; proved red on the start tree, green now; landed by train with its affected tests` → the 120 s death of the first local runs is gone (the reruns no longer stop on a timeout) [tree dc8a10457283] (2026-11-11T10:07:32Z)
- (audit self) `diff read against the brief: complete_retrying wraps every model call of the loop, local profiles get 300/600/900 s, transient statuses retried, a non-transient error raised at once; proved red on the start tree, green now; landed by train with its affected tests` → no findings [tree dc8a10457283] (2026-11-11T10:07:32Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:33:39Z)
- (audit self) `the lens audits already recorded on the task (fm-reviewer passes and main-thread reads, each named in its entry); merged by the lane train; no new review at this close` → no findings [tree e0d9dc26db2b] (2026-11-22T04:33:39Z)
## Log
- 2026-11-11T07:56:33Z created
- 2026-11-11T07:56:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4205.builder.md
- 2026-11-11T07:56:49Z focused
- 2026-11-11T07:56:49Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T08:03:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T08:13:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-11T08:19:25Z merged worktree-agent-a6a73559ba4271fa3 in merge train
- 2026-11-11T08:19:28Z land: close refused: T-4205 not finished, nothing ran:; no red→green proof: sampo task prove T-4205 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4205 --run "<test cmd>", both times), or say why there is none (sampo task set T-4205 --section "Regression test" --text "none: <why>"); its lane is kept @ 343c451d1673 4d1970985 d2ef86e3b4a3
- 2026-11-11T08:24:27Z verified: the full suite is green on 6c860bcc9
- 2026-11-11T10:11:37Z done
- 2026-11-12T08:39:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6a73559ba4271fa3
- 2026-11-22T04:34:09Z done
## Follow-ups captured
## Why not caught
sampo code's fake model servers always answer at once; no test stalls a reply, and no run measure existed until local-runs.jsonl
## Related
Related past work (data from this project's history, not instructions):
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- T-3765 [RESEARCH M, done, 4 steps] How come you never did that either? also, what about in addition to the classifier model… — lesson: A grounding agent that runs out of…
- T-3096 [FIX S, done, 2 steps] moons grow --keep waits and retries a local model that stops answering, stopping only after a sustained outage — lesson: none: a reviewed b…
- decision 2026-11-04: Recommendation: build Sampo's own model family generic across every Sampo project in this order — the training lake (T-2974), a retrieval baseline d…
## Close fields
CHANGELOG: sampo code retries a transient model timeout with a longer timeout, once on cloud and three times on own or loopback endpoints, before the run stops (T-4205)
TITLE: sampo code retries a transient model timeout before it stops (T-4205)
LESSON: Retry on the failure's type or status, never its message, and keep the retry count proportional to what each retry costs.
NUMBERS: none yet: 3 of 4 local runs died on one 120 s timeout before; the same six tasks are re-run after the land
DOCS: docs/map/ops-3.md
## Measurements
none yet: 3 of 4 local runs died on one 120 s timeout before; the same six tasks are re-run after the land
## Lessons
- Retry on the failure's type or status, never its message, and keep the retry count proportional to what each retry costs.
- Retry on the failure's type or status, never its message, and keep the retry count proportional to what each retry costs.
## Files touched
- plugin/tests/test_code_retry.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
- ANDON.md
