---
id: T-10217
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-02T22:16:27Z
updated: 2026-12-03T18:09:33Z
asked: derived
trigger: trunk-red
trigger_key: 5fb4bac0e336d96c
group: trunk red repo-shape and guard tests
---
# Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_suite_hygiene.ConfigDir
## Raw request
> Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_suite_hygiene.ConfigDir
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
- 2026-12-02T22:16:27Z created
- 2026-12-03T18:09:33Z dropped: stale: test_private_sink_inventory.PrivateSinkInventory and test_suite_hygiene.ConfigDir pass alone on trunk edfdf46c83 (pytest run, 2026-12-03)
## Follow-ups captured
