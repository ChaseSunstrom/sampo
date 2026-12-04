---
id: T-7137
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T04:38:43Z
updated: 2026-11-30T04:00:11Z
asked: derived
done_in: T-8329
---
# The queue runner's lane resume sets resume_why but never clears it after the resume, so…
## Raw request
> FIX: the queue runner's lane resume sets resume_why but never clears it after the resume, so a later pass or prompt can carry a stale park reason; clear it once the resumed builder starts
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
- 2026-11-27T04:38:43Z created
- 2026-11-29T23:26:05Z batched into T-8329
- 2026-11-30T04:00:11Z done in T-8329 (batch)
## Follow-ups captured
