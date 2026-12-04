---
id: T-9163
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T00:26:16Z
updated: 2026-12-03T17:41:44Z
asked: derived
inferred_deps: [T-9049]
inferred_why: T-9049: named in its request
---
# FIX: PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap is red at…
## Raw request
> FIX: PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap is red at HEAD (fill 1 != 2): the fill retry was removed upstream in 5845db9c37; pre-existing, not from T-9049.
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
- 2026-12-01T00:26:16Z created
- 2026-12-03T17:41:44Z dropped: stale: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap passes alone on trunk (Ran 1 test, OK)
## Follow-ups captured
