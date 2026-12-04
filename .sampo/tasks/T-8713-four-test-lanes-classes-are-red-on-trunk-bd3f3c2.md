---
id: T-8713
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T08:23:21Z
updated: 2026-12-03T17:38:26Z
asked: derived
---
# Four test_lanes classes are red on trunk bd3f3c2a07 with no finding code involved:…
## Raw request
> FIX: four test_lanes classes are red on trunk bd3f3c2a07 with no finding code involved: LaneRecovery (next in full autonomy), BaseTree and TaskBase (merged-trunk task base counts trunk files), BriefOversizeRefused (a refused brief leaves its stale file)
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
- 2026-11-30T08:23:21Z created
- 2026-12-03T17:38:26Z dropped: stale: test_lanes LaneRecovery, BaseTree, TaskBase, BriefOversizeRefused (39 tests) run green on trunk
## Follow-ups captured
