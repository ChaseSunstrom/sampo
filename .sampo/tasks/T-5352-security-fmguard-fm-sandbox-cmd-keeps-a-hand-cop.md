---
id: T-5352
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-19T08:36:43Z
updated: 2026-11-29T23:08:23Z
done_in: T-6670
---
# SECURITY: fmguard._fm_sandbox_cmd keeps a hand copy of sandbox run's valued options…
## Raw request
> SECURITY: fmguard._fm_sandbox_cmd keeps a hand copy of sandbox run's valued options (T-5345), so a new valued option would be read as the command's first word; tie it to the parser with a walk-driven test, and narrow _fm_stored's generic --verify branch (every verb) to the verbs that have one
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
- 2026-11-19T08:36:43Z created
- 2026-11-26T01:50:16Z batched into T-6670
- 2026-11-29T23:08:23Z done in T-6670 (batch)
## Follow-ups captured
