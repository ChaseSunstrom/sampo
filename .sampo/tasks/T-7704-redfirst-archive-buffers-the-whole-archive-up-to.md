---
id: T-7704
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T14:43:27Z
updated: 2026-11-28T14:43:27Z
asked: derived
---
# redfirst._archive buffers the whole archive (up to ~264 MB) then copies it with bytes();…
## Raw request
> PERF: redfirst._archive buffers the whole archive (up to ~264 MB) then copies it with bytes(); spool to a tempfile or stream into tarfile so _cross and _return_shape hold no whole copy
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
- 2026-11-28T14:43:27Z created
## Follow-ups captured
