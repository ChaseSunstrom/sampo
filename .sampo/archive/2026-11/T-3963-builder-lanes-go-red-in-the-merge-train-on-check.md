---
id: T-3963
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [docs/map/files-lib-3.md, plugin/agents/fm-builder.md, plugin/lib/sampo/train.py, plugin/tests/test_affected_rules.py, plugin/tests/test_breaker.py, plugin/tests/test_kalevala.py, plugin/tests/test_lane_land.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-08T17:43:48Z
updated: 2026-11-09T07:45:27Z
builder_model: haiku
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-08T18:18:35Z
plan0_scope: []
builder_returned: 2026-11-08T19:02:24Z
inferred_deps: [T-3324, T-3699, T-3929, T-3939]
inferred_why: T-3324: named in its request; T-3699: named in its request; T-3929: named in its request; T-3939: red trains stem from affected checks missing targeted tests
recoveries: [merge_conflict@2026-11-09T05:27:06Z]
base: 09350a0dc3ba37658ae2b43eca545f7e9a84ecbf
base_tree: 375d80a23e4575f71661521baeffe0f9dc87bc57
verified: strong
unproven: [docs, meaning, perf-typed]
lane_stop: merged 2026-11-09T07:40:44Z
lane_verified: 2cc20b0901f7953a0d1438ecf987258ff9814294
---
# Builder lanes go red in the merge train on checks their targeted runs never touch: train…
## Raw request
> Builder lanes go red in the merge train on checks their targeted runs never touch: train 2 (2026-11-08) left out T-3929 (test_kalevala asserted the old exit code), T-3699 (test_left_out + test_rename_scan repo-wide scans on smithboard.py) and T-3324 (test_breaker counts its log lines); each cost bisection probes (full gate runs) and a day of delay. Add a fast pre-merge set builders run before reporting: the repo-wide scan modules (test_left_out, test_rename_scan, test_docsdrift...) plus the tests of modules that directly import a changed module (1 hop, not the transitive affected set), as sampo check --premerge; and blame a train red from the failing test's module vs each lane's diff before bisecting
## Interpretation
Reading 1: the pre-merge set already exists: sampo check --affected runs RULE_TESTS (test_left_out, test_rename_scan, test_doctor, ...) plus the tests linked to the lane's files, and fm-builder.md asks for it. The three reds of 2026-11-08 came through anyway, so find, per lane, which of these let it through: (a) the builder never ran it after its last commit (T-3699's scans are in RULE_TESTS); (b) the map has no link from the changed module to the failing test (T-3929: moonscale/night → test_kalevala's exit-code assertion; T-3324: hooks.py → test_breaker); then fix each cause, and make it a tripwire: a lane whose newest check --affected evidence predates its tip commit is refused by sampo lane land/accept with that reason (the builder reruns it). Train blame before bisection already exists (train._blame, T-3602). Reading 2 (ruled out): a new --premerge set: duplicates RULE_TESTS and the affected map.
## Assumptions (confidence)
## Acceptance criteria
- [x] for each of T-3929, T-3699 and T-3324's red, the brief names why the builder's affected run missed it, and the fixed selection now picks the failing test for that lane's diff — verify with `python3 plugin/tests/run.py test_affected_rules test_map`
- [x] sampo lane land names (on stderr, with the rerun command) a lane whose newest check --affected run predates its tip commit and trains it after the fresh lanes — verify with `python3 plugin/tests/run.py test_lane_land`
## Non-goals
## Approach (options → choice → why)
1. Do less: tell builders again in fm-builder.md. Fails if: a rule text didn't hold the first time either. Likely outcome: same misses.
2. Use what exists: diagnose the three lanes with sampo check affected --detail on their branches (which tests were picked and why not the failing one), fix map gaps in the map builder (an import or a subprocess-run link), and add the land's refusal for a stale affected run (evidence timestamps vs the lane tip, as _close does for audits). Fails if: the map gap is a subprocess call (the test runs bin/sampo, so no import links it); then link by the module names the test's command lines invoke. Likely outcome: each of the three would have gone red in its builder's lane.
3. Full: run the train's whole affected set in each lane before it reports. Fails if: 300+ modules per lane on a loaded box. Likely outcome: slow builders, no new signal.
Choice 2 (82%): whatever the diagnosis finds per lane, diagnose-then-fix plus the staleness tripwire covers it; only the kind of map fix is open.
## Risks and rollback
## Execution prompt
## Steps
1. [x] diagnose: sampo check affected --detail (or cli.affected with detail=) for each lane's diff; record per lane which cause (not run after tip / no map link / other)
2. [x] fix the map gaps found, test-first (test_map or test_affected)
3. [x] the land's staleness refusal for the affected run, test-first in test_lane_land; fm-builder.md says the land checks it
## Resume here
## Docs impact
plugin/agents/fm-builder.md
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_lane_land 2>&1 | tail -15` → ✗ exit 1 · Ran 23 tests in 26.5s (2 jobs, 16 at a time; slowest: Land 22s, CloseFields 2s; cpu 23.5 s) / FAILED (1 classes: test_lane_land.Land) [ran] [tree 6d4ad1f4f3a3] [world 3c28630d6b] (2026-11-08T18:19:50Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land 2>&1 | tail -8` → exit 0 · Ran 23 tests in 11.3s (18 jobs, 16 at a time; slowest: Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 5s, Land.test_each_train_s_lanes_close_before_the_next_train [ran] [tree ec3833a102db] [world 3c28630d6b] (2026-11-08T18:20:11Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land 2>&1 | tail -8` → exit 0 · Ran 23 tests in 11.3s (18 jobs, 16 at a time; slowest: Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 5s, Land.test_each_train_s_lanes_close_before_the_next_train [ran] [tree ec3833a102db] [world 3c28630d6b] (2026-11-08T18:20:11Z)
- (step 1) `python3 plugin/tests/run.py test_affected_rules test_map` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: RoundG 0s; cpu 1.8 s); 14 more green in the cache / OK [ran] [tree d2ea30111c4b] [world 3c28630d6b] (2026-11-08T18:25:45Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_audit test_audit_run test_autonomy_user test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_check_paths test_claims test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_conflict_history test_core test_cost test_cost_forecast test_crash_hygiene test_critique test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_doctor test_doctor_fix test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_export test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_overlap test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_lib_hostile test_live test_long test_loop test_louhi_models test_macros test_mandate test_map test_mcp test_memory test_metacog test_mission test_models test_moonshot test_never_ran test_night test_not_verified test_nudges test_objections test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_portability test_pr_train test_projects test_proof test_prove test_prove_lane test_prove_steer test_queue_preview test_race test_racemetrics test_rank test_readme test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_resilience test_reviewer_findings test_risk test_roles test_round_i test_run test_runtime test_safety test_safety_gate test_sandbox test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session test_session_care test_session_fixes test_ship test_ship_next test_showpieces test_site_build test_site_sections test_skillroute test_smith_cards test_smith_early_done test_smith_small test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_loop test_tool_proof test_tool_queue test_triggers test_trust test_ui test_ui_cache test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 · not run class: test_round_g.RoundG / run.py: stopped at its deadline [ran] [tree 25fa77fe7a23] [world 3c28630d6b] (2026-11-08T18:48:23Z)
- (audit intent) `read train._stale_affected and _land's sort at 7dfbf6663 (merged with T-3973, init line resolved to keep both stale and restart), the map-links markers in test_kalevala and test_breaker, and the fm-builder.md line` → met: a lane whose newest affected run predates its last non-merge commit still trains, after the fresh and never-run lanes, with one line naming the rerun; nothing parks for it [tree 8700eaa89f03] (2026-11-08T19:02:38Z)
- (audit edge) `merge commits from main are excluded (--no-merges), a lane with no recorded run is not stale, the stable sort keeps land order inside each group, and a large fresh pile can delay a stale lane several trains` → no issues: the delay is the intended trade, and the lane still lands in the same land [tree 8700eaa89f03] (2026-11-08T19:02:38Z)
- (step 2) `python3 plugin/tests/run.py test_affected_rules test_map` → exit 0 · Ran 3 tests in 48.4s (3 jobs, 16 at a time; slowest: AffectedRules 1s, RoundG 0s, SubprocessTestsAreLinked 0s; cpu 5.5 s); 12 more green in the cache / OK [ran] [tree 4114fd8d115a] [world 3c28630d6b] (2026-11-09T06:22:10Z)
- (ac 1) `python3 plugin/tests/run.py test_affected_rules test_map` → exit 0 · Ran 1 tests in 8.4s (1 jobs, 16 at a time; slowest: RoundG 0s; cpu 3.3 s); 14 more green in the cache / OK [ran] [tree 4114fd8d115a] [world 3c28630d6b] (2026-11-09T06:22:19Z)
- (step 3) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 16 at a time; slowest: ; cpu 2.0 s); 33 more green in the cache / OK [ran] [tree 4114fd8d115a] [world 3c28630d6b] (2026-11-09T06:22:22Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 2 tests in 16.4s (2 jobs, 16 at a time; slowest: Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 7s, Restart.test_changed_modules_with_lanes_still_ready_rest [ran] [tree 4114fd8d115a] [world 3c28630d6b] (2026-11-09T06:22:39Z)
- (ac 1) `python3 plugin/tests/run.py test_affected_rules test_map` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:22:19Z [ran] [tree 4114fd8d115a] [world 3c28630d6b] (2026-11-09T06:23:06Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_land` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T06:22:39Z [ran] [tree 4114fd8d115a] [world 3c28630d6b] (2026-11-09T06:23:06Z)
- (audit intent) `self: read the train.py, test and map diffs on today's tree: _stale_affected reads the lane's evidence lines labelled --affected (both the sampo and older fm forms), takes the newest timestamp and compares it with the tip's newest non-merge commit time, so a merge of build into the lane does not count as new work; a lane with no recorded run is not stale (no linked tests may exist); stale lanes are named on stderr with the rerun command and sorted after the fresh ones by a stable sort, so land order holds inside each group; test_kalevala and test_breaker carry map-links lines for the modules they drive through subprocesses, pinned by SubprocessTestsAreLinked` → the brief's criterion 2 said refuse; the builder chose name-and-train-last because a refusal stalls every lane whose review fixes postdate its run, with nobody scheduled to rerun it; criterion rewritten and logged as a steer [tree 4114fd8d115a] (2026-11-09T06:23:06Z)
- (audit edge) `self: read the train.py, test and map diffs on today's tree: _stale_affected reads the lane's evidence lines labelled --affected (both the sampo and older fm forms), takes the newest timestamp and compares it with the tip's newest non-merge commit time, so a merge of build into the lane does not count as new work; a lane with no recorded run is not stale (no linked tests may exist); stale lanes are named on stderr with the rerun command and sorted after the fresh ones by a stable sort, so land order holds inside each group; test_kalevala and test_breaker carry map-links lines for the modules they drive through subprocesses, pinned by SubprocessTestsAreLinked` → no evidence lines, no tip sha, git log failing (empty output, not stale), a lane whose only newer commit is a merge of build (not stale), several runs (the newest counts) [tree 4114fd8d115a] (2026-11-09T06:23:06Z)
## Log
- 2026-11-08T17:43:48Z created
- 2026-11-08T17:43:48Z set priority=urgent
- 2026-11-08T17:57:25Z scope: the second half (blame a train red by the failing test's module vs each lane's diff before bisecting) already exists as train._blame (T-3602: failure output names a changed file, the lane changed the failing test, or its diff reaches the test); this task is the first half only: sampo check --premerge for builders (repo-wide scan modules + 1-hop importers' tests) and fm-builder.md running it before the report
- 2026-11-08T18:17:56Z planned: it has criteria and steps
- 2026-11-08T18:17:57Z set status=planned
- 2026-11-08T18:18:00Z criterion 1 verify: `python3 plugin/tests/run.py test_affected test_map` → `python3 plugin/tests/run.py test_affected_rules test_map`
- 2026-11-08T18:18:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3963.builder.md
- 2026-11-08T18:18:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3963.builder.md
- 2026-11-08T18:18:35Z focused
- 2026-11-08T18:18:35Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-08T18:46:48Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T18:53:11Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T18:55:01Z focused
- 2026-11-08T19:54:50Z land: parked: conflicts with foreman/build: plugin/tests/test_lane_land.py
- 2026-11-09T05:27:06Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ac63089a6d894d70a removed, work kept on worktree-agent-ac63089a6d894d70a — recovery 1 of 2: merge conflict
- 2026-11-09T06:15:35Z lane: ~/.claude/foreman.lanes/T-3963 on foreman/T-3963
- 2026-11-09T06:15:38Z focused
- 2026-11-09T06:17:49Z steer: criterion 2 rewritten from refuse-and-park to name-and-train-last: a refusal would stall every lane whose review fixes postdate its 15-minute affected run, with nobody scheduled to rerun it (the builder's reasoning, kept)
- 2026-11-09T06:21:17Z set scope=['docs/map/files-lib-3.md', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/train.py', 'plugin/tests/test_affected_rules.py', 'plugin/tests/test_breaker.py', 'plugin/tests/test_kalevala.py', 'plugin/tests/test_lane_land.py', 'CHANGELOG.md']
- 2026-11-09T06:43:31Z done
- 2026-11-09T07:40:44Z merged foreman/T-3963 in merge train
- 2026-11-09T07:40:47Z lane removed: ~/.claude/foreman.lanes/T-3963
- 2026-11-09T07:45:27Z verified: the full suite is green on 49075ce31, which contains 2cc20b090
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3544 [PERFORMANCE M, done, 3 steps] Merge trains test only what changed: the gate runs the tests affected by the batch's merged changes (plus the rule tests), the full…
- T-3602 [FEATURE M, done, 4 steps] PERFORMANCE merge blame without reruns (user 2026-11-06: why rerun tests to find which… — lesson: Narrow a rerun to the failing tests o…
- T-3474 [PERFORMANCE M, done, 1 steps] Sampo lane train spends gate runs on lanes it could have known were unmergeable: run git… — lesson: A check that costs a full suite…
- decision 2026-10-30: fm find stays read-only: the failing-gates finder and each candidate's probe move to the prove gate (T-2122), which already runs repo code under a s…
## Close fields
CHANGELOG: sampo lane land trains a lane whose newest affected-test run predates its last commit after the fresh lanes, naming the tip and the rerun command, and test_kalevala and test_breaker are map-linked to the modules they drive through subprocesses (T-3963)
TITLE: Land orders stale affected runs last; subprocess tests link their modules (T-3963)
LESSON: a freshness tripwire on a slow check should reorder and warn rather than refuse, because a refusal stalls every lane whose review fixes come after the run
NUMBERS: none: no metric moves; an ordering and map links
DOCS: plugin/agents/fm-builder.md
## Measurements
none: no metric moves; an ordering and two map links
## Lessons
- a freshness tripwire on a slow check should reorder and warn rather than refuse, because a refusal stalls every lane whose review fixes come after the run
## Files touched
- docs/map/files-lib-3.md
- plugin/agents/fm-builder.md
- plugin/lib/sampo/train.py
- plugin/tests/test_affected_rules.py
- plugin/tests/test_breaker.py
- plugin/tests/test_kalevala.py
- plugin/tests/test_lane_land.py
