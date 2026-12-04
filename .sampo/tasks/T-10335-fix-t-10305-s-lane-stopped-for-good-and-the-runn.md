---
id: T-10335
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T08:32:52Z
updated: 2026-12-03T17:48:58Z
asked: derived
trigger: lane-stuck
trigger_key: 95cabfff2c137fe7
---
# FIX: T-10305's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-10305's lane stopped for good, and the runner won't resume it
> lane stuck: T-10305
> CONTEXT: lane ~/.claude/foreman.lanes/T-10305 at 6cb83238f220 holds its work. Its last reasons: - 2026-12-03T05:34:40Z blocked: 3 of 4 classes fixed in the lane (uncommitted): test_panic (session.stop own-group path for pause --now; 9/9), test_judgment SteerChecks (stale forged-row assertion now matches T-4845; 8/8), test_code_worker.Worker (guard draft-folder walk skips pytest norecursedirs; the test and the T-6668 guard tests pass). test_code_planner.VerifyDoor.test_verify_door_at_the_gat…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-10305: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-03T08:32:52Z created
- 2026-12-03T17:48:58Z dropped: stale: T-10305 was unblocked (2026-12-03T12:49:29Z) and is planned again; its stuck lane is removed, so the stuck-lane capture no longer applies
## Follow-ups captured
