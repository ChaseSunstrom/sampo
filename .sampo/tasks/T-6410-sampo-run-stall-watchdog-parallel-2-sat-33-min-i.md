---
id: T-6410
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T14:17:38Z
updated: 2026-11-26T01:50:51Z
asked: derived
inferred_deps: [T-5378]
inferred_why: T-5378: named in its request
batched_in: T-6737
---
# Sampo run stall watchdog: --parallel 2 sat 33 min in a futex wait (merge future or a…
## Raw request
> FIX: sampo run stall watchdog: --parallel 2 sat 33 min in a futex wait (merge future or a lane session with no child) after T-5378; when no child and no log line for N min, name the wait, recover the lane, move on; test on a 500-task queue (split from T-6409)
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
- 2026-11-25T14:17:38Z created
- 2026-11-26T01:50:51Z batched into T-6737
## Follow-ups captured
