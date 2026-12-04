---
id: T-3796
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T00:15:52Z
updated: 2026-11-08T04:02:58Z
base: 3d198acb624fc1e6a38489eab38031dc484b77ac
base_tree: 8c33d1d5a3172f0bec9a9048b251dea895d898f9
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-08T03:04:48Z
plan0_scope: []
lane_stop: merged 2026-11-08T03:34:54Z
lane_verified: b69c1086fb634d0982f0ebb6a20c4364356188b2
verified: strong
unproven: [meaning, perf-typed]
---
# Sampo lane land orders the lanes it trains by brief id, so with 80 waiting the perf…
## Raw request
> PERFORMANCE: sampo lane land orders the lanes it trains by brief id, so with 80 waiting the perf fixes and the user's own asks wait hours behind older lanes (2026-11-07: the page-test CPU cut T-3715 and the CPU gate T-3757 queued behind 10 trains; the main thread had to keep an outside priority list and restart its runner). Order ready lanes: urgent first, then PERFORMANCE and the user's own asks, then the rest by age; and let a priority id (sampo lane land --first T-…) jump the queue at the next train boundary
## Interpretation
sampo lane land trains its ready lanes in an order that serves what matters first: urgent, then PERFORMANCE and SECURITY fixes, then the user's own asks (source user), then discovered work and follow-ups, oldest first within each; and sampo lane land --first T-1,T-2 puts named lanes ahead at the next train boundary, queued into a running land when one holds the lock, so the main thread never keeps an outside priority list or restarts its runner.
## Assumptions (confidence)
## Acceptance criteria
- [x] Ready lanes train urgent first, then PERFORMANCE/SECURITY, then source user, then the rest, oldest first in each — verify with `nice -n 10 python3 plugin/tests/run.py test_lane_land -k urgent_lanes_land_first`
- [x] sampo lane land --first IDS puts them ahead; while a land runs it queues them for that land's next train and lands nothing itself; an unknown id is refused — verify with `nice -n 10 python3 plugin/tests/run.py test_lane_land -k first_puts_lanes_ahead`
- [x] The land and train suites stay green — verify with `nice -n 10 python3 plugin/tests/run.py test_lane_land test_lane_train`
- [x] A land closes the lanes an earlier train merged before its first train, and each train's lanes before the next train starts — verify with `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_before_the_next_train`
## Non-goals
- Re-sorting lanes that became ready during a land unless --first names them: they wait for the next land, as now.
- Changing train sizes or gate behaviour.
## Approach (options → choice → why)
1. Sort `ready` by a key (urgent, perf/security, user source, id) and read a land-first id file at each train boundary, which --first appends to (one lock, one small file).
2. Re-run awaiting_merge at every train boundary and re-sort the whole remaining pile: also picks up lanes finished since the land began, but costs an awaiting_merge pass (stall checks over 160 lanes) per train.
3. A priority field on briefs that land reads, set by sampo task set ID land_first=true: no new file, but a field in every brief for a transient wish and no ordering among several firsts.

