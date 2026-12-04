---
id: T-10284
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-03T02:01:54Z
updated: 2026-12-03T18:09:48Z
asked: derived
trigger: trunk-red
trigger_key: 49c735e2dcd0dfee
---
# Trunk red: test_lane_accept_audit.CloseStillRefuses, test_macros.Accept,…
## Raw request
> Trunk red: test_lane_accept_audit.CloseStillRefuses, test_macros.Accept, test_panic.Panic, test_private_sink_inventory.PrivateSinkInventory, test_ptier_audits.LinkedTestsMustHaveRun, test_suite_hygiene.ConfigDir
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
- 2026-12-03T02:01:54Z created
- 2026-12-03T18:09:48Z dropped: duplicate of T-10305: test_panic.Panic is owned by T-10305 (planned); lane_accept_audit.CloseStillRefuses, macros.Accept, private_sink_inventory, ptier_audits, suite_hygiene.ConfigDir are green alone on trunk edfdf46c83
## Follow-ups captured
