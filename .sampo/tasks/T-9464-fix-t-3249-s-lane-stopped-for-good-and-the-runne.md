---
id: T-9464
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:42:55Z
updated: 2026-12-03T17:38:55Z
asked: derived
trigger: lane-stuck
trigger_key: b3e8dde652f8f1cb
inferred_deps: [T-3249]
inferred_why: T-3249: named in its request
---
# FIX: T-3249's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-3249's lane stopped for good, and the runner won't resume it
> lane stuck: T-3249
> CONTEXT: lane ~/.claude/foreman.lanes/T-3249 at d212ca2eacf1 holds its work. Its last reasons: the land parked the lane: red_after_merge - 2026-11-30T04:21:40Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-3249: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:42:55Z created
- 2026-12-03T17:38:55Z dropped: stale: T-3249 is planned again (updated 2026-12-03T06:22), unblocked and back in the queue
## Follow-ups captured