Choice 1 (85%): the smallest change that fixes both the order and the jump; a --first id that finished after the land began is picked up too (one awaiting_merge pass only when an asked-for id is new), so option 2's benefit is kept where it matters.
## Risks and rollback
## Execution prompt
## Steps
1. [x] land order key, --first file read at each train boundary, closes after each train; tests
## Resume here
## Docs impact
sampo lane land --help (the --first flag)
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k urgent_lanes_land_first -k first_puts_lanes_ahead -k close_before_the_next_train` → ✗ exit 1 · Ran 3 tests in 95.6s (1 jobs, 16 at a time; slowest: Land 11s) / FAILED (1 classes: test_lane_land.Land) [ran] [tree 6dbdaa348352] [world 3c28630d6b] (2026-11-08T03:06:40Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k urgent_lanes_land_first -k first_puts_lanes_ahead -k close_before_the_next_train` → exit 0 · Ran 3 tests in 23.3s (1 jobs, 16 at a time; slowest: Land 17s) / OK [ran] [tree 6396294654b0] [world 3c28630d6b] (2026-11-08T03:07:54Z)
- (audit self) `read the diff: land_key, first_ids (one locked file in the project dir), the while loop reads it at each train boundary, close() after each train and once before the first; test_lane_land, test_lane_train, test_lanes, test_finished_lanes_batch green (275); criteria precheck green` → no issues [tree 6396294654b0] (2026-11-08T03:11:01Z)
- (audit edge) `--first with an unknown id refuses; with a land running it only queues; ids not ready are named and dropped; a close made between trains moves HEAD before the next train reads its base (each train takes its own base); a busy main checkout makes each close a hand close, as before` → no issues [tree 6396294654b0] (2026-11-08T03:11:01Z)
- (audit intent) `perf and user lanes go first, a priority id jumps at the next boundary, merged tasks close as they land, so the runner's outside priority list is no longer needed` → no issues [tree 6396294654b0] (2026-11-08T03:11:01Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k urgent_lanes_land_first` → exit 0 · Ran 1 tests in 16.4s (1 jobs, 16 at a time; slowest: Land 13s) / OK [ran] [tree 05c85111dbd5] [world 3c28630d6b] (2026-11-08T03:58:47Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k first_puts_lanes_ahead` → exit 0 · Ran 1 tests in 25.2s (1 jobs, 16 at a time; slowest: Land 17s) / OK [ran] [tree 05c85111dbd5] [world 3c28630d6b] (2026-11-08T03:58:47Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py test_lane_land test_lane_train` → exit 0 · Ran 0 tests in 7.3s (0 jobs, 16 at a time; slowest: ); 56 more green in the cache / OK [ran] [tree 05c85111dbd5] [world 3c28630d6b] (2026-11-08T03:58:47Z)
- (ac 4) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k close_before_the_next_train` → exit 0 · Ran 1 tests in 47.9s (1 jobs, 16 at a time; slowest: Land 35s) / OK [ran] [tree 05c85111dbd5] [world 3c28630d6b] (2026-11-08T03:58:47Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 04679c452)` → as recorded before the merge, after lane tip 04679c452 [tree 05c85111dbd5] (2026-11-08T03:58:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 04679c452)` → as recorded before the merge, after lane tip 04679c452 [tree 05c85111dbd5] (2026-11-08T03:58:47Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 04679c452)` → as recorded before the merge, after lane tip 04679c452 [tree 05c85111dbd5] (2026-11-08T03:58:47Z)
## Log
- 2026-11-08T00:15:52Z created
- 2026-11-08T01:37:04Z set tier=S
- 2026-11-08T03:00:58Z scope widened: closes after each train, not after the whole pile (2026-11-08: twelve tasks merged by priority trains stayed open, and nothing shipped, while a land of ~70 lanes would close them only after ~3 h)
- 2026-11-08T03:04:18Z lane: ~/.claude/foreman.lanes/T-3796 on foreman/T-3796
- 2026-11-08T03:04:47Z planned: it has criteria and steps
- 2026-11-08T03:04:48Z focused
- 2026-11-08T03:04:48Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-08T03:34:54Z merged foreman/T-3796 in merge train
- 2026-11-08T03:36:44Z verified: the full suite is green on b69c1086f, which contains b69c1086f
- 2026-11-08T04:02:53Z done
- 2026-11-08T04:02:56Z committed 176c29fdc (1 file)
- 2026-11-08T04:02:58Z lane removed: ~/.claude/foreman.lanes/T-3796
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3757 [FIX M, active, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is…
- T-3614 [PERFORMANCE M, done, 4 steps] PERFORMANCE (merge latency, user 2026-11-06: why is merging so slow): the merge train's… — lesson: A shared pool with no waiting or…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- decision 2026-10-23: Gates behind volt's 2-hour cargo test lock: stop our own queued fm check runs and land the drafted tasks first, then one gate covers all of them bef…
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: sampo lane land trains urgent lanes first, then performance and security fixes, then the user's own asks, then the rest (oldest first in each); sampo lane land --first T-1,T-2 puts lanes ahead, queued into a running land at its next train boundary; and each train's lanes close as soon as it lands them (lanes an earlier train merged close before the first train), so a long land no longer leaves merged tasks open, and nothing unshipped, for hours (T-3796)
TITLE: sampo lane land: priority order, --first, and closes after each train (T-3796)
LESSON: A batch job over a long queue should finish each item's last step as the item completes, not after the whole queue, and take its order from what matters rather than from ids.
NUMBERS: a priority lane's wait to train: behind ~80 older lanes, hours (2026-11-07) → the next train boundary with --first (one train, ~20 min now); a merged lane's close: after the whole land → right after its own train (test_lane_land); not yet measured on a live land
DOCS: sampo lane land --help (the --first flag)
## Measurements
a priority lane's wait to train: behind ~80 older lanes, hours (2026-11-07) → the next train boundary with --first (one train, ~20 min now); a merged lane's close: after the whole land → right after its own train (test_lane_land); not yet measured on a live land
## Lessons
- A batch job over a long queue should finish each item's last step as the item completes, not after the whole queue, and take its order from what matters rather than from ids.
## Plan gaps
- failed first: step 1 land order key, --first file read at each train boundary, closes after each train; tests
## Files touched
- plugin/lib/sampo/train.py
- plugin/tests/test_lane_land.py
