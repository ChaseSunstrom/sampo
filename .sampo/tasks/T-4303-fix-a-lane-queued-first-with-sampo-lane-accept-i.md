---
id: T-4303
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T16:46:55Z
updated: 2026-11-26T01:50:54Z
batched_in: T-6743
---
# FIX: a lane queued first with sampo lane accept is forgotten when the land restarts on…
## Raw request
> FIX: a lane queued first with sampo lane accept is forgotten when the land restarts on new code ('Restarting on new code: a train merged changes to Sampo's modules'): T-4288 was accepted and 'queued first in the running land', the land restarted after its first train, and the next train held seven other lanes and not T-4288; accepting it again queued it. The queue of accepted lanes must survive the land's restart (measured 2026-11-11, land.log lines 289-292).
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
- 2026-11-11T16:46:55Z created
- 2026-11-26T01:50:54Z batched into T-6743
## Follow-ups captured
