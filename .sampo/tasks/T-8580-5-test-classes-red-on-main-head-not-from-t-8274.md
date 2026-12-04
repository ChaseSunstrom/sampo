---
id: T-8580
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T04:37:05Z
updated: 2026-12-03T17:35:47Z
asked: derived
---
# 5 test classes red on main HEAD, not from T-8274: test_guard.PluginChanges,…
## Raw request
> FIX: 5 test classes red on main HEAD, not from T-8274: test_guard.PluginChanges, test_hooks.PluginPins (GuardFriction pin), test_hooks.StopOnlyWaits (2 tests), test_guard.DataPythonAfter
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
- 2026-11-30T04:37:05Z created
- 2026-12-03T17:35:47Z dropped: stale: test_guard.PluginChanges, test_hooks.PluginPins, test_hooks.StopOnlyWaits, test_guard.DataPythonAfter all green alone on trunk edfdf46c83 (61 tests OK)
## Follow-ups captured
