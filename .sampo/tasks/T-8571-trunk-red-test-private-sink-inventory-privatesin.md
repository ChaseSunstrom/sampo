---
id: T-8571
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-30T04:17:26Z
updated: 2026-12-03T07:22:40Z
asked: derived
trigger: trunk-red
trigger_key: dc36e07a841885e7
---
# Trunk red: test_private_sink_inventory.PrivateSinkInventory,…
## Raw request
> Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_suite_hygiene.SuiteHygiene, test_map_room.MapRoom
> 
> The repo-shape classes fail on trunk at f75fb3c26; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-11-30T04:17:26Z created
- 2026-12-03T07:22:40Z dropped: duplicate of T-8785: same trunk-red class set (PrivateSinkInventory, SuiteHygiene, MapRoom) and T-8785 adds StateWriteInventory; one fix covers both
## Follow-ups captured
