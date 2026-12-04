---
id: T-7041
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T00:59:08Z
updated: 2026-11-29T23:26:37Z
asked: derived
inferred_deps: [T-6149]
inferred_why: T-6149: named in its request
batched_in: T-8357
---
# Check whether a PostToolUse hook can replace Read, Grep and MCP output in Claude Code.…
## Raw request
> FEATURE: Check whether a PostToolUse hook can replace Read, Grep and MCP output in Claude Code. Schema in 2.1.332 takes updatedToolOutput for any tool; the runtime gate that drops a rewrite is unresolved. If it applies, widen the compact-output matcher (plugin/hooks/compact) to those tools with tests per response shape (T-6149 follow-up)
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
- 2026-11-27T00:59:08Z created
- 2026-11-29T23:26:37Z batched into T-8357
## Follow-ups captured
