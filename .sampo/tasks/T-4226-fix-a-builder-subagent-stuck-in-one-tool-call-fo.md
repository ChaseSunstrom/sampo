---
id: T-4226
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T09:53:40Z
updated: 2026-11-26T01:50:13Z
batched_in: T-6664
---
# FIX: a builder subagent stuck in one tool call for hours is never noticed: on another…
## Raw request
> FIX: a builder subagent stuck in one tool call for hours is never noticed: on another project two builders sat 240 and 190 minutes on a single test command (one's task was already done by the main thread) while the main session worked around them, holding two agent slots. Sampo sees every subagent tool call (PreToolUse carries the agent id): stamp each agent's current call start; when one call runs past 3x that command's typical time (ledger medians; 20 min floor), the main session's next note names the agent, the command and the age with the action (stop it, or message it), and fm-builder's brief gives every test and build command a timeout. Any project; no model call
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
- 2026-11-11T09:53:40Z created
- 2026-11-26T01:50:13Z batched into T-6664
## Follow-ups captured
