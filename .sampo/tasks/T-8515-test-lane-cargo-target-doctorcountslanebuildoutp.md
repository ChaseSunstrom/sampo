---
id: T-8515
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T02:20:04Z
updated: 2026-12-03T17:34:10Z
asked: derived
inferred_deps: [T-4002]
inferred_why: T-4002: named in its request
---
# test_lane_cargo_target DoctorCountsLaneBuildOutput is red on trunk: the doctor's detail…
## Raw request
> FIX: test_lane_cargo_target DoctorCountsLaneBuildOutput is red on trunk: the doctor's detail no longer says 'done lane T-4002 1.2 MB' for a finished lane's target (test_a_finished_lane_is_counted_once_as_the_lane)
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
- 2026-11-30T02:20:04Z created
- 2026-12-03T17:34:10Z dropped: stale: test_lane_cargo_target (incl. DoctorCountsLaneBuildOutput) passes on trunk now, 30 tests OK
## Follow-ups captured
