---
id: T-9877
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T03:18:59Z
updated: 2026-12-02T03:18:59Z
asked: derived
trigger: lane-stuck
trigger_key: 38af8f145c8b4937
inferred_deps: [T-8349]
inferred_why: T-8349: named in its request
---
# FIX: T-8349's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8349's lane stopped for good, and the runner won't resume it
> lane stuck: T-8349
> CONTEXT: lane ~/.claude/foreman.lanes/T-8349 at 15680109d3cf holds its work. Its last reasons: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) - 2026-12-02T03:18:55Z blocked: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) (resumed 3 times by the queue runner, the last on sonnet: no …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8349: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T03:18:59Z created
## Follow-ups captured
