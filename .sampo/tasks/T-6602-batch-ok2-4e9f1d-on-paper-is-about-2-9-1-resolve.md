---
id: T-6602
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/smithtui.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cpu.py, plugin/tests/test_guard.py, plugin/tests/test_smith_lib.py, plugin/tests/test_discovered_fold.py, plugin/tests/test_cpu.py, plugin/tests/test_cli.py, plugin/tests/fixtures/tui-baseline.json]
depends_on: []
source: discovered
created: 2026-11-26T01:49:27Z
updated: 2026-12-03T08:01:44Z
asked: derived
batch: [T-3031, T-4356, T-4366, T-4384, T-4385, T-4748, T-4754, T-5692]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_smith_lib, python3 plugin/tests/run.py test_smith_record]
rival_at: 2026-12-02T11:17:38Z
rival_split: true
lane_branch: foreman/T-6602
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T20:33:29Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T20:33:33Z
plan0_scope: [plugin/lib/fmguard.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/smithtui.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cpu.py, plugin/tests/test_guard.py, plugin/tests/test_smith_lib.py, plugin/tests/test_discovered_fold.py, plugin/tests/test_cpu.py, plugin/tests/test_cli.py]
builder_model: haiku
review_tree: d34b92f3c85a
recoveries: [run_unfinished@2026-12-02T21:33:44Z]
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py
verified: ok
unproven: [meaning, tui-unshot, typed]
builder_returned: 2026-12-02T21:47:29Z
returned_tip: e1d45d8ef065a63cd930df0508508a46c7cb4fbb
pilot_inputs: e9fcc98264b6fc0694f8e7381982d18477699b7081e9891ba7c0017b31396289
pilot_ok: []
pilot_relayed: 2026-12-02T22:03:39Z
pilot_reason: reviewed at c9d3533c0d33, changes needed: waiting for the builder's next commit
pilot_tip: c9d3533c0d332e626f3fa3131733216a57be331f
pilot_code: 28620667a58d
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge, operator, maintainer (2 fix rounds): 1 fix round spent
pilot_for: 2026-12-02T21:47:29Z
pilot_done_at: 2026-12-03T03:45:14Z
pilot_exc_tip: c9d3533c0d332e626f3fa3131733216a57be331f
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:45:14Z
pilot_done_for: 2026-12-02T21:47:29Z
pilot_done_tip: c9d3533c0d332e626f3fa3131733216a57be331f
pilot_outcome: exception
---
# Batch: ok2` `#4E9F1D` on paper is about 2.9:1,…; - `_resolve` (fmguard.py:435) is lexica…; - `Run.emit` (smith.py:926) …
## Raw request
> T-3031: ok2` `#4E9F1D` on paper is about 2.9:1, under 3:1 for graphics (`smithtui.py:47`, and the same value in `classic_paper`)
> (noticed by an agent; research T-2876-ui-review)
> T-4356: - `_resolve` (fmguard.py:435) is lexical, so a `..` after a symlink is misjudged for every category, not only "brief"
> (noticed by an agent; research T-4340-review)
> T-4366: - `Run.emit` (smith.py:926) does not sanitize terminal escapes in any event text, so each note with model text is a potential injection point
> (noticed by an agent; research T-4284-review)
> T-4384: a model that cuts deterministically gets nearly the same request each turn (only the count and the time note change), and no cut streak escalates (planner, or keep the cut text) before the cap. This …
> (noticed by an agent; research T-4380-review)
> T-4385: _wants_work` at smith.py:4358 gates on the worker's `run.guided` while the call goes to the planner, the same inconsistency as the judge
> (noticed by an agent; research T-4362-review)
> T-4748: no test shows an evicted item staying readable; `test_discovered_fold.py:164` only asserts that it is gone
> (noticed by an agent; research T-4743-review)
> T-4754: cli.py:359` counts a `--anyway` capture against the allowance although it skipped the fold
> (noticed by an agent; research T-4743-review2)
> T-5692: sampo cpu cap` has the same shared-scope assumption (`cpu.py:285-303`). It would cap every shell in a kitty scope, not just Claude
> (noticed by an agent; research T-4988-review)
## Interpretation
Reading 1 (chosen): one batch plan for the eight review findings, each fixed in the module and test module that cover it: the guard path (T-4356, the lexical _resolve at plugin/lib/fmguard.py:616, and T-4366, Run.emit at plugin/lib/sampo/smith.py:2445), the smith loop (T-4384 cut escalation and T-4385 _wants_work at plugin/lib/sampo/smith.py:9093), the contrast token (T-3031, ok2 at plugin/lib/sampo/smithtui.py:49), the cpu cap (T-5692, plugin/lib/sampo/cpu.py scope() at :51 and own_scope() at :56) and the fold (T-4748 and T-4754, plugin/lib/sampo/cli.py:477 where the --anyway branch sits). The line numbers in the findings are stale (_resolve was 435, Run.emit 926, _wants_work 4358, Run.emit 2429 and _wants_work 9077 are one revision old); this plan cites the lines checked on 2026-12-01. Reading 2 (ruled out): eight separate tasks; ruled out because the five modules and their test fixtures are shared, so eight tasks would each run the same gates and each re-read the same fixture at plugin/lib/fmguard.py:616 and plugin/lib/sampo/smith.py:9093.
## Assumptions (confidence)
## Acceptance criteria
- [x] a .. after a symlink is judged in every guard category (T-4356) and Run.emit strips terminal escapes from model text (T-4366) — verify with `python3 plugin/tests/run.py test_guard -k T4356`
- [x] a deterministic cut escalates before the cap (T-4384) and _wants_work follows the planner's guided flag (T-4385) — verify with `python3 plugin/tests/run.py test_smith_lib`
- [x] the ok2 contrast token clears 3:1 on both palettes (T-3031) and the cpu cap leaves non-Claude shells uncapped (T-5692) — verify with `python3 plugin/tests/run.py test_cpu`
- [x] an evicted item stays readable in the fold (T-4748) and a --anyway capture is not counted against the allowance (T-4754) — verify with `python3 plugin/tests/run.py test_discovered_fold test_cli`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: fix each member in the module and test module that cover it (test_guard for T-4356, test_smith_lib for T-4366, T-4384 and T-4385, test_cpu for T-5692, test_discovered_fold and test_cli for T-4748 and T-4754), adding one named test per member in that module; likely outcome: most of the batch closes in one pass; fails if: an existing test module lacks the fixture a member needs, such as a symlink tree for T-4356 or a terminal-escape event for T-4366. Option 2: do less: fix the guard and escape pair (T-4356, T-4366) with their tests and capture the other six members as follow-ups, each with its file:line; likely outcome: the security pair closes now and the six wait for their own tasks. Option 3: one new check module for all eight members; fails if: its fixtures copy the test base classes and it runs outside plugin/tests/run.py, so the gate would miss it. Choice 1 (60%): each member's fix sits in a module the gates run today, and the security pair goes first; checked: _resolve at fmguard.py:616, Run.emit at smith.py:2445, _wants_work at smith.py:9093, ok2 at smithtui.py:49 and the cpu.py scope functions; 60% because the T-4384 cut-escalation and T-4748 eviction bodies were read only at their findings, not in full.
## Risks and rollback
The line numbers in the findings are stale, so this plan cites current ones and each step re-reads its function before editing. The contrast token ok2 (#4E9F1D) is shared by two palettes (smithtui.py:49 and classic_paper), so the T-3031 test checks both. T-5692 changes the cpu cap's scope rule for every shell, so its test must keep non-Claude shells uncapped. Undo: each member is its own commit, so one can be reverted alone.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py; past FIXes T-3538, T-5906, T-6188, T-6668, T-6677.
## Execution prompt
## Steps
1. [x] Red first: add one named test per member to plugin/tests/test_guard.py, test_smith_lib.py, test_cpu.py, test_discovered_fold.py and test_cli.py, each test named with its finding id (test_T4356_..., test_T4366_..., test_T4384_..., test_T4385_..., test_T3031_..., test_T5692_..., test_T4748_..., test_T4754_...); run each module with -k for its id and confirm each fails
2. [x] Fix the guard and smith members: _resolve in plugin/lib/fmguard.py:616 (T-4356), Run.emit in plugin/lib/sampo/smith.py:2445 (T-4366), the cut escalation and _wants_work at plugin/lib/sampo/smith.py:9093 (T-4384, T-4385); run python3 plugin/tests/run.py test_guard -k T4356 and python3 plugin/tests/run.py test_smith_lib until they pass
3. [x] Fix the remaining members: the contrast token ok2 in plugin/lib/sampo/smithtui.py:49 (T-3031), the cpu cap scope in plugin/lib/sampo/cpu.py (T-5692), the --anyway branch in plugin/lib/sampo/cli.py:477 (T-4754) and eviction readability (T-4748); run python3 plugin/tests/run.py test_cpu and python3 plugin/tests/run.py test_discovered_fold test_cli until they pass
## Resume here
<!-- auto -->
- 2026-12-02T21:22:45Z steps 3/3 done
- git: foreman/T-6602; 9 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/smithtui.py, plugin/tests/fixtures/tui-baseline.json, plugin/tests/test_cpu.py, plugin/tests/test_discovered_fold.py, plugin/tests/test_guard.py, plugin/tests/test_smith_lib.py
## Docs impact
none: the ok2 token change is pinned by tui-baseline.json
## Verification evidence
- (ac 1) `timeout 110 python3 plugin/tests/run.py test_guard -k T4356 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 4.2s (1 jobs, 14 at a time; slowest: T4356DotdotAfterLink 0s; cpu 1.6 s) / FAILED (1 classes: test_guard.T4356DotdotAfterLink) [ran] [tree 41a9c3c169fa] [world c30dcdb9a4] (2026-12-02T20:41:40Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k T4356 / test_smith_lib -k T4384 -k T4366 -k T3031 / test_cpu -k T5692 / test_discovered_fold -k T4748 -k T4754 (red before the fixes)` → red before the fixes: T4356 AssertionError (fmguard._resolve judged sec/../x as lane/x); T4384 no 'in a row' note and no bigger cap; T4366 ESC bytes printed; T3031 ok2 2.92:1 on paper; T5692 cpu.PROC missing (refusal absent). Already holding, regression-pinned: T4385 (PlannerGate) and T4748, T4754 (green before any change) [tree 388f21d91833] (2026-12-02T20:44:48Z)
- (step 2) `python3 plugin/tests/run.py test_guard -k T4356` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: T4356DotdotAfterLink 0s; cpu 1.3 s) / OK [ran] [tree 388f21d91833] [world c30dcdb9a4] (2026-12-02T21:16:03Z)
- (step 2) `python3 plugin/tests/run.py test_smith_lib -k T4384 -k T4366 -k T4385` → exit 0 · Ran 3 tests in 8.9s (3 jobs, 14 at a time; slowest: CutStreak 7s, EventText 0s, PlannerGate 0s; cpu 4.3 s) / OK [ran] [tree 388f21d91833] [world c30dcdb9a4] (2026-12-02T21:16:14Z)
- (step 3) `python3 plugin/tests/run.py test_smith_lib -k T3031` → exit 0 · Ran 1 tests in 17.8s (1 jobs, 14 at a time; slowest: OkContrast 0s; cpu 1.5 s; waited 15 s of 18 s wall for a slot (85%), 15 s summed over jobs) / OK [ran] [tree 388f21d91833] [world c30dcdb9a4] (2026-12-02T21:16:36Z)
- (step 3) `python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 21 tests in 56.5s (7 jobs, 14 at a time; slowest: CpuPerLane 3s, CpuOrigin 1s, Scorecard 1s; cpu 31.3 s; waited 5 s of 56 s wall for a slot (9%), 20 s summed over jobs); 76 more green in the cache / OK [ran] [tree 388f21d91833] [world c30dcdb9a4] (2026-12-02T21:17:34Z)
- (step 3) `python3 plugin/tests/run.py test_discovered_fold -k T4748 -k T4754` → exit 0 · Ran 2 tests in 3.8s (2 jobs, 14 at a time; slowest: Fold.test_T4754_an_anyway_capture_is_not_counted_against_the_allowance 1s, Fold.test_T4748_the_oldest_held_item_is_readable_in_the_held_list 1s; cpu 1.8 s) / OK [ran] [tree 388f21d91833] [world c30dcdb9a4] (2026-12-02T21:17:40Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k T4356 && python3 plugin/tests/run.py test_smith_lib -k T4366` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: EventText 0s; cpu 1.4 s) / OK [ran] [tree 388f21d91833] [world c30dcdb9a4] (2026-12-02T21:17:59Z)
- (ac 3) `python3 plugin/tests/run.py test_cpu && python3 plugin/tests/run.py test_smith_lib -k T3031` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 14 at a time; slowest: OkContrast 0s; cpu 1.3 s) / OK [ran] [tree 388f21d91833] [world c30dcdb9a4] (2026-12-02T21:18:41Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_lib` → exit 0 · Ran 0 tests in 16.2s (0 jobs, 14 at a time; slowest: ; cpu 11.9 s); 26 more green in the cache / OK [ran] [tree 388f21d91833] [world c30dcdb9a4] (2026-12-02T21:19:00Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold -k T4748 -k T4754 && python3 plugin/tests/run.py test_cli` → exit 0 · Ran 16 tests in 61.4s (14 jobs, 14 at a time; slowest: Journey 3s, Sample 2s, GenesisStep 2s; cpu 19.9 s; waited 39 s of 61 s wall for a slot (64%), 350 s summed over jobs; left free slots to others: a priority run 12 s of 61 s wall); 208 more green in the cache / OK [ran] [tree 388f21d91833] [world c30dcdb9a4] (2026-12-02T21:19:46Z)
- (audit intent) `sampo:fm-reviewer` → AC wording: T-4385 gates on the planner profile (_free), decision recorded; no source change needed [tree 12b9d1d0faa0] (2026-12-02T21:27:42Z)
- (audit adversary) `sampo:fm-reviewer` → HIGH cd-tracking regression fixed (_resolve logical again, _physical for file targets); unreadable cgroup.procs now refused [tree 12b9d1d0faa0] (2026-12-02T21:27:43Z)
- (audit edge) `sampo:fm-reviewer` → no findings [tree 12b9d1d0faa0] (2026-12-02T21:27:47Z)
- (audit operator) `sampo:fm-reviewer` → no findings [tree 12b9d1d0faa0] (2026-12-02T21:27:48Z)
- (audit maintainer) `sampo:fm-reviewer` → MEDIUM T-4356 test gap fixed: the logical cd landing is asserted too [tree 12b9d1d0faa0] (2026-12-02T21:27:48Z)
- (step 3) `python3 plugin/tests/run.py test_guard -k T4356` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: T4356DotdotAfterLink 0s; cpu 1.4 s) / OK [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:34:14Z)
- (step 3) `python3 plugin/tests/run.py test_smith_lib` → exit 0 · Ran 23 tests in 89.3s (24 jobs, 14 at a time; slowest: FileOffer.test_a_card_the_plan_offered_is_not_offered_again_at_its_file 8s, CutStreak 8s, Offer.test_offer_names_a_card_the_request_itself_names 8s; cpu 61.4 s; waited 58 s of 89 s wall for a slot (65%), 498 s summed over jobs; left free slots to others: a priority run 6 s of 89 s wall); 2 more green in the cache; joined 1 class from a run beside this one (test_smith_lib.NoMatch: 1 of this run's tests) / OK [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:35:45Z)
- (step 3) `python3 plugin/tests/run.py test_smith_record` → exit 0 · Ran 28 tests in 33.8s (25 jobs, 14 at a time; slowest: RuleRides 1s, DoorFault 1s, BareTests 1s; cpu 27.8 s; waited 18 s of 34 s wall for a slot (54%), 175 s summed over jobs) / OK [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:36:21Z)
- (step 3) `python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 21 tests in 31.6s (7 jobs, 14 at a time; slowest: CpuPerLane 2s, CpuOrigin 0s, Scorecard 0s; cpu 28.4 s); 77 more green in the cache / OK [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:36:53Z)
- (step 3) `python3 plugin/tests/run.py test_discovered_fold test_cli` → ✗ exit 1 · Ran 241 tests in 156.9s (209 jobs, 14 at a time; slowest: StateViews 7s, CliPlanner.test_cli_planner_plans_read_only_and_the_model_does_the_steps 6s, TaskShowInALane 5s; cpu 140.9 s; waited 133 s of 157 s wall for a slot (85%), 1625 s summed over jobs; left free slots to others: a priority run 8 s of 157 s wall); 26 more green in the cache / FAILED (2 classes: test_discovered_fold.Fold.test_an_append_goes_to_the_narrowest_scope_then_the_active_task_never_a_catch_all, test_discovered_fold.Fold.test_a_host_a_builder_holds_in_a_lane_gets_no_follow_up_the_item_files_as_its_own_task) [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:39:32Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k T4356` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T21:34:14Z [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:43:00Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_lib` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T21:35:45Z [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:43:00Z)
- (ac 3) `python3 plugin/tests/run.py test_cpu` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T21:36:53Z [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:43:00Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold test_cli` → ✗ exit 1 · Ran 59 tests in 104.5s (57 jobs, 14 at a time; slowest: Journey 2s, Sample 2s, GenesisStep 1s; cpu 33.1 s; waited 89 s of 104 s wall for a slot (85%), 700 s summed over jobs; left free slots to others: a priority run 9 s of 104 s wall); 208 more green in the cache / FAILED (2 classes: test_discovered_fold.Fold.test_an_append_goes_to_the_narrowest_scope_then_the_active_task_never_a_catch_all, test_discovered_fold.Fold.test_a_host_a_builder_holds_in_a_lane_gets_no_follow_up_the_item_files_as_its_own_task) [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:43:00Z)
- (step 3) `python3 plugin/tests/run.py test_discovered_fold test_cli` → ✗ exit 1 · Ran 59 tests in 104.5s (57 jobs, 14 at a time; slowest: Journey 2s, Sample 2s, GenesisStep 1s; cpu 33.1 s; waited 89 s of 104 s wall for a slot (85%), 700 s summed over jobs; left free slots to others: a priority run 9 s of 104 s wall); 208 more green in the cache / FAILED (2 classes: test_discovered_fold.Fold.test_an_append_goes_to_the_narrowest_scope_then_the_active_task_never_a_catch_all, test_discovered_fold.Fold.test_a_host_a_builder_holds_in_a_lane_gets_no_follow_up_the_item_files_as_its_own_task) [ran] [tree 12b9d1d0faa0] [world c30dcdb9a4] (2026-12-02T21:43:00Z)
- (step 3) `python3 plugin/tests/run.py test_discovered_fold test_cli` → exit 0 · Ran 182 tests in 86.2s (126 jobs, 14 at a time; slowest: CaptureAndIntake 6s, AuditPrep 5s, Checks.test_the_suite_gate_deadline_scales_with_load_and_a_timeout_names_both 3s; cpu 93.2 s; waited 66 s of 86 s wall for a slot (77%), 498 s summed over jobs); 85 more green in the cache / OK [ran] [tree bfaa8100e7ec] [world c30dcdb9a4] (2026-12-02T21:46:05Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold test_cli` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T21:46:05Z [ran] [tree bfaa8100e7ec] [world c30dcdb9a4] (2026-12-02T21:46:17Z)
- (audit intent) `intent/adversary/edge/operator/maintainer audits clean after the fixes; criteria 1-4 green on the current tree; the fold fixture titles now share a word with their items (T-6991)` → AC wording matches the T-4385 planner gate [tree bfaa8100e7ec] (2026-12-02T21:46:17Z)
- (audit adversary) `intent/adversary/edge/operator/maintainer audits clean after the fixes; criteria 1-4 green on the current tree; the fold fixture titles now share a word with their items (T-6991)` → cd-tracking regression fixed; _physical for file targets, _resolve logical; unreadable cgroup.procs refused [tree bfaa8100e7ec] (2026-12-02T21:46:17Z)
- (audit edge) `intent/adversary/edge/operator/maintainer audits clean after the fixes; criteria 1-4 green on the current tree; the fold fixture titles now share a word with their items (T-6991)` → no findings [tree bfaa8100e7ec] (2026-12-02T21:46:17Z)
- (audit operator) `intent/adversary/edge/operator/maintainer audits clean after the fixes; criteria 1-4 green on the current tree; the fold fixture titles now share a word with their items (T-6991)` → no findings [tree bfaa8100e7ec] (2026-12-02T21:46:17Z)
- (audit maintainer) `intent/adversary/edge/operator/maintainer audits clean after the fixes; criteria 1-4 green on the current tree; the fold fixture titles now share a word with their items (T-6991)` → logical cd landing asserted in the T-4356 test [tree bfaa8100e7ec] (2026-12-02T21:46:17Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k T4356` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: T4356DotdotAfterLink 0s; cpu 1.2 s) / OK [ran] [tree bfaa8100e7ecc7f96ca8a5eb6a89a6f0564e85c8] [world c30dcdb9a4] (2026-12-02T21:53:40Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_lib` → exit 0 · Ran 23 tests in 70.7s (23 jobs, 14 at a time; slowest: Damaged.test_damaged_names_index_on_disk_does_not_stop_a_cli_run 4s, Offer.test_offer_is_names_and_summaries_only_and_bounded 4s, Offer.test_offer_reaches_a_cli_worker_as_one_prompt_line 4s; cpu 57.2 s; waited 46 s of 71 s wall for a slot (65%), 217 s summed over jobs); 3 more green in the cache / OK [ran] [tree bfaa8100e7ecc7f96ca8a5eb6a89a6f0564e85c8] [world c30dcdb9a4] (2026-12-02T21:53:40Z)
- (ac 3) `python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 62 tests in 128.4s (11 jobs, 14 at a time; slowest: CpuPerLane 2s, AtStart 2s, App 1s; cpu 37.1 s; waited 89 s of 128 s wall for a slot (69%), 239 s summed over jobs); 36 more green in the cache / OK [ran] [tree bfaa8100e7ecc7f96ca8a5eb6a89a6f0564e85c8] [world c30dcdb9a4] (2026-12-02T21:53:40Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold test_cli` → exit 0 · Ran 212 tests in 105.0s (134 jobs, 14 at a time; slowest: TaskLifecycle 19s, StateViews 10s, AffectedPairs 8s; cpu 114.8 s; waited 84 s of 105 s wall for a slot (80%), 1010 s summed over jobs); 55 more green in the cache / OK [ran] [tree bfaa8100e7ecc7f96ca8a5eb6a89a6f0564e85c8] [world c30dcdb9a4] (2026-12-02T21:53:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bfaa8100e7ec] (2026-12-02T22:01:28Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bfaa8100e7ec] (2026-12-02T22:01:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bfaa8100e7ec] (2026-12-02T22:01:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bfaa8100e7ec] (2026-12-02T22:01:33Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 7762d26d14d4] (2026-12-02T22:09:16Z)
## Log
- 2026-11-26T01:49:27Z created
- 2026-11-29T14:49:07Z planning pass: fill refused: verify `python -m pytest -q -k contrast_graphics && ! grep -rqi '4E9F1D' --include='*.py' .` can't run: python can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:19:32Z planning pass: fill refused: verify `python3 -m pytest -q -k t3031` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:15:38Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T17:46:33Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:46:39Z planning pass: scope plugin/lib/fmguard.py, plugin/lib/sampo/smith.py
- 2026-12-01T05:44:58Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/smithtui.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cpu.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_smith_lib.py', 'plugin/tests/test_discovered_fold.py', 'plugin/tests/test_cpu.py', 'plugin/tests/test_cli.py']
- 2026-12-02T16:34:34Z planning pass: wrote dissent from one model call
- 2026-12-02T20:33:29Z lane: ~/.claude/foreman.lanes/T-6602 on foreman/T-6602
- 2026-12-02T20:33:33Z focused
- 2026-12-02T20:33:33Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T20:43:05Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/smithtui.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cpu.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_smith_lib.py', 'plugin/tests/test_discovered_fold.py', 'plugin/tests/test_cpu.py', 'plugin/tests/test_cli.py', 'plugin/tests/fixtures/tui-baseline.json']
- 2026-12-02T20:43:08Z steer: widened scope with plugin/tests/fixtures/tui-baseline.json: the paper ok2 token it pins moves with the T-3031 contrast fix (test_code_tui compares palettes to it)
- 2026-12-02T21:40:59Z follow-ups settled: f-2c9725b0 captured T-10205
- 2026-12-02T21:40:59Z follow-ups settled: f-6331b141 captured T-10206
- 2026-12-02T21:40:59Z follow-ups settled: f-948f4ba1 captured T-10207
- 2026-12-02T21:40:59Z follow-ups settled: f-9ceeb681 captured T-10208
- 2026-12-02T21:40:59Z follow-ups settled: f-4748d147 captured T-10209
- 2026-12-02T21:46:50Z done
- 2026-12-02T21:47:09Z committed 52c4a3dbd1 (9 files)
- 2026-12-02T21:47:29Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T22:25:51Z lane pilot: reviewed at c9d3533c0d33, changes needed: waiting for the builder's next commit
- 2026-12-02T23:25:13Z lane pilot: reviewed at c9d3533c0d33, changes needed: waiting for the builder's next commit
- 2026-12-03T00:25:08Z lane pilot: reviewed at c9d3533c0d33, changes needed: waiting for the builder's next commit
- 2026-12-03T01:31:03Z lane pilot: reviewed at c9d3533c0d33, changes needed: waiting for the builder's next commit
- 2026-12-03T03:45:14Z lane pilot: reviewed at c9d3533c0d33, changes needed: waiting for the builder's next commit
- 2026-12-03T08:01:44Z lane removed: ~/.claude/foreman.lanes/T-6602 (branch foreman/T-6602 kept: not merged); dropped: night pass: review fix round 1, kept branch carries the work
## Follow-ups captured
- [captured T-10205] FEATURE: Over-refusal: _bad_flag matches a letter inside a single-dash long word in other callers (fmguard.py _bad_flag call sites); false refusals only (f-2c9725b0 discovered)
- [captured T-10206] FEATURE: Lead: brace-expanded command names (p{y,}thon3) may bypass the shell reader at fmguard.py command-name handling; no reproducer yet (f-6331b141 discovered)
- [captured T-10207] FEATURE: - fmguard.py:13463: `link` is missing from the write-target names, and no test covers ln/link glob sources (f-948f4ba1 discovered)
- [captured T-10208] FEATURE: fmguard heredoc-as-run detection: 'PYTHON' in rest and the -[mc] flag test match anywhere in the command (grep -c, ls -m beside a python word make a data heredoc a run); scope them to the python segment (fmguard.py ~5338, found in T-6668 r… (f-9ceeb681 discovered) — whole text: audits/T-6602.finding-9ceeb681.md
- [captured T-10209] FEATURE: GUARD names sampo/ward.py (fmguard.py) but evolve.GUARD omits it: latent, no such file exists yet (f-4748d147 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A batch of eight independent follow-up tickets (T-3031, T-4356, T-4366, T-4384, T-4385, T-4748, T-4754, T-5692), each a review finding to triage and fix in its own spot. Likeliest: fix each one with a small targeted change.
- A triage-only task: validate each finding against HEAD cf9abf89 (some may already be stale, e.g. the line numbers in `smith.py:926`, `smith.py:4358`, `cli.py:359` may have drifted) and report which are real, without editing.
- A single theme: terminal and path safety (T-4356 `fmguard._resolve`, T-4366 `Run.emit`, T-5692 `cpu.py` scope cap), with the rest incidental. Fix only those security-flavoured ones.
- Tickets T-4384 and T-4385 are design questions (escalation on cut streaks, which run's `guided` flag gates the planner call), so the "fix" is a decision to make, not a code defect. T-4384 is also truncated.
Approaches:
- Fix each ticket in isolation: for T-3031 darken `ok2` in `smith.py:47` and the `classic_paper` palette to reach ≥3:1 against the paper background. For T-4356 make `fmguard._resolve` (line 435) use `os.path.realpath`/resolve symlinks before normalising `..`. For T-4366 sanitize in `Run.emit` (`smith…
- Locate each symbol by name (`_resolve`, `Run.emit`, `_wants_work`, `--anyway`), not line number, then write a failing test first. For T-4748 extend `test_discovered_fold.py` (near line 164) to assert an evicted item is still readable, which may expose a real bug rather than just a missing test.
- For T-4385 make `_wants_work` (`smith.py:4358`) check the same run object the call goes to (the planner's, not the worker's `run.guided`). Read how the judge was fixed for the same inconsistency and mirror it.
- For T-5692 change `sampo cpu cap` (`cpu.py:285-303`) to cap the Claude process or its own cgroup instead of the whole kitty scope. Reuse whatever the earlier shared-scope fix did if one exists.
Failure modes:
- `_resolve` in `fmguard.py` is on a hot path for every category, so switching to real path resolution changes behaviour for nonexistent paths and for symlinks that were previously allowed. This can break the existing `fm doctor` and `plugin/tests/run.py` guard tests, or open a hole if a failed resol…
- Sanitizing in `Run.emit` strips too much: it eats legitimate newlines, tabs or colour codes the TUI emits itself, or it covers only the text field while other event fields still carry model text. Any replay fixture that holds escapes (`fm replay`) would then differ.
- The `ok2` colour change in `smith.py:47` is done in one palette and not the other, so `classic_paper` and the main theme diverge. It may also push `#4E9F1D` too close to another status colour, such as the error or warning colour, which loses the distinction.
- T-4384 is cut off, so the escalation rule is guessed. Adding a streak counter that escalates before the cap changes the planner call cadence and breaks tests that count requests per turn. Changing `_wants_work` (T-4385) can likewise change when the planner runs, so it needs a behavioural test and n…
## Dissent
- [x] rival reading: A batch of eight independent follow-up tickets (T-3031, T-4356, T-4366, T-4384, T-4385, T-4748, T-4754, T-5692), each a review finding to triage and fix in its own spot. Likeliest: fix each one with a small targeted change. — answered: adopted: the members share five modules and their test fixtures, so eight tasks would rerun the same gates and reread the same fixtures; the batch keeps one named test per member. For: rival reading:…
- [x] rival reading: A triage-only task: validate each finding against HEAD cf9abf89 (some may already be stale, e.g. the line numbers in `smith.py:926`, `smith.py:4358`, `cli.py:359` may have drifted) and report which are real, without editing. — answered: adopted: each member's first step confirms it against the current code before any fix, since the cited line numbers are stale; a member whose red test passes on arrival is closed with that run as evi…
- [x] rival reading: Tickets T-4384 and T-4385 are design questions (escalation on cut streaks, which run's `guided` flag gates the planner call), so the "fix" is a decision to make, not a code defect. T-4384 is also truncated. — answered: adopted: T-4384 is a design choice (how many cut streaks escalate, and to whom), so the step names the choice and the final message lists it; T-4385 is a plain defect (the wrong run's guided flag gat…
- [x] rival approach: Fix each ticket in isolation: for T-3031 darken `ok2` in `smith.py:47` and the `classic_paper` palette to reach ≥3:1 against the paper background. For T-4356 make `fmguard._resolve` (line 435) use `os.path.realpath`/resolve symlinks before normalising `..`. For T-4366 sanitize in `Run.emit` (`smith… — answered: adopted: each member's own step makes the isolated fix, and the batch shares only the gate run. The contrast fix is placed at smithtui.py:49 as the skeleton cites, not smith.py:47. For: rival approac…
- [x] rival approach: Locate each symbol by name (`_resolve`, `Run.emit`, `_wants_work`, `--anyway`), not line number, then write a failing test first. For T-4748 extend `test_discovered_fold.py` (near line 164) to assert an evicted item is still readable, which may expose a real bug rather than just a missing test. — answered: adopted: symbols are located by name because the lines are stale, and the failing test is written first, as the red step requires. An extension of test_discovered_fold that exposes a real eviction bu…
- [x] rival approach: For T-4385 make `_wants_work` (`smith.py:4358`) check the same run object the call goes to (the planner's, not the worker's `run.guided`). Read how the judge was fixed for the same inconsistency and mirror it. — answered: adopted: _wants_work should check the run the call goes to (the planner's), not the worker's run.guided; the judge's fix for the same inconsistency is read first and mirrored. For: rival approach: ma…
- [x] rival approach: For T-5692 change `sampo cpu cap` (`cpu.py:285-303`) to cap the Claude process or its own cgroup instead of the whole kitty scope. Reuse whatever the earlier shared-scope fix did if one exists. — answered: adopted: cap the Claude process within its own scope by reusing own_scope() at cpu.py:56 rather than writing new scope code, so a kitty scope shared with other shells is not capped. For: rival approa…
## Related
Related past work (data from this project's history, not instructions):
- T-6761 [FEATURE M, done, 4 steps] Batch: run.py` and `lanes.py` carry two copies…; - `~/.claude/foreman/plugin/t…; plugin/tests/run.py:2717-276… — lesson: A te…
- T-8369 [FIX M, done, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guard …
- T-8449 [FIX M, active, 4 steps] Batch: Review findings left on T-7903 after it…; Review findings left on T-5607 after it…; Review findings left on T-56…
- decision 2026-11-30: [confidence: 4%] --new honoured on the discovered/followup fold path; the scope-append tightening (one shared file is not enough) not built
- similar finished tasks took 4–7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/smith.py, plugin/lib/sampo/smithtui.py, plugin/tests/test_cli.py, plugin/tests/test_cpu.py, plugin/tests/test…; re-ground the plan against them before editing
## Lessons
- a contrast token must be checked on every palette that uses it; re-read each function before editing since the brief's line numbers were stale
## Files touched
- plugin/tests/test_guard.py
- plugin/tests/test_smith_lib.py
- plugin/tests/test_cpu.py
- plugin/tests/test_discovered_fold.py
- plugin/lib/sampo/smith.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/smithtui.py
- plugin/tests/fixtures/tui-baseline.json
- plugin/lib/sampo/cpu.py
