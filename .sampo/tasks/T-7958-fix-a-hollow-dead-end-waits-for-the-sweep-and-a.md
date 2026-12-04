---
id: T-7958
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T08:45:28Z
updated: 2026-11-29T23:25:40Z
asked: derived
batched_in: T-8308
---
# FIX: a hollow dead end waits for the sweep, and a sweep that already passed its lane…
## Raw request
> FIX: a hollow dead end waits for the sweep, and a sweep that already passed its lane when rereview ran misses the re-read: rereview's _start_pilot_sweep returns False while a sweep runs, so the wait ends only at the next land or recover (lanepilot.rereview ~2226; T-7797 pass 4 review, MEDIUM)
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
- 2026-11-29T08:45:28Z created
- 2026-11-29T23:25:40Z batched into T-8308
## Follow-ups captured
