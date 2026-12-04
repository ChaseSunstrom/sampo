---
id: T-6628
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_land_ship.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_playbook_machinery.py, plugin/tests/test_lane_flow.py, plugin/tests/test_serve.py, plugin/tests/test_close_affected.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:47Z
updated: 2026-12-01T03:23:47Z
asked: derived
batch: [T-3215, T-4489, T-5739, T-6038, T-6373, T-6415, T-6489, T-6557]
inferred_deps: [T-5686]
inferred_why: T-5686: named in its request
---
# Batch: A close's affected-test set includes te…; test_land_ship.Times runs with FM_STALL…; test_bookkeeping.FinishGaps.…
## Raw request
> T-3215: a close's affected-test set includes test modules from lanes merged and reverted inside the task's window (test_callcards, test_self_aware, test_smith_cards after T-3160/T-3126's reverts), so run.py fails on names that match nothing: drop modules not on disk from the affected set
> T-4489: test_land_ship.Times runs with FM_STALL_CACHE_S set in its own process environment when run as a single class through run.py: find where it is set
> T-5739: test_bookkeeping.FinishGaps.test_a_refused_field_naming_a_section_says_how_to_fill_it expects 'task set' in fm which output and fails, likely on the base commit too (seen by the T-5686 builder)
> T-6038: Base reds seen by T-6020's builder: test_which.Which.test_an_action_choice_is_found_as_its_own_command, test_cloned_config.ClonedConfig.test_settings_commands_and_unread_files_come_first, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns on 4 test_ship_waits_for_ship classes
> T-6373: Trunk red: test_playbook_machinery.Verbs fails on foreman/build (seen 2026-11-25 10:15Z; the T-6342 builder saw the CLEAN route test expect repo-sweep.md and get INDEX.md). Find the commit that changed route or the playbook index, and fix route or the test
> T-6415: Red at base 44c6b73cd in a lane worktree (seen by T-6322): test_serve.RunRoute (probe session not marked: None != '1'; no-models routing prints no route) and test_pilotsig.KillGroupPid (killpg never called) fail with no lane change; find whether trunk or the lane environment and fix at the cause
> T-6489: FIX: LiveFlow red on trunk: test_lane_flow.LiveFlow.test_gated_project_unchanged (pilot records no adversary/intent audits on a claimed-S f1.txt lane) and test_clean_return_reviews_lands_closes (pilot never starts, lane stays built for 240 s); both fail on cdcc089b6 without my change
> T-6557: The linked-test selection names a test class with no tests of its own (test_ship_waits_for_ship::ShipFixture), so run.py says no test matches and a close whose linked set includes it is refused
## Interpretation
Reading 1: do T-3215, T-4489, T-5739, T-6038, T-6373, T-6415, T-6489, T-6557 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6628. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3215: A close's affected-test set includes test modules from lanes merged and reverted inside… works
- [ ] T-4489: test_land_ship.Times runs with FM_STALL_CACHE_S set in its own process environment when… works
- [ ] T-5739: test_bookkeeping.FinishGaps.test_a_refused_field_naming_a_section_says_how_to_fill_it… works
- [ ] T-6038: Base reds seen by T-6020's builder:… works
- [ ] T-6373: Trunk red: test_playbook_machinery.Verbs fails on foreman/build (seen 2026-11-25 10:15Z;… works
- [ ] T-6415: Red at base 44c6b73cd in a lane worktree (seen by T-6322): test_serve.RunRoute (probe session not marked: None != '1'; no-models routing prints no route) and test_pilotsig.KillGroupPid (killpg never called) fail with no lane change; find whether trunk or the lane environment and fix at the cause works
- [ ] T-6489: LiveFlow red on trunk: test_lane_flow.LiveFlow.test_gated_project_unchanged (pilot… works
- [ ] T-6557: the linked set never names a class without test methods — verify with `python3 plugin/tests/run.py test_close_affected`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-3215: A close's affected-test set includes test modules from lanes merged and reverted inside…  <- CURRENT
2. [ ] T-4489: test_land_ship.Times runs with FM_STALL_CACHE_S set in its own process environment when…
3. [ ] T-5739: test_bookkeeping.FinishGaps.test_a_refused_field_naming_a_section_says_how_to_fill_it…
4. [ ] T-6038: Base reds seen by T-6020's builder:…
5. [ ] T-6373: Trunk red: test_playbook_machinery.Verbs fails on foreman/build (seen 2026-11-25 10:15Z;…
6. [ ] T-6415: Red at base 44c6b73cd in a lane worktree (seen by T-6322): test_serve.RunRoute (probe session not marked: None != '1'; no-models routing prints no route) and test_pilotsig.KillGroupPid (killpg never called) fail with no lane change; find whether trunk or the lane environment and fix at the cause
7. [ ] T-6489: LiveFlow red on trunk: test_lane_flow.LiveFlow.test_gated_project_unchanged (pilot…
8. [ ] T-6557: red test then skip methodless base classes in the selection
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:47Z created
- 2026-12-01T03:23:47Z set scope=['plugin/tests/test_land_ship.py', 'plugin/tests/test_bookkeeping.py', 'plugin/tests/test_playbook_machinery.py', 'plugin/tests/test_lane_flow.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_close_affected.py']
## Follow-ups captured
