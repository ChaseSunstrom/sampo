---
id: T-7263
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T08:55:15Z
updated: 2026-11-29T23:25:06Z
asked: derived
batched_in: T-8278
---
# Sampo check --affected counts 0 changed files in a lane whose task's 'sampo lane start'…
## Raw request
> FIX: sampo check --affected counts 0 changed files in a lane whose task's 'sampo lane start' ran over uncommitted edits: lanes.start records base_tree as the dirty tree, so the lane's own edits, committed later, read as unchanged (seen on a lane: base 78b719df9 + 3 committed files → 'No tests linked to the 0 changed file(s)'); a lane's dirty tree at start is its own work, so base_tree should be the base commit's tree there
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
- 2026-11-27T08:55:15Z created
- 2026-11-29T23:25:06Z batched into T-8278
## Follow-ups captured
