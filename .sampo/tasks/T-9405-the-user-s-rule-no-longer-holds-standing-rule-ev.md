---
id: T-9405
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:14Z
updated: 2026-12-03T18:00:18Z
asked: derived
---
# The user's rule no longer holds: Standing rule: every capability Genesis builds must be called by a real session…
## Raw request
> [steer-check f52d7368@f25875b55e20] fm genesis steer (T-2350): the user's rule `Standing rule: every capability Genesis builds must be called by a real session…` has the check `python3 plugin/tests/run.py test_genesis.GenesisCheck test_hooks.SessionStart`, and at commit f25875b55e20 it fails: exit 124: run.py: stopped at its deadline. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-03T18:00:18Z dropped: stale: test_genesis.GenesisCheck test_hooks.SessionStart is green alone on trunk now (49 tests OK); the exit 124 was a load deadline
## Follow-ups captured
