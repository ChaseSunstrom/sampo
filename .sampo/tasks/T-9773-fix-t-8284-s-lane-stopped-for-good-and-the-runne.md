---
id: T-9773
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:29:43Z
updated: 2026-12-03T17:47:38Z
asked: derived
trigger: lane-stuck
trigger_key: aae559e67f341911
inferred_deps: [T-8284, T-8486]
inferred_why: T-8284: named in its request; T-8486: named in its request
---
# FIX: T-8284's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8284's lane stopped for good, and the runner won't resume it
> lane stuck: T-8284
> CONTEXT: lane ~/.claude/foreman.lanes/T-8284 at 02125930595c holds its work. Its last reasons: - 2026-11-30T21:36:44Z blocked: Blocked on step 3 (test_lanes): BriefOversizeRefused is red (a stale brief survives an oversize refusal). Its fix is T-8486, still uncommitted in its lane and not on main, so this lane does not duplicate it. Steps 1, 2 and 4-8 are green: step 1's check is now test_site -k CodePageCoversFmCode (the old test -f was a /tmp file gone after reboot). The lane's uncommitt…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8284: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:29:43Z created
- 2026-12-03T17:47:38Z dropped: stale: T-8284 was unblocked 2026-12-03T06:28:49Z (status planned, lane removed)
## Follow-ups captured
