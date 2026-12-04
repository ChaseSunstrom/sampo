---
id: T-3944
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T17:00:58Z
updated: 2026-11-26T01:50:00Z
inferred_deps: [T-3811]
inferred_why: T-3811: named in its request
batched_in: T-6644
---
# Sampo task evidence --run with parentheses or other shell syntax in the command string…
## Raw request
> sampo task evidence --run with parentheses or other shell syntax in the command string records a ✗ entry (exit 2, shell syntax error) that stays on the task log (T-3811's builder, 2026-11-08); quote the string for the shell or reject unrunnable syntax before running, and let a re-recorded ✓ supersede it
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
- 2026-11-08T17:00:58Z created
- 2026-11-26T01:50:00Z batched into T-6644
## Follow-ups captured
