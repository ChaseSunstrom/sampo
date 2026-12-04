---
id: T-6384
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T11:03:18Z
updated: 2026-11-26T01:50:12Z
asked: derived
batched_in: T-6663
---
# Leases on lane-local files (ANDON.md, lane-root scratch) block other sessions: T-6354's…
## Raw request
> Leases on lane-local files (ANDON.md, lane-root scratch) block other sessions: T-6354's builder writing its own ANDON.md took ANDON.md::* and refused session 0f3816a6's own lane ANDON.md. Never lease per-lane files; and 'sampo lease drop FILE' says 'Dropped 0' for a lease of this session under a non-active task (needed --force)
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
- 2026-11-25T11:03:18Z created
- 2026-11-26T01:50:12Z batched into T-6663
## Follow-ups captured
