---
id: T-8541
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T03:16:48Z
updated: 2026-12-03T17:54:10Z
asked: derived
---
# test_serve PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap…
## Raw request
> test_serve PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap fails on HEAD (planning fill 1 != 2), not from T-8276
> (a follow-up captured on T-8276)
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
- 2026-11-30T03:16:48Z created
- 2026-11-30T04:21:02Z folded in from a discovered capture: test_serve PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap fails on main HEAD: fills() is 1, the test expects 2 (T-7339 planning call) (f-d80bb46b)
- 2026-12-03T17:54:10Z dropped: stale: test_serve.py -k PlanGate passes on trunk edfdf46c83 (6 passed)
## Follow-ups captured
