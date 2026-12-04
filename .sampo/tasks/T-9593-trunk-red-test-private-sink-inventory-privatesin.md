---
id: T-9593
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-01T16:56:17Z
updated: 2026-12-03T18:01:08Z
asked: derived
trigger: trunk-red
trigger_key: 545f8b14ffe1befe
---
# Trunk red: test_private_sink_inventory.PrivateSinkInventory,…
## Raw request
> Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_lanepilot_fix.AfterSession
> 
> The repo-shape classes fail on trunk at f2316e74e; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-12-01T16:56:17Z created
- 2026-12-03T18:01:08Z dropped: stale: test_private_sink_inventory, test_private_terms, test_lanepilot_fix.AfterSession green on trunk edfdf46c83 (run.py OK)
## Follow-ups captured
