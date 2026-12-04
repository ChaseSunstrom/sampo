---
id: T-9813
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:51:02Z
updated: 2026-12-03T17:46:52Z
asked: derived
dropped_as: mistake
---
# Recurring obstacle: exit 0 on any failure, with each failing class's report. (met 3…
## Raw request
> Recurring obstacle: exit 0 on any failure, with each failing class's report. (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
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
- 2026-12-02T00:51:02Z created
- 2026-12-03T17:46:52Z dropped: not an obstacle: the phrase is the docstring of plugin/tests/run.py:4, which reads 'Exit 1 on any failure, with each failing class's report' (nonzero on failure); no failing command was captured
## Follow-ups captured
