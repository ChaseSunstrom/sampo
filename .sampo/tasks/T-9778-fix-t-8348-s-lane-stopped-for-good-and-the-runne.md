---
id: T-9778
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:29:58Z
updated: 2026-12-03T17:47:03Z
asked: derived
trigger: lane-stuck
trigger_key: f2c467b22b9c064a
inferred_deps: [T-8348]
inferred_why: T-8348: named in its request
---
# FIX: T-8348's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8348's lane stopped for good, and the runner won't resume it
> lane stuck: T-8348
> CONTEXT: lane ~/.claude/foreman.lanes/T-8348 at ff86b92f2ec2 holds its work. Its last reasons: its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it - 2026-12-02T00:29:57Z blocked: its builder stopp…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8348: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:29:58Z created
- 2026-12-03T17:47:03Z dropped: stale: T-8348 was unblocked 2026-12-03T05:33 and has a builder brief again (planned); done-when met
## Follow-ups captured
