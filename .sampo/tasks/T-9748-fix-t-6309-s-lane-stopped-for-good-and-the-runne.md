---
id: T-9748
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:28:23Z
updated: 2026-12-03T17:45:25Z
asked: derived
trigger: lane-stuck
trigger_key: a9713d59c48986d6
inferred_deps: [T-6309]
inferred_why: T-6309: named in its request
---
# FIX: T-6309's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6309's lane stopped for good, and the runner won't resume it
> lane stuck: T-6309
> CONTEXT: lane ~/.claude/foreman/.claude/worktrees/agent-a3365bf1b852a5962 at ed2d6bb81d57 holds its work. Its last reasons: - 2026-12-01T22:33:19Z blocked: T-6309 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-29T19:32:39Z (the lane pilot asked for changes); attempt 2 at 2026-11-29T21:36:26Z (?); attempt 3 at 2026-11-30T16:39:42Z (?)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6309: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:28:23Z created
- 2026-12-03T17:45:25Z dropped: stale: T-6309 is active again, focused 2026-12-03T06:17Z, follow-ups settled 13:18Z
## Follow-ups captured
