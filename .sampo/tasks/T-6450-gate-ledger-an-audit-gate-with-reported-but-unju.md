---
id: T-6450
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T16:48:46Z
updated: 2026-11-26T01:50:56Z
asked: derived
inferred_deps: [T-6448]
inferred_why: T-6448: skip flag needs passing runs logged first
group: gate ledger logging and skip signals
batched_in: T-6747
---
# Gate ledger: an audit gate with reported-but-unjudged findings can read as a skip…
## Raw request
> Gate ledger: an audit gate with reported-but-unjudged findings can read as a skip candidate; decide whether a reported finding blocks the skip flag, given judged verdicts never clear the reported event (T-5716 review round 2)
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
- 2026-11-25T16:48:46Z created
- 2026-11-26T01:50:56Z batched into T-6747
## Follow-ups captured
