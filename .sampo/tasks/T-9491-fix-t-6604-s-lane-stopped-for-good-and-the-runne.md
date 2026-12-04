---
id: T-9491
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:13Z
updated: 2026-12-01T15:44:13Z
asked: derived
trigger: lane-stuck
trigger_key: 2c2d6ec1b9f98c7c
inferred_deps: [T-6604]
inferred_why: T-6604: named in its request
---
# FIX: T-6604's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6604's lane stopped for good, and the runner won't resume it
> lane stuck: T-6604
> CONTEXT: lane ~/.claude/foreman.lanes/T-6604 at 30958bbfcb7d holds its work. Its last reasons: - 2026-11-29T11:51:17Z blocked: Steps 6-7 (T-4167 local default in every session, T-4176 local-first routing for planning/coding/proving/finishing) need the user's call: the standing direction keeps local models off the lane critical path and local models are off on this machine (2026-11-28). Steps 1-5 and 8 are done with evidence.
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6604: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:13Z created
## Follow-ups captured
