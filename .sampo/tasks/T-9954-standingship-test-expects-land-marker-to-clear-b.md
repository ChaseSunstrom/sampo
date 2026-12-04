---
id: T-9954
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T08:21:50Z
updated: 2026-12-03T17:45:25Z
asked: derived
---
# StandingShip test expects _land_marker to clear both FOREMAN_ and SAMPO_ spellings; it…
## Raw request
> FIX: StandingShip test expects _land_marker to clear both FOREMAN_ and SAMPO_ spellings; it pops only the FOREMAN_ name (test_the_marker_is_taken_in_both_spellings..., fails at c2455ed611 too)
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
- 2026-12-02T08:21:50Z created
- 2026-12-03T17:45:25Z dropped: done on trunk: release.py:82-87 _land_marker pops both FOREMAN_ and SAMPO_ spellings (LAND_SHIP_ENV_NAMES); test_train.StandingShip passes alone (23 tests OK)
## Follow-ups captured
