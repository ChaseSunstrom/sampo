---
id: T-9128
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-30T23:26:28Z
updated: 2026-12-03T17:41:34Z
asked: derived
trigger: self
---
# Claude Code 2.1.333 (Claude Code): guard fixtures and hook smoke failed (fm canary)
## Raw request
> Claude Code 2.1.333 (Claude Code): guard fixtures and hook smoke failed (fm canary)
> CONTEXT: Claude Code changed from 2.1.332 (Claude Code) to 2.1.333 (Claude Code)
> CONTEXT: guard fixtures and hook smoke: TaskCompleted: [0] (expected [2])
> DONE-WHEN: fm canary passes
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
- 2026-11-30T23:26:28Z created
- 2026-12-03T17:41:34Z dropped: stale: sampo canary passes on Claude Code 2.1.335 (2 checks passed: guard fixtures and hook smoke, guard replay); the 2.1.333 TaskCompleted smoke failure no longer reproduces
## Follow-ups captured
