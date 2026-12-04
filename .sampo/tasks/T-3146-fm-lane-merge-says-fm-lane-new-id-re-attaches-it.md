---
id: T-3146
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-05T05:19:13Z
updated: 2026-11-26T01:49:35Z
batched_in: T-6613
---
# fm lane merge says 'fm lane new ID re-attaches its kept branch X' when a held lane's…
## Raw request
> fm lane merge says 'fm lane new ID re-attaches its kept branch X' when a held lane's worktree is gone, but lane new creates a fresh branch foreman/ID from main and drops the builder's work from the lane (T-3053, 2026-11-05; recovered by merging the kept branch into the new lane); lane new must check out the kept lane_branch, and T-3047 and T-3034's lane new printed nothing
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
- 2026-11-05T05:19:13Z created
- 2026-11-26T01:49:35Z batched into T-6613
## Follow-ups captured
