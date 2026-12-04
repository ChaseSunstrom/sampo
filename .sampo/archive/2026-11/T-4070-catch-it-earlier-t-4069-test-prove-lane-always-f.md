---
id: T-4070
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T10:24:26Z
updated: 2026-11-09T10:25:26Z
---
# Catch it earlier (T-4069): test_prove_lane always focused its task, so a start point…
## Raw request
> T-4069 (FIX: a lane task whose focus kept no start point gets it recorded late at the lane's HEAD, so prove carries no test file onto the start tree (T-4056, T-4058 both had to hand-record red→green); record the lane's fork point from the main checkout instead) wasn't caught before it shipped: test_prove_lane always focused its task, so a start point recorded late was never proved in a lane; the new test drops it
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
- 2026-11-09T10:24:26Z created
- 2026-11-09T10:25:26Z dropped: duplicate: T-4069's catch landed with it (test_prove_lane's late start point test)
## Follow-ups captured
