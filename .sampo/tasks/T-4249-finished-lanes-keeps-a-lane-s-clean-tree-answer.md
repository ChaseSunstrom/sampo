---
id: T-4249
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T11:15:42Z
updated: 2026-12-03T07:54:00Z
---
# finished_lanes keeps a lane's 'clean tree' answer on (tip, index): deleting an untracked…
## Raw request
> finished_lanes keeps a lane's 'clean tree' answer on (tip, index): deleting an untracked file changes neither, so a lane whose stray file was removed stays 'not a finished lane' until its index changes (T-4247's lane, 2026-11-11); re-ask an untracked-only dirty tree after a short time, or key on the status digest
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
- 2026-11-11T11:15:42Z created
- 2026-12-03T07:54:00Z dropped: done on trunk: core.py finished_lanes re-reads a dirty tree every cycle; only a clean answer is kept on (tip, index) (core.py:10458-10462), so a removed stray file clears at the next 60 s refresh
## Follow-ups captured
