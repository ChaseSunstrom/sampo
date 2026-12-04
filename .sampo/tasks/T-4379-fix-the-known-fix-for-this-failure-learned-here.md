---
id: T-4379
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T20:04:32Z
updated: 2026-11-11T20:04:32Z
---
# FIX: the 'known fix for this failure (learned here)' hint fires on a failure it has…
## Raw request
> FIX: the 'known fix for this failure (learned here)' hint fires on a failure it has nothing to do with: an inline python script of mine exited 1 on an IndexError and the hint offered a command from another session's scratchpad (a cargo scratch init) and pointed at T-2119 (a genesis seed fix); it matched on the exit, not on what failed. A hint that is wrong costs a read on every failure and teaches the reader to skip the right ones: match on the failing command's own program and error text with a model's judgment of likeness, say the match's basis in the hint, and show none under a bar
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
- 2026-11-11T20:04:32Z created
## Follow-ups captured
