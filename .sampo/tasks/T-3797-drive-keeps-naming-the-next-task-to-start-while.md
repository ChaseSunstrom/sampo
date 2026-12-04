---
id: T-3797
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T00:35:52Z
updated: 2026-11-26T01:49:48Z
batched_in: T-6629
---
# Drive keeps naming the next task to start while the load gate refuses every new lane…
## Raw request
> FIX: drive keeps naming the next task to start while the load gate refuses every new lane (2026-11-07 18:40, load 30-58 from a merge batch): each push either blocks a task that isn't blocked or sends the session round in circles. When lane new would refuse on load, drive should say so once with the load and the bar, offer the work that needs no lane (sharpen queued plans, ground research, review finished lanes' screenshots), and resume pushing starts when load falls under the bar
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
- 2026-11-08T00:35:52Z created
- 2026-11-26T01:49:48Z batched into T-6629
## Follow-ups captured
