---
id: T-7518
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T00:01:52Z
updated: 2026-11-29T23:25:16Z
asked: derived
batched_in: T-8287
---
# The calling-card ranker scores shared generic words (module, test, Python) above the…
## Raw request
> FIX: the calling-card ranker scores shared generic words (module, test, Python) above the lexical floor, so builder briefs name off-task cards: py-unused-imports for a briefs-name-line-ranges task, 3 of 4 named cards in T-5762/T-5965/T-5985/T-6027. Test first: the T-5965 title must not rank py-unused-imports first; py-outline must rank in its top 3.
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
- 2026-11-28T00:01:52Z created
- 2026-11-29T23:25:16Z batched into T-8287
## Follow-ups captured
