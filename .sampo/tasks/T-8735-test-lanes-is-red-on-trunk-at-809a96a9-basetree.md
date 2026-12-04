---
id: T-8735
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T08:34:39Z
updated: 2026-12-03T17:38:30Z
asked: derived
inferred_deps: [T-8710]
inferred_why: T-8710: named in its request
---
# test_lanes is red on trunk at 809a96a9: BaseTree (2), BriefOversizeRefused, TaskBase and…
## Raw request
> FIX: test_lanes is red on trunk at 809a96a9: BaseTree (2), BriefOversizeRefused, TaskBase and LaneRecovery.test_next_in_full_autonomy_is_the_recovery fail on the untouched base too (T-8710 run, 1050 tests)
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
- 2026-11-30T08:34:39Z created
- 2026-12-03T17:38:30Z dropped: stale: test_lanes BaseTree, TaskBase, BriefOversizeRefused, LaneRecovery run green on trunk (39 tests); also covered by T-8713
## Follow-ups captured
