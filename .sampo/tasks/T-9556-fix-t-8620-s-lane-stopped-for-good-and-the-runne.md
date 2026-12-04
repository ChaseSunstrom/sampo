---
id: T-9556
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:47:06Z
updated: 2026-12-03T17:41:13Z
asked: derived
trigger: lane-stuck
trigger_key: 61debd1f51bdfdbd
inferred_deps: [T-8620]
inferred_why: T-8620: named in its request
---
# FIX: T-8620's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8620's lane stopped for good, and the runner won't resume it
> lane stuck: T-8620
> CONTEXT: lane ~/.claude/foreman.lanes/T-8620 at bd3f3c2a0776 holds its work. Its last reasons: - 2026-11-30T08:27:26Z blocked: Done in the lane, gate red on a pre-existing failure outside this diff: test_lanepilot.ExceptionLines expects one line from a CLI usage error, but trunk prints a second 'e.g.: sampo lane new' hint line (T-4151 commit 8b55555bd0). The diff touches only lanepilot.py and its tests. Not finished: AC1's gate needs that test green. Fix captured as its own task.
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8620: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:47:06Z created
- 2026-12-03T17:41:13Z dropped: stale: T-8620 lane removed and task unblocked (status planned) 2026-12-03
## Follow-ups captured
