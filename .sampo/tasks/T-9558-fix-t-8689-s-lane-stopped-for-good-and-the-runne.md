---
id: T-9558
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:47:12Z
updated: 2026-12-03T17:41:16Z
asked: derived
trigger: lane-stuck
trigger_key: da819ecc600aca22
inferred_deps: [T-8689]
inferred_why: T-8689: named in its request
---
# FIX: T-8689's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8689's lane stopped for good, and the runner won't resume it
> lane stuck: T-8689
> CONTEXT: lane ~/.claude/foreman.lanes/T-8689 at 748afa91963a holds its work. Its last reasons: - 2026-11-30T15:15:45Z blocked: T-8680 not met: a batch's members do not launch one lane per footprint group, get one union review, or land in one train; the partition (batch_fan.groups) is stored in the host's batch_lanes and shown in the plan, nothing launches. Also unwired: the sweep replay is not called from a sibling-check command (T-8681), and the sweep queue is not connected to real lane p…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8689: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:47:12Z created
- 2026-12-03T17:41:16Z dropped: stale: T-8689 lane removed and task unblocked (status planned) 2026-12-03
## Follow-ups captured
