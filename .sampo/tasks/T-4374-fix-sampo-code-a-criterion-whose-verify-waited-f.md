---
id: T-4374
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T19:24:18Z
updated: 2026-11-26T01:50:56Z
batched_in: T-6746
---
# FIX: sampo code: a criterion whose verify waited for its task (T-4371: the guard's…
## Raw request
> FIX: sampo code: a criterion whose verify waited for its task (T-4371: the guard's no-task refusal at plan time) skips the 'already passes before any work' probe; run that probe for it right after the task is focused (the first baseline verify), and send an already-green one back to the planner or note it, as _start_task does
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
- 2026-11-11T19:24:18Z created
- 2026-11-26T01:50:56Z batched into T-6746
## Follow-ups captured
