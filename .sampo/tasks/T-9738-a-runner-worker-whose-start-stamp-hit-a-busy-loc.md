---
id: T-9738
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T23:36:33Z
updated: 2026-12-01T23:36:33Z
asked: derived
---
# A runner worker whose start stamp hit a busy lock leaves worker_proc unset…
## Raw request
> FIX: a runner worker whose start stamp hit a busy lock leaves worker_proc unset (_stamp_worker wait=0, printed only): a next runner that finds the lane's worker alive reads it gone and stamps builder_returned while the worker still writes. Retry the worker stamp from the pool loop like pending_returns, or keep a run_kept lane with no worker_proc until its worker's exit.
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
- 2026-12-01T23:36:33Z created
## Follow-ups captured
