---
id: T-8564
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T04:05:53Z
updated: 2026-12-03T17:34:54Z
asked: derived
inferred_deps: [T-6766]
inferred_why: T-6766: named in its request
---
# Two guard tests are red at HEAD: PluginChanges (fm run --service=$S must need the user's…
## Raw request
> FIX: two guard tests are red at HEAD: PluginChanges (fm run --service=$S must need the user's yes) and DataPythonAfter (a BASH_ENV= prefix on a curl|python3 line reports pipe-shell, the test expects system); found while closing T-6766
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
- 2026-11-30T04:05:53Z created
- 2026-12-03T17:34:54Z dropped: stale: python3 plugin/tests/run.py test_guard.PluginChanges test_guard.DataPythonAfter alone on trunk: 14 tests OK
## Follow-ups captured
