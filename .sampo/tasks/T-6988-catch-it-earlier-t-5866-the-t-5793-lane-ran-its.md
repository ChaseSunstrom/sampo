---
id: T-6988
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-26T23:10:33Z
updated: 2026-11-29T23:26:49Z
asked: derived
batched_in: T-8366
---
# Catch it earlier (T-5866): The T-5793 lane ran its own tests and did not run…
## Raw request
> T-5866 (test_lane_land.StaleCheckStart: three tests red on trunk 5d98f2aaf: the land starts a real check instead of reading the stale one, so 'held: check red' and 'its FIX landed' never print) wasn't caught before it shipped: The T-5793 lane ran its own tests and did not run `test_lane_land -k StaleCheckStart`, whose tests pin the closure that broke. No gate catches a rebound name inside a function.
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
- 2026-11-26T23:10:33Z created
- 2026-11-29T23:26:49Z batched into T-8366
## Follow-ups captured
