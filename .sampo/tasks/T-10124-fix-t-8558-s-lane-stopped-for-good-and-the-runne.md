---
id: T-10124
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:12:01Z
updated: 2026-12-03T17:48:00Z
asked: derived
trigger: lane-stuck
trigger_key: 32a0f3c26a94e0e6
inferred_deps: [T-8558, T-9896]
inferred_why: T-8558: named in its request; T-9896: named in its request
group: stuck lanes need a recovery route
---
# FIX: T-8558's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8558's lane stopped for good, and the runner won't resume it
> lane stuck: T-8558
> CONTEXT: lane ~/.claude/foreman.lanes/T-8558 at 905de0c0ab79 holds its work. Its last reasons: - 2026-12-02T04:48:59Z blocked: Criterion 1 is green (test_lanes -k StartCommit: 10 OK). Criterion 2 (test_lanes test_lanepilot) is red: 1620 tests ran, 9 failures, all test_lanepilot_trigger.LanePilot, identical on a clean HEAD (not from this diff; e.g. test_a_verb_that_is_not_there_yet_stays_quiet gets 'unreadable' where 'absent' is expected in pilotsig). Filed as T-9896. The diff is uncommitte…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8558: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T17:12:01Z created
- 2026-12-03T17:48:00Z dropped: stale: T-8558 is planned again (updated 2026-12-03T06:43Z) and its blocker T-9896 is dropped
## Follow-ups captured
