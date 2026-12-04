---
id: T-7118
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T04:04:25Z
updated: 2026-11-29T23:26:56Z
asked: derived
batched_in: T-8371
---
# The Edit hook finds a lane's task by branch name, so an fm-resolver in its own worktree…
## Raw request
> FIX: the Edit hook finds a lane's task by branch name, so an fm-resolver in its own worktree branch (resolve/T-ID) is refused every edit ('no active task in lane'); a resolver branch should map to the lane's task, or resolvers can never resolve a conflict (seen on T-7053, 2026-11-26)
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
- 2026-11-27T04:04:25Z created
- 2026-11-29T23:26:56Z batched into T-8371
## Follow-ups captured
