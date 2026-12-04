---
id: T-7293
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T10:24:54Z
updated: 2026-11-29T23:27:44Z
asked: derived
inferred_deps: [T-7051]
inferred_why: T-7051: named in its request
batched_in: T-8411
---
# fm run --service on: two concurrent calls with different flags both pass the exists…
## Raw request
> FIX: fm run --service on: two concurrent calls with different flags both pass the exists check, and the last writer's flags land in the unit (serve.py:402-415); flock a per-project file around check, write and enable (found in T-7051 audit)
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
- 2026-11-27T10:24:54Z created
- 2026-11-29T23:27:44Z batched into T-8411
## Follow-ups captured
