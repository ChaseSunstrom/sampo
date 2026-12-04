---
id: T-8585
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T04:57:17Z
updated: 2026-11-30T04:57:17Z
asked: derived
---
# A truncated PostToolUse cut inside its tool_use_id value leaves the call's typing stamp…
## Raw request
> FIX: a truncated PostToolUse cut inside its tool_use_id value leaves the call's typing stamp running: _TOOL_USE_ID needs a closing quote, so _typed_done returns without clearing it (the docstring says truncated payloads still stop their stamp)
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
- 2026-11-30T04:57:17Z created
## Follow-ups captured
