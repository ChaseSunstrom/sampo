---
id: T-7796
type: CLEAN
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T00:34:06Z
updated: 2026-12-03T17:29:03Z
asked: derived
---
# test_guard_script_scale hard_budget_best_of selects a test that checks crowding() only:…
## Raw request
> CLEAN: test_guard_script_scale hard_budget_best_of selects a test that checks crowding() only: the criterion's -k passes without a best-of check; rename or test the best-of loop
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
- 2026-11-29T00:34:06Z created
- 2026-12-03T17:29:03Z dropped: stale: test_guard_script_scale has no hard_budget_best_of or crowding()-only test on trunk; test_a_long_script_is_read_inside_the_hard_budget (plugin/tests/test_guard_script_scale.py:97) now runs the best-of-5 loop and asserts min(took) under a cpu_scale*cpu_contention bound
## Follow-ups captured
