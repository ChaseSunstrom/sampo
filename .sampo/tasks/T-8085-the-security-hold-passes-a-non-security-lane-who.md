---
id: T-8085
type: SECURITY
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T16:36:42Z
updated: 2026-11-29T23:25:47Z
asked: derived
batched_in: T-8314
---
# The security hold passes a non-SECURITY lane whose worktree is gone (_security_reason…
## Raw request
> SECURITY: the security hold passes a non-SECURITY lane whose worktree is gone (_security_reason returns '' when path is missing, lanes.py ~8591): with a stored tier not risky and a stamp at its tip, a sensitive diff lands without an adversary audit; fail closed when base and tip exist but the diff cannot be read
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
- 2026-11-29T16:36:42Z created
- 2026-11-29T23:25:47Z batched into T-8314
## Follow-ups captured
