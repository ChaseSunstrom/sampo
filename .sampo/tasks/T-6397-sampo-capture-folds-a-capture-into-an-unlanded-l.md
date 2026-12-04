---
id: T-6397
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T12:53:06Z
updated: 2026-11-26T01:51:05Z
asked: derived
batched_in: T-6763
---
# Sampo capture folds a capture into an unlanded lane's next fix round whenever its text…
## Raw request
> FIX: sampo capture folds a capture into an unlanded lane's next fix round whenever its text names that task, even when the task is only cited as an example, so a general feature became a T-N follow-up (2026-11-25). Fold only when the capture is about that task's own change (its files or its criteria), else file it.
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
- 2026-11-25T12:53:06Z created
- 2026-11-26T01:51:05Z batched into T-6763
## Follow-ups captured
