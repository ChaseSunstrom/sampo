---
id: T-7410
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T17:27:13Z
updated: 2026-11-27T22:54:37Z
asked: derived
---
# The queue runner reloads its own code: between tasks, when Sampo's code tree on trunk…
## Raw request
> FEATURE: the queue runner reloads its own code: between tasks, when Sampo's code tree on trunk moved past the commit it started on, sampo run re-execs itself (in-flight lanes kept). Today every landed pipeline fix waits for a hand restart of sampo-run-foreman (T-7386, T-7409)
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
- 2026-11-27T17:27:13Z created
- 2026-11-27T22:54:37Z dropped: duplicate of T-7360 (urgent, planned, carries the design: sampo run re-execs at a round boundary with no merge under way and hands its live sessions over)
## Follow-ups captured
