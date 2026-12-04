---
id: T-9553
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:58Z
updated: 2026-12-03T17:41:01Z
asked: derived
trigger: lane-stuck
trigger_key: f5e1e2ea53f11f9d
inferred_deps: [T-8561]
inferred_why: T-8561: named in its request
---
# FIX: T-8561's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8561's lane stopped for good, and the runner won't resume it
> lane stuck: T-8561
> CONTEXT: lane ~/.claude/foreman.lanes/T-8561 at 51e7970f85eb holds its work. Its last reasons: the land parked the lane: red_after_merge - 2026-12-01T01:50:20Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8561: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:58Z created
- 2026-12-03T17:41:01Z dropped: stale: T-8561 task unblocked (status planned) and its lane removed 2026-12-03
## Follow-ups captured
