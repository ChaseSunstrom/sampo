---
id: T-8650
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T06:28:30Z
updated: 2026-12-03T18:01:41Z
asked: derived
---
# Trunk is red on 3 StopOnlyWaits/PluginPins tests…
## Raw request
> Trunk is red on 3 StopOnlyWaits/PluginPins tests (test_builders_running_with_nothing_queued_end_the_turn, test_a_monitor_armed_with_nothing_queued_ends_the_turn, test_GuardFriction_an_update_is_never_covered_by_a_pin): fail with trunk's hooks.py too, so not from T-6757
> (a follow-up captured on T-6757)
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
- 2026-11-30T06:28:30Z created
- 2026-12-03T18:01:41Z dropped: stale: the 3 StopOnlyWaits/PluginPins tests pass on trunk foreman/build now (pytest test_hooks.py -k end_the_turn or never_covered_by_a_pin: 3 passed)
## Follow-ups captured
