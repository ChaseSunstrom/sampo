---
id: T-8655
type: FIX
tier: L
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T06:34:46Z
updated: 2026-12-03T18:06:17Z
asked: derived
---
# test_lane_train's four map and live-shape classes are red on trunk: a both-sides rewrite…
## Raw request
> FIX: test_lane_train's four map and live-shape classes are red on trunk: a both-sides rewrite of one docs/map entry is refused as a twin (T-6457/T-6754 _twinned in _union_map), where the T-4375/T-5472 tests expect both lines kept; decide which rule stands and align the tests or the merge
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
- 2026-11-30T06:34:46Z created
- 2026-12-03T18:06:17Z dropped: stale: test_lane_train (all classes) green on trunk foreman/build (run.py test_guard test_lane_train, OK, 1025 tests)
## Follow-ups captured
