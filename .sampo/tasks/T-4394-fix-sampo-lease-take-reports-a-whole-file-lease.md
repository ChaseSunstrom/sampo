---
id: T-4394
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T21:13:20Z
updated: 2026-11-26T01:50:51Z
batched_in: T-6737
---
# FIX: sampo lease take reports a whole-file lease (T-4386's builder on smith.py, shown…
## Raw request
> FIX: sampo lease take reports a whole-file lease (T-4386's builder on smith.py, shown under the main session id) to a second builder editing other functions of the same file, so the second must take it with --warn; a builder's lease should be taken at the symbol level and shown under the builder, and a lane has no verb to wait on its own background job (noticed by T-4387's builder)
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
- 2026-11-11T21:13:20Z created
- 2026-11-26T01:50:51Z batched into T-6737
## Follow-ups captured
