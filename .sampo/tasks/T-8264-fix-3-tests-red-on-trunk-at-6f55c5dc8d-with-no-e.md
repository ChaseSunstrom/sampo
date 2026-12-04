---
id: T-8264
type: FIX
tier: S
status: captured
priority: urgent
scope: [plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: discovered
created: 2026-11-29T23:21:44Z
updated: 2026-12-03T02:59:46Z
asked: derived
batched_in: T-8449
---
# FIX!: 3 tests red on trunk at 6f55c5dc8d with no edits in the lane: test_hooks…
## Raw request
> FIX!: 3 tests red on trunk at 6f55c5dc8d with no edits in the lane: test_hooks StopOnlyWaits (test_builders_running_with_nothing_queued_end_the_turn, test_a_monitor_armed_with_nothing_queued_ends_the_turn: waiting_on is empty) and PluginPins.test_GuardFriction_an_update_is_never_covered_by_a_pin (expects 'update' in the guard's stderr, which reads 'Ward: blocked plugin …')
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
- 2026-11-29T23:21:44Z created
- 2026-11-29T23:28:28Z batched into T-8449
## Follow-ups captured
- [ ] FIX: test_hooks has 23 red tests on trunk (Approvals, PluginPins, PreToolUse core-grant; 750 run, 474 s): test_hooks.py fails unchanged on base 25d6ead41 (f-8ce0c001 discovered)
