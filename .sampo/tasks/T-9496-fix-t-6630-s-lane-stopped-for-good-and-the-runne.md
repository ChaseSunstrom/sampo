---
id: T-9496
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:25Z
updated: 2026-12-03T17:41:04Z
asked: derived
trigger: lane-stuck
trigger_key: d8a2ea37508762fc
inferred_deps: [T-6630]
inferred_why: T-6630: named in its request
---
# FIX: T-6630's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6630's lane stopped for good, and the runner won't resume it
> lane stuck: T-6630
> CONTEXT: lane ~/.claude/foreman.lanes/T-6630 at 6f55c5dc8d03 holds its work. Its last reasons: - 2026-11-30T03:25:41Z blocked: Not finished: criteria T-3233, T-3234, T-6139, T-6142 are met and their verify commands pass uncached (287 related tests OK). Two criteria are not met as written: (1) T-3231 asks for Landlock with credential reads denied by allow-list inversion and ABI 4 TCP port rules; the job's Landlock is write-only and its verify checks writes only; the job network now carries …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6630: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:25Z created
- 2026-12-03T17:41:04Z dropped: stale: T-6630 is planned now (updated 2026-12-03), no longer stopped for good
## Follow-ups captured
