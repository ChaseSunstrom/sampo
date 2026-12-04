---
id: T-9187
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T02:02:49Z
updated: 2026-12-03T17:38:33Z
asked: derived
---
# A train batch whose changed files no hook loads skips the pipeline ratchet…
## Raw request
> FIX: a train batch whose changed files no hook loads skips the pipeline ratchet (timing=False), so a serve.py-only merge is never timed; keep timing=False's dry-run and sweep behaviour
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
- 2026-12-01T02:02:49Z created
- 2026-12-03T17:38:33Z dropped: duplicate of T-9199: its adversary MEDIUM selfgate.py:850 is this exact finding (timing=False when timing_due is false skips the pipeline ratchet)
## Follow-ups captured
