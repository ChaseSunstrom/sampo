---
id: T-4426
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T01:14:44Z
updated: 2026-11-12T05:51:23Z
builder_model: haiku
base: 4695b9f89539f7895dc49d96ed277d4438b7cd8d
base_tree: d7df6c6f521f406b47f0dbc58ad1178742d139e1
predict_minutes: 43
predict_attempts: 1
plan0_at: 2026-11-12T04:14:55Z
plan0_scope: []
builder_returned: 2026-11-12T04:37:03Z
accepted_at: 1794458237.9
lane_stop: merged 2026-11-12T05:10:41Z
lane_verified: 72ee7a6e987bbf444f62d9667147a0da8c5f60f7
verified: strong
unproven: [docs]
---
# FIX: sampo code leaves a project worse than it found it: an edit that makes a file…
## Raw request
> FIX: sampo code leaves a project worse than it found it: an edit that makes a file unparsable is accepted without a word (hard exam pilot1: the last four edits of 188 left tests/support.py with an IndentationError and every test of the project erroring), and a run that stops at its turn limit leaves that tree as its result
## Interpretation
1) sampo code never leaves a project worse than it found it without saying so: an edit or write that leaves a file unparsable is answered with the parser's line and message in the same turn, a step's done is refused while a file this run changed does not parse, and a run that stops unfinished (turn limit, time, an error) with such a file is put back to the last state in which every file it changed parsed, the dropped changes kept as a patch. 2) Ruled out: refusing the unparsable edit itself. A change sometimes takes two edits with a broken state between them, and a refused edit with no visible effect is what makes a small model loop (T-4380's cut replies, the three-times notes). Evidence (hard exam pilot1, 2026-11-11, ~/.cache/claude-ops/exam2/runs/pilot1/smith-jarvis/sec-team-files/events.jsonl): actions 181 to 186 of 188 edited tests/support.py, each answered ok; the file ended with an IndentationError at line 75, every test module of the project errored on import, the run stopped at its 200th turn two actions later and that tree was its result.
## Assumptions (confidence)
## Acceptance criteria
- [x] an edit or write that leaves a Python, JSON, JS, shell or TOML file unparsable when it parsed before (or is new) returns the action's result with the parser's line and message and the words that the file no longer parses; an edit that keeps it parsable, and an edit to a file that did not parse before, return what they return today — verify with `python3 plugin/tests/run.py test_smith_parse -k parse`
- [x] done is refused while a file this run changed does not parse, naming each file and line; once they parse it is accepted — verify with `python3 plugin/tests/run.py test_smith_parse -k done`
- [x] a run that stops unfinished with an unparsable file it changed restores the files it changed to the last step-end snapshot (the start when no step ended), leaves the dropped difference as a patch in the run's state folder, and its end event and stats name the files and the patch; a run that stops with everything parsable restores nothing — verify with `python3 plugin/tests/run.py test_smith_parse -k restore`
- [x] the local agent's existing suites stay green and the behaviour is in the help text or the map — verify with `python3 plugin/tests/run.py test_code_write_hygiene test_smith_carry test_smith_early_done test_code_loop_break test_docs`
## Non-goals
No test run after each edit (the keep check of T-4425 does that per step). No formatter or linter. No restore when the run finished its steps: then the verify commands and the close decide. No restore of files the run did not change.
## Approach (options → choice → why)
Choice 1 on 4 (85%).
1) build: a parse check after each edit and write, by the file's kind with what the machine has (Python: compile(); JSON: json.loads; .js, .mjs, .cjs: node --check when node is there; shell: bash -n; TOML: tomllib): a file that parsed before (or is new) and does not after gets the parser's line and message appended to the action's result and is counted; a done with such a file open is refused with the list; at each step's end with nothing unparsable the harness records a snapshot (a git stash-style commit object under a ref of the run, no change to the tree or the index); a run that stops unfinished with unparsable files restores the files it changed from the last snapshot, writes the dropped difference as a patch in the run's state folder, and its end event says both. fails if: a parser disagrees with the project's toolchain (a newer syntax): the check only reports a file that parsed before and does not now, so a file it could never parse is never held against the run; likely outcome: the model fixes the break in its next turn, and a stopped run leaves a tree that imports.
2) use what exists: the write-hygiene checks (test_code_write_hygiene) and the guard look at what is written and where, not whether the result parses; the verify commands catch a break only at the end, after the turns are spent. fails if: the break comes in the last turns, as it did; likely outcome: unchanged.
3) build: refuse the edit that breaks the parse. fails if: the change needs two edits, or the model repeats the refused edit; likely outcome: loops.
4) do less: say at the end which files do not parse. fails if: the run is out of turns by then, which is the case that was seen.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_smith_parse.py with the scripted fake model the other smith tests use: the parse message per kind, done refused, the snapshot and the restore at a turn-limit stop with its patch
2. [x] smith.py: the parse check by file kind and its use in the edit and write actions and in done; the count in the stats
3. [x] smith.py: the step-end snapshot and the restore on an unfinished stop, the patch file, the end event; help text and docs/map
## Resume here
<!-- auto -->
- 2026-11-12T04:19:57Z step 1/3: red tests in plugin/tests/test_smith_parse.py with the scripted fake model the other smith tests use: the parse message per kind, done refused, the snapshot and the restore at a turn-limit stop with its patch
- git: worktree-agent-af02e8569db12fc99; 2 uncommitted: plugin/lib/sampo/smith.py, plugin/tests/test_smith_parse.py
- touched since last checkpoint: plugin/tests/test_smith_parse.py, plugin/lib/sampo/smith.py
## Docs impact
docs/map/ops-3.md bullet, `smith.py` module docstring and `EVENTS
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_smith_parse -k parse` → exit 0 · Ran 13 tests in 5.7s (12 jobs, 16 at a time; slowest: ParseDone 3s, Restore.test_restore_a_run_that_finished_its_steps_restores_nothing 2s, Parse.test_parse_a_write_that_does_not_parse_gets_the_parser [ran] [tree 93a7a55f14f4] [world c30dcdb9a4] (2026-11-12T04:24:01Z)
- (step 2) `python3 plugin/tests/run.py test_smith_parse -k done` → exit 0 · Ran 2 tests in 2.7s (1 jobs, 16 at a time; slowest: ParseDone 2s; cpu 2.6 s) / OK [ran] [tree 93a7a55f14f4] [world c30dcdb9a4] (2026-11-12T04:24:04Z)
- (step 3) `python3 plugin/tests/run.py test_smith_parse -k restore` → exit 0 · Ran 5 tests in 2.9s (5 jobs, 16 at a time; slowest: Restore.test_restore_a_run_that_finished_its_steps_restores_nothing 2s, Restore.test_restore_with_no_step_ended_the_files_go_back_to_the_start 1s, R [ran] [tree 93a7a55f14f4] [world c30dcdb9a4] (2026-11-12T04:24:08Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_swe test_bench_tbench test_bench_under test_big_plan test_big_tiers test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_bytecode test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_plan_scaffold test_code_planner test_code_reason test_code_restart test_code_retry test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_concerns test_concerns_order test_conflict_history test_contract test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_exam_think test_execution test_find test_finish_proved test_finish_reuse test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_gatemap test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_inbox_spec test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_land_ship test_lane_accept_audit test_lane_guard_agent test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_misses_why test_mission test_models test_moons_scale test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_oracle test_orchestration test_outbound test_outcome_probes test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_profile test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_retired_models test_reviewer_findings test_risk test_robustness test_roles test_round_f test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_served_context test_session_care test_session_fixes test_settings_power test_settings_room test_settings_safety test_ship test_ship_next test_showpieces test_site test_site_build test_site_hero test_site_shell test_skillroute test_small_cards test_smith_budget test_smith_cards test_smith_carry test_smith_commit_scope test_smith_early_done test_smith_fit test_smith_parse test_smith_record test_smith_small test_smith_think test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_steermeter test_subdir_matrix test_suite_hygiene test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_taste_ledger test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && (cd mods/foreman-ui && ~/.local/bin/claude plugin test .) && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 0 tests in 6.1s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 24 more green in the cache / OK [ran] [tree 93a7a55f14f4] [world c30dcdb9a4] (2026-11-12T04:36:51Z)
- (audit intent) `read the builder's report against the four criteria and the diff of smith.py (parse_problem, parse_after, parse_refusal, snapshot, unwind, put_back)` → pass: each criterion has its own test selector and evidence; restore runs once, keeps a patch, never hides the stop [tree 93a7a55f14f4] (2026-11-12T04:37:16Z)
- (audit adversary) `read unwind/put_back for data loss` → pass with notes: snapshot is in memory (a killed run restores nothing: acceptable, nothing is lost either); JS path untested without node; refused-done carry can run long (captured) [tree 93a7a55f14f4] (2026-11-12T04:37:17Z)
- `python3 plugin/tests/run.py test_smith_parse` → ✗ exit 1 · Ran 13 tests in 6.6s (3 jobs, 16 at a time; slowest: Parse 4s, Restore 3s, ParseDone 2s; cpu 11.7 s) / FAILED (3 classes: test_smith_parse.Parse, test_smith_parse.Restore, test_smith_parse.ParseDone) (start tree + this task's tests) [ran] [tree 93ec836b28e5] [world c30dcdb9a4] (2026-11-12T05:42:21Z)
- `python3 plugin/tests/run.py test_smith_parse` → exit 0 · Ran 0 tests in 0.8s (0 jobs, 16 at a time; slowest: ; cpu 0.7 s); 13 more green in the cache / OK [ran] [tree 93ec836b28e5] [world c30dcdb9a4] (2026-11-12T05:42:21Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_parse -k parse` → exit 0 · Ran 13 tests in 3.7s (3 jobs, 16 at a time; slowest: Parse 3s, Restore 3s, ParseDone 2s; cpu 8.0 s) / OK [ran] [tree 93ec836b28e5] [world c30dcdb9a4] (2026-11-12T05:42:52Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_parse -k done` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: ParseDone 2s; cpu 2.0 s) / OK [ran] [tree 93ec836b28e5] [world c30dcdb9a4] (2026-11-12T05:42:52Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_parse -k restore` → exit 0 · Ran 5 tests in 3.7s (1 jobs, 16 at a time; slowest: Restore 3s; cpu 3.5 s) / OK [ran] [tree 93ec836b28e5] [world c30dcdb9a4] (2026-11-12T05:42:52Z)
- (ac 4) `python3 plugin/tests/run.py test_code_write_hygiene test_smith_carry test_smith_early_done test_code_loop_break test_docs` → exit 0 · Ran 40 tests in 13.7s (13 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s, Site 2s; cpu 14. [ran] [tree 93ec836b28e5] [world c30dcdb9a4] (2026-11-12T05:42:52Z)
- (audit intent) `builder report against the criteria; restore routine read; red-green proof recorded` → the three behaviours each have a test and evidence [tree 93ec836b28e5] (2026-11-12T05:42:52Z)
- (audit adversary) `builder report against the criteria; restore routine read; red-green proof recorded` → restore runs once, keeps a patch, never hides the stop; killed run restores nothing but loses nothing [tree 93ec836b28e5] (2026-11-12T05:42:52Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_parse -k parse` → exit 0 · Ran 13 tests in 4.1s (3 jobs, 16 at a time; slowest: Parse 4s, Restore 3s, ParseDone 2s; cpu 8.7 s) / OK [ran] [tree cc3a5df23280] [world c30dcdb9a4] (2026-11-12T05:44:32Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_parse -k done` → exit 0 · Ran 2 tests in 58.6s (1 jobs, 16 at a time; slowest: ParseDone 54s; cpu 3.2 s) / OK [ran] [tree cc3a5df23280] [world c30dcdb9a4] (2026-11-12T05:44:32Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_parse -k restore` → exit 0 · Ran 5 tests in 12.6s (1 jobs, 16 at a time; slowest: Restore 10s; cpu 4.9 s) / OK [ran] [tree cc3a5df23280] [world c30dcdb9a4] (2026-11-12T05:44:32Z)
- (ac 4) `python3 plugin/tests/run.py test_code_write_hygiene test_smith_carry test_smith_early_done test_code_loop_break test_docs` → exit 0 · Ran 32 tests in 32.8s (12 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, Stats 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 18 [ran] [tree cc3a5df23280] [world c30dcdb9a4] (2026-11-12T05:44:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d6036792)` → as recorded before the merge, after lane tip 7d6036792 [tree cc3a5df23280] (2026-11-12T05:44:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d6036792)` → as recorded before the merge, after lane tip 7d6036792 [tree cc3a5df23280] (2026-11-12T05:44:32Z)
## Log
- 2026-11-12T01:14:44Z created
- 2026-11-12T01:17:11Z planned: it has criteria and steps
- 2026-11-12T01:17:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4426.builder.md
- 2026-11-12T04:14:55Z focused
- 2026-11-12T04:14:55Z predicted from its closes: 43 min, 1 attempt(s)
- 2026-11-12T04:37:04Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-12T05:10:41Z merged worktree-agent-af02e8569db12fc99 in merge train
- 2026-11-12T05:10:44Z land: close refused: T-4426 not finished, nothing ran:; no red→green proof: sampo task prove T-4426 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4426 --run "<test cmd>", both times), or say why there is none (sampo task set T-4426 --section "Regression test" --text "none: <why>"); its lane is kept @ 9fd204bc2f33 7d6036792 eafd9aeb3dcf
- 2026-11-12T05:18:49Z verified: the full suite is green on 72ee7a6e9
- 2026-11-12T05:43:10Z done
- 2026-11-12T05:51:09Z done
- 2026-11-12T05:51:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af02e8569db12fc99
## Follow-ups captured
## Risks
T-4425 changes the same file (smith.py: _plan, _drive); this task touches the edit and write actions, done, and the stop path: keep the diff to those. node --check costs a process per edit: only for JS files, with a 10 s cap, skipped when node is missing. The snapshot must not touch the index or the work tree (git stash create or a commit-tree on a temporary index) and must hold untracked files the run created.
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- T-4380 [FIX M, active, 3 steps] FIX: sampo code burns its turn cap with most of its deadline left: (1) a reply cut…
- decision 2026-11-11: [confidence: 70%] Thinking off becomes sampo code's default arm for local profiles (T-4297), after T-4290 and T-4291 land and the same-seed exam is …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: sampo code now says when an edit leaves a Python, JSON, JS, shell or TOML file unparsable, refuses done while one stands, and puts the files it changed back to the last finished step when a run stops with one (T-4426).
TITLE: sampo code never leaves an unparsable file without a word, and restores on an unfinished stop (T-4426)
LESSON: A run's own edits can break the project silently; the cheap per-file parse check at the point of edit, and again at done, catches it before the whole test suite errors.
NUMBERS: none: behaviour change, not a metric
DOCS: docs/map/ops-3.md bullet, `smith.py` module docstring and `EVENTS
WHY-NOT-CAUGHT: the toy exam never left a broken file at the turn limit; the hard exam (T-4419) did on its first local run, and is the check that catches this now
## Why not caught
the toy exam never showed it (no documents to survey, no broken file left at the turn limit); the hard exam (T-4419) did on its first local run and is the check that catches it now
## Measurements
none: behaviour change, not a metric
## Lessons
- A run's own edits can break the project silently; the cheap per-file parse check at the point of edit, and again at done, catches it before the whole test suite errors.
- A run's own edits can break the project silently; the cheap per-file parse check at the point of edit, and again at done, catches it before the whole test suite errors.
## Files touched
- plugin/tests/test_smith_parse.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
- CHANGELOG.md
