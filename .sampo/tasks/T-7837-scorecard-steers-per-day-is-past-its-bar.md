---
id: T-7837
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-29T03:00:09Z
updated: 2026-11-29T23:27:26Z
asked: derived
trigger: scorecard
trigger_key: 3992654aa80dc966
batched_in: T-8396
---
# Scorecard: steers per day is past its bar
## Raw request
> Scorecard: steers per day is past its bar
> 
> steers per day reads 19.4 /day against its bar of <= 3 /day, on 218 ticks in a row (research/direction.md section 8, the direction's measures). 136 avoidable of 260 read in 7 days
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
- 2026-11-29T03:00:09Z created
- 2026-11-29T23:27:26Z batched into T-8396
## Follow-ups captured
