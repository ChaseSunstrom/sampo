---
id: T-5754
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:56Z
updated: 2026-11-26T01:50:17Z
batched_in: T-6672
---
# Guard cost: a 100 KB script run by path costs ~110 ms per Bash call since guard round 6…
## Raw request
> Guard cost: a 100 KB script run by path costs ~110 ms per Bash call since guard round 6 removed _STATE_PRE (was ~9 ms); restore a cheap prefilter before the ast walk (measured by T-5547's builder)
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
- 2026-11-22T08:14:56Z created
- 2026-11-26T01:50:17Z batched into T-6672
## Follow-ups captured
