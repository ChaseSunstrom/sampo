---
id: T-9980
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T08:57:43Z
updated: 2026-12-02T08:57:43Z
asked: derived
---
# FIX: The sentinel's 3 h bound (timeout / watchdog) does not reach gates that run in…
## Raw request
> FIX: The sentinel's 3 h bound (timeout / watchdog) does not reach gates that run in their own session (run_command start_new_session=True, core.py:3401): a wedged gate outlives the bound. Make the sentinel's gates die with its group, or kill them at the bound. (found in T-9933 audit)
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
- 2026-12-02T08:57:43Z created
## Follow-ups captured
