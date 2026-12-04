---
id: T-10307
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-12-03T04:57:24Z
updated: 2026-12-03T18:09:56Z
asked: derived
trigger: trunk-red
trigger_key: cfd31001ba5f0165
---
# Trunk red: test_cardauthor.Grow, test_exam.LanesKind, test_verify_check.VerifyCheck
## Raw request
> Trunk red: test_cardauthor.Grow, test_exam.LanesKind, test_verify_check.VerifyCheck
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
- 2026-12-03T04:57:24Z created
- 2026-12-03T18:09:56Z dropped: duplicate of T-10298: cardauthor.Grow owned by T-10298 (active, lane passes test_cardauthor -k Grow); exam.LanesKind by T-10300, verify_check.VerifyCheck by T-10301 (both active)
## Follow-ups captured
