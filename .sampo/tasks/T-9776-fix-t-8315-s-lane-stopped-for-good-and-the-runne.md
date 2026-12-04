---
id: T-9776
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:29:52Z
updated: 2026-12-03T17:46:58Z
asked: derived
trigger: lane-stuck
trigger_key: ef359e4647ffbe14
inferred_deps: [T-8315]
inferred_why: T-8315: named in its request
---
# FIX: T-8315's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8315's lane stopped for good, and the runner won't resume it
> lane stuck: T-8315
> CONTEXT: lane ~/.claude/foreman.lanes/T-8315 at e857850c1ab6 holds its work. Its last reasons: - 2026-11-30T19:17:57Z blocked: Step 3 (T-7161, outcome alarms) cannot be done yet: it extends the kinds T-7122 adds to sentinel.py, and T-7122 is still planned (not landed), so the five alarm kinds do not exist. Steps 1 (T-6504, spend budgets; commit 6c20e31567) and 2 (T-7160, canary; test_lane_train -k canary and test_canary green) are done. Re-run this batch's step 3 after T-7122 lands.
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8315: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:29:52Z created
- 2026-12-03T17:46:58Z dropped: stale: T-8315 was unblocked 2026-12-03T08:21 and is planned again; done-when met
## Follow-ups captured
