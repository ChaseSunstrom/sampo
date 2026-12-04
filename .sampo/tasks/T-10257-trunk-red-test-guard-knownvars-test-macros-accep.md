---
id: T-10257
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-02T23:54:40Z
updated: 2026-12-03T18:09:35Z
asked: derived
trigger: trunk-red
trigger_key: a53ba73df484e782
group: trunk red repo-shape and guard tests
---
# Trunk red: test_guard.KnownVars, test_macros.Accept,…
## Raw request
> Trunk red: test_guard.KnownVars, test_macros.Accept, test_private_sink_inventory.PrivateSinkInventory, test_ptier_audits.LinkedTestsMustHaveRun, test_ship_waits_for_ship.DeadWait, test_ship_waits_for_ship.Liveness, test_ship_waits_for_ship.Phases, test_ship_waits_for_ship.ShipWaits, 2 left out
> 
> The repo-shape classes fail on trunk at 446fd5b37; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-12-02T23:54:40Z created
- 2026-12-03T18:09:35Z dropped: duplicate of T-10299: ship_waits_for_ship (DeadWait, Liveness, Phases, ShipWaits) is owned by T-10299 (active); guard.KnownVars, macros.Accept, private_sink_inventory, ptier_audits are green alone on trunk edfdf46c83
## Follow-ups captured
