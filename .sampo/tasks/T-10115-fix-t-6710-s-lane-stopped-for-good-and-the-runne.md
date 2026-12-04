---
id: T-10115
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:09:56Z
updated: 2026-12-02T17:09:56Z
asked: derived
trigger: lane-stuck
trigger_key: 759b3633e9e08827
inferred_deps: [T-6710]
inferred_why: T-6710: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-6710's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6710's lane stopped for good, and the runner won't resume it
> lane stuck: T-6710
> CONTEXT: lane ~/.claude/foreman.lanes/T-6710 at 7d28ddca5b76 holds its work. Its last reasons: the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it the land parked the lane: red_after_merge; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it - 2026-12-02T17:09:52Z blocked: the land parked the lane: red_after_merge; its builder left uncommitted w…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6710: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:09:56Z created
## Follow-ups captured
