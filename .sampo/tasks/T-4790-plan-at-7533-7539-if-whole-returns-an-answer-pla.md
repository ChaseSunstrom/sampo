---
id: T-4790
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T07:10:42Z
updated: 2026-11-30T02:10:32Z
done_in: T-6601
---
# - `_plan` at 7533-7539: if `_whole` returns an answer plan, `_plan_problem` reads…
## Raw request
> - `_plan` at 7533-7539: if `_whole` returns an answer plan, `_plan_problem` reads `run.plan["criteria"]` and raises `KeyError`. This predates the commit
> (noticed by an agent; research T-4293-review)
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
- 2026-11-16T07:10:42Z created
- 2026-11-26T01:49:26Z batched into T-6601
- 2026-11-30T02:10:32Z done in T-6601 (batch)
## Follow-ups captured
