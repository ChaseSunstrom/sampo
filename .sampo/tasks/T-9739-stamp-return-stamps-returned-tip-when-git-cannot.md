---
id: T-9739
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T23:36:35Z
updated: 2026-12-01T23:36:35Z
asked: derived
---
# _stamp_return stamps returned_tip "" when git cannot read the lane HEAD…
## Raw request
> FIX: _stamp_return stamps returned_tip "" when git cannot read the lane HEAD (lanes.return_tip returns "" on a timeout) and returns True, so the lane is never retried with its tip. Treat an empty tip on a lane with commits as not settled (ask again).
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
- 2026-12-01T23:36:35Z created
## Follow-ups captured
