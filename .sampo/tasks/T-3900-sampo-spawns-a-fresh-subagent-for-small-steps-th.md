---
id: T-3900
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T07:38:02Z
updated: 2026-12-02T22:30:21Z
batched_in: T-6695
---
# Sampo spawns a fresh subagent for small steps (the JARVIS box ran 7,816 subagent replies…
## Raw request
> Sampo spawns a fresh subagent for small steps (the JARVIS box ran 7,816 subagent replies on Opus in 5.5 hours, 2.3x this machine's): continue a running subagent through SendMessage when its context fits the next step, do a small step in the main thread, and route by work (UI and design on Opus, the rest Sonnet, lookups Haiku), with the hook that sees an Agent call naming the cheaper path (user 2026-11-08: 'we don't need Sampo to spawn a subagent for every little thing, we can reuse them and whatever, or you can do it')
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Look at the real surface first (K-701BFE): open the real thing the user looks at (the UI dashboard) and record what you see (sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-08T07:38:02Z created
- 2026-11-26T01:50:30Z batched into T-6695
- 2026-12-02T22:30:21Z reported again on 2026-11-08T19:25:20Z (K-701BFE, said 4x: remarkable and complete UI) while open; the work goes on
## Follow-ups captured
