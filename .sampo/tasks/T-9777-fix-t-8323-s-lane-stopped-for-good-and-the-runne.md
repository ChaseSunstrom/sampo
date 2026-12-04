---
id: T-9777
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:29:55Z
updated: 2026-12-03T17:44:15Z
asked: derived
trigger: lane-stuck
trigger_key: 3ee61997a29a7c42
inferred_deps: [T-8323]
inferred_why: T-8323: named in its request
---
# FIX: T-8323's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8323's lane stopped for good, and the runner won't resume it
> lane stuck: T-8323
> CONTEXT: lane ~/.claude/foreman.lanes/T-8323 at ffd94a091f84 holds its work. Its last reasons: its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it its builder stopped with nothing running in its lane for 26.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it - 2026-12-02T00:29:54Z blocked: its builder stopp…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8323: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:29:55Z created
- 2026-12-03T17:44:15Z dropped: stale: T-8323 is now active (focused 2026-12-03), so the stuck-lane condition is cleared
## Follow-ups captured
