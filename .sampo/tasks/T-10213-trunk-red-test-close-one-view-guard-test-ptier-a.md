---
id: T-10213
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-02T22:02:49Z
updated: 2026-12-03T18:09:24Z
asked: derived
trigger: trunk-red
trigger_key: 1e06527c32d042a6
group: trunk red repo-shape and guard tests
---
# Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun,…
## Raw request
> Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun, test_readme_figures.Check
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
- 2026-12-02T22:02:49Z created
- 2026-12-03T18:09:24Z dropped: duplicate of T-10301: close_one_view.Guard is owned by T-10301 (active), readme_figures.Check (stale demo/figures/model-scene svgs) by T-9301 step 10; ptier_audits is green alone on trunk edfdf46c83
## Follow-ups captured
