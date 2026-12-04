---
id: T-7457
type: PERFORMANCE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T20:08:07Z
updated: 2026-11-29T23:27:57Z
asked: derived
inferred_deps: [T-7060]
inferred_why: T-7060: named in its request
batched_in: T-8422
---
# CLEAN: pipewatch poll cost: 3 s poll = ~28,800 polls/day, each runs journalctl +…
## Raw request
> CLEAN: pipewatch poll cost: 3 s poll = ~28,800 polls/day, each runs journalctl + systemctl and bus.live(); measure, then back off when healthy or cache lead() (T-7060 operator lens)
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
- 2026-11-27T20:08:07Z created
- 2026-11-29T23:27:57Z batched into T-8422
## Follow-ups captured
