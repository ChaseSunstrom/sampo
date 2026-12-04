---
id: T-3925
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T15:13:13Z
updated: 2026-11-29T23:25:06Z
batched_in: T-8278
---
# Builders' background 'sampo check --affected --evidence ID' runs end with only their…
## Raw request
> Builders' background 'sampo check --affected --evidence ID' runs end with only their first stderr line and no result line, no process left (T-3270, T-3907 on 2026-11-08), so builders rerun them; find what kills or silences the run (harness teardown of a builder's background shell, run_command timeout, the CPU slot pool) and make the check always end with its ✓/✗ line or a reason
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
- 2026-11-08T15:13:13Z created
- 2026-11-29T23:25:06Z batched into T-8278
## Follow-ups captured
