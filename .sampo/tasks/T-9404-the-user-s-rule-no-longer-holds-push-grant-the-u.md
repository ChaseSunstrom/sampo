---
id: T-9404
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:14Z
updated: 2026-12-03T18:00:15Z
asked: derived
---
# The user's rule no longer holds: Push grant: the user said "feel free to push to main at any time without asking…
## Raw request
> [steer-check 84ddc3b5@f25875b55e20] fm genesis steer (T-2350): the user's rule `Push grant: the user said "feel free to push to main at any time without asking…` has the check `python3 plugin/tests/run.py test_ship.Ship`, and at commit f25875b55e20 it fails: exit 124: run.py: stopped at its deadline. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-01T11:08:14Z created
- 2026-12-03T18:00:15Z dropped: stale: python3 plugin/tests/run.py test_ship.Ship is green alone on trunk now (83 tests OK); the exit 124 was a load deadline
## Follow-ups captured
