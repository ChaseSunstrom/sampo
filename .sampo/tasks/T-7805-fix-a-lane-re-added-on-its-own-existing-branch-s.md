---
id: T-7805
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T01:42:13Z
updated: 2026-11-29T01:42:13Z
asked: derived
---
# FIX: a lane re-added on its own existing branch starts at the branch tip, so its…
## Raw request
> FIX: a lane re-added on its own existing branch starts at the branch tip, so its unmerged commits count as base and hide as no work (finished_lanes reads nothing waiting). Earlier attempt in T-6745 commits 21ed7fa5f8..89278d09a5 (start = recorded base if ancestor, else merge-base with main, else main HEAD for an orphan); three review rounds found edge cases (orphan, timeout on merge-base, timeout on rev-parse ^{tree} that pops a valid base); needs one clean design and its own review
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
- 2026-11-29T01:42:13Z created
## Follow-ups captured
