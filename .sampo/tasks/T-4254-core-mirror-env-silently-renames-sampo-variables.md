---
id: T-4254
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T11:57:04Z
updated: 2026-11-28T11:45:43Z
done_in: T-6736
---
# core.mirror_env silently renames SAMPO_* variables to FOREMAN_* for children, so code…
## Raw request
> FIX: core.mirror_env silently renames SAMPO_* variables to FOREMAN_* for children, so code reading SAMPO_X sees nothing (T-4239's builder lost time on SAMPO_SHIP_AT): a lint that flags os.environ reads of a SAMPO_ name inside plugin/lib, and one line in MASTER.md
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
- 2026-11-11T11:57:04Z created
- 2026-11-26T01:50:51Z batched into T-6736
- 2026-11-28T11:45:43Z done in T-6736 (batch)
## Follow-ups captured
