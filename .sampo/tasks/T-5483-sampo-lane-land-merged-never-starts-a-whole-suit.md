---
id: T-5483
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T00:29:22Z
updated: 2026-11-22T00:42:33Z
base: 3b43bdb22ecb1f1911644358f88b6e1dd785845f
base_tree: eeba2723111c234e500f5f87562b01e0709a604c
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T00:35:00Z
plan0_scope: []
verified: strong
unproven: [perf-typed]
---
# Sampo lane land --merged never starts a whole suite of its own in a live project: it…
## Raw request
> PERF!: sampo lane land --merged never starts a whole suite of its own in a live project: it closes on the behind verify's green record for the trunk's tree, and while that verify is running or due it leaves the closes to the next pass, saying so
> CONTEXT: the user, 2026-11-21: "tests are just constantly eating like 100% of the CPU, and they take forever, especially if I have multiple sessions going on like now, how can we fix this, immediately, and then continue making everything go faster" and "why are there even that many tests running, constantly, and taking forever?"
> CONTEXT: measured 2026-11-21 from run.py's run records (last 24 h): the behind verify ran the whole suite 7 times (918 wall-minutes, 61% of all test slot time); 4 of the 7 were uncached (about 13,000 tests, 2 to 4 hours each) because _pm_uncached_due makes a run uncached every 6 runs or after 4 hours, and a run takes 2 to 4 hours; the hourly tick's sampo lane land --merged starts its own full sampo check when no gate pass is on record for the trunk, queued behind the verify on the same code.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a live project's land --merged check runs with SAMPO_CACHE_FULL=1, a train project's without — verify with `python3 plugin/tests/run.py test_lane_land -k close_check_skips`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] land_merged passes SAMPO_CACHE_FULL=1 to its one sampo check in a live project; test in test_lane_land
## Resume here
## Docs impact
CHANGELOG.md
## Verification evidence
- `python3 plugin/tests/run.py test_lane_land -k close_check_skips` → ✗ exit 1 · Ran 1 tests in 8.6s (1 jobs, 16 at a time; slowest: Land 2s; cpu 5.4 s) / FAILED (1 classes: test_lane_land.Land) (start tree + this task's tests) [ran] [tree ba0f1933d693] [world c30dcdb9a4] (2026-11-22T00:37:33Z)
- `python3 plugin/tests/run.py test_lane_land -k close_check_skips` → ✗ exit 1 · Ran 1 tests in 6.3s (1 jobs, 16 at a time; slowest: Land 3s; cpu 2.8 s) / FAILED (1 classes: test_lane_land.Land) [ran] [tree ba0f1933d693] [world c30dcdb9a4] (2026-11-22T00:37:33Z)
- `python3 plugin/tests/run.py test_lane_land -k close_check_skips` → ✗ exit 1 · Ran 1 tests in 8.6s (1 jobs, 16 at a time; slowest: Land 2s; cpu 5.4 s) / FAILED (1 classes: test_lane_land.Land) (start tree + this task's tests) [ran] [tree 3b79dcdd3bc7] [world c30dcdb9a4] (2026-11-22T00:39:05Z)
- `python3 plugin/tests/run.py test_lane_land -k close_check_skips` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: Land 4s; cpu 3.2 s) / OK [ran] [tree 3b79dcdd3bc7] [world c30dcdb9a4] (2026-11-22T00:39:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k cache` → ✗ exit 1 · run.py: no test matches test_lane_land with -k cache [ran] [tree 63671a470ed3] [world c30dcdb9a4] (2026-11-22T00:41:20Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land test_train_paused` → exit 0 · Ran 54 tests in 45.2s (49 jobs, 16 at a time; slowest: Land.test_ships_after_each_train 15s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 12s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 11s; cpu 119.5 s; waited 23 s of 45 s wall for a slot (52%), 217 s summed over jobs); 15 more green in the cache / OK [ran] [tree 63671a470ed3] [world c30dcdb9a4] (2026-11-22T00:41:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k cache` → ✗ exit 1 · run.py: no test matches test_lane_land with -k cache [ran] [tree 63671a470ed3] [world c30dcdb9a4] (2026-11-22T00:41:41Z)
- `python3 plugin/tests/run.py test_lane_land test_train_paused` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T00:41:20Z [ran] [tree 63671a470ed3] [world c30dcdb9a4] (2026-11-22T00:41:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k close_check_skips` → exit 0 · Ran 1 tests in 6.1s (1 jobs, 16 at a time; slowest: Land 5s; cpu 3.4 s) / OK [ran] [tree 63671a470ed3] [world c30dcdb9a4] (2026-11-22T00:42:08Z)
- `python3 plugin/tests/run.py test_lane_land test_train_paused` → exit 0 · reused: the same command passed on this tree and world at 2026-11-22T00:41:41Z [ran] [tree 63671a470ed3] [world c30dcdb9a4] (2026-11-22T00:42:08Z)
- (audit self) `self: only a live project's land --merged check changes; a gated project's check and ship stay uncached; the name passes as SAMPO_CACHE_FULL and run.py reads it under either name, as the test shows; a red check still closes nothing` → no findings [tree 63671a470ed3] (2026-11-22T00:42:08Z)
## Log
- 2026-11-22T00:29:22Z created
- 2026-11-22T00:34:56Z set tier=S
- 2026-11-22T00:34:58Z planned: it has criteria and steps
- 2026-11-22T00:35:00Z focused
- 2026-11-22T00:35:00Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T00:41:52Z criterion 1 verify: `python3 plugin/tests/run.py test_lane_land -k cache` → `python3 plugin/tests/run.py test_lane_land -k close_check_skips`
- 2026-11-22T00:42:19Z affected tests waived: one env switch on land_merged's check; test_lane_land and test_train_paused ran green whole
- 2026-11-22T00:42:25Z done
- 2026-11-22T00:42:33Z committed ec3461a88 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5482 [PERFORMANCE S, done, 1 steps] The behind verify's uncached whole-suite run is due once a day (after 24 hours or 20… — lesson: A safety cadence set in hours must …
- T-4600 [PERFORMANCE M, done, 1 steps] PERF: each close a land or a multi-id lane merge makes takes about 10 minutes although a… — lesson: A reuse key built from the whol…
- T-4676 [PERFORMANCE M, done, 1 steps] PERF: a train whose gate is red only in classes that pass alone reruns the WHOLE gate… — lesson: Before blaming a lane for a red cl…
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Measurements
the tick land's trunk check in a live project: every class run uncached (about 12,000 tests, roughly 100 minutes on 8 cores, 2026-11-21 18:02) → classes green at the same code skipped, 1 in 10 rerun
## Lessons
- Inside a sampo process SAMPO_X is renamed FOREMAN_X (mirror_env): a test that reads a passed switch must read both names
## Files touched
- plugin/tests/test_lane_land.py
- plugin/lib/sampo/train.py
- CHANGELOG.md
