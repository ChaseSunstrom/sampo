---
id: T-3995
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-08T19:37:18Z
updated: 2026-11-08T21:31:58Z
base: b9fd56321c020770d4b43da7b03b7e0352921934
base_tree: 54305b6155c1cbe56fcb3b10aac91c8bf04c98b9
predict_minutes: 19
predict_attempts: 1
plan0_at: 2026-11-08T20:31:49Z
plan0_scope: []
verified: strong
lane_stop: merged 2026-11-08T21:27:56Z
lane_verified: 0dbaef61253c286139a0c5d911039212d4cbd499
---
# FIX: briefs stamped for a builder that never started count as working builders forever: T-3290, T-3291 and T-3292 (planned, no lane, stamped 2026-11-06) filled the cap of 2 and refused every builder for two days
## Raw request
> FIX: briefs stamped for a builder that never started count as working builders forever: T-3290, T-3291 and T-3292 (planned, no lane, stamped 2026-11-06) filled the cap of 2 and refused every builder for two days
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a planned brief with a builder stamp older than 30 min and no lane is not a working slot; one with a lane, or stamped in the last 30 min, still is — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] lanes._slots: drop briefs with no lane whose builder stamp is over 30 min old (the launch never happened)
2. [x] test: stale stamp without a lane frees its slot; fresh stamp or a lane keeps it
## Resume here
## Docs impact
CHANGELOG.md; the lane docs say nothing about slot counting
## Verification evidence
- `python3 plugin/tests/run.py test_lanes.Lanes.test_a_builder_stamp_with_no_lane_frees_its_slot_after_30_minutes` → ✗ exit 1 · Ran 1 tests in 3.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 3.0 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree ec70e7b578a8] [world 3c28630d6b] (2026-11-08T20:32:51Z)
- `python3 plugin/tests/run.py test_lanes.Lanes.test_a_builder_stamp_with_no_lane_frees_its_slot_after_30_minutes` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 67 more green in the cache / OK [ran] [tree ec70e7b578a8] [world 3c28630d6b] (2026-11-08T20:32:51Z)
- (step 1) `python3 plugin/tests/run.py test_lanes test_lane_land` → exit 0 · Ran 2 tests in 1.7s (2 jobs, 16 at a time; slowest: LaneList 0s, Collect 0s; cpu 1.8 s); 262 more green in the cache / OK [ran] [tree ec70e7b578a8] [world 3c28630d6b] (2026-11-08T20:32:53Z)
- (step 2) `python3 plugin/tests/run.py test_lanes.Lanes.test_a_builder_stamp_with_no_lane_frees_its_slot_after_30_minutes` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.2 s); 67 more green in the cache / OK [ran] [tree ec70e7b578a8] [world 3c28630d6b] (2026-11-08T20:32:55Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 5 tests in 7.0s (4 jobs, 16 at a time; slowest: LaneList 0s, Collect 0s, BuilderGates 0s; cpu 4.0 s); 252 more green in the cache / OK [ran] [tree ec70e7b578a8] [world 3c28630d6b] (2026-11-08T20:33:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 114 tests in 8.1s (114 jobs, 16 at a time; slowest: SelfChangeGate.test_only_the_users_yes_after_the_refusal_passes_never_a_decision 2s, Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_pro [ran] [tree 7dc1f5ea283c] [world 3c28630d6b] (2026-11-08T20:33:21Z)
- (audit self) `self checklist: read _slots and every caller (brief_ready, builder_brief, the drive's lanes_free); the stamp is written only by builder_brief, the lane only once a builder starts` → no findings: a builder still reading code before its first edit past 30 min would free its slot early, so one extra builder may start; the cap errs that way only for a launch that left no lane [tree 7dc1f5ea283c] (2026-11-08T20:33:21Z)
- (audit edge) `a fresh stamp, an old stamp with no lane, an old stamp with a lane` → only the old stamp with no lane frees its slot [tree 7dc1f5ea283c] (2026-11-08T20:37:36Z)
## Log
- 2026-11-08T19:37:18Z created
- 2026-11-08T19:37:19Z set priority=urgent
- 2026-11-08T20:31:44Z lane: ~/.claude/foreman.lanes/T-3995 on foreman/T-3995
- 2026-11-08T20:31:49Z focused
- 2026-11-08T20:31:49Z predicted from its closes: 19 min, 1 attempt(s)
- 2026-11-08T20:31:53Z step 3 removed: builder slots skip a planned brief whose builder stamp is over 30 min old and has no lane, with a test
- 2026-11-08T20:37:26Z done
- 2026-11-08T20:37:29Z committed 6ef0ade2f (3 files)
- 2026-11-08T21:27:56Z merged foreman/T-3995 in merge train
- 2026-11-08T21:28:00Z lane removed: ~/.claude/foreman.lanes/T-3995
- 2026-11-08T21:31:58Z verified: the full suite is green on ef69471fa, which contains 0dbaef612
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3994 [FIX S, done, 3 steps] FIX: a lane fixed while its train ran stays parked forever: the land stamps every park at its own end, and parked() compares commit times t…
- T-1072 [CLEAN M, done, 2 steps] Rule and hint hygiene: cards, known fixes, rules and lessons that never fired or never hel — lesson: A cleanup that deletes what users ta…
- T-3958 [FEATURE M, planned, 4 steps] sampo lane start ID and check --evidence --all-steps collapse the two top routines
- decision 2026-10-31: [cites: user steer 2026-10-31: run the remaining independent missions in parallel lanes] Parallel Missions 5-8 (user steer 2026-10-31): fm lane refu…
- similar finished tasks took 2–3 steps
## Lessons
- A slot held by a stamp needs an expiry: anything that marks work as started from the launcher's side must also be cleared when the started side never shows up
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
