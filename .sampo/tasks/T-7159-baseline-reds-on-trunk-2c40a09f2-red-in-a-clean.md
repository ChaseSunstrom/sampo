---
id: T-7159
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T05:41:30Z
updated: 2026-11-30T00:04:01Z
asked: derived
done_in: T-8390
---
# Baseline reds on trunk 2c40a09f2, red in a clean main checkout:…
## Raw request
> FIX: baseline reds on trunk 2c40a09f2, red in a clean main checkout: test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read, test_serve.DeadEndResume (c.plain turns builder's into builder s, so the _prompt assert at test_serve.py:716 fails)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T05:41:30Z created
- 2026-11-27T15:18:48Z still red on trunk b3cd7a959 (2026-11-27, run alone): RecoverAfterStop.test_a_lane_touched_after_the_return_or_whose_stamp_a_resume_cleared_is_left_alone, DerivedChangelog x2, Lanes lane_without_edit; also LaneStart.test_a_lock_timeout_in_the_lease_take_does_not_fail_the_start (TimeoutError after 31-42 s, alone too). T-7124 and T-7154 overlap this.
- 2026-11-29T23:27:19Z batched into T-8390
- 2026-11-30T00:04:01Z done in T-8390 (batch)
## Follow-ups captured
