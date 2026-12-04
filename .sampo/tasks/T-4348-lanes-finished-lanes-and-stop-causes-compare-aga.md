---
id: T-4348
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T17:47:19Z
updated: 2026-11-28T19:06:04Z
done_in: T-6745
---
# - `lanes.finished_lanes` and `stop_causes` compare against main's HEAD, not the lane's…
## Raw request
> - `lanes.finished_lanes` and `stop_causes` compare against main's HEAD, not the lane's base. That is wrong for lanes cut from a non-main base
> (noticed by an agent; research T-4222-review)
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
- 2026-11-11T17:47:19Z created
- 2026-11-26T01:50:55Z batched into T-6745
- 2026-11-28T19:06:04Z done in T-6745 (batch)
## Follow-ups captured
