---
id: T-5361
type: CLEAN
tier: S
status: done
priority: urgent
scope: [MASTER.md, plugin/tests/test_map_room.py, docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md]
depends_on: []
source: user
created: 2026-11-19T12:55:51Z
updated: 2026-11-22T22:30:50Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-19T12:56:20Z
plan0_scope: []
builder_returned: 2026-11-19T14:11:15Z
lane_stop: merged 2026-11-21T21:02:58Z
ptier: small
ptier_why: claimed S
verified: strong
unproven: [docs]
---
# MASTER.md keeps its room: index lines over 160 characters are cut to the index form (first words… and the shard link), and a doc test refuses a new one, so 40 waiting lanes fit under the 10 KB room (after the 52 clean lanes MASTER has 10188 bytes left)
## Raw request
> MASTER.md keeps its room: index lines over 160 characters are cut to the index form (first words… and the shard link), and a doc test refuses a new one, so 40 waiting lanes fit under the 10 KB room (after the 52 clean lanes MASTER has 10188 bytes left)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] every MASTER.md index line (a '- `' bullet in the file map) is at most 160 characters, and test_map_room fails a longer one with its line number — verify with `python3 plugin/tests/run.py test_map_room test_docs test_docexamples`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: test_map_room names an index line over 160 chars
2. [x] cut the 34 long lines to the index form; the full text stays in each line's shard
## Resume here
## Docs impact
docs/map/files-lib-1.md, docs/map/files-lib-3.md
## Verification evidence
- (step 1) `sampo check --lock (linked tests, on the lane's start tree): python3 plugin/tests/run.py test_map_room && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [109.92s] (2 linked) [ran] [tree d6288751ac29] [world c30dcdb9a4] (2026-11-19T12:59:50Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 2.5s (1 jobs, 8 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 6bb57d20217f] [world c30dcdb9a4] (2026-11-19T13:01:17Z)
- (step 2) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 63 tests in 1125.9s (21 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 22s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 39.2 s; waited 1113 s of 1126 s wall for a slot (99%), 5325 s summed over jobs); 129 more green in the cache / FAILED (1 classes: test_docexamples.DocExamples) [ran] [tree dcb68ce929b0] [world c30dcdb9a4] (2026-11-19T13:20:14Z)
- (step 2) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 331 tests in 1096.3s (177 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 26s, Installer.test_status_names_each_way_an_install_goes_stale 22s, Recorded 17s; cpu 446.8 s; waited 1071 s of 1096 s wall for a slot (98%), 6763 s summed over jobs); 588 more green in the cache; joined 3 (11 tests green in a run beside this one) / OK [ran] [tree bc5cff471026] [world c30dcdb9a4] (2026-11-19T13:38:47Z)
- (audit intent) `fm-reviewer 2026-11-19 compared the 34 cut lines with their shard entries; read fix commit f8d99b577` → met after fixes: every index line ≤160 chars with a shard link; the facts the cut lost (fmbig, fmconcerns fold, fmkalevala, fmheadroom, fmrepro, fmracemetrics) are back in their shards; MASTER 74871 to 68948 bytes [tree 4ccabfb8d11b] (2026-11-19T14:11:29Z)
- (audit edge) `fm-reviewer read test_map_room's new test; fixes checked` → met: counts characters, scoped to section 3, names each line; now matches every '- ' bullet and asserts both headings first; shards stay under 90000 (files-lib-2 87045) [tree 4ccabfb8d11b] (2026-11-19T14:11:29Z)
- (audit maintainer) `fm-reviewer looked for facts living nowhere and duplicate shard entries` → met after fixes: stale fmpanels, fmreadme and fmselfcheck duplicates removed (the fmselfcheck one's unique T-3499 clause kept); a shard duplicate-key test is captured as T-5366 [tree 4ccabfb8d11b] (2026-11-19T14:11:30Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_board_export test_board_hooks test_board_posture test_board_verbs test_bookkeeping test_breaker test_bus test_cardauthor test_cloned_config test_close_fields_tail test_close_gates test_code test_code_hardening test_code_tui test_context_tax test_contract test_crash_hygiene test_design_tokens test_docexamples test_docs test_docsdrift test_doctor test_doctrace test_ecosystem test_exam test_find test_finish_refusal_round test_firewall test_fits test_followups test_foresight test_funcreview test_gatemap test_genesis test_goal test_guard_cases test_guard_hardening test_hand_close_covered test_hooks test_inbox_spec test_lane_land test_lanes test_left_out test_library test_macros test_map_room test_mcp test_models test_moons_scale test_parallel test_pause_both test_pause_owner test_profile test_projects test_prompt_lock test_proof test_racemetrics test_readme test_recover test_redefinitions test_relate test_release test_rename_aliases test_rename_scan test_repro test_resilience test_rewind test_risk test_risk_collisions test_robustness test_round_f test_round_g test_run_cache test_sampo_spelling test_scaffold test_scout test_second test_selfcheck test_serve test_session_fixes test_setup test_showpieces test_site test_site_build test_site_hero test_site_shell test_small_cards test_smith_survey test_snapshots test_spar test_stale test_suite_hygiene test_sync test_tidy test_tool_taint test_ui_cache test_ui_signals test_unattended test_visibility test_wants_hardening && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → self docs: MASTER.md lacks fm measure · ✗ exit 1 · 0 fail / Ran 217 tests across 9 files. [25.13s] [ran] [tree 4ccabfb8d11b] [world c30dcdb9a4] (2026-11-21T07:14:18Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 33 tests in 11.7s (10 jobs, 16 at a time; slowest: TaskLifecycle 1s, BoardClose 1s, MapRoom 1s; cpu 12.5 s); 101 more green in the cache / FAILED (4 classes: test_docs.MapShards, test_docs.PluginFiles, test_map_room.MapRoom, test_docexamples.DocExamples) [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:07:18Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.0 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:07:18Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree 6d5c3aa15b2f] [world c30dcdb9a4] (2026-11-21T21:07:18Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 88 tests in 35.0s (20 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, DocsProof 4s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 30.3 s); 78 more green in the cache / FAILED (4 classes: test_docs.Skills, test_docs.PluginFiles, test_map_room.MapRoom, test_docexamples.DocExamples) [ran] [tree 554f1810a93d] [world c30dcdb9a4] (2026-11-22T03:00:17Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 554f1810a93d] [world c30dcdb9a4] (2026-11-22T03:00:17Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 554f1810a93d] [world c30dcdb9a4] (2026-11-22T03:00:17Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 40 tests in 51.8s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 17.6 s; waited 33 s of 52 s wall for a slot (63%), 161 s summed over jobs); 110 more green in the cache / FAILED (2 classes: test_map_room.MapRoom, test_docexamples.DocExamples) [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:52:39Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 14.2s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.0 s; waited 13 s of 14 s wall for a slot (89%), 13 s summed over jobs) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:52:39Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:52:39Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 55 tests in 33.4s (11 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 17.9 s; waited 15 s of 33 s wall for a slot (46%), 67 s summed over jobs); 79 more green in the cache / FAILED (2 classes: test_docexamples.DocExamples, test_map_room.MapRoom) [ran] [tree 7828d6d00996] [world c30dcdb9a4] (2026-11-22T05:47:08Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 7828d6d00996] [world c30dcdb9a4] (2026-11-22T05:47:08Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7828d6d00996] [world c30dcdb9a4] (2026-11-22T05:47:08Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 109 tests in 56.5s (26 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 7s, DocsProof 7s; cpu 32.3 s; waited 19 s of 56 s wall for a slot (34%), 105 s summed over jobs); 25 more green in the cache / FAILED (4 classes: test_docs.Agents, test_docs.PluginFiles, test_map_room.MapRoom, test_docexamples.DocExamples) [ran] [tree c0355b4a95f4] [world c30dcdb9a4] (2026-11-22T09:20:08Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 6.9s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree c0355b4a95f4] [world c30dcdb9a4] (2026-11-22T09:20:08Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree c0355b4a95f4] [world c30dcdb9a4] (2026-11-22T09:20:08Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 37 tests in 9.0s (26 jobs, 16 at a time; slowest: TaskLifecycle 1s, DocsProof.test_docs_proof_a_trusted_tree_runs_fenced_commands_and_checks_help 1s, MapRoom 1s; cpu 14.6 s); 97 more green in the cache / FAILED (2 classes: test_map_room.MapRoom, test_docexamples.DocExamples) [ran] [tree b34b194ebed9] [world c30dcdb9a4] (2026-11-22T11:40:27Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 0.7 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree b34b194ebed9] [world c30dcdb9a4] (2026-11-22T11:40:27Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree b34b194ebed9] [world c30dcdb9a4] (2026-11-22T11:40:27Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 38 tests in 24.8s (11 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 20.7 s); 98 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree ba3dc8059e0b] [world c30dcdb9a4] (2026-11-22T16:33:11Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree ba3dc8059e0b] [world c30dcdb9a4] (2026-11-22T16:33:11Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree ba3dc8059e0b] [world c30dcdb9a4] (2026-11-22T16:33:11Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 67 tests in 31.9s (17 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 2s, MapRoom 1s; cpu 22.3 s; waited 5 s of 32 s wall for a slot (17%), 61 s summed over jobs); 75 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree bf1745c7d473] [world c30dcdb9a4] (2026-11-22T17:48:15Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree bf1745c7d473] [world c30dcdb9a4] (2026-11-22T17:48:15Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree bf1745c7d473] [world c30dcdb9a4] (2026-11-22T17:48:15Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 37 tests in 22.0s (11 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, HelpAnswers 1s; cpu 22.4 s); 99 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 24b315c9de27] [world c30dcdb9a4] (2026-11-22T18:08:00Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 24b315c9de27] [world c30dcdb9a4] (2026-11-22T18:08:00Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 24b315c9de27] [world c30dcdb9a4] (2026-11-22T18:08:00Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 122 tests in 22.6s (36 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 5s, DocsProof 2s, Site 2s; cpu 32.3 s); 14 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 236116c24401] [world c30dcdb9a4] (2026-11-22T18:23:42Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 236116c24401] [world c30dcdb9a4] (2026-11-22T18:23:42Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 236116c24401] [world c30dcdb9a4] (2026-11-22T18:23:42Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 136 tests in 23.4s (41 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, DocsProof 5s, Site 3s; cpu 26.3 s; waited 13 s of 23 s wall for a slot (55%), 163 s summed over jobs) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 1c4c1833b956] [world c30dcdb9a4] (2026-11-22T18:36:17Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 1c4c1833b956] [world c30dcdb9a4] (2026-11-22T18:36:17Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 1c4c1833b956] [world c30dcdb9a4] (2026-11-22T18:36:17Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 91 tests in 22.8s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 26.6 s; left free slots to others: fair share 2 s of 23 s wall); 45 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T18:57:06Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T18:57:06Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7c86cbe986df] [world c30dcdb9a4] (2026-11-22T18:57:06Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 98 tests in 39.2s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 14s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 10s, DocsProof 9s; cpu 30.4 s; waited 10 s of 39 s wall for a slot (26%), 107 s summed over jobs); 38 more green in the cache; joined 1 (1 tests green in a run beside this one) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 588705f86700] [world c30dcdb9a4] (2026-11-22T20:17:36Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.2 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree 588705f86700] [world c30dcdb9a4] (2026-11-22T20:17:36Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 588705f86700] [world c30dcdb9a4] (2026-11-22T20:17:36Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → ✗ exit 1 · Ran 81 tests in 27.6s (23 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, Site 2s; cpu 31.5 s; left free slots to others: fair share 1 s of 28 s wall); 56 more green in the cache / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree a25281a829c6] [world c30dcdb9a4] (2026-11-22T20:59:41Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 1.1 s) / FAILED (1 classes: test_map_room.MapRoom) [ran] [tree a25281a829c6] [world c30dcdb9a4] (2026-11-22T20:59:41Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree a25281a829c6] [world c30dcdb9a4] (2026-11-22T20:59:41Z)
- (ac 1) `python3 plugin/tests/run.py test_map_room test_docs test_docexamples` → exit 0 · Ran 79 tests in 13.2s (21 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 21.5 s); 58 more green in the cache / OK [ran] [tree ae44133e94ac] [world c30dcdb9a4] (2026-11-22T21:32:45Z)
- (step 1) `python3 plugin/tests/run.py test_map_room -k 160_characters` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: MapRoom 0s; cpu 0.7 s) / OK [ran] [tree ae44133e94ac] [world c30dcdb9a4] (2026-11-22T21:32:45Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree ae44133e94ac] [world c30dcdb9a4] (2026-11-22T21:32:45Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e6fd527e5)` → as recorded before the merge, after lane tip e6fd527e5 [tree ae44133e94ac] (2026-11-22T21:32:45Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e6fd527e5)` → as recorded before the merge, after lane tip e6fd527e5 [tree ae44133e94ac] (2026-11-22T21:32:45Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e6fd527e5)` → as recorded before the merge, after lane tip e6fd527e5 [tree ae44133e94ac] (2026-11-22T21:32:45Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e6fd527e5)` → as recorded before the merge, after lane tip e6fd527e5 [tree ae44133e94ac] (2026-11-22T21:32:45Z)
## Log
- 2026-11-19T12:55:51Z created
- 2026-11-19T12:55:59Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_map_room test_docs test_docexamples`
- 2026-11-19T12:55:59Z set priority=urgent
- 2026-11-19T12:55:59Z set status=planned
- 2026-11-19T12:56:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5361.builder.md
- 2026-11-19T12:56:20Z focused
- 2026-11-19T12:56:20Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-19T12:56:31Z set scope=['MASTER.md', 'plugin/tests/test_map_room.py']
- 2026-11-19T13:00:55Z set scope=['MASTER.md', 'plugin/tests/test_map_room.py', 'docs/map/files-lib-1.md', 'docs/map/files-lib-3.md']
- 2026-11-19T13:40:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T13:47:02Z set scope=['MASTER.md', 'plugin/tests/test_map_room.py', 'docs/map/files-lib-1.md', 'docs/map/files-lib-2.md', 'docs/map/files-lib-3.md', 'docs/map/files-lib-4.md']
- 2026-11-19T14:11:30Z check started on e6fd527e5 (pid 3596973, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5361.log)
- 2026-11-19T14:11:30Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T14:45:53Z repo-shape modules green on e6fd527e5: the check runs the rest without the classes
- 2026-11-19T14:45:53Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T14:57:37Z left out of a merge train: its merge turns the gates red: claude plugin test mods/foreman-ui; blamed: bisection, 2 probe(s) of the whole red gate
    (pass) an empty panel says what it lacks once: in its picture, not again in its foot [528.60ms]
    (pass) off the terminal each panel is its words; a session starts on the page the store kept [901.95ms]
    
    tests/render-cost.test.tsx:
    (pass) render cost: the pane and the band on the busy view, median ms per mount (T-3701) [4199.58ms]
    (pass) render cost: the pane and the band on the golden view, median ms per mount (T-3701) [3318.52ms]
    
    tests/replay.test.tsx:
    (pass) replay: the pane draws from a recorded view with no live session (T-1534) [1172.03ms]
    (pass) replay: a second run in a fresh world draws the same bytes (T-1534) [628.04ms]
    (pass) replay: the pane draws its golden frame, else tools/pane_replay.py golden --update (T-1670) [517.10ms]
    
     216 pass
     1 fail
    Ran 217 tests across 9 files. [51.58s]
- 2026-11-21T07:14:18Z its lane's check is red: no failing class recorded (tip e6fd527e5; no retry until the tip moves)
- 2026-11-21T21:02:58Z merged worktree-agent-a46b9d0722eea54f9 in merge train
- 2026-11-21T21:07:18Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 33 tests in 11.7s (10 jobs, 16 at a time; slowest: TaskLifecycle 1s, BoardClose 1s, MapRoom 1s; cpu 12.5 s); 101 more green in the cache / FAILED (4 classes: test_docs.MapShards, test_docs.PluginFiles, test_map_room.MapRoom, test_docexamples.DocExamples); test_docs… @ 454a45e292a9 e6fd527e5 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T02:15:50Z land: close refused: T-5361 not finished, nothing ran: 1 thing missing; T-5361: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; its lane is kept @ 454a45e292a9 e6fd527e5 c17377dad809
- 2026-11-22T03:00:17Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 88 tests in 35.0s (20 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, DocsProof 4s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 30.3 s); 78 more green in the cache / FAILED (4 classes: test_docs… @ 01ce524322fc e6fd527e5 022bffa543a5
- 2026-11-22T05:47:08Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 55 tests in 33.4s (11 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 17.9 s; waited 15 s of 33 s wall for a slot (46%), 67 s summed over jobs); 79 more green in the cache / FAILED (2 classes: test_docexamples.DocExamples, test_map_r… @ 42b187c7c1d8 e6fd527e5 21a0d53dc266
- 2026-11-22T09:20:08Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 109 tests in 56.5s (26 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 7s, DocsProof 7s; cpu 32.3 s; waited 19 s of 56 s wall for a slot (34%), 105 s summed o… @ 91e1909ad7ad e6fd527e5 ce39acb3012d
- 2026-11-22T11:40:27Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 37 tests in 9.0s (26 jobs, 16 at a time; slowest: TaskLifecycle 1s, DocsProof.test_docs_proof_a_trusted_tree_runs_fenced_commands_and_checks_help 1s, MapRoom 1s; cpu 14.6 s); 97 more green in the cache / FAILED (2 classes: test_map_room.MapRoom, test_docexamples.Do… @ bd60e48ee6d4 e6fd527e5 5af88468e98d
- 2026-11-22T12:16:07Z settled: test_docs.PluginFiles, test_guard.KnownVars, test_map_room.MapRoom, test_run.EnvClassified pass on 1ce75892a; the revert of 31a3c3b90 did not apply and none is needed (fixed forward)
- 2026-11-22T16:33:11Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 38 tests in 24.8s (11 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 20.7 s); 98 more green in the cache / FAILED (1 classes: test_map_room.MapRoom); test_map_room.MapRoom; step 1: python3 plugin/tests/run.py test_map_room -k 160_ch… @ 985b9776f84c e6fd527e5 7feb5fa749b2
- 2026-11-22T17:48:16Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 67 tests in 31.9s (17 jobs, 16 at a time; slowest: DocsProof 4s, TaskLifecycle 2s, MapRoom 1s; cpu 22.3 s; waited 5 s of 32 s wall for a slot (17%), 61 s summed over jobs); 75 more green in the cache / FAILED (1 classes: test_map_room.MapRoom); test_map_room.MapRoo… @ 69b599f798cd e6fd527e5 df566f2316e5
- 2026-11-22T18:08:00Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 37 tests in 22.0s (11 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, HelpAnswers 1s; cpu 22.4 s); 99 more green in the cache / FAILED (1 classes: test_map_room.MapRoom); test_map_room.MapRoom; step 1: python3 plugin/tests/run.py test_map_room -k 160_c… @ 044c6afa371a e6fd527e5 97c3e109a7ec
- 2026-11-22T18:23:42Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 122 tests in 22.6s (36 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 5s, DocsProof 2s, Site 2s; cpu 32.3 s); 14 more green in the cache / FAILED (1 classes: test_map_room.MapRoom); test_map_room.MapRoom; step 1: python3 plugin/te… @ f1817484ba17 e6fd527e5 2e208afcb966
- 2026-11-22T18:36:17Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 136 tests in 23.4s (41 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, DocsProof 5s, Site 3s; cpu 26.3 s; waited 13 s of 23 s wall for a slot (55%), 163 s summed over jobs) / FAILED (1 classes: test_map_room.MapRoom); test_map_… @ 0ce810e919eb e6fd527e5 820db489e5eb
- 2026-11-22T18:57:07Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 91 tests in 22.8s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 26.6 s; left free slots to others: fair share 2 s of 23 s wall); 45… @ bcf1a3af1763 e6fd527e5 e1d06e665871
- 2026-11-22T20:17:36Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 98 tests in 39.2s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 14s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 10s, DocsProof 9s; cpu 30.4 s; waited 10 s of 39 s wall for a slot (26%), 107 s summed o… @ 414b6e82e59a e6fd527e5 f5b8d4d4d56b
- 2026-11-22T20:59:41Z land: close refused: T-5361 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_map_room test_docs test_docexamples → ✗ exit 1 · Ran 81 tests in 27.6s (23 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, Site 2s; cpu 31.5 s; left free slots to others: fair share 1 s of 28 s wall); 56 more green in the cache / FAILED (1 classes: test_map_room.Ma… @ b01b483a9660 e6fd527e5 97dd67cf1279
- 2026-11-22T21:32:49Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:32:55Z done
- 2026-11-22T21:32:55Z land: close commit pending
- 2026-11-22T22:30:46Z committed 805962d8a (1 file)
- 2026-11-22T22:30:50Z land: close committed
- 2026-11-22T22:30:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a46b9d0722eea54f9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4562 [CLEAN S, done, 1 steps] CLEAN: MASTER.md has about 2.1 KB left of its 90000 bytes, so any lane that adds to an… — lesson: Move prose out of a capped index into a…
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-4702 [CLEAN S, done, 1 steps] Split docs/map/ops-3.md: move its Sampo Code section to a new shard ops-4.md with its MASTER.md index links (ops-3 had 2010 bytes left, T…
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
## Close fields
CHANGELOG: MASTER.md's 34 over-long file-map index lines are cut to their first words and a shard link, and a doc test refuses a new one over 160 characters, so MASTER keeps 21 KB of room (T-5361)
TITLE: MASTER.md index lines cut to 160 characters, a test refuses longer (T-5361)
LESSON: A capped index needs a per-line limit enforced by a test; a total-size cap alone lets a few lines eat the room.
NUMBERS: MASTER.md size: 74871 to 68948 bytes (wc -c); room under the 90000 cap: 15129 to 21052; over-long index lines: 34 to 0
DOCS: docs/map/files-lib-1.md, docs/map/files-lib-3.md
WHY-NOT-CAUGHT: none: no test bounded a single index line; only the whole file's size was checked
## Measurements
MASTER.md size: 74871 to 68948 bytes (wc -c); room under the 90000 cap: 15129 to 21052; over-long index lines: 34 to 0
## Why not caught
none: no test bounded a single index line; only the whole file's size was checked
## Lessons
- A capped index needs a per-line limit enforced by a test; a total-size cap alone lets a few lines eat the room.
## Files touched
- .fm-scratch/chk.py
- docs/map/files-lib-3.md
- docs/map/files-lib-1.md
- .fm-scratch/cut.py
- plugin/tests/test_map_room.py
- MASTER.md
- docs/map/files-lib-4.md
- docs/map/files-lib-2.md
- .fm-scratch/dup.py
- .fm-scratch/dedupe.py
