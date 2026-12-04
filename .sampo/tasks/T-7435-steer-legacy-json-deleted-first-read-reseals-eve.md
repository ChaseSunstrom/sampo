---
id: T-7435
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T18:52:07Z
updated: 2026-11-29T23:25:47Z
asked: derived
inferred_deps: [T-4845]
inferred_why: T-4845: named in its request
batched_in: T-8314
---
# steer-legacy.json deleted → first read reseals every pre-2026-11-17 steer row, quoted or…
## Raw request
> SECURITY: steer-legacy.json deleted → first read reseals every pre-2026-11-17 steer row, quoted or not; fail closed on a missing seal (signed marker in the ledger). Found by T-4845 review (adversary)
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
- 2026-11-27T18:52:07Z created
- 2026-11-29T23:25:47Z batched into T-8314
## Follow-ups captured
