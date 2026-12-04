---
id: T-6110
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:03:08Z
updated: 2026-11-26T01:51:05Z
asked: derived
batched_in: T-6763
---
# A local builder's test run inside its own lane is refused by Smith's guard ('this…
## Raw request
> FIX: a local builder's test run inside its own lane is refused by Smith's guard ('this command sets TMPDIR and runs Sampo's code') though it ran the brief's own verify; fm-resolver hit the same refusal earlier: the run tool's own TMPDIR is read as the agent's; exempt the run tool's env or set it outside the guarded command (stub-lane test). Also: capture folds any line that names an unlanded lane's id into that lane's next round, even when the finding is general (this one was folded into an unrelated lane first)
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
- 2026-11-23T03:03:08Z created
- 2026-11-26T01:51:05Z batched into T-6763
## Follow-ups captured
