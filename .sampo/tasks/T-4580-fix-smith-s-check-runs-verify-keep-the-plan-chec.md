---
id: T-4580
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T17:45:07Z
updated: 2026-11-28T06:55:30Z
done_in: T-6686
---
# FIX: Smith's check runs (verify, keep, the plan check's before run) let python write…
## Raw request
> FIX: Smith's check runs (verify, keep, the plan check's before run) let python write .pyc files into the worked tree's __pycache__; a source file rewritten with the same size in the same second is then served stale (seen in a test fixture, T-4571, 3 of 8 runs), and the cache folders are noise in the tree: run them with PYTHONDONTWRITEBYTECODE=1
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
- 2026-11-13T17:45:07Z created
- 2026-11-26T01:50:25Z batched into T-6686
- 2026-11-28T06:55:30Z done in T-6686 (batch)
## Follow-ups captured
