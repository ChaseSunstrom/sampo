---
id: T-7181
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:11:09Z
updated: 2026-11-27T06:11:09Z
---
# STATE_NAMES 'wt' and 'lane' treat a draft worktree (<repo>.draft) as local, so writes…
## Raw request
> FIX: STATE_NAMES 'wt' and 'lane' treat a draft worktree (<repo>.draft) as local, so writes into it are never flagged (T-5033 adversary, verified). Drop them and place long.py's bench scratch explicitly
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
- 2026-11-27T06:11:09Z created
## Follow-ups captured
