---
id: T-3905
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T07:54:32Z
updated: 2026-12-02T02:52:56Z
done_in: T-6620
---
# A lane's edits are credited to the session's active task, not the lane's: 2026-11-08 the…
## Raw request
> A lane's edits are credited to the session's active task, not the lane's: 2026-11-08 the main session (active T-3895) edited files in foreman.lanes/T-3897; sampo task finish T-3897 --commit then said 'nothing to commit (its files are as committed already)' and 'Landed: no file changes in git (+5 held for T-3895)', closed T-3897 with its 5 staged files uncommitted; credit an edit under a lane's worktree to that lane's task, and a --commit that finds its own staged files unclaimed must commit them (or refuse), never close with them left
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
- 2026-11-08T07:54:32Z created
- 2026-11-26T01:49:41Z batched into T-6620
- 2026-12-02T02:52:56Z done in T-6620 (batch)
## Follow-ups captured
