---
id: T-7114
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T03:57:51Z
updated: 2026-12-03T17:58:34Z
asked: derived
---
# A planned-but-blocked head leaves the free slots unplanned: _run_pool plans only a head…
## Raw request
> A planned-but-blocked head leaves the free slots unplanned: _run_pool plans only a head not yet in planned, so once a head is scoped but waits on a lane conflict, the next unscoped queued tasks are not planned this run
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
- 2026-11-27T03:57:51Z created
- 2026-12-03T17:58:34Z dropped: done on trunk: serve.py _plan_backlog (line 1864) plans the next queued S/M/L tasks beside a blocked head, and T-7190 (serve.py:645) lets a head no lane takes yield to the next
## Follow-ups captured
