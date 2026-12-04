---
id: T-8081
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T16:33:26Z
updated: 2026-11-29T23:27:30Z
asked: derived
batched_in: T-8399
---
# Two card exam runs read-modify-write exam.json unlocked, so one run can drop the other's…
## Raw request
> FIX: two card exam runs read-modify-write exam.json unlocked, so one run can drop the other's fail record and _ask stops skipping that model (the write itself is atomic now; T-6815 audit, LOW)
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
- 2026-11-29T16:33:26Z created
- 2026-11-29T23:27:30Z batched into T-8399
## Follow-ups captured
