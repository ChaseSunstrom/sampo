---
id: T-10295
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T04:27:34Z
updated: 2026-12-03T17:47:48Z
asked: derived
---
# serve._run_pool start: a refused start removes the lane it made only when the brief had…
## Raw request
> FIX: serve._run_pool start: a refused start removes the lane it made only when the brief had no lane before the call (had_lane), so a lane a brief already owns is never removed by a refused start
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
- 2026-12-03T04:27:34Z created
- 2026-12-03T17:47:48Z dropped: done on trunk: serve.py start() removes only a lane it made (not kept) with no work; test_serve.py:4048 (f9fb33f472, T-10254)
## Follow-ups captured
