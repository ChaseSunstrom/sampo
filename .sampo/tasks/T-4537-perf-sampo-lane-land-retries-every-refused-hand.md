---
id: T-4537
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T00:38:47Z
updated: 2026-11-26T01:50:52Z
batched_in: T-6739
---
# PERF: sampo lane land retries every refused hand close on each cycle while it holds the…
## Raw request
> PERF: sampo lane land retries every refused hand close on each cycle while it holds the train lock: on 2026-11-12 the T-4138 close re-ran about 250 linked test modules for 30+ minutes (they had timed out the cycle before, same tip, same reason) and a full lane verify ran beside it, so a nine-lane train waited 17 minutes for the lock. A hand close refused for a timeout or missing evidence at an unchanged tip is not retried until the tip or the task changes; and the land releases the train lock before its hand closes and trunk verify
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
- 2026-11-13T00:38:47Z created
- 2026-11-26T01:50:52Z batched into T-6739
## Follow-ups captured
