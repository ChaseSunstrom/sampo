---
id: T-9708
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:17:14Z
updated: 2026-12-03T18:01:58Z
asked: derived
---
# test_lane_train map follow-up tests fail on base (test_map_union_follow_up got 0…
## Raw request
> test_lane_train map follow-up tests fail on base (test_map_union_follow_up got 0 follow-ups, expected 1; 3 sibling classes) with base train.py too; test_lane_land reports 4 red classes
> (a follow-up captured on T-5955)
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
- 2026-12-01T22:17:14Z created
- 2026-12-03T18:01:58Z dropped: stale: test_lane_train.Train (93 tests, incl. test_map_union_follow_up) and test_lane_land (129 tests) both run OK alone on trunk now
## Follow-ups captured
