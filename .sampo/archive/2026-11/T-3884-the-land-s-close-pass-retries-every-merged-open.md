---
id: T-3884
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-08T07:01:24Z
updated: 2026-11-08T20:49:20Z
builder_model: haiku
base: 3c8735ffb093d7e415296e679605b8148711e5fe
base_tree: 2e10ced241f29d76ad08fe0d22c8f9892dfe82dd
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T12:37:12Z
plan0_scope: []
builder_returned: 2026-11-08T12:49:10Z
lane_stop: merged 2026-11-08T16:56:31Z
lane_verified: 1c61b58851029c504deaa835ba380cf5f83914d8
verified: strong
unproven: [perf-typed]
---
# The land's close pass retries every merged-open task on every land: 2026-11-08 01:01, 37…
## Raw request
> The land's close pass retries every merged-open task on every land: 2026-11-08 01:01, 37 minutes into a land, 32 of ~62 retried (7 closed, 25 left for a hand close again for the same reasons as the land before), so the queued firsts (T-3841, T-3842, T-3847, T-3843, T-3846) waited behind it; remember a refused close per task with its reason, brief hash and lane tip, retry only when one of them changed, and run the trains before the retries
## Interpretation
Reading 1 (chosen): a land re-attempts a merged task's close only when something that could change the answer changed (its brief, its lane tip); an unchanged refusal comes back from a record in a moment, so the trains start within minutes. Reading 2 (ruled out): stop closing leftovers in the land; they still need the land's close once their gaps are filled, and the hand-close lines are how the gaps get named.
## Assumptions (confidence)
## Acceptance criteria
- [x] a close the land refused is not retried by sampo task finish on the next land while the brief and lane tip are unchanged, and is retried once either changes — verify with `nice -n 10 python3 plugin/tests/run.py -k test_a_refused_close_is_remembered`
## Non-goals
## Approach (options → choice → why)
A complete version has: a record per refused close (reason, a hash of the brief, the lane tip) kept on the brief; a land that finds the same hash and tip prints the recorded reason without running sampo task finish; any change to the brief (close fields, evidence, audits) or a new lane commit retries it; the land's summary counts the skipped retries.

1) do less: run the leftover closes after the trains instead of before. likely outcome: trains start at once; fails if: the 60 retries still cost an hour every land.
2) A refusal record on the brief, keyed on its text and the lane tip, read before sampo task finish runs. likely outcome: a refused close costs milliseconds on the next land; fails if: a fix outside the brief and lane (a gate rule changed on main) is not retried until the brief changes (sampo task log on it retries it).
3) Cache in a project file keyed by task. likely outcome: the same; fails if: one more file to keep in step with the briefs.

4) use what exists: the land already reads each brief and its lane tip before the close (lanes.close_from_report, finished_lanes), and briefs keep a Log with timestamps; a "close refused: <reason> @ <brief hash> <tip>" Log line written by the land is the record, read back with the brief it already loads. likely outcome: no new file or field; fails if: the Log line changes the brief hash it keys on (hash the brief without its Log).

