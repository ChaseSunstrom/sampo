---
id: T-5701
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T06:20:58Z
updated: 2026-11-22T06:20:58Z
---
# train._check_alive reads a stored check_ticks of 0 as known, so a dead pid reads alive…
## Raw request
> train._check_alive reads a stored check_ticks of 0 as known, so a dead pid reads alive and stop_check could signal a reused pid (T-4286 close review): store None for 0 or treat 0 as unknown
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
- 2026-11-22T06:20:58Z created
## Follow-ups captured
