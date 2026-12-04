---
id: T-7294
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T10:24:57Z
updated: 2026-11-29T23:27:44Z
asked: derived
inferred_deps: [T-7051]
inferred_why: T-7051: named in its request
batched_in: T-8411
---
# A run unit start waiting on a manual run's lock has no upper bound and reads as active…
## Raw request
> FIX: a run unit start waiting on a manual run's lock has no upper bound and reads as active the whole wait (serve.py:1945-1947) (found in T-7051 audit)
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
- 2026-11-27T10:24:57Z created
- 2026-11-29T23:27:44Z batched into T-8411
## Follow-ups captured
