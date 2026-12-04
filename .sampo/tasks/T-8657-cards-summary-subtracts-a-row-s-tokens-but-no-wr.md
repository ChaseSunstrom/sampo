---
id: T-8657
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T06:37:01Z
updated: 2026-11-30T06:37:01Z
asked: derived
inferred_deps: [T-6815]
inferred_why: T-6815: named in its request
---
# cards_summary subtracts a row's tokens, but no writer records tokens on a pass row, so…
## Raw request
> FIX: cards_summary subtracts a row's tokens, but no writer records tokens on a pass row, so saved_tokens is the gross hand estimate once a card declares hand_tokens (record the card's own token cost on pass rows) (from T-6815 audit)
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
- 2026-11-30T06:37:01Z created
## Follow-ups captured
