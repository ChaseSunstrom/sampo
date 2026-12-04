---
id: T-5453
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T20:47:09Z
updated: 2026-11-26T01:50:28Z
batched_in: T-6691
---
# Sampo sessions refresh: at a session's stopping point (idle, nothing typed, no…
## Raw request
> FEATURE: sampo sessions refresh: at a session's stopping point (idle, nothing typed, no background work) apply an installed Claude Code update with /restart and set the model and effort each session should run (Sampo's repo xhigh, others high, Opus 5.5), the way ~/.cache/claude-ops/scripts/session_refresh.sh does by hand; covers local tmux sessions and the JARVIS box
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
- 2026-11-21T20:47:09Z created
- 2026-11-26T01:50:28Z batched into T-6691
## Follow-ups captured
