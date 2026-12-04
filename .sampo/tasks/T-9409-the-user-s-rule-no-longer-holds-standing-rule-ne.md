---
id: T-9409
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:14Z
updated: 2026-12-03T18:00:31Z
asked: derived
---
# The user's rule no longer holds: Standing rule: never block on the user for a question about rules, gates or pro…
## Raw request
> [steer-check 2c38fab4@f25875b55e20] fm genesis steer (T-2350): the user's rule `Standing rule: never block on the user for a question about rules, gates or pro…` has the check `python3 plugin/tests/run.py test_judgment`, and at commit f25875b55e20 it fails: Command '['/usr/bin/python3', 'plugin/tests/run.py', 'test_judgment']' timed out after 900 seconds. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-03T18:00:31Z dropped: duplicate of T-10305: trunk red of test_judgment.SteerChecks (test_a_check_forged_into_decisions_md_by_hand_still_never_runs_a_shell IndexError, red alone now); T-10305 is planned for it
## Follow-ups captured
