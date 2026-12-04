---
id: T-7699
type: CLEAN
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-28T13:40:42Z
updated: 2026-11-29T23:25:09Z
asked: derived
inferred_deps: [T-6736]
inferred_why: T-6736: named in its request
batched_in: T-8281
---
# CLEAN: test_land_ship Marker.run_child repeats the marker JSON that ShipCase.child…
## Raw request
> CLEAN: test_land_ship Marker.run_child repeats the marker JSON that ShipCase.child writes; share one writer. Also measure or cut the 3 x 30 s (~90 s) marker lock wait per phase before a busy ship gives up (T-6736 review, LOW)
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
- 2026-11-28T13:40:42Z created
- 2026-11-29T23:25:09Z batched into T-8281
## Follow-ups captured
