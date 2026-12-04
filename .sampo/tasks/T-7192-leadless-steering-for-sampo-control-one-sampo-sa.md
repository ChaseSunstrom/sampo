---
id: T-7192
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T06:21:45Z
updated: 2026-12-02T15:26:31Z
asked: derived
done_in: T-8398
---
# Leadless steering for Sampo Control: one 'sampo say' inbox (CLI, web console, phone)…
## Raw request
> Leadless steering for Sampo Control: one 'sampo say' inbox (CLI, web console, phone) writes typed events (steer, requirement, priority, question, stop) to the bus; the runner and pilot read them each tick; a steer for a live lane reaches its builder at its next tool call through the existing hook context injection; an on-demand conductor session (Haiku first, a bigger model only when judgment is needed) starts only for events that need a decision, so no standing lead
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
- 2026-11-27T06:21:45Z created
- 2026-11-29T23:27:29Z batched into T-8398
- 2026-12-02T15:26:31Z done in T-8398 (batch)
## Follow-ups captured
