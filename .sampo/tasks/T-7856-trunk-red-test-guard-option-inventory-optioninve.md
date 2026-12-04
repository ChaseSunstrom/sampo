---
id: T-7856
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-29T04:38:40Z
updated: 2026-12-03T17:28:59Z
asked: derived
trigger: trunk-red
trigger_key: 3345f54d0bcaba0e
---
# Trunk red: test_guard_option_inventory.OptionInventory,…
## Raw request
> Trunk red: test_guard_option_inventory.OptionInventory, test_close_fields_trailer.ContractAsksForTrailers, test_land_empty_lane.EmptyLane, test_lane_train.Covered, test_lane_train.Train
> 
> The repo-shape classes fail on trunk at 5ff80ee08; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-11-29T04:38:40Z created
- 2026-11-29T23:28:20Z batched into T-8443
- 2026-12-02T08:51:30Z unbatched: T-8443 was dropped
- 2026-12-03T17:28:59Z dropped: stale: OptionInventory, ContractAsksForTrailers, EmptyLane, Covered, Train all green on trunk edfdf46c83 (test_lane_train 240 OK, others OK uncached)
## Follow-ups captured
