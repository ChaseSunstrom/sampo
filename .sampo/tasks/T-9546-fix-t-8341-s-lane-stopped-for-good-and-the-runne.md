---
id: T-9546
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:36Z
updated: 2026-12-01T15:46:36Z
asked: derived
trigger: lane-stuck
trigger_key: 5c3b17e39e194080
inferred_deps: [T-8341]
inferred_why: T-8341: named in its request
---
# FIX: T-8341's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8341's lane stopped for good, and the runner won't resume it
> lane stuck: T-8341
> CONTEXT: lane ~/.claude/foreman.lanes/T-8341 at 4f6baeb23fc9 holds its work. Its last reasons: the land parked the lane: red_after_merge - 2026-12-01T13:38:59Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8341: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:36Z created
## Follow-ups captured
