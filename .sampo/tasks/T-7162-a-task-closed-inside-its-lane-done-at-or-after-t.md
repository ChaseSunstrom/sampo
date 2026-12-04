---
id: T-7162
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T05:41:35Z
updated: 2026-11-30T04:44:07Z
asked: derived
done_in: T-8299
---
# A task closed inside its lane (done at or after the lane's last commit) still waits…
## Raw request
> PERF: a task closed inside its lane (done at or after the lane's last commit) still waits finished_lanes' 30 min quiet window before the land or the pilot will touch it; count the close as the return, as builder_returned and accepted_at already are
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
- 2026-11-27T05:41:35Z created
- 2026-11-29T23:25:29Z batched into T-8299
- 2026-11-30T04:44:07Z done in T-8299 (batch)
## Follow-ups captured
