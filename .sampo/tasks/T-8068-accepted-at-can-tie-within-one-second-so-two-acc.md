---
id: T-8068
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T16:06:34Z
updated: 2026-11-29T23:28:29Z
asked: derived
batched_in: T-8450
---
# accepted_at can tie within one second, so two accepts of one lane in the same second can…
## Raw request
> FIX: accepted_at can tie within one second, so two accepts of one lane in the same second can order wrong (builder's note on T-5362 follow-up 4, unreproduced); prove with a same-second accept pair first, then fix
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
- 2026-11-29T16:06:34Z created
- 2026-11-29T23:28:29Z batched into T-8450
## Follow-ups captured
