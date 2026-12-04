---
id: T-8190
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T19:27:05Z
updated: 2026-11-29T23:26:56Z
asked: derived
batched_in: T-8371
---
# A fixer or resolver launched in a fresh worktree on a lane-held task fails at its first…
## Raw request
> FIX: a fixer or resolver launched in a fresh worktree on a lane-held task fails at its first edit (no active task; focus refused because the builder's lane holds it). The agent should see that at its first step and return the fm lane recover / fm lane fixes line in one call, instead of reading for 20 calls (70k tokens, no edit, 2026-11-29); the launch line should also refuse while a lane pilot holds the lane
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
- 2026-11-29T19:27:05Z created
- 2026-11-29T23:26:56Z batched into T-8371
## Follow-ups captured
