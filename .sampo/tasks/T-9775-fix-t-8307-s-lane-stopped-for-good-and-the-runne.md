---
id: T-9775
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:29:49Z
updated: 2026-12-03T17:43:04Z
asked: derived
trigger: lane-stuck
trigger_key: 291e785666414696
inferred_deps: [T-8307]
inferred_why: T-8307: named in its request
---
# FIX: T-8307's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8307's lane stopped for good, and the runner won't resume it
> lane stuck: T-8307
> CONTEXT: lane ~/.claude/foreman.lanes/T-8307 at 6f55c5dc8d03 holds its work. Its last reasons: its builder stopped with nothing running in its lane for 27.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it its builder stopped with nothing running in its lane for 27.1 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it - 2026-12-02T00:29:47Z blocked: its builder stopp…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8307: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:29:49Z created
- 2026-12-03T17:43:04Z dropped: stale: T-8307 was unblocked 2026-12-03T05:34 and is planned again (lane removed, re-queued); the FIX's done-when is met
## Follow-ups captured
