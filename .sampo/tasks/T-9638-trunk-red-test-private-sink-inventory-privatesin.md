---
id: T-9638
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-01T18:48:25Z
updated: 2026-12-03T18:01:12Z
asked: derived
trigger: trunk-red
trigger_key: 2e825ef4dabff1c9
---
# Trunk red: test_private_sink_inventory.PrivateSinkInventory,…
## Raw request
> Trunk red: test_private_sink_inventory.PrivateSinkInventory, test_private_terms.Unreadable, test_cli.ParserOnce, test_ptier_audits.LinkedTestsMustHaveRun
> 
> The repo-shape classes fail on trunk at 75f543351; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-12-01T18:48:25Z created
- 2026-12-03T18:01:12Z dropped: stale: test_private_sink_inventory, test_private_terms, test_cli.ParserOnce, test_ptier_audits.LinkedTestsMustHaveRun green on trunk edfdf46c83 (run.py OK)
## Follow-ups captured
