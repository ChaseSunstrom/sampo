---
id: T-9609
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T17:42:53Z
updated: 2026-12-01T17:42:53Z
asked: derived
inferred_deps: [T-9594]
inferred_why: T-9594: named in its request
---
# FIX: a requeued pending record whose HEAD run stopped at the shape pass (short) gets no…
## Raw request
> FIX: a requeued pending record whose HEAD run stopped at the shape pass (short) gets no narrowing or cover: it falls to per-record verify, the stall T-9594 fixed for full runs; the plain short branch's full-suite cover on a requeued tree needs a design (its tree lacks the reverts)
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
- 2026-12-01T17:42:53Z created
## Follow-ups captured
