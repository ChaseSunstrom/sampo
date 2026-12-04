---
id: T-9543
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:25Z
updated: 2026-12-01T15:46:25Z
asked: derived
trigger: lane-stuck
trigger_key: 1964a6b3663607e2
inferred_deps: [T-8309]
inferred_why: T-8309: named in its request
---
# FIX: T-8309's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8309's lane stopped for good, and the runner won't resume it
> lane stuck: T-8309
> CONTEXT: lane ~/.claude/foreman.lanes/T-8309 at b5e12f884994 holds its work. Its last reasons: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) - 2026-12-01T05:41:18Z blocked: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8309: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:25Z created
## Follow-ups captured
