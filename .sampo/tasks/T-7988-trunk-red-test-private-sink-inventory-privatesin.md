---
id: T-7988
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-29T10:24:04Z
updated: 2026-12-03T18:00:54Z
asked: derived
trigger: trunk-red
trigger_key: c731cd4581cc731a
---
# Trunk red: test_private_sink_inventory.PrivateSinkInventory,…
## Raw request
> Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_suite_hygiene.SuiteHygiene, test_private_terms.Unreadable
> 
> The repo-shape classes fail on trunk at bf16ea53c; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-11-29T10:24:04Z created
- 2026-11-29T23:28:20Z batched into T-8443
- 2026-12-02T08:51:30Z unbatched: T-8443 was dropped
- 2026-12-03T18:00:54Z dropped: stale: test_private_sink_inventory, test_suite_hygiene, test_private_terms green on trunk edfdf46c83 (run.py OK)
## Follow-ups captured
