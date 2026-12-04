---
id: T-7748
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-28T20:00:18Z
updated: 2026-11-29T23:27:26Z
asked: derived
trigger: scorecard
trigger_key: a60b6c377b300ca3
group: scorecard measures past their bars
batched_in: T-8396
---
# Scorecard: agent CPU share is past its bar
## Raw request
> Scorecard: agent CPU share is past its bar
> 
> agent CPU share reads 70.3 % against its bar of <= 10 %, on 74 ticks in a row (research/direction.md section 8, the direction's measures). 70.3% of the machine's 16 cores now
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
- 2026-11-28T20:00:18Z created
- 2026-11-29T23:27:26Z batched into T-8396
## Follow-ups captured
