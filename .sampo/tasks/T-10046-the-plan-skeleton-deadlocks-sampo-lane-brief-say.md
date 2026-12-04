---
id: T-10046
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T13:45:53Z
updated: 2026-12-03T18:00:16Z
asked: derived
---
# The plan skeleton deadlocks: sampo lane brief says 'fill every TODO in…
## Raw request
> the plan skeleton deadlocks: sampo lane brief says 'fill every TODO in .fm-scratch/plans/ID.PLANS.json, then sampo task plan --file', but the Write hook refuses that file with no active task, and sampo focus refuses the task until the plan is filled; the skeleton should name sampo task set ID --section X --text, or the hook should allow .fm-scratch/plans/ files
> (a follow-up captured on T-7357)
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
- 2026-12-02T13:45:53Z created
- 2026-12-03T18:00:16Z dropped: duplicate of T-7671: same plan-skeleton deadlock (Write hook refuses .fm-scratch/plans file with no active task); T-7671 is planned, batched in T-8277
## Follow-ups captured
