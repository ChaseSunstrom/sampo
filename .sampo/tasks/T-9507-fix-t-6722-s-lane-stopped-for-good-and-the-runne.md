---
id: T-9507
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:53Z
updated: 2026-12-03T17:39:54Z
asked: derived
trigger: lane-stuck
trigger_key: 583dcc12e6feb6b1
inferred_deps: [T-6722]
inferred_why: T-6722: named in its request
---
# FIX: T-6722's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6722's lane stopped for good, and the runner won't resume it
> lane stuck: T-6722
> CONTEXT: lane ~/.claude/foreman.lanes/T-6722 at 3c306c3d5599 holds its work. Its last reasons: - 2026-11-30T02:52:35Z blocked: Steps 1-2 done (T-4194, T-4250: the fix already landed as T-4515; pin tests in plugin/tests/test_land_why_not_caught.py pass, evidence recorded). Steps 3-8 (T-6173..T-6193, the repeated-failure classes refused, red, ship testing refused, timed out, stopped, ship timed out) are not done: each is a land/ship log class whose cause is not located in the current code. E…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6722: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:53Z created
- 2026-12-03T17:39:54Z dropped: stale: T-6722 lane removed and task unblocked 2026-12-03T13:41 (planned again); the stuck condition is gone
## Follow-ups captured
