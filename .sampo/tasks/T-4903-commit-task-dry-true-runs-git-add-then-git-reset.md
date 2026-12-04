---
id: T-4903
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T11:32:59Z
updated: 2026-11-26T01:49:27Z
batched_in: T-6603
---
# _commit_task(dry=True)` runs `git add` then `git reset` on the user's real index…
## Raw request
> _commit_task(dry=True)` runs `git add` then `git reset` on the user's real index (cli.py:3056-3061), which can unstage the user's own staged files; it deserves its own task
> (noticed by an agent; research T-4147-review)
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
- 2026-11-17T11:32:59Z created
- 2026-11-26T01:49:27Z batched into T-6603
## Follow-ups captured
