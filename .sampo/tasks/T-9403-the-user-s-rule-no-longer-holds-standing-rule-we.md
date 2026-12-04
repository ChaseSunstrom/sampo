---
id: T-9403
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:13Z
updated: 2026-12-03T18:00:13Z
asked: derived
---
# The user's rule no longer holds: Standing rule: weakness-finding uses signals Foreman didn't author: outcome sur…
## Raw request
> [steer-check 5f514212@f25875b55e20] fm genesis steer (T-2350): the user's rule `Standing rule: weakness-finding uses signals Foreman didn't author: outcome sur…` has the check `python3 plugin/tests/run.py test_exam.ExamAuthors`, and at commit f25875b55e20 it fails: exit 124: run.py: stopped at its deadline. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-12-01T11:08:13Z created
- 2026-12-03T18:00:13Z dropped: stale: python3 plugin/tests/run.py test_exam.ExamAuthors is green alone on trunk now (17 tests OK); the exit 124 was a load deadline
## Follow-ups captured
