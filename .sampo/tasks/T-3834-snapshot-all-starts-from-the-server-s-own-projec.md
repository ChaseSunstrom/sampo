---
id: T-3834
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T04:24:53Z
updated: 2026-11-26T01:50:26Z
batched_in: T-6687
---
# snapshot_all starts from the server's own project's full snapshot, so when that project…
## Raw request
> snapshot_all starts from the server's own project's full snapshot, so when that project is sensitive its other fields (task, stats, session rows) still reach the All view; blank them (plugin/lib/sampo/live.py snapshot_all)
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
- 2026-11-08T04:24:53Z created
- 2026-11-26T01:50:26Z batched into T-6687
## Follow-ups captured
