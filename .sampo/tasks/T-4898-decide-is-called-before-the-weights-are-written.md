---
id: T-4898
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T11:32:58Z
updated: 2026-11-26T01:50:42Z
inferred_deps: [T-2981]
inferred_why: T-2981: named in its request
batched_in: T-6720
---
# decide` is called before the weights are written in `wardhead.run`, so a crash between…
## Raw request
> decide` is called before the weights are written in `wardhead.run`, so a crash between them leaves a live decision row with no weights file; worth a task
> (noticed by an agent; research T-2981-review)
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
- 2026-11-17T11:32:58Z created
- 2026-11-26T01:50:42Z batched into T-6720
## Follow-ups captured
