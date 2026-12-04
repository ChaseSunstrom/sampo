---
id: T-4505
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-12T17:37:37Z
updated: 2026-11-12T17:37:37Z
---
# T-4487 residual: a file new to a lane, committed there after its audit with no recorded…
## Raw request
> T-4487 residual: a file new to a lane, committed there after its audit with no recorded touch (the main session editing a lane while another task is focused), does not make the audit stale; close it with the lane's own branch: the task's files are base..lane-branch-tip minus merged-in files, so its commits are told from main's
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
- 2026-11-12T17:37:37Z created
## Follow-ups captured
