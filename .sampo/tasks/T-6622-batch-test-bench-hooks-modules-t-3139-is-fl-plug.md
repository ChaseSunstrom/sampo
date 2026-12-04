---
id: T-6622
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_bench_hooks.py, plugin/tests/bench_hooks.py, plugin/tests/test_lane_land.py, plugin/tests/test_board_verbs.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:42Z
updated: 2026-12-03T06:02:06Z
asked: derived
batch: [T-3187, T-4360, T-4477, T-5493, T-5810, T-5815, T-6249, T-6306]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_bench_hooks.py -q, python3 -m pytest plugin/tests/test_lane_land.py -q, python3 -m pytest plugin/tests/test_board_verbs.py -q]
base: 1bd777af030c16acff4f49e94bd3511b0cb3e557
base_tree: 3076d294c371ff7c0ec7a776dc7124d055635cad
lane_branch: foreman/T-6622
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T08:41:48Z
plan0_scope: [plugin/tests/test_bench_hooks.py, plugin/tests/test_lane_land.py, plugin/tests/test_board_verbs.py]
builder_model: haiku
paused_tree: 25b7fe6ffae2d785953c928142cbee3498d53a41
run_kept: ~/.claude/foreman.lanes/T-6622
parked_tip: 1bd777af030c16acff4f49e94bd3511b0cb3e557
parked_for: T-9493
---
# Batch: test_bench_hooks Modules (T-3139) is fl…; - plugin/tests/test_lane_land.py:27 set…; test_board_verbs release_che…
## Raw request
> T-3187: test_bench_hooks Modules (T-3139) is flaky: it failed once inside T-3139's close while two builders started (load ~30), and passed 4 of 5 runs otherwise; find its timing or shared-state assumption
> T-4360: - plugin/tests/test_lane_land.py:27 sets FM_STALL_CACHE_S in-process, the same leak pattern
> (noticed by an agent; research T-4289-review)
> T-4477: test_board_verbs release_check (doctor and demo in a temporary home) failed once inside a full affected run and passed alone: timing-sensitive under load
> T-5493: Regression: python3 plugin/tests/run.py test_kalevala test_night broke at 8b605fe07d…; the check passed for T-3082
> T-5810: Regression: python3 plugin/tests/run.py test_lane_land broke at 0405c2b950 (Fixer and…; the check passed for T-4062
> T-5815: Regression: python3 plugin/tests/run.py test_cli test_board_verbs test_t broke at…; the check passed for T-3454
> T-6249: Regression: python3 plugin/tests/run.py test_lanepilot test_pilotsig broke at 81dca88423…; the check passed for T-6011
> T-6306: Regression: python3 plugin/tests/run.py test_state_write_inventory test_ broke at…; the check passed for T-5997
## Interpretation
Reading 1: do T-3187, T-4360, T-4477, T-5493, T-5810, T-5815, T-6249, T-6306 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6622. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3187: test_bench_hooks Modules (T-3139) is flaky: it failed once inside T-3139's close while… works — verify with `for i in 1 2 3 4 5; do python3 plugin/tests/run.py test_bench_hooks || exit 1; done`
- [ ] T-4360: - plugin/tests/test_lane_land.py:27 sets FM_STALL_CACHE_S in-process, the same leak… works — verify with `python3 plugin/tests/run.py test_lane_land && ! grep -nE 'environ\[.FM_STALL_CACHE_S.\] *=' plugin/tests/test_lane_land.py`
- [ ] T-4477: test_board_verbs release_check (doctor and demo in a temporary home) failed once inside… works — verify with `for i in 1 2 3; do python3 plugin/tests/run.py test_board_verbs || exit 1; done`
- [ ] T-5493: Regression: python3 plugin/tests/run.py test_kalevala test_night broke at 8b605fe07d… works — verify with `python3 plugin/tests/run.py test_kalevala test_night`
- [ ] T-5810: Regression: python3 plugin/tests/run.py test_lane_land broke at 0405c2b950 (Fixer and… works — verify with `python3 plugin/tests/run.py test_lane_land`
- [ ] T-5815: Regression: python3 plugin/tests/run.py test_cli test_board_verbs test_t broke at… works — verify with `python3 plugin/tests/run.py test_cli test_board_verbs test_t`
- [ ] T-6249: Regression: python3 plugin/tests/run.py test_lanepilot test_pilotsig broke at 81dca88423… works — verify with `python3 plugin/tests/run.py test_lanepilot test_pilotsig`
- [ ] T-6306: Regression: python3 plugin/tests/run.py test_state_write_inventory test_ broke at… works — verify with `python3 plugin/tests/run.py test_state_write_inventory`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: run each member's listed test module with plugin/tests/run.py, then fix the leaking or timing-sensitive test in place. Fails if: a fix needs a harness the repo does not have. 2. Do less: fix only T-3187 and T-4360, the two with named causes, and leave the three regressions open. Likely outcome: T-5493, T-5810, T-5815, T-6249 and T-6306 stay broken and the batch cannot close done. 3. Write failing tests for all eight members first, then fix each by its cause (shared state, in-process env leak, timing under load, regression at a named commit). Fails if: one cause is shared by several members and a fix for one reopens another, which the close-time replay would catch. Choice 3 (70%): it keeps the batch contract of failing tests first and gates run once, and it covers every member. The uncertainty is whether the regressions share causes.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_gate_ledger.py; past FIXes T-6804.
## Execution prompt
## Steps
1. [x] T-3187: test_bench_hooks Modules (T-3139) is flaky: it failed once inside T-3139's close while…
2. [x] T-4360: - plugin/tests/test_lane_land.py:27 sets FM_STALL_CACHE_S in-process, the same leak…
3. [x] T-4477: test_board_verbs release_check (doctor and demo in a temporary home) failed once inside…
4. [x] T-5493: Regression: python3 plugin/tests/run.py test_kalevala test_night broke at 8b605fe07d…
5. [x] T-5810: Regression: python3 plugin/tests/run.py test_lane_land broke at 0405c2b950 (Fixer and…
6. [ ] T-5815: Regression: python3 plugin/tests/run.py test_cli test_board_verbs test_t broke at…  <- CURRENT
7. [x] T-6249: Regression: python3 plugin/tests/run.py test_lanepilot test_pilotsig broke at 81dca88423…
8. [x] T-6306: Regression: python3 plugin/tests/run.py test_state_write_inventory test_ broke at…
## Resume here
<!-- auto -->
- 2026-11-29T09:15:43Z step 6/8: T-5815: Regression: python3 plugin/tests/run.py test_cli test_board_verbs test_t broke at…
- git: foreman/T-6622; 3 uncommitted: plugin/tests/bench_hooks.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_lane_land.py
- failures met: 0 exit 0
## Docs impact
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_lane_land && ! grep -nE 'environ\[.FM_STALL_CACHE_S.\] *=' plugin/tests/test_lane_land.py` → exit 0 · Ran 5 tests in 19.2s (3 jobs, 16 at a time; slowest: ShipDirectCommits 4s, PushHold 1s, LandNice 0s; cpu 15.2 s); 118 more green in the cache / OK [ran] [tree 25b7fe6ffae2] [world c30dcdb9a4] (2026-11-29T08:51:55Z)
- (step 1) `for i in 1 2 3 4 5; do python3 plugin/tests/run.py test_bench_hooks || exit 1; done` → exit 0 · Ran 1 tests in 29.4s (1 jobs, 16 at a time; slowest: ScriptReadSpeed 0s; cpu 25.5 s); 27 more green in the cache / OK [ran] [tree 25b7fe6ffae2] [world c30dcdb9a4] (2026-11-29T08:51:55Z)
- (step 3) `for i in 1 2 3; do python3 plugin/tests/run.py test_board_verbs || exit 1; done` → exit 0 · Ran 0 tests in 25.6s (0 jobs, 16 at a time; slowest: ; cpu 25.0 s); 8 more green in the cache / OK [ran] [tree 25b7fe6ffae2] [world c30dcdb9a4] (2026-11-29T08:54:40Z)
- (step 4) `python3 plugin/tests/run.py test_kalevala test_night` → exit 0 · Ran 261 tests in 62.3s (50 jobs, 16 at a time; slowest: KalevalaStep 22s, KalevalaFleet 8s, KalevalaWatch 7s; cpu 85.2 s; waited 23 s of 62 s wall for a slot (37%), 266 s summed over jobs) / OK [ran] [tree 25b7fe6ffae2] [world c30dcdb9a4] (2026-11-29T08:55:44Z)
- (step 5) `python3 plugin/tests/run.py test_lane_land` → exit 0 · Ran 5 tests in 16.2s (3 jobs, 16 at a time; slowest: ShipDirectCommits 2s, PushHold 0s, LandNice 0s; cpu 15.5 s); 118 more green in the cache / OK [ran] [tree 25b7fe6ffae2] [world c30dcdb9a4] (2026-11-29T08:56:01Z)
- (step 6) `python3 plugin/tests/run.py test_cli test_board_verbs test_t` → ✗ exit 1 · Ran 3864 tests in 815.3s (2346 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 166s, LeanKindGateHookDelay 64s, ExpressLand.test_t5848_live_expre … s_one_train 59s; cpu 3032.9 s; waited 719 s of 815 s wall for a slot (88%), 7431 s summed over jobs); 261 more green in the cache / FAILED (10 classes: test_private_sink_inventory.PrivateSinkInventory.test_the_target_the_walk_cannot_place_does_not_grow, test_child_launch.LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence, test_moons_scale.KeepGrow, test_train.ExcuseSitesKnownRed, test_perf_cost.DegradeOnPace, +5 more) [ran] [tree 25b7fe6ffae2] [world c30dcdb9a4] (2026-11-29T09:09:37Z)
- (step 7) `python3 plugin/tests/run.py test_lanepilot test_pilotsig` → exit 0 · Ran 569 tests in 171.2s (151 jobs, 16 at a time; slowest: LanePilot 21s, PilotHaiku 18s, Argv 15s; cpu 389.4 s; waited 145 s of 171 s wall for a slot (85%), 1686 s summed over jobs); 5 more green in the cache / OK [ran] [tree 25b7fe6ffae2] [world c30dcdb9a4] (2026-11-29T09:12:29Z)
- (step 8) `python3 plugin/tests/run.py test_state_write_inventory` → exit 0 · Ran 7 tests in 12.3s (1 jobs, 16 at a time; slowest: StateWriteInventory 7s; cpu 12.1 s) / OK [ran] [tree 25b7fe6ffae2] [world c30dcdb9a4] (2026-11-29T09:12:42Z)
## Log
- 2026-11-26T01:49:42Z created
- 2026-11-27T14:04:01Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:04:28Z planning pass: scope plugin/tests/test_bench_hooks.py, plugin/tests/test_lane_land.py, plugin/tests/test_board_verbs.py
- 2026-11-29T08:41:46Z lane: ~/.claude/foreman.lanes/T-6622 on foreman/T-6622
- 2026-11-29T08:41:48Z focused
- 2026-11-29T08:41:48Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T08:41:59Z focused
- 2026-11-29T08:47:34Z scope widened: plugin/tests/bench_hooks.py (T-3187: hook_modules measures again when an attempt yields no dump; the helper is where the flake's empty map comes from)
- 2026-11-29T08:47:34Z set scope=['plugin/tests/test_bench_hooks.py', 'plugin/tests/bench_hooks.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_board_verbs.py']
- 2026-11-29T09:16:37Z blocked: step 6 (test_cli test_board_verbs test_t) red: 10 test classes fail on trunk 1bd777af0 too (captured T-7973); the named regression modules test_cli and test_board_verbs pass. Steps 1-5 and 7-8 green; uncommitted fixes in bench_hooks.py, test_bench_hooks.py, test_lane_land.py
- 2026-12-03T06:01:14Z lane removed: ~/.claude/foreman.lanes/T-6622 (branch foreman/T-6622 kept: not merged)
- 2026-12-03T06:02:06Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/test_lane_land.py; re-ground the plan against them before editing
