---
id: T-9411
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:14Z
updated: 2026-12-03T18:00:28Z
asked: derived
---
# The user's rule no longer holds: Standing rule: when a task finishes, keep working the rest of the queue (open t…
## Raw request
> [steer-check 9ceb59f6@f25875b55e20] fm genesis steer (T-2350): the user's rule `Standing rule: when a task finishes, keep working the rest of the queue (open t…` has the check `python3 plugin/tests/run.py test_drive_side test_hooks.Stop`, and at commit f25875b55e20 it fails: Command '['/usr/bin/python3', 'plugin/tests/run.py', 'test_drive_side', 'test_hooks.Stop']' timed out after 900 seconds. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-03T18:00:28Z dropped: stale: test_drive_side test_hooks.Stop is green alone on trunk now (91 tests OK in 255 s); the 900 s timeout was load
## Follow-ups captured
