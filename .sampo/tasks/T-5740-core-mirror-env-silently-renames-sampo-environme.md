---
id: T-5740
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:14:53Z
updated: 2026-11-28T11:45:43Z
done_in: T-6736
---
# core.mirror_env silently renames SAMPO_* environment overrides to FOREMAN_*, so a test…
## Raw request
> core.mirror_env silently renames SAMPO_* environment overrides to FOREMAN_*, so a test stub set as SAMPO_X is never read; warn or accept both names (seen by the T-5708 builder)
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
- 2026-11-22T08:14:53Z created
- 2026-11-26T01:50:51Z batched into T-6736
- 2026-11-28T11:45:43Z done in T-6736 (batch)
## Follow-ups captured
