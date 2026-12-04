---
id: T-6153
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
# The true price of a tool result. sampo cost charges each tool result its downstream…
## Raw request
> FEATURE: The true price of a tool result. sampo cost charges each tool result its downstream cost: its tokens times the turns that follow it in that session (every later turn re-reads it from cache), plus its cache write. It ranks tools, commands and files by that price per role, so the shrinkers (T-6149), the Read gate (T-6125) and the budget aim at what actually costs. Builder final reports and briefs are priced the same way.
> CONTEXT: the slate from the 2026-11-22 token brainstorm, run on the local model: research/brainstorm-20261122-213324, 54 ideas, four lenses. These are the ideas that go past T-6122..T-6128 and T-6149, grounded in the 48 h measurement in that pack. Haiku builders take 185 turns at 56k median context (88k p90), so cache reads grow with turns × context. One lane, T-6102's builder, used 150 tool calls in 22 minutes.
> DONE-WHEN: on a stub transcript a 10k-char result at turn 2 of 50 is priced at its tokens × 48 turns × the cache-read rate plus its write, and sampo cost --tool-price ranks it first :: python3 plugin/tests/run.py test_cost -k ToolPrice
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
