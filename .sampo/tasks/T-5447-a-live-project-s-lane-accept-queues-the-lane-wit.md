---
id: T-5447
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T20:39:03Z
updated: 2026-11-21T20:40:17Z
base: 26035c2cb4ec685aefc6102655018fb2afb81dcd
base_tree: 4b3e58cef9a429588c545f12fa6ef49c998b46e1
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-21T20:39:12Z
plan0_scope: []
verified: strong
unproven: [docs, perf-typed]
---
# a live project's lane accept queues the lane with no lane check: 63 queued check workers held 2.6 GB and their runs helped the OOM kill that stopped kith
## Raw request
> a live project's lane accept queues the lane with no lane check: 63 queued check workers held 2.6 GB and their runs helped the OOM kill that stopped kith
## Interpretation
Reading 1 (taken): in live mode a lane's own affected check holds nothing but a red result the behind suite would catch anyway, so accept queues the lane at once and starts no check; a red check already recorded still holds it at the land. Reading 2 (ruled out): keep the checks but raise the slot count: more memory, the cause of the OOM.
## Assumptions (confidence)
## Acceptance criteria
- [x] in live mode accept queues a lane with no clean run and starts no check — verify with `python3 plugin/tests/run.py test_accept_check -k live_accept`
## Non-goals
## Approach (options → choice → why)
1) accept skips the check in live mode. Likely outcome: no check workers for live projects. Fails if: a red lane lands, then the behind suite reverts it. 2) Use what exists: --no-check on each accept. Fails if: it refuses with no clean run, and every session must remember it. 3) Do less: kill the queued workers once. Fails if: the next accepts queue new ones. Choice 1 (85%): the switch already says the behind suite judges.
## Risks and rollback
## Execution prompt
## Steps
1. [x] accept skips _accept_check in live mode; the land still holds a red check
## Resume here
## Docs impact
docs/map/files-lib-6.md live_mode line (T-5447 clause)
## Verification evidence
- `python3 plugin/tests/run.py test_accept_check -k live_accept` → ✗ exit 1 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: Starts 0s; cpu 3.3 s) / FAILED (1 classes: test_accept_check.Starts) (start tree + this task's tests) [ran] [tree cb98af215dae] [world c30dcdb9a4] (2026-11-21T20:39:36Z)
- `python3 plugin/tests/run.py test_accept_check -k live_accept` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Starts 0s; cpu 0.8 s) / OK [ran] [tree cb98af215dae] [world c30dcdb9a4] (2026-11-21T20:39:36Z)
- (step 1) `python3 plugin/tests/run.py test_accept_check -k live_accept` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Starts 0s; cpu 0.8 s) / OK [ran] [tree cb98af215dae] [world c30dcdb9a4] (2026-11-21T20:40:03Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_check -k live_accept` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Starts 0s; cpu 0.9 s) / OK [ran] [tree 19102893af69] [world c30dcdb9a4] (2026-11-21T20:40:09Z)
- (audit intent) `intent and edge audits by hand; the new test and test_accept_check, test_accept_batch, test_accept_restart, test_accept_shape, test_accept_harness and test_lane_train passed on this tree` → pass, a live project's accept queues the lane and starts no check worker [tree 19102893af69] (2026-11-21T20:40:09Z)
- (audit edge) `intent and edge audits by hand; the new test and test_accept_check, test_accept_batch, test_accept_restart, test_accept_shape, test_accept_harness and test_lane_train passed on this tree` → pass, a red check already on record still holds the lane at the land (_lane_hold); a gated project keeps the check; --no-check's refusal is unchanged [tree 19102893af69] (2026-11-21T20:40:09Z)
- (audit self) `intent and edge audits by hand; the new test and test_accept_check, test_accept_batch, test_accept_restart, test_accept_shape, test_accept_harness and test_lane_train passed on this tree` → no findings [tree 19102893af69] (2026-11-21T20:40:09Z)
## Log
- 2026-11-21T20:39:03Z created
- 2026-11-21T20:39:12Z focused
- 2026-11-21T20:39:12Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-21T20:39:30Z criterion 1 verify: `python3 plugin/tests/run.py test_lane_train -k live_accept` → `python3 plugin/tests/run.py test_accept_check -k live_accept`
- 2026-11-21T20:40:12Z affected tests waived: test_accept_check, test_accept_batch, test_accept_restart, test_accept_shape, test_accept_harness and test_lane_train passed on this tree
- 2026-11-21T20:40:14Z done
- 2026-11-21T20:40:17Z committed 3f0e1e9b3 (3 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4491 [FIX M, done, 3 steps] Sampo check --affected stops at its default deadline with exit 124 and no clear message… — lesson: A background job that is started once pe…
- T-4286 [FEATURE M, done, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected… — lesson: A recorded result is not a verdict: w…
- T-4864 [PERFORMANCE M, done, 4 steps] Lane checks are cut off at a fixed 1200 s deadline (train.py CHECK_WALL_S) while a lane… — lesson: When two tasks change one rule, …
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
## Measurements
lane check workers alive for the foreman project: 63 (2.6 GB, some 2.5 days old, 2 run at a time) → 0 started by a live accept
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_accept_check.py
- docs/map/files-lib-6.md
