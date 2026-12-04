---
id: T-5689
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T06:20:55Z
updated: 2026-11-26T01:50:51Z
batched_in: T-6737
---
# FIX: sampo task evidence for a task held by a lane runs its command in the main checkout…
## Raw request
> FIX: sampo task evidence for a task held by a lane runs its command in the main checkout when called from there, so it records the trunk's result as the lane's: T-5506's ran main's tree and failed on the very classes the lane fixed, and T-5511's recorded green on main's unchanged tree (a false green). Evidence for a lane-held task runs in its lane folder (or refuses, naming it); the same for task prove and check --evidence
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
- 2026-11-22T06:20:55Z created
- 2026-11-26T01:50:51Z batched into T-6737
## Follow-ups captured