Choice 2 with 4 (85%): the record is a Log line, the hash leaves the Log out;: the brief is where the fix lands (fields, evidence, audits), so its text is the right key, and nothing new to keep in step.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test in test_lane_land
2. [x] the refusal record in train._close
3. [x] docs, gates, audits
4. [x] failing test: a refused close is remembered
5. [x] refusal record (Log line, brief hash without Log, lane tip); trains before retries; summary counts skips
## Resume here
## Docs impact
none: an internal land behaviour, no user-facing doc names it
## Verification evidence
- (step 5) `nice -n 10 python3 plugin/tests/run.py -k test_a_refused_close_is_remembered` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Land 1s; cpu 0.9 s) / OK [ran] [tree aa54af5b731e] [world 3c28630d6b] (2026-11-08T12:38:33Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_live test_long test_loop test_louhi_models test_mandate test_map test_mcp test_memory test_metacog test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_steer test_queue_preview test_race test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_robustness test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · test_perf_cost.StepCompact, test_code_worker.Worker.test_a_project_pin_clears_and_here_alone_is_refused, test_code_worker.Worker.test_a_turn_at_a_rate_limit_names_the_limit, test_code_worker.Worker.test_a_worker_claiming_success_without_a_change_is_not_done, test_hooks.PreToolUse.test_a_bare_stdin_reader_is_refused_before_it_hangs, test_hooks.PreToolUse.test_authorized_command_passes, test_live_page.Page.test_modern_is_the_default_a_clean_dashboard_with_the_network_as_hero_in_dark_and_light, test_live_page.Page.test_modern_keeps_the_rail_the_actions_and_the_stream_and_a_pick_switc [ran] [tree a8a84fdec35e] [world 3c28630d6b] (2026-11-08T12:48:12Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py -k test_a_refused_close_is_remembered` → exit 0 · Ran 1 tests in 45.7s (1 jobs, 16 at a time; slowest: Land 3s; cpu 1.5 s) / OK [ran] [tree a8a84fdec35e] [world 3c28630d6b] (2026-11-08T12:48:48Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py -k test_a_refused_close_is_remembered` → exit 0 · Ran 1 tests in 9.0s (1 jobs, 16 at a time; slowest: Land 1s; cpu 1.3 s) / OK [ran] [tree a8a84fdec35e] [world 3c28630d6b] (2026-11-08T12:49:00Z)
- (audit intent) `read 8d19e7281 and 6c809dee6 against the AC: the refusal record is a Log line keyed on the brief hash without the Log and the lane tip, read back by _refused_before before task finish runs` → pass: an unchanged refused close is not retried; a changed brief, a new tip or a 6 h old record retries it; leftovers close after the trains [tree e757a7e13324] (2026-11-08T12:49:40Z)
- (audit edge) `edges: a refusal outside the brief (gate fixed on main) - 6 h expiry added at review; a refusal path that writes the brief - hash taken after the refusal; Log edits - excluded from the hash; malformed timestamp - parse_ts None retries` → pass: each edge retries or skips as intended; the record is one Log line per changed refusal [tree e757a7e13324] (2026-11-08T12:49:40Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py -k test_a_refused_close_is_remembered` → exit 0 · Ran 1 tests in 47.9s (1 jobs, 16 at a time; slowest: Land 1s; cpu 1.5 s) / OK [ran] [tree a8a84fdec35e] [world 3c28630d6b] (2026-11-08T12:50:29Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 20 tests in 53.2s (16 jobs, 16 at a time; slowest: Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 6s, Land.test_lanes_go_through_in_batches 5s, Land.test_each [ran] [tree a8a84fdec35e] [world 3c28630d6b] (2026-11-08T12:51:28Z)
- (audit intent) `read merged diff (train.py _brief_hash, _refused_before, close pass, test_lane_land): a refused close writes a 'land: close refused: why @ briefhash tip' Log line; the next land skips the close when brief (less its Log) and lane tip are unchanged, retries once either changes; skipped closes are counted in the land summary` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:55Z)
- (audit edge) `REFUSAL_TTL_S=6h bounds a refusal caused outside brief and tip (a gate rule fixed on main); brief hash excludes the Log so the refusal line does not invalidate itself; hash is taken after the refusal since the close may touch the brief; unparseable timestamp returns None (retry); newest matching log line only` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:55Z)
- (audit adversary) `sha1 is a 12-char change-detector for the brief text, not a trust boundary; the Log line is regex-parsed with anchored groups, no exec; a forged log line can only suppress a retry for up to 6h` → held, no issues [tree 5c36e2e359fd] (2026-11-08T17:57:56Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py -k test_a_refused_close_is_remembered` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: Land 1s; cpu 1.1 s) / OK [ran] [tree 62cd00da454b] [world 3c28630d6b] (2026-11-08T20:49:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c809dee6)` → as recorded before the merge, after lane tip 6c809dee6 [tree 62cd00da454b] (2026-11-08T20:49:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c809dee6)` → as recorded before the merge, after lane tip 6c809dee6 [tree 62cd00da454b] (2026-11-08T20:49:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6c809dee6)` → as recorded before the merge, after lane tip 6c809dee6 [tree 62cd00da454b] (2026-11-08T20:49:05Z)
## Log
- 2026-11-08T07:01:24Z created
- 2026-11-08T07:01:30Z set priority=urgent
- 2026-11-08T07:02:02Z planned: it has criteria and steps
- 2026-11-08T12:36:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3884.builder.md
- 2026-11-08T12:37:12Z focused
- 2026-11-08T12:37:12Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T12:51:33Z set status=planned
- 2026-11-08T16:56:31Z merged worktree-agent-a9e91978b0f24ae75 in merge train
- 2026-11-08T17:02:16Z verified: the full suite is green on 8cd5af0a9, which contains 1c61b5885
- 2026-11-08T17:57:56Z close-prep: re-audited intent+edge+adversary on the merged diff
- 2026-11-08T20:49:12Z done
- 2026-11-08T20:49:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9e91978b0f24ae75
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- decision 2026-11-05: standing (T-3054 miss): the merge queue puts the lanes the user is waiting to see first (the live page before internals), and while a merge waits fo…
- similar finished tasks took 3–5 steps
## Close fields
CHANGELOG: A land remembers each refused close with its reason, brief hash and lane tip, retries it when either changes or after 6 h, closes merged leftovers after the trains, and counts the skipped retries (T-3884).
TITLE: Land skips unchanged refused closes and trains before retries (T-3884)
DOCS: none: an internal land behaviour, no user-facing doc names it
LESSON: A cache of refusals needs an expiry for causes outside its key, or a fix elsewhere never reaches it.
NUMBERS: none: the 37-minute land with 32 retried closes was not re-measured here
## Measurements
none: the 37-minute land with 32 retried closes was not re-measured here
## Lessons
- A cache of refusals needs an expiry for causes outside its key, or a fix elsewhere never reaches it.
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_land.py
- plugin/lib/fmbenchswe.py
- plugin/lib/fmdockershim.py
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/bench_swe.py
- plugin/lib/sampo/dockershim.py
- plugin/tests/test_bench_swe.py
