---
id: T-3915
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T13:04:09Z
updated: 2026-11-26T01:50:32Z
batched_in: T-6699
---
# The native PreToolUse fast path answers only Read and Agent/Task calls; Bash and Edit,…
## Raw request
> The native PreToolUse fast path answers only Read and Agent/Task calls; Bash and Edit, most of the traffic, still start Python (~30 ms CPU each): measure the share per tool from the hook ledger and port the cheapest Bash/Edit allow paths the guard already proves safe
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
- 2026-11-08T13:04:09Z created
- 2026-11-26T01:50:32Z batched into T-6699
## Follow-ups captured
