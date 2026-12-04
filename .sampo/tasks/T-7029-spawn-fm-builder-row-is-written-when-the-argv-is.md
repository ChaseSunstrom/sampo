---
id: T-7029
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T00:07:06Z
updated: 2026-11-29T23:24:59Z
asked: derived
batched_in: T-8272
---
# Spawn:fm-builder row is written when the argv is built (serve._claude_cmd), so a launch…
## Raw request
> spawn:fm-builder row is written when the argv is built (serve._claude_cmd), so a launch whose Popen fails (claude missing) still counts as a spawn; move the write after Popen at serve.py session and run sites (T-5838 review, MEDIUM)
> (a follow-up captured on T-5838)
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
- 2026-11-27T00:07:06Z created
- 2026-11-29T23:24:59Z batched into T-8272
## Follow-ups captured
