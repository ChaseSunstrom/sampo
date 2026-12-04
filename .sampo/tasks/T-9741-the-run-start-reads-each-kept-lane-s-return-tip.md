---
id: T-9741
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:16:17Z
updated: 2026-12-02T00:16:17Z
asked: derived
---
# The run start reads each kept lane's return tip with git (one call per kept lane with…
## Raw request
> PERF: the run start reads each kept lane's return tip with git (one call per kept lane with work, about 59 with 59 held lanes) and the non-resume clear waits LOCK_WAIT; measure, then skip unchanged lanes or batch the reads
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
- 2026-12-02T00:16:17Z created
## Follow-ups captured
