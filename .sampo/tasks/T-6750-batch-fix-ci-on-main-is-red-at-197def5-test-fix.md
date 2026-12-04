---
id: T-6750
type: FIX
tier: M
status: planned
priority: normal
scope: [.github/workflows/test.yml, plugin/tests/test_bench_tbench.py, plugin/tests/test_land_ship.py, plugin/tests/test_recover.py, plugin/tests/test_run_cache.py, plugin/tests/test_exam_think.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:58Z
updated: 2026-12-01T03:31:09Z
asked: derived
batch: [T-4433, T-4441, T-4461, T-4465, T-4472, T-4482, T-4494, T-4498]
plan_verify: [python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/test.yml'))", python3 -m pytest -q]
---
# Batch: FIX: CI on main is red at 197def5 (test…; FIX: CI on main is red at 520fdfb (test…; FIX: CI on main is red at 22…
## Raw request
> T-4433: FIX: CI on main is red at 197def5 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/197def5500ffbc7b2e3dee3800ff831a92a9f60d
> CI-red: 197def5500ffbc7b2e3dee3800ff831a92a9f60d
> T-4441: FIX: CI on main is red at 520fdfb (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/520fdfbfe75501410c0479387a3995013453abf9
> CI-red: 520fdfbfe75501410c0479387a3995013453abf9
> T-4461: FIX: CI on main is red at 2211c8a (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/2211c8a1f2313b5fc6ea8d97c50c4adbf02504f2
> CI-red: 2211c8a1f2313b5fc6ea8d97c50c4adbf02504f2
> T-4465: FIX: CI on main is red at 638a22c (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/638a22ccfd08c78c9735018d7896d4cefab90b0f
> CI-red: 638a22ccfd08c78c9735018d7896d4cefab90b0f
> T-4472: FIX: CI on main is red at fe97bdc (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/fe97bdcf77aab117fef4822adcdd44229106878c
> CI-red: fe97bdcf77aab117fef4822adcdd44229106878c
> T-4482: FIX: CI on main is red at 34d7fea (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/34d7fea4177e3ccd82391228d4f9f22c527f6128
> CI-red: 34d7fea4177e3ccd82391228d4f9f22c527f6128
> T-4494: FIX: CI on main is red at 10f5c6a (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/10f5c6ae3a36e82e19405800c45be75e2d9699cf
> CI-red: 10f5c6ae3a36e82e19405800c45be75e2d9699cf
> T-4498: FIX: CI on main is red at 2eb04eb (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/2eb04ebb02bd9bd1c80bc65e4dcaffc08808a924
> CI-red: 2eb04ebb02bd9bd1c80bc65e4dcaffc08808a924
## Interpretation
Reading 1: do T-4433, T-4441, T-4461, T-4465, T-4472, T-4482, T-4494, T-4498 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6750. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_bench_tbench Tbench passes on trunk — verify with `python3 plugin/tests/run.py test_bench_tbench -k Tbench`
- [ ] test_land_ship Times passes on trunk — verify with `python3 plugin/tests/run.py test_land_ship -k Times`
- [ ] test_recover Recover passes on trunk — verify with `python3 plugin/tests/run.py test_recover -k Recover`
- [ ] test_run_cache Recorder passes on trunk — verify with `python3 plugin/tests/run.py test_run_cache -k Recorder`
- [ ] test_land_ship Grant passes on trunk — verify with `python3 plugin/tests/run.py test_land_ship -k Grant`
- [ ] test_exam_think KeptArm passes on trunk — verify with `python3 plugin/tests/run.py test_exam_think -k KeptArm`
- [ ] test_judgment DoorPark passes on trunk — verify with `python3 plugin/tests/run.py test_judgment -k DoorPark`
- [ ] test_long DoorFault passes on trunk — verify with `python3 plugin/tests/run.py test_long -k DoorFault`
- [ ] test_speed_promises Live passes on trunk — verify with `python3 plugin/tests/run.py test_speed_promises -k Live`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: reproduce each red class on trunk with `python3 plugin/tests/run.py MODULE -k CLASS`, then fix the still-red ones in the module that owns the traceback, reusing the existing test class. The classes with 8 red runs (Tbench, Times, Recover, Recorder, Grant, KeptArm, DoorPark) probably share one cause, so reproduce one and check the rest. Likely outcome: one or two shared fixes. 2) Rewrite the slow suites (test_long, test_land_ship) to run less. Fails if: it drops coverage the gates rely on. 3) Do less: close the batch as stale on newer green runs. Fails if: the shared cause is still on trunk. Choice 1 (80%): one reproduction of the shared cause decides most members at once.
## Risks and rollback
Most members share a cause, so one fix can clear many members, and a wrong guess leaves all of them red. Long classes (test_long DoorFault, land_ship) must run alone. Rollback: revert the batch's merge commit.
## Execution prompt
## Steps
1. [ ] Reproduce one red class from the batch on trunk and read its traceback  <- CURRENT
2. [ ] Fix the shared cause in its owning module, test-first, then run the other still-red classes
3. [ ] Run the nine criterion commands again, one per call
4. [ ] Close the classes green on trunk as stale, each with its CI run id
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:58Z created
- 2026-11-27T04:53:24Z planning pass: scope .github/workflows/test.yml
- 2026-12-01T03:31:09Z set scope=['.github/workflows/test.yml', 'plugin/tests/test_bench_tbench.py', 'plugin/tests/test_land_ship.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_run_cache.py', 'plugin/tests/test_exam_think.py']
## Follow-ups captured
