---
id: T-8521
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T02:39:35Z
updated: 2026-11-30T02:39:35Z
asked: derived
---
# FIX: ideas.safe_root inside a user namespace trusts ancestors owned by the overflow uid,…
## Raw request
> FIX: ideas.safe_root inside a user namespace trusts ancestors owned by the overflow uid, so another local user's 0755 folder passes as root's; resolve the child root before entering the namespace, or pass it in (review T-6827, LOW)
> (a follow-up captured on T-6827)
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
- 2026-11-30T02:39:35Z created
## Follow-ups captured
