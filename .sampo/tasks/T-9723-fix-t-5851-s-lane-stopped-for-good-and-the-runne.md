---
id: T-9723
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:57:27Z
updated: 2026-12-03T17:41:29Z
asked: derived
trigger: lane-stuck
trigger_key: a6a7bb4ce28194e2
inferred_deps: [T-5851]
inferred_why: T-5851: named in its request
---
# FIX: T-5851's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5851's lane stopped for good, and the runner won't resume it
> lane stuck: T-5851
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-aa4c321a5526f367d at 2b6d73d98de3 holds its work. Its last reasons: the land parked the lane: merge_conflict - 2026-12-01T22:34:58Z blocked: T-5851 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-22T18:58:56Z (merge conflict); attempt 2 at 2026-11-25T23:28:17Z (process ended with work uncommitted); attempt 3 at 2026-11-29T18:34:37Z (?)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5851: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T22:57:27Z created
- 2026-12-03T17:41:29Z dropped: stale: T-5851 was unblocked and is active again in a fresh lane (log 2026-12-03T07:40Z); the stuck-lane state this FIX names no longer exists
## Follow-ups captured
