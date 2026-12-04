---
id: T-7898
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-29T07:07:14Z
updated: 2026-12-03T18:00:44Z
asked: derived
trigger: trunk-red
trigger_key: 0c2844c4befe9cb3
---
# Trunk red: test_private_sink_inventory.PrivateSinkInventory,…
## Raw request
> Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_baseline_close.CloseThroughFinish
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
- 2026-11-29T07:07:14Z created
- 2026-11-29T23:28:20Z batched into T-8443
- 2026-12-02T08:51:30Z unbatched: T-8443 was dropped
- 2026-12-03T18:00:44Z dropped: stale: test_private_sink_inventory, test_private_terms, test_baseline_close green on trunk edfdf46c83 (run.py OK)
## Follow-ups captured
