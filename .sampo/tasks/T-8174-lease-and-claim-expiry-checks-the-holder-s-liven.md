---
id: T-8174
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-29T18:56:33Z
updated: 2026-11-29T23:28:37Z
asked: verbatim
batched_in: T-8458
---
# Lease and claim expiry checks the holder's liveness (pid plus start time), not the clock…
## Raw request
> SECURITY: lease and claim expiry checks the holder's liveness (pid plus start time), not the clock alone (bus.py:18, claims.py:40-45); a stale index.lock is removed only when no live git process holds it
> CONTEXT: from research brainstorm-20261129 (five recon reports, 2026-11-29); file:line cites in the note. Already tracked and skipped: Rust fast path T-8065, oversize briefs T-8158, speculative trains T-5934, large-file sharing T-8029, stacked lanes T-4460, one reviewer child T-6045, verified findings T-7491, fix-round reconcile T-7087, untrusted resolver text T-5724.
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
- 2026-11-29T18:56:33Z created
- 2026-11-29T23:28:37Z batched into T-8458
## Follow-ups captured
