---
id: T-5550
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-22T04:00:05Z
updated: 2026-11-28T19:06:04Z
trigger: scorecard
trigger_key: 3992654aa80dc966
done_in: T-6745
---
# Scorecard: steers per day is past its bar
## Raw request
> Scorecard: steers per day is past its bar
> 
> steers per day reads 3.6 /day against its bar of <= 3 /day, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 25 avoidable of 56 read in 7 days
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
- 2026-11-22T04:00:05Z created
- 2026-11-26T01:50:55Z batched into T-6745
- 2026-11-28T19:06:04Z done in T-6745 (batch)
## Follow-ups captured
