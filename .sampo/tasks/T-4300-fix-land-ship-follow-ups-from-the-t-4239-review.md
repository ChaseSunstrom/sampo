---
id: T-4300
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T16:17:59Z
updated: 2026-11-26T01:50:09Z
batched_in: T-6657
---
# FIX: land ship follow-ups from the T-4239 review: a SIGKILLed ship wrapper leaves its…
## Raw request
> FIX: land ship follow-ups from the T-4239 review: a SIGKILLed ship wrapper leaves its setsid sampo ship child running beside the next ship (a wasted gate run); _ship_run imports lazily from the main checkout while later trains fast-forward it, so the code under test can differ from the pinned head; the in-line ship writes ship-last.json unseen so sampo status shows a ship the land already reported; sampo check may wait up to 600 s on a live ship_testing marker whose root is not the caller's (unverified, cli.py ~5520)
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
- 2026-11-11T16:17:59Z created
- 2026-11-26T01:50:09Z batched into T-6657
## Follow-ups captured
