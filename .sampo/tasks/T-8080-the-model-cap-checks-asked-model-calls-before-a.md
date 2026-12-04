---
id: T-8080
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T16:33:14Z
updated: 2026-11-29T23:27:30Z
asked: derived
batched_in: T-8399
---
# The model cap checks asked >= MODEL_CALLS before a call, but a call can ask MODEL_ASKS…
## Raw request
> FIX: the model cap checks asked >= MODEL_CALLS before a call, but a call can ask MODEL_ASKS times (the bad-answer retry), so a Session can reach MODEL_CALLS + 1 asks; thread the remaining budget into _model_step so the retry is skipped when no room is left (T-6815 audit, LOW)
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
- 2026-11-29T16:33:14Z created
- 2026-11-29T23:27:30Z batched into T-8399
## Follow-ups captured
