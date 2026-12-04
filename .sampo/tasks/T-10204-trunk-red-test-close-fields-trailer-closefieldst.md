---
id: T-10204
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-02T21:36:48Z
updated: 2026-12-03T18:01:26Z
asked: derived
trigger: trunk-red
trigger_key: 2ed54c08cd66f81b
group: trunk red repo-shape and guard tests
---
# Trunk red: test_close_fields_trailer.CloseFieldsTrailer, test_guard.KnownVars,…
## Raw request
> Trunk red: test_close_fields_trailer.CloseFieldsTrailer, test_guard.KnownVars, test_lane_accept_audit.CloseStillRefuses, test_macros.Accept, test_private_sink_inventory.PrivateSinkInventory, test_ship_waits_for_ship.DeadWait, test_ship_waits_for_ship.Liveness, test_ship_waits_for_ship.ShipWaits, 1 left out
> 
> The repo-shape classes fail on trunk at 484e4284e; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-12-02T21:36:48Z created
- 2026-12-03T18:01:26Z dropped: duplicate of T-10299: CloseFieldsTrailer, KnownVars, CloseStillRefuses, Accept now green; the only red left, test_ship_waits_for_ship.Liveness (serve._run_state pid-only), is T-10299's active task
## Follow-ups captured
