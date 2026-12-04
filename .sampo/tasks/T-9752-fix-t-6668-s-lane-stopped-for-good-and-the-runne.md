---
id: T-9752
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:28:37Z
updated: 2026-12-02T00:28:37Z
asked: derived
trigger: lane-stuck
trigger_key: c2eda8c570c94752
inferred_deps: [T-6668]
inferred_why: T-6668: named in its request
---
# FIX: T-6668's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6668's lane stopped for good, and the runner won't resume it
> lane stuck: T-6668
> CONTEXT: lane ~/.claude/foreman.lanes/T-6668 at f2a9e2bf0ab5 holds its work. Its last reasons: the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; conflict shape: same-line the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; conflict shape: same-line - 2026-12-02T00:28:34Z blocked: the land parked the l…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6668: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:28:37Z created
## Follow-ups captured
