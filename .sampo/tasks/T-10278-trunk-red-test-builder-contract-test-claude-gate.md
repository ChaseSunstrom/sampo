---
id: T-10278
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-03T01:27:03Z
updated: 2026-12-03T18:09:45Z
asked: derived
trigger: trunk-red
trigger_key: ce228ef6bfe7541b
---
# Trunk red: test_builder.Contract, test_claude_gate.ClaudeGate, test_guard.KnownVars,…
## Raw request
> Trunk red: test_builder.Contract, test_claude_gate.ClaudeGate, test_guard.KnownVars, test_macros.Accept, test_private_sink_inventory.PrivateSinkInventory, test_ptier_audits.LinkedTestsMustHaveRun, test_ship_waits_for_ship.DeadWait, test_ship_waits_for_ship.Liveness, 4 left out
> 
> The repo-shape classes fail on trunk at 69371cc11; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-12-03T01:27:03Z created
- 2026-12-03T18:09:45Z dropped: duplicate of T-10276: builder.Contract by T-10276, claude_gate by T-10301, ship_waits by T-10299; guard.KnownVars, macros.Accept, private_sink_inventory, ptier_audits green alone on trunk edfdf46c83
## Follow-ups captured
