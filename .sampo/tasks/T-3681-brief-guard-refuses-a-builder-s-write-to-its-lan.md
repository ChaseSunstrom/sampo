---
id: T-3681
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T17:51:26Z
updated: 2026-11-26T01:50:06Z
batched_in: T-6652
---
# Brief guard refuses a builder's Write to its lane's git-ignored .fm-scratch/ before…
## Raw request
> Brief guard refuses a builder's Write to its lane's git-ignored .fm-scratch/ before sampo focus (13 blocks today, brief:path-py and path-md): the contract tells builders to put notes and sampo edit batches there. Mechanical fix: let the brief category pass writes under a lane worktree's .fm-scratch/ (confine already allows scratch); test in test_guard.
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
- 2026-11-07T17:51:26Z created
- 2026-11-26T01:50:06Z batched into T-6652
## Follow-ups captured
