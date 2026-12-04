---
id: T-5775
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:31:18Z
updated: 2026-11-26T01:50:36Z
inferred_deps: [T-5736]
inferred_why: T-5736: named in its request
batched_in: T-6707
---
# FIX: doors.py marks a step one-way when any destroy verb and any untracked path share…
## Raw request
> FIX: doors.py marks a step one-way when any destroy verb and any untracked path share the step, even unrelated: T-5736 step 1 'tests written red first ... from /proc/stat' was refused at the builder's focus. The verb must govern the path (its object or the path in the same clause), and lane brief must run the door gate so a brief is never written for a task focus will refuse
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
- 2026-11-22T08:31:18Z created
- 2026-11-26T01:50:36Z batched into T-6707
## Follow-ups captured
