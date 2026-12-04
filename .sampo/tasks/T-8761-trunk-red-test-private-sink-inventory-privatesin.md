---
id: T-8761
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/sinks.py, plugin/tests/test_private_terms.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_pm_reopen.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_state_write_inventory.py, plugin/tests/state_write_pins.json, plugin/tests/test_fast_equiv.py, plugin/tests/test_recover.py, MASTER.md, docs/map/files-lib-8.md, docs/map/guide-1.md, plugin/lib/sampo/cpu.py, plugin/lib/sampo/custompanels.py]
depends_on: []
source: trunk-red
created: 2026-11-30T09:38:46Z
updated: 2026-11-30T13:00:38Z
asked: derived
trigger: trunk-red
trigger_key: aaa72d4a41c87d58
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase]
base: 4a2e62349752af91154b680f69c7a7e80476e851
base_tree: b1b152c35d85f30356e89d1d04bd4381b047f0d8
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T10:53:39Z
plan0_scope: [plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/sinks.py, plugin/tests/test_private_terms.py]
builder_model: haiku
review_tree: 054b0e1a1280
recoveries: [run_unfinished@2026-11-30T11:27:35Z]
ptier: normal
ptier_why: claimed M; 17 files; 200 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cpu.py, 3 left out
verified: strong
unproven: [docs, meaning]
builder_returned: 2026-11-30T11:58:05Z
returned_tip: 17d9d14372006707ba08ff3cf5b11c59757d5b86
pilot_for: 2026-11-30T11:58:05Z
deferred_to: T-8811
deferred_tree: 054b0e1a1280
reviewed_tip: 902d580af74aa4678df3d6a7aa18016705d6d128
accepted_tip: 902d580af74aa4678df3d6a7aa18016705d6d128
accepted_at: 1796041234.4
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-30T11:58:05Z
pilot_done_tip: 902d580af74aa4678df3d6a7aa18016705d6d128
pilot_done_at: 2026-11-30T12:20:37Z
lane_stop: merged 2026-11-30T12:59:01Z
---
# Trunk red: test_private_sink_inventory.PrivateSinkInventory,…
## Raw request
> Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom, test_close_one_view.TestsOnlyClaim, test_core.LazyPatterns, test_ptier_audits.LinkedTestsMustHaveRun
> 
> The repo-shape classes fail on trunk at 84d5d47c3; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Interpretation
Reading 1: six repo-shape checks are red on trunk 9652d5352f (rerun 04:35 CST): StateWriteInventory (sampo/cpu.py:646 _install_watch and other real-home derivations), SuiteHygiene (test_fast_equiv.py:740 Own(Passthrough) and one more inherited class), MapRoom (MASTER.md file-map line 291 is 314 chars; room under the 90000-byte cap is 9469 < 10000), AncestorExitCodes (sampo/lanes.py _done_unmerged reads --is-ancestor as a truth value), Liveness (hooks.py _pid_alive, train.py _stack_for are pid-only checks), LazyPatterns (core.py:11433-11439 compile at module level); fix the code each one names so trunk is green. Reading 2: the checks are stale and should be loosened; ruled out because each names real new code that breaks a rule the repo keeps. T-8773 takes the behaviour reds, T-8434 the private-sink one, T-8771 BriefOversizeRefused, T-8189 the guard one.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_state_write_inventory is green — verify with `python3 plugin/tests/run.py test_state_write_inventory`
- [x] test_suite_hygiene is green — verify with `python3 plugin/tests/run.py test_suite_hygiene`
- [x] test_map_room is green — verify with `python3 plugin/tests/run.py test_map_room`
- [x] test_pm_reopen.AncestorExitCodes is green — verify with `python3 plugin/tests/run.py test_pm_reopen.AncestorExitCodes`
- [x] test_ship_waits_for_ship.Liveness is green — verify with `python3 plugin/tests/run.py test_ship_waits_for_ship.Liveness`
- [x] test_core.LazyPatterns is green — verify with `python3 plugin/tests/run.py test_core.LazyPatterns`
## Non-goals
## Approach (options → choice → why)
1) Fix the named code per check: lazy patterns in core.py, compare the --is-ancestor exit code to 0/1, start-time liveness for _pid_alive/_stack_for, review each real-home derivation, fix the inherited test classes, shorten map line 291 and trim MASTER.md by 600+ bytes without losing a fact. Likely outcome: six classes green, small diffs. 2) use what exists: core's lazy-pattern helper, the liveness helper the Liveness test lists, the reviewed-derivation list in the inventory test; list a site in ALLOWED with its reason only where the rule truly does not apply. Likely outcome: the same fixes, less new code. 3) do less: add every new site to the allow-lists. Fails if: the rules stop meaning anything and the next drift hides. Choice 1 with 2's helpers (85%): fixes the causes with existing parts; run only the six classes per step, all six plus the repo-shape set at the end.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/sampo/headroom.py, plugin/lib/sampo/wardhead.py, plugin/tests/test_ward_head.py, plugin/lib/sampo/cli.py; past FIXes T-7903.
## Execution prompt
## Steps
1. [x] LazyPatterns: compile core.py:11433-11439 lazily
2. [x] AncestorExitCodes: _done_unmerged compares the --is-ancestor exit code to 0/1
3. [x] Liveness: hooks._pid_alive and train._stack_for use the start-time liveness check, or are listed with the reason
4. [x] StateWriteInventory: review each new real-home derivation (cpu.py:646 and the rest the test prints)
5. [x] SuiteHygiene: fix test_fast_equiv.py:740 Own(Passthrough) and the other inherited class the test names
6. [x] MapRoom: map line 291 at most 160 characters; MASTER.md 10 KB under its cap without losing a fact
7. [x] Run all six classes and the repo-shape set together; green
## Resume here
<!-- auto -->
- 2026-11-30T11:45:52Z steps 7/7 done
- git: foreman/T-8761; 17 uncommitted: MASTER.md, docs/map/guide-1.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/state_write_pins.json, plugin/tests/test_fast_equiv.py
- touched since last checkpoint: MASTER.md, docs/map/guide-1.md, plugin/tests/test_ptier_audits.py, plugin/tests/test_train.py
## Docs impact
MASTER.md index line for fmkillsafe shortened to 157 chars; docs/map/guide-1.md intro names sections 1, 2, 5, 10
## Verification evidence
- (ac 6) `timeout 300 python3 plugin/tests/run.py test_core.LazyPatterns 2>&1 | tail -5` → exit 0 · Ran 3 tests in 20.0s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 10.8 s) / OK [ran] [tree 4d9cf9bdcf0e] [world c30dcdb9a4] (2026-11-30T10:54:44Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_core.LazyPatterns 2>&1 | tail -5` → exit 0 · Ran 3 tests in 20.0s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 10.8 s) / OK [ran] [tree 4d9cf9bdcf0e] [world c30dcdb9a4] (2026-11-30T10:54:44Z)
- (step 1) `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 16 at a time; slowest: ; cpu 4.3 s); 3 more green in the cache / OK [ran] [tree 4d9cf9bdcf0e] [world c30dcdb9a4] (2026-11-30T10:54:59Z)
- (ac 4) `timeout 300 python3 plugin/tests/run.py test_pm_reopen.AncestorExitCodes 2>&1 | tail -3` → exit 0 · Ran 1 tests in 18.9s (1 jobs, 16 at a time; slowest: AncestorExitCodes 9s; cpu 17.0 s) / OK [ran] [tree cfe1b92af07f] [world c30dcdb9a4] (2026-11-30T10:56:51Z)
- (step 2) `timeout 300 python3 plugin/tests/run.py test_pm_reopen.AncestorExitCodes 2>&1 | tail -3` → exit 0 · Ran 1 tests in 18.9s (1 jobs, 16 at a time; slowest: AncestorExitCodes 9s; cpu 17.0 s) / OK [ran] [tree cfe1b92af07f] [world c30dcdb9a4] (2026-11-30T10:56:51Z)
- (step 2) `python3 plugin/tests/run.py test_pm_reopen.AncestorExitCodes` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 1 more green in the cache / OK [ran] [tree cfe1b92af07f] [world c30dcdb9a4] (2026-11-30T10:57:02Z)
- (step 3) `python3 plugin/tests/run.py test_ship_waits_for_ship.Liveness` → exit 0 · Ran 0 tests in 13.9s (0 jobs, 16 at a time; slowest: ; cpu 12.6 s); 8 more green in the cache / OK [ran] [tree 3f91bbe4082f] [world c30dcdb9a4] (2026-11-30T10:59:22Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_state_write_inventory 2>&1 | grep -A6 "^AssertionError\|First extra\|reviewed but not pinned\|not pinned" | head -40` → ✗ exit 1 · Ran 1 test in 10.094s / FAILED (failures=1) [ran] [tree 313895c74464] [world c30dcdb9a4] (2026-11-30T11:01:24Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_state_write_inventory 2>&1 | tail -3` → exit 0 · Ran 7 tests in 20.6s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s; cpu 19.5 s; waited 11 s of 21 s wall for a slot (54%), 64 s summed over jobs) / OK [ran] [tree c12175fd9d04] [world c30dcdb9a4] (2026-11-30T11:02:07Z)
- (step 4) `timeout 600 python3 plugin/tests/run.py test_state_write_inventory 2>&1 | tail -3` → exit 0 · Ran 7 tests in 20.6s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s, StateWriteInventory.test_the_walk_finds_a_nested_function_and_a_class_method_by_name 0s; cpu 19.5 s; waited 11 s of 21 s wall for a slot (54%), 64 s summed over jobs) / OK [ran] [tree c12175fd9d04] [world c30dcdb9a4] (2026-11-30T11:02:07Z)
- (step 4) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 7 more green in the cache / OK [ran] [tree c12175fd9d04] [world c30dcdb9a4] (2026-11-30T11:02:13Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_suite_hygiene 2>&1 | grep -A6 "^- \[\|^AssertionError\|^OK\|^FAILED\|Ran " | head -20` → exit 0 · Ran 11 tests in 26.5s (11 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 15s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 10s, DeadFunctions 10s; cpu 48.8 s); 1 more green in the cache / OK [ran] [tree 22635f7c4979] [world c30dcdb9a4] (2026-11-30T11:05:02Z)
- (step 5) `timeout 600 python3 plugin/tests/run.py test_suite_hygiene 2>&1 | grep -A6 "^- \[\|^AssertionError\|^OK\|^FAILED\|Ran " | head -20` → exit 0 · Ran 11 tests in 26.5s (11 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 15s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 10s, DeadFunctions 10s; cpu 48.8 s); 1 more green in the cache / OK [ran] [tree 22635f7c4979] [world c30dcdb9a4] (2026-11-30T11:05:02Z)
- (step 5) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 12 more green in the cache / OK [ran] [tree 22635f7c4979] [world c30dcdb9a4] (2026-11-30T11:05:10Z)
- (step 6) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 16 at a time; slowest: ; cpu 4.9 s); 7 more green in the cache / OK [ran] [tree 0f6f004409d1] [world c30dcdb9a4] (2026-11-30T11:07:15Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_private_sink_inventory test_cpu test_cpu_idle test_run_cpu test_cpu_budget test_guard_cpu test_state_write_inventory 2>&1 | grep -E "^(Ran|OK|FAILED|FAIL:|ERROR:)|AssertionError|Error:" | head -30` → exit 0 · Ran 136 tests in 68.5s (58 jobs, 16 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 23s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 22s, StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s; cpu 112.5 s; waited 24 s of 68 s wall for a slot (35%), 282 s summed over jobs) / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:20:34Z)
- (step 7) `timeout 900 python3 plugin/tests/run.py test_private_sink_inventory test_cpu test_cpu_idle test_run_cpu test_cpu_budget test_guard_cpu test_state_write_inventory 2>&1 | grep -E "^(Ran|OK|FAILED|FAIL:|ERROR:)|AssertionError|Error:" | head -30` → exit 0 · Ran 136 tests in 68.5s (58 jobs, 16 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 23s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 22s, StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s; cpu 112.5 s; waited 24 s of 68 s wall for a slot (35%), 282 s summed over jobs) / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:20:34Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 7 more green in the cache / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:20:47Z)
- (ac 2) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 12 tests in 45.7s (12 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 13s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 10s, UndefinedNames 9s; cpu 55.8 s; waited 36 s of 46 s wall for a slot (78%), 141 s summed over jobs; left free slots to others: a priority run 10 s of 46 s wall) / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:21:34Z)
- (ac 3) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 16 at a time; slowest: ; cpu 4.9 s); 7 more green in the cache / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:21:41Z)
- (ac 4) `python3 plugin/tests/run.py test_pm_reopen.AncestorExitCodes` → exit 0 · Ran 1 tests in 18.3s (1 jobs, 16 at a time; slowest: AncestorExitCodes 9s; cpu 17.3 s) / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:22:01Z)
- (ac 5) `python3 plugin/tests/run.py test_ship_waits_for_ship.Liveness` → exit 0 · Ran 8 tests in 28.3s (8 jobs, 16 at a time; slowest: Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 7s, Liveness.test_the_converted_waits_do_not_use_a_pid_alone 7s, Liveness.test_a_verify_claim_records_the_claimers_start_ticks 0s; cpu 32.5 s) / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:22:30Z)
- (ac 6) `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 16 at a time; slowest: ; cpu 4.1 s); 3 more green in the cache / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:22:36Z)
- `python3 plugin/tests/run.py test_private_sink_inventory` → ✗ exit 1 · Ran 12 tests in 92.5s (8 jobs, 16 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 23s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 23s, UnroutedSinksTheWalkFound 3s; cpu 71.2 s; waited 20 s of 92 s wall for a slot (22%), 86 s summed over jobs) / FAILED (1 classes: test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow) (start tree + this task's tests) [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:24:35Z)
- `python3 plugin/tests/run.py test_private_sink_inventory` → exit 0 · Ran 0 tests in 13.1s (0 jobs, 16 at a time; slowest: ; cpu 11.9 s); 12 more green in the cache / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:24:35Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory 2>&1 | tail -40` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 7 more green in the cache / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:27:52Z)
- (step 7) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_write_inventory test_suite_hygiene test_map_room test_pm_reopen.AncestorExitCodes test_ship_waits_for_ship.Liveness test_core.LazyPatterns` → exit 0 · Ran 38 tests in 71.1s (30 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 14s, StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, UndefinedNames 10s; cpu 83.5 s; waited 63 s of 71 s wall for a slot (89%), 304 s summed over jobs) / OK [ran] [tree b0d1b6426ceb] [world c30dcdb9a4] (2026-11-30T11:30:39Z)
- (step 7) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_write_inventory test_suite_hygiene test_map_room test_pm_reopen.AncestorExitCodes test_ship_waits_for_ship.Liveness test_core.LazyPatterns test_private_sink_inventory test_close_one_view.TestsOnlyClaim test_ptier_audits.LinkedTestsMustHaveRun test_lanepilot_trigger test_lanes.BaseTree test_lanes.TaskBase test_pm_reopen.PmReopen test_lanes.BuilderChores` → exit 0 · Ran 277 tests in 66.3s (188 jobs, 16 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 23s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 23s, ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 14s; cpu 195.9 s; waited 56 s of 66 s wall for a slot (85%), 682 s summed over jobs; left free slots to others: a priority run 8 s of 66 s wall) / OK [ran] [tree 5b4dca72aef0] [world c30dcdb9a4] (2026-11-30T11:41:05Z)
- (audit intent) `sampo:fm-reviewer a628867af344e00a9` → approve with nits, 0 findings [tree 5b4dca72aef0] (2026-11-30T11:45:04Z)
- (audit adversary) `sampo:fm-reviewer a628867af344e00a9` → approve with nits, 0 findings [tree 5b4dca72aef0] (2026-11-30T11:45:04Z)
- (step 7) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_state_write_inventory test_suite_hygiene test_map_room test_pm_reopen.AncestorExitCodes test_ship_waits_for_ship.Liveness test_core.LazyPatterns test_private_sink_inventory test_ptier_audits test_close_one_view test_pm_reopen test_lanes.BaseTree test_lanes.TaskBase test_train.StackRecord test_lanes.BuilderChores test_recover` → exit 0 · Ran 397 tests in 39.1s (163 jobs, 16 at a time; slowest: PrivateSinkInventory.test_every_write_bound_for_the_repo_is_routed_through_redact_local_or_reviewed 23s, PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow 23s, ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 15s; cpu 205.1 s; waited 32 s of 39 s wall for a slot (83%), 277 s summed over jobs) / OK [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:49:16Z)
- (step 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 102 tests in 19.0s (82 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 44.6 s) / OK [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:49:36Z)
- (audit intent) `fresh reviewer pass on the seven named classes and the planning verify set` → ok after fixes: all named classes green; cli._tests_only_gaps reads c.task_base; core._system_path admits fixed system PATH folders only [tree bb49d2b3044f] (2026-11-30T11:49:41Z)
- (audit maintainer) `fresh reviewer pass: reused-pid, git-fault, index-line, guide-intro and stale pointer checks` → fixed: _done_unmerged git-fault test, ticks tests for _pid_alive/_stack_for, fmkillsafe index line 157 chars, guide intro names section 1, T-4562 pointer removed [tree bb49d2b3044f] (2026-11-30T11:49:41Z)
- (audit adversary) `PATH relax reviewed for bypasses` → only /usr/bin /bin /usr/local/bin /usr/sbin /sbin pass; $PATH, relative, /tmp, home, trailing colon, export or inline PATH elsewhere still reads as no run; destructive sinks untouched [tree bb49d2b3044f] (2026-11-30T11:49:42Z)
- (audit edge) `fail-closed paths in _tests_only_gaps, _pid_alive, _done_unmerged` → no git root or no task base fails closed; _pid_alive without ticks keeps the pid answer; git codes other than 0/1 keep the lane [tree bb49d2b3044f] (2026-11-30T11:49:43Z)
- (audit operator) `cost of extra /proc read on hook path and _done_unmerged change` → one /proc read per live detached start on flight entries; not timed [tree bb49d2b3044f] (2026-11-30T11:49:43Z)
- `python3 plugin/tests/run.py test_ptier_audits.LinkedTestsMustHaveRun test_close_one_view.TestsOnlyClaim test_pm_reopen.PmReopen test_train.StackRecord test_lanes.BuilderChores` → ✗ exit 1 · Ran 126 tests in 26.0s (93 jobs, 16 at a time; slowest: TestsOnlyClaim 5s, LinkedTestsMustHaveRun 4s, BuilderChores.test_a_refused_start_denies_the_ca … leaves_the_merge_open_and_the_next_start_shows_its_notes 1s; cpu 67.4 s; waited 8 s of 26 s wall for a slot (31%), 66 s summed over jobs) / FAILED (5 classes: test_close_one_view.TestsOnlyClaim, test_ptier_audits.LinkedTestsMustHaveRun, test_pm_reopen.PmReopen.test_done_unmerged_keeps_the_lane_unless_git_says_not_an_ancestor, test_lanes.BuilderChores.test_pid_alive_a_reused_pid_with_other_start_ticks_is_another_process, test_train.StackRecord) (start tree + this task's tests) [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:50:43Z)
- `python3 plugin/tests/run.py test_ptier_audits.LinkedTestsMustHaveRun test_close_one_view.TestsOnlyClaim test_pm_reopen.PmReopen test_train.StackRecord test_lanes.BuilderChores` → exit 0 · Ran 126 tests in 25.7s (93 jobs, 16 at a time; slowest: TestsOnlyClaim 5s, LinkedTestsMustHaveRun 4s, BuilderChores.test_a_refused_start_denies_the_call_but_leaves_the_merge_open_and_the_next_start_shows_its_notes 2s; cpu 66.7 s; waited 8 s of 26 s wall for a slot (30%), 55 s summed over jobs) / OK [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:50:43Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 19.7s (7 jobs, 16 at a time; slowest: StateWriteInventory.test_every_real_home_derivation_in_the_library_is_reviewed 10s, StateWriteInventory.test_a_mention_of_the_env_name_that_does_not_read_it_is_not_routing 0s, StateWriteInventory.test_a_synthetic_home_write_is_caught 0s; cpu 19.5 s) / OK [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:52:51Z)
- (ac 2) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 12 tests in 22.4s (12 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 13s, UndefinedNames 10s, DeadFunctions 9s; cpu 53.9 s) / OK [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:52:51Z)
- (ac 3) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 7 tests in 11.9s (1 jobs, 16 at a time; slowest: MapRoom 1s; cpu 11.4 s) / OK [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:52:51Z)
- (ac 4) `python3 plugin/tests/run.py test_pm_reopen.AncestorExitCodes` → exit 0 · Ran 1 tests in 13.8s (1 jobs, 16 at a time; slowest: AncestorExitCodes 7s; cpu 13.4 s) / OK [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:52:51Z)
- (ac 5) `python3 plugin/tests/run.py test_ship_waits_for_ship.Liveness` → exit 0 · Ran 8 tests in 17.3s (8 jobs, 16 at a time; slowest: Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones 4s, Liveness.test_the_converted_waits_do_not_use_a_pid_alone 4s, Liveness.test_the_train_marker_of_a_reused_pid_is_not_a_running_ship 0s; cpu 22.2 s) / OK [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:52:51Z)
- (ac 6) `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 3 tests in 7.1s (1 jobs, 16 at a time; slowest: LazyPatterns 0s; cpu 6.9 s) / OK [ran] [tree bb49d2b3044f] [world c30dcdb9a4] (2026-11-30T11:52:51Z)
- (audit intent) `fresh reviewer pass per lens (intent, maintainer, adversary, edge, operator) after fixes; combined run of the trunk-red classes plus planning verify commands; prove red on start tree, green on change` → ok after fixes, all named classes green [tree bb49d2b3044f] (2026-11-30T11:52:51Z)
- (audit maintainer) `fresh reviewer pass per lens (intent, maintainer, adversary, edge, operator) after fixes; combined run of the trunk-red classes plus planning verify commands; prove red on start tree, green on change` → reused-pid, git-fault, index-line and guide fixes applied [tree bb49d2b3044f] (2026-11-30T11:52:51Z)
- (audit adversary) `fresh reviewer pass per lens (intent, maintainer, adversary, edge, operator) after fixes; combined run of the trunk-red classes plus planning verify commands; prove red on start tree, green on change` → PATH relax limited to fixed system folders; destructive sinks untouched [tree bb49d2b3044f] (2026-11-30T11:52:51Z)
- (audit edge) `fresh reviewer pass per lens (intent, maintainer, adversary, edge, operator) after fixes; combined run of the trunk-red classes plus planning verify commands; prove red on start tree, green on change` → fail-closed in _tests_only_gaps, _pid_alive without ticks keeps pid answer, git codes other than 0/1 keep lane [tree bb49d2b3044f] (2026-11-30T11:52:51Z)
- (audit operator) `fresh reviewer pass per lens (intent, maintainer, adversary, edge, operator) after fixes; combined run of the trunk-red classes plus planning verify commands; prove red on start tree, green on change` → one extra /proc read per live detached start on hook path, not timed [tree bb49d2b3044f] (2026-11-30T11:52:51Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 7 more green in the cache / OK [ran] [tree c58cb48d6ada6f226b94bd5bcacbb9a3e472ce4a] [world c30dcdb9a4] (2026-11-30T11:58:44Z)
- (ac 2) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 0 tests in 3.5s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 12 more green in the cache / OK [ran] [tree c58cb48d6ada6f226b94bd5bcacbb9a3e472ce4a] [world c30dcdb9a4] (2026-11-30T11:58:44Z)
- (ac 3) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 5.5s (0 jobs, 16 at a time; slowest: ; cpu 5.0 s); 7 more green in the cache / OK [ran] [tree c58cb48d6ada6f226b94bd5bcacbb9a3e472ce4a] [world c30dcdb9a4] (2026-11-30T11:58:44Z)
- (ac 4) `python3 plugin/tests/run.py test_pm_reopen.AncestorExitCodes` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 1 more green in the cache / OK [ran] [tree c58cb48d6ada6f226b94bd5bcacbb9a3e472ce4a] [world c30dcdb9a4] (2026-11-30T11:58:44Z)
- (ac 5) `python3 plugin/tests/run.py test_ship_waits_for_ship.Liveness` → exit 0 · Ran 0 tests in 12.8s (0 jobs, 16 at a time; slowest: ; cpu 12.4 s); 8 more green in the cache / OK [ran] [tree c58cb48d6ada6f226b94bd5bcacbb9a3e472ce4a] [world c30dcdb9a4] (2026-11-30T11:58:44Z)
- (ac 6) `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 16 at a time; slowest: ; cpu 4.2 s); 3 more green in the cache / OK [ran] [tree c58cb48d6ada6f226b94bd5bcacbb9a3e472ce4a] [world c30dcdb9a4] (2026-11-30T11:58:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c58cb48d6ada] (2026-11-30T12:07:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c58cb48d6ada] (2026-11-30T12:07:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c58cb48d6ada] (2026-11-30T12:07:31Z)
- (ac 1) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 0 tests in 8.7s (0 jobs, 16 at a time; slowest: ; cpu 8.2 s); 7 more green in the cache / OK [ran] [tree 054b0e1a1280449c60a6e8da564b2aed4f715208] [world c30dcdb9a4] (2026-11-30T12:09:17Z)
- (ac 2) `python3 plugin/tests/run.py test_suite_hygiene` → exit 0 · Ran 12 tests in 37.1s (12 jobs, 16 at a time; slowest: ConfigDir.test_every_test_that_sets_it_uses_safe_config_dir_or_never_starts_a_child 14s, UndefinedNames 10s, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 9s; cpu 57.4 s; waited 20 s of 37 s wall for a slot (54%), 151 s summed over jobs; left free slots to others: a priority run 2 s of 37 s wall) / OK [ran] [tree 054b0e1a1280449c60a6e8da564b2aed4f715208] [world c30dcdb9a4] (2026-11-30T12:09:17Z)
- (ac 3) `python3 plugin/tests/run.py test_map_room` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 16 at a time; slowest: ; cpu 4.9 s); 7 more green in the cache / OK [ran] [tree 054b0e1a1280449c60a6e8da564b2aed4f715208] [world c30dcdb9a4] (2026-11-30T12:09:17Z)
- (ac 4) `python3 plugin/tests/run.py test_pm_reopen.AncestorExitCodes` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 16 at a time; slowest: ; cpu 2.3 s); 1 more green in the cache / OK [ran] [tree 054b0e1a1280449c60a6e8da564b2aed4f715208] [world c30dcdb9a4] (2026-11-30T12:09:17Z)
- (ac 5) `python3 plugin/tests/run.py test_ship_waits_for_ship.Liveness` → exit 0 · Ran 0 tests in 13.1s (0 jobs, 16 at a time; slowest: ; cpu 12.5 s); 8 more green in the cache / OK [ran] [tree 054b0e1a1280449c60a6e8da564b2aed4f715208] [world c30dcdb9a4] (2026-11-30T12:09:17Z)
- (ac 6) `python3 plugin/tests/run.py test_core.LazyPatterns` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 16 at a time; slowest: ; cpu 4.2 s); 3 more green in the cache / OK [ran] [tree 054b0e1a1280449c60a6e8da564b2aed4f715208] [world c30dcdb9a4] (2026-11-30T12:09:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 054b0e1a1280] (2026-11-30T12:17:08Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 054b0e1a1280] (2026-11-30T12:17:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 054b0e1a1280] (2026-11-30T12:17:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 054b0e1a1280] (2026-11-30T12:17:09Z)
- (audit intent) `fm audit run (findings deferred to T-8811)` → ok [tree 054b0e1a1280] (2026-11-30T12:17:10Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 054b0e1a1280] (2026-11-30T12:20:21Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 054b0e1a1280] (2026-11-30T12:20:22Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 054b0e1a1280] (2026-11-30T12:20:23Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 054b0e1a1280] (2026-11-30T12:20:24Z)
- (audit intent) `fm audit run (findings deferred to T-8811)` → ok [tree 054b0e1a1280] (2026-11-30T12:20:24Z)
## Log
- 2026-11-30T09:38:46Z created
- 2026-11-30T10:53:34Z planning pass: scope plugin/tests/test_private_sink_inventory.py, plugin/lib/sampo/sinks.py, plugin/tests/test_private_terms.py
- 2026-11-30T10:53:37Z lane: ~/.claude/foreman.lanes/T-8761 on foreman/T-8761
- 2026-11-30T10:53:39Z focused
- 2026-11-30T10:53:39Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T10:54:50Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_private_terms.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T10:54:52Z scope widened: core.py holds the module-level patterns of step 1 (LazyPatterns; _DRAFT_TEST/_DRAFT_OTHER at core.py:11433-11439 switched to lazy())
- 2026-11-30T10:56:01Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_private_terms.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py']
- 2026-11-30T10:56:02Z scope widened: lanes.py holds _done_unmerged (step 2, AncestorExitCodes: --is-ancestor rc compared to 0/1)
- 2026-11-30T10:56:56Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_private_terms.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_pm_reopen.py']
- 2026-11-30T10:56:56Z scope widened: test_pm_reopen.py ALLOWED gets _done_unmerged (rc compared on the next two lines; same convention as the other assigned sites)
- 2026-11-30T10:58:03Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_private_terms.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_pm_reopen.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/train.py']
- 2026-11-30T10:58:04Z scope widened: hooks.py (_pid_alive takes the flight's start ticks) and train.py (_stack_for: pid AND ticks, published in _publish_stack) for step 3, Liveness
- 2026-11-30T11:01:06Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_private_terms.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_pm_reopen.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/state_write_pins.json']
- 2026-11-30T11:01:06Z scope widened: state-write inventory test and its pins for step 4 (the four real-home derivations reviewed; cpu/custompanels not edited)
- 2026-11-30T11:04:33Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_private_terms.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_pm_reopen.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/state_write_pins.json', 'plugin/tests/test_fast_equiv.py', 'plugin/tests/test_recover.py']
- 2026-11-30T11:04:33Z scope widened: test_recover.py (five test_ methods moved out of RecoverFixture into Recover; the fixture promises none, T-3815) and test_fast_equiv.py (Own gets a reruns: docstring, T-5879) for step 5
- 2026-11-30T11:06:08Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_private_terms.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_pm_reopen.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/state_write_pins.json', 'plugin/tests/test_fast_equiv.py', 'plugin/tests/test_recover.py', 'MASTER.md', 'docs/map/files-lib-8.md']
- 2026-11-30T11:06:08Z step 6: MapRoom needs MASTER.md room; trimming index line 291 whose full text already lives in docs/map/files-lib-8.md
- 2026-11-30T11:06:39Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_private_terms.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_pm_reopen.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/state_write_pins.json', 'plugin/tests/test_fast_equiv.py', 'plugin/tests/test_recover.py', 'MASTER.md', 'docs/map/files-lib-8.md', 'docs/map/guide-1.md']
- 2026-11-30T11:06:40Z step 6: MapRoom room: moved MASTER section 1 long paragraphs verbatim to docs/map/guide-1.md (### 1. What Sampo is) and cut index line 291 to its shard link (full text already in files-lib-8)
- 2026-11-30T11:18:38Z set scope=['plugin/tests/test_private_sink_inventory.py', 'plugin/lib/sampo/sinks.py', 'plugin/tests/test_private_terms.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_pm_reopen.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_state_write_inventory.py', 'plugin/tests/state_write_pins.json', 'plugin/tests/test_fast_equiv.py', 'plugin/tests/test_recover.py', 'MASTER.md', 'docs/map/files-lib-8.md', 'docs/map/guide-1.md', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/custompanels.py']
- 2026-11-30T11:18:38Z private-sink red (trunk, task title): 247 unplaced vs cap 242 from cpu.py T-8475 writes via _state() and _save_app(path) param; fix: _state_path helper + _save_app(st, app), walker STATE_CALLS, custompanels _edit/cmd_board REVIEWED
- 2026-11-30T11:36:43Z scope: plugin/lib/sampo/cli.py (_tests_only_gaps reads c.task_base, the one point every gate reads: the TestsOnlyClaim class named in the trunk-red request) and core.py _system_path (the LinkedTestsMustHaveRun env -i PATH=/usr/bin case, a guard added after its test)
- 2026-11-30T11:53:29Z done
- 2026-11-30T11:53:38Z committed 0f5a7bfe75 (18 files)
- 2026-11-30T11:58:05Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T12:59:01Z merged foreman/T-8761 in merge train
- 2026-11-30T13:00:38Z lane removed: ~/.claude/foreman.lanes/T-8761
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7666 [FIX M, planned, 4 steps] Live land moves trunk on a compile and 6 shape modules: run the whole-tree scan classes and the batch's affected classes, base reds forg…
- T-8773 [FIX M, planned, 5 steps] Trunk red: test_private_sink_inventory.PrivateSinkInventory,…
- T-6184 [FIX M, done, 3 steps] Baseline red: `python3 plugin/tests/run.py -j 6` fails… — lesson: A dead pid passed to a process-identity check must read as not alive, nev…
- decision 2026-11-28: [confidence: 80%] T-7502: finish with the two pre-existing trunk reds (T-7680 hash-comment guard, T-7681 serve.py pid-only wait) captured, not fixed…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_sinks.py
## Measurements
none: no timed metric; the change adds one /proc read per live detached start (not timed)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the trunk-red classes were red on trunk and the gate ran them; the gap was the change that broke them, not a missing check
## Lessons
- a liveness check keyed on pid alone is reused by another process; key it on pid plus start ticks; sibling _pid_alive in lanes.py captured as follow-up
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_pm_reopen.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/train.py
- plugin/tests/test_state_write_inventory.py
- plugin/tests/state_write_pins.json
- plugin/tests/test_recover.py
- plugin/tests/test_fast_equiv.py
- MASTER.md
- docs/map/guide-1.md
- plugin/lib/sampo/cpu.py
- plugin/tests/test_private_sink_inventory.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_lanes.py
- plugin/tests/test_ptier_audits.py
- plugin/tests/test_train.py
