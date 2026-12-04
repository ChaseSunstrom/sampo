---
id: T-3636
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T09:04:56Z
updated: 2026-11-26T01:50:19Z
batched_in: T-6675
---
# The Ward resolves a relative path written from interpreter code against the main…
## Raw request
> FIX: the Ward resolves a relative path written from interpreter code against the main checkout, not the command's cwd: in lane foreman.lanes/T-3571 (task focused there), a python3 -I script editing a relative path was refused as ~/.claude/foreman/<path> with 'no active task in this project' (2026-11-07 03:0x); resolve against the command's effective cwd (a leading cd, or the session cwd) and use the lane's task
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
- 2026-11-07T09:04:56Z created
- 2026-11-26T01:50:19Z batched into T-6675
## Follow-ups captured
