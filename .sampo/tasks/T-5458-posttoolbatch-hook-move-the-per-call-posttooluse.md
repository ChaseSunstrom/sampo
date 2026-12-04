---
id: T-5458
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T20:47:14Z
updated: 2026-11-26T01:51:26Z
batched_in: T-6802
---
# PostToolBatch hook: move the per-call PostToolUse work that can run once per batch of…
## Raw request
> PERF: PostToolBatch hook: move the per-call PostToolUse work that can run once per batch of parallel tool calls (touched-file records, ambient test triggers, progress line) to one PostToolBatch call; measure hook spawns per turn before and after
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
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
- 2026-11-21T20:47:14Z created
- 2026-11-26T01:51:26Z batched into T-6802
## Follow-ups captured
