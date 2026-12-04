---
id: T-8509
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T02:18:30Z
updated: 2026-12-03T17:33:29Z
asked: derived
---
# On trunk 6f55c5dc8d, test_hooks…
## Raw request
> FIX: on trunk 6f55c5dc8d, test_hooks StopOnlyWaits.test_builders_running_with_nothing_queued_end_the_turn, StopOnlyWaits.test_a_monitor_armed_with_nothing_queued_ends_the_turn and PluginPins.test_GuardFriction_an_update_is_never_covered_by_a_pin fail with no change (waiting_on is empty)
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
- 2026-11-30T02:18:30Z created
- 2026-12-03T17:33:29Z dropped: stale: StopOnlyWaits.test_builders_running_with_nothing_queued_end_the_turn, StopOnlyWaits.test_a_monitor_armed_with_nothing_queued_ends_the_turn and PluginPins.test_GuardFriction_an_update_is_never_covered_by_a_pin all pass alone on trunk now (3 tests OK)
## Follow-ups captured
