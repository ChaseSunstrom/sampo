---
id: T-8953
type: FEATURE
tier: L
status: dropped
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-30T17:38:39Z
updated: 2026-12-03T07:22:40Z
asked: derived
inferred_deps: [T-6681]
inferred_why: T-6681: named in its request
---
# Trunk red in test_lane_train (seen on T-6681's lane HEAD 87aaac628, red without its…
## Raw request
> Trunk red in test_lane_train (seen on T-6681's lane HEAD 87aaac628, red without its diff): Covered.test_a_green_owner_probe_keeps_the_map_follow_up..., Train.test_map_union_follow_up, Train.test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so (a docs/map/ops.md rewrite on both sides is left out as a conflict instead of unioned), Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class (a new red class lands, exit 0)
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
- 2026-11-30T17:38:39Z created
- 2026-12-03T07:22:40Z dropped: stale: the 4 named test_lane_train tests (test_map_union_follow_up, test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so, test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class, test_a_green_owner_probe_keeps_the_map_follow_up...) pass on trunk 6cb83238f2 (4 passed)
## Follow-ups captured
