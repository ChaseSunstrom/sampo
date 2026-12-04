---
id: T-4287
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T14:30:27Z
updated: 2026-11-26T01:50:52Z
batched_in: T-6739
---
# PERF: an edit in a lane starts the ambient check (fm check ambient run) on the task's…
## Raw request
> PERF: an edit in a lane starts the ambient check (fm check ambient run) on the task's whole affected set at normal priority: after one edit of a test file in T-4279's lane it ran 288 test modules at nice 0, detached (reparented to init), beside the lane's own affected check of the same tree. The ambient run after an edit should run the edited file's own linked tests only, niced in a lane, and not at all while a check of the same tree runs.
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
- 2026-11-11T14:30:27Z created
- 2026-11-26T01:50:52Z batched into T-6739
## Follow-ups captured
