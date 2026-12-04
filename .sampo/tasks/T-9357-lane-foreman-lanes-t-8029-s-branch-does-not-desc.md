---
id: T-9357
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T09:17:23Z
updated: 2026-12-03T17:39:49Z
asked: derived
---
# Lane foreman.lanes/T-8029's branch does not descend from its start point 6be4c36a7: its…
## Raw request
> lane foreman.lanes/T-8029's branch does not descend from its start point 6be4c36a7: its diff vs the start point reverts T-7853 in shadow.py and trims test_local_shadow/test_plan_gate
> (a follow-up captured on T-7362)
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
- 2026-12-01T09:17:23Z created
- 2026-12-03T17:39:49Z dropped: stale: T-8029 merged (97599c6fb4) and trunk shadow.py still holds the T-7853 cleanup (lines 221, 471, 482); the lane branch is gone
## Follow-ups captured
