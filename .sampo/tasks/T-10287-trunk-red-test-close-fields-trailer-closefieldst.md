---
id: T-10287
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-03T02:53:39Z
updated: 2026-12-03T18:09:51Z
asked: derived
trigger: trunk-red
trigger_key: 519739dc0493d314
---
# Trunk red: test_close_fields_trailer.CloseFieldsTrailer, test_close_one_view.Guard,…
## Raw request
> Trunk red: test_close_fields_trailer.CloseFieldsTrailer, test_close_one_view.Guard, test_guard.KnownVars, test_lane_accept_audit.CloseStillRefuses, test_macros.Accept, test_private_sink_inventory.PrivateSinkInventory, test_suite_hygiene.ConfigDir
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
- 2026-12-03T02:53:39Z created
- 2026-12-03T18:09:51Z dropped: duplicate of T-10301: close_one_view.Guard owned by T-10301 (active); close_fields_trailer, guard.KnownVars, lane_accept_audit, macros.Accept, private_sink_inventory, suite_hygiene.ConfigDir green alone on trunk edfdf46c83
## Follow-ups captured
