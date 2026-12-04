---
id: T-5302
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T06:13:43Z
updated: 2026-11-26T01:50:51Z
batched_in: T-6737
---
# Sampo task evidence --run for a task with a lane runs in the caller's repo root: from…
## Raw request
> sampo task evidence --run for a task with a lane runs in the caller's repo root: from the main checkout it ran trunk's code and recorded a wrong result for T-3699 (no test matches test_code_tui.Board; 34 trunk tests as criterion 6's proof). It should run in the task's lane (or refuse when the cwd is not the lane)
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
- 2026-11-19T06:13:43Z created
- 2026-11-26T01:50:51Z batched into T-6737
## Follow-ups captured
