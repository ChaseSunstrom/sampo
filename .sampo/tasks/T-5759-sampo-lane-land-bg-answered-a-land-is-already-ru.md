---
id: T-5759
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:58Z
updated: 2026-11-22T08:14:58Z
---
# Sampo lane land --bg answered 'A land is already running' when none was: train.landing()…
## Raw request
> sampo lane land --bg answered 'A land is already running' when none was: train.landing() probes by taking the land lock for a moment, so a concurrent probe (sampo ui --json polls it) holding it that instant reads as a running land; the probe should not count another probe (read the holder's mark, or a separate probe lock)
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
- 2026-11-22T08:14:58Z created
## Follow-ups captured
