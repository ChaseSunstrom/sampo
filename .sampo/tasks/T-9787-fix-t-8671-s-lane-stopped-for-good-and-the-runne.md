---
id: T-9787
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T00:30:24Z
updated: 2026-12-03T17:46:37Z
asked: derived
trigger: lane-stuck
trigger_key: a6247a493ee9abc5
inferred_deps: [T-1928, T-1937, T-8671]
inferred_why: T-1928: named in its request; T-1937: named in its request; T-8671: named in its request
---
# FIX: T-8671's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8671's lane stopped for good, and the runner won't resume it
> lane stuck: T-8671
> CONTEXT: lane ~/.claude/foreman.lanes/T-8671 at f17d058778a8 holds its work. Its last reasons: - 2026-11-30T18:10:13Z blocked: Steps 1-2 code and tests are in, but step 1's verify (test_serve test_lanes) is red on trunk: test_serve.PlanGate.test_the_pool_skips_a_task_the_lane_start_refuses_naming_the_gap (1 fill call, expects 2) fails identically at f17d058778. Step 3 needs the user: 19 of the 21 remaining 7-day blocks wait on the user (safety holds T-1937/T-1928 and dependents, paid evals…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8671: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-02T00:30:24Z created
- 2026-12-03T17:46:37Z dropped: stale: T-8671 was unblocked 2026-12-03T06:33 and is planned again; done-when met
## Follow-ups captured
