---
id: T-4520
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-12T19:27:19Z
updated: 2026-11-26T01:50:54Z
batched_in: T-6742
---
# FIX: in a session started in a folder before git init ran there, Claude Code's Agent…
## Raw request
> FIX: in a session started in a folder before git init ran there, Claude Code's Agent tool refuses worktree isolation for the session's whole life ('not in a git repository'), so no builder lane can start and everything runs in the main thread (kith, 2026-11-12 19:12; the repo had existed for 90 minutes). Sampo notices the refusal (or a repo newer than the session) and says the one fix: restart the session with --continue at a safe point; sampo lane brief warns before the launch line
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
- 2026-11-12T19:27:19Z created
- 2026-11-26T01:50:54Z batched into T-6742
## Follow-ups captured
