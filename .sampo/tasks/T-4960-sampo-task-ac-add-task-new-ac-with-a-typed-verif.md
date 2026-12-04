---
id: T-4960
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T07:57:30Z
updated: 2026-11-26T01:50:23Z
batched_in: T-6682
---
# Sampo task ac add / task new --ac with a 'typed: …' verify only warns, then sampo task…
## Raw request
> sampo task ac add / task new --ac with a 'typed: …' verify only warns, then sampo task finish runs it as bash (exit 127) and ac edit refuses once evidence exists, so the task must be dropped and redone (T-4909 → T-4936): store a typed: verify as no verify (typed evidence), and let edit replace a verify whose own runs all exited 127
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
- 2026-11-18T07:57:30Z created
- 2026-11-26T01:50:23Z batched into T-6682
## Follow-ups captured
