---
id: T-8472
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T23:56:50Z
updated: 2026-12-03T17:32:51Z
asked: derived
---
# test_lane_train has 4 failing tests on trunk 6f55c5dc8d in a fresh builder worktree:…
## Raw request
> FIX: test_lane_train has 4 failing tests on trunk 6f55c5dc8d in a fresh builder worktree: Covered.test_a_green_owner_probe_keeps_the_map_follow_up, Train.test_map_union_follow_up, Train.test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so, Train.test_live_land_shape_base_red_lands (it lands with exit 0); find whether each is a worktree-only environment cause (no private-term list) or a real red on trunk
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
- 2026-11-29T23:56:50Z created
- 2026-12-03T17:32:51Z dropped: stale: all four named test_lane_train tests (Covered.test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one, Train.test_map_union_follow_up, Train.test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so, Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class) pass alone on trunk now
## Follow-ups captured
