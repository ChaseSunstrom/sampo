---
id: T-5474
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-22T00:00:38Z
updated: 2026-11-28T19:06:04Z
trigger: scorecard
trigger_key: 22ef85c2a4400f2b
---
# Scorecard: landed not shipped is past its bar
## Raw request
> Scorecard: landed not shipped is past its bar
> 
> landed not shipped reads 26.2 h against its bar of <= 2 h, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 90 commit(s), the oldest 26 h
> 
> Find what holds it there and move it: `sampo scorecard` prints every measure, its bar and its mark.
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
- 2026-11-22T00:00:38Z created
## Follow-ups captured
