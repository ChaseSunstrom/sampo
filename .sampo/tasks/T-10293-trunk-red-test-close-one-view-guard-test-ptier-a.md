---
id: T-10293
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-03T04:03:27Z
updated: 2026-12-03T18:09:54Z
asked: derived
trigger: trunk-red
trigger_key: 7102eb0e24b3335e
---
# Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun,…
## Raw request
> Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun, test_suite_hygiene.ConfigDir, test_task_verbs_in_lane.BuilderTaskInLane
> 
> The repo-shape classes fail on trunk at 6cb83238f; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-12-03T04:03:27Z created
- 2026-12-03T18:09:54Z dropped: duplicate of T-10301: close_one_view.Guard by T-10301, task_verbs_in_lane.BuilderTaskInLane by T-10357/T-10276; ptier_audits and suite_hygiene.ConfigDir green alone on trunk edfdf46c83
## Follow-ups captured
