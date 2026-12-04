---
id: T-8568
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T04:06:27Z
updated: 2026-12-03T17:54:04Z
asked: derived
---
# FIX: test_guard PluginChanges (fm run --service=$S expected category system, got…
## Raw request
> FIX: test_guard PluginChanges (fm run --service=$S expected category system, got pipe-shell) and DataPythonAfter (BASH_ENV= prefixed curl|python3 expected system) fail in the full suite; fmguard.py and test_guard.py unchanged by T-4151
> (a follow-up captured on T-4151)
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
- 2026-11-30T04:06:27Z created
- 2026-11-30T20:57:30Z folded in from a discovered capture: test_guard PluginChanges: 'fm run --service=$S' expected the user-yes category but the guard returns 'plugin' (fails on HEAD too) (f-98445306)
- 2026-12-03T17:54:04Z dropped: stale: test_guard.py passes whole on trunk edfdf46c83 (378 passed), PluginChanges and DataPythonAfter included
## Follow-ups captured
