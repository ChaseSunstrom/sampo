---
id: T-5883
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T16:19:41Z
updated: 2026-11-26T00:05:53Z
asked: derived
builder_model: sonnet
base: ae42252a967396129684a9827c6142bac9b445a9
base_tree: bf1745c7d473165bbe0fb755c701e22f65c4cc37
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T16:20:32Z
plan0_scope: []
builder_returned: 2026-11-22T16:33:02Z
pilot_for: 2026-11-22T16:33:02Z
lane_stop: merged 2026-11-22T17:54:36Z
review_tree: c9f5a6445eb6
reviewed_tip: 1ce90fee64466d3af4ab330279b7cc4d57b06787
ptier: risky
ptier_why: hook, guard, schema or migration path: plugin/protocols.json
verified: strong
---
# Land summary miscounts: 'Land: 74 lane(s) landed in 1 train(s)' after a 7-lane train (10:14:47 land.log, after the 10:05 restart)
## Raw request
> Land summary miscounts: 'Land: 74 lane(s) landed in 1 train(s)' after a 7-lane train (10:14:47 land.log, after the 10:05 restart)
## Interpretation
land.log 10:14:47: Train 1: 7 lane(s), gate 6.5 min, but the summary line said 74 landed in 1 train. Likely counts the ledger since an earlier land start across exec restarts, or counts express/queued lanes. A wrong summary misleads every status read.
## Assumptions (confidence)
## Acceptance criteria
- [x] the Land summary's landed count equals the sum of its trains' lanes, also after an exec restart carries state over — verify with `python3 plugin/tests/run.py test_lane_land -k SummaryCount`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red test reproducing a restart-carried land whose summary counts lanes from before the restart
2. [x] count only this run's trains (or label the carried total separately)
## Resume here
## Docs impact
none: an internal summary line, no doc names it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k SummaryCount 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 5.5s (1 jobs, 16 at a time; slowest: SummaryCount 0s; cpu 4.6 s) / FAILED (1 classes: test_lane_land.SummaryCount) [ran] [tree bf7822a74365] [world c30dcdb9a4] (2026-11-22T16:21:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k SummaryCount 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 51.3s (1 jobs, 16 at a time; slowest: SummaryCount 25s; cpu 13.5 s) / FAILED (1 classes: test_lane_land.SummaryCount) [ran] [tree 457603c0b285] [world c30dcdb9a4] (2026-11-22T16:22:14Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k SummaryCount` → ✗ exit 1 · Ran 2 tests in 34.6s (1 jobs, 16 at a time; slowest: SummaryCount 17s; cpu 13.0 s) / FAILED (1 classes: test_lane_land.SummaryCount) [ran] [tree 00e12536c639] [world c30dcdb9a4] (2026-11-22T16:22:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k SummaryCount 2>&1 | grep -B5 -A12 "Error"` → ✗ exit 1 · Ran 2 tests in 17.695s / FAILED (failures=1) [ran] [tree 00e12536c639] [world c30dcdb9a4] (2026-11-22T16:23:42Z)
- (step 1) `python3 plugin/tests/run.py test_lane_land -k SummaryCount` → exit 0 · Ran 2 tests in 24.2s (1 jobs, 16 at a time; slowest: SummaryCount 23s; cpu 13.4 s) / OK [ran] [tree c9f5a6445eb6] [world c30dcdb9a4] (2026-11-22T16:26:06Z)
- (step 2) `python3 plugin/tests/run.py test_lane_land -k StopReason` → exit 0 · Ran 8 tests in 10.5s (8 jobs, 16 at a time; slowest: StopReason.test_stop_reason_a_stop_lets_this_lands_merged_closes_finish_and_names_the_leftovers 9s, StopReason.test_stop_reason_is_printed_at_once_and_no_leftover_is_queued 6s, StopReason.test_stop_reason_a_train_refused_only_by_a_close_holding_trunk_is_tried_again 2s; cpu 15.1 s) / OK [ran] [tree c9f5a6445eb6] [world c30dcdb9a4] (2026-11-22T16:26:17Z)
- `python3 plugin/tests/run.py test_lane_land -k SummaryCount` → ✗ exit 1 · Ran 2 tests in 48.0s (1 jobs, 16 at a time; slowest: SummaryCount 20s; cpu 17.1 s) / FAILED (1 classes: test_lane_land.SummaryCount) (start tree + this task's tests) [ran] [tree c9f5a6445eb6] [world c30dcdb9a4] (2026-11-22T16:27:27Z)
- `python3 plugin/tests/run.py test_lane_land -k SummaryCount` → exit 0 · Ran 2 tests in 17.5s (1 jobs, 16 at a time; slowest: SummaryCount 16s; cpu 12.7 s) / OK [ran] [tree c9f5a6445eb6] [world c30dcdb9a4] (2026-11-22T16:27:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c9f5a6445eb6] (2026-11-25T23:51:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c9f5a6445eb6] (2026-11-25T23:51:24Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_land -k SummaryCount` → exit 0 · Ran 2 tests in 12.8s (2 jobs, 16 at a time; slowest: SummaryCount.test_summary_count_equals_the_trains_lanes_when_merged_open_lanes_were_carried_in 12s, SummaryCount.test_summary_count_with_only_carried_lanes_names_no_train_landing 5s; cpu 12.9 s) / OK [ran] [tree c9fe8cb68d4d] [world c30dcdb9a4] (2026-11-26T00:05:29Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1ce90fee6)` → as recorded before the merge, after lane tip 1ce90fee6 [tree c9fe8cb68d4d] (2026-11-26T00:05:29Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1ce90fee6)` → as recorded before the merge, after lane tip 1ce90fee6 [tree c9fe8cb68d4d] (2026-11-26T00:05:29Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1ce90fee6)` → as recorded before the merge, after lane tip 1ce90fee6 [tree c9fe8cb68d4d] (2026-11-26T00:05:29Z)
## Log
- 2026-11-22T16:19:41Z created
- 2026-11-22T16:19:46Z set priority=urgent
- 2026-11-22T16:20:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5883.builder.md
- 2026-11-22T16:20:32Z focused
- 2026-11-22T16:20:32Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T16:33:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T17:54:36Z merged worktree-agent-a245443bc3622d91d in merge train
- 2026-11-26T00:05:37Z done
- 2026-11-26T00:05:37Z land: close commit pending
- 2026-11-26T00:05:51Z committed 55710a446 (1 file)
- 2026-11-26T00:05:53Z land: close committed
- 2026-11-26T00:05:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a245443bc3622d91d
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5857 [PERFORMANCE M, active, 2 steps] Live land: express lanes lead one train with the ordinary lanes instead of a train of their own (ordinary lanes starved behind si…
- T-5534 [PERFORMANCE S, dropped, 3 steps] Express lanes at the head of a land train together as one batch, not one train each: six…
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- decision 2026-11-22: Hold T-5501 (agent rename) unaccepted until the land queue drains, then land it alone and restart sessions
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
## Close fields
CHANGELOG: The Land summary counts only the lanes its own trains landed and names the lanes merged before the run apart, so a 7-lane train after a restart no longer reads "74 lane(s) landed" (T-5883).
TITLE: Land summary counts only this run's trains' lanes (T-5883)
LESSON: A summary count must come from the same list its detail rows come from, and a list seeded with carried-in state needs the carried part kept apart. Check a new result key against the function's local names before adding it.
NUMBERS: none: a label fix, no metric moves
DOCS: none: an internal summary line, no doc names it
WHY-NOT-CAUGHT: no test compared the summary's landed count with its Train rows after a restart carried merged lanes in; SummaryCount now does.
## Measurements
none: a label fix, no metric moves
## Why not caught
no test compared the summary's landed count with its Train rows after a restart carried merged lanes in; SummaryCount now does.
## Lessons
- A summary count must come from the same list its detail rows come from, and a list seeded with carried-in state needs the carried part kept apart. Check a new result key against the function's local names before adding it.
