---
id: T-5694
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T06:20:56Z
updated: 2026-11-29T23:25:21Z
batched_in: T-8292
---
# Merge train drops one culprit per round: train 5 (42 lanes) spent 7 h because each red…
## Raw request
> Merge train drops one culprit per round: train 5 (42 lanes) spent 7 h because each red round bisects to the first lane red in any failing class, drops it, rebuilds and reruns the confirm gate; bisect every failing class at once (each probe's failing set narrows every class's interval) and drop all culprits in one round, one confirm gate for all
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
- 2026-11-22T06:20:56Z created
- 2026-11-29T23:25:21Z batched into T-8292
## Follow-ups captured
