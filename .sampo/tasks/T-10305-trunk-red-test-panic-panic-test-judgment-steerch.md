---
id: T-10305
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_panic.py, plugin/tests/test_judgment.py, plugin/tests/test_code_worker.py, plugin/tests/test_code_planner.py]
depends_on: []
source: discovered
created: 2026-12-03T04:52:26Z
updated: 2026-12-03T12:58:38Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_panic.py, python3 -m unittest discover -s plugin/tests -p test_judgment.py, python3 -m unittest discover -s plugin/tests -p 'test_code_[pw]*.py']
lane_branch: foreman/T-10305
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-03T04:53:26Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T04:53:34Z
plan0_scope: [plugin/tests/test_panic.py, plugin/tests/test_judgment.py, plugin/tests/test_code_worker.py, plugin/tests/test_code_planner.py]
builder_model: haiku
paused_tree: 9b886b105e0806071511b8db28df6d99164df71e
parked_tip: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
parked_for: T-10335
---
# Trunk red: test_panic.Panic, test_judgment.SteerChecks, test_code_worker.Worker, test_code_planner.VerifyDoor
## Raw request
> Trunk red: test_panic.Panic, test_judgment.SteerChecks, test_code_worker.Worker, test_code_planner.VerifyDoor
## Interpretation
Reading 1: each red class was turned red by a specific recent merge that regressed working code, so the fix belongs in the code. Reading 2: some of the failures are stale expectations left behind by intended changes, so the tests need updating. Both readings can hold for different failures, so the decision is per failure, made by bisecting each one. Reading 1 holds as the default, and a test is changed only when its culprit merge is shown to be intended.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_panic.Panic is green — verify with `python3 plugin/tests/run.py test_panic -k Panic`
- [ ] test_judgment.SteerChecks is green — verify with `python3 plugin/tests/run.py test_judgment -k SteerChecks`
- [ ] test_code_worker.Worker is green — verify with `python3 plugin/tests/run.py test_code_worker -k Worker`
- [ ] test_code_planner.VerifyDoor is green — verify with `python3 plugin/tests/run.py test_code_planner -k VerifyDoor`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run each class alone on trunk, use sampo bisect to name the merge behind each failure, then fix whichever side that merge contradicts; fails if: bisect is unavailable, or all four classes share one culprit, which would make per-class triage misleading. 2. do less: revert the named culprit merges wholesale to make the four classes green; likely outcome: they pass quickly, but the intended changes those merges carried are lost, and the brief allows stale-expectation edits only where a change was intended. 3. do all four at once: rewrite the four test expectations to match current behavior; likely outcome: green, but it hides real regressions in the panic and worker code, which fails the intent of the task. Choice 1 (75%): per-failure triage follows step 1 of the brief and keeps intended changes intact. I have not yet confirmed which merge caused each failure, and the bisect result could change the choice for an individual class.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/ops-2.md, plugin/lib/sampo/landlock.py, plugin/lib/sampo/smith.py, plugin/tests/test_landlock.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [ ] Run each class alone on trunk, read each failure, name the merge that turned it red (sampo bisect if unclear)  <- CURRENT
2. [ ] Fix the regressed code, or the stale expectation only where the change was intended, test-first
3. [ ] Run the four classes and the culprit merges' own tests
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_panic -k Panic` → ✗ exit 1 · Ran 9 tests in 49.7s (9 jobs, 16 at a time; slowest: Panic.test_pause_now_run_inside_an_fm_session_writes_its_record_before_stopping_its_own_session 21s, Panic.test_pause_now_stops_what_runs_frees_leases_and_writes_a_record 4s, Panic.test_pause_now_stops_a_running_fm_run_session 3s; cpu 12.2 s) / FAILED (1 classes: test_panic.Panic.test_pause_now_run_inside_an_fm_session_writes_its_record_before_stopping_its_own_session) [ran] [world c30dcdb9a4] (2026-12-03T12:58:38Z)
- (ac 2) `python3 plugin/tests/run.py test_judgment -k SteerChecks` → ✗ exit 1 · Ran 8 tests in 6.6s (1 jobs, 16 at a time; slowest: SteerChecks 2s; cpu 2.6 s) / FAILED (1 classes: test_judgment.SteerChecks) [ran] [world c30dcdb9a4] (2026-12-03T12:58:38Z)
- (ac 3) `python3 plugin/tests/run.py test_code_worker -k Worker` → ✗ exit 1 · Ran 66 tests in 244.3s (1 jobs, 16 at a time; slowest: Worker 136s; cpu 93.4 s) / FAILED (1 classes: test_code_worker.Worker) [ran] [world c30dcdb9a4] (2026-12-03T12:58:38Z)
- (ac 4) `python3 plugin/tests/run.py test_code_planner -k VerifyDoor` → ✗ exit 1 · Ran 3 tests in 11.8s (3 jobs, 16 at a time; slowest: VerifyDoor.test_verify_door_at_the_plan_is_never_run_and_the_planner_is_told_the_path 4s, VerifyDoor.test_verify_door_is_not_made_of_the_plan_checks_own_output 3s, VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named 1s; cpu 7.5 s; waited 6 s of 12 s wall for a slot (51%), 13 s summed over jobs) / FAILED (1 classes: test_code_planner.VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named) [ran] [world c30dcdb9a4] (2026-12-03T12:58:38Z)
## Log
- 2026-12-03T04:52:26Z created
- 2026-12-03T04:53:04Z planning pass: wrote interpretation, approach from one model call
- 2026-12-03T04:53:19Z planning pass: scope plugin/tests/test_panic.py, plugin/tests/test_judgment.py, plugin/tests/test_code_worker.py, plugin/tests/test_code_planner.py
- 2026-12-03T04:53:26Z lane: ~/.claude/foreman.lanes/T-10305 on foreman/T-10305
- 2026-12-03T04:53:34Z focused
- 2026-12-03T04:53:34Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T04:54:03Z focused
- 2026-12-03T05:10:35Z scope: widened to plugin/lib/sampo/session.py, plugin/lib/sampo/serve.py (T-1821 pause --now stops its own session: the own-group guard in killsafe refused it, so the record and the stop never finished) and plugin/lib/fmguard.py (draft folder walk skips pytest's norecursedirs: node_modules, hidden, build, dist, venv; the 400-entry cap no longer counts a build folder)
- 2026-12-03T05:34:40Z blocked: 3 of 4 classes fixed in the lane (uncommitted): test_panic (session.stop own-group path for pause --now; 9/9), test_judgment SteerChecks (stale forged-row assertion now matches T-4845; 8/8), test_code_worker.Worker (guard draft-folder walk skips pytest norecursedirs; the test and the T-6668 guard tests pass). test_code_planner.VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named stays red: first bad commit a83b1df0b1 (T-6668, bisected); the parent guard passes it; the planner gets a 4th request its script doesn't cover, and the guard's verdict on the verify alone is clean. Folded into T-6668's next round by sampo.
- 2026-12-03T12:49:26Z lane removed: ~/.claude/foreman.lanes/T-10305 (branch foreman/T-10305 kept: not merged)
- 2026-12-03T12:49:29Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7363 [FIX M, done, 2 steps] Baseline red at 20c331568, already-true briefs: test_lane_brief.AlreadyTrue (8 tests) refused by 'its verify selects only tests that predat…
- T-8773 [FIX M, done, 5 steps] Trunk red: test_private_sink_inventory.PrivateSinkInventory,… — lesson: a rule that conflicts with a later rule's regression test: check th…
- T-6673 [FIX M, active, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts … — lesson: A flak…
- decision 2026-11-29: T-8229: PlanGate fills() expectation goes 2 to 1 (test only); the bisect culprit 5845db9c37 (T-8108) deliberately removed the retry for a missing fi…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
