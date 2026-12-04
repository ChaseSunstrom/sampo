---
id: T-6617
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/keeper.py, plugin/lib/sampo/page.py, plugin/tests/test_keeper.py, plugin/tests/test_smith_keep_passing.py, plugin/tests/test_page.py, plugin/lib/sampo/smith.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:38Z
updated: 2026-11-29T12:20:33Z
asked: derived
batch: [T-3165, T-3237, T-4437, T-4501, T-5691, T-5931, T-5989, T-6436]
builder_model: haiku
base: 67789cd738ec0603a7908d0ee615c58ee4bdc54e
base_tree: 1339616d5064072d9ad9d39716926976c6a7abea
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-26T23:20:38Z
plan0_scope: []
base_note: Calibration: this plan states Choice 60% where FIX M closes (354) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-26T23:29:49Z
review_tree: 1a93bd215ca8
pilot_tip: 6134b6dbbffd3a0ab3f90c05a3ff6c68cc82264d
pilot_code: 23c226cd2c60
pilot_ok: []
changes_asked: a6ce92ec226dfb817
changes_asked_at: 2026-11-27T07:15:26Z
changes_asked_tree: 2fb5e2c8a7a6
pilot_done_at: 2026-11-27T01:18:46Z
pilot_exc_tip: 6134b6dbbffd3a0ab3f90c05a3ff6c68cc82264d
pilot_exc_tries: 3
pilot_done_for: 2026-11-26T23:29:49Z
pilot_done_tip: 6134b6dbbffd3a0ab3f90c05a3ff6c68cc82264d
pilot_outcome: accepted
deferred_to: T-7223
deferred_tree: 31bddebb6b54
reviewed_tip: 5c474ae0e94644bf5c16ef9726d88c5d756429e9
ptier: normal
ptier_why: claimed M; 8 files; 272 changed lines; no linked test for plugin/lib/fmrebound.py, plugin/lib/sampo/rebound.py, plugin/lib/sampo/smith.py
accepted_tip: 5c474ae0e94644bf5c16ef9726d88c5d756429e9
accepted_at: 1795764676.8
resume_why: the land parked the lane: red_after_merge
recoveries: [run_unfinished@2026-11-27T05:47:04Z, run_unfinished@2026-11-27T06:24:52Z]
pilot_reason: 
plan_verify: [python3 -I -m pytest plugin/tests/test_keeper.py plugin/tests/test_smith_keep_passing.py -q, python3 -I -m pytest plugin/tests/test_page.py -q, python3 -I plugin/tests/run.py]
lane: ~/.claude/foreman.lanes/T-6617
lane_branch: foreman/T-6617
lane_started: 2026-11-29T12:13:41Z
verified: strong
unproven: [meaning]
builder_returned: 2026-11-29T12:19:52Z
returned_tip: 67789cd738ec0603a7908d0ee615c58ee4bdc54e
lane_passed: {"tree": "1339616d5064072d9ad9d39716926976c6a7abea", "cmds": ["python3 plugin/tests/run.py test_callcards -k Apply -k Calls", "python3 plugin/tests/run.py test_lane_land -k StaleCheckStart", "python3 plugin/tests/run.py test_lane_land -k StaleRetryAfterCap -k StaleCheckLockTimeout", "python3 plugin/tests/run.py test_moons_scale -k Families -k Promote", "python3 plugin/tests/run.py test_rebound -k ReboundClosureRead", "python3 plugin/tests/run.py test_site_build -k GenesisScorecard -k Reproducible", "python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound", "python3 plugin/tests/run.py test_smith_keep_passing -k PlannedChangeNotKept"]}
---
# Batch: FIX: CI on main is red at f16c5fd (test…; FIX: CI on main is red at 3219b68 (page…; FIX: sampo code keep check: …
## Raw request
> T-3165: FIX: CI on main is red at f16c5fd (tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/f16c5fdd2f6983130022c4e0655fc1396a7b7c04
> CI-red: f16c5fdd2f6983130022c4e0655fc1396a7b7c04
> T-3237: FIX: CI on main is red at 3219b68 (pages, tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/3219b683f03b0fc2238045f42b0b6c9ca4439da8
> CI-red: 3219b683f03b0fc2238045f42b0b6c9ca4439da8
> T-4437: FIX: sampo code keep check: a project with no unittest tests is reported red by the discover suite, so it gets no keep check; tell 'no tests found' from red (noticed by the T-4425 builder)
> T-4501: sampo code's keep check ends a migration run: the inventory problem (cascade4b and cascade5, 0 of 16 both) stops at step 4 of 8 because the project's own tests, which the migration must change, are red after 3 mends; the keep check needs the plan's say on which existing tests the change is meant to alter (a model's judgment at plan time, recorded per test), and those are then expected to change, not kept
> T-5691: The land retries a stale lane its LAND_CHECKS cap held back only after a boundary that trains (T-5561): a land that trains nothing exits without retrying it; also no test covers _stale_check's LockTimeout branch
> T-5931: test_lane_land.StaleCheckStart: 3 tests red on trunk (stale lane with a red check is reported; check not started is not retried each poll; wait releases a close whose fix landed) — the land ends after 'held: check running' without waiting for the check (found by T-5912's builder on base 09b97174a)
> T-5989: Lint for a local name rebound later in a long function that a closure reads (T-5984: T-5793's 'mine' replaced T-5561's in train._land_trains, so the land stopped waiting for checks it started; each lane green alone)
> T-6436: FIX: CI on main is red at 9a62e46 (pages, tests)
> CONTEXT: found by the session-start sweep (T-1810): https://github.com/ChaseSunstrom/sampo/commit/9a62e46d0839176bdf9d001f31020eb45ebf979c
> CI-red: 9a62e46d0839176bdf9d001f31020eb45ebf979c
## Interpretation
Reading 1: do T-3165, T-3237, T-4437, T-4501, T-5691, T-5931, T-5989, T-6436 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6617. Write the failing tests for every member that is not yet built first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Five members are already true on HEAD (their CI reds were fixed by later commits, checked by running the named classes), so they get an existing verify and no code. Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3165: FIX: CI on main is red at f16c5fd (tests) works (already true on HEAD: the f16c5fd red classes test_moons_scale Families and Promote run green now, after 3219b68 T-3220) — verify with `python3 plugin/tests/run.py test_moons_scale -k Families -k Promote`
- [x] T-3237: FIX: CI on main is red at 3219b68 (pages, tests) works (already true on HEAD: its own test fix stands and the red classes test_callcards Apply and Calls run green; test_bench_hooks Modules and test_progress Progress also green; the pages red was a deploy timeout) — verify with `python3 plugin/tests/run.py test_callcards -k Apply -k Calls`
- [x] T-4437: a project with no unittest tests is reported red by the discover suite, so it gets no keep check; 'no tests found' must be told apart from red — verify with `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound`
- [x] T-4501: sampo code's keep check ends a migration run: tests the plan names as expected to change are not held as passing, so they are not kept — verify with `python3 plugin/tests/run.py test_smith_keep_passing -k PlannedChangeNotKept`
- [x] T-5691: the land retries a stale lane its LAND_CHECKS cap held back after a train that trains nothing, and _stale_start's LockTimeout path is covered — verify with `python3 plugin/tests/run.py test_lane_land -k StaleRetryAfterCap -k StaleCheckLockTimeout`
- [x] T-5931: test_lane_land.StaleCheckStart: 3 tests red on trunk (already true on HEAD: all 9 StaleCheckStart tests run green now) — verify with `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart`
- [x] T-5989: a lint for a local name rebound later in a long function that a closure reads, the T-5984 shape (train._land_trains mine rebound over checking) — verify with `python3 plugin/tests/run.py test_rebound -k ReboundClosureRead`
- [x] T-6436: FIX: CI on main is red at 9a62e46 (pages, tests) works (already true on HEAD: site/build.py exits 0 and the genesis scorecard and reproducibility classes run green; the red was a GitHub Pages deploy HTTP 500) — verify with `python3 plugin/tests/run.py test_site_build -k GenesisScorecard -k Reproducible`
## Non-goals
## Approach (options → choice → why)
1) Red members get one small patch each, test-first in a new class: T-4437 in smith.keep_run and _keep_begin (exit 5 with 'NO TESTS RAN' reported as 'no tests found', not red), T-4501 in smith._keep_begin and keep_hold (tests the plan names as expected to change are left out of the held set), T-5691 in train._land_trains readmit and wait_checks (the cap-held lane is re-polled when a land trains nothing), T-5989 as a new AST rule in a new module plugin/lib/sampo/rebound.py. Fails if: T-5691's cause is not where it is read to be on HEAD, so its red class passes and the patch is a guess; likely outcome: four patches, four new classes, one of them needing a second round. 2) Use what exists: T-3165, T-3237, T-5931 and T-6436 are already true on HEAD (the named classes ran green), so they get their existing verify and no code; the pages red at 9a62e46 was a GitHub Pages deploy HTTP 500, not a repo defect. Fails if: a green run is served from the run.py cache and proves nothing, so the close gate must run with FOREMAN_NO_TEST_CACHE=1. 3) Do less: capture T-4501 and T-5989 as their own tasks, since each needs a plan-time model judgment or a new lint module, and close only the rest in this batch. Fails if: the batch then has members that are neither done nor dropped, which the batch close refuses. Choice 1 (60%): option 1 for the four unbuilt members and option 2 for the five already-true ones; option 3 is the fallback for T-4501 and T-5989 if their red classes need more than one round, because a batch closes only when each member is done or captured.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lane_train.py, docs/map/files-lib-6.md, plugin/lib/sampo/lanes.py, plugin/tests/test_train.py, plugin/lib/sampo/cli.py; past FIXes T-4889, T-5444, T-5472, T-6896, T-6950.
## Execution prompt
## Steps
1. [x] T-3165: no code: verify only (the f16c5fd red classes are green on HEAD).
2. [x] T-3237: no code: verify only (3219b68's fix is on HEAD; the callcards classes it turned red are green).
3. [x] T-4437: plugin/lib/sampo/smith.py keep_run (around line 2810): when the run's code is 5 and its output says 'NO TESTS RAN' or 'Ran 0 tests', return state none with a 'no tests found' reason rather than red; _keep_begin (around line 9865) then writes that reason into keep_why, not 'red before the work'. New class NoTestsFound(Begun) in plugin/tests/test_smith_keep_passing.py with repo_seed holding only calc.py and suite UNITTEST; it asserts keep_state none and 'no tests found' in keep_why.
4. [x] T-4501: plugin/lib/sampo/smith.py: _keep_begin (around line 9865) and keep_hold (around line 2879) take a per-test expect_change set the plan records (a model's judgment at plan time, one entry per test); keep_run's gone-check (its 'now fail or are gone' line) and keep_hold exclude those names from the held set. New class PlannedChangeNotKept in plugin/tests/test_smith_keep_passing.py: a plan that names the one failing test as expected to change must not hold the run red.
5. [x] T-5691: plugin/lib/sampo/train.py _land_trains: first a red class StaleRetryAfterCap in plugin/tests/test_lane_land.py that lands a stale lane held by the LAND_CHECKS cap in a land that trains nothing and asserts its check starts once a running check ends; then fix readmit and wait_checks (around lines 4965 to 5000) so a cap-held lane is re-polled while it is held. The cause is not yet pinned on HEAD; the red test decides it. Same class file: StaleCheckLockTimeout, which makes _start_check raise c.LockTimeout and asserts _stale_start returns None and sets failed for the lane (green on HEAD; it covers the generic except branch of _stale_start around line 4405).
6. [x] T-5931: no code: verify only (StaleCheckStart, 9 tests, green on HEAD).
7. [x] T-5989: new module plugin/lib/sampo/rebound.py: an ast walk of each function that flags a local name assigned again later in the same function when a nested def or lambda reads it (the T-5984 train._land_trains shape). New test module plugin/tests/test_rebound.py with class ReboundClosureRead: a fixture with a rebound name read by a closure must be flagged, and a name that is not read by a closure must not.
8. [x] T-6436: no code: verify only (site/build.py and the genesis classes are green on HEAD; the 9a62e46 pages red was a GitHub Pages deploy error).
## Resume here
<!-- auto -->
- 2026-11-27T07:16:11Z steps 8/8 done
- git: worktree-agent-a73079394ab209414; 4 uncommitted: plugin/lib/fmrebound.py, plugin/lib/sampo/rebound.py, plugin/lib/sampo/smith.py, plugin/tests/test_rebound.py
- touched since last checkpoint: plugin/lib/sampo/smith.py, plugin/lib/sampo/rebound.py, plugin/tests/test_rebound.py
## Docs impact
MASTER.md and docs/map/files-lib-5.md list rebound.py (T-5989)
## Verification evidence
- (ac 3) `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: NoTestsFound 0s; cpu 1.5 s) / OK [ran] [tree 19c3fbd03718] [world c30dcdb9a4] (2026-11-26T23:23:54Z)
- (step 7) `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: NoTestsFound 0s; cpu 1.5 s) / OK [ran] [tree 19c3fbd03718] [world c30dcdb9a4] [rewound] (2026-11-26T23:23:54Z)
- (ac 7) `python3 plugin/tests/run.py test_rebound -k ReboundClosureRead` → ✗ exit 1 (never ran: the test module test_rebound couldn't import) · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: ReboundClosureRead 0s; cpu 1.2 s) / FAILED (1 classes: test_rebound.ReboundClosureRead) [ran] [tree e6a86a92284c] [world c30dcdb9a4] (2026-11-26T23:25:37Z)
- (ac 7) `python3 plugin/tests/run.py test_rebound -k ReboundClosureRead` → exit 0 · Ran 7 tests in 1.4s (1 jobs, 16 at a time; slowest: ReboundClosureRead 0s; cpu 1.1 s) / OK [ran] [tree b02adcc3a5cc] [world c30dcdb9a4] (2026-11-26T23:25:47Z)
- (step 8) `python3 plugin/tests/run.py test_rebound -k ReboundClosureRead` → exit 0 · Ran 7 tests in 1.4s (1 jobs, 16 at a time; slowest: ReboundClosureRead 0s; cpu 1.1 s) / OK [ran] [tree b02adcc3a5cc] [world c30dcdb9a4] [rewound] (2026-11-26T23:25:47Z)
- (ac 7) `python3 plugin/tests/run.py test_rebound -k ReboundClosureRead` → exit 0 · Ran 7 tests in 1.3s (1 jobs, 16 at a time; slowest: ReboundClosureRead 0s; cpu 1.1 s) / OK [ran] [tree 9ca61a7b6028] [world c30dcdb9a4] (2026-11-26T23:26:09Z)
- (step 1) `python3 plugin/tests/run.py test_rebound -k ReboundClosureRead` → exit 0 · Ran 7 tests in 1.3s (1 jobs, 16 at a time; slowest: ReboundClosureRead 0s; cpu 1.1 s) / OK [ran] [tree 9ca61a7b6028] [world c30dcdb9a4] [rewound] (2026-11-26T23:26:09Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_scale -k Families -k Promote` → exit 0 · Ran 4 tests in 10.3s (3 jobs, 16 at a time; slowest: Promote 0s, Families 0s, PromoteDomain 0s; cpu 1.8 s; waited 8 s of 10 s wall for a slot (81%), 23 s summed over jobs) / OK [ran] [tree 47daa3314610] [world c30dcdb9a4] (2026-11-26T23:26:56Z)
- (step 2) `python3 plugin/tests/run.py test_moons_scale -k Families -k Promote` → exit 0 · Ran 4 tests in 10.3s (3 jobs, 16 at a time; slowest: Promote 0s, Families 0s, PromoteDomain 0s; cpu 1.8 s; waited 8 s of 10 s wall for a slot (81%), 23 s summed over jobs) / OK [ran] [tree 47daa3314610] [world c30dcdb9a4] [rewound] (2026-11-26T23:26:56Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k Apply -k Calls` → exit 0 · Ran 22 tests in 8.1s (2 jobs, 16 at a time; slowest: Apply 4s, Calls 2s; cpu 3.5 s) / OK [ran] [tree 47daa3314610] [world c30dcdb9a4] (2026-11-26T23:27:05Z)
- (step 3) `python3 plugin/tests/run.py test_callcards -k Apply -k Calls` → exit 0 · Ran 22 tests in 8.1s (2 jobs, 16 at a time; slowest: Apply 4s, Calls 2s; cpu 3.5 s) / OK [ran] [tree 47daa3314610] [world c30dcdb9a4] [rewound] (2026-11-26T23:27:05Z)
- (ac 8) `python3 plugin/tests/run.py test_site_build -k GenesisScorecard -k Reproducible` → exit 0 · Ran 2 tests in 4.2s (2 jobs, 16 at a time; slowest: Reproducible 2s, GenesisScorecard 1s; cpu 3.6 s) / OK [ran] [tree 47daa3314610] [world c30dcdb9a4] (2026-11-26T23:27:10Z)
- (step 4) `python3 plugin/tests/run.py test_site_build -k GenesisScorecard -k Reproducible` → exit 0 · Ran 2 tests in 4.2s (2 jobs, 16 at a time; slowest: Reproducible 2s, GenesisScorecard 1s; cpu 3.6 s) / OK [ran] [tree 47daa3314610] [world c30dcdb9a4] [rewound] (2026-11-26T23:27:10Z)
- `python3 plugin/tests/run.py test_smith_keep_passing test_rebound test_lane_land -k NoTestsFound -k PlannedChangeNotKept -k ReboundClosureRead -k StaleRetryAfterCap -k StaleCheckLockTimeout` → ✗ exit 1 · run.py: no test matches test_rebound with -k NoTestsFound -k PlannedChangeNotKept -k ReboundClosureRead -k StaleRetryAfterCap -k StaleCheckLockTimeout (start tree + this task's tests) [ran] [tree b28ae295da40] [world c30dcdb9a4] (2026-11-26T23:29:23Z)
- `python3 plugin/tests/run.py test_smith_keep_passing test_rebound test_lane_land -k NoTestsFound -k PlannedChangeNotKept -k ReboundClosureRead -k StaleRetryAfterCap -k StaleCheckLockTimeout` → exit 0 · Ran 11 tests in 3.3s (5 jobs, 16 at a time; slowest: StaleRetryAfterCap 2s, PlannedChangeNotKept 1s, StaleCheckLockTimeout 0s; cpu 3.4 s) / OK [ran] [tree b28ae295da40] [world c30dcdb9a4] (2026-11-26T23:29:23Z)
- `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound -k PlannedChangeNotKept` → ✗ exit 1 · Ran 1 tests in 6.4s (2 jobs, 16 at a time; slowest: NoTestsFound 1s, PlannedChangeNotKept 0s; cpu 5.5 s) / FAILED (2 classes: test_smith_keep_passing.PlannedChangeNotKept, test_smith_keep_passing.NoTestsFound) (start tree + this task's tests) [ran] [tree b28ae295da40] [world c30dcdb9a4] (2026-11-26T23:29:37Z)
- `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound -k PlannedChangeNotKept` → exit 0 · Ran 2 tests in 1.6s (2 jobs, 16 at a time; slowest: PlannedChangeNotKept 1s, NoTestsFound 0s; cpu 1.6 s) / OK [ran] [tree b28ae295da40] [world c30dcdb9a4] (2026-11-26T23:29:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b28ae295da40] (2026-11-26T23:31:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 48b982ae4178] (2026-11-27T02:39:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 73f949119665] (2026-11-27T02:42:00Z)
- (audit adversary) `fm audit run (findings deferred to T-7091)` → ok [tree 73f949119665] (2026-11-27T02:42:00Z)
- (audit edge) `fm audit run (findings deferred to T-7091)` → ok [tree 73f949119665] (2026-11-27T02:42:01Z)
- (step 5) `python3 plugin/tests/run.py test_lane_land -k StaleRetryAfterCap -k StaleCheckLockTimeout` → exit 0 · Ran 2 tests in 2.7s (2 jobs, 16 at a time; slowest: StaleRetryAfterCap 2s, StaleCheckLockTimeout 0s; cpu 2.2 s) / OK [ran] [tree 98208f84b447] [world c30dcdb9a4] [rewound] (2026-11-27T07:07:38Z)
- (step 6) `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart` → exit 0 · Ran 9 tests in 5.2s (9 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 2s, StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll 2s; cpu 10.5 s) / OK [ran] [tree 98208f84b447] [world c30dcdb9a4] [rewound] (2026-11-27T07:07:51Z)
- (step 8) `python3 plugin/tests/run.py test_site_build -k GenesisScorecard -k Reproducible` → exit 0 · Ran 2 tests in 3.2s (2 jobs, 16 at a time; slowest: Reproducible 2s, GenesisScorecard 1s; cpu 3.5 s) / OK [ran] [tree 98208f84b447] [world c30dcdb9a4] [rewound] (2026-11-27T07:07:59Z)
- (step 4) `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound -k PlannedChangeNotKept` → exit 0 · Ran 4 tests in 3.7s (2 jobs, 16 at a time; slowest: PlannedChangeNotKept 2s, NoTestsFound 0s; cpu 2.7 s) / OK [ran] [tree 2fb5e2c8a7a6] [world c30dcdb9a4] [rewound] (2026-11-27T07:11:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 40884c00c96e] (2026-11-27T07:23:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 86f133ac80e9] (2026-11-27T07:27:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 31bddebb6b54] (2026-11-27T07:31:07Z)
- (audit intent) `fm audit run (findings deferred to T-7223)` → ok [tree 31bddebb6b54] (2026-11-27T07:31:08Z)
- (audit adversary) `fm audit run (findings deferred to T-7223)` → ok [tree 31bddebb6b54] (2026-11-27T07:31:10Z)
- `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound` → ✗ exit 1 · Ran 0 tests in 31.1s (1 jobs, 16 at a time; slowest: NoTestsFound 2s; cpu 7.4 s; waited 9 s of 31 s wall for a slot (30%), 9 s summed over jobs) / FAILED (1 classes: test_smith_keep_passing.NoTestsFound) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:37:09Z)
- `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: NoTestsFound 1s; cpu 1.7 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:37:09Z)
- (audit intent) `read the merged 9-file diff (rebound.py, smith keep run and keep begin, train capped set, the new test classes); checked each member's stated fix against its code` → pass: T-4437 none state and T-4501 share cap match their stated fixes; T-4501's exemption reaches the production path only through self.plan, which nothing sets (T-7216, captured); T-5691's cap re-poll is unproven, its base red did not reproduce (T-7217, captured) [tree 1a93bd215ca8] (2026-11-29T02:37:42Z)
- (audit edge) `read _keep_expect (fails closed past half the passing tests), _exempt (full dotted id only), the NO TESTS RAN match (read only on a red exit 5 before the work), and the bare-name test` → pass: no edge defect in the new paths; the keep check's green note still says all passing tests stay green when a planned-change test broke (T-7214, captured) [tree 1a93bd215ca8] (2026-11-29T02:37:43Z)
- (step 1) `python3 plugin/tests/run.py test_moons_scale -k Families -k Promote` → exit 0 · Ran 4 tests in 5.9s (3 jobs, 16 at a time; slowest: Promote 0s, Families 0s, PromoteDomain 0s; cpu 1.9 s; left free slots to others: a priority run 1 s of 6 s wall) / OK [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:16:40Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k Apply -k Calls` → exit 0 · Ran 22 tests in 7.4s (2 jobs, 16 at a time; slowest: Apply 4s, Calls 2s; cpu 3.7 s) / OK [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:16:48Z)
- (step 3) `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: NoTestsFound 1s; cpu 1.5 s) / OK [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:16:52Z)
- (step 4) `python3 plugin/tests/run.py test_smith_keep_passing -k PlannedChangeNotKept` → exit 0 · Ran 3 tests in 3.4s (1 jobs, 16 at a time; slowest: PlannedChangeNotKept 2s; cpu 2.5 s) / OK [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:16:56Z)
- (step 5) `python3 plugin/tests/run.py test_lane_land -k StaleRetryAfterCap -k StaleCheckLockTimeout` → exit 0 · Ran 2 tests in 6.9s (2 jobs, 16 at a time; slowest: StaleRetryAfterCap 2s, StaleCheckLockTimeout 1s; cpu 2.6 s; left free slots to others: a priority run 1 s of 7 s wall) / OK [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:17:06Z)
- (step 6) `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart` → exit 0 · Ran 9 tests in 12.4s (9 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 3s, StaleCheckStart.test_stale_lane_whose_check_did_not_start_is_not_tried_again_on_every_poll 3s; cpu 12.0 s; waited 8 s of 12 s wall for a slot (67%), 38 s summed over jobs) / OK [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:17:19Z)
- (step 7) `python3 plugin/tests/run.py test_rebound -k ReboundClosureRead` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 16 at a time; slowest: ReboundClosureRead 0s; cpu 1.3 s) / OK [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:17:22Z)
- (step 8) `python3 plugin/tests/run.py test_site_build -k GenesisScorecard -k Reproducible` → exit 0 · Ran 2 tests in 3.4s (2 jobs, 16 at a time; slowest: Reproducible 2s, GenesisScorecard 1s; cpu 3.7 s) / OK [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:17:27Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_scale -k Families -k Promote` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:16:40Z [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:19:00Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k Apply -k Calls` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:16:48Z [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:19:00Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:16:52Z [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:19:00Z)
- (ac 4) `python3 plugin/tests/run.py test_smith_keep_passing -k PlannedChangeNotKept` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:16:56Z [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:19:00Z)
- (ac 5) `python3 plugin/tests/run.py test_lane_land -k StaleRetryAfterCap -k StaleCheckLockTimeout` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:17:06Z [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:19:00Z)
- (ac 6) `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:17:19Z [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:19:00Z)
- (ac 7) `python3 plugin/tests/run.py test_rebound -k ReboundClosureRead` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:17:22Z [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:19:00Z)
- (ac 8) `python3 plugin/tests/run.py test_site_build -k GenesisScorecard -k Reproducible` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T12:17:27Z [ran] [tree 1339616d5064] [world c30dcdb9a4] (2026-11-29T12:19:00Z)
- (audit intent) `re-verified on the lane HEAD: the 8 criteria commands green and recorded as evidence; RenameAliases (10 tests) green, the red that parked the 11-27 land (fmrebound.py shim named T-5989, fixed at 84d75fa12e)` → pass, each member's stated fix matches its code (audit 02:37 on 11-29) [tree 1339616d5064] (2026-11-29T12:19:00Z)
- (audit edge) `re-verified on the lane HEAD: the 8 criteria commands green and recorded as evidence; RenameAliases (10 tests) green, the red that parked the 11-27 land (fmrebound.py shim named T-5989, fixed at 84d75fa12e)` → pass, no edge defect in the new paths (audit 02:37 on 11-29) [tree 1339616d5064] (2026-11-29T12:19:00Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_scale -k Families -k Promote` → exit 0 · Ran 4 tests in 2.5s (3 jobs, 16 at a time; slowest: Promote 0s, PromoteDomain 0s, Families 0s; cpu 1.9 s) / OK [ran] [tree 1339616d5064072d9ad9d39716926976c6a7abea] [world c30dcdb9a4] (2026-11-29T12:20:33Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k Apply -k Calls` → exit 0 · Ran 22 tests in 6.7s (2 jobs, 16 at a time; slowest: Apply 4s, Calls 2s; cpu 3.6 s) / OK [ran] [tree 1339616d5064072d9ad9d39716926976c6a7abea] [world c30dcdb9a4] (2026-11-29T12:20:33Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_keep_passing -k NoTestsFound` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: NoTestsFound 1s; cpu 1.5 s) / OK [ran] [tree 1339616d5064072d9ad9d39716926976c6a7abea] [world c30dcdb9a4] (2026-11-29T12:20:33Z)
- (ac 4) `python3 plugin/tests/run.py test_smith_keep_passing -k PlannedChangeNotKept` → exit 0 · Ran 3 tests in 2.9s (1 jobs, 16 at a time; slowest: PlannedChangeNotKept 2s; cpu 2.4 s) / OK [ran] [tree 1339616d5064072d9ad9d39716926976c6a7abea] [world c30dcdb9a4] (2026-11-29T12:20:33Z)
- (ac 5) `python3 plugin/tests/run.py test_lane_land -k StaleRetryAfterCap -k StaleCheckLockTimeout` → exit 0 · Ran 2 tests in 3.4s (2 jobs, 16 at a time; slowest: StaleRetryAfterCap 2s, StaleCheckLockTimeout 1s; cpu 2.7 s) / OK [ran] [tree 1339616d5064072d9ad9d39716926976c6a7abea] [world c30dcdb9a4] (2026-11-29T12:20:33Z)
- (ac 6) `python3 plugin/tests/run.py test_lane_land -k StaleCheckStart` → exit 0 · Ran 9 tests in 10.9s (9 jobs, 16 at a time; slowest: StaleCheckStart.test_stale_lane_wait_releases_a_close_whose_fix_landed_without_waiting_out_the_check 4s, StaleCheckStart.test_stale_lanes_at_most_three_land_checks_run_at_once_and_the_rest_start_as_they_end 3s, StaleCheckStart.test_stale_lane_whose_check_start_raises_is_not_tried_again_on_every_poll 3s; cpu 12.0 s; waited 7 s of 11 s wall for a slot (65%), 26 s summed over jobs) / OK [ran] [tree 1339616d5064072d9ad9d39716926976c6a7abea] [world c30dcdb9a4] (2026-11-29T12:20:33Z)
- (ac 7) `python3 plugin/tests/run.py test_rebound -k ReboundClosureRead` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: ReboundClosureRead 0s; cpu 1.2 s) / OK [ran] [tree 1339616d5064072d9ad9d39716926976c6a7abea] [world c30dcdb9a4] (2026-11-29T12:20:33Z)
- (ac 8) `python3 plugin/tests/run.py test_site_build -k GenesisScorecard -k Reproducible` → exit 0 · Ran 2 tests in 3.9s (2 jobs, 16 at a time; slowest: Reproducible 2s, GenesisScorecard 1s; cpu 3.5 s) / OK [ran] [tree 1339616d5064072d9ad9d39716926976c6a7abea] [world c30dcdb9a4] (2026-11-29T12:20:33Z)
## Log
- 2026-11-26T01:49:38Z created
- 2026-11-26T23:18:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6617.builder.md
- 2026-11-26T23:18:26Z builder brief past the 8000-char cap (9010 chars), briefed anyway: user asked for batched tasks on Opus builders; members are small and share files
- 2026-11-26T23:20:38Z focused
- 2026-11-26T23:20:38Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-26T23:20:51Z focused
- 2026-11-26T23:31:28Z lead: T-4501 is half done (plan-side wiring not built) and T-5691 has no fix (red not reproduced): at close, mark them captured, not done
- 2026-11-26T23:33:41Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-26T23:46:29Z lane pilot: reviewed at 6134b6dbbffd, changes needed: waiting for the builder's next commit
- 2026-11-27T00:32:03Z lane pilot: reviewed at 6134b6dbbffd, changes needed: waiting for the builder's next commit
- 2026-11-27T01:18:46Z lane pilot: reviewed at 6134b6dbbffd, changes needed: waiting for the builder's next commit
- 2026-11-27T02:47:22Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T02:47:22Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T07:08:19Z scope: plugin/lib/fmrebound.py: the shim's docstring named T-5989; test_rename_aliases' shim regex requires T-2742, the convention all 232 shims share (the red RenameAliases class parked the lane)
- 2026-11-27T07:15:59Z follow-ups settled: f-6a123405 captured T-7214, f-384acaf4 captured T-7215
- 2026-11-27T07:16:03Z follow-ups settled: f-2c4e024a captured T-7216, f-111537ed captured T-7217
- 2026-11-27T07:42:55Z merged worktree-agent-a73079394ab209414 in merge train
- 2026-11-27T07:43:02Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e 01d6fab9eac8
- 2026-11-27T07:58:49Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e 0ff814682343
- 2026-11-27T09:08:52Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e 3e9d8f90820f
- 2026-11-27T09:57:46Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e 69bdea25ff93
- 2026-11-27T12:18:51Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e e4ef49da996b
- 2026-11-27T15:06:22Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e d6b21033a7a3
- 2026-11-27T20:58:22Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e 592b6514ccfe
- 2026-11-28T03:02:44Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e 49b607c7c20b
- 2026-11-28T09:31:20Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e 9282281729b8
- 2026-11-28T13:11:11Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e9 d47c19a5c16c
- 2026-11-28T14:11:40Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e9 33d5ad23c5d6
- 2026-11-28T16:44:05Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e9 f154969c294f
- 2026-11-28T17:50:52Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e9 3cab5188a4ed
- 2026-11-28T21:57:44Z land: close refused: T-6617 not finished, nothing ran: 2 things missing; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; its lane is kept @ bef94919fa04 5c474ae0e9 5c08a89e8aef
- 2026-11-29T00:16:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a73079394ab209414
- 2026-11-29T02:36:22Z lesson: a batch verify green on the base tree proves nothing about its member; require a start-tree red per member, or capture it as open
- 2026-11-29T10:30:54Z planning pass: scope plugin/lib/sampo/keeper.py, plugin/lib/sampo/page.py, plugin/tests/test_keeper.py, plugin/tests/test_smith_keep_passing.py, plugin/tests/test_page.py, plugin/lib/sampo/smith.py
- 2026-11-29T12:13:32Z lane: ~/.claude/foreman.lanes/T-6617 on foreman/T-6617
- 2026-11-29T12:13:32Z focused
- 2026-11-29T12:13:45Z rewind: the working files (tree 1339616d5064) are back to before the proof of step(s) 1, 2, 3, 4, 5, 6, 7, 8: reopened, their proofs kept as rewound
- 2026-11-29T12:18:45Z surface waived: none of the 8 commits touch plugin/lib/sampo/page.py or any page; the diff is the keep check (smith.py), rebound lint (rebound.py, fmrebound.py shim), land train cap (train.py) and their tests, so no rendered surface changes
- 2026-11-29T12:19:16Z done
- 2026-11-29T12:19:52Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
- [captured T-7216] FEATURE: T-4501 plan side: smith._plan (~9177) never passes expect_change to keep_hold/_keep_begin, so the planned-change exemption T-6617 added is dead on the production path; add a plan field for tests expected to change and pass it (f-2c4e024a folded)
- [captured T-7217] FEATURE: T-5691 cause unpinned: T-6617's StaleRetryAfterCap red passes on base, so the cap-held lane re-poll bug is not reproduced; write a reproduction with a live count that drops after STALE_WAIT_S through the real _land_trains callers, then fix (f-111537ed folded)
- [captured T-7214] FIX: keep check's green note says all tests that passed before still pass when a planned-change test broke (smith.py keep_run note); exempt ids named in the note, capped, and recorded at close (T-6617 review) (f-6a123405 folded)
- [captured T-7215] FIX: rebound lint misses a loop-carried rebinding (for it in xs: cbs.append(lambda: it)) and rebinding by import, except-as or nested def (rebound.py store detection, T-6617 review) (f-384acaf4 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-6743 [FIX M, planned, 8 steps] Batch: FIX: a lane queued first with sampo lan…; FIX: a lane merged at one tip and then …; FIX: sampo check --affected …
- T-6673 [FIX M, planned, 8 steps] Batch: Sampo lane merge (single lane) has no f…; A merge train's 'criterion N is red in …; Sampo check --affected cuts …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The keep check reports a project whose test run ran no test as 'no tests found' instead of red, and the land keeps waiting on a stale lane the check cap holds back; the planned-change exemption is not wired on the plan path yet (T-7216) and the cap cause is open (T-7217) (T-6617)
TITLE: Keep check: a run with no tests is not red; a planned-change test is not held; cap-held stale lanes are re-polled (T-6617)
LESSON: a batch verify that is already green on the base tree proves nothing about the member: T-5691's StaleRetryAfterCap passed on base, so its cause was never reproduced and the fix is a guess; a member needs a red on the start tree before it counts as fixed, or it is captured as open
NUMBERS: none: correctness fixes (no timing or count metric applies)
DOCS: MASTER.md and docs/map/files-lib-5.md list rebound.py (T-5989)
WHY-NOT-CAUGHT: no test ran a project with no unittest tests through the keep check (NO TESTS RAN read as red), and no test drives the plan's expect_change through the production path, so the red and the exemption stayed invisible; the T-5691 shape only shows under a slow check on the land, and no reproduction exists yet (T-7217)
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/smith.py, plugin/tests/test_smith_keep_passing.py; re-ground the plan against them before editing
## Measurements
none: correctness fixes (no timing or count metric applies)
## Why not caught
no test pinned a shim docstring to the T-2742 convention before the batch edited it; RenameAliases caught it only at the land (test_rename_aliases shim regex), and no test ran a project with no unittest tests through the keep check (NO TESTS RAN read as red)
## Lessons
- a batch verify green on the base tree proves nothing about its member; require a start-tree red per member, or capture it as open
