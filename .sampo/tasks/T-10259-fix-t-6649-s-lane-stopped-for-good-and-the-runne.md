---
id: T-10259
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T00:14:50Z
updated: 2026-12-03T17:48:38Z
asked: derived
trigger: lane-stuck
trigger_key: 8b8d6e719238fc2c
inferred_deps: [T-6649]
inferred_why: T-6649: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-6649's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6649's lane stopped for good, and the runner won't resume it
> lane stuck: T-6649
> CONTEXT: lane ~/.claude/foreman.lanes/T-6649 at 3a7ca949f063 holds its work. Its last reasons: the land parked the lane: red_after_merge the land parked the lane: red_after_merge - 2026-12-03T00:14:47Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6649: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-03T00:14:50Z created
- 2026-12-03T17:48:38Z dropped: stale: T-6649 is active again in a new lane (moved 2026-12-03T06:44Z, work resumed 13:22Z); the parked lane named here is superseded
## Follow-ups captured
