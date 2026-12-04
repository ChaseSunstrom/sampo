---
id: T-9728
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:57:53Z
updated: 2026-12-03T17:41:46Z
asked: derived
trigger: lane-stuck
trigger_key: 98f2366a9194a730
inferred_deps: [T-6357]
inferred_why: T-6357: named in its request
---
# FIX: T-6357's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6357's lane stopped for good, and the runner won't resume it
> lane stuck: T-6357
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-a5be60bd5083a9c44 at 1817910a20ae holds its work. Its last reasons: the land parked the lane: red_after_merge - 2026-12-01T22:34:55Z blocked: T-6357 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-27T22:47:54Z (?); attempt 2 at 2026-11-28T04:45:13Z (?); attempt 3 at 2026-11-29T20:49:40Z (?)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6357: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T22:57:53Z created
- 2026-12-03T17:41:46Z dropped: stale: T-6357 was unblocked 2026-12-03T05:29Z, old lane removed, new builder brief written; task is planned again
## Follow-ups captured
