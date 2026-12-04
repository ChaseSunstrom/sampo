---
id: T-7854
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-29T03:57:48Z
updated: 2026-12-03T08:00:48Z
asked: derived
trigger: trunk-red
trigger_key: c1ced303491eb84a
---
# Trunk red: test_guard_option_inventory.OptionInventory,…
## Raw request
> Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable, test_guard.FrictionFalseBlocks, test_guard.InterpreterWrites, test_guard.PluginChanges, 12 left out
> 
> The repo-shape classes fail on trunk at ae624bfa1; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-11-29T03:57:48Z created
- 2026-11-29T23:28:16Z batched into T-8439
- 2026-12-02T08:51:38Z unbatched: T-8439 was dropped
- 2026-12-03T08:00:48Z dropped: duplicate of T-7711: same trunk-red shape classes (OptionInventory, PrivateSinkInventory, StateWriteInventory, MapRoom, Unreadable); the guard classes are green now, only PrivateSinkInventory's UNCLASSIFIED_MAX ratchet (239 > 236) is still red and T-7711 holds it
## Follow-ups captured
