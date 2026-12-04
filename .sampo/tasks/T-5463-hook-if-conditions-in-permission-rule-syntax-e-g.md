---
id: T-5463
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T20:47:15Z
updated: 2026-11-26T01:51:26Z
batched_in: T-6802
---
# Hook "if" conditions in permission-rule syntax (e.g. Bash(git *)) so…
## Raw request
> PERF: hook "if" conditions in permission-rule syntax (e.g. Bash(git *)) so PreToolUse/PostToolUse hooks that only judge some commands are not spawned for every tool call; count spawns per turn before and after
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
- 2026-11-21T20:47:15Z created
- 2026-11-26T01:51:26Z batched into T-6802
## Follow-ups captured
