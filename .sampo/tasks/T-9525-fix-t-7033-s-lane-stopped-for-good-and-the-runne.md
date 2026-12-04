---
id: T-9525
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:37Z
updated: 2026-12-03T17:40:06Z
asked: derived
trigger: lane-stuck
trigger_key: 110a2f81cc8abfb1
inferred_deps: [T-7033]
inferred_why: T-7033: named in its request
---
# FIX: T-7033's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-7033's lane stopped for good, and the runner won't resume it
> lane stuck: T-7033
> CONTEXT: lane ~/.claude/foreman.lanes/T-7033 at d4312c4c5a1a holds its work. Its last reasons: - 2026-11-28T12:17:59Z blocked: Not fixed: the defect is not reproduced on the real path. On current code, a builder's SubagentStop releases its task's builder-tagged leases held under the lead session (bus.release_return via hooks._mark_builder), in both probes: the brief lane is the builder's agent-<id> worktree, and a focused edit then the stop. A pilot in that lane is not refused by them eith…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-7033: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:37Z created
- 2026-12-03T17:40:06Z dropped: stale: T-7033 is dropped (2026-12-03T17:08Z); no lane left to resume
## Follow-ups captured
