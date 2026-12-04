---
id: T-8011
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-29T11:17:17Z
updated: 2026-11-29T23:27:26Z
asked: derived
trigger: scorecard
trigger_key: 22ef85c2a4400f2b
batched_in: T-8396
---
# Scorecard: landed not shipped is past its bar
## Raw request
> Scorecard: landed not shipped is past its bar
> 
> landed not shipped reads 61.1 h against its bar of <= 2 h, on 50 ticks in a row (research/direction.md section 8, the direction's measures). 218 commit(s), the oldest 61 h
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
- 2026-11-29T11:17:17Z created
- 2026-11-29T23:27:26Z batched into T-8396
## Follow-ups captured
