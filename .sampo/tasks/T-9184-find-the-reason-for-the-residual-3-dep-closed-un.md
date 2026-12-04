---
id: T-9184
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T01:53:01Z
updated: 2026-12-03T17:38:37Z
asked: derived
---
# Find the reason for the residual 3 dep-closed unscoped tasks after the T-9048…
## Raw request
> FIX: find the reason for the residual 3 dep-closed unscoped tasks after the T-9048 batch-member fix; measure from a live planning pass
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
- 2026-12-01T01:53:01Z created
- 2026-12-03T17:38:37Z dropped: duplicate of T-9205: its intent MEDIUM serve.py:1486 is this finding (T-9048 reorders batch-host members, the residual dep-closed unscoped tasks stay unexplained)
## Follow-ups captured
