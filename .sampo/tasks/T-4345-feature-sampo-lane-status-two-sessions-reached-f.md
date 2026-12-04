---
id: T-4345
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T17:28:05Z
updated: 2026-11-11T17:28:05Z
---
# FEATURE: sampo lane status. Two sessions reached for 'sampo lane status' and 'sampo lane…
## Raw request
> FEATURE: sampo lane status. Two sessions reached for 'sampo lane status' and 'sampo lane land --status' (friction digest 2026-11-11); today the running land's log was found only through /proc/PID/fd, and a 30-minute watch sat on the wrong file. One read-only call that says: is a land running (pid, since when), its current train and the lanes in it, the lanes it closed, left for a hand close (with the reason) or parked, the lanes accepted and waiting for the next train, each lane whose tip is ahead of the build branch (T-4341), the ship's state, and the log's path. --json too. Done when the call prints those from state alone in under a second with a land running and with none.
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
- 2026-11-11T17:28:05Z created
## Follow-ups captured
