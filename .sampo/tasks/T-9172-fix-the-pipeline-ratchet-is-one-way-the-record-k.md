---
id: T-9172
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T00:34:56Z
updated: 2026-12-01T00:34:56Z
asked: derived
---
# FIX: the pipeline ratchet is one-way (the record keeps the lower median), so one fast…
## Raw request
> FIX: the pipeline ratchet is one-way (the record keeps the lower median), so one fast run refuses every honest sampo change until pipeline_ratchet.json is removed. Give it a recovery: a rolling median of passes, or a verb that re-records. Refusal text now names the cause.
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
- 2026-12-01T00:34:56Z created
## Follow-ups captured
