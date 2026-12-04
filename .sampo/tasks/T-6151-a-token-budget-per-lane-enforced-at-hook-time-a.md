---
id: T-6151
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:43:10Z
updated: 2026-11-26T01:51:48Z
asked: verbatim
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
batched_in: T-6844
---
# A token budget per lane, enforced at hook time. A brief carries a budget from its tier…
## Raw request
> FEATURE: A token budget per lane, enforced at hook time. A brief carries a budget from its tier and class (the median plus one MAD of that class's landed lanes). The PreToolUse hook reads the lane session's running total from its transcript. At 80% it adds one line saying "finish this step and commit, or report what blocks it". At 100% it denies new exploration (Read, Grep, Bash that is not a test or commit) and tells the builder to commit and report. The lane goes to the escalation path with its partial diff, never lost. sampo cost lists the lanes that hit the budget.
> CONTEXT: the slate from the 2026-11-22 token brainstorm, run on the local model: research/brainstorm-20261122-213324, 54 ideas, four lenses. These are the ideas that go past T-6122..T-6128 and T-6149, grounded in the 48 h measurement in that pack. Haiku builders take 185 turns at 56k median context (88k p90), so cache reads grow with turns × context. One lane, T-6102's builder, used 150 tool calls in 22 minutes.
> DONE-WHEN: a stub lane session past 80% of its budget gets the wrap-up line once; past 100% a Read is denied and a git commit passes; the budget comes from the class's landed lanes :: python3 plugin/tests/run.py test_hooks -k LaneTokenBudget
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
- 2026-11-23T03:43:10Z created
- 2026-11-26T01:51:48Z batched into T-6844
## Follow-ups captured
