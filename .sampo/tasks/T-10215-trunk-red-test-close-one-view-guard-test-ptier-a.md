---
id: T-10215
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-02T22:05:55Z
updated: 2026-12-03T18:09:29Z
asked: derived
trigger: trunk-red
trigger_key: 8f2b3e8e869c2d69
group: trunk red repo-shape and guard tests
---
# Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun,…
## Raw request
> Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun, test_readme_figures.Check, test_ship_waits_for_ship.Phases, test_task_verbs_in_lane.BuilderTaskInLane
> 
> The repo-shape classes fail on trunk at 484e4284e; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-12-02T22:05:55Z created
- 2026-12-03T18:09:29Z dropped: duplicate of T-10301: close_one_view.Guard owned by T-10301, readme_figures.Check by T-9301, ship_waits by T-10299, task_verbs_in_lane.BuilderTaskInLane by T-10357/T-10276; ptier_audits green alone on trunk edfdf46c83
## Follow-ups captured
