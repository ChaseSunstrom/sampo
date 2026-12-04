---
id: T-8105
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T17:14:19Z
updated: 2026-11-29T23:26:56Z
asked: derived
batched_in: T-8371
---
# Lane brief, resume and recover refuse in a circle for a blocked lane with no recorded…
## Raw request
> FIX: lane brief, resume and recover refuse in a circle for a blocked lane with no recorded builder process (T-6357: brief says resume first, resume says builder not known stopped (no process recorded), recover says no lane to recover, brief starts a builder); a lane whose worktree no process uses and whose builder has no recorded process should resume without --force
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
- 2026-11-29T17:14:19Z created
- 2026-11-29T23:26:56Z batched into T-8371
## Follow-ups captured
