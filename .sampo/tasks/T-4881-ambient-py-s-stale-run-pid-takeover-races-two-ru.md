---
id: T-4881
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/ambient.py]
depends_on: []
source: discovered
created: 2026-11-17T08:03:34Z
updated: 2026-11-26T01:50:10Z
batched_in: T-6660
---
# ambient.py's stale run.pid takeover races: two runs can each unlink a stale pid file and…
## Raw request
> ambient.py's stale run.pid takeover races: two runs can each unlink a stale pid file and both start (pre-existing; seen by the T-3277 reviewer). Take it over with an atomic rename or O_EXCL create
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
- 2026-11-17T08:03:34Z created
- 2026-11-26T01:50:10Z batched into T-6660
## Follow-ups captured
