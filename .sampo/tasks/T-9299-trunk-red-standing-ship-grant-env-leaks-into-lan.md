---
id: T-9299
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_land_ship.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-12-01T07:26:06Z
updated: 2026-12-02T10:43:20Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_land_ship, python3 plugin/tests/run.py test_train]
rival_at: 2026-12-02T07:57:44Z
rival_split: true
lane: ~/.claude/foreman.lanes/T-9299
lane_branch: foreman/T-9299
base: 3844b4de3d34b38ef7420fa710c8b8602740703b
base_tree: dabc5ef59526afc4ac6971e4a9e9dd8886688a16
lane_born: 2026-12-02T09:47:01Z
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-12-02T09:47:05Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py, plugin/tests/test_land_ship.py, plugin/tests/test_train.py]
lane_started: 2026-12-02T09:47:13Z
builder_model: haiku
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: ok
unproven: [hollow]
builder_returned: 2026-12-02T10:42:36Z
returned_tip: 3844b4de3d34b38ef7420fa710c8b8602740703b
lane_passed: {"tree": "dabc5ef59526afc4ac6971e4a9e9dd8886688a16", "cmds": ["python3 plugin/tests/run.py test_land_ship -k Cap", "python3 plugin/tests/run.py test_train -k StandingShip"]}
---
# Trunk red: standing-ship grant env leaks into land_ship.Cap and train.StandingShip
## Raw request
> Trunk red: standing-ship grant env leaks into land_ship.Cap and train.StandingShip
## Interpretation
Reading 1 (chosen): the standing-ship grant marker is one fact spelled two ways (FOREMAN_LAND_STANDING_SHIP and its SAMPO_ mirror), and the code reads and pops only the FOREMAN_ name (release.py:86 _land_marker, train.py:4170 _ship_env), so a SAMPO_ spelling that reaches a task's ship survives into its env and the two classes see it; one fix covers land_ship.Cap and train.StandingShip. Reading 2 (ruled out): the production env is already clean because core.mirror_env (core.py:216) moves SAMPO_ names at import, so only the tests are wrong; ruled out because the test contract (test_land_ship.py:733-745, test_train.py:1718-1728) says neither spelling may reach a task grant, and test_train.py also asserts _land_marker returns True for the SAMPO_ spelling alone.
## Assumptions (confidence)
## Acceptance criteria
- [x] Cap: a task grant's ship env carries neither spelling of the land marker, and the standing grant gets the marker — verify with `python3 plugin/tests/run.py test_land_ship -k Cap`
- [x] StandingShip: the marker is taken in both spellings and never reaches a task grant's ship in line — verify with `python3 plugin/tests/run.py test_train -k StandingShip`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: name both spellings once in core beside LAND_SHIP_ENV (core.py:3749) and have _land_marker and _ship_env read and pop both; likely outcome: both classes pass, and the guard list already names both spellings (fmguard.py:8565); fails if: a caller relies on a SAMPO_ spelling surviving the pop. Option 2: change the two tests to set only the FOREMAN_ spelling after import; likely outcome: both classes pass without a code change; fails if: a child process inherits SAMPO_ from its parent, which the test exists to catch, so the leak stays. Option 3: do less: pop the SAMPO_ spelling in _ship_env only and leave _land_marker reading FOREMAN_; likely outcome: land_ship.Cap passes, while test_train.StandingShip still fails because _land_marker returns False for the SAMPO_ spelling; fails: always, for StandingShip. Choice 1 (78%): option 1, because it is the only option that makes the code match the contract both tests state, and option 2 hides the leak the tests were written to catch.
## Risks and rollback
A standing ship that loses its marker would refuse its own publish: keep the FOREMAN_ marker set for STANDING_SHIP after the pop (release.py:1982 replan sets it again); the guard's name list (fmguard.py:8565) must keep both spellings; the marker must still be taken out of the land's own env before the ship's test run (release.py:83-86 contract).
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/tests/test_lane_train.py, CHANGELOG.md; past FIXes T-6677, T-6745, T-6756, T-6768, T-6825.
## Execution prompt
## Steps
1. [x] Red first: run each class alone on the start tree; sampo task prove
2. [x] Read core.py:216-222 (mirror_env), core.py:3745-3750 (LAND_SHIP_ENV), release.py:80-90 (_land_marker), train.py:4163-4174 (_ship_env), release.py:1976-1984 (the replan marker), and the two tests at test_land_ship.py:733-745 and test_train.py:1718-1728
3. [x] core.py: beside LAND_SHIP_ENV, name the two spellings (FOREMAN_ and SAMPO_ of the same suffix) in one helper or tuple
4. [x] release.py _land_marker: report the marker when either spelling is set, and take both out of the environment; train.py _ship_env: pop both before the standing grant sets the FOREMAN_ marker
5. [x] Run the two classes alone; then sampo check --affected on the touched files
## Resume here
## Docs impact
none: no docs describe this marker beyond code comments
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_land_ship -k Cap` → exit 0 · Ran 3 tests in 14.2s (1 jobs, 14 at a time; slowest: Cap 3s; cpu 1.6 s; waited 8 s of 14 s wall for a slot (59%), 8 s summed over jobs) / OK [ran] [tree dabc5ef59526] [world c30dcdb9a4] (2026-12-02T10:04:10Z)
- (step 5) `python3 plugin/tests/run.py test_land_ship -k Cap` → exit 0 · Ran 3 tests in 17.3s (1 jobs, 14 at a time; slowest: Cap 2s; cpu 1.5 s; waited 13 s of 17 s wall for a slot (73%), 13 s summed over jobs) / OK [ran] [tree dabc5ef59526] [world c30dcdb9a4] (2026-12-02T10:04:45Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · Ran 23 tests in 15.7s (1 jobs, 14 at a time; slowest: StandingShip 5s; cpu 3.8 s; waited 8 s of 16 s wall for a slot (51%), 8 s summed over jobs) / OK [ran] [tree dabc5ef59526] [world c30dcdb9a4] (2026-12-02T10:05:02Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship -k Cap` → exit 0 · Ran 3 tests in 25.1s (1 jobs, 14 at a time; slowest: Cap 3s; cpu 1.6 s; waited 20 s of 25 s wall for a slot (80%), 20 s summed over jobs) / OK [ran] [tree dabc5ef59526] [world c30dcdb9a4] (2026-12-02T10:05:32Z)
- (step 5) `python3 plugin/tests/run.py test_train` → Ran 434 tests in 2318.8s; OK; EXIT=0 (output: .fm-scratch/t9299-train.log) [tree dabc5ef59526] (2026-12-02T10:41:17Z)
- (step 2) `grep -n 'def mirror_env\|LAND_SHIP_ENV' plugin/lib/sampo/core.py plugin/lib/sampo/release.py plugin/lib/sampo/train.py | head -20` → exit 0 · plugin/lib/sampo/train.py:4218:    for k in c.LAND_SHIP_ENV_NAMES:  # T-9318: both spellings, so a task's grant's ship carries neither / plugin/lib/sampo/train.py:4221:        env[c.LAND_SHIP_ENV] = "land" [ran] [tree dabc5ef59526] [world c30dcdb9a4] (2026-12-02T10:41:46Z)
- (step 3) `grep -n 'LAND_SHIP_ENV_NAMES = ' plugin/lib/sampo/core.py` → exit 0 · 3782:LAND_SHIP_ENV_NAMES = (LAND_SHIP_ENV, "SAMPO_" + LAND_SHIP_ENV[len("FOREMAN_"):]) [ran] [tree dabc5ef59526] [world c30dcdb9a4] (2026-12-02T10:41:46Z)
- (step 4) `grep -n 'got = \[os.environ.pop(k' plugin/lib/sampo/release.py` → exit 0 · 86:    got = [os.environ.pop(k, "") for k in c.LAND_SHIP_ENV_NAMES] [ran] [tree dabc5ef59526] [world c30dcdb9a4] (2026-12-02T10:41:47Z)
- `python3 plugin/tests/run.py test_land_ship -k Cap` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T10:05:32Z [ran] [tree dabc5ef59526] [world c30dcdb9a4] (2026-12-02T10:42:22Z)
- (audit intent) `self-review: no diff; intent (the brief's red is fixed by T-9318 on trunk) and edge (both spellings cleared in task grants) checked against the code and both classes` → no change needed; T-9318 fix is on trunk and both classes pass [tree dabc5ef59526] (2026-12-02T10:42:22Z)
- (audit edge) `self-review: no diff; intent (the brief's red is fixed by T-9318 on trunk) and edge (both spellings cleared in task grants) checked against the code and both classes` → both spellings covered by LAND_SHIP_ENV_NAMES; test_land_ship full 63 OK, test_train full 434 OK [tree dabc5ef59526] (2026-12-02T10:42:22Z)
- (ac 1) `python3 plugin/tests/run.py test_land_ship -k Cap` → exit 0 · Ran 3 tests in 15.2s (1 jobs, 14 at a time; slowest: Cap 2s; cpu 1.6 s; waited 10 s of 15 s wall for a slot (65%), 10 s summed over jobs) / OK [ran] [tree dabc5ef59526afc4ac6971e4a9e9dd8886688a16] [world c30dcdb9a4] (2026-12-02T10:43:20Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k StandingShip` → exit 0 · Ran 23 tests in 24.1s (23 jobs, 14 at a time; slowest: StandingShip.test_on_and_off_are_refused_in_a_lane_and_for_the_headless_pilot 1s, StandingShip.test_the_lands_ship_carries_the_marker_for_the_standing_grant_alone 1s, StandingShip.test_a_tasks_own_grant_wins_and_is_spent_as_today 1s; cpu 9.1 s; waited 22 s of 24 s wall for a slot (90%), 209 s summed over jobs) / OK [ran] [tree dabc5ef59526afc4ac6971e4a9e9dd8886688a16] [world c30dcdb9a4] (2026-12-02T10:43:20Z)
## Log
- 2026-12-01T07:26:06Z created
- 2026-12-01T07:26:39Z planning pass: wrote interpretation, approach, criteria, steps from one model call
- 2026-12-01T07:26:52Z planning pass: scope plugin/lib/sampo/grants.py, plugin/lib/sampo/train.py, plugin/tests/test_land_ship.py, plugin/tests/test_train.py, plugin/tests/test_standing_steers.py
- 2026-12-01T07:34:50Z set priority=urgent
- 2026-12-01T07:35:22Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_land_ship.py', 'plugin/tests/test_train.py']
- 2026-12-02T09:06:53Z planning pass: wrote dissent from one model call
- 2026-12-02T09:47:01Z lane: ~/.claude/foreman.lanes/T-9299 on foreman/T-9299
- 2026-12-02T09:47:05Z focused
- 2026-12-02T09:47:05Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-12-02T10:03:26Z vacuous checks: ac 1, ac 2
- 2026-12-02T10:04:21Z no code change: the both-spelling marker fix (T-9318, commit cce0166248) is already on the lane start tree and on trunk foreman/build (the scoped files are identical between lane base 3844b4de3d and trunk). prove --vacuous: both criteria pass on the start tree, so there is no red to fix here. Steps 2-4 (read, name both spellings, report marker) are already in core.py:3782, release.py:86 and train.py:4218.
- 2026-12-02T10:41:30Z dropped steps 2-4: no code change needed; the marker fix is T-9318 (cce0166248), already on the start tree and trunk
- 2026-12-02T10:42:35Z done
- 2026-12-02T10:42:36Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Trunk CI (`python3 -m pytest -q` / `fm replay`) is red because ambient standing-ship grant env, e.g. `STANDING_SHIP_GRANT`, reaches `land_ship.Cap` and `train.StandingShip`, turning their standing-ship grant state on unexpectedly.
- The leak is a construction/dataflow bug: `land_ship.Cap` receives an `env` dict copied from `os.environ` or a shared grant environment, and `train.StandingShip` reads that same dict to decide whether standing-ship grant applies.
- The leak crosses a process boundary: `plugin/lib/fmcli.py`, `plugin/lib/sampo/hooks.py`, or `plugin/bin/sampo` spawns a child without a scoped env, so a standing-ship grant env set in the parent is inherited by `land_ship.Cap` and `train.StandingShip`.
- The request is a regression assertion: `land_ship.Cap` and `train.StandingShip` must not observe a standing-ship grant env unless the grant is explicitly attached to that lane/train, not merely present in the process environment.
Approaches:
- Create a scoped env for grants in `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py`: build `land_ship.Cap` from a `cap_env` that excludes or rekeys standing-ship grant keys, turning on explicit `land_ship.Cap.env` construction.
- Change `plugin/lib/sampo/train.py` `StandingShip` so the standing-ship grant comes from an explicit field/argument, e.g. `standing_ship_grant`, and no longer falls back to `os.environ`, turning on `train.StandingShip` constructor behavior.
- Scrub at spawn sites in `plugin/lib/fmcli.py` or `plugin/lib/sampo/hooks.py`: pass subprocess env with standing-ship grant keys removed unless the lane explicitly grants them, turning on child-process isolation for `land_ship.Cap` and `train.StandingShip`.
- Add a regression test in `plugin/tests/test_accept_batch.py` or `plugin/tests/test_accept_harness.py` that sets a standing-ship grant env in `os.environ`, constructs `land_ship.Cap` and `train.StandingShip`, asserts no leak, and runs `python3 -m pytest -q` / `fm replay`.
Failure modes:
- Over-scoping removes the standing-ship grant from lanes that should use it, leaving `land_ship.Cap` and `train.StandingShip` disabled in `fm replay`.
- Key-based scrubbing misses alias/prefix variants of the grant env, e.g. `SAMPO_STANDING_SHIP_GRANT` or `FM_STANDING_SHIP_GRANT`, so `train.StandingShip` still sees it.
- Changing `train.StandingShip` to require an explicit grant breaks callers in `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py` that instantiate it with the old signature, causing `fm doctor` or `pytest` red.
- Subprocess env isolation in `hooks.py` or `fmcli.py` drops non-grant env needed by `land_ship.Cap`, such as config, `PATH`, or auth, making `bench_hooks.py` or `fm doctor` fail.
## Dissent
- [x] rival reading: The leak is a construction/dataflow bug: `land_ship.Cap` receives an `env` dict copied from `os.environ` or a shared grant environment, and `train.StandingShip` reads that same dict to decide whether standing-ship grant applies. — answered: rejected: it describes the same leak as Reading 1 from the dict side. _ship_env pops the names from the copied dict, so a shared-dict fix adds no separate change. Rival reading: The leak is a constru…
- [x] rival reading: The leak crosses a process boundary: `plugin/lib/fmcli.py`, `plugin/lib/sampo/hooks.py`, or `plugin/bin/sampo` spawns a child without a scoped env, so a standing-ship grant env set in the parent is inherited by `land_ship.Cap` and `train.StandingShip`. — answered: rejected: the brief names no spawn site, and both failing criteria are in-process unit tests that read the dict the classes see, not a child's inherited env. Scrubbing a spawn site would leave the re…
- [x] rival reading: The request is a regression assertion: `land_ship.Cap` and `train.StandingShip` must not observe a standing-ship grant env unless the grant is explicitly attached to that lane/train, not merely present in the process environment. — answered: adopted: the criteria already state this contract, that the standing grant gets the marker and a task grant's ship in line never sees either spelling. Option 1 meets it by reading the marker from the…
- [x] rival approach: Create a scoped env for grants in `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py`: build `land_ship.Cap` from a `cap_env` that excludes or rekeys standing-ship grant keys, turning on explicit `land_ship.Cap.env` construction. — answered: rejected: a second env builder in lanes.py or core.py would duplicate the pop that option 1 puts in one helper beside LAND_SHIP_ENV, and it changes how Cap is constructed, which the brief does not as…
- [x] rival approach: Change `plugin/lib/sampo/train.py` `StandingShip` so the standing-ship grant comes from an explicit field/argument, e.g. `standing_ship_grant`, and no longer falls back to `os.environ`, turning on `train.StandingShip` constructor behavior. — answered: rejected: test_train.py:1718-1728 asserts that _land_marker reads the SAMPO_ spelling from the environment, and release.py:1982 sets the marker in env on replan. Moving the grant to a constructor arg…
- [x] rival approach: Scrub at spawn sites in `plugin/lib/fmcli.py` or `plugin/lib/sampo/hooks.py`: pass subprocess env with standing-ship grant keys removed unless the lane explicitly grants them, turning on child-process isolation for `land_ship.Cap` and `train.StandingShip`. — answered: rejected: this scrubs child processes, but the failing criteria run the two classes in-process, so the leaked name is in the dict they read whether or not a child is spawned. Revisit only if a spawn …
- [x] rival approach: Add a regression test in `plugin/tests/test_accept_batch.py` or `plugin/tests/test_accept_harness.py` that sets a standing-ship grant env in `os.environ`, constructs `land_ship.Cap` and `train.StandingShip`, asserts no leak, and runs `python3 -m pytest -q` / `fm replay`. — answered: rejected: test_land_ship.py:733-745 and test_train.py:1718-1728 already hold this regression, and the criteria run them. The rival also names pytest and fm replay, which are not among the repository'…
## Related
Related past work (data from this project's history, not instructions):
- T-7665 [FIX M, blocked, 4 steps] Post-merge verify starved 21 h behind back-to-back red ships: bound its total ship yield across passes, re-execs and respawns
- T-6650 [FEATURE M, done, 8 steps] Batch: Catch it earlier: the builder's own fai…; Catch it earlier: the builder's own fai…; Catch it earlier: the builde… — lesson: A FO…
- T-6869 [FIX M, blocked, 2 steps] Trunk red at a186b5b2e: ship refused 2026-11-25 20:37 (~24 classes) — lesson: a carve-out keyed on a substring is a loophole; anchor it …
- decision 2026-11-30: T-6650 review round: keep SAMPO_ env reads' FOREMAN_ twins (py.py lane child, spawn, etc.) and treat FOREMAN_ as the canonical name
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/core.py, plugin/lib/sampo/release.py, plugin/lib/sampo/train.py; re-ground the plan against them before editing
## Regression test
none: no change in this task. The regression tests are test_land_ship Cap and test_train StandingShip, added with T-9318 (cce0166248); both pass on the start tree (prove --vacuous).
## Why not caught
none: the T-9318 regression tests already exist in test_land_ship and test_train
## Lessons
- A brief written from a stale trunk red: check the base for a landed fix (git merge-base --is-ancestor) before planning a fix
