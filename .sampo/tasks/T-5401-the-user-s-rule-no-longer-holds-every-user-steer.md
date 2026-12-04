---
id: T-5401
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-20T08:40:24Z
updated: 2026-11-26T01:51:23Z
batched_in: T-6799
---
# The user's rule no longer holds: Every user steer becomes a standing rule plus an automatic check in the same ta…
## Raw request
> [steer-check ddff4127@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Every user steer becomes a standing rule plus an automatic check in the same ta…` has the check `python3 plugin/tests/run.py test_judgment.SteerChecks`, and at commit a5f7e2086016 it fails: exit 1: FAILED (1 classes: test_judgment.SteerChecks). Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-20T08:40:24Z created
- 2026-11-26T01:51:23Z batched into T-6799
## Follow-ups captured
