---
id: T-0798
type: FEATURE
tier: M
status: deferred
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-10-14T15:55:22Z
updated: 2026-11-22T22:26:53Z
revisit: 2026-11-24
---
# Later from T-0760: Recovery: transcript repair, blackstart, crash-loop quarantine, replay
## Raw request
> Later from T-0760: Recovery: transcript repair, blackstart, crash-loop quarantine, replay gates (14 ideas; brainstorm-20261014 cluster resilience: no incident)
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
- 2026-10-14T15:55:22Z created
- 2026-10-14T19:45:49Z deferred: a 'later' brainstorm cluster: it waits on the evidence its title names (real use, an incident, a Claude Code event), not on ideas; the 2026-10-14 loop stopped dry (revisit 2026-10-28)
- 2026-10-28T09:56:20Z deferred: revisited 2026-10-28: the evidence its title waits on (real use, an incident, a Claude Code event) hasn't come; checked again in two weeks (revisit 2026-11-11)
- 2026-11-17T15:11:51Z deferred: weekly usage at 71% against the 75% floor, with kith sharing the half; the in-flight lands, closes and ship come first (revisit 2026-11-24)
- 2026-11-22T22:26:53Z brainstorm: the incident this waited on has happened (two reboots killed a land and builders in one day). The unattended trigger is filed as T-6008 (the tick runs the safe subset of sampo recover); the rest of this cluster (transcript repair, crash-loop quarantine) still waits.
## Follow-ups captured
