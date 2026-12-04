---
id: T-7243
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T08:21:40Z
updated: 2026-11-29T23:27:13Z
asked: derived
inferred_deps: [T-6357]
inferred_why: T-6357: named in its request
batched_in: T-8385
---
# FIX: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on…
## Raw request
> FIX: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped fails on trunk (expects 'late', gets 'ready'); it fails the same on the parent of T-6357 (826105d1f), so it predates it. Found while running test_lanes during T-6357.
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
- 2026-11-27T08:21:40Z created
- 2026-11-29T23:27:13Z batched into T-8385
## Follow-ups captured
