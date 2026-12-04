---
id: T-7711
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-28T15:50:54Z
updated: 2026-12-03T17:28:23Z
asked: derived
trigger: trunk-red
trigger_key: e09cf160d27ac8e1
---
# Trunk red: test_guard_option_inventory.OptionInventory,…
## Raw request
> Trunk red: test_guard_option_inventory.OptionInventory, test_private_sink_inventory.PrivateSinkInventory, test_state_write_inventory.StateWriteInventory, test_map_room.MapRoom, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 334865a07; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-11-28T15:50:54Z created
- 2026-11-29T23:28:16Z batched into T-8439
- 2026-12-02T08:51:37Z unbatched: T-8439 was dropped
- 2026-12-02T10:22:19Z folded T-7713: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:21Z folded T-7714: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:23Z folded T-7727: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:26Z folded T-7732: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:28Z folded T-7737: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:31Z folded T-7738: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:34Z folded T-7757: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:36Z folded T-7763: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:39Z folded T-7773: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:42Z folded T-7775: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-02T10:22:44Z folded T-7798: Trunk red: test_guard_option_inventory.OptionInventory,…
- 2026-12-03T17:28:23Z dropped: stale: test_guard_option_inventory, test_private_sink_inventory, test_state_write_inventory, test_map_room, test_private_terms all green at trunk tip edfdf46c83 (run.py OK, 2026-12-03)
## Follow-ups captured
