---
id: T-9807
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:47:17Z
updated: 2026-12-03T17:45:25Z
asked: derived
inferred_deps: [T-7914]
inferred_why: T-7914: named in its request
---
# test_guard.PluginChanges fm run --service=$S expects system, gets plugin…
## Raw request
> FIX: test_guard.PluginChanges fm run --service=$S expects system, gets plugin (_run_service_on reads a shell word as on); test_guard.DataPythonAfter BASH_ENV pipe to python -c expects system, gets pipe-shell. Neither path reaches the T-7914 _is_sampo change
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
- 2026-12-02T00:47:17Z created
- 2026-12-03T17:45:25Z dropped: stale: test_guard PluginChanges and DataPythonAfter both green on trunk (14 passed, 335 subtests, pytest -k 'PluginChanges or DataPythonAfter')
## Follow-ups captured
