---
id: T-4518
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-12T18:57:32Z
updated: 2026-11-28T12:13:29Z
done_in: T-6677
---
# FIX: sampo code sent a 22,860-token prompt to an on-machine model whose profile says…
## Raw request
> FIX: sampo code sent a 22,860-token prompt to an on-machine model whose profile says 24,576 and the server truncated it to 1,311 tokens, ending the run (exam split-j27-g12, invoice totals, gpu-gemma12-32k): the profile's context is not what the server gives one request. sampo code asks the server for its real per-request context once per run (the server's own props), budgets against that less the output reserve, and says so when the profile is wrong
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
- 2026-11-12T18:57:32Z created
- 2026-11-26T01:50:20Z batched into T-6677
- 2026-11-28T12:13:29Z done in T-6677 (batch)
## Follow-ups captured
