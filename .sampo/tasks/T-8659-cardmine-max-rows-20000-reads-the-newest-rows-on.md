---
id: T-8659
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T06:37:05Z
updated: 2026-11-30T06:37:05Z
asked: derived
inferred_deps: [T-6815]
inferred_why: T-6815: named in its request
---
# Cardmine MAX_ROWS=20000 reads the newest rows only, so miss_count undercounts a longer…
## Raw request
> FIX: cardmine MAX_ROWS=20000 reads the newest rows only, so miss_count undercounts a longer period silently; say '(newest 20000 rows)' when the cap is hit (from T-6815 audit)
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
- 2026-11-30T06:37:05Z created
## Follow-ups captured
