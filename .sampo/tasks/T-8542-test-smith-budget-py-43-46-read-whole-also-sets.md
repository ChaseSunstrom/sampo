---
id: T-8542
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T03:16:59Z
updated: 2026-12-03T17:57:53Z
asked: derived
---
# - test_smith_budget.py:43-46 — `read_whole` also sets `in` for judge and aside replies…
## Raw request
> - test_smith_budget.py:43-46 — `read_whole` also sets `in` for judge and aside replies from the previous run body (`f.seen[-1]`). Harmless today
> (noticed by an agent; research T-8429-review)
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
- 2026-11-30T03:16:59Z created
- 2026-12-03T17:57:53Z dropped: stale: read_whole no longer exists in plugin/tests/test_smith_budget.py on trunk (git grep read_whole finds no test file with it); the noted harmless helper is gone
## Follow-ups captured
