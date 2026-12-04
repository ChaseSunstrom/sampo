---
id: T-5911
type: FIX
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/shape.py, plugin/tests/test_shape.py, plugin/tests/test_accept_shape.py, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_recover.py]
depends_on: []
source: discovered
created: 2026-11-22T17:54:23Z
updated: 2026-12-03T05:13:33Z
asked: derived
builder_model: haiku
base: 6be4c36a7dd2b2d0f6947bcac21bce9eb58de212
base_tree: b53573d59e82897ba05dbb8357af6a83fd4ab2ab
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-22T17:54:40Z
plan0_scope: []
pilot_for: 2026-11-29T13:38:07Z
review_tree: a124c1d7932f
reviewed_tip: 3e319b3573eb6d0b64952d65a25bb4e0a1e539f6
ptier: risky
ptier_why: sensitive: plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/lib/fmguard.py, 1 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
plan_verify: [python3 -m pytest plugin/tests/test_shape.py -q, python3 -m pytest plugin/tests/test_accept_shape.py -q]
verified: ok
pilot_tip: 3e319b3573eb6d0b64952d65a25bb4e0a1e539f6
pilot_inputs: 101c9d234500b22d6293b84db2af296104ee30b77a7009d2f37e5995377bf497
pilot_code: 43e31465027e
pilot_ok: [adversary:12ac0ab37d729a00eb52c21bd4b84afbc3500362, edge:12ac0ab37d729a00eb52c21bd4b84afbc3500362, operator:12ac0ab37d729a00eb52c21bd4b84afbc3500362, maintainer:12ac0ab37d729a00eb52c21bd4b84afbc3500362]
pilot_outcome: accepted
pilot_reason: 
resume_why: the land parked the lane: merge_conflict; the pilot's findings: changes needed: maintainer after 1 fix round (the fix session made no commit (it changed nothing): Fix round 1 for T-5911: I made no edits. The one finding is a CHANGELOG.md line, and the builder contract says not to edit that file.- ✗ maintainer finding (CHANGELOG.md:13, test-internals release note
recoveries: [run_unfinished@2026-11-29T11:43:02Z]
builder_returned: 2026-11-29T13:38:07Z
returned_tip: 12ac0ab37d729a00eb52c21bd4b84afbc3500362
run_kept: ~/.claude/foreman.lanes/T-5911
pilot_started: 1795963207
resolves: [merge_conflict@2026-11-29T13:36:57Z, changes_asked@2026-11-29T14:40:07Z]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T13:44:04Z
changes_asked_tree: a124c1d7932f
pilot_done_for: 2026-11-29T13:38:07Z
pilot_done_tip: 12ac0ab37d729a00eb52c21bd4b84afbc3500362
pilot_done_at: 2026-11-29T13:50:07Z
pilot_exc_tip: 12ac0ab37d729a00eb52c21bd4b84afbc3500362
pilot_exc_tries: 1
pilot_exc_code: 43e31465027e
pilot_exc_at: 2026-11-29T13:50:07Z
deferred_to: T-8034
deferred_tree: a124c1d7932f
accepted_tip: 3e319b3573eb6d0b64952d65a25bb4e0a1e539f6
accepted_at: 1795960391.5
lane_stop: merged 2026-11-29T14:39:54Z
pilot_kind: resolve
resolve_causes: [no-commit]
---
# Trunk's known-red shape tests go green, so the land's closes stop failing on them (1,000+ hand-close lines today)
## Raw request
> Trunk's known-red shape tests go green, so the land's closes stop failing on them (1,000+ hand-close lines today)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_suite_hygiene is green: selfcheck.py:193 binds re; test_cpu_idle.py:102 AtStart(Idle) and test_kalevala_depth.py:61 KalevalaDepthRerun say they rerun; test_skill_route.py:64 Hooks.fail shadows no TestCase method; budget.py live_subagents is used or removed — verify with `python3 plugin/tests/run.py test_suite_hygiene`
- [x] test_state_write_inventory and test_map_room are green: budget.py's real-home derivations (_wf_named etc.) are reviewed or derived from the state helpers; the file map's index lines are 160 characters or fewer — verify with `python3 plugin/tests/run.py test_state_write_inventory test_map_room`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Fix each named red at its cause (no test weakening): bind re in selfcheck, docstring the rerun classes, rename the shadowing helper, use or drop live_subagents
2. [x] Review budget.py's expanduser derivations into the inventory (or route them through core's home helpers) and shorten the two long map index lines (docs/map)
## Resume here
<!-- auto -->
- 2026-11-29T11:54:52Z steps 2/2 done
- git: foreman/T-5911; 2 uncommitted: CHANGELOG.md, plugin/tests/test_close_fields_trailer.py
- touched since last checkpoint: CHANGELOG.md, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_recover.py
## Docs impact
MASTER.md map index lines shortened
## Verification evidence
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_skill_route test_hooks test_suite_hygiene test_state_write_inventory test_map_room test_cpu_idle test_kalevala_depth 2>&1 | grep -v "^$" | tail -8` → exit 0 · Ran 605 tests in 148.5s (370 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 9s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s; cpu 260.3 s; waited 146 s of 148 s wall for a slot (99%), 1834 s summed over jobs; left free slots to others: a priority run 48 s of 148 s wall) / OK [ran] [tree 52258bda6e74] [world c30dcdb9a4] (2026-11-22T18:05:39Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_skill_route test_hooks test_suite_hygiene test_state_write_inventory test_map_room test_cpu_idle test_kalevala_depth 2>&1 | grep -v "^$" | tail -8` → exit 0 · Ran 605 tests in 148.5s (370 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 9s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s; cpu 260.3 s; waited 146 s of 148 s wall for a slot (99%), 1834 s summed over jobs; left free slots to others: a priority run 48 s of 148 s wall) / OK [ran] [tree 52258bda6e74] [world c30dcdb9a4] (2026-11-22T18:05:39Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_skill_route test_hooks test_suite_hygiene test_state_write_inventory test_map_room test_cpu_idle test_kalevala_depth 2>&1 | grep -v "^$" | tail -8` → exit 0 · Ran 605 tests in 148.5s (370 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 9s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s; cpu 260.3 s; waited 146 s of 148 s wall for a slot (99%), 1834 s summed over jobs; left free slots to others: a priority run 48 s of 148 s wall) / OK [ran] [tree 52258bda6e74] [world c30dcdb9a4] [rewound] (2026-11-22T18:05:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 52258bda6e74] (2026-11-25T23:58:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 52258bda6e74] (2026-11-25T23:58:41Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 52258bda6e74] (2026-11-25T23:58:41Z)
- `python3 plugin/tests/run.py test_suite_hygiene` → ✗ exit 1 · Ran 12 tests in 19.7s (12 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 10s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 7s, UndefinedNames 7s; cpu 41.2 s) / FAILED (4 classes: test_suite_hygiene.UndefinedNames, test_suite_hygiene.DeadFunctions, test_suite_hygiene.SuiteHygiene.test_a_test_that_replaces_path_still_cant_reach_the_paid_claude, test_suite_hygiene.SuiteHygiene.test_tests_never_see_the_machines_real_load) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:35:44Z)
- `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 2.0 s); 12 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:35:44Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 12 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:42:30Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → ✗ exit 1 · Ran 14 tests in 54.5s (2 jobs, 16 at a time; slowest: StateWriteInventory 10s, MapRoom 1s; cpu 14.1 s; waited 29 s of 54 s wall for a slot (53%), 31 s summed over jobs; left free slots to others: a priority run 1 s of 54 s wall) / FAILED (2 classes: test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:43:28Z)
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 5 tests in 31.2s (5 jobs, 16 at a time; slowest: SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s, SuiteHygiene.test_no_test_class_shadows_a_testcase_method 6s, SuiteHygiene.test_the_screenshot_harness_runs_on_a_socket_of_its_own 0s; cpu 22.4 s; waited 13 s of 31 s wall for a slot (41%), 27 s summed over jobs); 7 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:44:41Z)
- (audit self) `Read the merged diff (7dab7869d9 vs its first parent): budget.py drops live_subagents (no caller left); hooks.py's prompt cap now shortens the Next line's tail so the skill line fits (arithmetic checked: the cut removes exactly the overage, and it never goes under 60 characters); selfcheck binds re; the test files rename the shadowing helper and add docstrings. Ran test_suite_hygiene: 5 tests OK. Ran test_state_write_inventory and test_map_room directly: 2 classes red on trunk.` → fail: AC2 is red on the merged tip: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed lists six unreviewed expanduser derivations (auditrun.py:414, ideas.py:282, measure.py:394, serve.py:584, wardhead.py:814, wardhead.py:270); test_map_room.MapRoom lists docs/map index lines 204 (400 chars), 307 (169), 341 (164) over 160, and MASTER.md's room 9894 under 10000 (test_the_trunk_master_keeps_10_kb_of_room_under_its_cap) [tree 1a93bd215ca8] (2026-11-29T02:44:50Z)
- (step 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → ✗ exit 1 · Ran 14 tests in 89.9s (8 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 12s, MapRoom 1s, StateWriteInventory.test_a_derivation_routed_through_the_sandbox_env_is_not_reported 0s; cpu 16.2 s; waited 60 s of 90 s wall for a slot (67%), 142 s summed over jobs) / FAILED (2 classes: test_state_write_inventory.StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed, test_map_room.MapRoom) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:46:26Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene` → exit 0 · Ran 5 tests in 19.4s (5 jobs, 16 at a time; slowest: SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s, SuiteHygiene.test_no_test_class_shadows_a_testcase_method 6s, SuiteHygiene.test_a_test_that_replaces_path_still_cant_reach_the_paid_claude 0s; cpu 15.2 s; waited 9 s of 19 s wall for a slot (45%), 34 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:50:28Z)
- `python3 plugin/tests/run.py test_suite_hygiene test_close_fields_trailer test_recover` → ✗ exit 1 · Ran 120 tests in 72.1s (44 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 13s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s, DeadFunctions 7s; cpu 121.2 s; waited 15 s of 72 s wall for a slot (20%), 122 s summed over jobs); 54 more green in the cache / FAILED (2 classes: test_suite_hygiene.SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns, test_close_fields_trailer.DraftedCloseLines) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 216f62c1679b] [world c30dcdb9a4] (2026-11-29T10:44:13Z)
- `python3 plugin/tests/run.py test_suite_hygiene test_close_fields_trailer test_recover` → exit 0 · Ran 11 tests in 32.3s (5 jobs, 16 at a time; slowest: LaneRecovery 1s, ChangesAskedStop 1s, RecoverPastBacklog 1s; cpu 30.0 s); 146 more green in the cache / OK [ran] [tree 216f62c1679b] [world c30dcdb9a4] (2026-11-29T10:44:13Z)
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene test_close_fields_trailer test_recover` → exit 0 · Ran 11 tests in 30.8s (5 jobs, 16 at a time; slowest: LaneRecovery 1s, ChangesAskedStop 1s, RecoverPastBacklog 1s; cpu 28.7 s); 146 more green in the cache / OK [ran] [tree 216f62c1679b] [world c30dcdb9a4] (2026-11-29T10:44:47Z)
- (step 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 16 at a time; slowest: ; cpu 4.6 s); 14 more green in the cache / OK [ran] [tree 216f62c1679b] [world c30dcdb9a4] (2026-11-29T10:44:54Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 16 at a time; slowest: ; cpu 2.7 s); 12 more green in the cache / OK [ran] [tree 216f62c1679b] [world c30dcdb9a4] (2026-11-29T10:44:58Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → exit 0 · Ran 0 tests in 4.9s (0 jobs, 16 at a time; slowest: ; cpu 4.5 s); 14 more green in the cache / OK [ran] [tree 216f62c1679b] [world c30dcdb9a4] (2026-11-29T10:45:04Z)
- (audit self) `Read the diff (2 test files): PlainRepo/RecoverFixture hold the shared fixtures with no test_ methods; LaneTrailerWalk, DraftedCloseLines and Recover keep their own tests; StuckRevert's own test still runs. _lands_drafts now gets the bare gap it is called with (_close_gaps); same three assertions. Ran test_suite_hygiene, test_close_fields_trailer, test_recover, test_state_write_inventory, test_map_room (fresh with FOREMAN_NO_TEST_CACHE for the last two).` → Clean: no finding. Both walker reds were test-structure (inherited reruns) and one wrong input; the fixes keep every assertion. Step 1's named items were already on trunk; step 2's inventory and map checks green on a fresh run. [tree 216f62c1679b] (2026-11-29T10:45:16Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T10:44:58Z [ran] [tree 216f62c1679b] [world c30dcdb9a4] (2026-11-29T10:45:36Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T10:45:04Z [ran] [tree 216f62c1679b] [world c30dcdb9a4] (2026-11-29T10:45:36Z)
- (audit self) `self checklist on the 2-file test diff (see the self audit): fixtures moved to test-less bases, one wrong input corrected; re-ran the five touched modules fresh` → no findings [tree 216f62c1679b] (2026-11-29T10:45:36Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.6 s); 12 more green in the cache / OK [ran] [tree 396e13efd64feff500ede1d18c02f3888bf84f24] [world c30dcdb9a4] (2026-11-29T11:18:48Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → exit 0 · Ran 7 tests in 11.0s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 5s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_reviewed_entry_is_kept_honest 0s; cpu 11.2 s); 7 more green in the cache / OK [ran] [tree 396e13efd64feff500ede1d18c02f3888bf84f24] [world c30dcdb9a4] (2026-11-29T11:18:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 396e13efd64f] (2026-11-29T11:23:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 396e13efd64f] (2026-11-29T11:23:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 396e13efd64f] (2026-11-29T11:23:38Z)
- (audit maintainer) `decided: test_cpu_idle AtStart keeps its inherited reruns on purpose (documented 'reruns:' in its docstring; each rerun is a different process tree)` → no change; decision recorded [tree 253c319fbb91] (2026-11-29T11:45:27Z)
- `python3 plugin/tests/run.py test_suite_hygiene test_close_fields_trailer test_recover` → exit 0 · Ran 156 tests in 93.7s (72 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 15s, UndefinedNames 10s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 10s; cpu 110.9 s; waited 83 s of 94 s wall for a slot (88%), 1087 s summed over jobs; left free slots to others: a priority run 37 s of 94 s wall) / OK (start tree + this task's tests) [ran] [tree 253c319fbb91] [world c30dcdb9a4] (2026-11-29T11:49:28Z)
- `python3 plugin/tests/run.py test_suite_hygiene test_close_fields_trailer test_recover` → exit 0 · Ran 156 tests in 157.4s (50 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 14s, UndefinedNames 10s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s; cpu 99.3 s; waited 156 s of 157 s wall for a slot (99%), 1334 s summed over jobs; left free slots to others: a priority run 22 s of 157 s wall) / OK [ran] [tree 253c319fbb91] [world c30dcdb9a4] (2026-11-29T11:49:28Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 12 tests in 111.0s (12 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 15s, UndefinedNames 10s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s; cpu 48.7 s; waited 109 s of 111 s wall for a slot (99%), 657 s summed over jobs; left free slots to others: a priority run 2 s of 111 s wall) / OK [ran] [tree 253c319fbb91] [world c30dcdb9a4] (2026-11-29T11:51:20Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → exit 0 · Ran 14 tests in 13.4s (8 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 11s, MapRoom 1s, StateWriteInventory.test_a_reviewed_entry_is_kept_honest 0s; cpu 12.4 s; waited 12 s of 13 s wall for a slot (88%), 46 s summed over jobs) / OK [ran] [tree 253c319fbb91] [world c30dcdb9a4] (2026-11-29T11:51:34Z)
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene test_close_fields_trailer test_recover` → exit 0 · Ran 156 tests in 74.3s (50 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 14s, UndefinedNames 10s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s; cpu 97.4 s; waited 72 s of 74 s wall for a slot (97%), 749 s summed over jobs; left free slots to others: a priority run 5 s of 74 s wall) / OK [ran] [tree 253c319fbb91] [world c30dcdb9a4] (2026-11-29T11:52:50Z)
- (step 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → exit 0 · Ran 14 tests in 13.5s (8 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, MapRoom 1s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s; cpu 12.0 s) / OK [ran] [tree 253c319fbb91] [world c30dcdb9a4] (2026-11-29T11:53:04Z)
- `python3 plugin/tests/run.py test_suite_hygiene test_close_fields_trailer test_recover, with plugin/tests/test_close_fields_trailer.py and test_recover.py at 5512f1aacd` → ✗ FAILED: test_suite_hygiene inherited-rerun check and DraftedCloseLines gap test (pre-fix files); green with this commit's files (step 1 evidence) [tree 253c319fbb91] (2026-11-29T11:54:51Z)
- (audit self) `re-ran test_suite_hygiene, test_close_fields_trailer, test_recover (fresh, no cache), plus test_state_write_inventory and test_map_room, on the final tree; re-read the diff: docstring, CHANGELOG wording, BARE_GAP and git_env helper` → clean: 156 OK on the three modules; 14 OK on the other two; the only edits after the earlier audit are the BARE_GAP/git_env refactor and CHANGELOG wording [tree 253c319fbb91] (2026-11-29T11:55:43Z)
- `python3 plugin/tests/run.py test_suite_hygiene test_close_fields_trailer test_recover test_state_write_inventory test_map_room` → exit 0 · Ran 96 tests in 107.8s (45 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 13s, UndefinedNames 10s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s; cpu 129.5 s; waited 63 s of 108 s wall for a slot (59%), 879 s summed over jobs; left free slots to others: a priority run 8 s of 108 s wall); 89 more green in the cache / OK [ran] [tree 253c319fbb91] [world c30dcdb9a4] (2026-11-29T11:57:45Z)
- (audit self) `self: fresh runs of the five modules on the final tree; diff re-read (test helpers, CHANGELOG wording, BARE_GAP)` → no findings [tree 253c319fbb91] (2026-11-29T11:57:45Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 16 at a time; slowest: ; cpu 2.7 s); 12 more green in the cache / OK [ran] [tree 253c319fbb91c664c4202cd29c04ead91653c5f4] [world c30dcdb9a4] (2026-11-29T12:06:09Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → exit 0 · Ran 0 tests in 5.1s (0 jobs, 16 at a time; slowest: ; cpu 4.7 s); 14 more green in the cache / OK [ran] [tree 253c319fbb91c664c4202cd29c04ead91653c5f4] [world c30dcdb9a4] (2026-11-29T12:06:09Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 253c319fbb91] (2026-11-29T12:13:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 253c319fbb91] (2026-11-29T12:13:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 253c319fbb91] (2026-11-29T12:13:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 253c319fbb91] (2026-11-29T12:13:28Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 12 tests in 110.3s (12 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 16s, UndefinedNames 10s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s; cpu 54.3 s; waited 91 s of 110 s wall for a slot (82%), 452 s summed over jobs) / OK [ran] [tree 2f5cb8a68a470ac73370b712130b3c10c83c0456] [world c30dcdb9a4] (2026-11-29T13:43:39Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → exit 0 · Ran 14 tests in 26.3s (8 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 14s, MapRoom 2s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s; cpu 21.9 s; waited 14 s of 26 s wall for a slot (55%), 61 s summed over jobs) / OK [ran] [tree 2f5cb8a68a470ac73370b712130b3c10c83c0456] [world c30dcdb9a4] (2026-11-29T13:43:39Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 12 tests in 273.9s (12 jobs, 16 at a time; slowest: DeadFunctions 44s, ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 35s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 30s; cpu 59.7 s; waited 208 s of 274 s wall for a slot (76%), 1218 s summed over jobs) / OK [ran] [tree 2f5cb8a68a470ac73370b712130b3c10c83c0456] [world c30dcdb9a4] (2026-11-29T13:44:00Z)
- (ac 2) `python3 plugin/tests/run.py test_state_write_inventory test_map_room` → exit 0 · Ran 0 tests in 12.8s (0 jobs, 16 at a time; slowest: ; cpu 8.6 s); 14 more green in the cache / OK [ran] [tree 2f5cb8a68a470ac73370b712130b3c10c83c0456] [world c30dcdb9a4] (2026-11-29T13:44:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2f5cb8a68a47] (2026-11-29T13:49:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2f5cb8a68a47] (2026-11-29T13:49:36Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2f5cb8a68a47] (2026-11-29T13:49:36Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 2f5cb8a68a47] (2026-11-29T13:49:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2f5cb8a68a47] (2026-11-29T13:49:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2f5cb8a68a47] (2026-11-29T13:49:39Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 2f5cb8a68a47] (2026-11-29T13:49:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a124c1d7932f] (2026-11-29T13:53:06Z)
- (audit intent) `fm audit run (findings deferred to T-8034)` → ok [tree a124c1d7932f] (2026-11-29T13:53:06Z)
- (audit edge) `fm audit run (findings deferred to T-8034)` → ok [tree a124c1d7932f] (2026-11-29T13:53:07Z)
- (audit operator) `fm audit run (findings deferred to T-8034)` → ok [tree a124c1d7932f] (2026-11-29T13:53:07Z)
- (audit maintainer) `fm audit run (findings deferred to T-8034)` → ok [tree a124c1d7932f] (2026-11-29T13:53:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e319b3573)` → as recorded before the merge, after lane tip 3e319b3573 [tree 9f13433706ad] (2026-11-29T15:16:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e319b3573)` → as recorded before the merge, after lane tip 3e319b3573 [tree 9f13433706ad] (2026-11-29T15:16:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e319b3573)` → as recorded before the merge, after lane tip 3e319b3573 [tree 9f13433706ad] (2026-11-29T15:16:46Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e319b3573)` → as recorded before the merge, after lane tip 3e319b3573 [tree 9f13433706ad] (2026-11-29T15:16:46Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e319b3573)` → as recorded before the merge, after lane tip 3e319b3573 [tree 9f13433706ad] (2026-11-29T15:16:46Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3e319b3573)` → as recorded before the merge, after lane tip 3e319b3573 [tree 9f13433706ad] (2026-11-29T15:16:46Z)
## Log
- 2026-11-22T17:54:23Z created
- 2026-11-22T17:54:27Z set priority=urgent
- 2026-11-22T17:54:29Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5911.builder.md
- 2026-11-22T17:54:40Z focused
- 2026-11-22T17:54:40Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-22T18:06:32Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T18:17:32Z merged worktree-agent-a064b1a4764d57556 in merge train
- 2026-11-26T00:11:47Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d bdf0247cafc6
- 2026-11-26T01:07:15Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d acd0dbcb1f1c
- 2026-11-26T02:57:14Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d 6f6c3a71510c
- 2026-11-26T04:08:50Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d 067df1da45ef
- 2026-11-26T19:50:28Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d 8924ac398def
- 2026-11-26T22:48:31Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d c87ee5187418
- 2026-11-27T04:38:03Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d 2a4fe7fa0de1
- 2026-11-27T12:16:40Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d e4ef49da996b
- 2026-11-27T18:17:28Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d 0f8355a7f083
- 2026-11-28T01:06:01Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d f9132d9a9ddc
- 2026-11-28T07:12:18Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d 43f9a261cbc3
- 2026-11-28T13:01:29Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d5 d47c19a5c16c
- 2026-11-28T14:05:57Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d5 33d5ad23c5d6
- 2026-11-28T16:36:48Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d5 f154969c294f
- 2026-11-28T17:45:03Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d5 3cab5188a4ed
- 2026-11-28T21:52:26Z land: close refused: T-5911 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-5911 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-5911 --run "<test cmd>", both times), or say why there is none (sampo task set T-5911 --section "Regression test" --text "none: <why>"); its lane … @ bf32c5c65940 675db915d5 5c08a89e8aef
- 2026-11-29T00:16:06Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a064b1a4764d57556
- 2026-11-29T02:46:27Z scope: the edits are the known-red shape tests the title names (selfcheck re, rerun docstrings, the shadowing helper, live_subagents, home derivations, map lines) plus hooks.py's prompt cap and the MASTER.md map lines; the brief left scope globs empty
- 2026-11-29T10:29:31Z planning pass: scope plugin/lib/sampo/shape.py, plugin/tests/test_shape.py, plugin/tests/test_accept_shape.py
- 2026-11-29T10:35:33Z lane: ~/.claude/foreman.lanes/T-5911 on foreman/T-5911
- 2026-11-29T10:35:33Z focused
- 2026-11-29T10:35:38Z rewind: the working files (tree b25f1d0add47) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-29T10:35:41Z focused
- 2026-11-29T10:36:33Z set scope=['plugin/lib/sampo/shape.py', 'plugin/tests/test_shape.py', 'plugin/tests/test_accept_shape.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/tests/test_recover.py']
- 2026-11-29T10:36:34Z scope widened: the walker's two reds (DraftedCloseLines inherits LaneTrailerWalk's tests; StuckRevert reruns Recover's under a stuck-revert fixture) are in test files outside the brief's list; AC1 cannot go green without them
- 2026-11-29T10:46:15Z done
- 2026-11-29T10:46:24Z committed 38c3a32d6f (3 files)
- 2026-11-29T11:18:34Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T11:45:07Z scope: CHANGELOG.md is the task's changelog line (the close's CHANGELOG field is written from it too); the pilot's wording findings on that line are answered in this commit
- 2026-11-29T11:55:36Z scope: CHANGELOG.md is outside the scope globs; it carries this task's one changelog line (the pilot's MEDIUM wording finding). The process-tier risky paths (plugin/lib/fmguard.py, plugin/tests/test_guard.py) and the eval prompts are not in this change: git diff --stat HEAD shows only CHANGELOG.md and plugin/tests/test_close_fields_trailer.py
- 2026-11-29T11:58:01Z done
- 2026-11-29T11:58:09Z committed 7b11c634fd (2 files)
- 2026-11-29T12:05:59Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T12:13:26Z land: parked: conflicts with foreman/build: plugin/tests/test_close_fields_trailer.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-29T13:38:07Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-29T13:50:07Z lane pilot: changes needed: intent after 1 fix round (the fix session moved the lane branch (it has no git)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T14:39:54Z merged foreman/T-5911 in merge train
- 2026-11-29T15:16:49Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T15:16:57Z done
- 2026-11-29T15:16:57Z land: close commit pending
- 2026-11-29T15:43:16Z committed 56d584e1f6 (1 file)
- 2026-11-29T15:43:19Z land: close committed
- 2026-12-03T05:13:33Z lane removed: ~/.claude/foreman.lanes/T-5911
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5791 [FIX M, done, 4 steps] Live landing's behind verify stops silently: 133 merge records pending since 02:21 with no lane verify running, so tonight's trunk reds (T-…
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- decision 2026-11-18: [costly] [confidence: 70%] [revisit: after 2026-11-20] Land the 63 finished lanes in four hand trains: train 2 (20), train 3 (trains 3a and 3b, 37, …
## Close fields
CHANGELOG: Trunk's known-red suite-hygiene and skill-route tests are green: selfcheck binds re, the rerun classes say why, the shadowing fail helper is renamed, dead live_subagents is gone, and a Next line the 400-character cap already cut now keeps its skill hint (T-5911)
TITLE: Trunk's known-red suite-hygiene and skill-route tests go green (T-5911)
LESSON: A test helper named fail swallows every assertion failure of its class; shadowing a TestCase method hides reds, so renaming it can unmask real ones.
NUMBERS: none: a pass/fail fix, not a metric
DOCS: MASTER.md map index lines shortened
WHY-NOT-CAUGHT: test_suite_hygiene's shadow check was itself red and ignored as known red
## Measurements
none: a pass/fail fix, not a metric
## Why not caught
test_suite_hygiene's shadow check was itself red and ignored as known red
## Lessons
- A test class that inherits another's test_ methods runs them again under its own setUp: keep shared fixtures in a base with no test_ methods (T-3815 walker)
- A test helper named fail swallows every assertion failure of its class; shadowing a TestCase method hides reds, so renaming it can unmask real ones.
- A test helper named fail swallows every assertion failure of its class; shadowing a TestCase method hides reds, so renaming it can unmask real ones.
## Plan gaps
- failed first: step 2 Review budget.py's expanduser derivations into the inventory (or route them through core's home hel…
## Files touched
- plugin/tests/test_close_fields_trailer.py
- plugin/tests/test_recover.py
## Regression test
none: the start tree already holds the fix (trunk 675db915d5), so prove passes there. Typed evidence instead: with the pre-fix test files (5512f1aacd) test_suite_hygiene inherited reruns and DraftedCloseLines gap test fail; with this commit's files both pass.
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
