---
id: T-10291
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-03T03:30:42Z
updated: 2026-12-03T07:35:31Z
asked: derived
trigger: trunk-red
trigger_key: 73566a6729966ab8
---
# Trunk red: test_macros.Accept, test_private_sink_inventory.PrivateSinkInventory,…
## Raw request
> Trunk red: test_macros.Accept, test_private_sink_inventory.PrivateSinkInventory, test_suite_hygiene.ConfigDir
> 
> The repo-shape classes fail on trunk at 25d6ead41; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-12-03T03:30:42Z created
- 2026-12-03T07:35:31Z dropped: duplicate of T-10287: same trunk sha 25d6ead41, its classes (macros.Accept, private_sink_inventory, suite_hygiene.ConfigDir) are a subset of T-10287's and all still red on trunk 6cb83238f2
## Follow-ups captured
