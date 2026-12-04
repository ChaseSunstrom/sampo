---
id: T-8489
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T01:11:00Z
updated: 2026-12-03T07:40:47Z
asked: derived
inferred_deps: [T-7666]
inferred_why: T-7666: named in its request
---
# FIX: test_lane_train reds on the committed tree:…
## Raw request
> FIX: test_lane_train reds on the committed tree: Covered.test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one, Train.test_map_union_follow_up and Train.test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so fail (docs/map/ops.md left out as a conflict) at base 6f55c5dc8d, found while verifying T-7666; not caused by T-7666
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
- 2026-11-30T01:11:00Z created
- 2026-12-03T07:40:47Z dropped: stale: the three test_lane_train tests (test_map_union_follow_up, test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so, test_a_green_owner_probe_keeps_the_map_follow_up...) pass alone on trunk 6cb83238f2 (3 passed)
## Follow-ups captured
