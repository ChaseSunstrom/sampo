---
id: T-3824
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T04:15:52Z
updated: 2026-11-08T20:48:54Z
base: ceffd4d9a649d5af88684f81c1edb22787d2a303
base_tree: 693d8553f965dd946d372b98f280f5c864db0bdb
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-08T04:18:16Z
plan0_scope: []
lane_stop: merged 2026-11-08T08:44:25Z
lane_verified: 1766e5174d7ab1908a8eb0c5303e851ea32dae8c
verified: strong
unproven: [perf-typed]
---
# A finished lane lands without the 30-minute quiet wait when its builder has returned or sampo lane land --first names it (T-3819 and T-3822 were dropped from --first as 'not finished' minutes after their last commit)
## Raw request
> A finished lane lands without the 30-minute quiet wait when its builder has returned or sampo lane land --first names it (T-3819 and T-3822 were dropped from --first as 'not finished' minutes after their last commit)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a returned builder's lane and a --first lane count as finished at once; a lane with no return still waits — verify with `nice -n 10 python3 plugin/tests/run.py test_lane_land -k without_the_quiet_wait`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] finished_lanes counts builder_returned lanes at once; land's --first ids use quiet 0; test both ways
## Resume here
## Docs impact
none: land timing, no doc states the 30-minute wait
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land test_board test_finished_lanes_batch test_lanes test_selfcheck test_lane_train` → exit 0 · Ran 352 tests in 30.6s (35 jobs, 16 at a time; slowest: Lanes 27s, LaneRecovery 25s, Train 21s) / OK [ran] [tree 46b1c241a7d8] [world 3c28630d6b] (2026-11-08T04:19:18Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k without_the_quiet_wait` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Land 1s) / OK [ran] [tree 46b1c241a7d8] [world 3c28630d6b] (2026-11-08T04:19:29Z)
- (audit self) `diff read whole: a lane counts at once only when builder_returned is at or after its last commit (a resumed builder pops the mark at its start, so a builder still at work never counts); --first passes quiet 0 only on the late path, for ids named, the rest keep 30 min (tested: an unnamed fresh lane still waits); the finished cache holds facts not ids, so the change needs no cache key; 352 land/lanes/board/selfcheck tests green` → no issues [tree 46b1c241a7d8] (2026-11-08T04:19:29Z)
- (step 1) `python3 plugin/tests/run.py -k test_a_returned_or_first_lane_lands_without_the_quiet_wait` → exit 0 · Ran 1 tests in 22.6s (1 jobs, 16 at a time; slowest: Land 2s) / OK [ran] [tree b72943ba0884] [world 3c28630d6b] (2026-11-08T06:51:06Z)
- (audit edge) `Read git diff M^1 M (core.finished_lanes, lanes.awaiting_merge, train._land); ran test_lane_land (OK)` → clean: a lane whose builder_returned is >= its last commit time skips the 30 min quiet wait; builder_proc alive check bypassed only when builder_returned set; train passes quiet_min=0 only for already-named jump lanes [tree 2e10ced241f2] (2026-11-08T15:38:03Z)
- (audit self) `git diff M^1 M, ran test_lane_land (OK)` → clean: diff matches the brief; no finding [tree 2e10ced241f2] (2026-11-08T15:38:05Z)
- (audit self) `Read merged diff 1766e517 (core.finished_lanes: builder_returned bypasses the builder_proc-alive filter and the quiet wait only when returned at/after last commit; lanes.awaiting_merge quiet_min param; train._land passes 0 for --first ids; test_lane_land new test)` → no issues: no exec/auth surface; a resumed builder clears the mark so a working builder never counts as finished; the test covers returned, --first, and neither [tree 5c36e2e359fd] (2026-11-08T17:56:20Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lane_land -k without_the_quiet_wait` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Land 1s; cpu 1.0 s) / OK [ran] [tree a5ae6874ffa6] [world 3c28630d6b] (2026-11-08T20:48:43Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3d60d523f)` → as recorded before the merge, after lane tip 3d60d523f [tree a5ae6874ffa6] (2026-11-08T20:48:43Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3d60d523f)` → as recorded before the merge, after lane tip 3d60d523f [tree a5ae6874ffa6] (2026-11-08T20:48:43Z)
## Log
- 2026-11-08T04:15:52Z created
- 2026-11-08T04:17:56Z lane: ~/.claude/foreman.lanes/T-3824 on foreman/T-3824
- 2026-11-08T04:18:16Z focused
- 2026-11-08T04:18:16Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-08T05:56:14Z also (2026-11-08): T-3699's builder lane never counts as finished while this session lives: finished_lanes drops a lane whose builder_proc is alive before looking at builder_returned (the launching session is the builder_proc); the prefilter must let a returned builder's lane through
- 2026-11-08T06:09:33Z land: parked: conflicts with foreman/build: plugin/tests/test_lane_land.py
- 2026-11-08T06:45:27Z focused
- 2026-11-08T08:44:25Z merged foreman/T-3824 in merge train
- 2026-11-08T08:50:29Z verified: the full suite is green on ff58bfa51, which contains 1766e5174
- 2026-11-08T17:56:21Z close-prep: self audit re-recorded after merge
- 2026-11-08T20:48:46Z done
- 2026-11-08T20:48:54Z lane removed: ~/.claude/foreman.lanes/T-3824
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3478 [FEATURE S, done, 1 steps] Self-check: the landing rate: N finished lanes wait, M landed in the last 2 h (minutes each), the pile clears in H hours at that rate; …
- research T-2038-review: Verdict: approve with nits.** The acceptance tests cover the two stated behaviours: a clean, quiet lane that is ahead gets a merge line, and a di…
- decision 2026-11-05: standing (T-3054 miss): the merge queue puts the lanes the user is waiting to see first (the live page before internals), and while a merge waits fo…
## Close fields
CHANGELOG: A lane lands without the 30-minute quiet wait once its builder has returned, or when sampo lane land --first names it, instead of every finished lane sitting half an hour after its last commit (T-3824)
TITLE: Returned and --first lanes land without the quiet wait (T-3824)
LESSON: A timeout that stands in for 'done' should step aside when the actor says it is done.
NUMBERS: time from a builder's return to landable: 30 min → 0 (the next land); --first on a fresh lane: dropped → landed in that land
DOCS: none: land timing, no doc states the 30-minute wait
## Measurements
time from a builder's return to landable: 30 min → 0 (the next land); --first on a fresh lane: dropped → landed in that land
## Lessons
- A timeout that stands in for 'done' should step aside when the actor says it is done.
