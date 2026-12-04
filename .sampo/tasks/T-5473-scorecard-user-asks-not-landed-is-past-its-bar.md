---
id: T-5473
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-22T00:00:37Z
updated: 2026-11-28T19:06:04Z
trigger: scorecard
trigger_key: 9817a2bb04ed3ac6
done_in: T-6745
---
# Scorecard: user asks not landed is past its bar
## Raw request
> Scorecard: user asks not landed is past its bar
> 
> user asks not landed reads 920.4 h against its bar of <= 24 h, on 2 ticks in a row (research/direction.md section 8, the direction's measures). 458 ask(s), the oldest 920 h (K-A06E08)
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
- 2026-11-22T00:00:37Z created
- 2026-11-26T01:50:55Z batched into T-6745
- 2026-11-28T19:06:04Z done in T-6745 (batch)
## Follow-ups captured
