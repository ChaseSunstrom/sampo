---
id: T-9461
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:42:48Z
updated: 2026-12-03T17:38:49Z
asked: derived
trigger: lane-stuck
trigger_key: 674078529694308f
inferred_deps: [T-2987]
inferred_why: T-2987: named in its request
---
# FIX: T-2987's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-2987's lane stopped for good, and the runner won't resume it
> lane stuck: T-2987
> CONTEXT: lane ~/.claude/foreman.lanes/T-2987 at 64abf031d5fe holds its work. Its last reasons: the land parked the lane: red_after_merge; its andon: - 2026-11-30T04:21:39Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: criterion 2 (live mint on two projects, two languages) is not reachable on this machine (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: settled: its MEDIUM and LOW findings are …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-2987: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:42:48Z created
- 2026-12-03T17:38:49Z dropped: stale: T-2987 is active now (updated 2026-12-03), a person unblocked it and its lane is worked again
## Follow-ups captured
