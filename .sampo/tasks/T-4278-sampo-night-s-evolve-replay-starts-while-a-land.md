---
id: T-4278
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T13:38:56Z
updated: 2026-11-22T04:08:24Z
builder_model: haiku
base: f626ca1240cdcb1a281d26d94e68c515ddeabd48
base_tree: b1920c5772915f191dc090020ec9d48ba4603704
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-11T14:05:01Z
plan0_scope: []
builder_returned: 2026-11-11T14:07:43Z
lane_stop: merged 2026-11-11T15:49:06Z
lane_verified: a41329c4db85aa3f1f969a6a984448cea8aa08ed
group: load from concurrent suite runs
verified: strong
unproven: [docs, meaning, perf-typed]
review_tree: c536fea483cc
---
# Sampo night's evolve replay starts while a land's gate runs and both crawl: the night…
## Raw request
> sampo night's evolve replay starts while a land's gate runs and both crawl: the night job waits for (or yields to) a running land and to live builders, and says so in its log; measured 2026-11-11: 27 of 40 runnable processes were the replay's during train 7's gate, load 53 to 84 on 16 CPUs
## Interpretation
Reading 1 (taken): sampo night runs its jobs in order; the ones that start a paid headless session or a test suite (evolve, model lesion, bench versions: any job whose argv starts with evolve or bench) must not start while a land holds its lock (train.landing(p)). Before such a job night waits (poll every 30 s, one stderr line when the wait starts naming the land, one when it ends with the seconds waited), at most NIGHT_LAND_WAIT_S (30 min); past that it skips the job with one line (a skip, not a failure: the night goes on to the next job) and counts it in the summary. Cheap jobs (no session, no suite) run as before. Measured 2026-11-11: fm evolve --target plugin/rules/foreman.md --drop started by the night ran beside train 7; 27 of 40 runnable processes were the replay, load 53 to 84 on 16 CPUs, and both crawled.
Reading 2 (ruled out): stop or pause the night job once it runs; a paid session cut mid-way wastes its spend, and T-4276 already confines a running replay to a quarter of the CPUs. Waiting before the start costs nothing.
## Assumptions (confidence)
## Acceptance criteria
- [x] a heavy night job waits while a land runs and starts when it ends, saying both; a cheap job does not wait — verify with `python3 plugin/tests/run.py test_night -k land`
- [x] past the wait limit the job is skipped and named, the night goes on and exits 0 — verify with `python3 plugin/tests/run.py test_night -k land_limit`
## Non-goals
## Approach (options → choice → why)
1) A wait in the night loop before a heavy job, on train.landing(p), with a limit and a skip; fails if: a land runs all night (then the heavy jobs are skipped and named, which is the right outcome).
2) The land signals the night process to stop; fails if: a paid session is cut mid-way.
3) use what exists: train.landing(p) (the land lock), the night loop in plugin/lib/sampo/night.py (cmd_night, the list of (name, argv, estimate)), tests in plugin/tests/test_night.py; likely outcome: choice 1.
Choice: 1 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_night.py (a fake landing that ends after two polls; one that never ends; the sleep and the limit patched)
2. [x] the wait before heavy jobs in night.py; docs/map sentence beside the night bullet (keep every map line under 2000 characters: put it on its own two-space continuation line)
## Resume here
## Docs impact
docs/map/ops-3.md (the night land wait line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_night -k land` → ✗ exit 1 · Ran 3 tests in 3.5s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 2.9 s) / FAILED (1 classes: test_night.NightLand) [ran] [tree 98a831e6e22f] [world c30dcdb9a4] (2026-11-11T14:05:52Z)
- (step 1) `python3 plugin/tests/run.py test_night -k land` → ✗ exit 1 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / FAILED (1 classes: test_night.NightLand) [ran] [tree 98a831e6e22f] [world c30dcdb9a4] (2026-11-11T14:05:57Z)
- (ac 1) `python3 plugin/tests/run.py test_night -k land` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree 4ce413b47f29] [world c30dcdb9a4] (2026-11-11T14:06:19Z)
- (step 2) `python3 plugin/tests/run.py test_night -k land` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree 4ce413b47f29] [world c30dcdb9a4] (2026-11-11T14:06:19Z)
- (step 2) `python3 plugin/tests/run.py test_night -k land` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree 394f3776c6c0] [world c30dcdb9a4] (2026-11-11T14:07:30Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k land_limit` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree 394f3776c6c0] [world c30dcdb9a4] (2026-11-11T14:07:32Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_restart test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_run_cache test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_budget test_smith_cards test_smith_early_done test_smith_small test_snapshots test_spar test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_verifying.Stale / run.py: stopped at its deadline [ran] [tree b538056ad934] [world c30dcdb9a4] (2026-11-11T14:44:18Z)
- (ac 1) `python3 plugin/tests/run.py test_night -k land` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree b538056ad934] [world c30dcdb9a4] (2026-11-11T14:44:20Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k land_limit` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree b538056ad934] [world c30dcdb9a4] (2026-11-11T14:44:22Z)
- (step 1) `python3 plugin/tests/run.py test_night -k land` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree b538056ad934] [world c30dcdb9a4] (2026-11-11T14:44:23Z)
- (step 2) `python3 plugin/tests/run.py test_night -k NightLand` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree b538056ad934] [world c30dcdb9a4] (2026-11-11T14:44:25Z)
- (ac 1) `python3 plugin/tests/run.py test_night -k land` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree e12e4d6ddd7f] [world c30dcdb9a4] (2026-11-12T07:05:46Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k land_limit` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: NightLand 0s; cpu 0.8 s) / OK [ran] [tree e12e4d6ddd7f] [world c30dcdb9a4] (2026-11-12T07:05:46Z)
- (audit intent) `one fm-reviewer pass on the merged diff (a41329c4d), read against the current tree` → heavy night jobs poll for a running land every 30 s and are skipped past 30 min with a skip entry, not a failure: held [tree e12e4d6ddd7f] (2026-11-12T07:05:46Z)
- (audit edge) `one fm-reviewer pass on the merged diff (a41329c4d), read against the current tree` → low finding, captured in T-4446: the usage and panic stops are not re-run after a wait and each heavy job has its own 30 min, so waits can stack [tree e12e4d6ddd7f] (2026-11-12T07:05:46Z)
- (audit self) `one fm-reviewer pass on the merged diff (a41329c4d), read against the current tree` → no findings [tree e12e4d6ddd7f] (2026-11-12T07:05:46Z)
- (audit adversary) `sampo:fm-reviewer a4cef1eb3901dccea` → approve with nits, 3 findings [tree c536fea483cc] (2026-11-22T04:07:23Z)
- (audit design) `sampo:fm-reviewer a4cef1eb3901dccea` → approve with nits, 0 findings [tree c536fea483cc] (2026-11-22T04:07:23Z)
- (audit self) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: heavy night jobs wait for a running land, bounded at 30 minutes, cheap jobs never wait; tests cover evolve only [tree c536fea483cc] (2026-11-22T04:08:23Z)
- (audit adversary) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: MEDIUM the wait runs after the usage check and each heavy job waits its own 30 minutes, LOW landing() unguarded against OSError; captured to T-5190's follow-ups [tree c536fea483cc] (2026-11-22T04:08:24Z)
- (audit design) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: no UI change in this task's hunks [tree c536fea483cc] (2026-11-22T04:08:24Z)
## Log
- 2026-11-11T13:38:56Z created
- 2026-11-11T14:04:41Z planned: it has criteria and steps
- 2026-11-11T14:04:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4278.builder.md
- 2026-11-11T14:05:01Z focused
- 2026-11-11T14:05:01Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-11T14:07:44Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T14:08:15Z focused
- 2026-11-11T15:49:06Z merged worktree-agent-a3ea7ebf3853e1961 in merge train
- 2026-11-11T16:05:31Z verified: the full suite is green on 60c077fb3, which contains a41329c4d
- 2026-11-12T07:05:57Z done
- 2026-11-12T07:08:54Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3ea7ebf3853e1961
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4267 [PERFORMANCE M, active, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once
- T-4268 [PERFORMANCE M, active, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree
- T-4269 [PERFORMANCE M, planned, 5 steps] Tests cost part C (T-4266): a class known red on the same inputs runs first and the verdict is said at once
- decision 2026-10-23: Gates behind volt's 2-hour cargo test lock: stop our own queued fm check runs and land the drafted tasks first, then one gate covers all of them bef…
## Close fields
CHANGELOG: A night job that replays a session, runs exam arms or bisects with the test suite waits while a sampo lane land runs, and is skipped and named past 30 minutes (T-4278)
TITLE: Night: a heavy job waits while a sampo lane land runs (T-4278)
LESSON: A background job that competes for the CPUs a foreground gate needs should wait for it before starting, and say so; waiting before the start costs nothing, while a paid session cut mid-way wastes its spend.
NUMBERS: baseline 2026-11-11: the night replay started beside train 7 and was 27 of 40 runnable processes at a load of 53 to 84 on 16 CPUs; with the wait the heavy job starts after the land (0 replay processes beside its gate); the wait itself costs one lock probe every 30 s.
DOCS: docs/map/ops-3.md (the night land wait line)
## Measurements
baseline 2026-11-11: the night replay started beside train 7 and was 27 of 40 runnable processes at a load of 53 to 84 on 16 CPUs; with the wait the heavy job starts after the land (0 replay processes beside its gate); the wait itself costs one lock probe every 30 s.
## Lessons
- A background job that competes for the CPUs a foreground gate needs should wait for it before starting, and say so; waiting before the start costs nothing, while a paid session cut mid-way wastes its spend.
## Plan gaps
- failed first: step 1 red tests in plugin/tests/test_night.py (a fake landing that ends after two polls; one that never e…
## Files touched
- plugin/tests/test_night.py
- plugin/lib/sampo/night.py
- docs/map/ops-3.md
