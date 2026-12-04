---
id: T-9421
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:15Z
updated: 2026-12-03T17:32:21Z
asked: derived
---
# The user's rule no longer holds: a builder's first Read of an embedded unchanged range runs; only repeat reads g…
## Raw request
> [steer-check 69c1a7db@f25875b55e20] fm genesis steer (T-2350): the user's rule `a builder's first Read of an embedded unchanged range runs; only repeat reads g…` has the check `python3 plugin/tests/run.py test_hooks.ReadDedupe`, and at commit f25875b55e20 it fails: exit 124: run.py: stopped at its deadline. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-01T11:08:15Z created
- 2026-12-03T17:32:21Z dropped: stale: python3 plugin/tests/run.py test_hooks.ReadDedupe alone on trunk: 21 tests OK (the exit 124 was a deadline under load)
## Follow-ups captured
