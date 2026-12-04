---
id: T-9902
type: FIX
tier: L
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T05:06:23Z
updated: 2026-12-03T17:49:17Z
asked: derived
inferred_deps: [T-6673]
inferred_why: T-6673: named in its request
---
# test_lane_train still expects keep-both map merges (test_map_union_follow_up,…
## Raw request
> test_lane_train still expects keep-both map merges (test_map_union_follow_up, test_a_green_owner_probe_keeps_the_map_follow_up…, test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so) after T-6457 made _union_map refuse a twin; rewrite them to the refusal behaviour. Also AffectedGate.test_an_empty_claim_still_owes_the_post_merge_verify: NameError 'lanes' at test_lane_train.py:2152 (pre-existing)
> (a follow-up captured on T-6673)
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
- 2026-12-02T05:06:23Z created
- 2026-12-03T17:49:17Z dropped: stale: on trunk test_map_union_follow_up, test_map_rewrite_on_both_sides_keeps_both_lines_and_says_so, AffectedGate.test_an_empty_claim_still_owes_the_post_merge_verify and Covered.test_a_green_owner_probe_keeps_the_map_follow_up... all pass (plugin/tests/test_lane_train.py), no NameError
## Follow-ups captured
