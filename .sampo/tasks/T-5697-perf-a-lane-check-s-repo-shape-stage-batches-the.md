---
id: T-5697
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T06:20:57Z
updated: 2026-11-26T01:50:52Z
batched_in: T-6739
---
# PERF: a lane check's repo-shape stage batches the lanes waiting for it into one run on a…
## Raw request
> PERF: a lane check's repo-shape stage batches the lanes waiting for it into one run on a merged scratch tree, as T-4528's batch check does for the long check: 2026-11-19 had ~70 lanes shape queued behind 3 slots, each running the same 6 repo-wide modules in its own tree (7 verdicts in 2 hours under the 8-core cap); green marks every member, red falls back to each lane alone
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
- 2026-11-22T06:20:57Z created
- 2026-11-26T01:50:52Z batched into T-6739
## Follow-ups captured
