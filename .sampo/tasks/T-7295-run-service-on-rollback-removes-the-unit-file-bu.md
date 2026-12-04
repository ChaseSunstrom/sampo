---
id: T-7295
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T10:24:59Z
updated: 2026-11-29T23:27:44Z
asked: derived
inferred_deps: [T-7051]
inferred_why: T-7051: named in its request
batched_in: T-8411
---
# Run --service on rollback removes the unit file but not an enable symlink, leaving a…
## Raw request
> FIX: run --service on rollback removes the unit file but not an enable symlink, leaving a dangling wants link off cannot find (serve.py:419-423) (found in T-7051 audit)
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
- 2026-11-27T10:24:59Z created
- 2026-11-29T23:27:44Z batched into T-8411
## Follow-ups captured
