---
id: T-5776
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T08:32:24Z
updated: 2026-11-26T01:50:36Z
inferred_deps: [T-5736]
inferred_why: T-5736: named in its request
batched_in: T-6707
---
# FIX: a completed worktree builder resumed by SendMessage runs in the main checkout: its…
## Raw request
> FIX: a completed worktree builder resumed by SendMessage runs in the main checkout: its unchanged worktree was auto-removed, so its next sampo verb (focus T-5736 at 02:40) acted on the main tree. The builder agent's first step must assert its cwd is a lane worktree and stop otherwise; sampo focus/lane verbs run from the main checkout by a builder (SAMPO_ROLE=builder or the agent marker) refuse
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
- 2026-11-22T08:32:24Z created
- 2026-11-26T01:50:36Z batched into T-6707
## Follow-ups captured
