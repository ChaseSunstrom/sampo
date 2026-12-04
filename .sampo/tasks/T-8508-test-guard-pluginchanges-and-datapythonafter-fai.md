---
id: T-8508
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T02:11:24Z
updated: 2026-12-03T17:53:57Z
asked: derived
inferred_deps: [T-6674]
inferred_why: T-6674: named in its request
---
# test_guard PluginChanges and DataPythonAfter fail on main HEAD: 'fm run --service=$S' is…
## Raw request
> test_guard PluginChanges and DataPythonAfter fail on main HEAD: 'fm run --service=$S' is category plugin not system, and BASH_ENV=… curl|python3 is pipe-shell not system (found T-6674, pre-existing)
> (a follow-up captured on T-6674)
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
- 2026-11-30T02:11:24Z created
- 2026-12-03T17:53:57Z dropped: stale: test_guard.py passes whole on trunk edfdf46c83 (378 passed), PluginChanges and DataPythonAfter included
## Follow-ups captured
