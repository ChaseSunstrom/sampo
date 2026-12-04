---
id: T-10116
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:10:01Z
updated: 2026-12-03T18:00:34Z
asked: derived
trigger: lane-stuck
trigger_key: 5cf4105a265ca017
inferred_deps: [T-6738, T-10037, T-10038]
inferred_why: T-6738: named in its request; T-10037: named in its request; T-10038: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-6738's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6738's lane stopped for good, and the runner won't resume it
> lane stuck: T-6738
> CONTEXT: lane ~/.claude/foreman.lanes/T-6738 at 086b531b3cf2 holds its work. Its last reasons: - 2026-12-02T13:43:28Z blocked: T-4275 criterion 1 is not met: run.flaky_queue names the classes but nothing shows them to the user (no verb or doctor line; follow-up T-10038). T-5024 and T-5941 criteria are met and verified (test_express_brief OK, test_express_lane 16 passed, 20/20 isolated loop). test_lanes has one red test that also fails on clean HEAD (T-10037). Changes are uncommitted in the…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6738: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:10:01Z created
- 2026-12-03T18:00:34Z dropped: stale: T-6738 was unblocked 2026-12-03T06:17:48Z and is planned again (log), meeting this task's DONE-WHEN; its flaky-queue follow-up stays in T-10038
## Follow-ups captured
