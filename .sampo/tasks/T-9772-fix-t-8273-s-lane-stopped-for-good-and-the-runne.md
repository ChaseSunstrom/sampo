---
id: T-9772
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:29:40Z
updated: 2026-12-03T17:47:33Z
asked: derived
trigger: lane-stuck
trigger_key: ff87d1bba711fb83
inferred_deps: [T-8273]
inferred_why: T-8273: named in its request
---
# FIX: T-8273's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8273's lane stopped for good, and the runner won't resume it
> lane stuck: T-8273
> CONTEXT: lane ~/.claude/foreman.lanes/T-8273 at 7aef75ecbcb0 holds its work. Its last reasons: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it - 2026-12-02T00:29:38Z blocked: the land parked the lane: red_after_merge; its builder left uncommitted w…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8273: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:29:40Z created
- 2026-12-03T17:47:33Z dropped: stale: T-8273 was unblocked 2026-12-03T05:14:57Z (status planned, lane removed)
## Follow-ups captured
