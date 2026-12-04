---
id: T-9490
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:10Z
updated: 2026-12-03T17:40:44Z
asked: derived
trigger: lane-stuck
trigger_key: 160c8cbffb0350a0
inferred_deps: [T-6568]
inferred_why: T-6568: named in its request
---
# FIX: T-6568's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6568's lane stopped for good, and the runner won't resume it
> lane stuck: T-6568
> CONTEXT: lane ~/.claude/foreman.lanes/T-6568 at 4c881b8cb76c holds its work. Its last reasons: - 2026-11-26T01:15:38Z blocked: Acceptance not met: test_lane_flow.LiveFlow is green in 13.7 s; test_smith_small.PlanForm is green at 77.2 s serial (27 tests, limit 30 s); test_live_page.Page is green so far but ~300+ s serial (31 browser loads). Halving or better needs coverage cuts or production git-spawn and shared-browser restructures, both split out as follow-ups. The test_lane_flow.py fix i…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6568: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:10Z created
- 2026-12-03T17:40:44Z dropped: stale: T-6568 is planned now (updated 2026-12-03), no longer stopped for good
## Follow-ups captured
