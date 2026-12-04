---
id: T-7086
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T02:20:20Z
updated: 2026-11-29T23:26:07Z
asked: derived
batched_in: T-8331
---
# FIX: no test makes a real stage cut through a caller and checks that the caller moves on…
## Raw request
> FIX: no test makes a real stage cut through a caller and checks that the caller moves on to its next item (the Deadline tests call stop() themselves). Add one per caller: land (_accept), replay (gate), verify (builder_brief), ship (release).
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
- 2026-11-27T02:20:20Z created
- 2026-11-29T23:26:07Z batched into T-8331
## Follow-ups captured
