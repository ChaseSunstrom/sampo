---
id: T-9407
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:14Z
updated: 2026-12-03T18:03:20Z
asked: derived
---
# The user's rule no longer holds: Standing rule: exam recall for #1 is reported per language and per bug type, wi…
## Raw request
> [steer-check 19196e74@f25875b55e20] fm genesis steer (T-2350): the user's rule `Standing rule: exam recall for #1 is reported per language and per bug type, wi…` has the check `python3 plugin/tests/run.py test_exam`, and at commit f25875b55e20 it fails: Command '['/usr/bin/python3', 'plugin/tests/run.py', 'test_exam']' timed out after 900 seconds. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-03T18:03:20Z dropped: duplicate of T-10307: trunk red test_exam.LanesKind (drill, main-conflict cause None) and test_verify_check.VerifyCheck, both red alone now; T-10307 is captured for exactly those classes
## Follow-ups captured
