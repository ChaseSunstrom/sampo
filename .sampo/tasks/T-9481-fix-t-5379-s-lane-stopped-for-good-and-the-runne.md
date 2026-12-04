---
id: T-9481
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:48Z
updated: 2026-12-03T17:40:21Z
asked: derived
trigger: lane-stuck
trigger_key: ee051306300a272d
inferred_deps: [T-5379]
inferred_why: T-5379: named in its request
---
# FIX: T-5379's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5379's lane stopped for good, and the runner won't resume it
> lane stuck: T-5379
> CONTEXT: lane ~/.claude/foreman.lanes/T-5379 at bf34821b949d holds its work. Its last reasons: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: - 2026-11-30T16:39:32Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, fi…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5379: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:48Z created
- 2026-12-03T17:40:21Z dropped: stale: T-5379 is planned now (updated 2026-12-03), no longer stopped for good
## Follow-ups captured
