---
id: T-4755
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T21:27:39Z
updated: 2026-11-26T01:49:27Z
batched_in: T-6603
---
# core.add_rule`'s compile check misses `OverflowError` patterns such as `a{99999999999}`,…
## Raw request
> core.add_rule`'s compile check misses `OverflowError` patterns such as `a{99999999999}`, per the builder's own test comment. Worth a task to reject them when a rule is added
> (noticed by an agent; research T-4154-review)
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
- 2026-11-15T21:27:39Z created
- 2026-11-26T01:49:27Z batched into T-6603
## Follow-ups captured
