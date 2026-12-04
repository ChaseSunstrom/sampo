---
id: T-7578
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-28T04:03:46Z
updated: 2026-11-29T23:27:33Z
asked: derived
batched_in: T-8402
---
# A blocked task whose lane landed is unblocked to planned (the blocked review's retry):…
## Raw request
> a blocked task whose lane landed is unblocked to planned (the blocked review's retry): it should go to the close retry, never back to a fresh build; T-7369 guards the pool, not the unblock
> (a follow-up captured on T-7369)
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
- 2026-11-28T04:03:46Z created
- 2026-11-29T23:27:33Z batched into T-8402
## Follow-ups captured
