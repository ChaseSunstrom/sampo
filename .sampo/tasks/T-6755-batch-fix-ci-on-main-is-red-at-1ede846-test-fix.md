---
id: T-6755
type: FIX
tier: M
status: planned
priority: normal
scope: [.github/workflows/test.yml, plugin/tests/test_land_ship.py, plugin/tests/test_recover.py, plugin/tests/test_exam_think.py, plugin/tests/test_code.py, plugin/tests/test_bench_tbench.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:00Z
updated: 2026-12-02T16:30:25Z
asked: derived
batch: [T-4508, T-4529, T-4568, T-4573, T-4589, T-4608, T-4610, T-4613]
plan_verify: [gh run list --branch main --limit 1 --json conclusion]
rival_at: 2026-12-02T11:15:35Z
rival_split: true
planned_by: run-plan
---
# Batch: FIX: CI on main is red at 1ede846 (test…; FIX: CI on main is red at f490842 (test…; FIX: CI on main is red at ba…
## Raw request
> T-4508: FIX: CI on main is red at 1ede846 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/1ede846fa92db1b55cb1625089513fca4da778e8
> CI-red: 1ede846fa92db1b55cb1625089513fca4da778e8
> T-4529: FIX: CI on main is red at f490842 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/f4908427ca8a8ca1fbdc755ffed29cf902f8d861
> CI-red: f4908427ca8a8ca1fbdc755ffed29cf902f8d861
> T-4568: FIX: CI on main is red at ba3fc63 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/ba3fc635a9081bec3b0e919cf2fc9230a5911a1a
> CI-red: ba3fc635a9081bec3b0e919cf2fc9230a5911a1a
> T-4573: FIX: CI on main is red at 5ec291b (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/5ec291b1810dcdd0a993e0d7d250e02328c37020
> CI-red: 5ec291b1810dcdd0a993e0d7d250e02328c37020
> T-4589: FIX: CI on main is red at 56c4689 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/56c4689af67cd11aaf725625e3b174183cbd11bd
> CI-red: 56c4689af67cd11aaf725625e3b174183cbd11bd
> T-4608: FIX: CI on main is red at 0a87622 (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/0a876226fa77bf71950dca77a3a967c811592a30
> CI-red: 0a876226fa77bf71950dca77a3a967c811592a30
> T-4610: FIX: CI on main is red at 55a9b3c (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/55a9b3cbb4a9ec68a48a9fa6905c631d878a9531
> CI-red: 55a9b3cbb4a9ec68a48a9fa6905c631d878a9531
> T-4613: FIX: CI on main is red at 4f0e7ef (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/4f0e7ef94288e680a5071b9d6662f7d9b17f609d
> CI-red: 4f0e7ef94288e680a5071b9d6662f7d9b17f609d
## Interpretation
Reading 1: do T-4508, T-4529, T-4568, T-4573, T-4589, T-4608, T-4610, T-4613 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6755. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_land_ship Times passes on trunk — verify with `python3 plugin/tests/run.py test_land_ship -k Times`
- [ ] test_recover Recover passes on trunk — verify with `python3 plugin/tests/run.py test_recover -k Recover`
- [ ] test_land_ship Grant passes on trunk — verify with `python3 plugin/tests/run.py test_land_ship -k Grant`
- [ ] test_exam_think KeptArm passes on trunk — verify with `python3 plugin/tests/run.py test_exam_think -k KeptArm`
- [ ] test_bench_tbench Tbench passes on trunk — verify with `python3 plugin/tests/run.py test_bench_tbench -k Tbench`
- [ ] test_long DoorFault passes on trunk — verify with `python3 plugin/tests/run.py test_long -k DoorFault`
- [ ] test_run_cache Recorder passes on trunk — verify with `python3 plugin/tests/run.py test_run_cache -k Recorder`
- [ ] test_judgment DoorPark passes on trunk — verify with `python3 plugin/tests/run.py test_judgment -k DoorPark`
- [ ] test_speed_promises Live passes on trunk — verify with `python3 plugin/tests/run.py test_speed_promises -k Live`
- [ ] test_code AskBeside passes on trunk — verify with `python3 plugin/tests/run.py test_code -k AskBeside`
- [ ] test_code Leases passes on trunk — verify with `python3 plugin/tests/run.py test_code -k Leases`
- [ ] test_code Review passes on trunk — verify with `python3 plugin/tests/run.py test_code -k Review`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: reproduce each red class on trunk with `python3 plugin/tests/run.py MODULE -k CLASS`, fix the still-red ones in their owning module, test-first, reusing the existing class. The eight-run classes (Times, Recover, Grant, KeptArm) likely share the cause in T-6750, so fix that once and re-run. The code classes (AskBeside, Leases, Review) are in test_code and get their own check. Likely outcome: one shared fix and three small code fixes. 2) Rewrite test_code to split its classes into their own modules. Fails if: the split breaks the shared fixtures. 3) Do less: fix the shared cause and the test_code classes only, and close the rest as stale. Fails if: the remaining classes stay red. Choice 1 (78%): the shared cause is the same as T-6750, so one fix serves both batches.
## Risks and rollback
Overlaps T-6750: the shared fix must land once, and both batches close on the same run. test_code covers the ask and lease paths; a wrong change there blocks every lane's ask. Rollback: revert the batch's merge commit.
## Execution prompt
## Steps
1. [ ] Reproduce the shared cause from T-6750 on trunk and fix it once, test-first  <- CURRENT
2. [ ] Run the test_code classes (AskBeside, Leases, Review) and fix each still-red one in plugin/tests/test_code.py's owning lib module
3. [ ] Run the twelve criterion commands again, one per call
4. [ ] Close the classes green on trunk as stale, each with its CI run id
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:00Z created
- 2026-11-27T04:32:14Z planning pass: scope .github/workflows/test.yml
- 2026-12-01T03:31:10Z set scope=['.github/workflows/test.yml', 'plugin/tests/test_land_ship.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_exam_think.py', 'plugin/tests/test_code.py', 'plugin/tests/test_bench_tbench.py']
- 2026-12-02T16:30:25Z planning pass: wrote dissent from one model call
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Eight separate tickets (T-4508 … T-4613) each flag a red "tests" CI run on main at a different commit. The likeliest meaning is a single underlying, still-present failure that persisted across those commits, so one fix at HEAD cf9abf89 turns CI green and closes all eight. The gate that matters is `…
- Each commit is its own distinct regression, introduced and possibly self-healed in between, so each ticket needs individual root-causing. Some may already be green at HEAD, so those tickets would be closed as stale rather than fixed.
- The failures are environmental or flaky rather than code defects: `plugin/tests/bench_hooks.py --runs 20` timing thresholds, `fm replay`, or the `mods/foreman-ui` `claude plugin test` step, which depend on runner state or network. The fix would be in the workflow or test harness, not in `plugin/lib…
- The tickets are sweep-generated duplicates (T-1810 session-start sweep) and the real ask is to dedupe and resolve them against current HEAD, with no code change if CI is already green.
Approaches:
- Pull the CI run logs for all eight SHAs, plus the latest run at cf9abf89, and group failures by test id and error signature. If one signature recurs, fix it once in the owning source (likely `plugin/lib/sampo/train.py`, the target of `test_accept_batch.py`, `test_accept_harness.py` and `test_accept…
- Reproduce locally by running `python3 -m pytest -q` and `python3 plugin/tests/run.py` at cf9abf89, then bisect between 1ede846 and HEAD only if the failure is real. Cross-check against the churn hotspots `plugin/lib/fmcli.py`, `plugin/lib/fmguard.py` and `plugin/lib/sampo/lanes.py`.
- Check whether the "tests" job is the pytest step or the aggregate gate list. Find the workflow definition (the working directory is not a git repo, so first obtain a checkout) and run each gate separately, so a red from `workflowlint.py` or `fm doctor` is not misattributed to pytest.
- Where a ticket's SHA is already green at HEAD, close it with a note naming the run that shows green rather than making a speculative change.
Failure modes:
- The working directory `/run/user/1000/fm-second-rival-6xtuhvn0` is not a git repo and has no checkout, so there is no way to see the commits or the CI logs. Guessing a fix from the project map alone would be a fabricated diagnosis.
- Treating the eight tickets as one bug when they are different failures, so the fix turns one SHA green and the others stay red. Conversely, "fixing" a flaky `bench_hooks.py` timing or `fm replay` step by loosening a threshold hides a real regression.
- Local pass is not CI pass. Local runs may differ in Python version, the native `plugin/native/crates/sampo-fast` build, or missing fixtures under `plugin/tests/fixtures/`, so a green local `pytest` can coexist with a red CI "tests" job.
- Pushing a fix to main or commenting on or closing tickets are outward-facing actions. Doing them without confirmation, or closing tickets whose SHAs were never verified green, breaks the instruction to confirm first and misreports state.
## Dissent
- [x] rival reading: Eight separate tickets (T-4508 … T-4613) each flag a red "tests" CI run on main at a different commit. The likeliest meaning is a single underlying, still-present failure that persisted across those commits, so one fix at HEAD cf9abf89 turns CI green and closes all eight. The gate that matters is `… — answered: adopted: the first hypothesis is one shared underlying failure. Reproduce at HEAD and group the failures by test id and error signature. If one signature recurs, fix it once.
- [x] rival reading: Each commit is its own distinct regression, introduced and possibly self-healed in between, so each ticket needs individual root-causing. Some may already be green at HEAD, so those tickets would be closed as stale rather than fixed. — answered: rejected: per-commit root-causing is not the starting point. Only signatures that still fail at HEAD get a root cause, and the rest are closed as stale.
- [x] rival reading: The failures are environmental or flaky rather than code defects: `plugin/tests/bench_hooks.py --runs 20` timing thresholds, `fm replay`, or the `mods/foreman-ui` `claude plugin test` step, which depend on runner state or network. The fix would be in the workflow or test harness, not in `plugin/lib… — answered: adopted: as a check: the bench timing thresholds and the foreman-ui step may be flaky. A harness fix is made only if the HEAD failure is shown to be timing or environment.
- [x] rival reading: The tickets are sweep-generated duplicates (T-1810 session-start sweep) and the real ask is to dedupe and resolve them against current HEAD, with no code change if CI is already green. — answered: rejected: as the only answer: the criteria require each named class to pass on trunk, so closing duplicates without a green run does not meet them.
- [x] rival approach: Pull the CI run logs for all eight SHAs, plus the latest run at cf9abf89, and group failures by test id and error signature. If one signature recurs, fix it once in the owning source (likely `plugin/lib/sampo/train.py`, the target of `test_accept_batch.py`, `test_accept_harness.py` and `test_accept… — answered: adopted: pull the CI run logs for all eight SHAs and group the failures by signature, as the first step.
- [x] rival approach: Reproduce locally by running `python3 -m pytest -q` and `python3 plugin/tests/run.py` at cf9abf89, then bisect between 1ede846 and HEAD only if the failure is real. Cross-check against the churn hotspots `plugin/lib/fmcli.py`, `plugin/lib/fmguard.py` and `plugin/lib/sampo/lanes.py`. — answered: adopted: reproduce at HEAD with python3 plugin/tests/run.py per module and class. The runner in the criteria is the repo's own, not pytest.
- [x] rival approach: Check whether the "tests" job is the pytest step or the aggregate gate list. Find the workflow definition (the working directory is not a git repo, so first obtain a checkout) and run each gate separately, so a red from `workflowlint.py` or `fm doctor` is not misattributed to pytest. — answered: adopted: split the aggregate gate list, so a red from workflowlint or fm doctor is not attributed to the pytest step.
- [x] rival approach: Where a ticket's SHA is already green at HEAD, close it with a note naming the run that shows green rather than making a speculative change. — answered: adopted: a SHA that is already green at HEAD is closed as stale, naming the run that shows green, with no speculative change.
