---
id: T-3626
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T05:44:22Z
updated: 2026-11-07T05:44:22Z
---
# Guard precision follow-up from T-3600: _line_literals drops a name mentioned anywhere…
## Raw request
> Guard precision follow-up from T-3600: _line_literals drops a name mentioned anywhere else on the line, even inside quoted text or as part of a task id (T=T-0539 ... --text "T-0443 …" leaves T unknown), so sampo calls through such a name are refused as unreadable (about 15 of the 84 real commands T-3600 now refuses). Mask quoted text (not when eval/source/bash -c could run it) and treat T-0443-style words as no reference, then re-run the real-command replay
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
- 2026-11-07T05:44:22Z created
## Follow-ups captured
