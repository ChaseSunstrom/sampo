---
id: T-9506
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:50Z
updated: 2026-12-03T17:39:51Z
asked: derived
trigger: lane-stuck
trigger_key: af14ab31dec4f3bb
inferred_deps: [T-6714]
inferred_why: T-6714: named in its request
---
# FIX: T-6714's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6714's lane stopped for good, and the runner won't resume it
> lane stuck: T-6714
> CONTEXT: lane ~/.claude/foreman.lanes/T-6714 at 231040301a5f holds its work. Its last reasons: - 2026-11-27T04:25:18Z blocked: batch cannot close done: 5 of 8 members are unfinished (T-4127 not started; T-4413, T-5476, T-5926, T-6470 blocked with their own reasons). T-5514, T-5939 and T-6236 are done. test_lanes shows 5 failing tests (AlreadyTrueNeedsOwn..., RecoverAfterStop, DerivedChangelog x2, a lane-without-edit test); they could not be checked against clean HEAD because the guard bloc…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6714: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:50Z created
- 2026-12-03T17:39:51Z dropped: stale: T-6714 lane removed and task unblocked 2026-12-03T06:11 (planned again); the stuck condition is gone
## Follow-ups captured
