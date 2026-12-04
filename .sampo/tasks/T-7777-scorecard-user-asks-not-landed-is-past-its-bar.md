---
id: T-7777
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-29T00:11:03Z
updated: 2026-11-29T23:27:26Z
asked: derived
trigger: scorecard
trigger_key: 9817a2bb04ed3ac6
group: scorecard measures past their bars
batched_in: T-8396
---
# Scorecard: user asks not landed is past its bar
## Raw request
> Scorecard: user asks not landed is past its bar
> 
> user asks not landed reads 1,089 h against its bar of <= 24 h, on 218 ticks in a row (research/direction.md section 8, the direction's measures). 603 ask(s), the oldest 1089 h (K-A06E08)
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
- 2026-11-29T00:11:03Z created
- 2026-11-29T23:27:26Z batched into T-8396
## Follow-ups captured
