---
id: T-8776
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T10:26:02Z
updated: 2026-12-03T17:36:16Z
asked: derived
---
# test_guard.DataPythonAfter.test_data_python_ignores_what_runs_after and…
## Raw request
> FIX: test_guard.DataPythonAfter.test_data_python_ignores_what_runs_after and test_guard.PluginChanges.test_plugin_mcp_and_config_changes_need_the_users_yes are red on trunk (pytest -k 'DataPythonAfter or PluginChanges')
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
- 2026-11-30T10:26:02Z created
- 2026-12-03T17:36:16Z dropped: stale: on trunk edfdf46c83, pytest tests/test_guard.py -k 'DataPythonAfter or PluginChanges' passes (14 passed, 335 subtests)
## Follow-ups captured
