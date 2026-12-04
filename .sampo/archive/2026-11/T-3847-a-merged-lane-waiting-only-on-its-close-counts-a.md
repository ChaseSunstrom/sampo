---
id: T-3847
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T05:18:31Z
updated: 2026-11-08T09:07:54Z
base: ff58bfa51170c941210b907c7cb2fe532420f307
base_tree: 6b89feb4d2cf4cd4b0a60c540c4b0c0cb9ee8e59
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-08T05:18:38Z
plan0_scope: []
lane_stop: merged 2026-11-08T09:05:56Z
verified: ok
lane_verified: 99e366aaa5f6004c7d5ba8899194fbc78d1e138b
---
# A merged lane waiting only on its close counts against neither the builder cap nor UNMERGED_MAX: 22 'unmerged' lanes, most of them merged and open after a hand close, refused every builder on 2026-11-08
## Raw request
> A merged lane waiting only on its close counts against neither the builder cap nor UNMERGED_MAX: 22 'unmerged' lanes, most of them merged and open after a hand close, refused every builder on 2026-11-08
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] builder lanes merged but open count as neither working nor waiting, so they never refuse a new builder lane — verify with `nice -n 10 python3 plugin/tests/run.py test_lanes -k merged_lane_holds_no_slot`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] lanes._slots and the hooks' builder-slot check leave out lanes whose stop is merged; test
## Resume here
## Docs impact
none: the lane slot count, described in its docstring
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lanes -k merged_lane_holds_no_slot` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: Lanes 0s) / OK [ran] [tree ecbc6c51afab] [world 3c28630d6b] (2026-11-08T05:25:03Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_lanes test_hooks` → exit 0 · Ran 283 tests in 19.7s (277 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 5s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s, Land 4s); 279 more green i [ran] [tree ecbc6c51afab] [world 3c28630d6b] (2026-11-08T05:25:23Z)
- (audit self) `diff read whole: both counters (lanes._slots for the cap and UNMERGED_MAX, the hooks' builder-slot check) leave out a lane whose lane_stop is merged; a parked, conflicted or refused lane still counts; the land closes merged lanes or leaves them for a hand close, and neither needs a builder slot; 519 lanes and hooks tests green` → no issues [tree ecbc6c51afab] (2026-11-08T05:25:24Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_lanes -k merged_lane_holds_no_slot` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.7 s) / OK [ran] [tree 33f06fbba03c] [world 3c28630d6b] (2026-11-08T09:07:15Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fa95c9773)` → as recorded before the merge, after lane tip fa95c9773 [tree 33f06fbba03c] (2026-11-08T09:07:15Z)
## Log
- 2026-11-08T05:18:31Z created
- 2026-11-08T05:18:32Z lane: ~/.claude/foreman.lanes/T-3847 on foreman/T-3847
- 2026-11-08T05:18:38Z focused
- 2026-11-08T05:18:38Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-08T09:05:56Z merged foreman/T-3847 in merge train
- 2026-11-08T09:07:25Z done
- 2026-11-08T09:07:27Z committed 94b2de197 (1 file)
- 2026-11-08T09:07:29Z lane removed: ~/.claude/foreman.lanes/T-3847
- 2026-11-08T09:07:54Z verified: the full suite is green on 37fc1977f, which contains 99e366aaa
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2104 [FEATURE M, done, 5 steps] fm genesis drift/sweep — gen-0 MUST/NEVER drift check with a cold read, the §7 sweep in… — lesson: Never write a literal triple backtic…
- T-3135 [FIX S, done, 2 steps] The builder cap counts builders still working, not finished lanes waiting on a merge; unmerged finished lanes get their own larger cap, so …
- T-2267 [FEATURE S, done, 1 steps] fm task finish for a lane-merged task runs the always-on budget checks (test_doctor… — lesson: A folder link heuristic tuned on one rep…
- decision 2026-10-31: [cites: user steer 2026-10-31: run the remaining independent missions in parallel lanes] Parallel Missions 5-8 (user steer 2026-10-31): fm lane refu…
## Regression test
test_lanes Lanes.test_a_merged_lane_holds_no_slot_while_it_waits_for_its_close failed in this lane before the change (_slots gave ([], ['T-0001', 'T-0002'])), green after.
## Close fields
CHANGELOG: A lane that has merged and waits only for its close no longer counts as an unmerged lane or a busy builder, so a backlog of hand closes stops refusing every new builder (22 did on 2026-11-08) (T-3847)
TITLE: Merged lanes waiting for a close hold no builder slot (T-3847)
LESSON: A capacity cap should count what holds the resource; a lane already merged holds nothing a builder needs.
DOCS: none: the lane slot count, described in its docstring
## Lessons
- A capacity cap should count what holds the resource; a lane already merged holds nothing a builder needs.
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
