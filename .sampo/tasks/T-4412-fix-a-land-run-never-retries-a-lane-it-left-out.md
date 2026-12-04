---
id: T-4412
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T22:18:43Z
updated: 2026-11-26T01:50:36Z
batched_in: T-6707
---
# FIX: a land run never retries a lane it left out, even when a later train in the same…
## Raw request
> FIX: a land run never retries a lane it left out, even when a later train in the same run lands what made it red (T-4359 and T-4362 went red on the map shard's cap; T-4408 lifts it, but both stay 'seen' until a new land run), and it prints nothing about what became of the rest of a red train (T-4380 neither landed nor was blamed in train 8): after each landing, lanes left out for a failing class are tried once more; a train's end always says what landed and what did not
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
- 2026-11-11T22:18:43Z created
- 2026-11-26T01:50:36Z batched into T-6707
## Follow-ups captured
