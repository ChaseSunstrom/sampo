---
id: T-8716
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T08:27:28Z
updated: 2026-12-03T17:47:06Z
asked: derived
---
# test_lanepilot.ExceptionLines is red on trunk: a CLI usage error prints a second 'e.g.:…
## Raw request
> test_lanepilot.ExceptionLines is red on trunk: a CLI usage error prints a second 'e.g.: sampo lane new' hint line (from 8b55555bd0, T-4151); the test expects one line. Decide: keep the hint and update the test, or drop the hint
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
- 2026-11-30T08:27:28Z created
- 2026-12-03T17:47:06Z dropped: done on trunk: a839afdf9a (T-8892) updated test_lanepilot.ExceptionLines to assert no 'e.g.:' hint (test_lanepilot.py:1180); python3 plugin/tests/run.py test_lanepilot is OK
## Follow-ups captured
