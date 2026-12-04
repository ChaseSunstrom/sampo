---
id: T-4276
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T13:31:13Z
updated: 2026-11-11T16:05:31Z
base: f626ca1240cdcb1a281d26d94e68c515ddeabd48
base_tree: b1920c5772915f191dc090020ec9d48ba4603704
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-11T13:42:02Z
plan0_scope: []
lane_stop: merged 2026-11-11T15:49:06Z
verified: strong
unproven: [docs, perf-typed]
lane_verified: c35f3f26806a9e4d98e50a9364c4a61d98bad3b4
---
# A headless replay session (a bench arm, an exam or long-run session) is confined to a quarter of the CPUs, with everything it starts
## Raw request
> A headless replay session (a bench arm, an exam or long-run session) is confined to a quarter of the CPUs, with everything it starts
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the session's process is pinned to the replay CPUs and told that count; fewer than 8 CPUs or no affinity support: left alone — verify with `python3 plugin/tests/run.py test_bench -k cpus`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test in plugin/tests/test_bench.py (the stub records its affinity and PYTHON_CPU_COUNT), then replay_cpus() and the pin in bench._session
## Resume here
## Docs impact
docs/map/ops-2.md (Benchmark bullet)
## Verification evidence
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_budget test_smith_cards test_smith_early_done test_smith_small test_snapshots test_spar test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [22.42s] [ran] [tree c6babfde4b03] [world c30dcdb9a4] (2026-11-11T14:01:05Z)
- (step 1) `python3 plugin/tests/run.py test_bench -k cpus` → exit 0 · Ran 6 tests in 1.1s (1 jobs, 16 at a time; slowest: Cpus 1s; cpu 0.6 s) / OK [ran] [tree c6babfde4b03] [world c30dcdb9a4] (2026-11-11T14:01:20Z)
- (audit self) `read the diff line by line against the criterion; ran the launcher red without -I and green with it; measured a stub session's child on both trees` → no findings: a session's child sees 4 CPUs (12-15), os.cpu_count() 4, nice 10; claude's arguments untouched; a missing claude still reads can't start claude; nothing confined below 8 CPUs or without affinity [tree c6babfde4b03] (2026-11-11T14:01:29Z)
- (audit adversary) `traced every value that reaches the launcher's argv and the exec: the CPU list and nice value are this process's own integers, claude's command is passed as an argv list with no shell, the launcher's code is a constant; planted a sitecustomize on the session's PYTHONPATH` → one finding, fixed in the lane: the launcher imported from the session's environment (PYTHONPATH) until it ran with -I; the test fails without the flag. The priority can only be lowered (max of current and 10) [tree c6babfde4b03] (2026-11-11T14:01:30Z)
- (ac 1) `python3 plugin/tests/run.py test_bench -k cpus` → exit 0 · Ran 6 tests in 1.3s (1 jobs, 16 at a time; slowest: Cpus 0s; cpu 1.0 s) / OK [ran] [tree 980429d586c7] [world c30dcdb9a4] (2026-11-11T15:49:17Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a49418267)` → as recorded before the merge, after lane tip a49418267 [tree 980429d586c7] (2026-11-11T15:49:17Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a49418267)` → as recorded before the merge, after lane tip a49418267 [tree 980429d586c7] (2026-11-11T15:49:17Z)
## Log
- 2026-11-11T13:31:13Z created
- 2026-11-11T13:38:57Z found: the first taskset pass missed two of the replay's suite runs and nice was untouched, so the fix must confine at the session's own start (affinity and nice 19 inherited by everything it starts), not by walking the tree afterwards; design: a tiny launcher (python -c: sched_setaffinity, nice, execvp) in front of the claude command, so there is no race and no preexec_fn
- 2026-11-11T13:41:54Z lane: ~/.claude/foreman.lanes/T-4276 on foreman/T-4276
- 2026-11-11T13:42:02Z focused
- 2026-11-11T13:42:02Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-11T14:45:00Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 278 affected test module(s), failing test_lane_stall.LaneStall; blamed: its diff touches what test_lane_stall tests
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: {'T-0001': 0.016981093088785808} != {}
    - {'T-0001': 0.016981093088785808}
    + {} : cached: the 60 s old answer stands
    
    ----------------------------------------------------------------------
    Ran 1 test in 1.174s
    
    FAILED (failures=1)
    
      failed class: test_lane_stall.LaneStall.test_the_result_is_cached_and_a_bad_threshold_means_the_default
    
    Ran 4879 tests in 314.8s (2532 jobs, 16 at a time; slowest: Rendered 95s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 37s, LeanKindGateHookDelay 37s; cpu 3313.2 s; waited 517 s for a slot); 2036 more green in the cache
    
    FAILED (1 classes: test_lane_stall.LaneStall.test_the_result_is_cached_and_a_bad_threshold_means_the_default)
- 2026-11-11T15:49:06Z merged foreman/T-4276 in merge train
- 2026-11-11T15:49:27Z done
- 2026-11-11T15:49:32Z committed afd4b988e (1 file)
- 2026-11-11T15:49:35Z lane removed: ~/.claude/foreman.lanes/T-4276
- 2026-11-11T16:05:31Z verified: the full suite is green on 60c077fb3, which contains c35f3f268
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2121 [FEATURE L, done, 2 steps] fm find: deterministic language-agnostic finders (untested, docs, deps, sql, slow, flaky, secrets, gates), zero on every clean render (…
- T-2262 [FEATURE M, done, 3 steps] Long-horizon exam (2/3): session arms foreman and plain with planted faults — lesson: A fault-injection harness must log whether each f…
- T-2292 [FEATURE M, done, 3 steps] Parallel exam sessions: fm exam run and fm exam long run take --jobs N for the session arms (foreman, plain, genesis), so the end-of-ru…
- decision 2026-11-01: [cites: user steer 2026-10-31: pause every long-horizon exam run now; run it again only at the end of the whole run (or for one capability if a free…
## Close fields
CHANGELOG: A headless replay session (a bench arm, the stranger, a louhi or long-run arm) runs on the highest quarter of the CPUs at nice 10, with everything it starts, and its Pythons are told that CPU count (T-4276)
TITLE: A headless replay session runs on a quarter of the CPUs at nice 10, with everything it starts (T-4276)
LESSON: A job that replays old code inherits none of the limits newer code has (the shared slot pool, the load gate): the limit has to sit outside the replayed code, on the process that starts it, where everything it starts inherits it.
NUMBERS: a Python started inside a replay session saw os.cpu_count() 16, 16 usable CPUs, nice 0 before; 4, 4 usable (12-15), nice 10 after (measured with a stub claude on both trees, 2026-11-11). During train 7 the nightly session was 27 of 40 runnable processes at a load of 53 to 84 on 16 CPUs; confined by hand the same way, its 130 processes held 4 CPUs.
DOCS: docs/map/ops-2.md (Benchmark bullet)
## Measurements
a Python started inside a replay session saw os.cpu_count() 16, 16 usable CPUs, nice 0 before; 4, 4 usable (12-15), nice 10 after (measured with a stub claude on both trees, 2026-11-11). During train 7 the nightly session was 27 of 40 runnable processes at a load of 53 to 84 on 16 CPUs; confined by hand the same way, its 130 processes held 4 CPUs.
## Lessons
- A job that replays old code inherits none of the limits newer code has (the shared slot pool, the load gate): the limit has to sit outside the replayed code, on the process that starts it, where everything it starts inherits it.
## Files touched
- docs/map/ops-2.md
- plugin/lib/sampo/bench.py
- plugin/tests/test_bench.py
