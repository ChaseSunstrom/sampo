---
id: T-8733
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T08:31:29Z
updated: 2026-12-03T17:52:54Z
asked: derived
---
# Outcome census: function cardgap.kind_problem is no caller on the default path: wire it in (who should reach it, when) or retire it
## Raw request
> Outcome census: function cardgap.kind_problem is no caller on the default path: wire it in (who should reach it, when) or retire it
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
- 2026-11-30T08:31:29Z created
- 2026-12-03T17:52:54Z dropped: duplicate of T-8729: kind_problem is an internal callee of cardgap.carded_kinds; wiring carded_kinds in makes it reachable
## Follow-ups captured
