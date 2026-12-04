---
id: T-4256
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T11:57:07Z
updated: 2026-11-26T01:50:19Z
batched_in: T-6675
---
# The guard refuses 'git -C $W merge' in a lane with 'not known before it runs' when W was…
## Raw request
> FIX: the guard refuses 'git -C $W merge' in a lane with 'not known before it runs' when W was set from $PWD in the same command, and a python heredoc that only rewrites files under ~/.cache/claude-ops is read as writing into the project (path resolved against the cwd): resolve a variable assigned earlier in the same command from $PWD or a literal, and resolve a relative open() path against the cd that precedes it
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
- 2026-11-11T11:57:07Z created
- 2026-11-26T01:50:19Z batched into T-6675
## Follow-ups captured
