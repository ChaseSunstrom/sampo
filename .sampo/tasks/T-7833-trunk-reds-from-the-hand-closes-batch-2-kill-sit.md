---
id: T-7833
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T02:52:20Z
updated: 2026-12-02T05:36:09Z
asked: derived
builder_model: haiku
base: ae624bfa1d0538bbf1ceefab322705165fa7c46e
base_tree: e00370383665a451c85f79942ab5e28bb6dc6b04
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T03:09:37Z
plan0_scope: []
builder_returned: 2026-11-29T03:28:46Z
returned_tip: a1e48b55c33e9541d036859050736a9e1de831e4
pilot_for: 2026-11-29T03:28:46Z
review_tree: a751537dfd00
reviewed_tip: a1e48b55c33e9541d036859050736a9e1de831e4
ptier: normal
ptier_why: claimed M; 12 files; 101 changed lines; no linked test for plugin/lib/sampo/board.py, plugin/lib/sampo/core.py, plugin/lib/sampo/drill.py, 2 left out
accepted_tip: a1e48b55c33e9541d036859050736a9e1de831e4
accepted_at: 1795923099.8
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-29T03:28:46Z
pilot_done_tip: a2186baed34cb3e387f8bb559983afb622f049a1
pilot_done_at: 2026-11-29T03:31:40Z
lane_stop: merged 2026-11-29T04:18:06Z
verified: strong
---
# Trunk reds from the hand closes, batch 2: kill sites, shadow Record, ledger cmd, board redaction, home derivations, map docs
## Raw request
> Trunk reds from the hand closes, batch 2: kill sites, shadow Record, ledger cmd, board redaction, home derivations, map docs
## Interpretation
Reading 1 (chosen): make each red class green the way its test intends: kill sites through the guarded helper, the shadow Record tests to T-7026's intent, the ledger cmd through cmd_for_log, the board's guard text redacted before masking, the home derivations and map lines to the inventory and length rules, the map docs to what merged. Reading 2 (ruled out): relax or skip the tests; ruled out because each one guards a real property (no raw SIGKILL, no secret in a ledger or on the board, one home helper), and a skip hides the next regression.
## Assumptions (confidence)
## Acceptance criteria
- [x] kill, shadow, ledger and board classes green — verify with `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board`
- [x] inventory, map room and hygiene green — verify with `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene`
## Non-goals
## Approach (options → choice → why)
1. use what exists: route each site through the helper its test names (the kill helper test_killguard allows, c.cmd_for_log, c.redact_command, core's home helpers), and fix the docs text. likely outcome: six small edits plus one new test_board case. 2. do less: fix only the security-relevant reds (ledger cmd, board redaction). fails if: the four other classes stay red and every train keeps failing on them. 3. add each site to its test's allow list. fails if: an allowed raw killpg or unredacted cmd is exactly the defect the test exists to stop. Choice 1 (85%): every fix is local and the helpers exist.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, docs/map/files-lib-8.md, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py; past FIXes T-5386, T-5470, T-5472, T-5845, T-6449.
## Execution prompt
## Steps
1. [x] TheShape: drill.py:468 and shadow.py:462 kill the group through the helper test_killguard allows, not a raw os.killpg SIGKILL
2. [x] test_local_shadow Record: the three red tests (KeyError S/feature, the no-match-figure rollup, the family+size name in the shadow text) pass, code or test fixed to T-7026's intent
3. [x] wardhead.py:638: the ledger cmd goes through cmd_for_log before the cut (test_evidence_quality)
4. [x] board.py _guard_cmd redacts shell-form secrets first (c.redact_command: -p, --password, NAME=secret, -u user:pw, docker login -p, quoted passwords) with a test_board case (T-3731, T-7823, T-7824, T-7825)
5. [x] T-5911 AC2: the home derivations at auditrun.py:414, ideas.py:282, measure.py:394, serve.py:584, wardhead.py:270 and :814 are reviewed into the inventory or use core's helpers; docs/map index lines are 160 characters or fewer; MASTER.md room passes
6. [x] docs/map/ops-1.md:93-94 and docs/map/files-lib-1.md:53 describe the merged T-6966 and T-7740 behaviour, not 'builder returned'
## Resume here
<!-- auto -->
- 2026-11-29T03:23:32Z step 6/6: docs/map/ops-1.md:93-94 and docs/map/files-lib-1.md:53 describe the merged T-6966 and T-7740 behaviour, not 'builder returned'
- git: worktree-agent-ab996e1dbc72cc85b; 12 uncommitted: MASTER.md, docs/map/files-lib-1.md, docs/map/ops-1.md, plugin/lib/sampo/board.py, plugin/lib/sampo/core.py, plugin/lib/sampo/drill.py, plugin/lib/sampo/shadow.py, plugin/lib/sampo/wardhead.py, plugin/tests/state_write_pins.json, plugin/tests/test_board.py
- touched since last checkpoint: .fm-scratch/judge_list.py, .fm-scratch/pins_list.py, plugin/tests/state_write_pins.json, plugin/tests/test_state_write_inventory.py, MASTER.md, docs/map/ops-1.md, docs/map/files-lib-1.md
- ruled out: `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` ×3 on step 5, failing the same way
## Docs impact
docs/map/files-lib-1.md, docs/map/ops-1.md and MASTER.md (the map lines for the changed files)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → ✗ exit 1 · not run class: test_killguard.TheShape.test_the_scan_reaches_the_test_helpers_and_the_hooks / not run class: test_killguard.TheShape.test_the_scan_sees_each_form [ran] [world c30dcdb9a4] (2026-11-29T02:55:46Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → ✗ exit 1 · Ran 14 tests in 15.0s (8 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, MapRoom 1s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s; cpu 14.3 s); 12 more green in the cache / FAILED (2 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed, test_map_room.MapRoom) [ran] [world c30dcdb9a4] (2026-11-29T02:55:46Z)
- (ac 1) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → ✗ exit 1 · not run class: test_board_export.BoardExport.test_a_deferral_trigger_outside_the_project_is_refused / not run class: test_board_export.BoardExport.test_decisions_export_as_one_adr_per_decision [ran] [world c30dcdb9a4] (2026-11-29T02:59:14Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → ✗ exit 1 · Ran 14 tests in 14.8s (8 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, MapRoom 1s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s; cpu 14.7 s; waited 10 s of 15 s wall for a slot (69%), 39 s summed over jobs); 12 more green in the cache / FAILED (2 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed, test_map_room.MapRoom) [ran] [world c30dcdb9a4] (2026-11-29T02:59:14Z)
- (ac 1) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → ✗ exit 1 · Ran 87 tests in 71.3s (75 jobs, 16 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 8s, TheShape.test_no_nonze … ignal_os_kill_in_lib_outside_the_helper 6s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 5s; cpu 88.4 s; waited 31 s of 71 s wall for a slot (43%), 382 s summed over jobs); 190 more green in the cache / FAILED (3 classes: test_evidence_quality.EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log, test_killguard.TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper, test_local_shadow.Record) [ran] [world c30dcdb9a4] (2026-11-29T03:07:24Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → ✗ exit 1 · Ran 14 tests in 14.8s (8 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 9s, MapRoom 1s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s; cpu 14.3 s); 12 more green in the cache / FAILED (2 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed, test_map_room.MapRoom) [ran] [world c30dcdb9a4] (2026-11-29T03:07:24Z)
- (step 1) `python3 plugin/tests/run.py test_killguard` → ✗ exit 1 · Ran 5 tests in 18.3s (5 jobs, 16 at a time; slowest: TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 5s, TheShape.test_a_test_helper_counts_as_guarded_only_when_it_installs_the_guard 0s, TheShape.test_the_scan_reaches_the_test_helpers_and_the_hooks 0s; cpu 13.1 s); 14 more green in the cache / FAILED (1 classes: test_killguard.TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T03:10:11Z)
- (step 1) `python3 plugin/tests/run.py test_killguard` → exit 0 · Ran 5 tests in 16.5s (1 jobs, 16 at a time; slowest: TheShape 7s; cpu 15.7 s); 14 more green in the cache / OK [ran] [tree c265e137d17d] [world c30dcdb9a4] (2026-11-29T03:10:42Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow` → ✗ exit 1 · Ran 49 tests in 37.9s (10 jobs, 16 at a time; slowest: ShadowReview 0s, Launch 0s, GradeTrust 0s; cpu 18.9 s; waited 20 s of 38 s wall for a slot (52%), 94 s summed over jobs) / FAILED (1 classes: test_local_shadow.Record) [ran] [tree c265e137d17d] [world c30dcdb9a4] (2026-11-29T03:11:23Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow -k Record` → ✗ exit 1 · Ran 13 tests in 1.7s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.2 s) / FAILED (1 classes: test_local_shadow.Record) [ran] [tree c265e137d17d] [world c30dcdb9a4] (2026-11-29T03:11:32Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow -k no_measured_claude -k rollup -k no_match` → ✗ exit 1 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.3 s) / FAILED (1 classes: test_local_shadow.Record) [ran] [tree c265e137d17d] [world c30dcdb9a4] (2026-11-29T03:11:50Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow` → ✗ exit 1 · Ran 13 tests in 12.8s (1 jobs, 16 at a time; slowest: Record 0s; cpu 11.7 s); 36 more green in the cache / FAILED (1 classes: test_local_shadow.Record) [ran] [tree 63929a1d9045] [world c30dcdb9a4] (2026-11-29T03:12:22Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 13 tests in 18.0s (1 jobs, 16 at a time; slowest: Record 0s; cpu 17.3 s); 36 more green in the cache / OK [ran] [tree daff813e2b10] [world c30dcdb9a4] (2026-11-29T03:12:45Z)
- (step 3) `python3 plugin/tests/run.py test_evidence_quality` → ✗ exit 1 · Ran 80 tests in 86.6s (70 jobs, 16 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 8s, Bench.test_medians_before_and_after_are_recorded_and_finish_accepts_them 2s, Assume 2s; cpu 62.2 s; waited 57 s of 87 s wall for a slot (66%), 682 s summed over jobs; left free slots to others: a priority run 2 s of 87 s wall) / FAILED (1 classes: test_evidence_quality.EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log) [ran] [tree daff813e2b10] [world c30dcdb9a4] (2026-11-29T03:14:15Z)
- (step 3) `python3 plugin/tests/run.py test_evidence_quality -k test_every_ledger_cmd` → exit 0 · Ran 1 tests in 9.9s (1 jobs, 16 at a time; slowest: EvidenceRedacts 8s; cpu 9.1 s) / OK [ran] [tree 5437b312d33b] [world c30dcdb9a4] (2026-11-29T03:14:33Z)
- (step 4) `python3 plugin/tests/run.py test_board` → exit 0 · Ran 108 tests in 55.0s (26 jobs, 16 at a time; slowest: BoardExport 6s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 6s, BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 6s; cpu 79.2 s; waited 18 s of 55 s wall for a slot (32%), 160 s summed over jobs; left free slots to others: a priority run 1 s of 55 s wall); 21 more green in the cache / OK [ran] [tree 5437b312d33b] [world c30dcdb9a4] (2026-11-29T03:15:31Z)
- (step 4) `python3 plugin/tests/run.py test_board -k guard_cmd` → ✗ exit 1 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.2 s) / FAILED (1 classes: test_board.Collect) [ran] [tree e77911d958df] [world c30dcdb9a4] (2026-11-29T03:15:58Z)
- (step 4) `python3 plugin/tests/run.py test_board -k guard_cmd` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.1 s) / OK [ran] [tree 33523c0f5b0e] [world c30dcdb9a4] (2026-11-29T03:16:13Z)
- (step 5) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → ✗ exit 1 · Ran 26 tests in 24.5s (20 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 11s, StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 9s, UndefinedNames 8s; cpu 52.8 s) / FAILED (2 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed, test_map_room.MapRoom) [ran] [tree 33523c0f5b0e] [world c30dcdb9a4] (2026-11-29T03:16:40Z)
- (step 5) `python3 plugin/tests/run.py test_state_write_inventory -k test_every_real_home_derivation` → ✗ exit 1 · Ran 1 tests in 8.0s (1 jobs, 16 at a time; slowest: StateWriteInventory 7s; cpu 7.8 s) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory) [ran] [tree 33523c0f5b0e] [world c30dcdb9a4] (2026-11-29T03:16:52Z)
- (step 5) `python3 plugin/tests/run.py test_state_write_inventory` → ✗ exit 1 · Ran 7 tests in 19.2s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 7s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s, StateWriteInventory.test_a_reviewed_entry_is_kept_honest 0s; cpu 11.6 s) / FAILED (1 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed) [ran] [tree 33523c0f5b0e] [world c30dcdb9a4] (2026-11-29T03:18:13Z)
- (step 5) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → ✗ exit 1 · Ran 25 tests in 52.5s (19 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 15s, StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 11s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s; cpu 56.3 s; waited 40 s of 53 s wall for a slot (77%), 155 s summed over jobs); 1 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 238291e8401c] [world c30dcdb9a4] (2026-11-29T03:20:24Z)
- (step 5) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → ✗ exit 1 · Ran 7 tests in 6.6s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 4.7 s); 19 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 9f071cec4f08] [world c30dcdb9a4] (2026-11-29T03:20:54Z)
- (step 5) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → exit 0 · Ran 7 tests in 12.2s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 10.3 s); 19 more green in the cache / OK [ran] [tree 366e7dbc7905] [world c30dcdb9a4] (2026-11-29T03:21:12Z)
- (step 4) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → ✗ exit 1 · Ran 257 tests in 44.4s (110 jobs, 16 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 9s, TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 7s, Bench 6s; cpu 120.5 s; waited 13 s of 44 s wall for a slot (29%), 91 s summed over jobs); 6 more green in the cache / FAILED (1 classes: test_board_verbs.BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home) [ran] [tree 5ef6d157778e] [world c30dcdb9a4] (2026-11-29T03:22:31Z)
- (step 6) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 158 tests in 47.9s (46 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 3s, DocsImpactResolve 3s; cpu 43.1 s; waited 30 s of 48 s wall for a slot (62%), 336 s summed over jobs) / OK [ran] [tree 6fe3e708f4f0] [world c30dcdb9a4] (2026-11-29T03:25:25Z)
- (step 4) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → exit 0 · Ran 183 tests in 37.6s (93 jobs, 16 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 9s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 6s, BoardPostureBench.test_a_duel_skips_court_cases_and_runs_each_case_n_times_in_parallel 5s; cpu 106.1 s; waited 10 s of 38 s wall for a slot (26%), 65 s summed over jobs); 95 more green in the cache / OK [ran] [tree 6fe3e708f4f0] [world c30dcdb9a4] (2026-11-29T03:26:05Z)
- (step 5) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → exit 0 · Ran 7 tests in 10.5s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 10.0 s); 19 more green in the cache / OK [ran] [tree 6fe3e708f4f0] [world c30dcdb9a4] (2026-11-29T03:26:26Z)
- (step 6) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree 6fe3e708f4f0] [world c30dcdb9a4] (2026-11-29T03:26:31Z)
- (step 4) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → exit 0 · Ran 188 tests in 84.7s (95 jobs, 16 at a time; slowest: EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 9s, TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 7s, BoardExport 6s; cpu 121.3 s; waited 40 s of 85 s wall for a slot (47%), 493 s summed over jobs; left free slots to others: a priority run 1 s of 85 s wall); 90 more green in the cache / OK [ran] [tree a751537dfd00] [world c30dcdb9a4] (2026-11-29T03:28:32Z)
- (ac 1) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → exit 0 · Ran 0 tests in 27.8s (0 jobs, 16 at a time; slowest: ; cpu 25.6 s); 278 more green in the cache / OK [ran] [tree a751537dfd0003c594ea5f3ed00afe83810a7277] [world c30dcdb9a4] (2026-11-29T03:29:44Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → exit 0 · Ran 0 tests in 19.0s (9 jobs, 16 at a time; slowest: ; cpu 4.3 s; waited 6 s of 19 s wall for a slot (29%), 49 s summed over jobs); 17 more green in the cache; joined 3 classes from a run beside this one (test_state_write_inventory.StateWriteInventory, test_suite_hygiene.DeadFunctions, test_suite_hygiene.UndefinedNames: 9 of this run's tests) / OK [ran] [tree a751537dfd0003c594ea5f3ed00afe83810a7277] [world c30dcdb9a4] (2026-11-29T03:29:44Z)
- (step 5) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → exit 0 · Ran 0 tests in 19.0s (9 jobs, 16 at a time; slowest: ; cpu 4.3 s; waited 6 s of 19 s wall for a slot (29%), 49 s summed over jobs); 17 more green in the cache; joined 3 classes from a run beside this one (test_state_write_inventory.StateWriteInventory, test_suite_hygiene.DeadFunctions, test_suite_hygiene.UndefinedNames: 9 of this run's tests) / OK [ran] [tree a751537dfd0003c594ea5f3ed00afe83810a7277] [world c30dcdb9a4] (2026-11-29T03:29:45Z)
- (ac 1) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → exit 0 · Ran 0 tests in 28.1s (0 jobs, 16 at a time; slowest: ; cpu 25.5 s); 278 more green in the cache / OK [ran] [tree a751537dfd0003c594ea5f3ed00afe83810a7277] [world c30dcdb9a4] (2026-11-29T03:29:47Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → exit 0 · Ran 9 tests in 30.0s (9 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 11s, UndefinedNames 10s, DeadFunctions 7s; cpu 36.6 s; waited 13 s of 30 s wall for a slot (44%), 43 s summed over jobs); 17 more green in the cache / OK [ran] [tree a751537dfd0003c594ea5f3ed00afe83810a7277] [world c30dcdb9a4] (2026-11-29T03:29:47Z)
- (step 5) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → exit 0 · Ran 9 tests in 30.0s (9 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 11s, UndefinedNames 10s, DeadFunctions 7s; cpu 36.6 s; waited 13 s of 30 s wall for a slot (44%), 43 s summed over jobs); 17 more green in the cache / OK [ran] [tree a751537dfd0003c594ea5f3ed00afe83810a7277] [world c30dcdb9a4] (2026-11-29T03:29:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a751537dfd00] (2026-11-29T03:31:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a751537dfd00] (2026-11-29T03:31:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a751537dfd00] (2026-11-29T03:31:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a751537dfd00] (2026-11-29T03:31:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a751537dfd00] (2026-11-29T03:31:34Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree a751537dfd00] (2026-11-29T03:31:34Z)
- (ac 1) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → ✗ exit 1 · Ran 311 tests in 275.4s (133 jobs, 14 at a time; slowest: TheShape 17s, BoardExport.test_lessons_export_one_rule_file_per_task_scoped_to_its_files 16s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 14s; cpu 149.6 s; waited 211 s of 275 s wall for a slot (77%), 2343 s summed over jobs); 21 more green in the cache / FAILED (1 classes: test_evidence_quality.EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log) [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:54:45Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` → exit 0 · Ran 7 tests in 14.2s (1 jobs, 14 at a time; slowest: MapRoom 1s; cpu 6.8 s); 19 more green in the cache / OK [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:54:45Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 5c9610a6468b] [world c30dcdb9a4] (2026-12-02T02:54:45Z)
- (ac 1) `python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board` → exit 0 · Ran 309 tests in 130.0s (130 jobs, 14 at a time; slowest: TheShape.test_no_nonzero_signal_os_kill_in_lib_outside_the_helper 12s, EvidenceRedacts.test_every_ledger_cmd_is_written_through_cmd_for_log 11s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 8s; cpu 140.4 s; waited 80 s of 130 s wall for a slot (62%), 819 s summed over jobs); 22 more green in the cache; joined 1 class from a run beside this one (test_killguard.TheLibHelper: 4 of this run's tests) / OK [ran] [tree 0533db89f0a1] [world c30dcdb9a4] (2026-12-02T05:14:58Z)
- `fm prove --infra` → exit 0 · pass     research/formal/run.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 0533db89f0a1] [world c30dcdb9a4] (2026-12-02T05:14:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 0533db89f0a1] (2026-12-02T05:14:58Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 0533db89f0a1] (2026-12-02T05:14:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 0533db89f0a1] (2026-12-02T05:14:58Z)
## Log
- 2026-11-29T02:52:20Z created
- 2026-11-29T03:07:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7833.builder.md
- 2026-11-29T03:09:37Z focused
- 2026-11-29T03:09:37Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T03:20:54Z tried: `python3 plugin/tests/run.py test_state_write_inventory test_map_room test_suite_hygiene` ×3 on step 5, failing the same way
- 2026-11-29T04:18:06Z merged worktree-agent-ab996e1dbc72cc85b in merge train
- 2026-11-29T04:55:36Z land: close refused: T-7833 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; T-7833 touches what the user looks at (plugin/lib/sampo/board.py) and has only `python3 plugin/tests/run.py test_board -k guard_cmd`, `python3 plugin/tests/run.py test_state_write_inventory test_map_r… @ 25649e05b66a a1e48b55c3 b5917b68dbe8
- 2026-11-29T05:56:00Z land: close refused: T-7833 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; T-7833 touches what the user looks at (plugin/lib/sampo/board.py) and has only `python3 plugin/tests/run.py test_board -k guard_cmd`, `python3 plugin/tests/run.py test_state_write_inventory test_map_r… @ 25649e05b66a a1e48b55c3 f792ccb0068f
- 2026-11-29T06:39:18Z land: close refused: T-7833 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; T-7833 touches what the user looks at (plugin/lib/sampo/board.py) and has only `python3 plugin/tests/run.py test_board -k guard_cmd`, `python3 plugin/tests/run.py test_state_write_inventory test_map_r… @ 25649e05b66a a1e48b55c3 c1a435d2b696
- 2026-11-29T07:38:57Z land: close refused: T-7833 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; T-7833 touches what the user looks at (plugin/lib/sampo/board.py) and has only `python3 plugin/tests/run.py test_board -k guard_cmd`, `python3 plugin/tests/run.py test_state_write_inventory test_map_r… @ 25649e05b66a a1e48b55c3 1489c312520f
- 2026-11-29T11:56:39Z land: close refused: T-7833 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; T-7833 touches what the user looks at (plugin/lib/sampo/board.py) and has only `python3 plugin/tests/run.py test_board -k guard_cmd`, `python3 plugin/tests/run.py test_state_write_inventory test_map_r… @ 25649e05b66a a1e48b55c3 d1ca1d619bd5
- 2026-11-29T15:17:29Z land: close refused: T-7833 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; T-7833 touches what the user looks at (plugin/lib/sampo/board.py) and has only `python3 plugin/tests/run.py test_board -k guard_cmd`, `python3 plugin/tests/run.py test_state_write_inventory test_map_r… @ 25649e05b66a a1e48b55c3 0db5dee85cef
- 2026-11-30T00:13:29Z land --merged: left active: the trunk's gates are red, so no close rides on them: ✗ fm doctor → ✗ exit 1 · FAIL steer checks 2026-11-27 Supersedes the Parallel Missions 5-8 rows: an L no longer stays in the main thr…: no check (sampo decide … --cit … user steer …" --check CMD --revisited WORDS); 2026-11-27 a builder's first R…
- 2026-12-02T02:54:47Z land: close refused: T-7833 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_killguard test_local_shadow test_evidence_quality test_board → ✗ exit 1 · Ran 311 tests in 275.4s (133 jobs, 14 at a time; slowest: TheShape 17s, BoardExport.test_lessons_export_one_rule_file_per_task_scoped_to_its_files 16s, BoardVerbs.test_release_check_runs_doctor_and_demo_in_a_temporary_home 14s; cpu 149.6 s; wai… @ c989a4b8e429 - d1724b6246f5
- 2026-12-02T05:15:44Z done
- 2026-12-02T05:15:44Z land: close commit pending
- 2026-12-02T05:35:55Z committed 27439c51af (1 file)
- 2026-12-02T05:36:09Z land: close committed
- 2026-12-02T05:36:09Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab996e1dbc72cc85b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, planned, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-5033 [FEATURE M, done, 2 steps] Inventory test: every private-string sink for repo-bound writes goes through redact_local (slice of T-4333) — lesson: A trunk merge add…
- T-5365 [PERFORMANCE M, done, 2 steps] PERF: a merge train's confirm stage dominates its time: train 7 (2026-11-19, 37 lanes)… — lesson: A rerun that guards against a mas…
- decision 2026-11-27: T-4240: the guard's FM_CMD_FLAGS stays the guard's own table; the new inventory test cross-checks it against the parser walk, instead of generating …
## Close fields
CHANGELOG: Kill sites go through the guarded helper, secrets in ledger and board lines are redacted before they are cut, and the state-write, shadow and map tests pass again (T-7833)
TITLE: Trunk reds: kill sites, redaction and home derivations (T-7833)
LESSON: Redact a shell command before cutting it to length: a cut first can split a secret so the redactor misses it, so each log or board line runs the redactor on the whole command and only then the cut.
NUMBERS: none: the batch records test results only, with no measured before or after number.
DOCS: docs/map/files-lib-1.md, docs/map/ops-1.md and MASTER.md (the map lines for the changed files)
WHY-NOT-CAUGHT: The reds came in through hand closes that did not run these test classes, so no lane gate saw them before they reached trunk.
## Measurements
none: the batch records test results only, with no measured before or after number.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
The reds came in through hand closes that did not run these test classes, so no lane gate saw them before they reached trunk.
## Lessons
- Redact a shell command before cutting it to length: a cut first can split a secret so the redactor misses it, so each log or board line runs the redactor on the whole command and only then the cut.
