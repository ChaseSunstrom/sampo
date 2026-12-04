---
id: T-8493
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-30T01:35:51Z
updated: 2026-12-03T17:52:54Z
asked: derived
---
# test_hooks.StopOnlyWaits.test_a_monitor_armed_with_nothing_queued_ends_the_turn fails on…
## Raw request
> test_hooks.StopOnlyWaits.test_a_monitor_armed_with_nothing_queued_ends_the_turn fails on the base commit: 'bmon1' not in waiting_on ([]) at test_hooks.py:512 (found by T-6727's test run; it fails with T-6727's hooks change reverted too)
> (a follow-up captured on T-6727)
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
- 2026-11-30T01:35:51Z created
- 2026-12-03T17:52:54Z dropped: stale: plugin/tests/test_hooks.py -k test_a_monitor_armed_with_nothing_queued_ends_the_turn passes on trunk edfdf46c83 (1 passed)
## Follow-ups captured
