---
id: T-9724
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T22:57:31Z
updated: 2026-12-03T17:41:32Z
asked: derived
trigger: lane-stuck
trigger_key: 2c6e8e9c04b8aba5
inferred_deps: [T-5859]
inferred_why: T-5859: named in its request
---
# FIX: T-5859's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5859's lane stopped for good, and the runner won't resume it
> lane stuck: T-5859
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-a5209d16bf5404bfa at 183039aff9be holds its work. Its last reasons: the land parked the lane: merge_conflict - 2026-12-01T22:33:21Z blocked: T-5859 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-22T18:59:03Z (merge conflict); attempt 2 at 2026-11-27T03:35:18Z (?); attempt 3 at 2026-11-29T18:34:37Z (?)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5859: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T22:57:31Z created
- 2026-12-03T17:41:32Z dropped: stale: T-5859 was unblocked 2026-12-03T05:40Z, old lane removed, builder brief rewritten; task is planned again
## Follow-ups captured
