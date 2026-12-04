---
id: T-5923
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T18:25:27Z
updated: 2026-11-26T01:51:05Z
asked: derived
inferred_deps: [T-5884]
inferred_why: T-5884: named in its request
batched_in: T-6763
---
# A task's own builder is blocked by Edit-hook leases on its task held by another session…
## Raw request
> A task's own builder is blocked by Edit-hook leases on its task held by another session (5161f09b vs e43fecc5 on T-5884); re-taking with --warn did not clear it, so the builder fell back to sed. Leases held under the same task id should not block that task's builder.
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
- 2026-11-22T18:25:27Z created
- 2026-11-26T01:51:05Z batched into T-6763
## Follow-ups captured
