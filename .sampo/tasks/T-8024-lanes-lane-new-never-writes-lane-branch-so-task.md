---
id: T-8024
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T12:34:42Z
updated: 2026-11-30T03:17:49Z
asked: derived
done_in: T-8276
---
# lanes.lane_new never writes lane_branch, so task_root (prove, evidence) falls back to…
## Raw request
> FIX: lanes.lane_new never writes lane_branch, so task_root (prove, evidence) falls back to the main checkout and records trunk's result as the lane's (T-7922, T-8015, T-8020 lacked it). lane_new's give() sets lane_branch=branch; task_root falls back to foreman/<id> when lane is set and lane_branch is missing, like lanes.py's other readers; test in test_lanes next to the T-5517 task_root test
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
- 2026-11-29T12:34:42Z created
- 2026-11-29T23:25:04Z batched into T-8276
- 2026-11-30T03:17:49Z done in T-8276 (batch)
## Follow-ups captured
