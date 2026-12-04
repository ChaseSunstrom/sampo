---
id: T-7795
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T00:34:05Z
updated: 2026-11-29T00:34:05Z
asked: derived
---
# long.py run(): a BudgetError from sbudget.reserve() for a later goal, after an earlier…
## Raw request
> FIX: long.py run(): a BudgetError from sbudget.reserve() for a later goal, after an earlier goal in the same session-arm run spent, is a refusal: no cooldown written, so the night retries; make it a _SpentError (the goal's spend already happened)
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
- 2026-11-29T00:34:05Z created
## Follow-ups captured
