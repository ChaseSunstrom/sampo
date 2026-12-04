---
id: T-7565
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-28T03:21:18Z
updated: 2026-11-28T03:21:18Z
asked: derived
---
# py.py heal() opens x.heal.tmp with O_TRUNC and no O_NOFOLLOW: a symlink at the tmp path…
## Raw request
> SECURITY: py.py heal() opens x.heal.tmp with O_TRUNC and no O_NOFOLLOW: a symlink at the tmp path truncates its target (also py.py:167, control.py:83, core.py:4731, hooks.py:4723, lanepilot.py:648, live.py:1274 to check)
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
- 2026-11-28T03:21:18Z created
## Follow-ups captured
