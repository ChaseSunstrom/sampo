---
id: T-4574
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T16:57:42Z
updated: 2026-11-26T01:50:51Z
batched_in: T-6737
---
# FIX: a lane's file leases expire in about 12 to 16 minutes while a builder's one test…
## Raw request
> FIX: a lane's file leases expire in about 12 to 16 minutes while a builder's one test run can wait over an hour for a slot (6403 s on 2026-11-13, T-4571), so the leases lapse mid-wait; a lease should live while its lane's builder or test run is alive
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
- 2026-11-13T16:57:42Z created
- 2026-11-26T01:50:51Z batched into T-6737
## Follow-ups captured
