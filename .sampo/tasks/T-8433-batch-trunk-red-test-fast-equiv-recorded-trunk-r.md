---
id: T-8433
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_fast_equiv.py, plugin/tests/test_docs.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/docs.py, plugin/lib/sampo/fastbuild.py, plugin/lib/sampo/train.py]
depends_on: []
source: trunk-red
created: 2026-11-29T23:28:08Z
updated: 2026-12-01T02:38:17Z
asked: derived
batch: [T-7631, T-7774, T-8010, T-8025, T-8051, T-8077, T-8087, T-8092]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k SpeedBrief]
lane: ~/.claude/foreman.lanes/T-8433
lane_branch: foreman/T-8433
base: fc72d913572f1e5db41bca6d6d6284157577cb7c
base_tree: b80031449e4bc2ffa0d2a638be1e1158da9af5fb
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-12-01T02:19:49Z
plan0_scope: [plugin/tests/test_fast_equiv.py, plugin/tests/test_docs.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/docs.py, plugin/lib/sampo/fastbuild.py, plugin/lib/sampo/train.py]
lane_started: 2026-12-01T02:19:54Z
builder_model: haiku
review_tree: b80031449e4b
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
unproven: [meaning]
builder_returned: 2026-12-01T02:33:44Z
returned_tip: fc72d913572f1e5db41bca6d6d6284157577cb7c
lane_passed: {"tree": "b80031449e4bc2ffa0d2a638be1e1158da9af5fb", "cmds": ["python3 plugin/tests/run.py test_docs -k PluginFiles && python3 plugin/tests/run.py test_serve -k Run", "python3 plugin/tests/run.py test_fast_equiv -k Recorded", "python3 plugin/tests/run.py test_lane_train -k live_land_shape_base_red", "python3 plugin/tests/run.py test_map_room -k MapRoom", "python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_fmpy -k RegexPrograms && python3 plugin/tests/run.py test_lane_train -k Train && python3 plugin/tests/run.py test_moons_scale -k KeepGrow && python3 plugin/tests/run.py test_ship -k Ship && python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness && python3 plugin/tests/run.py test_taste_ledger -k Surfaces", "python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom"]}
---
# Batch: Trunk red: test_fast_equiv.Recorded; Trunk red: test_docs.PluginFiles, test_…; FIX: test_lane_train live_land_sh…
## Raw request
> T-7631: Trunk red: test_fast_equiv.Recorded
> 
> The repo-shape classes fail on trunk at fc45e0407; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-7774: Trunk red: test_docs.PluginFiles, test_serve.Run
> 
> The repo-shape classes fail on trunk at 529b49cc9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-8010: FIX: test_lane_train live_land_shape_base_red fails on this machine: no private-term list is set, so the refuse case lands instead of exiting non-zero (T-3731 run)
> T-8025: Trunk red: test_suite_hygiene.SuiteHygiene, test_fmpy.RegexPrograms, test_lane_train.Train, test_moons_scale.KeepGrow, test_ship.Ship, test_ship_waits_for_ship.Liveness, test_taste_ledger.Surfaces
> 
> The repo-shape classes fail on trunk at db90e3e0e; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-8051: Trunk red: test_map_room.MapRoom
> 
> The repo-shape classes fail on trunk at 140900684; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-8077: Trunk red: test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom
> 
> The repo-shape classes fail on trunk at 0b345413b; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-8087: Trunk red: test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom
> 
> The repo-shape classes fail on trunk at 192a26ae4; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> T-8092: Trunk red: test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom
> 
> The repo-shape classes fail on trunk at 1a281cb19; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Interpretation
Reading 1: do T-7631, T-7774, T-8010, T-8025, T-8051, T-8077, T-8087, T-8092 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8433. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7631: Trunk red: test_fast_equiv.Recorded works — verify with `python3 plugin/tests/run.py test_fast_equiv -k Recorded`
- [x] T-7774: Trunk red: test_docs.PluginFiles, test_serve.Run works — verify with `python3 plugin/tests/run.py test_docs -k PluginFiles && python3 plugin/tests/run.py test_serve -k Run`
- [x] T-8010: FIX: test_lane_train live_land_shape_base_red fails on this machine: no private-term… works — verify with `python3 plugin/tests/run.py test_lane_train -k live_land_shape_base_red`
- [x] T-8025: Trunk red: test_suite_hygiene.SuiteHygiene, test_fmpy.RegexPrograms,… works — verify with `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_fmpy -k RegexPrograms && python3 plugin/tests/run.py test_lane_train -k Train && python3 plugin/tests/run.py test_moons_scale -k KeepGrow && python3 plugin/tests/run.py test_ship -k Ship && python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness && python3 plugin/tests/run.py test_taste_ledger -k Surfaces`
- [x] T-8051: Trunk red: test_map_room.MapRoom works — verify with `python3 plugin/tests/run.py test_map_room -k MapRoom`
- [x] T-8077: Trunk red: test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom works — verify with `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom`
- [x] T-8087: Trunk red: test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom works — verify with `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom`
- [x] T-8092: Trunk red: test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom works — verify with `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom`
## Non-goals
## Approach (options → choice → why)
1. use what exists: write the failing tests for every member first, then fix each red class at the code its brief names; likely outcome: a shared fix may clear several classes at once, but one failing member blocks the shared gate run. 2. do less: close only T-7631 and T-8010 now and leave the rest red; fails if: the other six keep refusing closes. 3. batch with per-member gates: one plan read and one commit, with each step running only its own -k tests; fails if: a shared step breaks another member's tests and nothing says which member it was. Choice 1 (60%): the batch is what the reading asks for, and the per-member criteria keep each closure honest. Reading 2 stays open if a member later needs its own plan.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_train.py, plugin/lib/sampo/lanes.py, docs/map/files-lib-6.md, plugin/lib/sampo/cli.py, plugin/tests/test_lane_land.py; past FIXes T-6768, T-6896, T-6950, T-7189, T-7195.
## Execution prompt
## Steps
1. [x] T-7631: Trunk red: test_fast_equiv.Recorded
2. [x] T-7774: Trunk red: test_docs.PluginFiles, test_serve.Run
3. [x] T-8010: FIX: test_lane_train live_land_shape_base_red fails on this machine: no private-term…
4. [x] T-8025: Trunk red: test_suite_hygiene.SuiteHygiene, test_fmpy.RegexPrograms,…
5. [x] T-8051: Trunk red: test_map_room.MapRoom
6. [x] T-8077: Trunk red: test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom
7. [x] T-8087: Trunk red: test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom
8. [x] T-8092: Trunk red: test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom
## Resume here
## Docs impact
none: no behaviour or docs changed; the fixes are already on trunk
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_fast_equiv -k Recorded 2>&1 | tail -60` → exit 0 · Ran 1 tests in 23.2s (1 jobs, 14 at a time; slowest: Recorded 16s; cpu 20.3 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:20:40Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_fast_equiv -k Recorded 2>&1 | tail -60` → exit 0 · Ran 1 tests in 23.2s (1 jobs, 14 at a time; slowest: Recorded 16s; cpu 20.3 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:20:40Z)
- (step 1) `python3 plugin/tests/run.py test_fast_equiv -k Recorded` → exit 0 · Ran 1 tests in 18.3s (1 jobs, 14 at a time; slowest: Recorded 17s; cpu 14.0 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:21:01Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k PluginFiles && python3 plugin/tests/run.py test_serve -k Run` → exit 0 · Ran 30 tests in 97.4s (10 jobs, 14 at a time; slowest: Run 50s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 16s, BoardRun 8s; cpu 48.0 s; waited 95 s of 97 s wall for a slot (97%), 305 s summed over jobs; left free slots to others: a priority run 3 s of 97 s wall) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:23:58Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k live_land_shape_base_red` → exit 0 · Ran 1 tests in 9.5s (1 jobs, 14 at a time; slowest: Train 4s; cpu 2.9 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:24:26Z)
- (step 4) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_fmpy -k RegexPrograms && python3 plugin/tests/run.py test_lane_train -k Train && python3 plugin/tests/run.py test_moons_scale -k KeepGrow && python3 plugin/tests/run.py test_ship -k Ship && python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness && python3 plugin/tests/run.py test_taste_ledger -k Surfaces` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 14 at a time; slowest: Surfaces 0s; cpu 1.1 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:31:16Z)
- (ac 5) `timeout 900 python3 plugin/tests/run.py test_map_room -k MapRoom 2>&1 | grep -v 'CPU slot' | tail -40` → exit 0 · Ran 7 tests in 1.6s (1 jobs, 14 at a time; slowest: MapRoom 0s; cpu 1.3 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:31:20Z)
- (step 5) `timeout 900 python3 plugin/tests/run.py test_map_room -k MapRoom 2>&1 | grep -v 'CPU slot' | tail -40` → exit 0 · Ran 7 tests in 1.6s (1 jobs, 14 at a time; slowest: MapRoom 0s; cpu 1.3 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:31:20Z)
- (step 5) `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 1.7s (1 jobs, 14 at a time; slowest: MapRoom 0s; cpu 1.4 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:31:25Z)
- (step 6) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 1.5s (1 jobs, 14 at a time; slowest: MapRoom 0s; cpu 1.2 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:31:36Z)
- (step 7) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 2.6s (1 jobs, 14 at a time; slowest: MapRoom 1s; cpu 1.6 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:31:55Z)
- (step 8) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 2.5s (1 jobs, 14 at a time; slowest: MapRoom 1s; cpu 1.6 s) / OK [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:32:12Z)
- (audit intent) `re-read the brief: no code change needed; the 8 criteria already pass at fc72d91357` → empty diff: nothing to review; each criterion's own command re-ran green [tree b80031449e4b] (2026-12-01T02:32:53Z)
- (audit edge) `every criterion command re-run in this worktree: all exit 0` → no diff, so no new edge; test_suite_hygiene, test_fmpy, test_lane_train, test_moons_scale, test_ship, test_ship_waits_for_ship, test_taste_ledger, test_map_room, test_docs, test_serve, test_fast_equiv, test_lanes SpeedBrief all OK [tree b80031449e4b] (2026-12-01T02:32:54Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Recorded` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T02:21:01Z [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:33:23Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k PluginFiles && python3 plugin/tests/run.py test_serve -k Run` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T02:23:58Z [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:33:23Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_train -k live_land_shape_base_red` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T02:24:26Z [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:33:23Z)
- (ac 4) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_fmpy -k RegexPrograms && python3 plugin/tests/run.py test_lane_train -k Train && python3 plugin/tests/run.py test_moons_scale -k KeepGrow && python3 plugin/tests/run.py test_ship -k Ship && python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness && python3 plugin/tests/run.py test_taste_ledger -k Surfaces` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T02:31:16Z [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:33:23Z)
- (ac 5) `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T02:31:25Z [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:33:23Z)
- (ac 6) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T02:32:12Z [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:33:23Z)
- (ac 7) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T02:32:12Z [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:33:23Z)
- (ac 8) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T02:32:12Z [ran] [tree b80031449e4b] [world c30dcdb9a4] (2026-12-01T02:33:23Z)
- (audit edge) `intent + edge: no diff; all 8 criteria re-run green at fc72d91357 (evidence steps 1-8)` → every criterion command exits 0; no diff to edge [tree b80031449e4b] (2026-12-01T02:33:23Z)
- (ac 1) `python3 plugin/tests/run.py test_fast_equiv -k Recorded` → exit 0 · Ran 1 tests in 16.0s (1 jobs, 14 at a time; slowest: Recorded 14s; cpu 13.3 s) / OK [ran] [tree b80031449e4bc2ffa0d2a638be1e1158da9af5fb] [world c30dcdb9a4] (2026-12-01T02:38:17Z)
- (ac 2) `python3 plugin/tests/run.py test_docs -k PluginFiles && python3 plugin/tests/run.py test_serve -k Run` → exit 0 · Ran 30 tests in 41.8s (10 jobs, 14 at a time; slowest: Run 25s, RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 6s, BoardRun 4s; cpu 42.6 s; waited 15 s of 42 s wall for a slot (36%), 77 s summed over jobs; left free slots to others: a priority run 2 s of 42 s wall) / OK [ran] [tree b80031449e4bc2ffa0d2a638be1e1158da9af5fb] [world c30dcdb9a4] (2026-12-01T02:38:17Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_train -k live_land_shape_base_red` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 14 at a time; slowest: Train 2s; cpu 2.8 s) / OK [ran] [tree b80031449e4bc2ffa0d2a638be1e1158da9af5fb] [world c30dcdb9a4] (2026-12-01T02:38:17Z)
- (ac 4) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_fmpy -k RegexPrograms && python3 plugin/tests/run.py test_lane_train -k Train && python3 plugin/tests/run.py test_moons_scale -k KeepGrow && python3 plugin/tests/run.py test_ship -k Ship && python3 plugin/tests/run.py test_ship_waits_for_ship -k Liveness && python3 plugin/tests/run.py test_taste_ledger -k Surfaces` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 14 at a time; slowest: Surfaces 0s; cpu 1.2 s) / OK [ran] [tree b80031449e4bc2ffa0d2a638be1e1158da9af5fb] [world c30dcdb9a4] (2026-12-01T02:38:17Z)
- (ac 5) `python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 2.1s (1 jobs, 14 at a time; slowest: MapRoom 1s; cpu 1.5 s) / OK [ran] [tree b80031449e4bc2ffa0d2a638be1e1158da9af5fb] [world c30dcdb9a4] (2026-12-01T02:38:17Z)
- (ac 6) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 3.6s (1 jobs, 14 at a time; slowest: MapRoom 1s; cpu 1.6 s) / OK [ran] [tree b80031449e4bc2ffa0d2a638be1e1158da9af5fb] [world c30dcdb9a4] (2026-12-01T02:38:17Z)
- (ac 7) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 1.9s (1 jobs, 14 at a time; slowest: MapRoom 0s; cpu 1.5 s) / OK [ran] [tree b80031449e4bc2ffa0d2a638be1e1158da9af5fb] [world c30dcdb9a4] (2026-12-01T02:38:17Z)
- (ac 8) `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_map_room -k MapRoom` → exit 0 · Ran 7 tests in 1.7s (1 jobs, 14 at a time; slowest: MapRoom 1s; cpu 1.4 s) / OK [ran] [tree b80031449e4bc2ffa0d2a638be1e1158da9af5fb] [world c30dcdb9a4] (2026-12-01T02:38:17Z)
## Log
- 2026-11-29T23:28:08Z created
- 2026-11-30T02:27:59Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:29:49Z planning pass: scope plugin/tests/test_fast_equiv.py, plugin/tests/test_docs.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/docs.py, plugin/lib/sampo/fastbuild.py, plugin/lib/sampo/train.py
- 2026-12-01T02:19:45Z lane: ~/.claude/foreman.lanes/T-8433 on foreman/T-8433
- 2026-12-01T02:19:49Z focused
- 2026-12-01T02:19:49Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-12-01T02:33:28Z done
- 2026-12-01T02:33:44Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8300 [FIX M, done, 2 steps] Batch: Small correctness notes from builders: …; test_verifying.Independent red on trunk… — lesson: Test a verify path by calling it direct…
- T-6838 [FIX M, done, 8 steps] Batch: Trunk red: test_docs.PluginFiles, test_…; Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegi… — lesson: a map fi…
- T-6849 [FIX M, blocked, 8 steps] Batch: Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegistrations, …; Trunk red: test_cli.HelpRegi… — lesson: MASTE…
- decision 2026-11-29: Criterion 1 verify (test_board test_live) stays red on test_lane_train live_land_shape_base_red: the refuse case lands because this machine has no p…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/train.py, plugin/tests/test_docs.py, plugin/tests/test_fast_equiv.py, plugin/tests/test_lane_train.py; re-ground the plan against them before editing
## Regression test
none: no code changed; each criterion's own test already passes at fc72d91357 (evidence steps 1-8)
## Why not caught
none: no code changed, so no guard was missing; the criteria run is the check
## Lessons
- Trunk-red batch items T-7631..T-8092 were already fixed on trunk at fc72d91357 (T-8010 fixed by a made-up private-term list in its test); verify the criteria before planning a fix
