---
id: T-10294
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T04:06:10Z
updated: 2026-12-03T17:47:28Z
asked: derived
---
# test_lanes.MergeTrain.test_the_trains_lane_check_is_a_child_process is red on 908979dc40…
## Raw request
> FIX: test_lanes.MergeTrain.test_the_trains_lane_check_is_a_child_process is red on 908979dc40 (before T-10182): the criterion's parent is plugin/tests/fixtures/train_trusting.py, not sampo.train (the fixture follows the consent override, a7b3fee54e)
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
- 2026-12-03T04:06:10Z created
- 2026-12-03T17:47:28Z dropped: stale: test_lanes.MergeTrain.test_the_trains_lane_check_is_a_child_process green alone on trunk; test accepts train_trusting.py fixture (test_lanes.py:7080-7086, a7b3fee54e)
## Follow-ups captured
