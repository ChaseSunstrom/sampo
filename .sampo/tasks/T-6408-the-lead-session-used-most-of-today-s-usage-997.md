---
id: T-6408
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T13:59:00Z
updated: 2026-11-26T01:51:26Z
asked: derived
batched_in: T-6802
---
# The lead session used most of today's usage: 997 turns in 24 h re-reading a median 180k…
## Raw request
> PERF: the lead session used most of today's usage: 997 turns in 24 h re-reading a median 180k context each (~26M input-equivalent), 908 of them started by its own tool results. The keeper compacts or hands off the lead well before 180k (target under ~60k per turn), and the lead's chores go to scripts so one wake is one call; sampo cost --lead reports the before/after.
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
- 2026-11-25T13:59:00Z created
- 2026-11-26T01:51:26Z batched into T-6802
## Follow-ups captured
