---
id: T-8706
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T07:47:29Z
updated: 2026-12-03T17:38:19Z
asked: derived
---
# A file written into a lane between removal_left and worktree remove --force is lost when…
## Raw request
> FIX: a file written into a lane between removal_left and worktree remove --force is lost when copies exist; re-check left just before force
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
- 2026-11-30T07:47:29Z created
- 2026-12-03T17:38:19Z dropped: done on trunk: plugin/lib/sampo/lanes.py:12025 re-reads removal_left right before worktree remove --force and refuses if the lane changed (T-8418 review)
## Follow-ups captured
