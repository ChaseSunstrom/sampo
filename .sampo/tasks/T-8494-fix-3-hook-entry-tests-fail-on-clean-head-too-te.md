---
id: T-8494
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T01:41:01Z
updated: 2026-12-03T07:24:30Z
asked: derived
---
# FIX: 3 hook-entry tests fail on clean HEAD too: test_hooks…
## Raw request
> FIX: 3 hook-entry tests fail on clean HEAD too: test_hooks PluginPins.test_GuardFriction_an_update_is_never_covered_by_a_pin (guard text lacks 'update'), StopOnlyWaits.test_a_monitor_armed_with_nothing_queued_ends_the_turn and test_builders_running_with_nothing_queued_end_the_turn (drive waiting_on empty)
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
- 2026-11-30T01:41:01Z created
- 2026-12-03T07:24:30Z dropped: stale: the 3 named tests (PluginPins.test_GuardFriction_an_update_is_never_covered_by_a_pin, StopOnlyWaits.test_a_monitor_armed_with_nothing_queued_ends_the_turn, test_builders_running_with_nothing_queued_end_the_turn) pass on trunk now (pytest 3 passed)
## Follow-ups captured
