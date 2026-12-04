---
id: T-10212
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-02T22:02:35Z
updated: 2026-12-03T18:09:21Z
asked: derived
trigger: trunk-red
trigger_key: 5bfe504b96efccad
group: trunk red repo-shape and guard tests
---
# Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun
## Raw request
> Trunk red: test_close_one_view.Guard, test_ptier_audits.LinkedTestsMustHaveRun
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
- 2026-12-02T22:02:35Z created
- 2026-12-03T18:09:21Z dropped: duplicate of T-10301: test_close_one_view.Guard is red alone on trunk edfdf46c83 and T-10301 (active) owns it; test_ptier_audits.LinkedTestsMustHaveRun is green alone now
## Follow-ups captured
