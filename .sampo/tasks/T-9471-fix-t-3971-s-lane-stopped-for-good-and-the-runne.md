---
id: T-9471
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:18Z
updated: 2026-12-03T17:39:10Z
asked: derived
trigger: lane-stuck
trigger_key: 678568e74f96e113
inferred_deps: [T-3971]
inferred_why: T-3971: named in its request
---
# FIX: T-3971's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-3971's lane stopped for good, and the runner won't resume it
> lane stuck: T-3971
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/wf_317f4bfd-770-6 at 5ff80ee08a34 holds its work. Its last reasons: its builder stopped with nothing running in its lane for 23.7 h and never returned (its andon: - 2026-11-30T04:19:03Z blocked: its builder stopped with nothing running in its lane for 23.7 h and never returned (its andon: # ANDON: T-3971 frontier gap is null with the default settings); its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by t…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-3971: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:18Z created
- 2026-12-03T17:39:10Z dropped: stale: T-3971 is planned again (updated 2026-12-03T05:16), unblocked and back in the queue
## Follow-ups captured
