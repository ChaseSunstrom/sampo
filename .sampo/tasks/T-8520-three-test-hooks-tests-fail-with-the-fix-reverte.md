---
id: T-8520
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T02:38:19Z
updated: 2026-12-03T18:01:38Z
asked: derived
---
# Three test_hooks tests fail with the fix reverted too:…
## Raw request
> three test_hooks tests fail with the fix reverted too: test_GuardFriction_an_update_is_never_covered_by_a_pin, test_a_monitor_armed_with_nothing_queued_ends_the_turn, test_builders_running_with_nothing_queued_end_the_turn (pre-existing, T-6752 full run)
> (a follow-up captured on T-6752)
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
- 2026-11-30T02:38:19Z created
- 2026-12-03T18:01:38Z dropped: stale: the 3 test_hooks tests (test_GuardFriction_an_update_is_never_covered_by_a_pin, test_a_monitor_armed_with_nothing_queued_ends_the_turn, test_builders_running_with_nothing_queued_end_the_turn) pass on trunk foreman/build now (pytest -k run, 3 passed)
## Follow-ups captured
