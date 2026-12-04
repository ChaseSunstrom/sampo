---
id: T-8589
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T05:15:13Z
updated: 2026-12-03T17:33:48Z
asked: derived
---
# Two guard rows fail on the committed guard too: fm run --service=$S expects system (got…
## Raw request
> FIX: two guard rows fail on the committed guard too: fm run --service=$S expects system (got plugin) and BASH_ENV=…; curl | python3 -c expects system (got pipe-shell) (test_guard PluginChanges, DataPythonAfter)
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
- 2026-11-30T05:15:13Z created
- 2026-12-03T17:33:48Z dropped: stale: test_guard PluginChanges and DataPythonAfter both green alone on trunk (14 tests OK)
## Follow-ups captured
