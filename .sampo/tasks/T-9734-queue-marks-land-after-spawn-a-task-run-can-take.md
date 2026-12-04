---
id: T-9734
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T23:31:10Z
updated: 2026-12-01T23:31:10Z
asked: derived
---
# Queue marks land after spawn: a --task run can take the task lock between…
## Raw request
> FIX: queue marks land after spawn: a --task run can take the task lock between serve._task_held and serve._queue_mark, and _queue_mark returns silently on BlockingIOError, so queue and run work one task. Take the mark before the spawn and refuse on failure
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
- 2026-12-01T23:31:10Z created
## Follow-ups captured
