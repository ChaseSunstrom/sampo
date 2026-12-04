---
id: T-10087
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T16:12:10Z
updated: 2026-12-03T18:00:20Z
asked: derived
---
# test_run.py listed set names _task_finish_body (the body that runs the suite); the…
## Raw request
> test_run.py listed set names _task_finish_body (the body that runs the suite); the wrapper _task_finish calls it. test_run.py unchanged in this lane
> (noticed by an agent; research T-8369-review)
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
- 2026-12-02T16:12:10Z created
- 2026-12-03T18:00:20Z dropped: stale: an observation, no change asked; trunk test_run.py:1314 already lists _task_finish_body and cli.py:1965 _task_finish calls it
## Follow-ups captured
