---
id: T-7896
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-29T06:56:46Z
updated: 2026-12-03T17:29:03Z
asked: derived
trigger: trunk-red
trigger_key: a6c5397d02484b91
---
# Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable
## Raw request
> Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at 6c9e1ecb9; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-11-29T06:56:46Z created
- 2026-11-29T23:28:20Z batched into T-8443
- 2026-12-02T08:51:30Z unbatched: T-8443 was dropped
- 2026-12-03T17:29:03Z dropped: stale: PrivateSinkInventory and Unreadable green on trunk edfdf46c83 (run uncached, OK)
## Follow-ups captured
