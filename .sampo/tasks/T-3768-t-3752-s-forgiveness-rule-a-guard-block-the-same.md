---
id: T-3768
type: FIX
tier: L
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T23:29:14Z
updated: 2026-12-03T17:49:55Z
---
# T-3752's forgiveness rule (a guard block the same session rewrites spends no risk point)…
## Raw request
> FIX: T-3752's forgiveness rule (a guard block the same session rewrites spends no risk point) matches the retry by text similarity, same tool, within 600 s, and only the plain rewrite case is tested; add a test that a lookalike second attempt at the same blocked act (same target, a trivially reworded command) is still charged, and tighten the match to the block's category and target if it isn't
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
- 2026-11-07T23:29:14Z created
- 2026-12-03T17:49:55Z dropped: done on trunk: plugin/lib/sampo/risk.py pick()/_rewrite (T-4742) charges a pass that still names the blocked target or is cosmetic; plugin/tests/test_risk_collisions.py:136 test_a_pass_that_still_names_the_blocked_target_is_no_rewrite and :80/:103 cosmetic-retry tests, test_risk_collisions green (52 tests OK)
## Follow-ups captured
