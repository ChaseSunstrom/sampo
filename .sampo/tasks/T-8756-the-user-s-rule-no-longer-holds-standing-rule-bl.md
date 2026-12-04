---
id: T-8756
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T09:19:23Z
updated: 2026-12-03T17:46:44Z
asked: derived
---
# The user's rule no longer holds: Standing rule blocked_items: unblock and review blocked work constantly (standi…
## Raw request
> [steer-check 677097ac@8241f8d35dc6] fm genesis steer (T-2350): the user's rule `Standing rule blocked_items: unblock and review blocked work constantly (standi…` has the check `python3 plugin/tests/run.py test_standing_steers`, and at commit 8241f8d35dc6 it fails: exit 1: FAILED (1 classes: test_standing_steers.BatchSteers). Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-30T09:19:23Z created
- 2026-12-03T17:46:44Z dropped: stale: python3 plugin/tests/run.py test_standing_steers is OK on trunk now (19 tests, BatchSteers green)
## Follow-ups captured
