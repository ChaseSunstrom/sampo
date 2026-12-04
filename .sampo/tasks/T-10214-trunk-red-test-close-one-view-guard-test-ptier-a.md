---
id: T-10214
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-02T22:05:20Z
updated: 2026-12-03T18:09:26Z
asked: derived
trigger: trunk-red
trigger_key: 24fbe3dfbe4ff30f
group: trunk red repo-shape and guard tests
---
# Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun,…
## Raw request
> Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun, test_readme_figures.Check, test_ship_waits_for_ship.Phases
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
- 2026-12-02T22:05:20Z created
- 2026-12-03T18:09:26Z dropped: duplicate of T-10301: close_one_view.Guard owned by T-10301, readme_figures.Check by T-9301, ship_waits_for_ship by T-10299 (active); ptier_audits green alone on trunk edfdf46c83
## Follow-ups captured
