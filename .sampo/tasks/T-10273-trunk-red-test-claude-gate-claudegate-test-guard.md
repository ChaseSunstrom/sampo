---
id: T-10273
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-03T00:54:43Z
updated: 2026-12-03T18:09:38Z
asked: derived
trigger: trunk-red
trigger_key: a5fce4a933f0d2cf
---
# Trunk red: test_claude_gate.ClaudeGate, test_guard.KnownVars, test_judgment.SteerChecks,…
## Raw request
> Trunk red: test_claude_gate.ClaudeGate, test_guard.KnownVars, test_judgment.SteerChecks, test_macros.Accept, test_private_sink_inventory.PrivateSinkInventory, test_ship_waits_for_ship.DeadWait, test_ship_waits_for_ship.Liveness, test_ship_waits_for_ship.Phases, 2 left out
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
- 2026-12-03T00:54:43Z created
- 2026-12-03T18:09:38Z dropped: duplicate of T-10301: claude_gate by T-10301, judgment.SteerChecks by T-10305, ship_waits by T-10299; guard.KnownVars, macros.Accept, private_sink_inventory green alone on trunk edfdf46c83; stale 69371cc11 capture
## Follow-ups captured
