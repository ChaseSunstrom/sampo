---
id: T-9751
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:28:33Z
updated: 2026-12-02T00:28:33Z
asked: derived
trigger: lane-stuck
trigger_key: 7e2e0d08357a9517
inferred_deps: [T-6659]
inferred_why: T-6659: named in its request
---
# FIX: T-6659's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6659's lane stopped for good, and the runner won't resume it
> lane stuck: T-6659
> CONTEXT: lane ~/.claude/foreman.lanes/T-6659 at 71e5c1f80170 holds its work. Its last reasons: the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; conflict shape: same-line the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; conflict shape: same-line - 2026-12-02T00:28:31Z blocked: the land parked the l…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6659: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:28:33Z created
## Follow-ups captured
