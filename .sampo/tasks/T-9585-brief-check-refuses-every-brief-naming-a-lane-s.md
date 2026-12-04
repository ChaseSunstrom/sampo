---
id: T-9585
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T16:43:50Z
updated: 2026-12-01T22:07:26Z
asked: derived
base: b37b2120de0e0e6c327d70fbca8a9ecbab8b0fbc
base_tree: 6ea60e8e57e8ae708deb90a8fa2b84639d98428c
run_kept: ~/.claude/foreman.lanes/T-9585
resume_why: its builder stopped with nothing running in its lane for 1.3 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-12-01T18:28:20Z]
pilot_for: tip:ba0f32633bc0c7f0e07e5a85fbd78e41393dd788
review_tree: afeba6178e93
reviewed_tip: ba0f32633bc0c7f0e07e5a85fbd78e41393dd788
ptier: small
ptier_why: claimed S
accepted_tip: ba0f32633bc0c7f0e07e5a85fbd78e41393dd788
accepted_at: 1796155454.8
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:ba0f32633bc0c7f0e07e5a85fbd78e41393dd788
pilot_done_tip: ba0f32633bc0c7f0e07e5a85fbd78e41393dd788
pilot_done_at: 2026-12-01T20:04:17Z
lane_stop: merged 2026-12-01T21:16:51Z
verified: strong
---
# Brief check refuses every brief naming a lane's own ANDON.md (T-9044's fix, split out of blocked T-9049)
## Raw request
> Brief check refuses every brief naming a lane's own ANDON.md (T-9044's fix, split out of blocked T-9049)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a brief naming ANDON.md is not refused; a real missing repo file and plugin/ANDON.md still are — verify with `python3 plugin/tests/run.py test_lane_brief -k LaneFiles`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Add PER_LANE after lanes.ANDON and drop exact PER_LANE names in cited_missing; the T-9044 test from foreman/T-9049 goes in test_lane_brief.py
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_lane_brief -k per_lane_file` → ✗ exit 1 · run.py: no test matches test_lane_brief with -k per_lane_file (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 55e5b9214f67] [world c30dcdb9a4] (2026-12-01T16:44:56Z)
- `python3 plugin/tests/run.py test_lane_brief -k per_lane_file` → ✗ exit 1 · Ran 1 tests in 13.0s (1 jobs, 14 at a time; slowest: LaneFiles 1s; cpu 6.8 s) / FAILED (1 classes: test_lane_brief.LaneFiles) [ran] [tree 55e5b9214f67] [world c30dcdb9a4] (2026-12-01T16:44:56Z)
- `python3 plugin/tests/run.py test_lane_brief -k LaneFiles` → ✗ exit 1 · Ran 1 tests in 11.6s (1 jobs, 14 at a time; slowest: LaneFiles 1s; cpu 7.0 s) / FAILED (1 classes: test_lane_brief.LaneFiles) (start tree + this task's tests) [ran] [tree afeba6178e93] [world c30dcdb9a4] (2026-12-01T16:45:32Z)
- `python3 plugin/tests/run.py test_lane_brief -k LaneFiles` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 14 at a time; slowest: LaneFiles 1s; cpu 1.6 s) / OK [ran] [tree afeba6178e93] [world c30dcdb9a4] (2026-12-01T16:45:32Z)
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k LaneFiles` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: LaneFiles 0s; cpu 1.5 s) / OK [ran] [tree afeba6178e93] [world c30dcdb9a4] (2026-12-01T16:45:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree afeba6178e93] (2026-12-01T20:04:03Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree afeba6178e93] (2026-12-01T20:04:03Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k LaneFiles` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 14 at a time; slowest: LaneFiles 0s; cpu 1.8 s) / OK [ran] [tree afeb5705c621] [world c30dcdb9a4] (2026-12-01T21:17:32Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ba0f32633b)` → as recorded before the merge, after lane tip ba0f32633b [tree afeb5705c621] (2026-12-01T21:17:32Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ba0f32633b)` → as recorded before the merge, after lane tip ba0f32633b [tree afeb5705c621] (2026-12-01T21:17:32Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ba0f32633b)` → as recorded before the merge, after lane tip ba0f32633b [tree afeb5705c621] (2026-12-01T21:17:32Z)
## Log
- 2026-12-01T16:43:50Z created
- 2026-12-01T16:43:59Z lane: ~/.claude/foreman.lanes/T-9585 on foreman/T-9585
- 2026-12-01T21:16:51Z merged foreman/T-9585 in merge train
- 2026-12-01T21:17:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T21:17:46Z done
- 2026-12-01T21:17:46Z land: close commit pending
- 2026-12-01T22:07:22Z committed 68720306a6 (1 file)
- 2026-12-01T22:07:25Z land: close committed
- 2026-12-01T22:07:26Z lane removed: ~/.claude/foreman.lanes/T-9585
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lane_brief.py
