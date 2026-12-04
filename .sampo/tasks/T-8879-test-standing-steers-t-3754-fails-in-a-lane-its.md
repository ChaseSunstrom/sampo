---
id: T-8879
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T16:09:05Z
updated: 2026-12-03T17:35:39Z
asked: derived
---
# test_standing_steers T-3754 fails in a lane: its sampo decide call runs in a scratch…
## Raw request
> FIX: test_standing_steers T-3754 fails in a lane: its sampo decide call runs in a scratch home with no -p, and sampo says not in a Sampo project (also red at HEAD 748afa9196)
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
- 2026-11-30T16:09:05Z created
- 2026-12-03T17:35:39Z dropped: stale: test_standing_steers T-3754 now makes a scratch project (sampo init in the scratch home, test_standing_steers.py:74-76, trunk a839afdf9a T-8892); passes on trunk alone (1 test OK)
## Follow-ups captured
