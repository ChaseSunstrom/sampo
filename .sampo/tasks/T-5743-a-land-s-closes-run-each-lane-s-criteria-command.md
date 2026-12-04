---
id: T-5743
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:54Z
updated: 2026-11-26T01:50:14Z
batched_in: T-6667
---
# A land's closes run each lane's criteria commands on trunk serially (verify 80-370 s on…
## Raw request
> A land's closes run each lane's criteria commands on trunk serially (verify 80-370 s on some): a live land runs the landed lanes' verify commands N at a time before the serial finishes, so each finish reuses its pass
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
- 2026-11-22T08:14:54Z created
- 2026-11-26T01:50:14Z batched into T-6667
## Follow-ups captured
