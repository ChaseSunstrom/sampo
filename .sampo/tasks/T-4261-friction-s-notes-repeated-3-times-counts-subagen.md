---
id: T-4261
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T11:59:46Z
updated: 2026-11-29T10:41:43Z
done_in: T-6716
---
# Friction's 'notes repeated 3+ times' counts SubagentStartContext (5x), which sends the…
## Raw request
> FIX: friction's 'notes repeated 3+ times' counts SubagentStartContext (5x), which sends the same short profile to every subagent on purpose (hooks.py:5459-5470); friction.py:316 excludes a hand-kept list of by-design events. Each hook event declares whether its note repeats by design, and friction reads that instead of a list; first red test in test_friction with a SubagentStartContext case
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
- 2026-11-11T11:59:46Z created
- 2026-11-26T01:50:40Z batched into T-6716
- 2026-11-29T10:41:43Z done in T-6716 (batch)
## Follow-ups captured
