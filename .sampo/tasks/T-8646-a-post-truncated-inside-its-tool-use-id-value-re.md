---
id: T-8646
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T06:22:53Z
updated: 2026-12-03T17:34:08Z
asked: derived
---
# A Post truncated inside its tool_use_id value returns before its typing stamp clears…
## Raw request
> FIX: a Post truncated inside its tool_use_id value returns before its typing stamp clears (the docstring says a broken payload's stamp always stops; base does the same)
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
- 2026-11-30T06:22:53Z created
- 2026-12-03T17:34:08Z dropped: duplicate of T-8585: same truncated-PostToolUse tool_use_id typing-stamp bug (hooks.py _TOOL_USE_ID needs closing quote); still open on trunk
## Follow-ups captured
