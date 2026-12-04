---
id: T-8499
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T02:00:22Z
updated: 2026-12-03T17:57:56Z
asked: derived
---
# The test suite has no `wave_state`-after-archive case (see HIGH above).…
## Raw request
> the test suite has no `wave_state`-after-archive case (see HIGH above). `test_big_plan.py` `big_tiers_single_source` would pass if a renamed duplicate kept its own tier set
> (noticed by an agent; research T-6741-review)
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
- 2026-11-30T02:00:22Z created
- 2026-12-03T17:57:56Z dropped: done on trunk: plugin/tests/test_big_run.py:655 test_wave_state_and_close_count_an_archived_landed_child_as_landed covers wave_state after archive; test_big_plan.py:578 TiersSingleSource guards the tier set
## Follow-ups captured
