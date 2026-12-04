---
id: T-5931
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T18:45:36Z
updated: 2026-11-29T12:19:20Z
asked: derived
done_in: T-6617
---
# test_lane_land.StaleCheckStart: 3 tests red on trunk (stale lane with a red check is…
## Raw request
> test_lane_land.StaleCheckStart: 3 tests red on trunk (stale lane with a red check is reported; check not started is not retried each poll; wait releases a close whose fix landed) — the land ends after 'held: check running' without waiting for the check (found by T-5912's builder on base 09b97174a)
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
- 2026-11-22T18:45:36Z created
- 2026-11-26T01:49:38Z batched into T-6617
- 2026-11-29T12:19:20Z done in T-6617 (batch)
## Follow-ups captured
