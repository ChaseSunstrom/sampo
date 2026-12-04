---
id: T-8503
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T02:08:07Z
updated: 2026-12-03T07:44:17Z
asked: derived
inferred_deps: [T-8486]
inferred_why: T-8486: named in its request
---
# FIX: test_lanes BriefOversizeRefused and LaneRecovery.test_next_in_full_autonomy fail on…
## Raw request
> FIX: test_lanes BriefOversizeRefused and LaneRecovery.test_next_in_full_autonomy fail on the base commit too: the oversize refusal leaves the stale brief (T-8486 area)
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
- 2026-11-30T02:08:07Z created
- 2026-12-03T07:44:17Z dropped: stale: test_lanes BriefOversizeRefused and LaneRecovery.test_next_in_full_autonomy pass on trunk now (pytest -k run, 3 passed with T-8504's test)
## Follow-ups captured
