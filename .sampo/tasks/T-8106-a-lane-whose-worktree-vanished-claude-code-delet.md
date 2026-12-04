---
id: T-8106
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T17:14:21Z
updated: 2026-11-29T23:26:56Z
asked: derived
batched_in: T-8371
---
# A lane whose worktree vanished (Claude Code deletes an Agent builder's clean worktree…
## Raw request
> FIX: a lane whose worktree vanished (Claude Code deletes an Agent builder's clean worktree when it stops, e.g. after git merge --abort) shows [missing] while its task stays active; recover refuses (no lane to recover (active)) and only lane rm + lane brief works: recover should rebuild the brief from the kept branch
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
- 2026-11-29T17:14:21Z created
- 2026-11-29T23:26:56Z batched into T-8371
## Follow-ups captured
