---
id: T-3641
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T10:08:29Z
updated: 2026-11-26T01:49:48Z
batched_in: T-6629
---
# Sampo task finish closed-path doesn't check the post-merge verify: a lane whose merge…
## Raw request
> FIX: sampo task finish closed-path doesn't check the post-merge verify: a lane whose merge the verify reverted (T-3577, 2026-11-07 03:46, postmerge state reverted) was being closed as done by the merge runner's close step (stopped by hand). task finish (and lane land/close paths) should refuse while the task's latest merge record is reverted, naming the revert sha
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
- 2026-11-07T10:08:29Z created
- 2026-11-26T01:49:48Z batched into T-6629
## Follow-ups captured
