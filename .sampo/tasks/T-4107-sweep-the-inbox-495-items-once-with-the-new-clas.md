---
id: T-4107
type: CLEAN
tier: M
status: captured
priority: normal
scope: []
depends_on: [T-4106]
source: user
created: 2026-11-10T14:07:55Z
updated: 2026-11-10T14:08:01Z
---
# Sweep the inbox (495 items) once with the new classifier: each item joins a task,…
## Raw request
> CLEAN: Sweep the inbox (495 items) once with the new classifier: each item joins a task, merges, drops as a duplicate or done, or stays, with a log line per change and one summary of what moved
> DONE-WHEN: the inbox holds only distinct, still-wanted work, and the summary lists every item that moved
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
- 2026-11-10T14:07:55Z created
- 2026-11-10T14:08:01Z set depends_on=['T-4106']
## Follow-ups captured
