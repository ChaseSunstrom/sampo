---
id: T-9318
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_train.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/release.py]
depends_on: []
source: discovered
created: 2026-12-01T08:11:00Z
updated: 2026-12-03T17:36:20Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_train.StandingShip, python3 -m unittest plugin.tests.test_train]
base: 905de0c0ab79c8ea6701088789c34e5966e4587d
base_tree: 3d9b8cd81d771898d717bd2a18e1541831abb069
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T01:40:49Z
plan0_scope: [plugin/tests/test_train.py, plugin/lib/sampo/train.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-12-02T03:12:04Z
returned_tip: cce01662486f2f5eb6e0c1476b662582da8932de
review_tree: 0d412bb35d64
reviewed_tip: cce01662486f2f5eb6e0c1476b662582da8932de
accepted_tip: cce01662486f2f5eb6e0c1476b662582da8932de
accepted_at: 1796181210.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T04:26:13Z
---
# FIX: test_train StandingShip::test_the_marker_is_taken_in_both_spellings_and_never_reaches_a_task_grants_ship_in_line fails on HEAD: SAMPO_LAND_STANDING_SHIP is still set in the ship's env after the marker is taken (found in T-8407)
## Raw request
> FIX: test_train StandingShip::test_the_marker_is_taken_in_both_spellings_and_never_reaches_a_task_grants_ship_in_line fails on HEAD: SAMPO_LAND_STANDING_SHIP is still set in the ship's env after the marker is taken (found in T-8407)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the test passes on trunk — verify with `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_train.py -k test_the_marker_is_taken_in_both_spellings`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Read the StandingShip test in plugin/tests/test_train.py and locate where the marker is taken in both spellings.
2. [x] Find where SAMPO_LAND_STANDING_SHIP is set in the ship's env and where the marker-taking code runs.
3. [x] Clear SAMPO_LAND_STANDING_SHIP from the ship's env when the marker is taken, in both spellings, before any task is granted ship in line.
4. [x] Run the criterion command and report its output, including any failure.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_train.StandingShip` → ✗ exit 1 · Ran 23 tests in 50.4s (23 jobs, 14 at a time; slowest: StandingShip.test_why_is_refused_on_anything_but_auto_on 1s, StandingShip.test_an_inline_ship_that_finds_a_ship_running_joins_it_no_longer_than_the_land_waits 1s, StandingShip.test_the_lands_ship_carries_the_marker_for_the_standing_grant_alone 1s; cpu 26.0 s; waited 21 s of 50 s wall for a slot (41%), 191 s summed over jobs) / FAILED (1 classes: test_train.StandingShip.test_the_marker_is_taken_in_both_spellings_and_never_reaches_a_task_grants_ship_in_line) [ran] [tree fce5fd5747e6] [world c30dcdb9a4] (2026-12-02T01:42:35Z)
- (step 2) `python3 -m unittest plugin.tests.test_train` → exit 0 · Ran 464 tests in 1186.8s (242 jobs, 14 at a time; slowest: PipelineLanesTrainFirst 270s, LeftoverKnownRed 54s, TrunkMoves 32s; cpu 649.8 s; waited 1107 s of 1187 s wall for a slot (93%), 14077 s summed over jobs; left free slots to others: a priority run 93 s of 1187 s wall) / OK [ran] [tree bf5b53fbe3a6] [world c30dcdb9a4] (2026-12-02T02:27:53Z)
- (ac 1) `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_train.py -k test_the_marker_is_taken_in_both_spellings` → exit 0 · .                                                                        [100%] / 1 passed, 237 deselected in 2.88s [ran] [tree bf5b53fbe3a6] [world c30dcdb9a4] (2026-12-02T02:33:53Z)
- (step 1) `python3 -m unittest plugin.tests.test_train.StandingShip` → exit 0 · Ran 0 tests in 19.0s (0 jobs, 14 at a time; slowest: ; cpu 13.0 s); 23 more green in the cache / OK [ran] [tree bf5b53fbe3a6] [world c30dcdb9a4] (2026-12-02T02:33:53Z)
- (step 3) `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_train.py -k test_the_marker_is_taken_in_both_spellings` → exit 0 · .                                                                        [100%] / 1 passed, 237 deselected in 2.88s [ran] [tree bf5b53fbe3a6] [world c30dcdb9a4] (2026-12-02T02:33:53Z)
- (step 4) `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_train.py -k test_the_marker_is_taken_in_both_spellings` → exit 0 · .                                                                        [100%] / 1 passed, 237 deselected in 2.88s [ran] [tree bf5b53fbe3a6] [world c30dcdb9a4] (2026-12-02T02:33:53Z)
- (audit self) `StandingShip 23/23 OK; test_train 238 OK (direct and evidence step 2); test_release+test_core 336 OK` → no findings [tree bf5b53fbe3a6] (2026-12-02T02:33:53Z)
- (ac 1) `~/.local/share/uv/tools/pytest/bin/python -m pytest -q plugin/tests/test_train.py -k test_the_marker_is_taken_in_both_spellings` → exit 0 · .                                                                        [100%] / 1 passed, 237 deselected in 0.67s [ran] [tree 0d412bb35d64c8b3971e874f43aab9e26a2fba65] [world c30dcdb9a4] (2026-12-02T03:12:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0d412bb35d64] (2026-12-02T03:13:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0d412bb35d64] (2026-12-02T03:13:20Z)
## Log
- 2026-12-01T08:11:00Z created
- 2026-12-01T08:11:26Z planning pass: wrote steps from one model call
- 2026-12-01T08:11:31Z planning pass: scope plugin/tests/test_train.py, plugin/lib/sampo/train.py
- 2026-12-02T01:40:46Z lane: ~/.claude/foreman.lanes/T-9318 on foreman/T-9318
- 2026-12-02T01:40:49Z focused
- 2026-12-02T01:40:49Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T01:42:45Z scope widened: core.py (LAND_SHIP_ENV_NAMES) and release.py (_land_marker) read the same marker; the fix must drop both spellings where the marker is read, not only train.py's _ship_env
- 2026-12-02T02:33:16Z set scope=['plugin/tests/test_train.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/release.py']
- 2026-12-02T02:33:17Z scope: core.py and release.py read the same standing-ship marker; both spellings must be dropped where it is read (the fix is in those readers)
- 2026-12-02T02:34:23Z done
- 2026-12-02T02:34:47Z committed f462255aa3 (4 files)
- 2026-12-02T03:12:04Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T04:26:13Z merged foreman/T-9318 in merge train
- 2026-12-02T04:26:26Z lane removed: ~/.claude/foreman.lanes/T-9318
- 2026-12-03T17:36:20Z includes T-8888: Review findings left on T-6650 after its fix rounds
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-8359 [SECURITY M, active, 2 steps] Batch: A command name split across a substitut…; The state-env ask (T-5379) misses indir… — lesson: A literal echo or printf in a co…
- decision 2026-12-01: Failures in test_train StandingShip and CloseKnownRed are environmental, not from this batch
- similar past tasks were M: consider --tier M
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 1 Read the StandingShip test in plugin/tests/test_train.py and locate where the marker is taken in bo…
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
