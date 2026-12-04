---
id: T-6709
type: FIX
tier: M
status: planned
priority: normal
scope: [.github/workflows/test.yml, plugin/tests/test_run_cache.py, plugin/tests/test_bench_tbench.py, plugin/tests/test_recover.py, plugin/tests/test_land_ship.py, plugin/tests/test_exam_think.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:37Z
updated: 2026-12-01T03:31:07Z
asked: derived
batch: [T-4027, T-4040, T-4103, T-4351, T-4395, T-4420, T-4428, T-4431]
plan_verify: [python3 -m pytest -q]
---
# Batch: FIX: CI on main is red at 37e756a (test…; FIX: CI on main is red at f30356f (test…; FIX: CI on main is red at e7…
## Raw request
> T-4027: FIX: CI on main is red at 37e756a (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/37e756a2a655ac2a660e2c8f4267ff7d61d97186
> CI-red: 37e756a2a655ac2a660e2c8f4267ff7d61d97186
> T-4040: FIX: CI on main is red at f30356f (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/f30356fd52add7282b9f6c63102a51eddde62635
> CI-red: f30356fd52add7282b9f6c63102a51eddde62635
> T-4103: FIX: CI on main is red at e72ecc7 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/e72ecc72776070a5f07916173bc9e0b8d501876b
> CI-red: e72ecc72776070a5f07916173bc9e0b8d501876b
> T-4351: FIX: CI on main is red at 21b6679 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/21b6679b3d034843936c7977078d02c5d7c78e1f
> CI-red: 21b6679b3d034843936c7977078d02c5d7c78e1f
> T-4395: FIX: CI on main is red at 7da5ed4 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/7da5ed45ac6bcacde8a058de4e6a850d28d4057a
> CI-red: 7da5ed45ac6bcacde8a058de4e6a850d28d4057a
> T-4420: FIX: CI on main is red at c6d0d74 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/c6d0d748dc485f7660f1b7803bdb5b37cabc9981
> CI-red: c6d0d748dc485f7660f1b7803bdb5b37cabc9981
> T-4428: FIX: CI on main is red at 674aa6c (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/674aa6c2dc02ceb0b25fc9a36b72dfd365882dc0
> CI-red: 674aa6c2dc02ceb0b25fc9a36b72dfd365882dc0
> T-4431: FIX: CI on main is red at c383936 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/c383936adbd31fe6536064086aff581874075af1
> CI-red: c383936adbd31fe6536064086aff581874075af1
## Interpretation
Reading 1: do T-4027, T-4040, T-4103, T-4351, T-4395, T-4420, T-4428, T-4431 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6709. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_run_cache Recorder passes on trunk — verify with `python3 plugin/tests/run.py test_run_cache -k Recorder`
- [ ] test_bench_tbench Tbench passes on trunk — verify with `python3 plugin/tests/run.py test_bench_tbench -k Tbench`
- [ ] test_recover Recover passes on trunk — verify with `python3 plugin/tests/run.py test_recover -k Recover`
- [ ] test_land_ship Times passes on trunk — verify with `python3 plugin/tests/run.py test_land_ship -k Times`
- [ ] test_land_ship Grant passes on trunk — verify with `python3 plugin/tests/run.py test_land_ship -k Grant`
- [ ] test_exam_think KeptArm passes on trunk — verify with `python3 plugin/tests/run.py test_exam_think -k KeptArm`
- [ ] test_judgment DoorPark passes on trunk — verify with `python3 plugin/tests/run.py test_judgment -k DoorPark`
- [ ] test_speed_promises Live passes on trunk — verify with `python3 plugin/tests/run.py test_speed_promises -k Live`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: reproduce each named class on trunk with `python3 plugin/tests/run.py MODULE -k CLASS`, then fix only the still-red ones in the module that owns the traceback, reusing the existing test class. Likely outcome: a few small fixes, most classes green on trunk. 2) Rewrite the land-ship and exam modules to remove the flaky paths. Fails if: it changes land behaviour the other tests depend on. 3) Do less: close the eight CI runs as stale. Fails if: a class is still red on trunk. Choice 1 (80%): one run per class decides each member, and the land paths stay as they are unless a class proves red.
## Risks and rollback
Recorder, Tbench and Recover account for most of the red runs, so one fix may clear several members at once. Land and exam classes run long and depend on the slot pool. Rollback: revert the batch's merge commit.
## Execution prompt
## Steps
1. [ ] Run each criterion's class once on trunk and record which are still red  <- CURRENT
2. [ ] For each still-red class, fix it test-first in the module that owns its traceback
3. [ ] Run the eight criterion commands again, one per call
4. [ ] Close the green-on-trunk classes as stale, each with its CI run id
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:37Z created
- 2026-11-27T04:31:58Z planning pass: scope .github/workflows/test.yml
- 2026-12-01T03:31:07Z set scope=['.github/workflows/test.yml', 'plugin/tests/test_run_cache.py', 'plugin/tests/test_bench_tbench.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_land_ship.py', 'plugin/tests/test_exam_think.py']
## Follow-ups captured
