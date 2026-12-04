---
id: T-9475
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:28Z
updated: 2026-12-03T17:39:18Z
asked: derived
trigger: lane-stuck
trigger_key: 7d90054910912914
inferred_deps: [T-4978]
inferred_why: T-4978: named in its request
---
# FIX: T-4978's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-4978's lane stopped for good, and the runner won't resume it
> lane stuck: T-4978
> CONTEXT: lane ~/.claude/foreman.lanes/T-4978 at 7199216e8f22 holds its work. Its last reasons: the land parked the lane: merge_conflict - 2026-11-27T16:49:42Z blocked: the land parked the lane: merge_conflict (resumed 2 times by the queue runner: no more resumes)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-4978: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:28Z created
- 2026-12-03T17:39:18Z dropped: stale: T-4978 is active now (updated 2026-12-03), no longer stopped for good
## Follow-ups captured
