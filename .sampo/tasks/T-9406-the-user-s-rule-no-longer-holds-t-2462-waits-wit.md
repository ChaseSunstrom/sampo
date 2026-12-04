---
id: T-9406
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:14Z
updated: 2026-12-03T18:00:21Z
asked: derived
---
# The user's rule no longer holds: T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i…
## Raw request
> [steer-check 078b04e3@f25875b55e20] fm genesis steer (T-2350): the user's rule `T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i…` has the check `python3 plugin/tests/run.py test_hooks`, and at commit f25875b55e20 it fails: Command '['/usr/bin/python3', 'plugin/tests/run.py', 'test_hooks']' timed out after 900 seconds. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-03T18:00:21Z dropped: stale: test_hooks (with test_core, test_loop) ran 1016 tests; only test_core.LazyPatterns red, test_hooks green; the 900 s timeout was load
## Follow-ups captured
