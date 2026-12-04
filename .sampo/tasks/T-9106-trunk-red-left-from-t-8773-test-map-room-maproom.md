---
id: T-9106
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T22:30:32Z
updated: 2026-12-03T17:58:28Z
asked: derived
inferred_deps: [T-6793, T-8392]
inferred_why: T-6793: named in its request; T-8392: named in its request
---
# Trunk red left from T-8773: test_map_room.MapRoom,…
## Raw request
> Trunk red left from T-8773: test_map_room.MapRoom, test_private_sink_inventory.PrivateSinkInventory, StateWriteInventory, SuiteHygiene (andon: out of T-8773's scope; check T-6793/T-8392 overlap first)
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
- 2026-11-30T22:30:32Z created
- 2026-12-03T17:58:28Z dropped: stale: test_map_room, test_private_sink_inventory, test_state_write_inventory, test_suite_hygiene all green alone on trunk (foreman/build edfdf46c83) 2026-12-03
## Follow-ups captured
