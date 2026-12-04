---
id: T-9541
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:46:18Z
updated: 2026-12-03T17:41:15Z
asked: derived
trigger: lane-stuck
trigger_key: d5ab5890bfbe355e
inferred_deps: [T-8286]
inferred_why: T-8286: named in its request
---
# FIX: T-8286's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8286's lane stopped for good, and the runner won't resume it
> lane stuck: T-8286
> CONTEXT: lane ~/.claude/foreman.lanes/T-8286 at 84d5d47c3815 holds its work. Its last reasons: - 2026-11-30T09:56:08Z blocked: Batch partly done, changes uncommitted in the lane. Evidence recorded: T-5991 (test_prove 164 OK), T-7099 (ExcuseSitesKnownRed 5 OK), T-7152 (3 named tests OK), T-7400 (30 OK), T-4939 (StopHookStageMarks OK; gate.offer cut 130 to ~45 ms, state_dict not cut). Not done: T-8017 (CloseCheckShapeTests does not exist; the shape mark trusted by train._clean_run needs a de…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8286: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:46:18Z created
- 2026-12-03T17:41:15Z dropped: stale: T-8286 is planned again (2026-12-03T06:12Z), not blocked; the runner owns it
## Follow-ups captured
