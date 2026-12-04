---
id: T-3837
type: PERFORMANCE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T04:38:18Z
updated: 2026-11-08T05:31:20Z
---
# PERFORMANCE: sampo lane land's close reruns each task's affected tests after its train's…
## Raw request
> PERFORMANCE: sampo lane land's close reruns each task's affected tests after its train's gate already ran them on the merged tree (T-3796 3m4s and T-3802 3m18s between finish's criteria and done, 2026-11-08 03:58-04:06); with ~50 merged tasks to close that is hours of test CPU before the next train. When the train's gate is the affected suite (T-3770), the close passes --skip-affected naming the train's green gate run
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
- 2026-11-08T04:38:18Z created
- 2026-11-08T05:31:20Z dropped: premise outdated: a land close already reuses the train gate's pass for its linked tests ('covered by the gates' pass … the suite on 412 affected modules'); T-3820's close went finish to done in 4 s on 2026-11-08 05:27
## Follow-ups captured
