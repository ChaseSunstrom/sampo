---
id: T-4179
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T05:37:55Z
updated: 2026-11-26T01:50:42Z
batched_in: T-6720
---
# The guard's python reader skips a heredoc behind an env assignment (HOME=/tmp/h; python3…
## Raw request
> FIX: the guard's python reader skips a heredoc behind an env assignment (HOME=/tmp/h; python3 - <<EOF), so that code falls to the weaker text scan (noticed by the T-4138 builder)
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
- 2026-11-11T05:37:55Z created
- 2026-11-26T01:50:42Z batched into T-6720
## Follow-ups captured
